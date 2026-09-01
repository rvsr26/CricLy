import pytest
import pytest_asyncio
import uuid
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.models import Base, Team, Match, BallEvent, MatchFormat, MatchStatus, BallEventType
from app.schemas.schemas import BallEventCreate, PredictionInput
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
async def test_historical_events_retrieval(db_session):
    t1 = Team(name="Team A", short_name="TA")
    t2 = Team(name="Team B", short_name="TB")
    db_session.add_all([t1, t2])
    await db_session.flush()

    m = Match(title="Match 1", team1_id=t1.id, team2_id=t2.id, format=MatchFormat.T20, status=MatchStatus.LIVE)
    db_session.add(m)
    await db_session.flush()

    cache = DummyCache()
    await MatchService.add_ball_event(db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=4, over=0, ball=1, batter_id=uuid.uuid4(), bowler_id=uuid.uuid4()), cache)
    await MatchService.add_ball_event(db_session, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=6, over=0, ball=2, batter_id=uuid.uuid4(), bowler_id=uuid.uuid4()), cache)

    events = await MatchService.get_all_ball_events(db_session, m.id)
    assert len(events) == 2
    assert events[0].runs_off_bat == 4
    assert events[1].runs_off_bat == 6

def test_xgboost_model_prediction_service():
    import sys
    ml_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../ml-service"))
    if ml_dir not in sys.path:
        sys.path.insert(0, ml_dir)
    from api.main import PredictionService, PredictionInput
    model_path = os.path.join(ml_dir, "models", "win_predictor.joblib")
    assert os.path.exists(model_path), "Model artifact file missing"
    
    svc = PredictionService(model_path)
    assert svc.status == "PRODUCTION_MODEL (XGBoost)"

    res = svc.predict(PredictionInput(score=120, wickets=2, overs=12.0, target=180, is_chase=1))
    assert res.model_status == "PRODUCTION_MODEL (XGBoost)"
    assert 0.0 <= res.team1_win_prob <= 1.0
    assert 0.0 <= res.team2_win_prob <= 1.0
    assert round(res.team1_win_prob + res.team2_win_prob, 4) == 1.0
