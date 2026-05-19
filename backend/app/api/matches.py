from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.schemas import (
    MatchCreate, MatchOut, MatchUpdate, BallEventCreate, BallEventOut,
    StartMatchRequest, PaginatedResponse, LiveMatchState
)
from app.services.match_service import MatchService
from app.db.models import MatchStatus
from app.redis.client import get_redis_cache, RedisCache
from app.core.dependencies import require_admin, require_analyst
from app.websockets.manager import ws_manager

router = APIRouter(prefix="/matches", tags=["Matches & Scoring"])

@router.post("", response_model=MatchOut, status_code=status.HTTP_201_CREATED)
async def create_match(data: MatchCreate, db: AsyncSession = Depends(get_db), _=Depends(require_admin)):
    return await MatchService.create_match(db, data)

@router.get("", response_model=PaginatedResponse)
async def list_matches(
    status: Optional[MatchStatus] = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    items, total = await MatchService.list_matches(db, status, page, size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }

@router.get("/{match_id}", response_model=MatchOut)
async def get_match(match_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MatchService.get_match(db, match_id)

@router.post("/{match_id}/start", response_model=MatchOut)
async def start_match(
    match_id: UUID,
    data: StartMatchRequest,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    _=Depends(require_admin)
):
    return await MatchService.start_match(db, match_id, data, cache)

@router.post("/{match_id}/ball", response_model=BallEventOut)
async def add_ball(
    match_id: UUID,
    data: BallEventCreate,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    _=Depends(require_analyst)
):
    if data.match_id != match_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Match ID mismatch")
    return await MatchService.add_ball_event(db, data, cache)

@router.post("/{match_id}/undo")
async def undo_ball(
    match_id: UUID,
    db: AsyncSession = Depends(get_db),
    cache: RedisCache = Depends(get_redis_cache),
    _=Depends(require_analyst)
):
    return await MatchService.undo_last_ball(db, match_id, cache)

@router.get("/{match_id}/live", response_model=LiveMatchState)
async def get_live_state(match_id: UUID, cache: RedisCache = Depends(get_redis_cache)):
    state = await cache.get_match_state(str(match_id))
    if not state:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Live state not found for this match")
    return state

@router.websocket("/ws/{match_id}")
async def match_websocket(match_id: str, websocket: WebSocket):
    await ws_manager.connect(match_id, websocket)
    try:
        while True:
            # Keep connection alive, though mainly server-to-client
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect(match_id, websocket)

# add test suite coverage details for matches.py (2026-05-18 14:54:57 +0530)

# add test suite coverage details for matches.py (2026-05-19 16:28:45 +0530)
