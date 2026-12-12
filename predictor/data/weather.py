"""Open-Meteo weather (free, no key): geocoding, historical archive, 16-day forecast."""
from __future__ import annotations
import csv
import hashlib
import json
from pathlib import Path
import pandas as pd
import requests

from ..config import CACHE_DIR, INPUT_DIR

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
HOURLY = "temperature_2m,precipitation,wind_speed_10m"
LOC_FILE = INPUT_DIR / "team_locations.csv"

# Home city per club (football-data.co.uk names). Add rows for other leagues
# in data/input/team_cities.csv (columns: team,city,country_code).
EPL_CITIES = {
    "Arsenal": "London", "Aston Villa": "Birmingham", "Bournemouth": "Bournemouth",
    "Brentford": "London", "Brighton": "Brighton", "Burnley": "Burnley", "Chelsea": "London",
    "Crystal Palace": "London", "Everton": "Liverpool", "Fulham": "London", "Leeds": "Leeds",
    "Liverpool": "Liverpool", "Man City": "Manchester", "Man United": "Manchester",
    "Newcastle": "Newcastle upon Tyne", "Nott'm Forest": "Nottingham", "Sunderland": "Sunderland",
    "Tottenham": "London", "West Ham": "London", "Wolves": "Wolverhampton", "Leicester": "Leicester",
    "Southampton": "Southampton", "Ipswich": "Ipswich", "Sheffield United": "Sheffield",
    "Luton": "Luton", "Watford": "Watford", "Norwich": "Norwich", "West Brom": "West Bromwich",
    "Middlesbrough": "Middlesbrough", "Coventry": "Coventry", "Hull": "Hull", "Stoke": "Stoke-on-Trent",
    "Swansea": "Swansea", "Cardiff": "Cardiff", "Huddersfield": "Huddersfield",
    # Championship / League One regulars
    "Bristol City": "Bristol", "QPR": "London", "Sheffield Weds": "Sheffield", "Millwall": "London",
    "Charlton": "London", "Blackburn": "Blackburn", "Derby": "Derby", "Preston": "Preston",
    "Portsmouth": "Portsmouth", "Oxford": "Oxford", "Plymouth": "Plymouth", "Birmingham": "Birmingham",
    "Wrexham": "Wrexham", "Reading": "Reading", "Rotherham": "Rotherham", "Blackpool": "Blackpool",
    "Barnsley": "Barnsley", "Bolton": "Bolton", "Wigan": "Wigan", "Peterboro": "Peterborough",
    "Bristol Rvs": "Bristol", "Leyton Orient": "London", "Wycombe": "High Wycombe", "Exeter": "Exeter",
    "Lincoln": "Lincoln", "Stockport": "Stockport", "Mansfield": "Mansfield", "Northampton": "Northampton",
    "Burton": "Burton upon Trent", "Cambridge": "Cambridge", "Shrewsbury": "Shrewsbury",
    "Crawley Town": "Crawley", "Doncaster": "Doncaster", "Port Vale": "Stoke-on-Trent",
    "AFC Wimbledon": "London", "Bradford": "Bradford", "Stevenage": "Stevenage",
}


def _cache(key: str) -> Path:
    return CACHE_DIR / f"wx_{hashlib.md5(key.encode()).hexdigest()}.json"


def _get_json(url: str, params: dict, cache_extra: str = "") -> dict:
    p = _cache(url + json.dumps(params, sort_keys=True) + cache_extra)
    if p.exists():
        return json.loads(p.read_text())
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    p.write_text(json.dumps(data))
    return data


def geocode(city: str, country_code: str = "GB") -> tuple[float, float] | None:
    res = _get_json(GEO_URL, {"name": city, "count": 5, "countryCode": country_code}).get("results")
    if not res:
        return None
    return res[0]["latitude"], res[0]["longitude"]


def load_locations() -> dict[str, tuple[float, float]]:
    if not LOC_FILE.exists():
        return {}
    with LOC_FILE.open() as f:
        return {r["team"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)}


def build_locations(teams, country_code="GB") -> dict[str, tuple[float, float]]:
    """Geocode every team's home city once and save to team_locations.csv."""
    cities = dict(EPL_CITIES)
    extra = INPUT_DIR / "team_cities.csv"
    if extra.exists():
        with extra.open() as f:
            for r in csv.DictReader(f):
                cities[r["team"]] = r["city"]
    locs = load_locations()
    for t in teams:
        if t in locs:
            continue
        ll = geocode(cities.get(t, t), country_code)
        if ll:
            locs[t] = ll
        else:
            print(f"[weather] no location for '{t}' - add it to data/input/team_cities.csv")
    with LOC_FILE.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["team", "lat", "lon"])
        for t, (la, lo) in sorted(locs.items()):
            w.writerow([t, la, lo])
    return locs


def _hourly_frame(data: dict) -> pd.DataFrame:
    h = data.get("hourly", {})
    df = pd.DataFrame({"time": pd.to_datetime(h.get("time", [])),
                       "temp": h.get("temperature_2m", []),
                       "precip": h.get("precipitation", []),
                       "wind": h.get("wind_speed_10m", [])})
    return df.set_index("time")


def historical_weather(matches: pd.DataFrame, locs: dict) -> pd.DataFrame:
    """One archive request per home team per season -> weather at kickoff for each match."""
    out = pd.DataFrame(index=matches.index, columns=["temp", "precip", "wind"], dtype=float)
    for (team, season), grp in matches.groupby(["home", "season"]):
        if team not in locs:
            continue
        lat, lon = locs[team]
        start, end = grp["kickoff"].min().date(), grp["kickoff"].max().date()
        try:
            hf = _hourly_frame(_get_json(ARCHIVE_URL, {
                "latitude": round(lat, 2), "longitude": round(lon, 2), "start_date": str(start),
                "end_date": str(end), "hourly": HOURLY, "timezone": "Europe/London"}))
        except requests.RequestException as e:
            print(f"[weather] archive failed for {team} {season}: {e}")
            continue
        for idx, ko in grp["kickoff"].items():
            t = ko.floor("h")
            if t in hf.index:
                out.loc[idx] = hf.loc[t, ["temp", "precip", "wind"]].values
    return out


def forecast_weather(fixtures: pd.DataFrame, locs: dict) -> pd.DataFrame:
    out = pd.DataFrame(index=fixtures.index, columns=["temp", "precip", "wind"], dtype=float)
    for idx, row in fixtures.iterrows():
        if row["home"] not in locs:
            continue
        lat, lon = locs[row["home"]]
        try:
            hf = _hourly_frame(_get_json(FORECAST_URL, {
                "latitude": round(lat, 2), "longitude": round(lon, 2), "hourly": HOURLY,
                "forecast_days": 16, "timezone": "Europe/London"},
                cache_extra=str(pd.Timestamp.now().date())))  # refresh forecast daily
        except requests.RequestException:
            continue
        t = row["kickoff"].floor("h")
        if t in hf.index:
            out.loc[idx] = hf.loc[t, ["temp", "precip", "wind"]].values
    return out
