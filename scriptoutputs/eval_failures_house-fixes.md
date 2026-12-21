`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 0 | 0 | 0 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 0 | 0 | 0 |
| 11 | 48 | 0 | 0 | 0 |
| 99 | 48 | 0 | 0 | 0 |
| 123 | 48 | 1 | 0 | 1 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 123 | La Casa Flamenca | resident | Merchant | 114 | 1321 / 1321 (0) | 975 | -1218 | engine:_credit_step_inner +550, merchant:_deliver +425 | merchant:pay_workers -496, engine:_credit_step_inner -435, market:clear -212 |

## All 1 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 550.0 | -435.2 | 114.8 |
| merchant:pay_workers | 0.0 | -496.4 | -496.4 |
| merchant:_deliver | 425.3 | 0.0 | 425.3 |
| market:clear | 0.0 | -211.5 | -211.5 |
| base:pay_storage_costs | 0.0 | -75.2 | -75.2 |

**By kind:** resident 1

**Mean failures a seed:** 0.17; bankrupt at the end 0.17
