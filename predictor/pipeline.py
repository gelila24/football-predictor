"""Glue: features + Dixon-Coles -> model matrix, training, and walk-forward backtest."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd

from .features import build_features, target
from .models.dixon_coles import walk_forward_probs
from .models.ensemble import Ensemble, MEMBERS, metrics, calibration_table, calibration_by_outcome
from .config import OUTPUT_DIR

N_OOF_SEASONS = 3      # seasons pooled to learn blend weights + calibration
MIN_BASE_SEASONS = 2   # seasons needed before a season can be predicted out-of-sample


def model_matrix(matches: pd.DataFrame, locations=None, weather=None) -> tuple[pd.DataFrame, pd.Series]:
    X = build_features(matches, locations, weather)
    dc = walk_forward_probs(matches)
    X = X.join(dc[["dc_ph", "dc_pd", "dc_pa"]])
    X["dc_lam"], X["dc_mu"] = dc["dc_lam"], dc["dc_mu"]
    X["dc_xg_diff"] = X["dc_lam"] - X["dc_mu"]
    return X, target(matches)


def train(X, y, seasons, train_seasons) -> Ensemble:
    """1. For each of the last N_OOF_SEASONS training seasons, fit the base models on the
          seasons BEFORE it and predict it (out-of-fold, like real use).
       2. Pool those predictions and learn blend weights + per-outcome calibration on them.
       3. Refit the base models on all training seasons."""
    train_seasons = list(train_seasons)
    oof_probs, oof_y = {m: [] for m in MEMBERS}, []
    for k, s in enumerate(train_seasons):
        if k < MIN_BASE_SEASONS or k < len(train_seasons) - N_OOF_SEASONS:
            continue
        base = seasons.isin(train_seasons[:k]) & y.notna()
        val = (seasons == s) & y.notna() & X["dc_ph"].notna()
        if base.sum() < 300 or val.sum() < 50:
            continue
        e = Ensemble().fit_base(X[base], y[base])
        pr = e.member_probs(X[val])
        for m in MEMBERS:
            oof_probs[m].append(pr[m])
        oof_y.append(y[val].to_numpy())
    ens = Ensemble()
    if oof_y:
        ens.fit_weights({m: np.vstack(v) for m, v in oof_probs.items()}, np.concatenate(oof_y))
        ens.n_calibration = int(sum(len(v) for v in oof_y))
    full = seasons.isin(train_seasons) & y.notna()
    ens.fit_base(X[full], y[full])
    return ens


def backtest(matches: pd.DataFrame, X: pd.DataFrame, y: pd.Series, n_test_seasons: int = 3) -> dict:
    seasons = matches["season"]
    order = list(dict.fromkeys(seasons))
    test_seasons = [t for t in order[-n_test_seasons:] if y[seasons == t].notna().sum() > 50]
    all_p, all_raw, all_y, per_member = [], [], [], {m: [] for m in MEMBERS}
    report = {"seasons": {}}
    for ts in test_seasons:
        i = order.index(ts)
        prior = order[:i]
        if len(prior) < MIN_BASE_SEASONS + 1:
            continue
        ens = train(X, y, seasons, prior)
        mask = (seasons == ts) & y.notna() & X["dc_ph"].notna()
        probs = ens.member_probs(X[mask])
        p, raw = ens.final(probs), ens.blend(probs)
        yy = y[mask].to_numpy()
        all_p.append(p); all_raw.append(raw); all_y.append(yy)
        for m in MEMBERS:
            per_member[m].append(probs[m])
        report["seasons"][ts] = {
            "ensemble": metrics(p, yy),
            "weights": dict(zip(MEMBERS, np.round(ens.weights, 3).tolist())),
            "calibration_scale": dict(zip(["home", "draw", "away"], np.round(ens.cal_a, 3).tolist())),
            "calibration_offset": dict(zip(["home", "draw", "away"], np.round(ens.cal_b, 3).tolist())),
            "calibration_matches": getattr(ens, "n_calibration", 0)}
    P, R, Y = np.vstack(all_p), np.vstack(all_raw), np.concatenate(all_y)
    report["overall"] = {"ensemble": metrics(P, Y), "ensemble_uncalibrated": metrics(R, Y)}
    Pm_market = None
    for m in MEMBERS:
        Pm = np.vstack(per_member[m])
        ok = ~np.isnan(Pm).any(axis=1)
        if ok.sum():
            report["overall"][m] = metrics(Pm[ok], Y[ok])
            if m == "market":
                Pm_market = (Pm[ok], Y[ok])
    base = np.tile(np.bincount(Y.astype(int), minlength=3) / len(Y), (len(Y), 1))
    report["overall"]["always_base_rates"] = metrics(base, Y)
    report["calibration"] = calibration_table(P, Y)
    report["calibration_uncalibrated"] = calibration_table(R, Y)
    report["calibration_by_outcome"] = calibration_by_outcome(P, Y)
    if Pm_market is not None:
        report["calibration_market"] = calibration_table(*Pm_market)
        report["calibration_by_outcome_market"] = calibration_by_outcome(*Pm_market)
    return report


def _cal_rows(rows):
    out = ["| bucket | n | predicted | actual | gap |", "|---|---|---|---|---|"]
    for c in rows:
        out.append(f"| {c['bucket']} | {c['n']} | {c['predicted']:.3f} | {c['actual']:.3f} | "
                   f"{(c['actual'] - c['predicted']) * 100:+.1f} pts |")
    return out


def write_report(report: dict, name="backtest"):
    (OUTPUT_DIR / f"{name}.json").write_text(json.dumps(report, indent=2))
    L = ["# Backtest report", "", "| model | n | accuracy | log-loss | Brier | RPS |", "|---|---|---|---|---|---|"]
    for m, r in report["overall"].items():
        L.append(f"| {m} | {r['n']} | {r['accuracy']:.3f} | {r['log_loss']:.4f} | {r['brier']:.4f} | {r['rps']:.4f} |")
    L += ["", "Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).",
          "Gap = actual minus predicted; negative means overconfident.", "",
          "## Calibration: ensemble (final)", ""] + _cal_rows(report["calibration"])
    L += ["", "## Calibration: ensemble before calibration step", ""] + _cal_rows(report["calibration_uncalibrated"])
    if "calibration_market" in report:
        L += ["", "## Calibration: bookmaker odds alone", ""] + _cal_rows(report["calibration_market"])
    for label, key in (("ensemble", "calibration_by_outcome"), ("bookmakers", "calibration_by_outcome_market")):
        if key in report:
            L += ["", f"## Calibration by outcome: {label}", ""]
            for outcome, rows in report[key].items():
                L += [f"**{outcome}**", ""] + _cal_rows(rows) + [""]
    L += ["## Per test season", ""]
    for s, r in report["seasons"].items():
        L.append(f"- {s}: accuracy {r['ensemble']['accuracy']:.3f}, log-loss {r['ensemble']['log_loss']:.4f}, "
                 f"weights {r['weights']}, calibration scale {r['calibration_scale']}, "
                 f"offset {r['calibration_offset']} (learned on {r['calibration_matches']} matches)")
    (OUTPUT_DIR / f"{name}.md").write_text("\n".join(L))
