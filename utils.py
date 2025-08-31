import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()
API_KEY = os.getenv("API_KEY")
COMPETITION = "PL"  # Premier League

HEADERS = {"X-Auth-Token": API_KEY}

# Fetch matches from today to 'days_ahead' days
def fetch_week_scores(days_ahead=20):
    today = datetime.today()
    end_date = (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
    start_date = today.strftime("%Y-%m-%d")
    url = f"https://api.football-data.org/v4/matches?competitions={COMPETITION}&dateFrom={start_date}&dateTo={end_date}"
    
    response = requests.get(url, headers=HEADERS).json()
    return response.get("matches", [])

# Filter live matches
def fetch_live_scores():
    matches = fetch_week_scores()
    return [m for m in matches if m["status"] == "LIVE"]

# Get upcoming matches
def fetch_upcoming_matches():
    matches = fetch_week_scores()
    return [m for m in matches if m["status"] == "SCHEDULED"]

# Get goal scorers for a match
def fetch_goal_scorers(match):
    scorers = []
    for event in match.get("goals", []):
        scorer_name = event.get("scorer", {}).get("name")
        team_name = event.get("team", {}).get("name")
        minute = event.get("minute")
        if scorer_name and team_name and minute is not None:
            scorers.append(f"{minute}' {scorer_name} ({team_name})")
    return scorers

# Get recent finished matches (last 'days_back' days)
def fetch_recent_matches(days_back=7):
    matches = []
    today = datetime.today()
    for i in range(days_back):
        date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        url = f"https://api.football-data.org/v4/matches?competitions={COMPETITION}&dateFrom={date}&dateTo={date}"
        response = requests.get(url, headers=HEADERS).json()
        for match in response.get("matches", []):
            if match["status"] == "FINISHED":
                matches.append(match)
    return matches

# Format match info for display
def format_match_info(match):
    home = match["homeTeam"]["name"]
    away = match["awayTeam"]["name"]
    score = match.get("score", {}).get("fullTime", {})
    home_goals = score.get("home") if score.get("home") is not None else 0
    away_goals = score.get("away") if score.get("away") is not None else 0
    scorers = fetch_goal_scorers(match)
    return {
        "home": home,
        "away": away,
        "home_goals": home_goals,
        "away_goals": away_goals,
        "scorers": scorers
    }
