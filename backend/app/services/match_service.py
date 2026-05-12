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

        over_ball = round(over_number + ball_in_over / 10, 1)

        ball_event = BallEvent(
            match_id=data.match_id,
            innings=innings,
            over_number=over_number,
            ball_number=total_balls,
            over_ball=over_ball,
            batter_id=data.batter_id or match.striker_id,
            bowler_id=data.bowler_id or match.current_bowler_id,
            fielder_id=data.fielder_id,
            runs_off_bat=data.runs_off_bat,
            extras=data.extras,
            total_runs=total_runs_for_ball,
            event_type=data.event_type,
            is_wicket=data.is_wicket,
            wicket_type=data.wicket_type,
            dismissed_player_id=data.dismissed_player_id,
            shot_type=data.shot_type,
            pitch_x=data.pitch_x,
            pitch_y=data.pitch_y,
            wagon_x=data.wagon_x,
            wagon_y=data.wagon_y,
            score_at_ball=match.inn1_score if innings == 1 else match.inn2_score,
            wickets_at_ball=match.inn1_wickets if innings == 1 else match.inn2_wickets,
        )
        db.add(ball_event)
        await db.flush()
        await db.refresh(ball_event)

        # Check innings/match end
        await MatchService._check_match_state(db, match)

        # Update Redis state
        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(data.match_id), state.model_dump())

        # Update over summary in Redis
        ball_desc = _format_ball_desc(data)
        await cache.push_to_over_summary(str(data.match_id), innings, over_number, ball_desc)

        # Publish to Kafka (async, non-blocking failure)
        try:
            kafka_event = build_ball_event_kafka(str(data.match_id), {
                **ball_event.__dict__,
                "timestamp": ball_event.timestamp.isoformat(),
            })
            await send_kafka_event(settings.KAFKA_TOPIC_MATCH_EVENTS, kafka_event, key=str(data.match_id))
        except Exception:
            pass  # Kafka failure should not break the scoring

        # Broadcast via WebSocket
        await ws_manager.broadcast_to_match(str(data.match_id), {
            "type": "BALL_UPDATE",
            "match_id": str(data.match_id),
            "data": state.model_dump(),
            "ball": {
                "runs": data.runs_off_bat,
                "extras": data.extras,
                "is_wicket": data.is_wicket,
                "event_type": data.event_type.value,
                "over_ball": over_ball,
                "description": ball_desc,
            },
            "timestamp": datetime.utcnow().isoformat(),
        })

        return ball_event

    @staticmethod
    async def undo_last_ball(db: AsyncSession, match_id: UUID, cache: RedisCache) -> dict:
        """Remove the last ball event and rollback score."""
        match = await MatchService.get_match(db, match_id)

        result = await db.execute(
            select(BallEvent)
            .where(BallEvent.match_id == match_id)
            .order_by(BallEvent.ball_number.desc())
            .limit(1)
        )
        last_ball = result.scalar_one_or_none()
        if not last_ball:
            raise HTTPException(status_code=400, detail="No ball events to undo")

        innings = last_ball.innings
        if innings == 1:
            match.inn1_score -= last_ball.total_runs
            if last_ball.is_wicket:
                match.inn1_wickets -= 1
            match.inn1_extras -= last_ball.extras
            is_legal = last_ball.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]
            if is_legal:
                # Recalculate overs
                result2 = await db.execute(
                    select(func.count(BallEvent.id)).where(
                        and_(
                            BallEvent.match_id == match_id,
                            BallEvent.innings == 1,
                            BallEvent.event_type.notin_([BallEventType.WIDE, BallEventType.NO_BALL]),
                        )
                    )
                )
                legal = max(0, (result2.scalar() or 1) - 1)
                match.inn1_overs = round(legal // 6 + (legal % 6) / 10, 1)
        else:
            match.inn2_score -= last_ball.total_runs
            if last_ball.is_wicket:
                match.inn2_wickets -= 1
            match.inn2_extras -= last_ball.extras

        await db.delete(last_ball)
        await db.flush()

        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(match_id), state.model_dump())

        await ws_manager.broadcast_to_match(str(match_id), {
            "type": "UNDO_BALL",
            "match_id": str(match_id),
            "data": state.model_dump(),
            "timestamp": datetime.utcnow().isoformat(),
        })

        return {"message": "Last ball undone successfully", "state": state.model_dump()}

    @staticmethod
    async def get_scorecard(db: AsyncSession, match_id: UUID) -> dict:
        match = await MatchService.get_match(db, match_id)

        result = await db.execute(
            select(BallEvent)
            .options(selectinload(BallEvent.batter), selectinload(BallEvent.bowler))
            .where(BallEvent.match_id == match_id)
            .order_by(BallEvent.ball_number)
        )
        balls = result.scalars().all()

        batting_stats: dict = {}
        bowling_stats: dict = {}

        for ball in balls:
            innings = ball.innings
            batter_key = (innings, str(ball.batter_id))
            bowler_key = (innings, str(ball.bowler_id))

            if batter_key not in batting_stats:
                batting_stats[batter_key] = {
                    "innings": innings,
                    "player_id": str(ball.batter_id),
                    "player_name": ball.batter.name if ball.batter else "Unknown",
                    "runs": 0, "balls": 0, "fours": 0, "sixes": 0, "out": False,
                    "how_out": None, "strike_rate": 0.0,
                }
            if ball.event_type not in [BallEventType.WIDE]:
                batting_stats[batter_key]["balls"] += 1
            batting_stats[batter_key]["runs"] += ball.runs_off_bat
            if ball.runs_off_bat == 4:
                batting_stats[batter_key]["fours"] += 1
            if ball.runs_off_bat == 6:
                batting_stats[batter_key]["sixes"] += 1
            if ball.is_wicket and ball.dismissed_player_id == ball.batter_id:
                batting_stats[batter_key]["out"] = True
                batting_stats[batter_key]["how_out"] = ball.wicket_type.value if ball.wicket_type else "out"

            if bowler_key not in bowling_stats and ball.bowler_id:
                bowling_stats[bowler_key] = {
                    "innings": innings,
                    "player_id": str(ball.bowler_id),
                    "player_name": ball.bowler.name if ball.bowler else "Unknown",
                    "overs": 0.0, "runs": 0, "wickets": 0, "wides": 0, "no_balls": 0,
                    "economy": 0.0, "_legal_balls": 0,
                }
            if ball.bowler_id:
                bs = bowling_stats[bowler_key]
                bs["runs"] += ball.total_runs
                if ball.is_wicket:
                    bs["wickets"] += 1
                if ball.event_type == BallEventType.WIDE:
                    bs["wides"] += 1
                elif ball.event_type == BallEventType.NO_BALL:
                    bs["no_balls"] += 1
                else:
                    bs["_legal_balls"] += 1
                legal = bs["_legal_balls"]
                bs["overs"] = round(legal // 6 + (legal % 6) / 10, 1)
                bs["economy"] = round(bs["runs"] / (legal / 6), 2) if legal > 0 else 0.0

        # Compute strike rates
        for stats in batting_stats.values():
            balls = stats["balls"]
            stats["strike_rate"] = round((stats["runs"] / balls) * 100, 2) if balls > 0 else 0.0

        return {
            "match": match,
            "batting": list(batting_stats.values()),
            "bowling": list(bowling_stats.values()),
        }

    @staticmethod
    async def _build_live_state(db: AsyncSession, match: Match) -> LiveMatchState:
        inn = match.current_innings
        score = match.inn1_score if inn == 1 else match.inn2_score
        wickets = match.inn1_wickets if inn == 1 else match.inn2_wickets
        overs = match.inn1_overs if inn == 1 else match.inn2_overs
        extras = match.inn1_extras if inn == 1 else match.inn2_extras

        target = match.target
        required_runs = None
        required_rr = None
        current_rr = None

        if overs > 0:
            overs_decimal = int(overs) + (overs % 1) * 10 / 6
            current_rr = round(score / overs_decimal, 2) if overs_decimal > 0 else 0.0

        if inn == 2 and target:
            required_runs = target - score
            overs_remaining = match.total_overs - (int(overs) + (overs % 1) * 10 / 6)
            required_rr = round(required_runs / overs_remaining, 2) if overs_remaining > 0 else 0.0

        # Fetch player names
        async def get_player_name(pid):
            if not pid:
                return None
            r = await db.execute(select(Player.name).where(Player.id == pid))
            return r.scalar_one_or_none()

        striker_name = await get_player_name(match.striker_id)
        non_striker_name = await get_player_name(match.non_striker_id)
        bowler_name = await get_player_name(match.current_bowler_id)

        return LiveMatchState(
            match_id=str(match.id),
            status=match.status.value,
            innings=inn,
            score=score,
            wickets=wickets,
            overs=overs,
            extras=extras,
            target=target,
            required_runs=required_runs,
            required_rr=required_rr,
            current_rr=current_rr,
            striker_name=striker_name,
            non_striker_name=non_striker_name,
            bowler_name=bowler_name,
        )

    @staticmethod
    async def _check_match_state(db: AsyncSession, match: Match):
        """Check if innings or match should end."""
        total_overs = match.total_overs
        max_wickets = 10

        inn = match.current_innings
        if inn == 1:
            score = match.inn1_score
            wickets = match.inn1_wickets
            overs = match.inn1_overs
        else:
            score = match.inn2_score
            wickets = match.inn2_wickets
            overs = match.inn2_overs

        overs_done = int(overs) + round(overs % 1 * 10) / 6
        inn_over = round(overs_done, 2)

        end_innings = (
            wickets >= max_wickets
            or inn_over >= total_overs
            or (inn == 2 and match.target and score >= match.target)
        )

        if end_innings and inn == 1:
            match.current_innings = 2
            match.target = match.inn1_score + 1
        elif end_innings and inn == 2:
            match.status = MatchStatus.COMPLETED
            if match.target and score >= match.target:
                match.winner_id = match.batting_team_id
                runs_diff = score - (match.target - 1)
                match.result_description = f"Won by {10 - wickets} wickets"
            else:
                # Team 1 wins (bowling team)
                team1_id = match.team1_id
                team2_id = match.team2_id
                batting_tid = match.batting_team_id
                match.winner_id = team2_id if batting_tid == team1_id else team1_id
                match.result_description = f"Won by {match.target - 1 - score} runs"


def _format_ball_desc(data: BallEventCreate) -> str:
    if data.is_wicket:
        return "W"
    if data.event_type == BallEventType.WIDE:
        return "Wd"
    if data.event_type == BallEventType.NO_BALL:
        return f"Nb+{data.runs_off_bat}"
    if data.event_type == BallEventType.LEG_BYE:
        return f"Lb{data.extras}"
    return str(data.runs_off_bat)
