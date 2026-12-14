# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 900 | 0.510 | 1.0001 | 0.5992 | 0.2024 |
| ensemble_uncalibrated | 900 | 0.510 | 1.0001 | 0.5992 | 0.2024 |
| gbm | 900 | 0.496 | 1.0251 | 0.6136 | 0.2071 |
| logit | 900 | 0.486 | 1.0254 | 0.6136 | 0.2069 |
| dc | 900 | 0.501 | 1.0188 | 0.6069 | 0.2068 |
| market | 900 | 0.510 | 1.0007 | 0.5996 | 0.2025 |
| always_base_rates | 900 | 0.418 | 1.0809 | 0.6547 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 472 | 0.149 | 0.150 | +0.1 pts |
| 20-35% | 1276 | 0.263 | 0.277 | +1.4 pts |
| 35-50% | 482 | 0.419 | 0.411 | -0.8 pts |
| 50-65% | 311 | 0.570 | 0.518 | -5.2 pts |
| 65-80% | 140 | 0.709 | 0.707 | -0.2 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 472 | 0.149 | 0.150 | +0.1 pts |
| 20-35% | 1276 | 0.263 | 0.277 | +1.4 pts |
| 35-50% | 482 | 0.419 | 0.411 | -0.8 pts |
| 50-65% | 311 | 0.570 | 0.518 | -5.2 pts |
| 65-80% | 140 | 0.709 | 0.707 | -0.2 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 466 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1279 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 482 | 0.419 | 0.415 | -0.4 pts |
| 50-65% | 315 | 0.569 | 0.511 | -5.8 pts |
| 65-80% | 138 | 0.709 | 0.688 | -2.1 pts |
| 80-100% | 20 | 0.835 | 0.950 | +11.5 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 79 | 0.152 | 0.101 | -5.1 pts |
| 20-35% | 213 | 0.276 | 0.254 | -2.2 pts |
| 35-50% | 276 | 0.420 | 0.420 | +0.0 pts |
| 50-65% | 203 | 0.572 | 0.512 | -6.0 pts |
| 65-80% | 112 | 0.712 | 0.688 | -2.4 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 149 | 0.165 | 0.201 | +3.6 pts |
| 20-35% | 751 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 244 | 0.138 | 0.135 | -0.3 pts |
| 20-35% | 312 | 0.275 | 0.288 | +1.3 pts |
| 35-50% | 206 | 0.418 | 0.398 | -2.0 pts |
| 50-65% | 108 | 0.566 | 0.528 | -3.8 pts |
| 65-80% | 28 | 0.698 | 0.786 | +8.8 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 79 | 0.152 | 0.114 | -3.8 pts |
| 20-35% | 213 | 0.276 | 0.249 | -2.7 pts |
| 35-50% | 273 | 0.419 | 0.429 | +1.0 pts |
| 50-65% | 208 | 0.572 | 0.510 | -6.2 pts |
| 65-80% | 109 | 0.712 | 0.670 | -4.2 pts |
| 80-100% | 18 | 0.837 | 1.000 | +16.3 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 146 | 0.164 | 0.199 | +3.5 pts |
| 20-35% | 754 | 0.253 | 0.279 | +2.6 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 241 | 0.137 | 0.129 | -0.8 pts |
| 20-35% | 312 | 0.274 | 0.298 | +2.4 pts |
| 35-50% | 209 | 0.418 | 0.397 | -2.1 pts |
| 50-65% | 107 | 0.565 | 0.514 | -5.1 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |

## Per test season

- 2425: accuracy 0.542, log-loss 0.9706, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.051, 'draw': 1.044, 'away': 1.101}, offset {'home': 0.026, 'draw': -0.037, 'away': 0.011} (learned on 1140 matches)
- 2526: accuracy 0.495, log-loss 1.0154, weights {'gbm': 0.0, 'logit': 0.066, 'dc': 0.0, 'market': 0.934}, calibration scale {'home': 1.056, 'draw': 0.999, 'away': 1.082}, offset {'home': 0.018, 'draw': -0.043, 'away': 0.025} (learned on 1140 matches)
- 2627: accuracy 0.464, log-loss 1.0389, weights {'gbm': 0.065, 'logit': 0.118, 'dc': 0.052, 'market': 0.765}, calibration scale {'home': 1.119, 'draw': 0.977, 'away': 1.069}, offset {'home': 0.006, 'draw': -0.024, 'away': 0.018} (learned on 1140 matches)