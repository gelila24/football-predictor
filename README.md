# Football match predictor (free-data engine)

Predicts **probabilities** (home / draw / away, expected goals, scorelines,
over/under, both teams to score) for upcoming matches. It does not give
guaranteed results. It writes `output/predictions.json`, which the Flutter app reads.

## Free data sources

| Source | Key? | What it gives |
|---|---|---|
| football-data.co.uk | none | Every past match: score, half-time, shots, shots on target, corners, fouls, cards, referee, bookmaker odds. `fixtures.csv` lists upcoming games with odds |
| API-Football free plan | free key | Injuries/suspensions per fixture and player season stats (minutes, goals, assists). Limited to 100 requests/day; the engine caches responses and caps itself at 90 |
| Open-Meteo | none | Historical weather at each kickoff (for training) and 16-day forecast (for upcoming games), plus geocoding of club cities |

## Factors used (all leak-free: only data from before kickoff)

1. **Team strength**: Elo rating (weighted by goal margin, pulled back toward average each new season)
2. **Goals model**: Dixon-Coles Poisson attack/defence ratings with time decay, refit weekly
3. **Form**: points over the last 5 and 10 games
4. **Home form and away form** tracked separately (last 5 home games vs last 5 away games)
5. **Attack and defence quality**: goals, shots and shots on target for and against
6. **Finishing luck**: goals per shot on target (tends to drift back to normal)
7. **Home advantage**: learned from the data
8. **Fatigue**: rest days and games played in the last 14 days
9. **League table**: points per game, goal difference, position
10. **Motivation**: points gap to the top 4 and to the relegation zone, and how far into the season it is
11. **Head to head**: goal difference over the last 6 meetings
12. **Referee**: home-win rate, goals and cards per game (shrunk toward the league average)
13. **Discipline**: cards per game (suspension risk)
14. **Newly promoted** team flag
15. **Travel distance** and **derby** flag
16. **Weather**: temperature, rain and wind at kickoff
17. **Bookmaker odds**: implied probabilities with the margin removed. This is the strongest single signal
18. **Injuries and suspensions**: weighted by each player's share of minutes and goal involvements; doubtful players count half
19. **Extreme weather**: lowers expected goal totals

## How the prediction is made

- Gradient boosting and logistic regression are trained on all the factors above. Their outputs are **blended** with Dixon-Coles and the bookmaker odds.
- The blend weights are learned on a held-out season by minimising log-loss. This keeps the output calibrated: a 60% prediction should come true about 60% of the time.
- Injuries and extreme weather then shift expected goals. That shift moves the final probabilities, damped by how much weight the bookmaker odds carry, because the odds already price in known injuries.
- Every prediction includes a `factors` list in plain language (who each factor favours and why) for the app's "Why?" section.

## Run it

```bash
pip install -r requirements.txt
export API_FOOTBALL_KEY=your_free_key     # optional; without it, use data/input/injuries.json
python -m predictor.predict --league EPL  # downloads data, backtests, writes output/predictions.json
python -m predictor.predict --synthetic   # offline test with simulated data
```

Leagues available: EPL, Championship, LaLiga, SerieA, Bundesliga, Ligue1 (see `config.py`).
Each run also writes `output/backtest.md`, the model's track record on the last 3 seasons compared with the bookmakers.

### Manual injuries (no API key needed)
`data/input/injuries.json`:
```json
{ "Arsenal": [ {"player": "Name", "position": "F", "importance": "key"} ] }
```
`position`: G/D/M/F. `importance`: key / regular / squad.

### Other leagues
Add club home cities to `data/input/team_cities.csv` (`team,city`) so weather and travel distance work.
If API-Football team names don't match automatically, map them in `data/input/team_name_overrides.json`.

## Deploying for the app (free)
Run `python -m predictor.predict` once a day with a free scheduled GitHub Action. Commit
`output/predictions.json` or upload it to Supabase/Firebase. The Flutter app then reads only that file and
never calls the data APIs itself, so the free request limits are never hit by users.

## Honest expectations
Football is low-scoring and random. Strong models land around 50–55% correct on
home/draw/away, and the bookmakers are very hard to beat. Judge the model by
`backtest.md` (log-loss, Brier, calibration), not by single matches.
