import asyncio
import os
import sys
import uuid

sys.path.insert(0, os.path.abspath("backend"))
sys.path.insert(0, os.path.abspath("ml-service/api"))
sys.path.insert(0, os.path.abspath("."))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.models import Base, User, UserRole, Match, Team, Player, MatchFormat, MatchStatus, BallEventType, WicketType
from app.schemas.schemas import BallEventCreate, BallEventOut
from app.services.match_service import MatchService
from app.core.security import get_password_hash, create_access_token, decode_token
from app.core.dependencies import verify_match_scorer_access
from main import PredictionService, PredictionInput
from fastapi import HTTPException

class DummyCache:
    async def set_match_state(self, *args, **kwargs): pass
    async def push_to_over_summary(self, *args, **kwargs): pass
    async def get_match_state(self, *args, **kwargs): return None

passed_count = 0
failed_count = 0

def assert_true(cond, msg="Assertion failed"):
    global passed_count, failed_count
    if cond:
        passed_count += 1
        print(f"  [PASS] {msg}")
    else:
        failed_count += 1
        print(f"  [FAIL] {msg}")

async def test_scoring_engine():
    print("\n--- TEST SUITE 1: Cricket Scoring Engine & Rules ---")
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with SessionLocal() as db:
        t1 = Team(name="India", short_name="IND")
        t2 = Team(name="Australia", short_name="AUS")
        db.add_all([t1, t2])
        await db.flush()

        p1 = Player(name="Rohit Sharma", team_id=t1.id, role="Batsman")
        p2 = Player(name="Virat Kohli", team_id=t1.id, role="Batsman")
        b1 = Player(name="Pat Cummins", team_id=t2.id, role="Bowler")
        db.add_all([p1, p2, b1])
        await db.flush()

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
        db.add(m)
        await db.flush()
        await db.refresh(m)

        cache = DummyCache()

        # Ball 1: 1 run -> Rohit scores 1 -> strike rotates to Virat
        b1_evt = await MatchService.add_ball_event(db, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=1, event_type=BallEventType.NORMAL), cache)
        assert_true(m.inn1_score == 1 and m.inn1_overs == 0.1 and b1_evt.over_ball == 0.1, "Ball 1 score = 1, overs = 0.1")
        assert_true(m.striker_id == p2.id, "Ball 1 strike rotated to Virat")

        # Ball 2: 4 runs -> Virat scores 4 -> strike stays with Virat
        b2_evt = await MatchService.add_ball_event(db, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=4, event_type=BallEventType.NORMAL), cache)
        assert_true(m.inn1_score == 5 and m.inn1_overs == 0.2 and b2_evt.over_ball == 0.2, "Ball 2 score = 5, overs = 0.2")
        assert_true(m.striker_id == p2.id, "Ball 2 strike stays with Virat")

        # Ball 3: Wide (+1 extra) -> strike stays with Virat
        b3_evt = await MatchService.add_ball_event(db, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=0, extras=1, event_type=BallEventType.WIDE), cache)
        assert_true(m.inn1_score == 6 and m.inn1_overs == 0.2 and b3_evt.over_ball == 0.2, "Wide ball (+1 extra), overs unchanged at 0.2")
        assert_true(m.striker_id == p2.id, "Wide ball keeps strike with Virat")

        # Ball 4: 1 Leg Bye (1 extra -> odd leg bye rotates strike to Rohit)
        b4_evt = await MatchService.add_ball_event(db, BallEventCreate(match_id=m.id, innings=1, runs_off_bat=0, extras=1, event_type=BallEventType.LEG_BYE), cache)
        assert_true(m.inn1_score == 7 and m.inn1_overs == 0.3, "1 Leg Bye, score = 7, overs = 0.3")
        assert_true(m.striker_id == p1.id, "1 Leg Bye rotated strike to Rohit")

        # Scorecard stats check: Leg Byes excluded from bowler runs
        sc = await MatchService.get_scorecard(db, m.id)
        bowler_stat = sc["bowling"][0]
        assert_true(bowler_stat["runs"] == 6, f"Bowler charged only 6 runs (1 leg bye excluded). Actual: {bowler_stat['runs']}")
        assert_true(bowler_stat["wides"] == 1, "Bowler wide recorded correctly")

        # Undo test
        await MatchService.undo_last_ball(db, m.id, cache)
        assert_true(m.inn1_score == 6 and m.inn1_overs == 0.2, "Undo last ball restored score=6, overs=0.2")

async def test_rbac_authorization():
    print("\n--- TEST SUITE 2: Server-Side RBAC & Resource Authorization ---")
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with SessionLocal() as db:
        admin = User(username="admin1", email="admin@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.ADMIN)
        scorer1 = User(username="scorer1", email="scorer1@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.SCORER)
        scorer2 = User(username="scorer2", email="scorer2@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.SCORER)
        db.add_all([admin, scorer1, scorer2])
        await db.flush()

        t1 = Team(name="Team A", short_name="TA")
        t2 = Team(name="Team B", short_name="TB")
        db.add_all([t1, t2])
        await db.flush()

        m = Match(title="Match 1", team1_id=t1.id, team2_id=t2.id, format=MatchFormat.T20, status=MatchStatus.LIVE, assigned_scorer_id=scorer1.id)
        db.add(m)
        await db.flush()

        # JWT Token test
        token = create_access_token({"sub": str(scorer1.id), "username": scorer1.username, "role": scorer1.role.value})
        payload = decode_token(token)
        assert_true(payload is not None and payload["username"] == "scorer1", "JWT token generation & decode verified")

        # Admin access
        res_admin = await verify_match_scorer_access(m.id, admin, db)
        assert_true(res_admin is True, "Admin authorized for match scoring")

        # Assigned Scorer1 access
        res_s1 = await verify_match_scorer_access(m.id, scorer1, db)
        assert_true(res_s1 is True, "Assigned Scorer 1 authorized for match scoring")

        # Unassigned Scorer2 access
        denied = False
        try:
            await verify_match_scorer_access(m.id, scorer2, db)
        except HTTPException as e:
            if e.status_code == 403:
                denied = True
        assert_true(denied, "Unassigned Scorer 2 rejected with HTTP 403 Forbidden")

async def test_ml_and_events():
    print("\n--- TEST SUITE 3: XGBoost ML & Historical Events ---")
    model_path = os.path.abspath("ml-service/models/win_predictor.joblib")
    assert_true(os.path.exists(model_path), f"Trained XGBoost model file exists at {model_path}")

    svc = PredictionService(model_path)
    assert_true(svc.status == "LOADED", "PredictionService status is LOADED")

    res = svc.predict(PredictionInput(score=120, wickets=2, overs=12.0, target=180, is_chase=1))
    assert_true(res.model_status == "LOADED", "Prediction output status is LOADED")
    assert_true(0.0 <= res.team1_win_prob <= 1.0 and 0.0 <= res.team2_win_prob <= 1.0, f"Valid win probabilities: {res.team1_win_prob} / {res.team2_win_prob}")
    assert_true(round(res.team1_win_prob + res.team2_win_prob, 4) == 1.0, "Team 1 + Team 2 probabilities sum to 100%")

async def main():
    await test_scoring_engine()
    await test_rbac_authorization()
    await test_ml_and_events()

    print(f"\n==========================================")
    print(f"TEST SUMMARY: {passed_count} Passed, {failed_count} Failed")
    print(f"==========================================")
    if failed_count > 0:
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
