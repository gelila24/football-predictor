"""Synthetic league in football-data.co.uk format, for offline testing only.
Teams have hidden, drifting attack/defence strengths; results are simulated
from them, and bookmaker odds are the true probabilities plus noise and margin."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import poisson


def _probs(lam, mu, g=10):
    M = np.outer(poisson.pmf(range(g), lam), poisson.pmf(range(g), mu))
    return np.tril(M, -1).sum(), np.trace(M), np.triu(M, 1).sum()


def make_league(n_seasons=6, rounds_played_current=15, seed=7):
    rng = np.random.default_rng(seed)
    pool = [f"Team {c}" for c in "ABCDEFGHIJKLMNOPQRSTUVWX"]
    att = {t: rng.normal(0, 0.3) for t in pool}
    dfn = {t: rng.normal(0, 0.25) for t in pool}
    home_boost = {t: rng.normal(0.27, 0.08) for t in pool}
    locs = {t: (rng.uniform(50.5, 55.0), rng.uniform(-3.5, 0.5)) for t in pool}
    refs = [f"Ref {i}" for i in range(15)]
    ref_bias = {r: rng.normal(0, 0.05) for r in refs}
    league = pool[:20]
    rows, upcoming = [], []
    start = pd.Timestamp("2020-08-15 15:00")
    for s in range(n_seasons):
        season = f"{20+s:02d}{21+s:02d}"
        teams = list(league)
        rng.shuffle(teams)
        # circle-method double round robin
        n = len(teams)
        rounds = []
        arr = teams[:]
        for r in range(n - 1):
            pairs = [(arr[i], arr[n - 1 - i]) for i in range(n // 2)]
            rounds.append([(a, b) if r % 2 else (b, a) for a, b in pairs])
            arr = [arr[0]] + [arr[-1]] + arr[1:-1]
        rounds += [[(b, a) for a, b in rd] for rd in rounds]
        season_start = start + pd.DateOffset(years=s)
        last = s == n_seasons - 1
        for r, rd in enumerate(rounds):
            day = season_start + pd.Timedelta(days=7 * r + (3 if r % 6 == 5 else 0))
            for t in teams:  # strengths drift through the season
                att[t] += rng.normal(0, 0.015); dfn[t] += rng.normal(0, 0.012)
            for h, a in rd:
                ko = day + pd.Timedelta(hours=int(rng.choice([0, 2, 4])))
                ref = rng.choice(refs)
                rain = max(0, rng.normal(0.4, 1.5))
                lam = np.exp(0.05 + home_boost[h] + att[h] + dfn[a] + ref_bias[ref]) * (0.92 if rain > 4 else 1)
                mu = np.exp(0.05 + att[a] + dfn[h]) * (0.92 if rain > 4 else 1)
                ph, pd_, pa = _probs(lam, mu)
                noisy = np.array([ph, pd_, pa]) * np.exp(rng.normal(0, 0.06, 3))
                noisy /= noisy.sum()
                odds = 1 / (noisy * 1.05)
                row = {"season": season, "date": ko.normalize(), "kickoff": ko, "home": h, "away": a,
                       "referee": ref, "odds_h": odds[0], "odds_d": odds[1], "odds_a": odds[2],
                       "_rain": rain}
                if last and r >= rounds_played_current:
                    if r == rounds_played_current:
                        upcoming.append(row)
                    continue
                hg, ag = rng.poisson(lam), rng.poisson(mu)
                hs, as_ = rng.poisson(lam * 8 + 4), rng.poisson(mu * 8 + 4)
                row.update(hg=hg, ag=ag, hthg=rng.binomial(hg, 0.45), htag=rng.binomial(ag, 0.45),
                           hs=hs, as_=as_, hst=min(hs, rng.poisson(lam * 3 + 1.2)),
                           ast=min(as_, rng.poisson(mu * 3 + 1.2)), hc=rng.poisson(5.5), ac=rng.poisson(4.5),
                           hf=rng.poisson(11), af=rng.poisson(11.5), hy=rng.poisson(1.6), ay=rng.poisson(1.9),
                           hr=rng.binomial(1, 0.04), ar=rng.binomial(1, 0.05))
                rows.append(row)
        # relegate bottom 3 by true strength (+noise), promote 3 from pool
        strength = {t: att[t] - dfn[t] + rng.normal(0, 0.15) for t in league}
        down = sorted(league, key=strength.get)[:3]
        outside = [t for t in pool if t not in league]
        up = list(rng.choice(outside, 3, replace=False))
        league = [t for t in league if t not in down] + up
    cols = ["season", "date", "kickoff", "home", "away", "hg", "ag", "hthg", "htag", "hs", "as_", "hst",
            "ast", "hc", "ac", "hf", "af", "hy", "ay", "hr", "ar", "referee", "odds_h", "odds_d", "odds_a"]
    hist = pd.DataFrame(rows).sort_values("kickoff").reset_index(drop=True)
    up = pd.DataFrame(upcoming).reset_index(drop=True)
    wx = lambda d: pd.DataFrame({"temp": 12.0, "precip": d["_rain"], "wind": 15.0}, index=d.index)
    return hist.reindex(columns=cols), up.reindex(columns=cols), locs, wx(hist), wx(up)
