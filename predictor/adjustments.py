"""Last-minute adjustments that history can't teach the model for free:
injuries/suspensions (API-Football or a manual injuries.json) and extreme weather
for goal totals. They change Dixon-Coles expected goals; the resulting shift in
H/D/A is then applied to the ensemble's probabilities."""
from __future__ import annotations
import json
import numpy as np

from .config import INJURY, WEATHER, INPUT_DIR
from .models.dixon_coles import outcome_probs


def impact_from_players(absent: list[dict], squad: dict[int, dict]) -> tuple[float, float, list[str]]:
    """absent: [{'id', 'type'}], squad: player_id -> stats. Returns (attack_loss, defence_loss, names)."""
    team_ga = sum(p["goals"] + 0.6 * p["assists"] for p in squad.values()) or 1.0
    max_min = max((p["minutes"] for p in squad.values()), default=0) or 1.0
    att = dfn = 0.0
    names = []
    for a in absent:
        p = squad.get(a["id"])
        if not p:
            continue
        doubt = 0.5 if "question" in (a.get("type") or "").lower() else 1.0
        share_ga = (p["goals"] + 0.6 * p["assists"]) / team_ga
        share_min = p["minutes"] / max_min
        att += doubt * (INJURY["attack_ga_weight"] * share_ga + (0.03 * share_min if p["pos"] in "MF" else 0))
        dfn += doubt * INJURY["defence_weights"][p["pos"]] * share_min
        if share_min > 0.4 or share_ga > 0.1:
            names.append(p["name"] + (" (doubtful)" if doubt < 1 else ""))
    return min(att, INJURY["attack_cap"]), min(dfn, INJURY["defence_cap"]), names


def impact_from_manual(entries: list[dict]) -> tuple[float, float, list[str]]:
    att = dfn = 0.0
    names = []
    for e in entries:
        a, d = INJURY["manual_levels"].get(e.get("importance", "regular"), (0.04, 0.02))
        if e.get("position") == "G":
            a, d = 0.0, d * 2.5
        elif e.get("position") == "D":
            a, d = a * 0.4, d * 1.5
        att += a; dfn += d
        if e.get("importance") in ("key", "regular"):
            names.append(e.get("player", "?"))
    return min(att, INJURY["attack_cap"]), min(dfn, INJURY["defence_cap"]), names


def load_manual_injuries() -> dict:
    p = INPUT_DIR / "injuries.json"
    return json.loads(p.read_text()) if p.exists() else {}


def adjust_rates(lam, mu, inj_h=(0, 0), inj_a=(0, 0), weather=None) -> tuple[float, float, list[str]]:
    notes = []
    (att_h, def_h), (att_a, def_a) = inj_h, inj_a
    lam2 = lam * (1 - att_h) * (1 + def_a)
    mu2 = mu * (1 - att_a) * (1 + def_h)
    if weather is not None:
        rain, wind = weather.get("precip"), weather.get("wind")
        if (rain is not None and not np.isnan(rain) and rain >= WEATHER["heavy_rain_mm"]) or \
           (wind is not None and not np.isnan(wind) and wind >= WEATHER["strong_wind_kmh"]):
            lam2 *= WEATHER["goal_factor"]; mu2 *= WEATHER["goal_factor"]
            notes.append("Heavy rain or strong wind forecast - fewer goals expected")
    return lam2, mu2, notes


def shift_probs(final: np.ndarray, M_before: np.ndarray, M_after: np.ndarray, damp: float) -> np.ndarray:
    """Apply the relative H/D/A change caused by the adjustments. damp<1 when the
    bookmaker odds (which already price in known injuries) carry weight."""
    before = np.array(outcome_probs(M_before))
    after = np.array(outcome_probs(M_after))
    ratio = (after / np.clip(before, 1e-9, None)) ** damp
    out = final * ratio
    return out / out.sum()
