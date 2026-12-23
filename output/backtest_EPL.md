# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 920 | 0.512 | 0.9996 | 0.5988 | 0.2023 |
| ensemble_uncalibrated | 920 | 0.512 | 0.9996 | 0.5988 | 0.2023 |
| gbm | 920 | 0.492 | 1.0303 | 0.6173 | 0.2080 |
| logit | 920 | 0.480 | 1.0232 | 0.6117 | 0.2062 |
| dc | 920 | 0.503 | 1.0163 | 0.6053 | 0.2060 |
| market | 920 | 0.511 | 0.9996 | 0.5989 | 0.2023 |
| always_base_rates | 920 | 0.420 | 1.0803 | 0.6543 | 0.2297 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).
Gap = actual minus predicted; negative means overconfident.

## Calibration: ensemble (final)

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 484 | 0.149 | 0.149 | +0.0 pts |
| 20-35% | 1304 | 0.263 | 0.278 | +1.5 pts |
| 35-50% | 490 | 0.420 | 0.412 | -0.8 pts |
| 50-65% | 320 | 0.569 | 0.519 | -5.0 pts |
| 65-80% | 143 | 0.710 | 0.699 | -1.1 pts |
| 80-100% | 19 | 0.836 | 0.947 | +11.1 pts |

## Calibration: ensemble before calibration step

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 484 | 0.149 | 0.149 | +0.0 pts |
| 20-35% | 1304 | 0.263 | 0.278 | +1.5 pts |
| 35-50% | 490 | 0.420 | 0.412 | -0.8 pts |
| 50-65% | 320 | 0.569 | 0.519 | -5.0 pts |
| 65-80% | 143 | 0.710 | 0.699 | -1.1 pts |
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
| 0-20% | 81 | 0.153 | 0.099 | -5.4 pts |
| 20-35% | 220 | 0.278 | 0.259 | -1.9 pts |
| 35-50% | 276 | 0.421 | 0.420 | -0.1 pts |
| 50-65% | 211 | 0.571 | 0.521 | -5.0 pts |
| 65-80% | 115 | 0.712 | 0.678 | -3.4 pts |
| 80-100% | 17 | 0.839 | 1.000 | +16.1 pts |

**draw**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 152 | 0.165 | 0.204 | +3.9 pts |
| 20-35% | 768 | 0.254 | 0.277 | +2.3 pts |

**away**

| bucket | n | predicted | actual | gap |
|---|---|---|---|---|
| 0-20% | 251 | 0.138 | 0.131 | -0.7 pts |
| 20-35% | 316 | 0.274 | 0.291 | +1.7 pts |
| 35-50% | 214 | 0.418 | 0.402 | -1.6 pts |
| 50-65% | 109 | 0.565 | 0.514 | -5.1 pts |
| 65-80% | 28 | 0.698 | 0.786 | +8.8 pts |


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
- 2526: accuracy 0.495, log-loss 1.0153, weights {'gbm': 0.0, 'logit': 0.051, 'dc': 0.0, 'market': 0.949}, calibration scale {'home': 1.057, 'draw': 1.002, 'away': 1.081}, offset {'home': 0.018, 'draw': -0.041, 'away': 0.023} (learned on 1140 matches)
- 2627: accuracy 0.481, log-loss 1.0312, weights {'gbm': 0.003, 'logit': 0.189, 'dc': 0.063, 'market': 0.744}, calibration scale {'home': 1.117, 'draw': 0.965, 'away': 1.072}, offset {'home': 0.009, 'draw': -0.037, 'away': 0.028} (learned on 1140 matches)