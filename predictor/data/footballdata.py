"""football-data.co.uk loader (free, no API key).

Gives per-match: results, half-time score, shots, shots on target, corners,
fouls, cards, referee (top leagues) and bookmaker odds from many bookmakers.
fixtures.csv lists the upcoming round WITH odds.
"""
from __future__ import annotations
from datetime import date
from pathlib import Path
import io
import pandas as pd
import requests

from ..config import RAW_DIR

SEASON_URL = "https://www.football-data.co.uk/mmz4281/{season}/{code}.csv"
FIXTURES_URL = "https://www.football-data.co.uk/fixtures.csv"

ODDS_PRIORITY = [("AvgH", "AvgD", "AvgA"), ("BbAvH", "BbAvD", "BbAvA"),
                 ("PSH", "PSD", "PSA"), ("B365H", "B365D", "B365A")]

COLMAP = {"HomeTeam": "home", "AwayTeam": "away", "FTHG": "hg", "FTAG": "ag",
          "HTHG": "hthg", "HTAG": "htag", "HS": "hs", "AS": "as_", "HST": "hst",
          "AST": "ast", "HC": "hc", "AC": "ac", "HF": "hf", "AF": "af",
          "HY": "hy", "AY": "ay", "HR": "hr", "AR": "ar", "Referee": "referee"}


def season_code(start_year: int) -> str:
    return f"{start_year % 100:02d}{(start_year + 1) % 100:02d}"


def current_season_start(today: date | None = None) -> int:
    today = today or date.today()
    return today.year if today.month >= 7 else today.year - 1


def download_seasons(code: str, n_seasons: int, refresh_current: bool = True) -> list[Path]:
    start = current_season_start()
    paths = []
    for y in range(start - n_seasons + 1, start + 1):
        p = RAW_DIR / f"{code}_{season_code(y)}.csv"
        if not p.exists() or (refresh_current and y == start):
            r = requests.get(SEASON_URL.format(season=season_code(y), code=code), timeout=30)
            if r.status_code == 200 and len(r.content) > 200:
                p.write_bytes(r.content)
        if p.exists():
            paths.append(p)
    return paths


def _read_csv(path_or_bytes) -> pd.DataFrame:
    if isinstance(path_or_bytes, (bytes, bytearray)):
        path_or_bytes = io.BytesIO(path_or_bytes)
    return pd.read_csv(path_or_bytes, encoding="latin-1", on_bad_lines="skip")


def normalise(raw: pd.DataFrame, season: str | None = None) -> pd.DataFrame:
    raw = raw.dropna(subset=["HomeTeam", "AwayTeam"]).copy()
    df = raw.rename(columns=COLMAP)
    df["date"] = pd.to_datetime(raw["Date"], dayfirst=True, errors="coerce")
    if "Time" in raw:
        t = pd.to_timedelta(raw["Time"].astype(str).str.slice(0, 5) + ":00", errors="coerce")
        df["kickoff"] = df["date"] + t.fillna(pd.Timedelta(hours=15))
    else:
        df["kickoff"] = df["date"] + pd.Timedelta(hours=15)
    for h, d, a in ODDS_PRIORITY:
        if h in raw.columns and raw[h].notna().mean() > 0.5:
            df["odds_h"], df["odds_d"], df["odds_a"] = raw[h], raw[d], raw[a]
            break
    for c in ["odds_h", "odds_d", "odds_a", "referee", *COLMAP.values()]:
        if c not in df:
            df[c] = pd.NA
    df["season"] = season
    keep = ["season", "date", "kickoff", "home", "away", "hg", "ag", "hthg", "htag", "hs", "as_",
            "hst", "ast", "hc", "ac", "hf", "af", "hy", "ay", "hr", "ar", "referee",
            "odds_h", "odds_d", "odds_a"]
    df = df[keep]
    num = [c for c in keep if c not in ("season", "date", "kickoff", "home", "away", "referee")]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce")
    df["home"] = df["home"].str.strip()
    df["away"] = df["away"].str.strip()
    return df.dropna(subset=["date"])


def load_history(paths: list[Path]) -> pd.DataFrame:
    frames = [normalise(_read_csv(p), season=p.stem.split("_")[-1]) for p in paths]
    df = pd.concat(frames, ignore_index=True)
    return df.sort_values("kickoff").reset_index(drop=True)


def load_upcoming(code: str) -> pd.DataFrame:
    """Upcoming fixtures (with odds) for one league from fixtures.csv."""
    r = requests.get(FIXTURES_URL, timeout=30)
    r.raise_for_status()
    raw = _read_csv(r.content)
    raw.columns = [c.lstrip("﻿").lstrip("ï»¿") for c in raw.columns]
    raw = raw[raw["Div"] == code]
    df = normalise(raw, season=season_code(current_season_start()))
    df[["hg", "ag"]] = float("nan")
    return df
