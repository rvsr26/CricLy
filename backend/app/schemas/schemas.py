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

class MatchCreate(BaseModel):
    title: str = Field(..., max_length=200)
    team1_id: UUID
    team2_id: UUID
    venue: Optional[str] = None
    city: Optional[str] = None
    format: MatchFormat = MatchFormat.T20
    start_time: Optional[datetime] = None
    total_overs: int = 20


class MatchOut(BaseModel):
    id: UUID
    title: str
    team1_id: UUID
    team2_id: UUID
    venue: Optional[str]
    city: Optional[str]
    format: MatchFormat
    status: MatchStatus
    start_time: Optional[datetime]
    toss_winner_id: Optional[UUID]
    toss_decision: Optional[str]
    batting_team_id: Optional[UUID]
    inn1_score: int
    inn1_wickets: int
    inn1_overs: float
    inn1_extras: int
    inn2_score: int
    inn2_wickets: int
    inn2_overs: float
    inn2_extras: int
    current_innings: int
    striker_id: Optional[UUID]
    non_striker_id: Optional[UUID]
    current_bowler_id: Optional[UUID]
    winner_id: Optional[UUID]
    result_description: Optional[str]
    target: Optional[int]
    total_overs: int
    team1: Optional[TeamOut] = None
    team2: Optional[TeamOut] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MatchUpdate(BaseModel):
    title: Optional[str] = None
    venue: Optional[str] = None
    status: Optional[MatchStatus] = None
    toss_winner_id: Optional[UUID] = None
    toss_decision: Optional[str] = None
    batting_team_id: Optional[UUID] = None
    striker_id: Optional[UUID] = None
    non_striker_id: Optional[UUID] = None
    current_bowler_id: Optional[UUID] = None
    result_description: Optional[str] = None
    winner_id: Optional[UUID] = None


class StartMatchRequest(BaseModel):
    toss_winner_id: UUID
    toss_decision: str  # bat/field
    batting_team_id: UUID
    striker_id: UUID
    non_striker_id: UUID
    current_bowler_id: UUID


# ─── Ball Event Schemas ───────────────────────────────────────────────────────

class BallEventCreate(BaseModel):
    match_id: UUID
    innings: int
    batter_id: Optional[UUID] = None
    bowler_id: Optional[UUID] = None
    fielder_id: Optional[UUID] = None
    runs_off_bat: int = Field(default=0, ge=0, le=6)
    extras: int = Field(default=0, ge=0)
    event_type: BallEventType = BallEventType.NORMAL
    is_wicket: bool = False
    wicket_type: Optional[WicketType] = None
    dismissed_player_id: Optional[UUID] = None
    shot_type: Optional[str] = None
    pitch_x: Optional[float] = None
    pitch_y: Optional[float] = None
    wagon_x: Optional[float] = None
    wagon_y: Optional[float] = None


class BallEventOut(BaseModel):
    id: UUID
    match_id: UUID
    innings: int
    over_number: int
    ball_number: int
    over_ball: float
    batter_id: Optional[UUID]
    bowler_id: Optional[UUID]
    runs_off_bat: int
    extras: int
    total_runs: int
    event_type: BallEventType
    is_wicket: bool
    wicket_type: Optional[WicketType]
    dismissed_player_id: Optional[UUID]
    shot_type: Optional[str]
    score_at_ball: int
    wickets_at_ball: int
    timestamp: datetime

    model_config = {"from_attributes": True}


# ─── Commentary Schemas ───────────────────────────────────────────────────────

class CommentaryCreate(BaseModel):
    match_id: UUID
    ball_event_id: Optional[UUID] = None
    over_ball: Optional[float] = None
    text: str = Field(..., min_length=1, max_length=2000)
    is_ai_generated: bool = False
    commentary_type: str = "ball"


class CommentaryOut(BaseModel):
    id: UUID
    match_id: UUID
    ball_event_id: Optional[UUID]
    over_ball: Optional[float]
    text: str
    is_ai_generated: bool
    commentary_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Prediction Schemas ───────────────────────────────────────────────────────

class PredictionOut(BaseModel):
    id: UUID
    match_id: UUID
    team1_win_prob: float
    team2_win_prob: float
    score: int
    wickets: int
    overs: float
    target: Optional[int]
    current_rr: Optional[float]
    required_rr: Optional[float]
    model_version: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Live State Schema (Redis) ────────────────────────────────────────────────

class LiveMatchState(BaseModel):
    match_id: str
    status: str
    innings: int
    score: int
    wickets: int
    overs: float
    extras: int
    target: Optional[int] = None
    required_runs: Optional[int] = None
    required_rr: Optional[float] = None
    current_rr: Optional[float] = None
    team1_win_prob: float = 0.5
    team2_win_prob: float = 0.5
    striker_name: Optional[str] = None
    striker_runs: int = 0
    striker_balls: int = 0
    non_striker_name: Optional[str] = None
    non_striker_runs: int = 0
    non_striker_balls: int = 0
    bowler_name: Optional[str] = None
    bowler_wickets: int = 0
    bowler_runs: int = 0
    bowler_overs: float = 0.0
    last_ball: Optional[str] = None
    over_summary: List[str] = []
    last_commentary: Optional[str] = None


# ─── Analytics Schemas ────────────────────────────────────────────────────────

class BatterAnalytics(BaseModel):
    player_id: UUID
    player_name: str
    matches: int
    runs: int
    balls: int
    fours: int
    sixes: int
    fifties: int
    hundreds: int
    average: float
    strike_rate: float
    boundary_pct: float
    dot_ball_pct: float


class BowlerAnalytics(BaseModel):
    player_id: UUID
    player_name: str
    matches: int
    overs: float
    runs: int
    wickets: int
    economy: float
    average: float
    strike_rate: float
    best_bowling: str


class MatchScorecardOut(BaseModel):
    match: MatchOut
    batting_scorecard: List[dict]
    bowling_scorecard: List[dict]
    fall_of_wickets: List[dict]


# ─── WebSocket Message Schemas ────────────────────────────────────────────────

class WSMessage(BaseModel):
    type: str  # BALL_UPDATE | SCORE_UPDATE | COMMENTARY | PREDICTION | MATCH_END
    match_id: str
    data: dict
    timestamp: str


# ─── Pagination ───────────────────────────────────────────────────────────────

class PaginatedResponse(BaseModel):
    items: List
    total: int
    page: int
    size: int
    pages: int

# improve inline documentation in schemas.py (2026-05-13 18:13:54 +0530)
