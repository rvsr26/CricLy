from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.schemas import UserCreate, UserLogin, TokenResponse, RefreshTokenRequest, UserOut
from app.services.auth_service import AuthService
from app.core.dependencies import get_current_user
from app.db.models import User

