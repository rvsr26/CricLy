import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    String, Integer, Float, Boolean, Text, DateTime, Enum, ForeignKey,
    JSON, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import enum
from app.db.session import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class MatchStatus(str, enum.Enum):
    UPCOMING = "upcoming"
    LIVE = "live"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class MatchFormat(str, enum.Enum):
    T20 = "T20"
    ODI = "ODI"
    TEST = "TEST"
    T10 = "T10"


class BallEventType(str, enum.Enum):
    NORMAL = "normal"
    WIDE = "wide"
    NO_BALL = "no_ball"
    LEG_BYE = "leg_bye"
    BYE = "bye"
    WICKET = "wicket"


class WicketType(str, enum.Enum):
    BOWLED = "bowled"
    CAUGHT = "caught"
    LBW = "lbw"
    RUN_OUT = "run_out"
    STUMPED = "stumped"
    HIT_WICKET = "hit_wicket"
    RETIRED_HURT = "retired_hurt"


# ─── User ────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.VIEWER)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── Team ────────────────────────────────────────────────────────────────────

class Team(Base):
    __tablename__ = "teams"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    short_name: Mapped[str] = mapped_column(String(10), nullable=False)
    city: Mapped[Optional[str]] = mapped_column(String(100))
    logo_url: Mapped[Optional[str]] = mapped_column(String(512))
    primary_color: Mapped[Optional[str]] = mapped_column(String(20))
    secondary_color: Mapped[Optional[str]] = mapped_column(String(20))
    home_ground: Mapped[Optional[str]] = mapped_column(String(200))
    founded_year: Mapped[Optional[int]] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    players: Mapped[List["Player"]] = relationship("Player", back_populates="team")


# ─── Player ──────────────────────────────────────────────────────────────────

class Player(Base):
    __tablename__ = "players"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    jersey_number: Mapped[Optional[int]] = mapped_column(Integer)
    role: Mapped[str] = mapped_column(String(50))  # Batsman, Bowler, All-rounder, WK
    batting_style: Mapped[Optional[str]] = mapped_column(String(50))
    bowling_style: Mapped[Optional[str]] = mapped_column(String(100))
    nationality: Mapped[Optional[str]] = mapped_column(String(50))
    date_of_birth: Mapped[Optional[datetime]] = mapped_column(DateTime)
    photo_url: Mapped[Optional[str]] = mapped_column(String(512))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    team: Mapped[Optional["Team"]] = relationship("Team", back_populates="players")

    __table_args__ = (
        Index("ix_players_team_id", "team_id"),
        Index("ix_players_name", "name"),
    )


# ─── Match ───────────────────────────────────────────────────────────────────

class Match(Base):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    team1_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=False)
    team2_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=False)
    venue: Mapped[Optional[str]] = mapped_column(String(200))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    format: Mapped[MatchFormat] = mapped_column(Enum(MatchFormat), default=MatchFormat.T20)
    status: Mapped[MatchStatus] = mapped_column(Enum(MatchStatus), default=MatchStatus.UPCOMING)
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Toss
    toss_winner_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    toss_decision: Mapped[Optional[str]] = mapped_column(String(10))  # bat/field

    # Innings 1
    batting_team_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    inn1_score: Mapped[int] = mapped_column(Integer, default=0)
    inn1_wickets: Mapped[int] = mapped_column(Integer, default=0)
    inn1_overs: Mapped[float] = mapped_column(Float, default=0.0)
    inn1_extras: Mapped[int] = mapped_column(Integer, default=0)

    # Innings 2
    inn2_score: Mapped[int] = mapped_column(Integer, default=0)
    inn2_wickets: Mapped[int] = mapped_column(Integer, default=0)
    inn2_overs: Mapped[float] = mapped_column(Float, default=0.0)
    inn2_extras: Mapped[int] = mapped_column(Integer, default=0)

    # Current state
    current_innings: Mapped[int] = mapped_column(Integer, default=1)
    striker_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    non_striker_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    current_bowler_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)

    # Result
    winner_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    result_description: Mapped[Optional[str]] = mapped_column(String(200))
    target: Mapped[Optional[int]] = mapped_column(Integer)
    total_overs: Mapped[int] = mapped_column(Integer, default=20)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    team1: Mapped["Team"] = relationship("Team", foreign_keys=[team1_id])
    team2: Mapped["Team"] = relationship("Team", foreign_keys=[team2_id])
    ball_events: Mapped[List["BallEvent"]] = relationship("BallEvent", back_populates="match", order_by="BallEvent.ball_number")
    commentary_list: Mapped[List["Commentary"]] = relationship("Commentary", back_populates="match")
    predictions: Mapped[List["Prediction"]] = relationship("Prediction", back_populates="match")

    __table_args__ = (
        Index("ix_matches_status", "status"),
        Index("ix_matches_start_time", "start_time"),
    )


# ─── BallEvent ───────────────────────────────────────────────────────────────

class BallEvent(Base):
    __tablename__ = "ball_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    innings: Mapped[int] = mapped_column(Integer, nullable=False)
    over_number: Mapped[int] = mapped_column(Integer, nullable=False)
    ball_number: Mapped[int] = mapped_column(Integer, nullable=False)  # absolute ball count
    over_ball: Mapped[float] = mapped_column(Float)  # e.g. 15.2

    batter_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"))

# add test suite coverage details for models.py (2026-05-06 18:35:42 +0530)
