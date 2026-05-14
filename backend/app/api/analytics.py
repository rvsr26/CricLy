from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.match_service import MatchService

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/match/{match_id}/scorecard")
async def get_match_scorecard(match_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MatchService.get_scorecard(db, match_id)

@router.get("/match/{match_id}/wagon-wheel")
async def get_wagon_wheel(match_id: UUID, db: AsyncSession = Depends(get_db)):
