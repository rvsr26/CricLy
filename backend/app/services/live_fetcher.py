"""
Live Match Fetcher Service
Generates and maintains realistic mock live cricket matches, simulating
ball-by-ball progression. Falls back gracefully if no API key is configured.
"""
import asyncio
import random
import logging
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import AsyncSessionLocal
from app.db.models import (
    Match, Team, Player, BallEvent, Series, SeriesMatch,
    MatchStatus, MatchFormat, BallEventType, WicketType
)

logger = logging.getLogger(__name__)

# ── Rich Cricket Data for Realistic Mock Matches ─────────────────────────────

MOCK_FIXTURES = [
    {
        "team1": {"name": "India", "short": "IND", "primary_color": "#0033A0"},
        "team2": {"name": "Australia", "short": "AUS", "primary_color": "#FFCD00"},
        "venue": "Wankhede Stadium, Mumbai",
        "format": "T20",
        "series": "India vs Australia T20I Series 2026",
        "team1_players": [
            ("Rohit Sharma", "Batsman"), ("Virat Kohli", "Batsman"),
            ("KL Rahul", "Batsman"), ("Suryakumar Yadav", "Batsman"),
            ("Hardik Pandya", "All-rounder"), ("Ravindra Jadeja", "All-rounder"),
            ("Axar Patel", "All-rounder"), ("Jasprit Bumrah", "Bowler"),
            ("Mohammad Shami", "Bowler"), ("Kuldeep Yadav", "Bowler"),
            ("Arshdeep Singh", "Bowler"),
        ],
        "team2_players": [
            ("David Warner", "Batsman"), ("Travis Head", "Batsman"),
            ("Steven Smith", "Batsman"), ("Glenn Maxwell", "All-rounder"),
            ("Marcus Stoinis", "All-rounder"), ("Matthew Wade", "Batsman"),
            ("Pat Cummins", "Bowler"), ("Mitchell Starc", "Bowler"),
            ("Josh Hazlewood", "Bowler"), ("Adam Zampa", "Bowler"),
            ("Cameron Green", "All-rounder"),
        ],
    },
    {
        "team1": {"name": "England", "short": "ENG", "primary_color": "#003FBF"},
        "team2": {"name": "Pakistan", "short": "PAK", "primary_color": "#00604D"},
        "venue": "Eden Gardens, Kolkata",
        "format": "ODI",
        "series": "England vs Pakistan ODI Series 2026",
        "team1_players": [
            ("Jos Buttler", "Batsman"), ("Jonny Bairstow", "Batsman"),
            ("Joe Root", "Batsman"), ("Ben Stokes", "All-rounder"),
            ("Moeen Ali", "All-rounder"), ("Sam Curran", "All-rounder"),
            ("Liam Livingstone", "All-rounder"), ("Mark Wood", "Bowler"),
            ("Stuart Broad", "Bowler"), ("Jofra Archer", "Bowler"),
            ("Adil Rashid", "Bowler"),
        ],
        "team2_players": [
            ("Babar Azam", "Batsman"), ("Mohammad Rizwan", "Batsman"),
            ("Fakhar Zaman", "Batsman"), ("Iftikhar Ahmed", "All-rounder"),
            ("Shadab Khan", "All-rounder"), ("Imad Wasim", "All-rounder"),
            ("Shaheen Afridi", "Bowler"), ("Naseem Shah", "Bowler"),
            ("Haris Rauf", "Bowler"), ("Mohammad Nawaz", "Bowler"),
            ("Zaman Khan", "Bowler"),
        ],
    },
    {
        "team1": {"name": "South Africa", "short": "SA", "primary_color": "#007A4D"},
        "team2": {"name": "New Zealand", "short": "NZ", "primary_color": "#000000"},
        "venue": "Newlands, Cape Town",
        "format": "T20",
        "series": "South Africa vs New Zealand T20I 2026",
        "team1_players": [
            ("Quinton de Kock", "Batsman"), ("Temba Bavuma", "Batsman"),
            ("Rassie van der Dussen", "Batsman"), ("Aiden Markram", "All-rounder"),
            ("David Miller", "Batsman"), ("Marco Jansen", "All-rounder"),
            ("Kagiso Rabada", "Bowler"), ("Anrich Nortje", "Bowler"),
            ("Tabraiz Shamsi", "Bowler"), ("Keshav Maharaj", "Bowler"),
            ("Wayne Parnell", "Bowler"),
        ],
        "team2_players": [
            ("Kane Williamson", "Batsman"), ("Devon Conway", "Batsman"),
            ("Martin Guptill", "Batsman"), ("Glenn Phillips", "Batsman"),
            ("Daryl Mitchell", "All-rounder"), ("James Neesham", "All-rounder"),
            ("Mitchell Santner", "All-rounder"), ("Tim Southee", "Bowler"),
            ("Trent Boult", "Bowler"), ("Lockie Ferguson", "Bowler"),
            ("Ish Sodhi", "Bowler"),
        ],
    },
]

