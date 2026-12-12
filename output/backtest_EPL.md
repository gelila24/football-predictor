# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 900 | 0.511 | 1.0004 | 0.5993 | 0.2025 |
| ensemble_uncalibrated | 900 | 0.511 | 1.0004 | 0.5993 | 0.2025 |
| gbm | 900 | 0.491 | 1.0321 | 0.6182 | 0.2085 |
| logit | 900 | 0.487 | 1.0243 | 0.6129 | 0.2065 |
| dc | 900 | 0.501 | 1.0188 | 0.6069 | 0.2068 |
| market | 900 | 0.510 | 1.0007 | 0.5996 | 0.2025 |
| always_base_rates | 900 | 0.418 | 1.0809 | 0.6547 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 465 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1280 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 486 | 0.419 | 0.412 | -0.7 pts |
| 50-65% | 311 | 0.570 | 0.518 | -5.2 pts |
| 65-80% | 139 | 0.709 | 0.691 | -1.8 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 465 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1280 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 486 | 0.419 | 0.412 | -0.7 pts |
| 50-65% | 311 | 0.570 | 0.518 | -5.2 pts |
| 65-80% | 139 | 0.709 | 0.691 | -1.8 pts |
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
| 0-20% | 78 | 0.151 | 0.103 | -4.8 pts |
| 20-35% | 212 | 0.275 | 0.255 | -2.0 pts |
| 35-50% | 279 | 0.420 | 0.423 | +0.3 pts |
| 50-65% | 204 | 0.572 | 0.515 | -5.7 pts |
| 65-80% | 110 | 0.712 | 0.673 | -3.9 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 144 | 0.164 | 0.201 | +3.7 pts |
| 20-35% | 756 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 243 | 0.138 | 0.132 | -0.6 pts |
| 20-35% | 312 | 0.275 | 0.295 | +2.0 pts |
| 35-50% | 207 | 0.418 | 0.396 | -2.2 pts |
| 50-65% | 107 | 0.564 | 0.523 | -4.1 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |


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
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.056, 'draw': 1.011, 'away': 1.077}, offset {'home': 0.016, 'draw': -0.033, 'away': 0.017} (learned on 1140 matches)
- 2627: accuracy 0.471, log-loss 1.0408, weights {'gbm': 0.0, 'logit': 0.152, 'dc': 0.062, 'market': 0.785}, calibration scale {'home': 1.115, 'draw': 0.97, 'away': 1.073}, offset {'home': 0.005, 'draw': -0.033, 'away': 0.028} (learned on 1140 matches)