# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 930 | 0.513 | 0.9997 | 0.5990 | 0.2023 |
| ensemble_uncalibrated | 930 | 0.513 | 0.9997 | 0.5990 | 0.2023 |
| gbm | 930 | 0.490 | 1.0339 | 0.6191 | 0.2091 |
| logit | 930 | 0.483 | 1.0231 | 0.6122 | 0.2063 |
| dc | 930 | 0.503 | 1.0168 | 0.6059 | 0.2061 |
| market | 930 | 0.512 | 1.0002 | 0.5993 | 0.2023 |
| always_base_rates | 930 | 0.418 | 1.0808 | 0.6546 | 0.2298 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 476 | 0.148 | 0.147 | -0.1 pts |
| 20-35% | 1330 | 0.262 | 0.277 | +1.5 pts |
| 35-50% | 497 | 0.420 | 0.419 | -0.1 pts |
| 50-65% | 323 | 0.568 | 0.514 | -5.4 pts |
| 65-80% | 145 | 0.709 | 0.690 | -1.9 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 476 | 0.148 | 0.147 | -0.1 pts |
| 20-35% | 1330 | 0.262 | 0.277 | +1.5 pts |
| 35-50% | 497 | 0.420 | 0.419 | -0.1 pts |
| 50-65% | 323 | 0.568 | 0.514 | -5.4 pts |
| 65-80% | 145 | 0.709 | 0.690 | -1.9 pts |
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
| 0-20% | 81 | 0.152 | 0.099 | -5.3 pts |
| 20-35% | 222 | 0.275 | 0.252 | -2.3 pts |
| 35-50% | 283 | 0.420 | 0.428 | +0.8 pts |
| 50-65% | 212 | 0.571 | 0.514 | -5.7 pts |
| 65-80% | 115 | 0.712 | 0.678 | -3.4 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 147 | 0.164 | 0.204 | +4.0 pts |
| 20-35% | 783 | 0.254 | 0.277 | +2.3 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 248 | 0.137 | 0.129 | -0.8 pts |
| 20-35% | 325 | 0.274 | 0.292 | +1.8 pts |
| 35-50% | 214 | 0.419 | 0.407 | -1.2 pts |
| 50-65% | 111 | 0.564 | 0.514 | -5.0 pts |
| 65-80% | 30 | 0.694 | 0.733 | +3.9 pts |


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
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, calibration scale {'home': 1.056, 'draw': 1.011, 'away': 1.077}, offset {'home': 0.016, 'draw': -0.033, 'away': 0.017} (learned on 1140 matches)
- 2627: accuracy 0.488, log-loss 1.0302, weights {'gbm': 0.0, 'logit': 0.151, 'dc': 0.06, 'market': 0.789}, calibration scale {'home': 1.116, 'draw': 0.97, 'away': 1.072}, offset {'home': 0.006, 'draw': -0.033, 'away': 0.026} (learned on 1140 matches)