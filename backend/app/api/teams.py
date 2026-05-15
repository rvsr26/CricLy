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
    return team

@router.get("", response_model=List[TeamOut])
async def list_teams(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Team).order_by(Team.name))
    return result.scalars().all()

@router.get("/{team_id}", response_model=TeamOut)
async def get_team(team_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if not team:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Team not found")
    return team

# --- Player Endpoints ---

@router.post("/players", response_model=PlayerOut, status_code=status.HTTP_201_CREATED)
async def create_player(data: PlayerCreate, db: AsyncSession = Depends(get_db), _=Depends(require_admin)):
    player = Player(**data.model_dump())
    db.add(player)
    await db.commit()
    await db.refresh(player)
    return player

@router.get("/players/{player_id}", response_model=PlayerOut)
async def get_player(player_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Player).where(Player.id == player_id))
    player = result.scalar_one_or_none()
    if not player:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Player not found")
    return player

@router.get("/players/team/{team_id}", response_model=List[PlayerOut])
async def get_team_players(team_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Player).where(Player.team_id == team_id).order_by(Player.name))
    return result.scalars().all()
