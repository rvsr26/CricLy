import asyncio
import sys
import os

# Add the parent directory to the path so we can import 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import engine, Base, AsyncSessionLocal
from app.db.models import (
    Team, Player, Series, MatchFormat, SeriesStatus,
    PlayerTournamentStat, TournamentRecord
)
import uuid

async def get_or_create_team(db: AsyncSession, name: str, short_name: str) -> Team:
    if not name:
        return None
    stmt = select(Team).where(Team.name == name)
    result = await db.execute(stmt)
    team = result.scalar_one_or_none()
    if not team:
        team = Team(name=name, short_name=short_name)
        db.add(team)
        await db.flush()
    return team

async def get_or_create_player(db: AsyncSession, name: str, team_id: uuid.UUID = None, role: str = "Batsman") -> Player:
    if not name:
        return None
    stmt = select(Player).where(Player.name == name)
    result = await db.execute(stmt)
    player = result.scalar_one_or_none()
    if not player:
        player = Player(name=name, team_id=team_id, role=role)
        db.add(player)
        await db.flush()
    return player

async def seed_data():
    async with engine.begin() as conn:
        # We assume tables are already created or we can create them if missing
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # IPL 2026
        rcb = await get_or_create_team(db, "Royal Challengers Bengaluru", "RCB")
        gt = await get_or_create_team(db, "Gujarat Titans", "GT")
        
        ipl = Series(
            name="IPL 2026",
            short_name="IPL",
            season="2026",
            format=MatchFormat.T20,
            status=SeriesStatus.COMPLETED,
            total_matches=74,
            champion_id=rcb.id,
            runner_up_id=gt.id
        )
        db.add(ipl)
        await db.flush()

        # IPL Top Batters
        ipl_batters = [
            ("Vaibhav Sooryavanshi", 776),
            ("Shubman Gill", 732),
            ("Sai Sudharsan", 722),
            ("Virat Kohli", 675),
            ("Heinrich Klaasen", 624)
        ]
        for name, runs in ipl_batters:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=ipl.id, runs=runs))
            
        # IPL Top Bowlers
        ipl_bowlers = [
            ("Kagiso Rabada", 29),
            ("Bhuvneshwar Kumar", 28),
            ("Jofra Archer", 25),
            ("Anshul Kamboj", 21),
            ("Rashid Khan", 21)
        ]
        for name, wkts in ipl_bowlers:
            p = await get_or_create_player(db, name, role="Bowler")
            db.add(PlayerTournamentStat(player_id=p.id, series_id=ipl.id, wickets=wkts))

        db.add(TournamentRecord(series_id=ipl.id, record_type="tournament_run_rate", record_value="9.52", description="Highest for an IPL season at that point"))


        # ICC Men's T20 WC 2026
        ind = await get_or_create_team(db, "India", "IND")
        nz = await get_or_create_team(db, "New Zealand", "NZ")
        wc = Series(
            name="ICC Men's T20 World Cup 2026",
            short_name="T20 WC",
            season="2026",
            format=MatchFormat.T20,
            status=SeriesStatus.COMPLETED,
            total_matches=55,
            champion_id=ind.id,
            runner_up_id=nz.id
        )
        db.add(wc)
        await db.flush()

        for name, runs in [("Sahibzada Farhan", 383), ("Tim Seifert", 326), ("Sanju Samson", 321), ("Ishan Kishan", 317), ("Finn Allen", 298)]:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=wc.id, runs=runs))
        
        bumrah = await get_or_create_player(db, "Jasprit Bumrah", ind.id, "Bowler")
        db.add(PlayerTournamentStat(player_id=bumrah.id, series_id=wc.id, wickets=14, economy=6.21))
        db.add(TournamentRecord(series_id=wc.id, record_type="best_bowling", player_id=bumrah.id, record_value="4/15", description="Best final figures"))
        db.add(TournamentRecord(series_id=wc.id, record_type="most_centuries", player_id=(await get_or_create_player(db, "Sahibzada Farhan")).id, record_value="2", description="Against Sri Lanka and Namibia"))


        # Women's T20 WC 2026
        aus_w = await get_or_create_team(db, "Australia Women", "AUS-W")
        eng_w = await get_or_create_team(db, "England Women", "ENG-W")
        wwc = Series(
            name="Women's T20 World Cup 2026",
            short_name="WT20 WC",
            season="2026",
            format=MatchFormat.T20,
            status=SeriesStatus.COMPLETED,
            champion_id=aus_w.id,
            runner_up_id=eng_w.id
        )
        db.add(wwc)
        await db.flush()

        danni = await get_or_create_player(db, "Danni Wyatt-Hodge")
        db.add(PlayerTournamentStat(player_id=danni.id, series_id=wwc.id, runs=302, average=60.40, strike_rate=149.50))
        
        charani = await get_or_create_player(db, "Sree Charani", ind.id, "Bowler")
        db.add(PlayerTournamentStat(player_id=charani.id, series_id=wwc.id, wickets=14, average=8.35, economy=5.85))
        db.add(TournamentRecord(series_id=wwc.id, record_type="best_bowling", player_id=charani.id, record_value="4/19"))
        
        molineux = await get_or_create_player(db, "Sophie Molineux", aus_w.id, "Bowler")
        db.add(PlayerTournamentStat(player_id=molineux.id, series_id=wwc.id, wickets=11, average=14.72, economy=6.75))
        db.add(TournamentRecord(series_id=wwc.id, record_type="team_streak", team_id=aus_w.id, record_value="7-0", description="Undefeated in tournament"))


        # PSL 2026
        psl = Series(name="Pakistan Super League 2026", short_name="PSL", season="2026", format=MatchFormat.T20, status=SeriesStatus.COMPLETED, total_matches=44)
        db.add(psl)
        await db.flush()
        for name, runs in [("Babar Azam", 588), ("Kusal Mendis", 550)]:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=psl.id, runs=runs))
        for name, wkts in [("Sufyan Moqim", 22), ("Mohammad Ali", 20), ("Shadab Khan", 17)]:
            p = await get_or_create_player(db, name, role="Bowler")
            db.add(PlayerTournamentStat(player_id=p.id, series_id=psl.id, wickets=wkts))


        # MLC 2026
        lakr = await get_or_create_team(db, "Los Angeles Knight Riders", "LAKR")
        wf = await get_or_create_team(db, "Washington Freedom", "WF")
        mlc = Series(name="Major League Cricket 2026", short_name="MLC", season="2026", format=MatchFormat.T20, status=SeriesStatus.COMPLETED, total_matches=34, champion_id=lakr.id, runner_up_id=wf.id)
        db.add(mlc)
        await db.flush()
        for name, runs in [("Andries Gous", 547), ("Matthew Short", 513), ("Lhuan-dre Pretorius", 465)]:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=mlc.id, runs=runs))
        for name, wkts in [("Sunil Narine", 18), ("Andre Russell", 18), ("Ottneil Baartman", 18)]:
            p = await get_or_create_player(db, name, role="Bowler")
            db.add(PlayerTournamentStat(player_id=p.id, series_id=mlc.id, wickets=wkts))


        # WPL 2026
        dc = await get_or_create_team(db, "Delhi Capitals", "DC")
        wpl = Series(name="Women's Premier League 2026", short_name="WPL", season="2026", format=MatchFormat.T20, status=SeriesStatus.COMPLETED, champion_id=rcb.id, runner_up_id=dc.id)
        db.add(wpl)
        await db.flush()
        for name, runs in [("Smriti Mandhana", 377), ("Harmanpreet Kaur", 342), ("Nat Sciver-Brunt", 321), ("Lizelle Lee", 320), ("Laura Wolvaardt", 317)]:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=wpl.id, runs=runs))
        for name, wkts in [("Sophie Devine", 17), ("Nandani Sharma", 17), ("Nadine de Klerk", 16), ("Amelia Kerr", 14), ("Sree Charani", 14), ("Chinelle Henry", 14)]:
            p = await get_or_create_player(db, name, role="Bowler")
            db.add(PlayerTournamentStat(player_id=p.id, series_id=wpl.id, wickets=wkts))
            
        nsb = await get_or_create_player(db, "Nat Sciver-Brunt")
        db.add(TournamentRecord(series_id=wpl.id, record_type="highest_score", player_id=nsb.id, record_value="100*"))
        hk = await get_or_create_player(db, "Harmanpreet Kaur")
        db.add(TournamentRecord(series_id=wpl.id, record_type="most_sixes", player_id=hk.id, record_value="13"))


        # SA20 2026
        sec = await get_or_create_team(db, "Sunrisers Eastern Cape", "SEC")
        pc = await get_or_create_team(db, "Pretoria Capitals", "PC")
        sa20 = Series(name="SA20 2026", short_name="SA20", season="2026", format=MatchFormat.T20, status=SeriesStatus.COMPLETED, total_matches=34, champion_id=sec.id, runner_up_id=pc.id)
        db.add(sa20)
        await db.flush()
        for name, runs in [("Quinton de Kock", 390), ("Dewald Brevis", 370), ("Ryan Rickelton", 337), ("Sherfane Rutherford", 334), ("Aiden Markram", 309)]:
            p = await get_or_create_player(db, name)
            db.add(PlayerTournamentStat(player_id=p.id, series_id=sa20.id, runs=runs))
        for name, wkts in [("Ottneil Baartman", 20), ("Anrich Nortje", 18), ("Sikandar Raza", 15), ("Marco Jansen", 13), ("Nqobani Mokoena", 13)]:
            p = await get_or_create_player(db, name, role="Bowler")
            db.add(PlayerTournamentStat(player_id=p.id, series_id=sa20.id, wickets=wkts))

        db.add(TournamentRecord(series_id=sa20.id, record_type="most_sixes", player_id=(await get_or_create_player(db, "Dewald Brevis")).id, record_value="30"))

        await db.commit()
        print("Successfully seeded 2026 tournaments!")

if __name__ == "__main__":
    asyncio.run(seed_data())
