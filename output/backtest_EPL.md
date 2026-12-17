# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 910 | 0.511 | 1.0007 | 0.5996 | 0.2025 |
| ensemble_uncalibrated | 910 | 0.511 | 1.0007 | 0.5996 | 0.2025 |
| gbm | 910 | 0.499 | 1.0327 | 0.6179 | 0.2086 |
| logit | 910 | 0.484 | 1.0257 | 0.6138 | 0.2069 |
| dc | 910 | 0.502 | 1.0174 | 0.6060 | 0.2063 |
| market | 910 | 0.510 | 1.0011 | 0.5998 | 0.2026 |
| always_base_rates | 910 | 0.418 | 1.0810 | 0.6547 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 466 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1299 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 491 | 0.419 | 0.413 | -0.6 pts |
| 50-65% | 316 | 0.570 | 0.516 | -5.4 pts |
| 65-80% | 139 | 0.709 | 0.691 | -1.8 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 466 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1299 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 491 | 0.419 | 0.413 | -0.6 pts |
| 50-65% | 316 | 0.570 | 0.516 | -5.4 pts |
| 65-80% | 139 | 0.709 | 0.691 | -1.8 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 468 | 0.148 | 0.147 | -0.1 pts |
| 20-35% | 1297 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 487 | 0.419 | 0.417 | -0.2 pts |
| 50-65% | 320 | 0.569 | 0.509 | -6.0 pts |
| 65-80% | 138 | 0.709 | 0.688 | -2.1 pts |
| 80-100% | 20 | 0.835 | 0.950 | +11.5 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 78 | 0.151 | 0.103 | -4.8 pts |
| 20-35% | 219 | 0.275 | 0.256 | -1.9 pts |
| 35-50% | 278 | 0.420 | 0.424 | +0.4 pts |
| 50-65% | 208 | 0.573 | 0.514 | -5.9 pts |
| 65-80% | 110 | 0.712 | 0.673 | -3.9 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 144 | 0.164 | 0.201 | +3.7 pts |
| 20-35% | 766 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 244 | 0.138 | 0.131 | -0.7 pts |
| 20-35% | 314 | 0.274 | 0.293 | +1.9 pts |
| 35-50% | 213 | 0.418 | 0.399 | -1.9 pts |
| 50-65% | 108 | 0.564 | 0.519 | -4.5 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 79 | 0.152 | 0.114 | -3.8 pts |
| 20-35% | 219 | 0.276 | 0.251 | -2.5 pts |
| 35-50% | 273 | 0.419 | 0.429 | +1.0 pts |
| 50-65% | 212 | 0.571 | 0.509 | -6.2 pts |
| 65-80% | 109 | 0.712 | 0.670 | -4.2 pts |
| 80-100% | 18 | 0.837 | 1.000 | +16.3 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 146 | 0.164 | 0.199 | +3.5 pts |
| 20-35% | 764 | 0.253 | 0.279 | +2.6 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 243 | 0.138 | 0.128 | -1.0 pts |
| 20-35% | 314 | 0.274 | 0.296 | +2.2 pts |
| 35-50% | 214 | 0.419 | 0.402 | -1.7 pts |
| 50-65% | 108 | 0.565 | 0.509 | -5.6 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |

## Per test season

- 2425: accuracy 0.542, log-loss 0.9706, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.051, 'draw': 1.044, 'away': 1.101}, offset {'home': 0.026, 'draw': -0.037, 'away': 0.011} (learned on 1140 matches)
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.056, 'draw': 1.011, 'away': 1.077}, offset {'home': 0.016, 'draw': -0.033, 'away': 0.017} (learned on 1140 matches)
- 2627: accuracy 0.473, log-loss 1.0401, weights {'gbm': 0.003, 'logit': 0.128, 'dc': 0.058, 'market': 0.812}, calibration scale {'home': 1.114, 'draw': 0.975, 'away': 1.071}, offset {'home': 0.004, 'draw': -0.029, 'away': 0.024} (learned on 1140 matches)