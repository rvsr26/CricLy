import pytest
import pytest_asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.models import Base, Team, Player, Match, MatchFormat, MatchStatus, BallEventType, WicketType
from app.schemas.schemas import BallEventCreate
from app.services.match_service import MatchService

class DummyCache:
    async def set_match_state(self, *args, **kwargs): pass
    async def push_to_over_summary(self, *args, **kwargs): pass
    async def get_match_state(self, *args, **kwargs): return None

@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with SessionLocal() as session:
        yield session

@pytest.mark.asyncio
async def test_scoring_engine_full_flow(db_session):
    # Setup Teams & Players
    t1 = Team(name="India", short_name="IND")
    t2 = Team(name="Australia", short_name="AUS")
    db_session.add_all([t1, t2])
    await db_session.flush()

    p1 = Player(name="Rohit Sharma", team_id=t1.id, role="Batsman")
    p2 = Player(name="Virat Kohli", team_id=t1.id, role="Batsman")
    b1 = Player(name="Pat Cummins", team_id=t2.id, role="Bowler")
    db_session.add_all([p1, p2, b1])
    await db_session.flush()

    # Create Match
    m = Match(
        title="IND vs AUS Final",
        team1_id=t1.id,
        team2_id=t2.id,
        format=MatchFormat.T20,
        status=MatchStatus.LIVE,
        current_innings=1,
        striker_id=p1.id,
        non_striker_id=p2.id,
        current_bowler_id=b1.id,
        total_overs=20
    )
    db_session.add(m)
    await db_session.flush()
    await db_session.refresh(m)

    cache = DummyCache()

    # 1. Ball 1: 1 run (Rohit scores 1 run -> strike swaps to Virat)
    b1_evt = await MatchService.add_ball_event(
        db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=1, event_type=BallEventType.NORMAL, over=0, ball=1, batter_id=p1.id, bowler_id=b1.id), cache
    )
    assert m.inn1_score == 1
    assert m.inn1_overs == 0.1
    assert b1_evt.over_ball == 0.1
    assert m.striker_id == p2.id  # Strike swapped to Virat Kohli

    # 2. Ball 2: 4 runs (Virat on strike, hits a four)
    b2_evt = await MatchService.add_ball_event(
        db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=4, event_type=BallEventType.NORMAL, over=0, ball=2, batter_id=p2.id, bowler_id=b1.id), cache
    )
    assert m.inn1_score == 5
    assert m.inn1_overs == 0.2
    assert b2_evt.over_ball == 0.2
    assert m.striker_id == p2.id

    # 3. Ball 3: Wide ball
    b3_evt = await MatchService.add_ball_event(
        db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=0, extras=1, event_type=BallEventType.WIDE, over=0, ball=3, batter_id=p2.id, bowler_id=b1.id), cache
    )
    assert m.inn1_score == 6
    assert m.inn1_overs == 0.2  # Overs unchanged
    assert b3_evt.over_ball == 0.2

    # 4. Ball 4: Leg Bye (1 extra -> strike swaps to Rohit)
    b4_evt = await MatchService.add_ball_event(
        db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=0, extras=1, event_type=BallEventType.LEG_BYE, over=0, ball=4, batter_id=p2.id, bowler_id=b1.id), cache
    )
    assert m.inn1_score == 7
    assert m.inn1_overs == 0.3
    assert m.striker_id == p1.id  # Strike swapped back to Rohit

    # Verify Bowler Scorecard stats (Leg Byes MUST NOT be charged to bowler)
    sc = await MatchService.get_scorecard(db_session, m.id)
    bowler_stat = sc["bowling"][0]
    assert bowler_stat["runs"] == 6  # 1 run + 4 runs + 1 wide = 6 runs (2 leg byes excluded!)
    assert bowler_stat["wides"] == 1

    # 5. Undo last ball (Undo 2 leg byes)
    undo_res = await MatchService.undo_last_ball(db_session, m.id, cache)
    assert m.inn1_score == 6
    assert m.inn1_overs == 0.2
