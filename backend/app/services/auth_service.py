from datetime import datetime
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.db.models import User
from app.schemas.schemas import UserCreate, UserOut
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token


class AuthService:

    @staticmethod
    async def register(db: AsyncSession, data: UserCreate) -> User:
        # Check username uniqueness
        result = await db.execute(select(User).where(User.username == data.username))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Username already taken")

        # Check email uniqueness
        result = await db.execute(select(User).where(User.email == data.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")

        user = User(

# add logs to auth_service.py (2026-05-08 18:25:30 +0530)
