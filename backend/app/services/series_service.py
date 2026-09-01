from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from app.db.models import (
    Series, SeriesMatch, Match, Team, Player, BallEvent,
    MatchStatus, BallEventType, WicketType,
    PlayerTournamentStat, TournamentRecord
)


class SeriesService:

    @staticmethod
    async def create_series(db: AsyncSession, data: dict) -> Series:
        series = Series(**data)
        db.add(series)
        await db.flush()
        await db.refresh(series)
        return series

    @staticmethod
    async def get_series(db: AsyncSession, series_id: UUID) -> Series:
        result = await db.execute(select(Series).where(Series.id == series_id))
        series = result.scalar_one_or_none()
        if not series:
            raise HTTPException(status_code=404, detail="Series not found")
        return series

    @staticmethod
    async def list_series(db: AsyncSession, page: int = 1, size: int = 20):
        query = select(Series).order_by(Series.start_date.desc()).offset((page - 1) * size).limit(size)
        count_q = select(func.count(Series.id))
        result = await db.execute(query)
        total = (await db.execute(count_q)).scalar()
        return result.scalars().all(), total

    @staticmethod
    async def add_match_to_series(db: AsyncSession, series_id: UUID, match_id: UUID, match_number: Optional[int] = None) -> SeriesMatch:
        sm = SeriesMatch(series_id=series_id, match_id=match_id, match_number=match_number)
        db.add(sm)
        await db.flush()
        await db.refresh(sm)
        return sm

    @staticmethod
    async def get_series_matches(db: AsyncSession, series_id: UUID) -> List[Match]:
        result = await db.execute(
            select(SeriesMatch)
            .options(selectinload(SeriesMatch.match))
            .where(SeriesMatch.series_id == series_id)
            .order_by(SeriesMatch.match_number)
        )
        series_matches = result.scalars().all()
        return [sm.match for sm in series_matches]

    @staticmethod
    async def get_points_table(db: AsyncSession, series_id: UUID) -> List[dict]:
        matches = await SeriesService.get_series_matches(db, series_id)
        completed = [m for m in matches if m.status == MatchStatus.COMPLETED]
        team_stats: dict = {}

        def init_team(team_id, team_obj):
            tid = str(team_id)
            if tid not in team_stats:
                team_stats[tid] = {
                    "team_id": tid,
                    "team_name": team_obj.name if team_obj else "Unknown",
                    "team_short": team_obj.short_name if team_obj else "?",
                    "played": 0, "won": 0, "lost": 0, "tied": 0, "nr": 0,
                    "points": 0,
                    "for_runs": 0, "for_overs": 0.0,
                    "against_runs": 0, "against_overs": 0.0,
                    "nrr": 0.0, "form": []
                }

        for match in completed:
            result = await db.execute(
                select(Match).options(selectinload(Match.team1), selectinload(Match.team2))
                .where(Match.id == match.id)
            )
            m = result.scalar_one()
            t1id = str(m.team1_id)
            t2id = str(m.team2_id)
            init_team(m.team1_id, m.team1)
            init_team(m.team2_id, m.team2)

            team_stats[t1id]["played"] += 1
            team_stats[t2id]["played"] += 1

            def overs_to_decimal(overs: float) -> float:
                full = int(overs)
                balls = round((overs % 1) * 10)
                return full + balls / 6

            t1_overs = overs_to_decimal(m.inn1_overs) or float(m.total_overs)
            t2_overs = overs_to_decimal(m.inn2_overs) or float(m.total_overs)
            winner = str(m.winner_id) if m.winner_id else None

            if winner == t1id:
                team_stats[t1id]["won"] += 1
                team_stats[t1id]["points"] += 2
                team_stats[t2id]["lost"] += 1
                team_stats[t1id]["form"].append("W")
                team_stats[t2id]["form"].append("L")
            elif winner == t2id:
                team_stats[t2id]["won"] += 1
                team_stats[t2id]["points"] += 2
                team_stats[t1id]["lost"] += 1
                team_stats[t2id]["form"].append("W")
                team_stats[t1id]["form"].append("L")
            else:
                team_stats[t1id]["tied"] += 1
                team_stats[t2id]["tied"] += 1
                team_stats[t1id]["points"] += 1
                team_stats[t2id]["points"] += 1
                team_stats[t1id]["form"].append("T")
                team_stats[t2id]["form"].append("T")

            team_stats[t1id]["for_runs"] += m.inn1_score
            team_stats[t1id]["for_overs"] += t1_overs
            team_stats[t1id]["against_runs"] += m.inn2_score
            team_stats[t1id]["against_overs"] += t2_overs
            team_stats[t2id]["for_runs"] += m.inn2_score
            team_stats[t2id]["for_overs"] += t2_overs
            team_stats[t2id]["against_runs"] += m.inn1_score
            team_stats[t2id]["against_overs"] += t1_overs

        for t in team_stats.values():
            rr_for = t["for_runs"] / t["for_overs"] if t["for_overs"] > 0 else 0
            rr_against = t["against_runs"] / t["against_overs"] if t["against_overs"] > 0 else 0
            t["nrr"] = round(rr_for - rr_against, 3)
            t["form"] = t["form"][-5:]

        table = sorted(list(team_stats.values()), key=lambda x: (-x["points"], -x["nrr"]))
        for i, row in enumerate(table):
            row["position"] = i + 1
        return table

    @staticmethod
    async def get_top_scorers(db: AsyncSession, series_id: UUID, limit: int = 10) -> List[dict]:
        # First check seeded data
        res = await db.execute(
            select(PlayerTournamentStat).options(selectinload(PlayerTournamentStat.player))
            .where(and_(PlayerTournamentStat.series_id == series_id, PlayerTournamentStat.runs > 0))
            .order_by(PlayerTournamentStat.runs.desc())
            .limit(limit)
        )
        seeded_stats = res.scalars().all()
        if seeded_stats:
            return [{"player_id": str(s.player_id), "player_name": s.player.name if s.player else "Unknown",
                     "runs": s.runs, "balls": s.balls, "average": s.average, "strike_rate": s.strike_rate}
                    for s in seeded_stats]

        matches = await SeriesService.get_series_matches(db, series_id)
        if not matches:
            return []
        match_ids = [m.id for m in matches]
        result = await db.execute(
            select(BallEvent).options(selectinload(BallEvent.batter))
            .where(BallEvent.match_id.in_(match_ids))
        )
        balls = result.scalars().all()
        batter_stats: dict = {}
        for ball in balls:
            if not ball.batter_id:
                continue
            key = str(ball.batter_id)
            if key not in batter_stats:
                batter_stats[key] = {"player_id": key, "player_name": ball.batter.name if ball.batter else "Unknown",
                                     "innings": set(), "runs": 0, "balls": 0, "fours": 0, "sixes": 0}
            batter_stats[key]["innings"].add((str(ball.match_id), ball.innings))
            batter_stats[key]["runs"] += ball.runs_off_bat
            if ball.event_type != BallEventType.WIDE:
                batter_stats[key]["balls"] += 1
            if ball.runs_off_bat == 4:
                batter_stats[key]["fours"] += 1
            if ball.runs_off_bat == 6:
                batter_stats[key]["sixes"] += 1
        stats = []
        for k, v in batter_stats.items():
            b = v["balls"]
            r = v["runs"]
            stats.append({"player_id": v["player_id"], "player_name": v["player_name"],
                          "innings": len(v["innings"]), "runs": r, "balls": b,
                          "fours": v["fours"], "sixes": v["sixes"],
                          "strike_rate": round(r / b * 100, 2) if b > 0 else 0})
        return sorted(stats, key=lambda x: -x["runs"])[:limit]

    @staticmethod
    async def get_top_wicket_takers(db: AsyncSession, series_id: UUID, limit: int = 10) -> List[dict]:
        # First check seeded data
        res = await db.execute(
            select(PlayerTournamentStat).options(selectinload(PlayerTournamentStat.player))
            .where(and_(PlayerTournamentStat.series_id == series_id, PlayerTournamentStat.wickets > 0))
            .order_by(PlayerTournamentStat.wickets.desc())
            .limit(limit)
        )
        seeded_stats = res.scalars().all()
        if seeded_stats:
            return [{"player_id": str(s.player_id), "player_name": s.player.name if s.player else "Unknown",
                     "wickets": s.wickets, "economy": s.economy, "bowling_average": s.bowling_average}
                    for s in seeded_stats]

        matches = await SeriesService.get_series_matches(db, series_id)
        if not matches:
            return []
        match_ids = [m.id for m in matches]
        result = await db.execute(
            select(BallEvent).options(selectinload(BallEvent.bowler))
            .where(and_(BallEvent.match_id.in_(match_ids), BallEvent.bowler_id.isnot(None)))
        )
        balls = result.scalars().all()
        bowler_stats: dict = {}
        for ball in balls:
            if not ball.bowler_id:
                continue
            key = str(ball.bowler_id)
            if key not in bowler_stats:
                bowler_stats[key] = {"player_id": key, "player_name": ball.bowler.name if ball.bowler else "Unknown",
                                     "innings": set(), "wickets": 0, "runs": 0, "legal_balls": 0}
            bowler_stats[key]["innings"].add((str(ball.match_id), ball.innings))
            if ball.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]:
                bowler_stats[key]["legal_balls"] += 1
            if ball.event_type not in [BallEventType.BYE, BallEventType.LEG_BYE]:
                bowler_stats[key]["runs"] += ball.total_runs
            if ball.is_wicket and ball.wicket_type not in [WicketType.RUN_OUT, WicketType.RETIRED_HURT]:
                bowler_stats[key]["wickets"] += 1
        stats = []
        for k, v in bowler_stats.items():
            lb = v["legal_balls"]
            od = lb / 6 if lb > 0 else 0
            stats.append({"player_id": v["player_id"], "player_name": v["player_name"],
                          "innings": len(v["innings"]), "wickets": v["wickets"], "runs": v["runs"],
                          "overs": round(lb // 6 + (lb % 6) / 10, 1),
                          "economy": round(v["runs"] / od, 2) if od > 0 else 0})
        return sorted(stats, key=lambda x: (-x["wickets"], x["economy"]))[:limit]

    @staticmethod
    async def get_tournament_records(db: AsyncSession, series_id: UUID) -> List[TournamentRecord]:
        res = await db.execute(
            select(TournamentRecord).options(
                selectinload(TournamentRecord.player),
                selectinload(TournamentRecord.team)
            ).where(TournamentRecord.series_id == series_id)
        )
        return res.scalars().all()

    @staticmethod
    async def get_player_stats(db: AsyncSession, series_id: UUID) -> List[PlayerTournamentStat]:
        res = await db.execute(
            select(PlayerTournamentStat).options(
                selectinload(PlayerTournamentStat.player)
            ).where(PlayerTournamentStat.series_id == series_id)
        )
        return res.scalars().all()
