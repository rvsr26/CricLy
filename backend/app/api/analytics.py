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
    # Placeholder for more complex analytics query
    return {"message": "Wagon wheel data endpoint"}

@router.get("/match/{match_id}/worm")
async def get_worm_graph(match_id: UUID, db: AsyncSession = Depends(get_db)):
    # Placeholder for worm graph data
    return {"message": "Worm graph data endpoint"}

# add logs to analytics.py (2026-05-15 16:52:41 +0530)

# add test suite coverage details for analytics.py (2026-05-27 15:56:55 +0530)
