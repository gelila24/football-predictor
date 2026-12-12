"""Produce predictions.json for upcoming fixtures (what the Flutter app reads).

  python -m predictor.predict --league EPL            # real free data
  python -m predictor.predict --backtest-only         # just evaluate
  python -m predictor.predict --synthetic             # offline demo/test data
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd

from . import config
from .adjustments import (adjust_rates, impact_from_manual, impact_from_players,
                          load_manual_injuries, shift_probs)
from .models.dixon_coles import DixonColes, expected_goals, markets, reweight_to
from .models.ensemble import MEMBERS
from .pipeline import model_matrix, train, backtest, write_report


def kickoff_utc(ko: pd.Timestamp) -> str:
    """Engine kickoffs are naive UK time (as in football-data.co.uk); publish them as UTC."""
    uk = ko.tz_localize("Europe/London", ambiguous=False, nonexistent="shift_forward")
    return uk.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def track_record(report: dict) -> dict:
    """Backtest summary for the app: our metrics plus what they should be compared with."""
    overall = report["overall"]
    return {
        **overall["ensemble"],
        "bookmakers": overall.get("market"),
        "most_common_result": overall["always_base_rates"],
        "reliability": report["calibration"],
        "seasons": [{"season": f"20{s[:2]}/{s[2:]}", "n": r["ensemble"]["n"], "accuracy": r["ensemble"]["accuracy"]}
                    for s, r in report["seasons"].items()],
    }


def confidence(p: np.ndarray) -> str:
    top = p.max()
    return "high" if top >= 0.60 else "medium" if top >= 0.47 else "low (close match)"


def explain(row: pd.Series, home: str, away: str, inj: dict, notes: list[str], p: np.ndarray,
            w_market: float) -> list[dict]:
    f = []
    def add(factor, favours, detail):
        f.append({"factor": factor, "favours": favours, "detail": detail})
    has_mkt = not pd.isna(row.get("mkt_ph"))
    if has_mkt:
        gap = row["mkt_ph"] - row["mkt_pa"]
        add("Bookmaker odds", "-" if abs(gap) < 0.03 else home if gap > 0 else away,
            f"The odds imply {home} {row['mkt_ph']:.0%}, draw {row['mkt_pd']:.0%}, {away} {row['mkt_pa']:.0%}. "
            f"They make up {w_market:.0%} of this prediction")
    add("Home advantage", home, "Playing at home is worth roughly a third of a goal on average")
    if not pd.isna(row.get("elo_diff")):
        gap = row["elo_h"] - row["elo_a"]
        if abs(gap) > 40:
            add("Overall team strength (Elo)", home if gap > 0 else away, f"Rating gap {abs(gap):.0f} points")
    if not pd.isna(row.get("dc_xg_diff")):
        add("Expected goals model", home if row["dc_lam"] > row["dc_mu"] else away,
            f"Goals model on its own, before bookmaker odds: {home} {row['dc_lam']:.2f}, {away} {row['dc_mu']:.2f}")
    if not pd.isna(row.get("form_diff5")) and abs(row["form_diff5"]) >= 0.5:
        add("Recent form (last 5)", home if row["form_diff5"] > 0 else away,
            f"{home} {row['h_pts5']:.1f} pts/game vs {away} {row['a_pts5']:.1f}")
    if not pd.isna(row.get("h_venue_pts5")) and not pd.isna(row.get("a_venue_pts5")):
        d = row["h_venue_pts5"] - row["a_venue_pts5"]
        if abs(d) >= 0.7:
            add("Home form vs away form", home if d > 0 else away,
                f"{home} at home {row['h_venue_pts5']:.1f} pts/game, {away} away {row['a_venue_pts5']:.1f}")
    if not pd.isna(row.get("sot_diff")) and abs(row["sot_diff"]) >= 1.5:
        add("Chance creation (shots on target)", home if row["sot_diff"] > 0 else away,
            "Shot-on-target balance over last 10 games")
    if not pd.isna(row.get("rest_diff")) and abs(row["rest_diff"]) >= 2:
        add("Rest / fatigue", home if row["rest_diff"] > 0 else away,
            f"{home} {row['h_rest']:.0f} days rest, {away} {row['a_rest']:.0f}")
    for side, team in (("h", home), ("a", away)):
        if row.get(f"{side}_gap_drop", 99) <= 3 and row.get("season_progress", 0) > 0.6:
            add("Motivation", team, f"{team} is in a relegation fight")
    if row.get("h2h_n", 0) >= 3 and not pd.isna(row.get("h2h_gd")) and abs(row["h2h_gd"]) >= 0.8:
        add("Head to head", home if row["h2h_gd"] > 0 else away, f"Average goal difference {row['h2h_gd']:+.1f} in last {int(row['h2h_n'])} meetings")
    for team, names in inj.items():
        if names:
            other = away if team == home else home
            add("Injuries / suspensions", other, f"{team} missing: {', '.join(names[:5])}")
    for n in notes:
        add("Weather", "fewer goals", n)
    if has_mkt:
        mk = np.array([row["mkt_ph"], row["mkt_pd"], row["mkt_pa"]])
        if np.abs(mk - p).max() >= 0.08:
            add("Model vs bookmakers", "-", "Our prediction differs from the bookmaker odds by 8 points or more, so treat it with care")
    return f


def fetch_api_injuries(upcoming: pd.DataFrame, league: dict, season: int, fd_names: list[str]):
    from .data.apifootball import ApiFootball, player_table, match_team_name, BudgetExceeded
    api = ApiFootball()
    out = {}
    if not api.enabled:
        return out
    try:
        fx = api.next_fixtures(league["api_id"], season, n=len(upcoming) + 5)
        for item in fx:
            h = match_team_name(item["teams"]["home"]["name"], fd_names)
            a = match_team_name(item["teams"]["away"]["name"], fd_names)
            inj = api.injuries(item["fixture"]["id"])
            for team_name, team_obj in ((h, item["teams"]["home"]), (a, item["teams"]["away"])):
                absent = [{"id": i["player"]["id"], "type": i["player"].get("type")}
                          for i in inj if i["team"]["id"] == team_obj["id"]]
                if not absent or team_name is None:
                    continue
                squad = player_table(api.team_players(team_obj["id"], season), team_obj["id"])
                out[team_name] = impact_from_players(absent, squad)
    except (BudgetExceeded, Exception) as e:  # never let a data hiccup kill predictions
        print(f"[injuries] API-Football unavailable: {e}")
    return out


def _like_history(rows: list[dict], history: pd.DataFrame) -> pd.DataFrame:
    """Build a fixtures table with the SAME column types as history (an empty table
    must keep kickoff as datetime, or the goals model crashes)."""
    empty = history.iloc[0:0]
    if not rows:
        return empty.copy()
    df = pd.DataFrame(rows).reindex(columns=history.columns)
    return pd.concat([empty, df], ignore_index=True).astype(history.dtypes.to_dict(), errors="ignore")


def api_upcoming(league: dict, history: pd.DataFrame) -> pd.DataFrame:
    """Fallback fixture list from API-Football (no bookmaker odds - the model works without them)."""
    from .data.apifootball import ApiFootball, match_team_name
    from .data.footballdata import current_season_start, season_code
    api = ApiFootball()
    if not api.enabled:
        print("[fixtures] No API_FOOTBALL_KEY set, so no fallback fixture source.")
        return _like_history([], history)
    names = sorted(set(history["home"]) | set(history["away"]))
    rows = []
    try:
        for item in api.next_fixtures(league["api_id"], current_season_start(), n=10):
            h = match_team_name(item["teams"]["home"]["name"], names)
            a = match_team_name(item["teams"]["away"]["name"], names)
            if not h or not a:
                print(f"[fixtures] couldn't match team names for {item['teams']['home']['name']} vs "
                      f"{item['teams']['away']['name']} - add them to data/input/team_name_overrides.json")
                continue
            ko = pd.Timestamp(item["fixture"]["date"]).tz_convert("Europe/London").tz_localize(None)
            rows.append({"season": season_code(current_season_start()), "date": ko.normalize(),
                         "kickoff": ko, "home": h, "away": a})
    except Exception as e:
        print(f"[fixtures] API-Football fallback failed: {e}")
    print(f"[fixtures] {len(rows)} fixtures from API-Football (predictions will run without bookmaker odds).")
    return _like_history(rows, history)


def run(league_key: str, synthetic: bool = False, backtest_only: bool = False):
    league = config.LEAGUES[league_key]
    weather_hist = weather_up = None
    locs = {}
    if synthetic:
        from .synthetic import make_league
        history, upcoming, locs, weather_hist, weather_up = make_league()
    else:
        from .data import footballdata as fd
        from .data import weather as wx
        history = fd.load_history(fd.download_seasons(league["fd_code"], config.HISTORY_SEASONS))
        upcoming = fd.load_upcoming(league["fd_code"])
        now = pd.Timestamp.now(tz="Europe/London").tz_localize(None)
        stale = upcoming["kickoff"] < now - pd.Timedelta(hours=2)
        if stale.any():
            print(f"[fixtures] dropped {int(stale.sum())} fixtures that already kicked off (feed not refreshed yet)")
            upcoming = upcoming[~stale]
        if upcoming.empty:
            print(f"[fixtures] football-data.co.uk has no upcoming {league['name']} matches right now "
                  "(it usually lists only the next few days).")
            upcoming = api_upcoming(league, history)
        try:
            teams = sorted(set(history["home"]) | set(history["away"]))
            locs = wx.build_locations(teams, league["country"])
            weather_hist = wx.historical_weather(history, locs)
            weather_up = wx.forecast_weather(upcoming, locs)
        except Exception as e:
            print(f"[weather] skipped: {e}")

    wcols = ["temp", "precip", "wind"]
    history, upcoming = history.dropna(subset=["hg", "ag"]).reset_index(drop=True), upcoming.reset_index(drop=True)
    if weather_hist is not None and len(weather_hist) != len(history):
        weather_hist = None
    for frame, w in ((history, weather_hist), (upcoming, weather_up)):
        for c in wcols:
            frame[f"_wx_{c}"] = w[c].to_numpy(float) if w is not None else np.nan
    allm = pd.concat([history, upcoming], ignore_index=True)
    allm = allm.sort_values("kickoff", kind="stable").reset_index(drop=True)
    weather = None
    if weather_hist is not None:
        weather = allm[[f"_wx_{c}" for c in wcols]].set_axis(wcols, axis=1)
    allm = allm.drop(columns=[f"_wx_{c}" for c in wcols])
    up_idx = allm.index[allm["hg"].isna()]
    X, y = model_matrix(allm, locs, weather)

    report = backtest(allm, X, y)
    write_report(report, f"backtest_{league_key}")
    print(json.dumps(report["overall"], indent=1))
    if len(up_idx) == 0 and not backtest_only:
        print(f"[fixtures] No upcoming {league['name']} fixtures found - predictions.json NOT written. "
              "Try again closer to the next round, set API_FOOTBALL_KEY, or use another --league.")
    if backtest_only or len(up_idx) == 0:
        return report

    seasons = allm["season"]
    order = list(dict.fromkeys(seasons))
    ens = train(X, y, seasons, order)
    w_market = dict(zip(MEMBERS, ens.weights))["market"]

    upcoming = allm.loc[up_idx]
    as_of = upcoming["kickoff"].min().normalize()
    dc = DixonColes().fit(allm, as_of)
    fd_names = sorted(set(allm["home"]) | set(allm["away"]))
    api_inj = {} if synthetic else fetch_api_injuries(upcoming, league, int(order[-1][:2]) + 2000, fd_names)
    manual = load_manual_injuries()

    Xu = X.loc[upcoming.index]
    P = ens.predict(Xu)
    preds = []
    for k, (idx, m) in enumerate(upcoming.iterrows()):
        h, a = m["home"], m["away"]
        lam, mu = dc.rates(h, a)
        M0 = dc.score_matrix(lam, mu)
        inj_names = {}
        imp = {}
        for t in (h, a):
            if t in api_inj:
                at, df_, names = api_inj[t]
            elif t in manual:
                at, df_, names = impact_from_manual(manual[t])
            else:
                at, df_, names = 0.0, 0.0, []
            imp[t], inj_names[t] = (at, df_), names
        wx_row = Xu.loc[idx, ["temp", "precip", "wind"]].to_dict()
        lam2, mu2, notes = adjust_rates(lam, mu, imp[h], imp[a], wx_row)
        M1 = dc.score_matrix(lam2, mu2)
        has_mkt = not pd.isna(Xu.loc[idx, "mkt_ph"])
        p = shift_probs(P[k], M0, M1, damp=1 - (w_market if has_mkt else 0))
        Mf = reweight_to(M1, *p)
        mk = markets(Mf)
        xg_h, xg_a = expected_goals(Mf)  # from the final blend, so it agrees with the probabilities
        preds.append({
            "kickoff": kickoff_utc(m["kickoff"]), "home": h, "away": a,
            "probabilities": {"home": round(p[0], 4), "draw": round(p[1], 4), "away": round(p[2], 4)},
            "most_likely": ["home", "draw", "away"][int(p.argmax())],
            "confidence": confidence(p),
            "expected_goals": {"home": round(xg_h, 2), "away": round(xg_a, 2)},
            "markets": mk,
            "weather": {k2: (None if pd.isna(v) else round(float(v), 1)) for k2, v in wx_row.items()},
            "bookmaker_probabilities": None if not has_mkt else {
                "home": round(float(Xu.loc[idx, "mkt_ph"]), 4), "draw": round(float(Xu.loc[idx, "mkt_pd"]), 4),
                "away": round(float(Xu.loc[idx, "mkt_pa"]), 4)},
            "factors": explain(Xu.loc[idx], h, a, inj_names, notes, p, w_market),
        })
    out = {"league": league["name"], "generated_at": datetime.now(timezone.utc).isoformat(),
           "disclaimer": "Probabilities, not guarantees. For information and entertainment only.",
           "model_track_record": track_record(report),
           "blend_weights": dict(zip(MEMBERS, np.round(ens.weights, 3).tolist())),
           "predictions": preds}
    path = config.OUTPUT_DIR / "predictions.json"
    path.write_text(json.dumps(out, indent=2))
    print(f"wrote {path} ({len(preds)} matches)")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--league", default=config.DEFAULT_LEAGUE, choices=list(config.LEAGUES))
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--backtest-only", action="store_true")
    a = ap.parse_args()
    run(a.league, a.synthetic, a.backtest_only)
