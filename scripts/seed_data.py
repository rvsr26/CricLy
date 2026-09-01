import asyncio
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.db.models import (
    Base, Team, Player, User, UserRole, Match, 
    MatchFormat, MatchStatus, BallEvent, BallEventType
)
from app.core.security import get_password_hash
from app.core.config import settings

async def seed_data():
    engine = create_async_engine(settings.DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as db:
        print("Starting Enterprise Seed Data Injection...")

        # 1. Create Users
        admin_pwd = get_password_hash("admin123")
        analyst_pwd = get_password_hash("analyst123")
        
        users = [
            User(username="admin", email="admin@cricpulse.ai", hashed_password=admin_pwd, full_name="System Admin", role=UserRole.ADMIN),
            User(username="analyst", email="analyst@cricpulse.ai", hashed_password=analyst_pwd, full_name="Lead Analyst", role=UserRole.SCORER),
            User(username="viewer", email="fan@cricpulse.ai", hashed_password=get_password_hash("fan123"), full_name="Cricket Fan", role=UserRole.VIEWER)
        ]
        db.add_all(users)
        
        # 2. Create Teams
        mi = Team(name="Mumbai Indians", short_name="MI", city="Mumbai", primary_color="#004BA0", secondary_color="#D1AB3E")
        csk = Team(name="Chennai Super Kings", short_name="CSK", city="Chennai", primary_color="#FFFF00", secondary_color="#0081E9")
        rcb = Team(name="Royal Challengers Bangalore", short_name="RCB", city="Bangalore", primary_color="#EC1C24", secondary_color="#2B2A29")
        db.add_all([mi, csk, rcb])
        await db.flush()

        # 3. Create Players
        mi_players = [
            Player(name="Rohit Sharma", team_id=mi.id, role="Batsman", batting_style="Right Hand"),
            Player(name="Jasprit Bumrah", team_id=mi.id, role="Bowler", bowling_style="Right-arm fast"),
            Player(name="Suryakumar Yadav", team_id=mi.id, role="Batsman", batting_style="Right Hand"),
            Player(name="Ishan Kishan", team_id=mi.id, role="WK-Batsman", batting_style="Left Hand"),
        ]
        csk_players = [
            Player(name="MS Dhoni", team_id=csk.id, role="WK-Batsman", batting_style="Right Hand"),
            Player(name="Ravindra Jadeja", team_id=csk.id, role="All-rounder", batting_style="Left Hand"),
            Player(name="Ruturaj Gaikwad", team_id=csk.id, role="Batsman", batting_style="Right Hand"),
            Player(name="Deepak Chahar", team_id=csk.id, role="Bowler", bowling_style="Right-arm medium-fast"),
        ]
        db.add_all(mi_players + csk_players)
        await db.flush()

        # 4. Create Historical Match (Completed)
        historical_match = Match(
            title="IPL 2023 Final: MI vs CSK",
            team1_id=mi.id,
            team2_id=csk.id,
            venue="Narendra Modi Stadium",
            city="Ahmedabad",
            format=MatchFormat.T20,
            status=MatchStatus.COMPLETED,
            winner_id=csk.id,
            result_description="CSK won by 5 wickets (DLS)",
            start_time=datetime.utcnow() - timedelta(days=365)
        )
        db.add(historical_match)

        # 5. Create Live Match (Active)
        live_match = Match(
            id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
            title="IPL 2024: MI vs CSK - El Classico",
            team1_id=mi.id,
            team2_id=csk.id,
            venue="Wankhede Stadium",
            city="Mumbai",
            format=MatchFormat.T20,
            status=MatchStatus.LIVE,
            start_time=datetime.utcnow(),
            total_overs=20,
            inn1_score=182,
            inn1_wickets=6,
            inn1_overs=20.0,
            current_innings=2,
            inn2_score=145,
            inn2_wickets=4,
            inn2_overs=15.2,
            target=183
        )
        db.add(live_match)
        await db.flush()

        # 6. Add ball events
        events = []
        for i in range(1, 10):
            events.append(BallEvent(
                match_id=live_match.id,
                innings=2,
                over_number=14,
                ball_number=i,
                over_ball=14.0 + (i/10),
                batter_id=csk_players[0].id,
                bowler_id=mi_players[1].id,
                total_runs=i % 4,
                score_at_ball=140 + i,
                wickets_at_ball=4,
                timestamp=datetime.utcnow() - timedelta(minutes=10-i)
            ))
        db.add_all(events)
        
        await db.commit()
        print("Enterprise Seed Data injected successfully!")

if __name__ == "__main__":
    asyncio.run(seed_data())
