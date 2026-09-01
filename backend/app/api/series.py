from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.series_service import SeriesService
from app.core.dependencies import require_admin, get_current_user
from app.db.models import User
from pydantic import BaseModel
from typing import List
from datetime import datetime

router = APIRouter(prefix="/series", tags=["Series & Tournaments"])


class SeriesCreate(BaseModel):
    name: str
    short_name: Optional[str] = None
    season: Optional[str] = None
    format: str = "T20"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    host_country: Optional[str] = None
    total_matches: int = 0
    description: Optional[str] = None
    logo_url: Optional[str] = None


class AddMatchRequest(BaseModel):
    match_id: UUID
    match_number: Optional[int] = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_series(
    data: SeriesCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    from app.db.models import MatchFormat, SeriesStatus
    series_data = data.model_dump()
    # Convert format string to enum
    try:
        series_data["format"] = MatchFormat(series_data["format"])
    except ValueError:
        series_data["format"] = MatchFormat.T20
    return await SeriesService.create_series(db, series_data)


@router.get("")
async def list_series(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    items, total = await SeriesService.list_series(db, page, size)
    return {"items": [serialize_series(s) for s in items], "total": total, "page": page, "size": size,
            "pages": (total + size - 1) // size}


@router.get("/{series_id}")
async def get_series(series_id: UUID, db: AsyncSession = Depends(get_db)):
    series = await SeriesService.get_series(db, series_id)
    return serialize_series(series)


@router.post("/{series_id}/matches")
async def add_match_to_series(
    series_id: UUID,
    data: AddMatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    return await SeriesService.add_match_to_series(db, series_id, data.match_id, data.match_number)


@router.get("/{series_id}/matches")
async def get_series_matches(series_id: UUID, db: AsyncSession = Depends(get_db)):
    matches = await SeriesService.get_series_matches(db, series_id)
    return matches


@router.get("/{series_id}/points-table")
async def get_points_table(series_id: UUID, db: AsyncSession = Depends(get_db)):
    return await SeriesService.get_points_table(db, series_id)


@router.get("/{series_id}/stats/batting")
async def get_top_scorers(
    series_id: UUID,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    return await SeriesService.get_top_scorers(db, series_id, limit)


@router.get("/{series_id}/stats/bowling")
async def get_top_wicket_takers(
    series_id: UUID,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    return await SeriesService.get_top_wicket_takers(db, series_id, limit)


def serialize_series(s) -> dict:
    return {
        "id": str(s.id), "name": s.name, "short_name": s.short_name,
        "season": s.season, "format": s.format.value if s.format else "T20",
        "status": s.status.value if s.status else "upcoming",
        "start_date": s.start_date.isoformat() if s.start_date else None,
        "end_date": s.end_date.isoformat() if s.end_date else None,
        "host_country": s.host_country, "total_matches": s.total_matches,
        "description": s.description, "logo_url": s.logo_url,
        "champion_id": str(s.champion_id) if hasattr(s, 'champion_id') and s.champion_id else None,
        "runner_up_id": str(s.runner_up_id) if hasattr(s, 'runner_up_id') and s.runner_up_id else None,
        "created_at": s.created_at.isoformat(),
    }

@router.get("/{series_id}/records")
async def get_tournament_records(series_id: UUID, db: AsyncSession = Depends(get_db)):
    records = await SeriesService.get_tournament_records(db, series_id)
    return records

@router.get("/{series_id}/stats/all")
async def get_all_player_stats(series_id: UUID, db: AsyncSession = Depends(get_db)):
    stats = await SeriesService.get_player_stats(db, series_id)
    return stats
