`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 0 | 0 | 0 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 0 | 0 | 0 |
| 11 | 48 | 0 | 0 | 0 |
| 99 | 48 | 1 | 0 | 1 |
| 123 | 48 | 0 | 0 | 0 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 99 | El Contrabandista | resident | Merchant | 106 | 1754 / 1754 (0) | 275 | -453 | engine:_credit_step_inner +275 | engine:_credit_step_inner -204, merchant:pay_workers -152, base:pay_storage_costs -84 |

## All 1 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 275.0 | -203.9 | 71.1 |
| merchant:pay_workers | 0.0 | -152.0 | -152.0 |
| base:pay_storage_costs | 0.0 | -83.7 | -83.7 |
| events:apply_penalties | 0.0 | -13.5 | -13.5 |

**By kind:** resident 1

**Mean failures a seed:** 0.17; bankrupt at the end 0.17
