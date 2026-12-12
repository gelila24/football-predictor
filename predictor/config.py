"""Central settings. Everything here uses FREE data sources only."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"          # football-data.co.uk CSVs
CACHE_DIR = ROOT / "data" / "cache"      # API + weather cache
INPUT_DIR = ROOT / "data" / "input"      # manual files (injuries.json, team_locations.csv)
OUTPUT_DIR = ROOT / "output"             # predictions.json, backtest reports

for d in (RAW_DIR, CACHE_DIR, INPUT_DIR, OUTPUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

# fd_code = football-data.co.uk file code, api_id = API-Football league id
LEAGUES = {
    "EPL":          {"name": "Premier League", "fd_code": "E0",  "api_id": 39,  "country": "GB"},
    "Championship": {"name": "Championship",   "fd_code": "E1",  "api_id": 40,  "country": "GB"},
    "LaLiga":       {"name": "La Liga",        "fd_code": "SP1", "api_id": 140, "country": "ES"},
    "SerieA":       {"name": "Serie A",        "fd_code": "I1",  "api_id": 135, "country": "IT"},
    "Bundesliga":   {"name": "Bundesliga",     "fd_code": "D1",  "api_id": 78,  "country": "DE"},
    "Ligue1":       {"name": "Ligue 1",        "fd_code": "F1",  "api_id": 61,  "country": "FR"},
}

DEFAULT_LEAGUE = "EPL"
HISTORY_SEASONS = 8          # how many past seasons to download / train on

# API-Football free plan: 100 requests/day. Keep a safety margin.
API_FOOTBALL_KEY = os.environ.get("API_FOOTBALL_KEY", "")
API_FOOTBALL_DAILY_BUDGET = 90

# ---- Model settings -------------------------------------------------------
ELO = {"start": 1500, "k": 20, "home_adv": 60, "season_regress": 0.2, "new_team_start": 1430}
DIXON_COLES = {"xi": 0.0019, "window_days": 730, "ridge": 0.02, "refit_every_days": 7, "max_goals": 10}
FORM_WINDOWS = (5, 10)

# Injury adjustment (heuristic: no free historical injury data exists to learn these).
# A replacement player is not "zero", so impacts are damped.
INJURY = {
    "attack_ga_weight": 0.5,      # share of team goal contributions lost * this
    "attack_cap": 0.30,           # max 30% reduction of a team's expected goals
    "defence_weights": {"G": 0.12, "D": 0.05, "M": 0.02, "F": 0.0},
    "defence_cap": 0.25,          # max 25% increase of opponent expected goals
    "manual_levels": {"key": (0.10, 0.04), "regular": (0.04, 0.02), "squad": (0.01, 0.0)},
}

# Weather heuristic for goal totals (only affects scorelines / over-under, H/D/A learns weather itself)
WEATHER = {"heavy_rain_mm": 4.0, "strong_wind_kmh": 40.0, "goal_factor": 0.93}

# Per-outcome calibration on top of the blend. Compare "ensemble" vs
# "ensemble_uncalibrated" in output/backtest_<league>.md and switch off if it doesn't help.
CALIBRATE = False
