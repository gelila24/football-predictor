# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 940 | 0.514 | 0.9981 | 0.5979 | 0.2016 |
| ensemble_uncalibrated | 940 | 0.514 | 0.9981 | 0.5979 | 0.2016 |
| gbm | 940 | 0.498 | 1.0235 | 0.6148 | 0.2076 |
| logit | 940 | 0.483 | 1.0266 | 0.6141 | 0.2069 |
| dc | 940 | 0.503 | 1.0160 | 0.6053 | 0.2058 |
| market | 940 | 0.514 | 0.9987 | 0.5982 | 0.2017 |
| always_base_rates | 940 | 0.415 | 1.0817 | 0.6553 | 0.2300 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 486 | 0.149 | 0.146 | -0.3 pts |
| 20-35% | 1337 | 0.262 | 0.277 | +1.5 pts |
| 35-50% | 505 | 0.419 | 0.418 | -0.1 pts |
| 50-65% | 329 | 0.569 | 0.517 | -5.2 pts |
| 65-80% | 144 | 0.709 | 0.694 | -1.5 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 486 | 0.149 | 0.146 | -0.3 pts |
| 20-35% | 1337 | 0.262 | 0.277 | +1.5 pts |
| 35-50% | 505 | 0.419 | 0.418 | -0.1 pts |
| 50-65% | 329 | 0.569 | 0.517 | -5.2 pts |
| 65-80% | 144 | 0.709 | 0.694 | -1.5 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 483 | 0.149 | 0.147 | -0.2 pts |
| 20-35% | 1341 | 0.262 | 0.276 | +1.4 pts |
| 35-50% | 500 | 0.420 | 0.420 | +0.0 pts |
| 50-65% | 333 | 0.569 | 0.517 | -5.2 pts |
| 65-80% | 143 | 0.709 | 0.685 | -2.4 pts |
| 80-100% | 20 | 0.835 | 0.950 | +11.5 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 85 | 0.153 | 0.106 | -4.7 pts |
| 20-35% | 224 | 0.275 | 0.246 | -2.9 pts |
| 35-50% | 286 | 0.419 | 0.423 | +0.4 pts |
| 50-65% | 214 | 0.571 | 0.514 | -5.7 pts |
| 65-80% | 114 | 0.713 | 0.684 | -2.9 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 149 | 0.165 | 0.201 | +3.6 pts |
| 20-35% | 791 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 252 | 0.138 | 0.127 | -1.1 pts |
| 20-35% | 322 | 0.275 | 0.295 | +2.0 pts |
| 35-50% | 219 | 0.419 | 0.411 | -0.8 pts |
| 50-65% | 115 | 0.565 | 0.522 | -4.3 pts |
| 65-80% | 30 | 0.695 | 0.733 | +3.8 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 84 | 0.153 | 0.107 | -4.6 pts |
| 20-35% | 227 | 0.275 | 0.242 | -3.3 pts |
| 35-50% | 282 | 0.420 | 0.429 | +0.9 pts |
| 50-65% | 216 | 0.571 | 0.514 | -5.7 pts |
| 65-80% | 113 | 0.712 | 0.673 | -3.9 pts |
| 80-100% | 18 | 0.837 | 1.000 | +16.3 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 151 | 0.165 | 0.205 | +4.0 pts |
| 20-35% | 789 | 0.253 | 0.278 | +2.5 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 248 | 0.137 | 0.125 | -1.2 pts |
| 20-35% | 325 | 0.274 | 0.295 | +2.1 pts |
| 35-50% | 218 | 0.419 | 0.408 | -1.1 pts |
| 50-65% | 117 | 0.565 | 0.521 | -4.4 pts |
| 65-80% | 30 | 0.695 | 0.733 | +3.8 pts |

## Per test season

- 2425: accuracy 0.542, log-loss 0.9706, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.051, 'draw': 1.044, 'away': 1.101}, offset {'home': 0.026, 'draw': -0.037, 'away': 0.011} (learned on 1140 matches)
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.056, 'draw': 1.011, 'away': 1.077}, offset {'home': 0.016, 'draw': -0.033, 'away': 0.017} (learned on 1140 matches)
- 2627: accuracy 0.494, log-loss 1.0202, weights {'gbm': 0.066, 'logit': 0.112, 'dc': 0.053, 'market': 0.769}, calibration scale {'home': 1.117, 'draw': 0.975, 'away': 1.067}, offset {'home': 0.008, 'draw': -0.024, 'away': 0.017} (learned on 1140 matches)