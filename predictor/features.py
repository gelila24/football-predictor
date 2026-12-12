"""Leak-free pre-match features. One chronological pass: every feature for a
match uses only matches that finished BEFORE its kickoff.

Factor groups:
  strength    Elo ratings (goal-margin weighted, season regression)
  form        last 5/10 points, goals, shots, shots on target (overall + home-only/away-only)
  attack/def  goals and shot-quality proxies for and against
  schedule    rest days, games in the last 14 days (fatigue / congestion)
  table       points per game, position, gap to top-4 and to the drop (motivation)
  h2h         last 6 meetings
  referee     ref's home-win rate, goals, cards (shrunk to league average)
  discipline  cards per game (suspension risk)
  context     newly promoted, derby, travel distance, stage of season
  weather     temperature, rain, wind at kickoff
  market      bookmaker implied probabilities (margin removed)
"""
from __future__ import annotations
from collections import defaultdict, deque
import math
import numpy as np
import pandas as pd

from .config import ELO

HIST = 10


def _haversine(a, b) -> float:
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def _mean(seq, key, n=None):
    s = list(seq)[-n:] if n else list(seq)
    vals = [x[key] for x in s if x.get(key) is not None and not pd.isna(x[key])]
    return float(np.mean(vals)) if vals else np.nan


def market_probs(df: pd.DataFrame) -> pd.DataFrame:
    inv = 1 / df[["odds_h", "odds_d", "odds_a"]].astype(float)
    s = inv.sum(axis=1)
    out = inv.div(s, axis=0)
    out.columns = ["mkt_ph", "mkt_pd", "mkt_pa"]
    return out


class _Elo:
    def __init__(self):
        self.r: dict[str, float] = {}
        self.season: dict[str, str] = {}

    def get(self, team, season, seen_before):
        if team not in self.r:
            self.r[team] = ELO["start"] if not seen_before else ELO["new_team_start"]
            self.season[team] = season
        if self.season[team] != season:
            self.r[team] = (1 - ELO["season_regress"]) * self.r[team] + ELO["season_regress"] * ELO["start"]
            self.season[team] = season
        return self.r[team]

    def update(self, h, a, hg, ag):
        rh, ra = self.r[h], self.r[a]
        exp_h = 1 / (1 + 10 ** ((ra - rh - ELO["home_adv"]) / 400))
        res = 1.0 if hg > ag else 0.5 if hg == ag else 0.0
        gd = abs(hg - ag)
        mult = 1 if gd <= 1 else 1.5 if gd == 2 else (11 + gd) / 8
        delta = ELO["k"] * mult * (res - exp_h)
        self.r[h], self.r[a] = rh + delta, ra - delta


