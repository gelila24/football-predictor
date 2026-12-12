"""Stacked ensemble: gradient boosting + regularised logistic regression on all
features, blended with Dixon-Coles and bookmaker-market probabilities.
Blend weights are learned on a held-out season by minimising log-loss,
which also keeps the output calibrated."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import minimize
import warnings
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ..config import CALIBRATE

MEMBERS = ["gbm", "logit", "dc", "market"]


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in ("y",)]


class Ensemble:
    def __init__(self, seed: int = 0):
        self.seed = seed
        self.weights = np.array([0.3, 0.2, 0.2, 0.3])
        self.cal_a, self.cal_b = np.ones(3), np.zeros(3)
        self.cols: list[str] = []

    def _make(self):
        gbm = HistGradientBoostingClassifier(
            learning_rate=0.03, max_iter=250, max_leaf_nodes=8, min_samples_leaf=40,
            l2_regularization=2.0, random_state=self.seed)
        logit = make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler(),
                              LogisticRegression(C=0.05, max_iter=2000))
        return gbm, logit

    def fit_base(self, X: pd.DataFrame, y: pd.Series):
        self.cols = [c for c in X.columns if X[c].notna().any()]  # drop empty sources (e.g. no weather)
        self.gbm, self.logit = self._make()
        self.gbm.fit(X[self.cols], y.astype(int))
        with warnings.catch_warnings():  # sklearn 1.10+ deprecates C; pinned <1.14 in requirements
            warnings.simplefilter("ignore", FutureWarning)
            self.logit.fit(X[self.cols], y.astype(int))
        return self

    def member_probs(self, X: pd.DataFrame) -> dict[str, np.ndarray]:
        Xc = X[self.cols]
        return {
            "gbm": self.gbm.predict_proba(Xc),
            "logit": self.logit.predict_proba(Xc),
            "dc": X[["dc_ph", "dc_pd", "dc_pa"]].to_numpy(float),
            "market": X[["mkt_ph", "mkt_pd", "mkt_pa"]].to_numpy(float),
        }

    def blend(self, probs: dict[str, np.ndarray], weights=None) -> np.ndarray:
        w = self.weights if weights is None else weights
        stack = np.stack([probs[m] for m in MEMBERS])            # (M, N, 3)
        avail = ~np.isnan(stack).any(axis=2)                      # (M, N)
        W = w[:, None] * avail                                    # missing member -> weight 0
        W = W / W.sum(axis=0, keepdims=True)
        out = np.einsum("mn,mnk->nk", W, np.nan_to_num(stack))
        return out / out.sum(axis=1, keepdims=True)

    def fit_weights(self, probs: dict[str, np.ndarray], y: np.ndarray):
        y = y.astype(int)

        def loss(z):
            w = np.exp(z) / np.exp(z).sum()
            p = self.blend(probs, w)
            return -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-12, 1)))

        res = minimize(loss, np.zeros(len(MEMBERS)), method="Nelder-Mead", options={"maxiter": 2000})
        self.weights = np.exp(res.x) / np.exp(res.x).sum()
        self.fit_calibration(self.blend(probs), y)
        return self

    def fit_calibration(self, p: np.ndarray, y: np.ndarray, reg: float = 0.01):
        """Per-outcome ("vector") scaling: softmax(a_k * log p_k + b_k).
        Unlike one temperature it can fix a one-sided bias, e.g. home favourites
        rated too high, without touching draws/away. L2-shrunk toward no change."""
        y = y.astype(int)
        lp = np.log(np.clip(p, 1e-12, 1))

        def loss(x):
            a, b = x[:3], x[3:]
            q = self._calibrate(lp, a, b)
            nll = -np.mean(np.log(np.clip(q[np.arange(len(y)), y], 1e-12, 1)))
            return nll + reg * (np.sum((a - 1) ** 2) + np.sum(b ** 2))

        res = minimize(loss, np.r_[np.ones(3), np.zeros(3)], method="L-BFGS-B",
                       bounds=[(0.6, 1.6)] * 3 + [(-0.5, 0.5)] * 3)
        self.cal_a, self.cal_b = res.x[:3], res.x[3:]
        return self

    @staticmethod
    def _calibrate(lp: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        z = lp * a + b
        z -= z.max(axis=1, keepdims=True)
        q = np.exp(z)
        return q / q.sum(axis=1, keepdims=True)

    def final(self, probs: dict[str, np.ndarray]) -> np.ndarray:
        if not CALIBRATE:
            return self.blend(probs)
        return self._calibrate(np.log(np.clip(self.blend(probs), 1e-12, 1)), self.cal_a, self.cal_b)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.final(self.member_probs(X))


# ---- metrics ----------------------------------------------------------------
def metrics(p: np.ndarray, y: np.ndarray) -> dict:
    y = y.astype(int)
    onehot = np.eye(3)[y]
    cum_p, cum_y = np.cumsum(p, axis=1), np.cumsum(onehot, axis=1)
    return {
        "n": int(len(y)),
        "accuracy": float((p.argmax(1) == y).mean()),
        "log_loss": float(-np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-12, 1)))),
        "brier": float(np.mean(np.sum((p - onehot) ** 2, axis=1))),
        "rps": float(np.mean(np.sum((cum_p[:, :2] - cum_y[:, :2]) ** 2, axis=1) / 2)),
    }


def calibration_table(p: np.ndarray, y: np.ndarray, bins=(0, .2, .35, .5, .65, .8, 1.0)) -> list[dict]:
    """For every predicted probability bucket: how often did it actually happen?"""
    y = y.astype(int)
    probs = p.ravel()
    hits = (np.eye(3)[y]).ravel()
    out = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (probs >= lo) & (probs < hi)
        if m.sum():
            out.append({"bucket": f"{int(lo*100)}-{int(hi*100)}%", "n": int(m.sum()),
                        "predicted": round(float(probs[m].mean()), 3),
                        "actual": round(float(hits[m].mean()), 3)})
    return out


def calibration_by_outcome(p: np.ndarray, y: np.ndarray, bins=(0, .2, .35, .5, .65, .8, 1.0)) -> dict:
    out = {}
    for k, name in enumerate(["home", "draw", "away"]):
        hits = (y.astype(int) == k).astype(float)
        rows = []
        for lo, hi in zip(bins[:-1], bins[1:]):
            m = (p[:, k] >= lo) & (p[:, k] < hi)
            if m.sum() >= 10:
                rows.append({"bucket": f"{int(lo*100)}-{int(hi*100)}%", "n": int(m.sum()),
                             "predicted": round(float(p[m, k].mean()), 3), "actual": round(float(hits[m].mean()), 3)})
        out[name] = rows
    return out
