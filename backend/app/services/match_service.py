import math
from datetime import datetime, timezone
from typing import Optional, List, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from app.db.models import (
    Match, Team, Player, BallEvent, Commentary, Prediction, OutboxEvent, OutboxStatus,
    MatchStatus, BallEventType, WicketType,
    Partnership, FallOfWicket, PlayerCareerStats
)
from app.schemas.schemas import (
    MatchCreate, MatchUpdate, BallEventCreate, StartMatchRequest,
    CommentaryCreate, LiveMatchState
)
from app.redis.client import RedisCache
from app.kafka.producer import build_ball_event_kafka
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
        match.start_time = datetime.now(timezone.utc)
        match.current_innings = 1

        await db.flush()
        await db.refresh(match)

        # Initialize Redis state
        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(match_id), state.model_dump())

        # WebSocket Broadcast is now handled asynchronously via Kafka consumers to enforce Event-Driven CQRS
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

        innings = data.innings
        is_legal = data.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]

        # Count existing legal balls in this innings
        result = await db.execute(
            select(func.count(BallEvent.id)).where(
                and_(
                    BallEvent.match_id == data.match_id,
                    BallEvent.innings == innings,
                    BallEvent.event_type.notin_([BallEventType.WIDE, BallEventType.NO_BALL]),
                )
            )
        )
        legal_balls_before = result.scalar() or 0

        # Total legal balls after this delivery if legal
        legal_balls_after = legal_balls_before + (1 if is_legal else 0)

        # Calculate human over notation (e.g., 0.1 for 1st legal ball, 1.0 for 6th)
        if is_legal:
            over_number = (legal_balls_after - 1) // 6
            ball_in_over = ((legal_balls_after - 1) % 6) + 1
            over_ball = round(over_number + (ball_in_over / 10 if ball_in_over < 6 else 1.0), 1)
        else:
            over_number = legal_balls_before // 6
            ball_in_over = legal_balls_before % 6
            over_ball = round(over_number + ball_in_over / 10, 1)

        # Total balls for ordering
        result_total = await db.execute(
            select(func.count(BallEvent.id)).where(
                and_(BallEvent.match_id == data.match_id, BallEvent.innings == innings)
            )
        )
        total_balls = result_total.scalar() or 0

        total_runs_for_ball = data.runs_off_bat + data.extras

        # Update Match score and overs
        if innings == 1:
            match.inn1_score += total_runs_for_ball
            if data.is_wicket:
                match.inn1_wickets += 1
            if data.extras:
                match.inn1_extras += data.extras
            if is_legal:
                match.inn1_overs = over_ball
        else:
            match.inn2_score += total_runs_for_ball
            if data.is_wicket:
                match.inn2_wickets += 1
            if data.extras:
                match.inn2_extras += data.extras
            if is_legal:
                match.inn2_overs = over_ball

        # Strike Rotation Logic
        # Swap striker if runs off bat or relevant extras are odd
        runs_for_rotation = data.runs_off_bat
        if data.event_type in [BallEventType.BYE, BallEventType.LEG_BYE]:
            runs_for_rotation += data.extras
        
        rotate_strike = (runs_for_rotation % 2 != 0)
        over_completed = (is_legal and legal_balls_after % 6 == 0)

        # If odd runs AND over completed, they swap twice = net zero swap
        if rotate_strike ^ over_completed:
            match.striker_id, match.non_striker_id = match.non_striker_id, match.striker_id

        current_score = match.inn1_score if innings == 1 else match.inn2_score
        current_wickets = match.inn1_wickets if innings == 1 else match.inn2_wickets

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
            score_at_ball=current_score,
            wickets_at_ball=current_wickets,
        )
        db.add(ball_event)
        await db.flush()
        await db.refresh(ball_event)

        # Check match state transitions
        await MatchService._check_match_state(db, match)

        # Non-blocking Transactional Outbox for Kafka
        ball_desc = _format_ball_desc(data)
        kafka_payload = build_ball_event_kafka(str(data.match_id), {
            **ball_event.__dict__,
            "timestamp": ball_event.timestamp.isoformat() if ball_event.timestamp else datetime.now(timezone.utc).isoformat(),
        })
        outbox_event = OutboxEvent(
            topic=settings.KAFKA_TOPIC_MATCH_EVENTS,
            event_key=str(data.match_id),
            payload=kafka_payload,
            status=OutboxStatus.PENDING,
        )
        db.add(outbox_event)

        # Update Redis Cache synchronously
        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(data.match_id), state.model_dump())
        await cache.push_to_over_summary(str(data.match_id), innings, over_number, ball_desc)

        # Broadcast via WebSockets is now decoupled and handled by Kafka consumer (match.state / match.events)


        # Track partnership and fall of wicket
        await MatchService._update_partnership(db, match, ball_event, innings, over_ball)
        if data.is_wicket:
            await MatchService._record_fall_of_wicket(
                db, match, ball_event, innings, current_score, current_wickets, over_ball
            )

        return ball_event

    @staticmethod
    async def undo_last_ball(db: AsyncSession, match_id: UUID, cache: RedisCache) -> dict:
        """Remove the last ball event and recalculate complete match state."""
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
        await db.delete(last_ball)
        await db.flush()

        # Full recalculation from remaining balls for consistency
        result_balls = await db.execute(
            select(BallEvent)
            .where(and_(BallEvent.match_id == match_id, BallEvent.innings == innings))
            .order_by(BallEvent.ball_number)
        )
        remaining_balls = result_balls.scalars().all()

        total_runs = sum(b.total_runs for b in remaining_balls)
        wickets = sum(1 for b in remaining_balls if b.is_wicket)
        extras = sum(b.extras for b in remaining_balls)
        legal_count = sum(1 for b in remaining_balls if b.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL])

        if legal_count == 0:
            overs = 0.0
        else:
            ov = (legal_count - 1) // 6
            bl = ((legal_count - 1) % 6) + 1
            overs = round(ov + (bl / 10 if bl < 6 else 1.0), 1)

        if innings == 1:
            match.inn1_score = total_runs
            match.inn1_wickets = wickets
            match.inn1_extras = extras
            match.inn1_overs = overs
        else:
            match.inn2_score = total_runs
            match.inn2_wickets = wickets
            match.inn2_extras = extras
            match.inn2_overs = overs

        state = await MatchService._build_live_state(db, match)
        await cache.set_match_state(str(match_id), state.model_dump())

        # Undo broadcast is handled asynchronously by Kafka consumer where applicable, or we emit an explicit state refresh event here if needed.
        # However, for undo, it's safer to emit an outbox event. For now, since undo isn't in Kafka flow, we'll keep the synchronous broadcast for this administrative edge case, but we'll structure it correctly.
        await ws_manager.broadcast_to_match(str(match_id), {
            "type": "UNDO_BALL",
            "match_id": str(match_id),
            "data": state.model_dump(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        return {"message": "Last ball undone successfully", "state": state.model_dump()}

    @staticmethod
    async def get_all_ball_events(db: AsyncSession, match_id: UUID) -> List[BallEvent]:
        """Fetch all ball events for a match in chronological order."""
        result = await db.execute(
            select(BallEvent)
            .options(selectinload(BallEvent.batter), selectinload(BallEvent.bowler))
            .where(BallEvent.match_id == match_id)
            .order_by(BallEvent.ball_number)
        )
        return result.scalars().all()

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

            if batter_key not in batting_stats and ball.batter_id:
                batting_stats[batter_key] = {
                    "innings": innings,
                    "player_id": str(ball.batter_id),
                    "player_name": ball.batter.name if ball.batter else "Unknown",
                    "runs": 0, "balls": 0, "fours": 0, "sixes": 0, "out": False,
                    "how_out": None, "strike_rate": 0.0,
                }

            if ball.batter_id:
                if ball.event_type != BallEventType.WIDE:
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
                # EXCLUDE BYE and LEG_BYE extras from bowler's runs conceded!
                if ball.event_type in [BallEventType.BYE, BallEventType.LEG_BYE]:
                    bs["runs"] += ball.runs_off_bat
                else:
                    bs["runs"] += ball.total_runs

                # EXCLUDE non-bowler wickets (e.g. Run Out) from bowler's credit!
                if ball.is_wicket and ball.wicket_type not in [WicketType.RUN_OUT, WicketType.RETIRED_HURT]:
                    bs["wickets"] += 1

                if ball.event_type == BallEventType.WIDE:
                    bs["wides"] += 1
                elif ball.event_type == BallEventType.NO_BALL:
                    bs["no_balls"] += 1
                else:
                    bs["_legal_balls"] += 1

                legal = bs["_legal_balls"]
                ov = legal // 6
                bl = legal % 6
                bs["overs"] = round(ov + bl / 10, 1)
                bs["economy"] = round(bs["runs"] / (legal / 6), 2) if legal > 0 else 0.0

        for stats in batting_stats.values():
            bls = stats["balls"]
            stats["strike_rate"] = round((stats["runs"] / bls) * 100, 2) if bls > 0 else 0.0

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
    async def _update_partnership(
        db: AsyncSession, match: Match, ball_event: BallEvent,
        innings: int, over_ball: float
    ):
        """Maintain running partnership record for current batting pair."""
        striker_id = match.striker_id
        non_striker_id = match.non_striker_id

        result = await db.execute(
            select(Partnership)
            .where(
                and_(
                    Partnership.match_id == match.id,
                    Partnership.innings == innings,
                    Partnership.end_over_ball == None,
                )
            )
            .order_by(Partnership.wicket_number.desc())
            .limit(1)
        )
        current = result.scalar_one_or_none()

        if not current:
            # Get wicket count to determine partnership number
            wickets = match.inn1_wickets if innings == 1 else match.inn2_wickets
            current = Partnership(
                match_id=match.id,
                innings=innings,
                wicket_number=wickets + 1,
                batsman1_id=striker_id,
                batsman2_id=non_striker_id,
                start_over_ball=over_ball,
                runs=0,
                balls=0,
                batsman1_runs=0,
                batsman2_runs=0
            )
            db.add(current)

        current.runs += ball_event.total_runs
        if ball_event.event_type not in [BallEventType.WIDE]:
            current.balls += 1

        # Track individual contributions
        if ball_event.batter_id == current.batsman1_id:
            current.batsman1_runs += ball_event.runs_off_bat
        elif ball_event.batter_id == current.batsman2_id:
            current.batsman2_runs += ball_event.runs_off_bat

        if ball_event.is_wicket:
            current.end_over_ball = over_ball

    @staticmethod
    async def _record_fall_of_wicket(
        db: AsyncSession, match: Match, ball_event: BallEvent,
        innings: int, score: int, wickets: int, over_ball: float
    ):
        """Record a fall of wicket entry."""
        fow = FallOfWicket(
            match_id=match.id,
            innings=innings,
            wicket_number=wickets,
            score_at_fall=score,
            over_ball=over_ball,
            player_id=ball_event.dismissed_player_id or ball_event.batter_id,
            wicket_type=ball_event.wicket_type.value if ball_event.wicket_type else None,
            bowler_id=ball_event.bowler_id,
            fielder_id=ball_event.fielder_id,
        )
        db.add(fow)

    @staticmethod
    async def _check_match_state(db: AsyncSession, match: Match):
        total_overs = match.total_overs
        max_wickets = 10

        inn = match.current_innings
        score = match.inn1_score if inn == 1 else match.inn2_score
        wickets = match.inn1_wickets if inn == 1 else match.inn2_wickets
        overs = match.inn1_overs if inn == 1 else match.inn2_overs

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
                match.result_description = f"Won by {10 - wickets} wickets"
            else:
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