def build_features(matches: pd.DataFrame, locations: dict | None = None,
                   weather: pd.DataFrame | None = None) -> pd.DataFrame:
    """matches: history + (optionally) upcoming fixtures with hg/ag = NaN, sorted by kickoff."""
    matches = matches.sort_values("kickoff", kind="stable")
    locations = locations or {}
    hist = defaultdict(lambda: deque(maxlen=HIST))        # all games, team perspective
    hist_home = defaultdict(lambda: deque(maxlen=5))
    hist_away = defaultdict(lambda: deque(maxlen=5))
    last_dates = defaultdict(list)
    h2h = defaultdict(lambda: deque(maxlen=6))
    table = defaultdict(lambda: defaultdict(lambda: {"pts": 0, "gd": 0, "gf": 0, "p": 0}))
    ref = defaultdict(lambda: {"n": 0, "hw": 0, "goals": 0, "cards": 0})
    teams_by_season = defaultdict(set)
    seasons_order = list(dict.fromkeys(matches["season"]))
    for s in seasons_order:
        teams_by_season[s] = set(matches.loc[matches["season"] == s, "home"]) | \
                             set(matches.loc[matches["season"] == s, "away"])
    lg = {"n": 0, "hw": 0, "goals": 0, "cards": 0}
    elo = _Elo()
    seen = set()
    rows = []

    for idx, m in matches.iterrows():
        h, a, s, ko = m["home"], m["away"], m["season"], m["kickoff"]
        si = seasons_order.index(s)
        prev_teams = teams_by_season[seasons_order[si - 1]] if si > 0 else None
        f = {"idx": idx}
        eh, ea = elo.get(h, s, bool(seen)), elo.get(a, s, bool(seen))
        f.update(elo_h=eh, elo_a=ea, elo_diff=eh - ea + ELO["home_adv"],
                 elo_ph=1 / (1 + 10 ** (-(eh - ea + ELO["home_adv"]) / 400)))

        for side, t, venue_hist in (("h", h, hist_home), ("a", a, hist_away)):
            H = hist[t]
            for n in (5, 10):
                f[f"{side}_pts{n}"] = _mean(H, "pts", n)
            f[f"{side}_gf10"] = _mean(H, "gf")
            f[f"{side}_ga10"] = _mean(H, "ga")
            f[f"{side}_sh_for10"] = _mean(H, "sh_for")
            f[f"{side}_sh_ag10"] = _mean(H, "sh_ag")
            f[f"{side}_sot_for10"] = _mean(H, "sot_for")
            f[f"{side}_sot_ag10"] = _mean(H, "sot_ag")
            f[f"{side}_corners10"] = _mean(H, "corners")
            f[f"{side}_cards10"] = _mean(H, "cards")
            # finishing luck: goals vs shots on target (regresses to mean)
            sot = _mean(H, "sot_for")
            f[f"{side}_conv10"] = f[f"{side}_gf10"] / sot if sot and sot > 0 else np.nan
            V = venue_hist[t]
            f[f"{side}_venue_pts5"] = _mean(V, "pts")
            f[f"{side}_venue_gf5"] = _mean(V, "gf")
            f[f"{side}_venue_ga5"] = _mean(V, "ga")
            d = last_dates[t]
            f[f"{side}_rest"] = min((ko - d[-1]).days, 21) if d else np.nan
            f[f"{side}_games14"] = sum(1 for x in d[-6:] if (ko - x).days <= 14)
            T = table[s]
            st = T[t]
            f[f"{side}_ppg"] = st["pts"] / st["p"] if st["p"] else np.nan
            f[f"{side}_gdpg"] = st["gd"] / st["p"] if st["p"] else np.nan
            f[f"{side}_new"] = float(prev_teams is not None and t not in prev_teams)

        # league table position + motivation gaps
        T = table[s]
        n_teams = max(len(teams_by_season[s]), 2)
        ranking = sorted(teams_by_season[s], key=lambda t: (-T[t]["pts"], -T[t]["gd"], -T[t]["gf"]))
        pts_sorted = [T[t]["pts"] for t in ranking]
        played = np.mean([T[t]["p"] for t in ranking]) if ranking else 0
        for side, t in (("h", h), ("a", a)):
            pos = ranking.index(t) + 1 if t in ranking else n_teams / 2
            f[f"{side}_pos"] = pos
            f[f"{side}_gap_top4"] = T[t]["pts"] - pts_sorted[min(3, n_teams - 1)]
            f[f"{side}_gap_drop"] = T[t]["pts"] - pts_sorted[max(n_teams - 3, 0)]
        f["season_progress"] = played / (2 * (n_teams - 1))
        f["pos_diff"] = f["a_pos"] - f["h_pos"]

        # head to head (home-team perspective)
        key = tuple(sorted((h, a)))
        H2 = h2h[key]
        f["h2h_n"] = len(H2)
        f["h2h_gd"] = np.mean([g if hh == h else -g for hh, g in H2]) if H2 else np.nan

        # referee tendencies, shrunk toward league average (k=10 games)
        r = ref[m["referee"]] if isinstance(m["referee"], str) else None
        k = 10
        if lg["n"]:
            base_hw, base_g, base_c = lg["hw"] / lg["n"], lg["goals"] / lg["n"], lg["cards"] / lg["n"]
            rn = r["n"] if r else 0
            f["ref_hw"] = ((r["hw"] if r else 0) + k * base_hw) / (rn + k)
            f["ref_goals"] = ((r["goals"] if r else 0) + k * base_g) / (rn + k)
            f["ref_cards"] = ((r["cards"] if r else 0) + k * base_c) / (rn + k)
        else:
            f["ref_hw"] = f["ref_goals"] = f["ref_cards"] = np.nan

        # context
        lh, la_ = locations.get(h), locations.get(a)
        f["travel_km"] = _haversine(lh, la_) if lh and la_ else np.nan
        f["derby"] = float(f["travel_km"] < 25) if not pd.isna(f["travel_km"]) else 0.0
        f["month"] = ko.month
        f["weekday"] = ko.weekday()

        # diffs (help the model)
        f["form_diff5"] = f["h_pts5"] - f["a_pts5"] if not (pd.isna(f["h_pts5"]) or pd.isna(f["a_pts5"])) else np.nan
        f["sot_diff"] = (f["h_sot_for10"] - f["h_sot_ag10"]) - (f["a_sot_for10"] - f["a_sot_ag10"])
        f["rest_diff"] = f["h_rest"] - f["a_rest"]
        rows.append(f)

        # ---- update state with the result (skip upcoming fixtures) ----
        if pd.isna(m["hg"]) or pd.isna(m["ag"]):
            continue
        seen.add(h); seen.add(a)
        hg, ag = int(m["hg"]), int(m["ag"])
        elo.update(h, a, hg, ag)
        hp = 3 if hg > ag else 1 if hg == ag else 0
        ap = 3 if ag > hg else 1 if hg == ag else 0
        cards_h = (m["hy"] if not pd.isna(m["hy"]) else 0) + 2 * (m["hr"] if not pd.isna(m["hr"]) else 0)
        cards_a = (m["ay"] if not pd.isna(m["ay"]) else 0) + 2 * (m["ar"] if not pd.isna(m["ar"]) else 0)
        rec_h = {"pts": hp, "gf": hg, "ga": ag, "sh_for": m["hs"], "sh_ag": m["as_"],
                 "sot_for": m["hst"], "sot_ag": m["ast"], "corners": m["hc"], "cards": cards_h}
        rec_a = {"pts": ap, "gf": ag, "ga": hg, "sh_for": m["as_"], "sh_ag": m["hs"],
                 "sot_for": m["ast"], "sot_ag": m["hst"], "corners": m["ac"], "cards": cards_a}
        hist[h].append(rec_h); hist[a].append(rec_a)
        hist_home[h].append(rec_h); hist_away[a].append(rec_a)
        last_dates[h].append(ko); last_dates[a].append(ko)
        h2h[key].append((h, hg - ag))
        for t, p, gf, ga in ((h, hp, hg, ag), (a, ap, ag, hg)):
            st = table[s][t]
            st["pts"] += p; st["gd"] += gf - ga; st["gf"] += gf; st["p"] += 1
        tot_cards = cards_h + cards_a
        for bucket in ([ref[m["referee"]]] if isinstance(m["referee"], str) else []) + [lg]:
            bucket["n"] += 1; bucket["hw"] += hg > ag; bucket["goals"] += hg + ag; bucket["cards"] += tot_cards

    feats = pd.DataFrame(rows).set_index("idx")
    feats = feats.join(market_probs(matches))
    if weather is not None:
        feats = feats.join(weather.astype(float))
    else:
        feats[["temp", "precip", "wind"]] = np.nan
    return feats.loc[matches.index]


def target(matches: pd.DataFrame) -> pd.Series:
    """0 = home win, 1 = draw, 2 = away win (NaN for unplayed)."""
    y = np.where(matches["hg"] > matches["ag"], 0, np.where(matches["hg"] == matches["ag"], 1, 2)).astype(float)
    y[matches["hg"].isna().to_numpy()] = np.nan
    return pd.Series(y, index=matches.index)
