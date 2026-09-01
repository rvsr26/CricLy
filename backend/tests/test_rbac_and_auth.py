import pytest
import pytest_asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.models import Base, User, UserRole, Match, Team, MatchFormat, MatchStatus
from app.core.security import get_password_hash, create_access_token, decode_token
from app.core.dependencies import verify_match_scorer_access
from fastapi import HTTPException

@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with SessionLocal() as session:
        yield session

@pytest.mark.asyncio
async def test_jwt_token_generation_and_decoding():
    token_data = {"sub": str(uuid.uuid4()), "username": "testuser", "role": "scorer"}
    token = create_access_token(token_data)
    payload = decode_token(token)
    assert payload is not None
    assert payload["username"] == "testuser"
    assert payload["role"] == "scorer"

@pytest.mark.asyncio
async def test_resource_level_scorer_authorization(db_session):
    # Setup Users
    admin = User(username="admin1", email="admin@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.ADMIN)
    scorer1 = User(username="scorer1", email="scorer1@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.SCORER)
    scorer2 = User(username="scorer2", email="scorer2@test.com", hashed_password=get_password_hash("pass1234"), role=UserRole.SCORER)
    db_session.add_all([admin, scorer1, scorer2])
    await db_session.flush()

    # Setup Teams & Match assigned to scorer1
    t1 = Team(name="Team A", short_name="TA")
    t2 = Team(name="Team B", short_name="TB")
    db_session.add_all([t1, t2])
    await db_session.flush()

    match = Match(
        title="Assigned Match",
        team1_id=t1.id,
        team2_id=t2.id,
        format=MatchFormat.T20,
        status=MatchStatus.LIVE,
        assigned_scorer_id=scorer1.id
    )
    db_session.add(match)
    await db_session.flush()

    # Admin access -> ALLOW
    res_admin = await verify_match_scorer_access(match.id, admin, db_session)
    assert res_admin is True

    # Assigned Scorer1 access -> ALLOW
    res_scorer1 = await verify_match_scorer_access(match.id, scorer1, db_session)
    assert res_scorer1 is True

    # Unassigned Scorer2 access -> DENY (raises HTTPException 403)
    with pytest.raises(HTTPException) as exc_info:
        await verify_match_scorer_access(match.id, scorer2, db_session)
    assert exc_info.value.status_code == 403