# Ball outcome probability distribution (weighted random)
BALL_OUTCOMES = [
    (0, 38),   # dot ball
    (1, 25),   # single
    (2, 12),   # two
    (3, 3),    # three
    (4, 10),   # four
    (6, 5),    # six
    ("W", 5),  # wicket
    ("WD", 1), # wide
    ("NB", 1), # no ball
]


def weighted_ball_outcome():
    outcomes, weights = zip(*BALL_OUTCOMES)
    return random.choices(outcomes, weights=weights, k=1)[0]


WICKET_TYPES = [
    (WicketType.CAUGHT, 45),
    (WicketType.BOWLED, 25),
    (WicketType.LBW, 15),
    (WicketType.RUN_OUT, 8),
    (WicketType.STUMPED, 5),
    (WicketType.HIT_WICKET, 2),
]

SHOT_TYPES = ["cover_drive", "pull", "flick", "cut", "straight_drive", "sweep", "lofted_drive", "glance", "upper_cut", "reverse_sweep"]
VENUES = ["Wankhede Stadium, Mumbai", "Eden Gardens, Kolkata", "M. Chinnaswamy Stadium, Bengaluru",
          "Narendra Modi Stadium, Ahmedabad", "MA Chidambaram Stadium, Chennai"]


def pick_wicket_type():
    types, weights = zip(*WICKET_TYPES)
    return random.choices(types, weights=weights, k=1)[0]


async def get_or_create_team(db: AsyncSession, name: str, short: str, color: str = "#ffffff") -> Team:
    result = await db.execute(select(Team).where(Team.name == name))
    team = result.scalar_one_or_none()
    if not team:
        team = Team(name=name, short_name=short, primary_color=color)
        db.add(team)
        await db.flush()
    return team


async def get_or_create_player(db: AsyncSession, name: str, team: Team, role: str) -> Player:
    result = await db.execute(select(Player).where(Player.name == name))
    player = result.scalar_one_or_none()
    if not player:
        player = Player(name=name, team_id=team.id, role=role)
        db.add(player)
        await db.flush()
    return player


async def get_or_create_series(db: AsyncSession, name: str, fmt: MatchFormat) -> Series:
    result = await db.execute(select(Series).where(Series.name == name))
    series = result.scalar_one_or_none()
    if not series:
        series = Series(
            name=name,
            short_name=name[:15],
            format=fmt,
            season="2026",
            status="ongoing",
        )
        db.add(series)
        await db.flush()
    return series


async def create_live_match(db: AsyncSession, fixture: dict) -> Match:
    """Create a new live match from a fixture definition."""
    fmt = MatchFormat.T20 if fixture["format"] == "T20" else MatchFormat.ODI
    total_overs = 20 if fmt == MatchFormat.T20 else 50

    team1 = await get_or_create_team(db, fixture["team1"]["name"], fixture["team1"]["short"], fixture["team1"].get("primary_color", "#fff"))
    team2 = await get_or_create_team(db, fixture["team2"]["name"], fixture["team2"]["short"], fixture["team2"].get("primary_color", "#fff"))

    t1_players = [await get_or_create_player(db, n, team1, r) for n, r in fixture["team1_players"]]
    t2_players = [await get_or_create_player(db, n, team2, r) for n, r in fixture["team2_players"]]

    series = await get_or_create_series(db, fixture["series"], fmt)

    toss_winner = random.choice([team1, team2])
    toss_decision = random.choice(["bat", "field"])
    batting_team = toss_winner if toss_decision == "bat" else (team2 if toss_winner.id == team1.id else team1)
    batting_players = t1_players if batting_team.id == team1.id else t2_players

    match = Match(
        title=f"{team1.name} vs {team2.name}",
        team1_id=team1.id,
        team2_id=team2.id,
        venue=fixture["venue"],
        format=fmt,
        status=MatchStatus.LIVE,
        total_overs=total_overs,
        toss_winner_id=toss_winner.id,
        toss_decision=toss_decision,
        batting_team_id=batting_team.id,
        start_time=datetime.now(timezone.utc),
        striker_id=batting_players[0].id,
        non_striker_id=batting_players[1].id,
    )
    db.add(match)
    await db.flush()

    # Link to series
    sm = SeriesMatch(series_id=series.id, match_id=match.id)
    db.add(sm)

    await db.commit()
    logger.info(f"Created live mock match: {match.title}")
    return match


