from uuid import UUID
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from app.db.session import get_db
from app.db.models import (
    BallEvent, Match, Team, Player, Partnership, FallOfWicket,
    MatchStatus, BallEventType, WicketType
)
from app.schemas.schemas import WagonWheelOut, WagonWheelItem, WormGraphOut, WormGraphPoint
from app.services.match_service import MatchService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/match/{match_id}/scorecard")
async def get_match_scorecard(match_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MatchService.get_scorecard(db, match_id)


@router.get("/match/{match_id}/wagon-wheel", response_model=WagonWheelOut)
async def get_wagon_wheel(match_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BallEvent).where(BallEvent.match_id == match_id).order_by(BallEvent.ball_number))
    events = result.scalars().all()
    shots = []
    for evt in events:
        if evt.wagon_x is not None and evt.wagon_y is not None:
            shots.append(WagonWheelItem(wagon_x=evt.wagon_x, wagon_y=evt.wagon_y, runs=evt.runs_off_bat, shot_type=evt.shot_type, batter_id=str(evt.batter_id) if evt.batter_id else None))
    if not shots:
        return WagonWheelOut(match_id=str(match_id), available=False, reason="Shot location data unavailable", shots=[])
    return WagonWheelOut(match_id=str(match_id), available=True, shots=shots)


@router.get("/match/{match_id}/worm", response_model=WormGraphOut)
async def get_worm_graph(match_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BallEvent).where(BallEvent.match_id == match_id).order_by(BallEvent.ball_number))
    events = result.scalars().all()
    if not events:
        return WormGraphOut(match_id=str(match_id), available=False, data=[])
    inn1_overs = {}
    inn2_overs = {}
    for evt in events:
        over = int(evt.over_ball) + 1 if evt.over_ball is not None else evt.over_number + 1
        if evt.innings == 1: inn1_overs[over] = evt.score_at_ball
        elif evt.innings == 2: inn2_overs[over] = evt.score_at_ball
    max_overs = max(list(inn1_overs.keys()) + list(inn2_overs.keys()) + [0])
    data_points = []
    last_inn1, last_inn2 = 0, 0
    for ov in range(1, max_overs + 1):
        if ov in inn1_overs: last_inn1 = inn1_overs[ov]
        if ov in inn2_overs: last_inn2 = inn2_overs[ov]
        data_points.append(WormGraphPoint(over=ov, inn1_score=last_inn1 if (ov in inn1_overs or ov <= max(inn1_overs.keys(), default=0)) else None, inn2_score=last_inn2 if (ov in inn2_overs or ov <= max(inn2_overs.keys(), default=0)) else None))
    return WormGraphOut(match_id=str(match_id), available=True, data=data_points)


