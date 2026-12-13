# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 900 | 0.509 | 1.0004 | 0.5993 | 0.2024 |
| ensemble_uncalibrated | 900 | 0.509 | 1.0004 | 0.5993 | 0.2024 |
| gbm | 900 | 0.507 | 1.0304 | 0.6161 | 0.2072 |
| logit | 900 | 0.488 | 1.0249 | 0.6132 | 0.2065 |
| dc | 900 | 0.501 | 1.0188 | 0.6069 | 0.2068 |
| market | 900 | 0.510 | 1.0007 | 0.5996 | 0.2025 |
| always_base_rates | 900 | 0.418 | 1.0809 | 0.6547 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 476 | 0.149 | 0.153 | +0.4 pts |
| 20-35% | 1273 | 0.263 | 0.277 | +1.4 pts |
| 35-50% | 481 | 0.420 | 0.407 | -1.3 pts |
| 50-65% | 312 | 0.570 | 0.526 | -4.4 pts |
| 65-80% | 139 | 0.710 | 0.698 | -1.2 pts |
| 80-100% | 19 | 0.837 | 0.947 | +11.0 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 476 | 0.149 | 0.153 | +0.4 pts |
| 20-35% | 1273 | 0.263 | 0.277 | +1.4 pts |
| 35-50% | 481 | 0.420 | 0.407 | -1.3 pts |
| 50-65% | 312 | 0.570 | 0.526 | -4.4 pts |
| 65-80% | 139 | 0.710 | 0.698 | -1.2 pts |
| 80-100% | 19 | 0.837 | 0.947 | +11.0 pts |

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
| 0-20% | 82 | 0.153 | 0.110 | -4.3 pts |
| 20-35% | 212 | 0.278 | 0.255 | -2.3 pts |
| 35-50% | 275 | 0.421 | 0.415 | -0.6 pts |
| 50-65% | 203 | 0.572 | 0.527 | -4.5 pts |
| 65-80% | 111 | 0.712 | 0.676 | -3.6 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 149 | 0.165 | 0.208 | +4.3 pts |
| 20-35% | 751 | 0.254 | 0.277 | +2.3 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 245 | 0.138 | 0.135 | -0.3 pts |
| 20-35% | 310 | 0.275 | 0.290 | +1.5 pts |
| 35-50% | 206 | 0.418 | 0.398 | -2.0 pts |
| 50-65% | 109 | 0.565 | 0.523 | -4.2 pts |
| 65-80% | 28 | 0.699 | 0.786 | +8.7 pts |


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
- 2526: accuracy 0.492, log-loss 1.0157, weights {'gbm': 0.0, 'logit': 0.092, 'dc': 0.0, 'market': 0.908}, calibration scale {'home': 1.055, 'draw': 0.993, 'away': 1.085}, offset {'home': 0.019, 'draw': -0.048, 'away': 0.03} (learned on 1140 matches)
- 2627: accuracy 0.464, log-loss 1.0398, weights {'gbm': 0.018, 'logit': 0.14, 'dc': 0.061, 'market': 0.78}, calibration scale {'home': 1.115, 'draw': 0.97, 'away': 1.073}, offset {'home': 0.006, 'draw': -0.032, 'away': 0.027} (learned on 1140 matches)