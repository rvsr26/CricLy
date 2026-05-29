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
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as db:
        print("🚀 Starting Enterprise Seed Data Injection...")

        # 1. Create Users
        admin_pwd = get_password_hash("admin123")
        analyst_pwd = get_password_hash("analyst123")
        
        users = [
            User(username="admin", email="admin@cricpulse.ai", hashed_password=admin_pwd, full_name="System Admin", role=UserRole.ADMIN),
            User(username="analyst", email="analyst@cricpulse.ai", hashed_password=analyst_pwd, full_name="Lead Analyst", role=UserRole.ANALYST),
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