@router.get("/match/{match_id}/fall-of-wickets")
async def get_fall_of_wickets(match_id: UUID, innings: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    query = select(FallOfWicket).options(selectinload(FallOfWicket.player), selectinload(FallOfWicket.bowler)).where(FallOfWicket.match_id == match_id)
    if innings: query = query.where(FallOfWicket.innings == innings)
    query = query.order_by(FallOfWicket.innings, FallOfWicket.wicket_number)
    result = await db.execute(query)
    fows = result.scalars().all()
    return [{"innings": f.innings, "wicket_number": f.wicket_number, "score_at_fall": f.score_at_fall, "over_ball": f.over_ball, "player_name": f.player.name if f.player else "Unknown", "player_id": str(f.player_id) if f.player_id else None, "wicket_type": f.wicket_type, "bowler_name": f.bowler.name if f.bowler else None} for f in fows]


@router.get("/match/{match_id}/partnerships")
async def get_partnerships(match_id: UUID, innings: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    query = select(Partnership).options(selectinload(Partnership.batsman1), selectinload(Partnership.batsman2)).where(Partnership.match_id == match_id)
    if innings: query = query.where(Partnership.innings == innings)
    query = query.order_by(Partnership.innings, Partnership.wicket_number)
    result = await db.execute(query)
    ps = result.scalars().all()
    return [{"innings": p.innings, "wicket_number": p.wicket_number, "runs": p.runs, "balls": p.balls, "batsman1_name": p.batsman1.name if p.batsman1 else "Unknown", "batsman1_runs": p.batsman1_runs, "batsman2_name": p.batsman2.name if p.batsman2 else "Unknown", "batsman2_runs": p.batsman2_runs, "start_over": p.start_over_ball, "end_over": p.end_over_ball, "is_ongoing": p.end_over_ball is None} for p in ps]


@router.get("/match/{match_id}/over-summary")
async def get_over_summary(match_id: UUID, innings: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    query = select(BallEvent).options(selectinload(BallEvent.batter), selectinload(BallEvent.bowler)).where(BallEvent.match_id == match_id)
    if innings: query = query.where(BallEvent.innings == innings)
    query = query.order_by(BallEvent.innings, BallEvent.ball_number)
    result = await db.execute(query)
    balls = result.scalars().all()
    overs = {}
    for ball in balls:
        key = (ball.innings, ball.over_number)
        if key not in overs:
            overs[key] = {"innings": ball.innings, "over_number": ball.over_number + 1, "bowler_name": ball.bowler.name if ball.bowler else "Unknown", "balls": [], "runs": 0, "wickets": 0, "wides": 0, "no_balls": 0}
        desc = "W" if ball.is_wicket else ("Wd" if ball.event_type == BallEventType.WIDE else "Nb" if ball.event_type == BallEventType.NO_BALL else ("Lb" + str(ball.extras)) if ball.event_type == BallEventType.LEG_BYE else ("B" + str(ball.extras)) if ball.event_type == BallEventType.BYE else str(ball.runs_off_bat))
        overs[key]["balls"].append({"desc": desc, "runs": ball.total_runs, "is_wicket": ball.is_wicket, "event_type": ball.event_type.value})
        overs[key]["runs"] += ball.total_runs
        if ball.is_wicket: overs[key]["wickets"] += 1
        if ball.event_type == BallEventType.WIDE: overs[key]["wides"] += 1
        elif ball.event_type == BallEventType.NO_BALL: overs[key]["no_balls"] += 1
    return sorted(list(overs.values()), key=lambda x: (x["innings"], x["over_number"]))


@router.get("/match/{match_id}/pitch-map")
async def get_pitch_map(match_id: UUID, batter_id: Optional[UUID] = None, db: AsyncSession = Depends(get_db)):
    query = select(BallEvent).where(and_(BallEvent.match_id == match_id, BallEvent.pitch_x.isnot(None), BallEvent.pitch_y.isnot(None)))
    if batter_id: query = query.where(BallEvent.batter_id == batter_id)
    result = await db.execute(query)
    balls = result.scalars().all()
    return {"match_id": str(match_id), "available": len(balls) > 0, "total_balls": len(balls), "points": [{"x": b.pitch_x, "y": b.pitch_y, "runs": b.runs_off_bat, "is_wicket": b.is_wicket, "shot_type": b.shot_type} for b in balls]}


@router.get("/team/{team_id}/h2h/{team2_id}")
async def get_head_to_head(team_id: UUID, team2_id: UUID, format: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    from app.db.models import MatchFormat
    query = select(Match).options(selectinload(Match.team1), selectinload(Match.team2)).where(and_(Match.status == MatchStatus.COMPLETED, (((Match.team1_id == team_id) & (Match.team2_id == team2_id)) | ((Match.team1_id == team2_id) & (Match.team2_id == team_id)))))
    if format:
        try: query = query.where(Match.format == MatchFormat(format))
        except ValueError: pass
    result = await db.execute(query)
    matches = result.scalars().all()
    t1_wins = sum(1 for m in matches if str(m.winner_id) == str(team_id))
    t2_wins = sum(1 for m in matches if str(m.winner_id) == str(team2_id))
    return {"team1_id": str(team_id), "team2_id": str(team2_id), "total_matches": len(matches), "team1_wins": t1_wins, "team2_wins": t2_wins, "ties": len(matches) - t1_wins - t2_wins, "matches": [{"match_id": str(m.id), "title": m.title, "format": m.format.value, "venue": m.venue, "date": m.start_time.isoformat() if m.start_time else None, "winner_id": str(m.winner_id) if m.winner_id else None, "result": m.result_description} for m in matches]}


@router.get("/team/{team_id}/stats")
async def get_team_stats(team_id: UUID, format: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    from app.db.models import MatchFormat
    query = select(Match).where(and_(Match.status == MatchStatus.COMPLETED, (Match.team1_id == team_id) | (Match.team2_id == team_id)))
    if format:
        try: query = query.where(Match.format == MatchFormat(format))
        except ValueError: pass
    result = await db.execute(query)
    matches = result.scalars().all()
    wins = sum(1 for m in matches if str(m.winner_id) == str(team_id))
    scores = [(m.inn1_score if str(m.team1_id) == str(team_id) else m.inn2_score) for m in matches]
    return {"team_id": str(team_id), "matches": len(matches), "wins": wins, "losses": len(matches) - wins, "win_pct": round(wins / len(matches) * 100, 1) if matches else 0, "highest_score": max(scores, default=0)}


@router.get("/match/{match_id}/run-rate")
async def get_run_rate_progression(match_id: UUID, innings: int = Query(1, ge=1, le=2), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BallEvent).where(and_(BallEvent.match_id == match_id, BallEvent.innings == innings)).order_by(BallEvent.ball_number))
    balls = result.scalars().all()
    data = []
    legal_count = 0
    cumulative_score = 0
    for ball in balls:
        is_legal = ball.event_type not in [BallEventType.WIDE, BallEventType.NO_BALL]
        if is_legal: legal_count += 1
        cumulative_score += ball.total_runs
        overs_dec = legal_count / 6 if legal_count > 0 else 0
        rr = round(cumulative_score / overs_dec, 2) if overs_dec > 0 else 0
        data.append({"over": str(legal_count // 6) + "." + str(legal_count % 6), "score": cumulative_score, "rr": rr})
    return {"match_id": str(match_id), "innings": innings, "data": data}