async def simulate_over(db: AsyncSession, match_id: UUID):
    """Simulate a single over of cricket for a live match."""
    result = await db.execute(
        select(Match)
        .options(selectinload(Match.team1), selectinload(Match.team2))
        .where(Match.id == match_id)
    )
    match = result.scalar_one_or_none()
    if not match or match.status != MatchStatus.LIVE:
        return

    # Determine current over/ball counts
    inns = match.current_innings
    if inns == 1:
        balls_bowled = round(match.inn1_overs * 10) % 10 + int(match.inn1_overs) * 6
        wickets = match.inn1_wickets
        score = match.inn1_score
        total_overs = match.total_overs
    else:
        balls_bowled = round(match.inn2_overs * 10) % 10 + int(match.inn2_overs) * 6
        wickets = match.inn2_wickets
        score = match.inn2_score
        total_overs = match.total_overs
    
    over_num = balls_bowled // 6
    
    if over_num >= total_overs or wickets >= 10:
        # Move to next innings or complete match
        if inns == 1:
            match.current_innings = 2
            match.target = score + 1
            batting_team = match.team2_id if match.batting_team_id == match.team1_id else match.team1_id
            match.batting_team_id = batting_team
            
            # Get team2 players
            team_id = match.team2_id if match.batting_team_id == match.team1_id else match.team1_id
            t_result = await db.execute(
                select(Player).where(Player.team_id == team_id).limit(11)
            )
            new_batters = t_result.scalars().all()
            if len(new_batters) >= 2:
                match.striker_id = new_batters[0].id
                match.non_striker_id = new_batters[1].id
        else:
            # Match complete
            if score > (match.target or 0) - 1:
                winner = match.batting_team_id
            else:
                winner = match.team1_id if match.batting_team_id == match.team2_id else match.team2_id
            match.winner_id = winner
            match.status = MatchStatus.COMPLETED
            wins_by = abs(score - (match.inn1_score if inns == 2 else 0))
            match.result_description = f"Won by {10 - wickets} wickets" if score >= (match.target or 0) else f"Won by {wins_by} runs"
        await db.commit()
        return

    # Get batting and bowling players
    batting_team_id = match.batting_team_id
    bowling_team_id = match.team2_id if batting_team_id == match.team1_id else match.team1_id

    batting_r = await db.execute(select(Player).where(Player.team_id == batting_team_id).limit(11))
    bowling_r = await db.execute(select(Player).where(Player.team_id == bowling_team_id).limit(11))
    batting_players = batting_r.scalars().all()
    bowling_players = bowling_r.scalars().all()

    if not batting_players or not bowling_players:
        return

    striker = match.striker_id
    non_striker = match.non_striker_id
    if not striker:
        striker = batting_players[0].id
    if not non_striker:
        non_striker = batting_players[1].id if len(batting_players) > 1 else batting_players[0].id

    bowler = random.choice([p for p in bowling_players if p.role in ("Bowler", "All-rounder")] or bowling_players)
    
    batter_idx = next((i for i, p in enumerate(batting_players) if p.id == striker), 0)
    in_ball_num = 0  # balls in this over

    legal_balls_in_over = 0

    # Simulate up to 6 legal balls in this over
    ball_num_abs = balls_bowled
    while legal_balls_in_over < 6:
        outcome = weighted_ball_outcome()
        event_type = BallEventType.NORMAL
        is_wicket = False
        wicket_type = None
        runs_off_bat = 0
        extras = 0
        total_runs = 0
        dismissed_id = None

        if outcome == "WD":
            event_type = BallEventType.WIDE
            extras = 1
            total_runs = 1
        elif outcome == "NB":
            event_type = BallEventType.NO_BALL
            extras = 1
            runs_off_bat = random.choices([0, 1, 4, 6], weights=[50, 30, 15, 5])[0]
            total_runs = runs_off_bat + 1
        elif outcome == "W":
            is_wicket = True
            wicket_type = pick_wicket_type()
            dismissed_id = striker
            event_type = BallEventType.WICKET
            legal_balls_in_over += 1
            ball_num_abs += 1
            wickets += 1
            # Next batter
            batter_idx += 1
            if batter_idx < len(batting_players):
                next_batter = batting_players[batter_idx].id
            else:
                next_batter = striker  # All out, just keep last batter
        else:
            runs_off_bat = int(outcome)
            total_runs = runs_off_bat
            if runs_off_bat % 2 == 1:  # odd runs - rotate strike
                striker, non_striker = non_striker, striker
            legal_balls_in_over += 1
            ball_num_abs += 1

        score += total_runs
        curr_over = ball_num_abs // 6
        curr_over_ball = ball_num_abs % 6
        over_ball_fmt = float(f"{curr_over}.{curr_over_ball}")

        ball = BallEvent(
            match_id=match.id,
            innings=inns,
            over_number=curr_over,
            ball_number=ball_num_abs,
            over_ball=over_ball_fmt,
            batter_id=striker,
            bowler_id=bowler.id,
            runs_off_bat=runs_off_bat,
            extras=extras,
            total_runs=total_runs,
            event_type=event_type,
            is_wicket=is_wicket,
            wicket_type=wicket_type,
            dismissed_player_id=dismissed_id,
            shot_type=random.choice(SHOT_TYPES) if runs_off_bat > 0 else None,
            score_at_ball=score,
            wickets_at_ball=wickets,
        )
        db.add(ball)

        if is_wicket:
            if batter_idx < len(batting_players):
                striker = batting_players[batter_idx].id

        # Check if all out
        if wickets >= 10:
            break

        # Rotate strike at end of over (even if no runs)
        if legal_balls_in_over == 6:
            striker, non_striker = non_striker, striker

        # Check DLS / target chase
        if inns == 2 and match.target and score >= match.target:
            break

    # Update match state
    total_balls = ball_num_abs
    overs_dec = total_balls // 6 + (total_balls % 6) / 10
    if inns == 1:
        match.inn1_score = score
        match.inn1_wickets = wickets
        match.inn1_overs = overs_dec
    else:
        match.inn2_score = score
        match.inn2_wickets = wickets
        match.inn2_overs = overs_dec

    match.striker_id = striker
    match.non_striker_id = non_striker

    # Check end conditions
    if inns == 2 and match.target and score >= match.target:
        match.winner_id = match.batting_team_id
        match.status = MatchStatus.COMPLETED
        match.result_description = f"Won by {10 - wickets} wickets"
    elif wickets >= 10 and inns == 2:
        winner = match.team1_id if match.batting_team_id == match.team2_id else match.team2_id
        match.winner_id = winner
        match.status = MatchStatus.COMPLETED
        match.result_description = f"Won by {score - (match.inn1_score if inns == 2 else match.inn2_score)} runs"

    await db.commit()
    logger.info(f"Simulated over for {match.title} - Inn{inns}: {score}/{wickets} ({overs_dec})")


