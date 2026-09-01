from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query, WebSocket, WebSocketDisconnect, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db, AsyncSessionLocal
from app.schemas.schemas import (
    MatchCreate, MatchOut, MatchUpdate, BallEventCreate, BallEventOut,
    StartMatchRequest, PaginatedResponse, LiveMatchState
)
from app.services.match_service import MatchService
from app.services.audit_service import AuditService
from app.db.models import MatchStatus, User
from app.redis.client import get_redis_cache, RedisCache
from app.core.dependencies import (
    get_current_user, require_admin, require_scorer_or_admin,
    verify_match_scorer_access, verify_user_from_token
)
from app.websockets.manager import ws_manager

router = APIRouter(prefix="/matches", tags=["Matches & Scoring"])


@router.post("", response_model=MatchOut, status_code=status.HTTP_201_CREATED)
async def create_match(
    data: MatchCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    match = await MatchService.create_match(db, data)
    await AuditService.log_action(db, current_user, "CREATE_MATCH", "match", str(match.id), {"title": match.title})
    return match


@router.get("", response_model=PaginatedResponse)
async def list_matches(
    status: Optional[MatchStatus] = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    items, total = await MatchService.list_matches(db, status, page, size)
    return {
        "items": [MatchOut.model_validate(i) for i in items],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }


@router.get("/{match_id}", response_model=MatchOut)
async def get_match(match_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MatchService.get_match(db, match_id)


@router.get("/{match_id}/events", response_model=List[BallEventOut])
async def get_match_events(match_id: UUID, db: AsyncSession = Depends(get_db)):
    """Fetch historical ball events for replay and time travel."""
    return await MatchService.get_all_ball_events(db, match_id)


@router.post("/{match_id}/start", response_model=MatchOut)
async def start_match(
    match_id: UUID,
    data: StartMatchRequest,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    current_user: User = Depends(require_scorer_or_admin),
):
    await verify_match_scorer_access(match_id, current_user, db)
    match = await MatchService.start_match(db, match_id, data, cache)
    await AuditService.log_action(db, current_user, "START_MATCH", "match", str(match_id))
    return match


@router.post("/{match_id}/ball", response_model=BallEventOut)
async def add_ball(
    match_id: UUID,
    data: BallEventCreate,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    current_user: User = Depends(require_scorer_or_admin),
):
    if data.match_id != match_id:
        raise HTTPException(status_code=400, detail="Match ID mismatch")
    await verify_match_scorer_access(match_id, current_user, db)

    ball = await MatchService.add_ball_event(db, data, cache)
    await AuditService.log_action(
        db, current_user, "RECORD_BALL", "ball_event", str(ball.id),
        {"runs": data.runs_off_bat, "extras": data.extras, "event_type": data.event_type.value}
    )
    return ball


@router.post("/{match_id}/undo")
async def undo_ball(
    match_id: UUID,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    current_user: User = Depends(require_scorer_or_admin),
):
    await verify_match_scorer_access(match_id, current_user, db)
    result = await MatchService.undo_last_ball(db, match_id, cache)
    await AuditService.log_action(db, current_user, "UNDO_BALL", "match", str(match_id))
    return result


@router.get("/{match_id}/live", response_model=LiveMatchState)
async def get_live_state(match_id: UUID, cache: RedisCache = Depends(get_redis_cache)):
    state = await cache.get_match_state(str(match_id))
    if not state:
        raise HTTPException(status_code=404, detail="Live state not found for this match")
    return state


@router.websocket("/ws/{match_id}")
async def match_websocket(match_id: str, websocket: WebSocket, token: Optional[str] = Query(None)):
    # Authenticate via JWT token if provided
    if token:
        try:
            async with AsyncSessionLocal() as db:
                await verify_user_from_token(token, db)
        except Exception:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return

    await ws_manager.connect(match_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect(match_id, websocket)


# ── Live Match Sync Endpoints ─────────────────────────────────────────────────

@router.post("/sync-live", tags=["Live Data"])
async def sync_live_matches(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Trigger creation of a new mock live match and advance all existing live matches by one over."""
    from app.services.live_fetcher import MOCK_FIXTURES, create_live_match, simulate_over
    from sqlalchemy import select as sa_select
    from app.db.models import Match as MatchModel

    import random

    # Create a new match from a random fixture
    fixture = random.choice(MOCK_FIXTURES)
    match = await create_live_match(db, fixture)

    # Advance all existing live matches
    result = await db.execute(sa_select(MatchModel.id).where(MatchModel.status == MatchStatus.LIVE))
    live_ids = [row[0] for row in result.fetchall()]
    for mid in live_ids:
        async with AsyncSessionLocal() as new_db:
            await simulate_over(new_db, mid)

    return {
        "created": match.title,
        "advanced_matches": len(live_ids),
        "message": "Live matches created and advanced successfully"
    }


@router.get("/live", tags=["Live Data"])
async def get_live_matches(db: AsyncSession = Depends(get_db)):
    """Get all currently live matches with scores."""
    from sqlalchemy import select as sa_select
    from app.db.models import Match as MatchModel
    from sqlalchemy.orm import selectinload as sio

    result = await db.execute(
        sa_select(MatchModel)
        .options(sio(MatchModel.team1), sio(MatchModel.team2))
        .where(MatchModel.status == MatchStatus.LIVE)
        .order_by(MatchModel.created_at.desc())
    )
    matches = result.scalars().all()
    return [
        {
            "id": str(m.id),
            "title": m.title,
            "format": m.format.value,
            "venue": m.venue,
            "team1": {"name": m.team1.name, "short": m.team1.short_name},
            "team2": {"name": m.team2.name, "short": m.team2.short_name},
            "inn1": {"score": m.inn1_score, "wickets": m.inn1_wickets, "overs": m.inn1_overs},
            "inn2": {"score": m.inn2_score, "wickets": m.inn2_wickets, "overs": m.inn2_overs},
            "current_innings": m.current_innings,
            "target": m.target,
            "status": m.status.value,
        }
        for m in matches
    ]

