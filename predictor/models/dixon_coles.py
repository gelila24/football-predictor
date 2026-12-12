"""Dixon-Coles Poisson goals model with time decay (analytic gradient, fast refits)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import poisson

from ..config import DIXON_COLES as CFG


class DixonColes:
    def __init__(self, xi=CFG["xi"], ridge=CFG["ridge"], max_goals=CFG["max_goals"]):
        self.xi, self.ridge, self.max_goals = xi, ridge, max_goals
        self.teams: dict[str, int] = {}
        self.att = self.dfn = None
        self.hfa = 0.25
        self.rho = -0.05

    def fit(self, matches: pd.DataFrame, as_of: pd.Timestamp) -> "DixonColes":
        m = matches[(matches["kickoff"] < as_of) &
                    (matches["kickoff"] >= as_of - pd.Timedelta(days=CFG["window_days"]))]
        m = m.dropna(subset=["hg", "ag"])
        teams = sorted(set(m["home"]) | set(m["away"]))
        self.teams = {t: i for i, t in enumerate(teams)}
        n = len(teams)
        hi = m["home"].map(self.teams).to_numpy()
        ai = m["away"].map(self.teams).to_numpy()
        hg = m["hg"].to_numpy(float)
        ag = m["ag"].to_numpy(float)
        days = (as_of - m["kickoff"]).dt.total_seconds().to_numpy() / 86400
        w = np.exp(-self.xi * days)
        c00, c01, c10, c11 = [(hg == a) & (ag == b) for a, b in ((0, 0), (0, 1), (1, 0), (1, 1))]
        const = (w * (gammaln(hg + 1) + gammaln(ag + 1))).sum()

        def f(x):
            att, dfn, hfa, rho = x[:n], x[n:2 * n], x[2 * n], x[2 * n + 1]
            ll_lam = hfa + att[hi] + dfn[ai]
            ll_mu = att[ai] + dfn[hi]
            lam, mu = np.exp(ll_lam), np.exp(ll_mu)
            tau = np.ones_like(lam)
            dl = np.zeros_like(lam); dm = np.zeros_like(lam); dr = np.zeros_like(lam)
            tau[c00] = 1 - lam[c00] * mu[c00] * rho
            dl[c00] = dm[c00] = -lam[c00] * mu[c00] * rho; dr[c00] = -lam[c00] * mu[c00]
            tau[c01] = 1 + lam[c01] * rho; dl[c01] = lam[c01] * rho; dr[c01] = lam[c01]
            tau[c10] = 1 + mu[c10] * rho; dm[c10] = mu[c10] * rho; dr[c10] = mu[c10]
            tau[c11] = 1 - rho; dr[c11] = -1
            tau = np.maximum(tau, 1e-10)
            ll = w * (hg * ll_lam - lam + ag * ll_mu - mu + np.log(tau))
            g_lam = w * (hg - lam + dl / tau)
            g_mu = w * (ag - mu + dm / tau)
            g_att = np.bincount(hi, g_lam, n) + np.bincount(ai, g_mu, n)
            g_dfn = np.bincount(ai, g_lam, n) + np.bincount(hi, g_mu, n)
            reg = self.ridge * (att @ att + dfn @ dfn)
            loss = -(ll.sum() - const) + reg
            grad = np.concatenate([-g_att + 2 * self.ridge * att, -g_dfn + 2 * self.ridge * dfn,
                                   [-g_lam.sum(), -(w * dr / tau).sum()]])
            return loss, grad

        x0 = np.concatenate([np.zeros(2 * n), [self.hfa, self.rho]])
        bounds = [(-3, 3)] * (2 * n) + [(-1, 1), (-0.2, 0.2)]
        res = minimize(f, x0, jac=True, method="L-BFGS-B", bounds=bounds)
        x = res.x
        self.att, self.dfn, self.hfa, self.rho = x[:n], x[n:2 * n], x[2 * n], x[2 * n + 1]
        # unseen (newly promoted) teams get a below-average prior
        self.unseen_att = np.percentile(self.att, 20) if n else -0.2
        self.unseen_dfn = np.percentile(self.dfn, 80) if n else 0.2
        return self

    def rates(self, home: str, away: str) -> tuple[float, float]:
        ah = self.att[self.teams[home]] if home in self.teams else self.unseen_att
        dh = self.dfn[self.teams[home]] if home in self.teams else self.unseen_dfn
        aa = self.att[self.teams[away]] if away in self.teams else self.unseen_att
        da = self.dfn[self.teams[away]] if away in self.teams else self.unseen_dfn
        return float(np.exp(self.hfa + ah + da)), float(np.exp(aa + dh))

    def score_matrix(self, lam: float, mu: float) -> np.ndarray:
        g = np.arange(self.max_goals + 1)
        M = np.outer(poisson.pmf(g, lam), poisson.pmf(g, mu))
        r = self.rho
        M[0, 0] *= max(1 - lam * mu * r, 1e-10)
        M[0, 1] *= 1 + lam * r
        M[1, 0] *= 1 + mu * r
        M[1, 1] *= 1 - r
        return M / M.sum()


def outcome_probs(M: np.ndarray) -> tuple[float, float, float]:
    return float(np.tril(M, -1).sum()), float(np.trace(M)), float(np.triu(M, 1).sum())


def expected_goals(M: np.ndarray) -> tuple[float, float]:
    """Mean home and away goals implied by a scoreline matrix."""
    g = np.arange(M.shape[0])
    return float(M.sum(axis=1) @ g), float(M.sum(axis=0) @ g)


def markets(M: np.ndarray) -> dict:
    g = np.arange(M.shape[0])
    total = g[:, None] + g[None, :]
    flat = [(M[i, j], i, j) for i in range(M.shape[0]) for j in range(M.shape[1])]
    top = sorted(flat, reverse=True)[:5]
    return {
        "over_1_5": round(float(M[total > 1.5].sum()), 4),
        "over_2_5": round(float(M[total > 2.5].sum()), 4),
        "over_3_5": round(float(M[total > 3.5].sum()), 4),
        "btts": round(float(M[1:, 1:].sum()), 4),
        "home_clean_sheet": round(float(M[:, 0].sum()), 4),
        "away_clean_sheet": round(float(M[0, :].sum()), 4),
        "top_scorelines": [{"score": f"{i}-{j}", "prob": round(float(p), 4)} for p, i, j in top],
    }


def reweight_to(M: np.ndarray, ph: float, pd_: float, pa: float) -> np.ndarray:
    """Rescale the scoreline matrix so its H/D/A totals match final ensemble probs."""
    h, d, a = outcome_probs(M)
    out = M.copy()
    tri_l, tri_u = np.tril_indices_from(M, -1), np.triu_indices_from(M, 1)
    out[tri_l] *= ph / max(h, 1e-12)
    out[tri_u] *= pa / max(a, 1e-12)
    out[np.diag_indices_from(M)] *= pd_ / max(d, 1e-12)
    return out / out.sum()


def walk_forward_probs(matches: pd.DataFrame, start: pd.Timestamp | None = None) -> pd.DataFrame:
    """Leak-free DC predictions for every match (model refit weekly on past data only)."""
    out = pd.DataFrame(index=matches.index, columns=["dc_ph", "dc_pd", "dc_pa", "dc_lam", "dc_mu"], dtype=float)
    first = matches["kickoff"].min() + pd.Timedelta(days=200)
    start = max(start, first) if start is not None else first
    model, last_fit = None, None
    for idx, row in matches[matches["kickoff"] >= start].iterrows():
        ko = row["kickoff"]
        if last_fit is None or (ko - last_fit).days >= CFG["refit_every_days"]:
            model, last_fit = DixonColes().fit(matches, ko.normalize()), ko.normalize()
        lam, mu = model.rates(row["home"], row["away"])
        out.loc[idx] = [*outcome_probs(model.score_matrix(lam, mu)), lam, mu]
    return out
