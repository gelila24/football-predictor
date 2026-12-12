"""API-Football (api-sports.io) free plan: 100 requests/day.

Used ONLY for what football-data.co.uk lacks: injuries/suspensions and
player importance (minutes, goals, assists). Every response is cached and a
daily request budget is enforced so the free plan never runs out mid-update.
"""
from __future__ import annotations
import difflib
import json
import time
from datetime import datetime, timezone
import requests

from ..config import API_FOOTBALL_KEY, API_FOOTBALL_DAILY_BUDGET, CACHE_DIR, INPUT_DIR

BASE = "https://v3.football.api-sports.io"
POS = {"Goalkeeper": "G", "Defender": "D", "Midfielder": "M", "Attacker": "F"}


class BudgetExceeded(RuntimeError):
    pass


class ApiFootball:
    def __init__(self, key: str = API_FOOTBALL_KEY, budget: int = API_FOOTBALL_DAILY_BUDGET):
        self.key, self.budget = key, budget
        self.budget_file = CACHE_DIR / "apifootball_budget.json"

    @property
    def enabled(self) -> bool:
        return bool(self.key)

    def _used_today(self) -> int:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if self.budget_file.exists():
            d = json.loads(self.budget_file.read_text())
            return d.get(today, 0)
        return 0

    def _count(self):
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self.budget_file.write_text(json.dumps({today: self._used_today() + 1}))

    def get(self, endpoint: str, params: dict, ttl_hours: float) -> dict:
        key = endpoint.strip("/").replace("/", "_") + "_" + "_".join(f"{k}-{v}" for k, v in sorted(params.items()))
        p = CACHE_DIR / f"af_{key}.json"
        if p.exists() and (time.time() - p.stat().st_mtime) < ttl_hours * 3600:
            return json.loads(p.read_text())
        if self._used_today() >= self.budget:
            if p.exists():
                return json.loads(p.read_text())  # stale is better than nothing
            raise BudgetExceeded(f"API-Football daily budget ({self.budget}) used up")
        r = requests.get(f"{BASE}/{endpoint}", params=params,
                         headers={"x-apisports-key": self.key}, timeout=30)
        self._count()
        r.raise_for_status()
        data = r.json()
        if data.get("errors"):
            raise RuntimeError(f"API-Football error: {data['errors']}")
        p.write_text(json.dumps(data))
        return data

    # ---- endpoints --------------------------------------------------------
    def next_fixtures(self, league: int, season: int, n: int = 10) -> list[dict]:
        return self.get("fixtures", {"league": league, "season": season, "next": n}, 6)["response"]

    def injuries(self, fixture_id: int) -> list[dict]:
        return self.get("injuries", {"fixture": fixture_id}, 6)["response"]

    def team_players(self, team_id: int, season: int) -> list[dict]:
        """Season stats for a squad (paginated; cached 7 days)."""
        out, page = [], 1
        while True:
            d = self.get("players", {"team": team_id, "season": season, "page": page}, 24 * 7)
            out += d["response"]
            if page >= d.get("paging", {}).get("total", 1):
                return out
            page += 1


def player_table(players: list[dict], team_id: int) -> dict[int, dict]:
    """player_id -> {name, pos, minutes, goals, assists} for the given team."""
    table = {}
    for p in players:
        stats = [s for s in p["statistics"] if s["team"]["id"] == team_id] or p["statistics"][:1]
        if not stats:
            continue
        g = stats[0]
        table[p["player"]["id"]] = {
            "name": p["player"]["name"],
            "pos": POS.get(g["games"].get("position") or "", "M"),
            "minutes": g["games"].get("minutes") or 0,
            "goals": g["goals"].get("total") or 0,
            "assists": g["goals"].get("assists") or 0,
        }
    return table


def match_team_name(api_name: str, fd_names: list[str]) -> str | None:
    """Map an API-Football team name to the football-data.co.uk name."""
    overrides_file = INPUT_DIR / "team_name_overrides.json"
    if overrides_file.exists():
        ov = json.loads(overrides_file.read_text())
        if api_name in ov:
            return ov[api_name]
    simple = {n: n.lower().replace("manchester", "man").replace("united", "united")
              .replace("nottingham forest", "nott'm forest").replace(" fc", "") for n in fd_names}
    target = api_name.lower().replace("manchester", "man").replace(" fc", "") \
        .replace("nottingham forest", "nott'm forest").replace("wolverhampton wanderers", "wolves") \
        .replace("tottenham hotspur", "tottenham").replace("brighton & hove albion", "brighton")
    best = difflib.get_close_matches(target, list(simple.values()), n=1, cutoff=0.5)
    if not best:
        return None
    return next(k for k, v in simple.items() if v == best[0])
