import math
from datetime import datetime
from typing import Optional, List, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from app.db.models import (
    Match, Team, Player, BallEvent, Commentary, Prediction,
    MatchStatus, BallEventType, MatchFormat
)
from app.schemas.schemas import (
    MatchCreate, MatchUpdate, BallEventCreate, StartMatchRequest,
    CommentaryCreate, LiveMatchState
)
from app.redis.client import RedisCache
from app.kafka.producer import send_kafka_event, build_ball_event_kafka
from app.core.config import settings
from app.websockets.manager import ws_manager


class MatchService:

    @staticmethod
    async def create_match(db: AsyncSession, data: MatchCreate) -> Match:
        # Verify teams exist
        for tid in [data.team1_id, data.team2_id]:
            result = await db.execute(select(Team).where(Team.id == tid))
            if not result.scalar_one_or_none():
                raise HTTPException(status_code=404, detail=f"Team {tid} not found")

        match = Match(**data.model_dump())
        db.add(match)
        await db.flush()
        await db.refresh(match)
        return match

    @staticmethod
    async def get_match(db: AsyncSession, match_id: UUID) -> Match:
        result = await db.execute(
            select(Match)
            .options(selectinload(Match.team1), selectinload(Match.team2))
            .where(Match.id == match_id)
        )
        match = result.scalar_one_or_none()
        if not match:
            raise HTTPException(status_code=404, detail="Match not found")
        return match

    @staticmethod
    async def list_matches(
        db: AsyncSession,
        status: Optional[MatchStatus] = None,
        page: int = 1,
        size: int = 20,
    ) -> Tuple[List[Match], int]:
        query = select(Match).options(selectinload(Match.team1), selectinload(Match.team2))
        count_query = select(func.count(Match.id))

        if status:
            query = query.where(Match.status == status)
            count_query = count_query.where(Match.status == status)

        query = query.order_by(Match.start_time.desc()).offset((page - 1) * size).limit(size)

        result = await db.execute(query)
        total_result = await db.execute(count_query)
        return result.scalars().all(), total_result.scalar()

    @staticmethod
    async def start_match(db: AsyncSession, match_id: UUID, data: StartMatchRequest, cache: RedisCache) -> Match:
        match = await MatchService.get_match(db, match_id)
        if match.status != MatchStatus.UPCOMING:
            raise HTTPException(status_code=400, detail="Match is not in UPCOMING state")

        match.status = MatchStatus.LIVE
        match.toss_winner_id = data.toss_winner_id
        match.toss_decision = data.toss_decision
        match.batting_team_id = data.batting_team_id
        match.striker_id = data.striker_id
        match.non_striker_id = data.non_striker_id
        match.current_bowler_id = data.current_bowler_id
        match.start_time = datetime.utcnow()
        match.current_innings = 1

        await db.flush()
        await db.refresh(match)

        # Initialize Redis state
        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(match_id), state.model_dump())

        # Broadcast via WebSocket
        await ws_manager.broadcast_to_match(str(match_id), {
            "type": "MATCH_START",
            "match_id": str(match_id),
            "data": state.model_dump(),
            "timestamp": datetime.utcnow().isoformat(),
        })

        return match

    @staticmethod
    async def add_ball_event(
        db: AsyncSession,
        data: BallEventCreate,
        cache: RedisCache,
    ) -> BallEvent:
        match = await MatchService.get_match(db, data.match_id)
        if match.status != MatchStatus.LIVE:
            raise HTTPException(status_code=400, detail="Match is not LIVE")

        # Determine ball counters
        innings = data.innings
        result = await db.execute(
            select(func.count(BallEvent.id)).where(
                and_(
                    BallEvent.match_id == data.match_id,
                    BallEvent.innings == innings,
                    BallEvent.event_type != BallEventType.WIDE,
                    BallEvent.event_type != BallEventType.NO_BALL,
                )
            )
        )
        legal_balls = result.scalar() or 0
        over_number = legal_balls // 6
        ball_in_over = legal_balls % 6

        # Count all balls (for ball_number)
        result = await db.execute(
            select(func.count(BallEvent.id)).where(
                and_(BallEvent.match_id == data.match_id, BallEvent.innings == innings)
            )
        )
        total_balls = result.scalar() or 0

        total_runs_for_ball = data.runs_off_bat + data.extras

        # Update match score
        is_legal = data.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]
        if innings == 1:
            match.inn1_score += total_runs_for_ball
            if data.is_wicket:
                match.inn1_wickets += 1
            if data.extras:
                match.inn1_extras += data.extras
            if is_legal:
                new_legal = legal_balls + 1
                match.inn1_overs = round(new_legal // 6 + (new_legal % 6) / 10, 1)
        else:
            match.inn2_score += total_runs_for_ball
            if data.is_wicket:
                match.inn2_wickets += 1
            if data.extras:
                match.inn2_extras += data.extras
            if is_legal:
                new_legal = legal_balls + 1
                match.inn2_overs = round(new_legal // 6 + (new_legal % 6) / 10, 1)


# format code in match_service.py with Prettier (2026-05-08 18:49:59 +0530)
