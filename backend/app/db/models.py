import uuid
from datetime import datetime, timezone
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
    SCORER = "scorer"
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
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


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
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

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
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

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
    assigned_scorer_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    striker_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    non_striker_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    current_bowler_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)

    # Result
    winner_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    result_description: Mapped[Optional[str]] = mapped_column(String(200))
    target: Mapped[Optional[int]] = mapped_column(Integer)
    total_overs: Mapped[int] = mapped_column(Integer, default=20)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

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
    bowler_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"))
    fielder_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)

    runs_off_bat: Mapped[int] = mapped_column(Integer, default=0)
    extras: Mapped[int] = mapped_column(Integer, default=0)
    total_runs: Mapped[int] = mapped_column(Integer, default=0)

    event_type: Mapped[BallEventType] = mapped_column(Enum(BallEventType), default=BallEventType.NORMAL)
    is_wicket: Mapped[bool] = mapped_column(Boolean, default=False)
    wicket_type: Mapped[Optional[WicketType]] = mapped_column(Enum(WicketType), nullable=True)
    dismissed_player_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)

    shot_type: Mapped[Optional[str]] = mapped_column(String(50))  # cover_drive, pull, etc.
    pitch_x: Mapped[Optional[float]] = mapped_column(Float)  # pitch map x
    pitch_y: Mapped[Optional[float]] = mapped_column(Float)  # pitch map y
    wagon_x: Mapped[Optional[float]] = mapped_column(Float)  # wagon wheel x
    wagon_y: Mapped[Optional[float]] = mapped_column(Float)  # wagon wheel y

    # Scorecard snapshot at this point
    score_at_ball: Mapped[int] = mapped_column(Integer, default=0)
    wickets_at_ball: Mapped[int] = mapped_column(Integer, default=0)

    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    match: Mapped["Match"] = relationship("Match", back_populates="ball_events")
    batter: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[batter_id])
    bowler: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[bowler_id])

    __table_args__ = (
        Index("ix_ball_events_match_innings", "match_id", "innings"),
        Index("ix_ball_events_match_ball_number", "match_id", "innings", "ball_number"), # Optimization: Fast chronological fetch
        Index("ix_ball_events_batter", "batter_id"),
        Index("ix_ball_events_bowler", "bowler_id"),
        Index("ix_ball_events_timestamp", "timestamp"),
    )


# ─── Commentary ──────────────────────────────────────────────────────────────

class Commentary(Base):
    __tablename__ = "commentary"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    ball_event_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("ball_events.id"), nullable=True)
    over_ball: Mapped[Optional[float]] = mapped_column(Float)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    commentary_type: Mapped[str] = mapped_column(String(50), default="ball")  # ball, over, match, milestone
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    match: Mapped["Match"] = relationship("Match", back_populates="commentary_list")

    __table_args__ = (Index("ix_commentary_match_id", "match_id"),)


# ─── Prediction ──────────────────────────────────────────────────────────────

class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    ball_event_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("ball_events.id"), nullable=True)

    team1_win_prob: Mapped[float] = mapped_column(Float, default=0.5)
    team2_win_prob: Mapped[float] = mapped_column(Float, default=0.5)

    # Input features
    score: Mapped[int] = mapped_column(Integer, default=0)
    wickets: Mapped[int] = mapped_column(Integer, default=0)
    overs: Mapped[float] = mapped_column(Float, default=0.0)
    target: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_rr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    required_rr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    model_version: Mapped[str] = mapped_column(String(50), default="v1.0")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    match: Mapped["Match"] = relationship("Match", back_populates="predictions")

    __table_args__ = (Index("ix_predictions_match_id", "match_id"),)


# ─── Transactional Outbox ───────────────────────────────────────────────────

class OutboxStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


class OutboxEvent(Base):
    __tablename__ = "outbox_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic: Mapped[str] = mapped_column(String(100), nullable=False)
    event_key: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[OutboxStatus] = mapped_column(Enum(OutboxStatus), default=OutboxStatus.PENDING)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        Index("ix_outbox_events_status", "status"),
        Index("ix_outbox_events_created_at", "created_at"),
    )


