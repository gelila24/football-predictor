# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 1344 | 0.472 | 1.0394 | 0.6264 | 0.2133 |
| ensemble_uncalibrated | 1344 | 0.472 | 1.0394 | 0.6264 | 0.2133 |
| gbm | 1344 | 0.439 | 1.0725 | 0.6474 | 0.2212 |
| logit | 1344 | 0.450 | 1.0618 | 0.6399 | 0.2184 |
| dc | 1344 | 0.440 | 1.0703 | 0.6458 | 0.2221 |
| market | 1344 | 0.472 | 1.0376 | 0.6253 | 0.2129 |
| always_base_rates | 1344 | 0.436 | 1.0756 | 0.6507 | 0.2259 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 305 | 0.160 | 0.134 | -2.6 pts |
| 20-35% | 2326 | 0.275 | 0.278 | +0.3 pts |
| 35-50% | 955 | 0.414 | 0.430 | +1.6 pts |
| 50-65% | 376 | 0.558 | 0.511 | -4.7 pts |
| 65-80% | 66 | 0.706 | 0.758 | +5.2 pts |
| 80-100% | 4 | 0.818 | 0.750 | -6.8 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 305 | 0.160 | 0.134 | -2.6 pts |
| 20-35% | 2326 | 0.275 | 0.278 | +0.3 pts |
| 35-50% | 955 | 0.414 | 0.430 | +1.6 pts |
| 50-65% | 376 | 0.558 | 0.511 | -4.7 pts |
| 65-80% | 66 | 0.706 | 0.758 | +5.2 pts |
| 80-100% | 4 | 0.818 | 0.750 | -6.8 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 321 | 0.159 | 0.140 | -1.9 pts |
| 20-35% | 2324 | 0.276 | 0.278 | +0.2 pts |
| 35-50% | 932 | 0.415 | 0.433 | +1.8 pts |
| 50-65% | 380 | 0.557 | 0.508 | -4.9 pts |
| 65-80% | 69 | 0.704 | 0.739 | +3.5 pts |
| 80-100% | 6 | 0.821 | 0.833 | +1.2 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 31 | 0.164 | 0.194 | +3.0 pts |
| 20-35% | 311 | 0.296 | 0.305 | +0.9 pts |
| 35-50% | 626 | 0.419 | 0.431 | +1.2 pts |
| 50-65% | 313 | 0.560 | 0.537 | -2.3 pts |
| 65-80% | 59 | 0.707 | 0.746 | +3.9 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 57 | 0.173 | 0.158 | -1.5 pts |
| 20-35% | 1287 | 0.269 | 0.279 | +1.0 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 217 | 0.156 | 0.120 | -3.6 pts |
| 20-35% | 728 | 0.277 | 0.265 | -1.2 pts |
| 35-50% | 329 | 0.405 | 0.429 | +2.4 pts |
| 50-65% | 63 | 0.549 | 0.381 | -16.8 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 37 | 0.161 | 0.189 | +2.8 pts |
| 20-35% | 316 | 0.297 | 0.304 | +0.7 pts |
| 35-50% | 608 | 0.419 | 0.434 | +1.5 pts |
| 50-65% | 317 | 0.558 | 0.536 | -2.2 pts |
| 65-80% | 60 | 0.704 | 0.733 | +2.9 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 60 | 0.173 | 0.167 | -0.6 pts |
| 20-35% | 1284 | 0.270 | 0.279 | +0.9 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 224 | 0.155 | 0.125 | -3.0 pts |
| 20-35% | 724 | 0.277 | 0.265 | -1.2 pts |
| 35-50% | 324 | 0.407 | 0.432 | +2.5 pts |
| 50-65% | 63 | 0.550 | 0.365 | -18.5 pts |

## Per test season

- 2425: accuracy 0.484, log-loss 1.0299, weights {'gbm': 0.072, 'logit': 0.035, 'dc': 0.005, 'market': 0.888}, calibration scale {'home': 1.002, 'draw': 1.034, 'away': 0.961}, offset {'home': 0.025, 'draw': -0.01, 'away': -0.015} (learned on 1656 matches)
- 2526: accuracy 0.460, log-loss 1.0443, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.141, 'market': 0.859}, calibration scale {'home': 1.004, 'draw': 1.002, 'away': 1.004}, offset {'home': 0.023, 'draw': -0.012, 'away': -0.011} (learned on 1656 matches)
- 2627: accuracy 0.475, log-loss 1.0499, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 0.983, 'draw': 0.997, 'away': 1.02}, offset {'home': 0.009, 'draw': -0.018, 'away': 0.009} (learned on 1656 matches)