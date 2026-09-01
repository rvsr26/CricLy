from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from app.db.models import Player, BallEvent, Match, PlayerCareerStats, BallEventType, WicketType, PlayerTournamentStat


class PlayerService:

    @staticmethod
    async def get_player(db: AsyncSession, player_id: UUID) -> Player:
        result = await db.execute(
            select(Player).options(selectinload(Player.team)).where(Player.id == player_id)
        )
        player = result.scalar_one_or_none()
        if not player:
            raise HTTPException(status_code=404, detail="Player not found")
        return player

    @staticmethod
    async def list_players(db: AsyncSession, team_id: Optional[UUID] = None, page: int = 1, size: int = 50):
        from sqlalchemy import func
        query = select(Player).options(selectinload(Player.team))
        count_q = select(func.count(Player.id))
        if team_id:
            query = query.where(Player.team_id == team_id)
            count_q = count_q.where(Player.team_id == team_id)
        query = query.order_by(Player.name).offset((page - 1) * size).limit(size)
        result = await db.execute(query)
        total = (await db.execute(count_q)).scalar()
        return result.scalars().all(), total

    @staticmethod
    async def get_batting_stats(db: AsyncSession, player_id: UUID) -> dict:
        result = await db.execute(
            select(BallEvent)
            .options(selectinload(BallEvent.match))
            .where(BallEvent.batter_id == player_id)
            .order_by(BallEvent.timestamp)
        )
        balls = result.scalars().all()

        innings_map: dict = {}
        for ball in balls:
            key = (str(ball.match_id), ball.innings)
            if key not in innings_map:
                innings_map[key] = {"match_id": str(ball.match_id), "innings": ball.innings,
                                    "runs": 0, "balls": 0, "fours": 0, "sixes": 0, "out": False}
            innings_map[key]["runs"] += ball.runs_off_bat
            if ball.event_type != BallEventType.WIDE:
                innings_map[key]["balls"] += 1
            if ball.runs_off_bat == 4:
                innings_map[key]["fours"] += 1
            if ball.runs_off_bat == 6:
                innings_map[key]["sixes"] += 1
            if ball.is_wicket and ball.dismissed_player_id == player_id:
                innings_map[key]["out"] = True

        innings_list = list(innings_map.values())
        total_runs = sum(i["runs"] for i in innings_list)
        total_balls = sum(i["balls"] for i in innings_list)
        not_outs = sum(1 for i in innings_list if not i["out"])
        dismissals = len(innings_list) - not_outs
        fours = sum(i["fours"] for i in innings_list)
        sixes = sum(i["sixes"] for i in innings_list)
        fifties = sum(1 for i in innings_list if 50 <= i["runs"] < 100)
        hundreds = sum(1 for i in innings_list if i["runs"] >= 100)
        highest = max((i["runs"] for i in innings_list), default=0)

        return {
            "matches": len(set(i["match_id"] for i in innings_list)),
            "innings": len(innings_list),
            "runs": total_runs,
            "balls": total_balls,
            "not_outs": not_outs,
            "highest": highest,
            "average": round(total_runs / dismissals, 2) if dismissals > 0 else total_runs,
            "strike_rate": round(total_runs / total_balls * 100, 2) if total_balls > 0 else 0,
            "fours": fours,
            "sixes": sixes,
            "fifties": fifties,
            "hundreds": hundreds,
        }

    @staticmethod
    async def get_bowling_stats(db: AsyncSession, player_id: UUID) -> dict:
        result = await db.execute(
            select(BallEvent)
            .where(BallEvent.bowler_id == player_id)
            .order_by(BallEvent.timestamp)
        )
        balls = result.scalars().all()

        innings_map: dict = {}
        for ball in balls:
            key = (str(ball.match_id), ball.innings)
            if key not in innings_map:
                innings_map[key] = {"match_id": str(ball.match_id), "innings": ball.innings,
                                    "runs": 0, "legal_balls": 0, "wickets": 0, "wides": 0, "no_balls": 0}
            if ball.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]:
                innings_map[key]["legal_balls"] += 1
            if ball.event_type not in [BallEventType.BYE, BallEventType.LEG_BYE]:
                innings_map[key]["runs"] += ball.total_runs
            if ball.event_type == BallEventType.WIDE:
                innings_map[key]["wides"] += 1
            elif ball.event_type == BallEventType.NO_BALL:
                innings_map[key]["no_balls"] += 1
            if ball.is_wicket and ball.wicket_type not in [WicketType.RUN_OUT, WicketType.RETIRED_HURT]:
                innings_map[key]["wickets"] += 1

        innings_list = list(innings_map.values())
        total_runs = sum(i["runs"] for i in innings_list)
        total_lb = sum(i["legal_balls"] for i in innings_list)
        total_wickets = sum(i["wickets"] for i in innings_list)
        five_wickets = sum(1 for i in innings_list if i["wickets"] >= 5)

        overs_dec = total_lb / 6 if total_lb > 0 else 0

        # Best bowling: most wickets, then fewest runs
        best_inn = sorted(innings_list, key=lambda x: (-x["wickets"], x["runs"]))
        best = f"{best_inn[0]['wickets']}/{best_inn[0]['runs']}" if best_inn else "0/0"

        return {
            "matches": len(set(i["match_id"] for i in innings_list)),
            "innings": len(innings_list),
            "overs": round(total_lb // 6 + (total_lb % 6) / 10, 1),
            "runs": total_runs,
            "wickets": total_wickets,
            "average": round(total_runs / total_wickets, 2) if total_wickets > 0 else 0,
            "economy": round(total_runs / overs_dec, 2) if overs_dec > 0 else 0,
            "strike_rate": round(total_lb / total_wickets, 2) if total_wickets > 0 else 0,
            "five_wickets": five_wickets,
            "best_bowling": best,
        }

    @staticmethod
    async def get_heatmap(db: AsyncSession, player_id: UUID) -> List[dict]:
        """Pitch/shot location heatmap for a batter."""
        result = await db.execute(
            select(BallEvent)
            .where(
                and_(
                    BallEvent.batter_id == player_id,
                    BallEvent.pitch_x.isnot(None),
                    BallEvent.pitch_y.isnot(None),
                )
            )
        )
        balls = result.scalars().all()
        return [
            {
                "pitch_x": b.pitch_x, "pitch_y": b.pitch_y,
                "wagon_x": b.wagon_x, "wagon_y": b.wagon_y,
                "runs": b.runs_off_bat, "shot_type": b.shot_type,
                "is_wicket": b.is_wicket,
            }
            for b in balls
        ]

    @staticmethod
    async def get_fantasy_points(db: AsyncSession, player_id: UUID, match_id: Optional[UUID] = None) -> dict:
        """Calculate fantasy points per match."""
        query = select(BallEvent).where(
            and_(BallEvent.batter_id == player_id) if not match_id else
            and_(BallEvent.batter_id == player_id, BallEvent.match_id == match_id)
        )
        bat_result = await db.execute(query)
        bat_balls = bat_result.scalars().all()

        bowl_query = select(BallEvent).where(
            and_(BallEvent.bowler_id == player_id) if not match_id else
            and_(BallEvent.bowler_id == player_id, BallEvent.match_id == match_id)
        )
        bowl_result = await db.execute(bowl_query)
        bowl_balls = bowl_result.scalars().all()

        runs = sum(b.runs_off_bat for b in bat_balls)
        fours = sum(1 for b in bat_balls if b.runs_off_bat == 4)
        sixes = sum(1 for b in bat_balls if b.runs_off_bat == 6)
        bat_balls_faced = sum(1 for b in bat_balls if b.event_type != BallEventType.WIDE)
        wickets = sum(1 for b in bowl_balls if b.is_wicket and b.wicket_type not in [WicketType.RUN_OUT, WicketType.RETIRED_HURT])

        # Standard fantasy scoring
        points = runs * 1 + fours * 1 + sixes * 2
        if runs >= 100:
            points += 16
        elif runs >= 50:
            points += 8
        elif runs >= 30:
            points += 4

        sr = runs / bat_balls_faced * 100 if bat_balls_faced > 0 else 0
        if sr >= 200:
            points += 6
        elif sr >= 175:
            points += 4
        elif sr >= 150:
            points += 2
        elif sr < 50 and bat_balls_faced >= 10:
            points -= 6
        elif sr < 75 and bat_balls_faced >= 10:
            points -= 4

        points += wickets * 25
        if wickets >= 5:
            points += 16
        elif wickets >= 4:
            points += 8
        elif wickets >= 3:
            points += 4

        bowl_balls_legal = sum(1 for b in bowl_balls if b.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL])
        bowl_runs = sum(b.total_runs for b in bowl_balls if b.event_type not in [BallEventType.BYE, BallEventType.LEG_BYE])
        eco = bowl_runs / (bowl_balls_legal / 6) if bowl_balls_legal > 0 else 0
        if eco <= 5 and bowl_balls_legal >= 12:
            points += 6
        elif eco <= 6 and bowl_balls_legal >= 12:
            points += 4
        elif eco >= 12 and bowl_balls_legal >= 12:
            points -= 6

        return {
            "total_points": points,
            "runs": runs, "fours": fours, "sixes": sixes, "wickets": wickets,
            "batting_pts": runs + fours + sixes * 2,
            "bowling_pts": wickets * 25,
        }

    @staticmethod
    async def get_tournament_stats(db: AsyncSession, player_id: UUID) -> List[PlayerTournamentStat]:
        result = await db.execute(
            select(PlayerTournamentStat)
            .options(selectinload(PlayerTournamentStat.series))
            .where(PlayerTournamentStat.player_id == player_id)
        )
        return result.scalars().all()