# ─── Audit Log ──────────────────────────────────────────────────────────────

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    username: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("ix_audit_logs_user_id", "user_id"),
        Index("ix_audit_logs_action", "action"),
        Index("ix_audit_logs_timestamp", "timestamp"),
    )


# ─── Series / Tournament ──────────────────────────────────────────────────────

class SeriesStatus(str, enum.Enum):
    UPCOMING = "upcoming"
    ONGOING = "ongoing"
    COMPLETED = "completed"


class Series(Base):
    __tablename__ = "series"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    short_name: Mapped[Optional[str]] = mapped_column(String(50))
    season: Mapped[Optional[str]] = mapped_column(String(20))  # e.g. "2025"
    format: Mapped[MatchFormat] = mapped_column(Enum(MatchFormat), default=MatchFormat.T20)
    status: Mapped[SeriesStatus] = mapped_column(Enum(SeriesStatus), default=SeriesStatus.UPCOMING)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    host_country: Mapped[Optional[str]] = mapped_column(String(100))
    total_matches: Mapped[int] = mapped_column(Integer, default=0)
    description: Mapped[Optional[str]] = mapped_column(Text)
    logo_url: Mapped[Optional[str]] = mapped_column(String(512))
    champion_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    runner_up_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    series_matches: Mapped[List["SeriesMatch"]] = relationship("SeriesMatch", back_populates="series")
    tournament_records: Mapped[List["TournamentRecord"]] = relationship("TournamentRecord", back_populates="series")
    player_stats: Mapped[List["PlayerTournamentStat"]] = relationship("PlayerTournamentStat", back_populates="series")
    champion: Mapped[Optional["Team"]] = relationship("Team", foreign_keys=[champion_id])
    runner_up: Mapped[Optional["Team"]] = relationship("Team", foreign_keys=[runner_up_id])

    __table_args__ = (
        Index("ix_series_status", "status"),
    )


class SeriesMatch(Base):
    __tablename__ = "series_matches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    series_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("series.id"), nullable=False)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    match_number: Mapped[Optional[int]] = mapped_column(Integer)  # e.g. 1st ODI, 2nd Test

    series: Mapped["Series"] = relationship("Series", back_populates="series_matches")
    match: Mapped["Match"] = relationship("Match")

    __table_args__ = (
        Index("ix_series_matches_series_id", "series_id"),
    )


# ─── Partnership ─────────────────────────────────────────────────────────────

class Partnership(Base):
    __tablename__ = "partnerships"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    innings: Mapped[int] = mapped_column(Integer, nullable=False)
    wicket_number: Mapped[int] = mapped_column(Integer, nullable=False)  # e.g. 1st wicket partnership
    batsman1_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    batsman2_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    runs: Mapped[int] = mapped_column(Integer, default=0)
    balls: Mapped[int] = mapped_column(Integer, default=0)
    batsman1_runs: Mapped[int] = mapped_column(Integer, default=0)
    batsman2_runs: Mapped[int] = mapped_column(Integer, default=0)
    start_over_ball: Mapped[Optional[float]] = mapped_column(Float)
    end_over_ball: Mapped[Optional[float]] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    match: Mapped["Match"] = relationship("Match")
    batsman1: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[batsman1_id])
    batsman2: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[batsman2_id])

    __table_args__ = (
        Index("ix_partnerships_match_id", "match_id"),
    )


# ─── Fall of Wickets ─────────────────────────────────────────────────────────

