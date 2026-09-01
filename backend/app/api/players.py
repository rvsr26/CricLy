from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.schemas import PlayerOut, PlayerCreate, PlayerUpdate, PaginatedResponse
from app.services.player_service import PlayerService
from app.core.dependencies import get_current_user, require_admin
from app.db.models import User
from sqlalchemy import select
from app.db.models import Player

router = APIRouter(prefix="/players", tags=["Players"])


@router.get("", response_model=PaginatedResponse)
async def list_players(
    team_id: Optional[UUID] = None,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    items, total = await PlayerService.list_players(db, team_id, page, size)
    return {"items": [PlayerOut.model_validate(i) for i in items], "total": total, "page": page, "size": size, "pages": (total + size - 1) // size}


@router.get("/{player_id}", response_model=PlayerOut)
async def get_player(player_id: UUID, db: AsyncSession = Depends(get_db)):
    return await PlayerService.get_player(db, player_id)


@router.get("/{player_id}/batting-stats")
async def get_batting_stats(player_id: UUID, db: AsyncSession = Depends(get_db)):
    return await PlayerService.get_batting_stats(db, player_id)


@router.get("/{player_id}/bowling-stats")
async def get_bowling_stats(player_id: UUID, db: AsyncSession = Depends(get_db)):
    return await PlayerService.get_bowling_stats(db, player_id)


@router.get("/{player_id}/heatmap")
async def get_player_heatmap(player_id: UUID, db: AsyncSession = Depends(get_db)):
    return await PlayerService.get_heatmap(db, player_id)


@router.get("/{player_id}/fantasy-points")
async def get_fantasy_points(
    player_id: UUID,
    match_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
):
    return await PlayerService.get_fantasy_points(db, player_id, match_id)


@router.get("/{player_id}/tournament-stats")
async def get_tournament_stats(player_id: UUID, db: AsyncSession = Depends(get_db)):
    return await PlayerService.get_tournament_stats(db, player_id)
