from typing import Optional, List
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.db.models import UserRole, MatchStatus, MatchFormat, BallEventType, WicketType


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    role: UserRole = UserRole.VIEWER

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserOut"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: UUID
    username: str
    email: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    avatar_url: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Team Schemas ─────────────────────────────────────────────────────────────

class TeamCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    short_name: str = Field(..., max_length=10)
    city: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    home_ground: Optional[str] = None
    founded_year: Optional[int] = None


class TeamOut(BaseModel):
    id: UUID
    name: str
    short_name: str
    city: Optional[str]
    logo_url: Optional[str]
    primary_color: Optional[str]
    secondary_color: Optional[str]
    home_ground: Optional[str]
    founded_year: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    short_name: Optional[str] = None
    city: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    home_ground: Optional[str] = None


# ─── Player Schemas ───────────────────────────────────────────────────────────

class PlayerCreate(BaseModel):
    team_id: Optional[UUID] = None
    name: str = Field(..., min_length=2, max_length=100)
    jersey_number: Optional[int] = None
    role: str = Field(..., description="Batsman|Bowler|All-rounder|WK-Batsman")
    batting_style: Optional[str] = None
    bowling_style: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    photo_url: Optional[str] = None


class PlayerOut(BaseModel):
    id: UUID
    team_id: Optional[UUID]
    name: str
    jersey_number: Optional[int]
    role: str
    batting_style: Optional[str]
    bowling_style: Optional[str]
    nationality: Optional[str]
    photo_url: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class PlayerUpdate(BaseModel):
    team_id: Optional[UUID] = None
    jersey_number: Optional[int] = None
    role: Optional[str] = None
    batting_style: Optional[str] = None
    bowling_style: Optional[str] = None
    photo_url: Optional[str] = None


# ─── Match Schemas ────────────────────────────────────────────────────────────

