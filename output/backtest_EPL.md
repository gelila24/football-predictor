# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 910 | 0.511 | 1.0006 | 0.5995 | 0.2025 |
| ensemble_uncalibrated | 910 | 0.511 | 1.0006 | 0.5995 | 0.2025 |
| gbm | 910 | 0.487 | 1.0313 | 0.6174 | 0.2077 |
| logit | 910 | 0.482 | 1.0236 | 0.6123 | 0.2062 |
| dc | 910 | 0.502 | 1.0174 | 0.6060 | 0.2063 |
| market | 910 | 0.510 | 1.0011 | 0.5998 | 0.2026 |
| always_base_rates | 910 | 0.418 | 1.0810 | 0.6547 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 469 | 0.149 | 0.147 | -0.2 pts |
| 20-35% | 1295 | 0.262 | 0.279 | +1.7 pts |
| 35-50% | 491 | 0.419 | 0.411 | -0.8 pts |
| 50-65% | 316 | 0.569 | 0.516 | -5.3 pts |
| 65-80% | 140 | 0.709 | 0.693 | -1.6 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 469 | 0.149 | 0.147 | -0.2 pts |
| 20-35% | 1295 | 0.262 | 0.279 | +1.7 pts |
| 35-50% | 491 | 0.419 | 0.411 | -0.8 pts |
| 50-65% | 316 | 0.569 | 0.516 | -5.3 pts |
| 65-80% | 140 | 0.709 | 0.693 | -1.6 pts |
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
| 20-35% | 218 | 0.275 | 0.257 | -1.8 pts |
| 35-50% | 278 | 0.420 | 0.421 | +0.1 pts |
| 50-65% | 208 | 0.572 | 0.514 | -5.8 pts |
| 65-80% | 111 | 0.712 | 0.676 | -3.6 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 144 | 0.164 | 0.201 | +3.7 pts |
| 20-35% | 766 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 247 | 0.138 | 0.130 | -0.8 pts |
| 20-35% | 311 | 0.275 | 0.296 | +2.1 pts |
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
- 2627: accuracy 0.473, log-loss 1.0397, weights {'gbm': 0.031, 'logit': 0.154, 'dc': 0.059, 'market': 0.756}, calibration scale {'home': 1.116, 'draw': 0.966, 'away': 1.073}, offset {'home': 0.008, 'draw': -0.035, 'away': 0.027} (learned on 1140 matches)