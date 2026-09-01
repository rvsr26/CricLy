import asyncio
import uuid
import math
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

from app.db.models import (
    Base, Series, Team, Player, Match, SeriesMatch, BallEvent,
    MatchStatus, MatchFormat, BallEventType, PlayerCareerStats
)

# Database connection
engine = create_async_engine("sqlite+aiosqlite:///cricpulse.db", echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

PLAYER_DATA = [
    {"name": "Vaibhav Sooryavanshi", "team": "RR", "matches": 16, "runs": 776, "sr": 237.31, "fours": 63, "sixes": 72},
    {"name": "Shubman Gill", "team": "GT", "matches": 16, "runs": 732, "sr": 163.03, "fours": 74, "sixes": 33},
    {"name": "Sai Sudharsan", "team": "GT", "matches": 17, "runs": 722, "sr": 157.99, "fours": 75, "sixes": 30},
    {"name": "Virat Kohli", "team": "RCB", "matches": 16, "runs": 675, "sr": 165.85, "fours": 73, "sixes": 25},
    {"name": "Heinrich Klaasen", "team": "SRH", "matches": 15, "runs": 624, "sr": 160.00, "fours": 48, "sixes": 31},
    {"name": "Ishan Kishan", "team": "MI", "matches": 15, "runs": 602, "sr": 182.42, "fours": 60, "sixes": 32},
    {"name": "KL Rahul", "team": "LSG", "matches": 14, "runs": 593, "sr": 174.41, "fours": 56, "sixes": 31},
    {"name": "Abhishek Sharma", "team": "SRH", "matches": 15, "runs": 563, "sr": 204.73, "fours": 50, "sixes": 43},
    {"name": "Mitchell Marsh", "team": "DC", "matches": 13, "runs": 563, "sr": 163.19, "fours": 51, "sixes": 36},
    {"name": "Jos Buttler", "team": "RR", "matches": 17, "runs": 526, "sr": 152.46, "fours": 51, "sixes": 26},
    {"name": "Dhruv Jurel", "team": "RR", "matches": 16, "runs": 515, "sr": 154.65, "fours": 47, "sixes": 24},
    {"name": "Prabhsimran Singh", "team": "PBKS", "matches": 14, "runs": 510, "sr": 168.87, "fours": 55, "sixes": 23},
    {"name": "Rajat Patidar", "team": "RCB", "matches": 15, "runs": 501, "sr": 192.69, "fours": 30, "sixes": 42},
    {"name": "Shreyas Iyer", "team": "KKR", "matches": 14, "runs": 498, "sr": 168.81, "fours": 39, "sixes": 30},
    {"name": "Cooper Connolly", "team": "PBKS", "matches": 14, "runs": 491, "sr": 163.12, "fours": 43, "sixes": 32},
]

async def seed_data():
    async with AsyncSessionLocal() as session:
        # Create Series
        series = Series(
            name="Indian Premier League 2026",
            short_name="IPL 2026",
            format="T20",
            season="2026",
            host_country="India",
            total_matches=74,
            status="ongoing"
        )
        session.add(series)
        await session.flush()
        
        # Create Teams
        team_map = {}
        unique_teams = list(set(p["team"] for p in PLAYER_DATA))
        for t_code in unique_teams:
            team = Team(name=f"{t_code} Franchise", short_name=t_code, city="India")
            session.add(team)
            await session.flush()
            team_map[t_code] = team

        # Dummy Opponent Team
        opp_team = Team(name="Rest of IPL", short_name="ROI", city="India")
        session.add(opp_team)
        await session.flush()

        # Create Players and Dummy Matches
        for pd in PLAYER_DATA:
            team = team_map[pd["team"]]
            player = Player(name=pd["name"], team_id=team.id, role="Batsman", batting_style="Right-handed")
            session.add(player)
            await session.flush()
            
            # Add to PlayerCareerStats to easily show in Player Profile
            balls = int(round((pd["runs"] / pd["sr"]) * 100)) if pd["sr"] > 0 else 0
            stats = PlayerCareerStats(
                player_id=player.id,
                bat_matches=pd["matches"],
                bat_innings=pd["matches"],
                bat_runs=pd["runs"],
                bat_balls=balls,
                bat_fours=pd["fours"],
                bat_sixes=pd["sixes"],
                bat_highest=112,
                bat_fifties=5,
                bat_hundreds=1,
                bat_not_outs=2
            )
            session.add(stats)
            
            bowler = Player(name=f"Bowler against {pd['name']}", team_id=opp_team.id, role="Bowler")
            session.add(bowler)
            await session.flush()

            # Dummy match for Series stats
            match = Match(
                title=f"IPL 2026: {team.short_name} vs {opp_team.short_name}",
                team1_id=team.id,
                team2_id=opp_team.id,
                format=MatchFormat.T20,
                status=MatchStatus.COMPLETED,
                current_innings=2,
                inn1_score=pd["runs"] + 20,
                inn1_wickets=5,
                inn1_overs=20.0,
                inn2_score=pd["runs"],
                inn2_wickets=1,
                inn2_overs=round(balls / 6 + (balls % 6)/10, 1),
                total_overs=20,
                venue="Wankhede Stadium, Mumbai",
                winner_id=team.id,
                result_description=f"{team.short_name} won by 9 wickets",
                start_time=datetime.now(timezone.utc) - timedelta(days=2)
            )
            session.add(match)
            await session.flush()

            sm = SeriesMatch(series_id=series.id, match_id=match.id, match_number=pd["matches"])
            session.add(sm)
            await session.flush()

            # Generate Ball Events
            fours = pd["fours"]
            sixes = pd["sixes"]
            runs = pd["runs"]
            
            boundary_runs = (fours * 4) + (sixes * 6)
            singles = runs - boundary_runs
            dots = balls - (fours + sixes + singles)
            
            ball_events = []
            current_over = 0
            current_ball = 1

            def next_ball():
                nonlocal current_over, current_ball
                ob = current_over + current_ball / 10.0
                if current_ball == 6:
                    current_over += 1
                    current_ball = 1
                else:
                    current_ball += 1
                return ob

            for _ in range(fours):
                ob = next_ball()
                ball_events.append(BallEvent(match_id=match.id, innings=2, over_number=current_over, ball_number=current_over*6+current_ball, over_ball=ob, batter_id=player.id, bowler_id=bowler.id, runs_off_bat=4, extras=0, total_runs=4, event_type=BallEventType.NORMAL))
            for _ in range(sixes):
                ob = next_ball()
                ball_events.append(BallEvent(match_id=match.id, innings=2, over_number=current_over, ball_number=current_over*6+current_ball, over_ball=ob, batter_id=player.id, bowler_id=bowler.id, runs_off_bat=6, extras=0, total_runs=6, event_type=BallEventType.NORMAL))
            for _ in range(singles):
                ob = next_ball()
                ball_events.append(BallEvent(match_id=match.id, innings=2, over_number=current_over, ball_number=current_over*6+current_ball, over_ball=ob, batter_id=player.id, bowler_id=bowler.id, runs_off_bat=1, extras=0, total_runs=1, event_type=BallEventType.NORMAL))
            for _ in range(max(0, dots)):
                ob = next_ball()
                ball_events.append(BallEvent(match_id=match.id, innings=2, over_number=current_over, ball_number=current_over*6+current_ball, over_ball=ob, batter_id=player.id, bowler_id=bowler.id, runs_off_bat=0, extras=0, total_runs=0, event_type=BallEventType.NORMAL))

            session.add_all(ball_events)
            await session.flush()
            print(f"Seeded {player.name}: {runs} runs off {balls} balls")

        await session.commit()
        print("Successfully seeded IPL 2026 Database!")

if __name__ == "__main__":
    asyncio.run(seed_data())