# ── Background Task ───────────────────────────────────────────────────────────

_running = False
_task: Optional[asyncio.Task] = None


async def _live_match_loop():
    """Background loop: creates matches and simulates overs every 15s."""
    global _running
    logger.info("LiveMatchFetcher started.")
    
    # Create initial set of matches
    async with AsyncSessionLocal() as db:
        for fixture in MOCK_FIXTURES:
            # Check if match already exists
            result = await db.execute(
                select(Match).where(Match.title == f"{fixture['team1']['name']} vs {fixture['team2']['name']}", Match.status == MatchStatus.LIVE)
            )
            existing = result.scalar_one_or_none()
            if not existing:
                try:
                    await create_live_match(db, fixture)
                except Exception as e:
                    logger.error(f"Error creating match {fixture['team1']['name']} vs {fixture['team2']['name']}: {e}")

    while _running:
        try:
            async with AsyncSessionLocal() as db:
                # Get all live matches
                result = await db.execute(select(Match.id).where(Match.status == MatchStatus.LIVE))
                live_ids = [row[0] for row in result.fetchall()]
            
            for match_id in live_ids:
                async with AsyncSessionLocal() as db:
                    await simulate_over(db, match_id)
            
            # If no live matches, create new ones
            if not live_ids:
                async with AsyncSessionLocal() as db:
                    fixture = random.choice(MOCK_FIXTURES)
                    try:
                        await create_live_match(db, fixture)
                    except Exception as e:
                        logger.error(f"Error creating replacement match: {e}")

        except Exception as e:
            logger.error(f"LiveMatchFetcher loop error: {e}")
        
        await asyncio.sleep(15)  # Simulate one over every 15 seconds
    
    logger.info("LiveMatchFetcher stopped.")


def start_live_fetcher():
    global _running, _task
    _running = True
    _task = asyncio.create_task(_live_match_loop())
    return _task


def stop_live_fetcher():
    global _running, _task
    _running = False
    if _task:
        _task.cancel()
