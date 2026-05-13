from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.match_service import MatchService

router = APIRouter(prefix="/analytics", tags=["Analytics"])
