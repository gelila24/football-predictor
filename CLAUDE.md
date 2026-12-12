# Football match predictor — project context

Trial app that predicts football match **probabilities** (not guaranteed results).
Python engine (this repo) → `output/predictions.json` → Flutter app reads it.

## Hard constraints
- **Free data sources only** (trial app). Do not add paid APIs.
- The Flutter app must **never call the data APIs directly**. The engine runs once a day
  (GitHub Action in `.github/workflows/daily.yml`) and publishes `predictions.json`.
- API-Football free plan = 100 requests/day. The engine caches everything and caps itself at 90
  (`API_FOOTBALL_DAILY_BUDGET`). Keep it that way.
- Frame it as analysis/entertainment, not betting (Google Play gambling rules). No bookmaker links.

## Commands
```bash
.venv\Scripts\Activate.ps1             # PowerShell (Git Bash: source .venv/Scripts/activate); deps already installed
pip install -r requirements.txt        # scikit-learn pinned <1.14 (LogisticRegression C deprecation)
python -m predictor.predict --league EPL            # download, backtest, predict
python -m predictor.predict --league Championship
python -m predictor.predict --league EPL --backtest-only
python -m predictor.predict --synthetic             # offline test with simulated data
python -m pyflakes predictor                        # lint
```
Leagues: EPL, Championship, LaLiga, SerieA, Bundesliga, Ligue1 (`predictor/config.py`).
Outputs: `output/predictions.json`, `output/backtest_<league>.md/.json`.
(`output/backtest.md` is a stale leftover from an older version, safe to delete.)

**`--synthetic` overwrites the real `output/predictions.json` and `output/backtest_EPL.*`.**
Run it from a scratch copy of `predictor/`, or back up `output/` first.

### Flutter app (`app/`)
```bash
cd app
flutter run -d chrome                  # reads the hosted file, then last good copy, then bundled
flutter run -d chrome --dart-define=PREDICTIONS_URL=    # bundled app/assets/predictions.json only
flutter analyze && flutter test
```
- Riverpod 3. Material is imported from `package:material_ui/material_ui.dart`, not `flutter/material.dart`.
- `lib/data/` models, repository, providers; `lib/fixtures/` fixtures screen;
  `lib/match/` match detail; `lib/track_record/`; `lib/widgets/` shared pieces; `lib/theme.dart` colours.
- Goal markets are worded as plain football ("3 or more goals", not "over 2.5") to avoid betting language.
- The bundled copy does not update itself: copy `output/predictions.json` over it to refresh it.

## Data sources
| Source | Key | Used for |
|---|---|---|
| football-data.co.uk season CSVs + `fixtures.csv` | none | results, shots, SoT, corners, cards, referee, bookmaker odds, upcoming fixtures with odds |
| API-Football (free key, env `API_FOOTBALL_KEY`) | free | injuries per fixture, player season stats; fallback fixture list (no odds) |
| Open-Meteo | none | geocoding club cities, historical weather (training), 16-day forecast |

`fixtures.csv` only lists the next few days and refreshes late. The engine drops fixtures that
already kicked off and prints a clear message if none remain (predictions.json is then NOT written).

## Code map
- `predictor/config.py` – leagues, paths, model and heuristic settings, `CALIBRATE` flag
- `predictor/data/footballdata.py` – download/normalise CSVs
- `predictor/data/apifootball.py` – cached API client with daily budget, team-name matching
- `predictor/data/weather.py` – Open-Meteo; club→city map (`EPL_CITIES`, extend via `data/input/team_cities.csv`)
- `predictor/features.py` – leak-free pre-match features in one chronological pass (Elo, form,
  home/away form, shots/SoT, rest, table/motivation, h2h, referee, cards, promoted, derby,
  travel, weather, market implied probs)
- `predictor/models/dixon_coles.py` – time-decayed Dixon-Coles goals model, scoreline matrix,
  markets (O/U, BTTS, clean sheets, top scorelines), weekly walk-forward refits
- `predictor/models/ensemble.py` – gbm + logit + Dixon-Coles + market blend; per-outcome calibration
- `predictor/pipeline.py` – model matrix, pooled out-of-fold training, backtest, report writer
- `predictor/adjustments.py` – injuries (API or `data/input/injuries.json`) and extreme weather
  shift expected goals; probability shift damped by market weight (odds already price injuries)
- `predictor/predict.py` – CLI, fixtures fallback, explanations ("factors"), JSON output
- `predictor/synthetic.py` – simulated league for offline tests
- `sample_predictions.json` – example of the output format for the Flutter app

## predictions.json contract
- `kickoff` is UTC with a `Z` suffix (the engine works in UK time internally); the app shows local time.
- `expected_goals` comes from the final blended scoreline matrix, the same one as `markets`.
  The "Expected goals model" factor shows the goals model on its own, so its numbers can differ.
- `weather.*` and `bookmaker_probabilities` can be null. A factor's `favours` is a team name,
  `"fewer goals"` or `"-"`.
- `model_track_record` is the backtest, not a log of published predictions: our metrics, the same metrics for
  `bookmakers` (can be null) and `most_common_result`, `reliability` buckets, and accuracy per season.
- The file holds one league: the last one run.

## Findings so far (real data, last 3 seasons as test)
| | EPL log-loss | EPL acc | Champ log-loss | Champ acc |
|---|---|---|---|---|
| ensemble uncalibrated | 1.0003 | 51.1% | 1.0395 | 47.0% |
| ensemble calibrated | 1.0021 | 50.7% | 1.0408 | 47.2% |
| bookmakers | 1.0007 | 51.0% | 1.0376 | 47.2% |
| base rates | 1.0809 | 41.8% | 1.0756 | 43.6% |

- The ensemble is level with the bookmakers in the EPL and just behind them in the Championship.
  Pooled blend weights give the market 0.78–1.0. That's expected: the bookmaker odds are the best
  single signal. The app's value is the explanations, xG/scorelines/markets, and matches without odds.
- In the 50–65% bucket, predictions run about 5 pts higher than results. **The gap comes from the
  bookmaker odds themselves** (−5.8 EPL, −4.9 Champ). It is not a home-favourite bias, and with about
  300 matches in the bucket it's roughly 2 standard errors, so it may be partly chance.
- Per-outcome calibration and temperature scaling both made log-loss worse. **Decision:
  `CALIBRATE = False`. Do not add a favourites correction**, because it would most likely fit noise.
- Injury weights are a hand-set heuristic (no free historical injury data exists to learn them).

## Next steps
1. Flutter app (in `app/`) reading `predictions.json`: fixtures list, match detail (H/D/A bars, xG, top
   scorelines, O/U, BTTS, "Why?" factors, confidence label, weather), track-record screen from
   `model_track_record`, and the disclaimer.
   **Done:** data layer, fixtures list, match detail, track record. **Next:** test on Android/iOS, app ID and icon.
2. Hosting decided: public GitHub repo, the daily Action commits `output/predictions.json`, and the app reads
   its raw GitHub URL (`app/lib/data/providers.dart`).
3. Optional: an `API_FOOTBALL_KEY` for injuries and a fixture fallback; more leagues; log every
   published prediction so the app can show a live track record.
