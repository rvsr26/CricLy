from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.schemas import TeamCreate, TeamOut, TeamUpdate, PlayerCreate, PlayerOut, PlayerUpdate
from app.db.models import Team, Player
from sqlalchemy import select, func
from app.core.dependencies import require_admin

router = APIRouter(prefix="/teams", tags=["Teams & Players"])

# --- Team Endpoints ---

@router.post("", response_model=TeamOut, status_code=status.HTTP_201_CREATED)
async def create_team(data: TeamCreate, db: AsyncSession = Depends(get_db), _=Depends(require_admin)):
    team = Team(**data.model_dump())
    db.add(team)
    await db.commit()
    await db.refresh(team)