class FallOfWicket(Base):
    __tablename__ = "fall_of_wickets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    innings: Mapped[int] = mapped_column(Integer, nullable=False)
    wicket_number: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-10
    score_at_fall: Mapped[int] = mapped_column(Integer, default=0)
    over_ball: Mapped[Optional[float]] = mapped_column(Float)
    player_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    wicket_type: Mapped[Optional[str]] = mapped_column(String(50))
    bowler_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    fielder_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    match: Mapped["Match"] = relationship("Match")
    player: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[player_id])
    bowler: Mapped[Optional["Player"]] = relationship("Player", foreign_keys=[bowler_id])

    __table_args__ = (
        Index("ix_fow_match_innings", "match_id", "innings"),
    )


# ─── Player Career Stats (aggregated cache) ───────────────────────────────────

class PlayerCareerStats(Base):
    __tablename__ = "player_career_stats"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    player_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=False, unique=True)

    # Batting
    bat_matches: Mapped[int] = mapped_column(Integer, default=0)
    bat_innings: Mapped[int] = mapped_column(Integer, default=0)
    bat_runs: Mapped[int] = mapped_column(Integer, default=0)
    bat_balls: Mapped[int] = mapped_column(Integer, default=0)
    bat_fours: Mapped[int] = mapped_column(Integer, default=0)
    bat_sixes: Mapped[int] = mapped_column(Integer, default=0)
    bat_fifties: Mapped[int] = mapped_column(Integer, default=0)
    bat_hundreds: Mapped[int] = mapped_column(Integer, default=0)
    bat_not_outs: Mapped[int] = mapped_column(Integer, default=0)
    bat_highest: Mapped[int] = mapped_column(Integer, default=0)

    # Bowling
    bowl_matches: Mapped[int] = mapped_column(Integer, default=0)
    bowl_innings: Mapped[int] = mapped_column(Integer, default=0)
    bowl_balls: Mapped[int] = mapped_column(Integer, default=0)
    bowl_runs: Mapped[int] = mapped_column(Integer, default=0)
    bowl_wickets: Mapped[int] = mapped_column(Integer, default=0)
    bowl_five_wickets: Mapped[int] = mapped_column(Integer, default=0)
    bowl_best_wickets: Mapped[int] = mapped_column(Integer, default=0)
    bowl_best_runs: Mapped[int] = mapped_column(Integer, default=0)

    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    player: Mapped["Player"] = relationship("Player")

    __table_args__ = (
        Index("ix_player_career_stats_player_id", "player_id"),
    )


# ─── Player Tournament Stats ──────────────────────────────────────────────────

class PlayerTournamentStat(Base):
    __tablename__ = "player_tournament_stats"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    player_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=False)
    series_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("series.id"), nullable=False)

    # Batting
    runs: Mapped[int] = mapped_column(Integer, default=0)
    balls: Mapped[int] = mapped_column(Integer, default=0)
    average: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    strike_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fours: Mapped[int] = mapped_column(Integer, default=0)
    sixes: Mapped[int] = mapped_column(Integer, default=0)
    
    # Bowling
    wickets: Mapped[int] = mapped_column(Integer, default=0)
    economy: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bowling_average: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Fielding
    catches: Mapped[int] = mapped_column(Integer, default=0)
    stumpings: Mapped[int] = mapped_column(Integer, default=0)

    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    player: Mapped["Player"] = relationship("Player")
    series: Mapped["Series"] = relationship("Series", back_populates="player_stats")

    __table_args__ = (
        Index("ix_player_tourney_stats_player_series", "player_id", "series_id", unique=True),
    )


# ─── Tournament Records ───────────────────────────────────────────────────────

class TournamentRecord(Base):
    __tablename__ = "tournament_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    series_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("series.id"), nullable=False)
    
    record_type: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., 'highest_score', 'best_bowling', 'most_sixes'
    player_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("players.id"), nullable=True)
    team_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    
    record_value: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., '100*', '4/15', '30'
    description: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    series: Mapped["Series"] = relationship("Series", back_populates="tournament_records")
    player: Mapped[Optional["Player"]] = relationship("Player")
    team: Mapped[Optional["Team"]] = relationship("Team")

    __table_args__ = (
        Index("ix_tournament_records_series_type", "series_id", "record_type"),
    )
