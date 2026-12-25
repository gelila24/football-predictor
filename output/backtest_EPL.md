# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 920 | 0.512 | 0.9992 | 0.5986 | 0.2022 |
| ensemble_uncalibrated | 920 | 0.512 | 0.9992 | 0.5986 | 0.2022 |
| gbm | 920 | 0.493 | 1.0256 | 0.6131 | 0.2069 |
| logit | 920 | 0.478 | 1.0254 | 0.6132 | 0.2067 |
| dc | 920 | 0.503 | 1.0163 | 0.6053 | 0.2060 |
| market | 920 | 0.511 | 0.9996 | 0.5989 | 0.2023 |
| always_base_rates | 920 | 0.420 | 1.0803 | 0.6543 | 0.2297 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 474 | 0.148 | 0.146 | -0.2 pts |
| 20-35% | 1313 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 492 | 0.420 | 0.415 | -0.5 pts |
| 50-65% | 318 | 0.569 | 0.516 | -5.3 pts |
| 65-80% | 144 | 0.709 | 0.694 | -1.5 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 474 | 0.148 | 0.146 | -0.2 pts |
| 20-35% | 1313 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 492 | 0.420 | 0.415 | -0.5 pts |
| 50-65% | 318 | 0.569 | 0.516 | -5.3 pts |
| 65-80% | 144 | 0.709 | 0.694 | -1.5 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 476 | 0.148 | 0.147 | -0.1 pts |
| 20-35% | 1309 | 0.262 | 0.278 | +1.6 pts |
| 35-50% | 491 | 0.419 | 0.415 | -0.4 pts |
| 50-65% | 322 | 0.569 | 0.512 | -5.7 pts |
| 65-80% | 142 | 0.709 | 0.690 | -1.9 pts |
| 80-100% | 20 | 0.835 | 0.950 | +11.5 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 78 | 0.151 | 0.103 | -4.8 pts |
| 20-35% | 218 | 0.275 | 0.257 | -1.8 pts |
| 35-50% | 282 | 0.420 | 0.422 | +0.2 pts |
| 50-65% | 210 | 0.571 | 0.514 | -5.7 pts |
| 65-80% | 115 | 0.712 | 0.678 | -3.4 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 147 | 0.164 | 0.197 | +3.3 pts |
| 20-35% | 773 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 249 | 0.138 | 0.129 | -0.9 pts |
| 20-35% | 322 | 0.275 | 0.292 | +1.7 pts |
| 35-50% | 210 | 0.419 | 0.405 | -1.4 pts |
| 50-65% | 108 | 0.564 | 0.519 | -4.5 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 79 | 0.152 | 0.114 | -3.8 pts |
| 20-35% | 219 | 0.276 | 0.251 | -2.5 pts |
| 35-50% | 277 | 0.420 | 0.426 | +0.6 pts |
| 50-65% | 214 | 0.571 | 0.514 | -5.7 pts |
| 65-80% | 113 | 0.712 | 0.673 | -3.9 pts |
| 80-100% | 18 | 0.837 | 1.000 | +16.3 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 150 | 0.165 | 0.200 | +3.5 pts |
| 20-35% | 770 | 0.253 | 0.278 | +2.5 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 247 | 0.137 | 0.126 | -1.1 pts |
| 20-35% | 320 | 0.274 | 0.297 | +2.3 pts |
| 35-50% | 214 | 0.419 | 0.402 | -1.7 pts |
| 50-65% | 108 | 0.565 | 0.509 | -5.6 pts |
| 65-80% | 29 | 0.696 | 0.759 | +6.3 pts |

## Per test season

- 2425: accuracy 0.542, log-loss 0.9706, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.051, 'draw': 1.044, 'away': 1.101}, offset {'home': 0.026, 'draw': -0.037, 'away': 0.011} (learned on 1140 matches)
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.056, 'draw': 1.011, 'away': 1.077}, offset {'home': 0.016, 'draw': -0.033, 'away': 0.017} (learned on 1140 matches)
- 2627: accuracy 0.481, log-loss 1.0294, weights {'gbm': 0.039, 'logit': 0.116, 'dc': 0.053, 'market': 0.793}, calibration scale {'home': 1.117, 'draw': 0.973, 'away': 1.069}, offset {'home': 0.008, 'draw': -0.028, 'away': 0.021} (learned on 1140 matches)