# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 930 | 0.513 | 1.0001 | 0.5993 | 0.2023 |
| ensemble_uncalibrated | 930 | 0.513 | 1.0001 | 0.5993 | 0.2023 |
| gbm | 930 | 0.487 | 1.0336 | 0.6190 | 0.2090 |
| logit | 930 | 0.482 | 1.0235 | 0.6126 | 0.2065 |
| dc | 930 | 0.503 | 1.0168 | 0.6059 | 0.2061 |
| market | 930 | 0.512 | 1.0002 | 0.5993 | 0.2023 |
| always_base_rates | 930 | 0.418 | 1.0808 | 0.6546 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 488 | 0.149 | 0.150 | +0.1 pts |
| 20-35% | 1317 | 0.262 | 0.276 | +1.4 pts |
| 35-50% | 497 | 0.420 | 0.419 | -0.1 pts |
| 50-65% | 324 | 0.569 | 0.512 | -5.7 pts |
| 65-80% | 145 | 0.709 | 0.697 | -1.2 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 488 | 0.149 | 0.150 | +0.1 pts |
| 20-35% | 1317 | 0.262 | 0.276 | +1.4 pts |
| 35-50% | 497 | 0.420 | 0.419 | -0.1 pts |
| 50-65% | 324 | 0.569 | 0.512 | -5.7 pts |
| 65-80% | 145 | 0.709 | 0.697 | -1.2 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: bookmaker odds alone

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 479 | 0.148 | 0.148 | +0.0 pts |
| 20-35% | 1326 | 0.262 | 0.277 | +1.5 pts |
| 35-50% | 495 | 0.420 | 0.420 | +0.0 pts |
| 50-65% | 327 | 0.569 | 0.511 | -5.8 pts |
| 65-80% | 143 | 0.709 | 0.685 | -2.4 pts |
| 80-100% | 20 | 0.835 | 0.950 | +11.5 pts |

## Calibration by outcome: ensemble

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 85 | 0.154 | 0.106 | -4.8 pts |
| 20-35% | 219 | 0.276 | 0.251 | -2.5 pts |
| 35-50% | 282 | 0.421 | 0.426 | +0.5 pts |
| 50-65% | 211 | 0.571 | 0.517 | -5.4 pts |
| 65-80% | 116 | 0.712 | 0.681 | -3.1 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 152 | 0.165 | 0.204 | +3.9 pts |
| 20-35% | 778 | 0.254 | 0.278 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 251 | 0.138 | 0.131 | -0.7 pts |
| 20-35% | 320 | 0.274 | 0.291 | +1.7 pts |
| 35-50% | 215 | 0.418 | 0.409 | -0.9 pts |
| 50-65% | 113 | 0.565 | 0.504 | -6.1 pts |
| 65-80% | 29 | 0.697 | 0.759 | +6.2 pts |


## Calibration by outcome: bookmakers

**home**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 81 | 0.152 | 0.111 | -4.1 pts |
| 20-35% | 223 | 0.275 | 0.247 | -2.8 pts |
| 35-50% | 280 | 0.420 | 0.432 | +1.2 pts |
| 50-65% | 215 | 0.571 | 0.512 | -5.9 pts |
| 65-80% | 113 | 0.712 | 0.673 | -3.9 pts |
| 80-100% | 18 | 0.837 | 1.000 | +16.3 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 151 | 0.165 | 0.205 | +4.0 pts |
| 20-35% | 779 | 0.253 | 0.277 | +2.4 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 247 | 0.137 | 0.126 | -1.1 pts |
| 20-35% | 324 | 0.274 | 0.296 | +2.2 pts |
| 35-50% | 215 | 0.419 | 0.405 | -1.4 pts |
| 50-65% | 112 | 0.565 | 0.509 | -5.6 pts |
| 65-80% | 30 | 0.695 | 0.733 | +3.8 pts |

## Per test season

- 2425: accuracy 0.542, log-loss 0.9706, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.051, 'draw': 1.044, 'away': 1.101}, offset {'home': 0.026, 'draw': -0.037, 'away': 0.011} (learned on 1140 matches)
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.054, 'dc': 0.0, 'market': 0.946}, calibration scale {'home': 1.057, 'draw': 1.001, 'away': 1.081}, offset {'home': 0.018, 'draw': -0.041, 'away': 0.023} (learned on 1140 matches)
- 2627: accuracy 0.488, log-loss 1.0322, weights {'gbm': 0.0, 'logit': 0.181, 'dc': 0.066, 'market': 0.753}, calibration scale {'home': 1.117, 'draw': 0.966, 'away': 1.072}, offset {'home': 0.008, 'draw': -0.036, 'away': 0.028} (learned on 1140 matches)