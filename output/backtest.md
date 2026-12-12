# Backtest report

| model | n | accuracy | log-loss | Brier | RPS |
|---|---|---|---|---|---|
| ensemble | 1344 | 0.470 | 1.0414 | 0.6277 | 0.2139 |
| gbm | 1344 | 0.440 | 1.0697 | 0.6450 | 0.2201 |
| logit | 1344 | 0.447 | 1.0617 | 0.6397 | 0.2185 |
| dc | 1344 | 0.440 | 1.0703 | 0.6458 | 0.2221 |
| market | 1344 | 0.472 | 1.0376 | 0.6253 | 0.2129 |
| always_base_rates | 1344 | 0.436 | 1.0756 | 0.6507 | 0.2259 |

Lower log-loss / Brier / RPS = better. 'market' = bookmaker odds (the benchmark to beat).

## Calibration (predicted vs actual frequency)

| bucket | n | predicted | actual |
|---|---|---|---|
| 0-20% | 322 | 0.16 | 0.158 |
| 20-35% | 2301 | 0.274 | 0.277 |
| 35-50% | 959 | 0.415 | 0.422 |
| 50-65% | 374 | 0.56 | 0.516 |
| 65-80% | 72 | 0.706 | 0.75 |
| 80-100% | 4 | 0.816 | 0.75 |

## Blend weights per test season

- 2425: {'gbm': 0.151, 'logit': 0.0, 'dc': 0.0, 'market': 0.849}, temperature 0.957 (accuracy 0.480)
- 2526: {'gbm': 0.0, 'logit': 0.0, 'dc': 0.314, 'market': 0.686}, temperature 0.976 (accuracy 0.458)
- 2627: {'gbm': 0.0, 'logit': 0.0, 'dc': 0.0, 'market': 1.0}, temperature 1.016 (accuracy 0.475)