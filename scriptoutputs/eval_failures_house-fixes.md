`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 0 | 0 | 0 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 0 | 0 | 0 |
| 11 | 48 | 0 | 0 | 0 |
| 99 | 48 | 1 | 0 | 1 |
| 123 | 48 | 1 | 0 | 1 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 99 | El Contrabandista | resident | Merchant | 108 | 1754 / 1754 (0) | 275 | -519 | engine:_credit_step_inner +275 | engine:_credit_step_inner -247, merchant:pay_workers -152, base:pay_storage_costs -93 |
| 123 | La Casa Flamenca | resident | Merchant | 114 | 1321 / 1321 (0) | 975 | -1218 | engine:_credit_step_inner +550, merchant:_deliver +425 | merchant:pay_workers -496, engine:_credit_step_inner -435, market:clear -212 |

## All 2 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 412.5 | -341.2 | 71.3 |
| merchant:pay_workers | 0.0 | -324.2 | -324.2 |
| merchant:_deliver | 212.7 | 0.0 | 212.7 |
| market:clear | 0.0 | -105.8 | -105.8 |
| base:pay_storage_costs | 0.0 | -84.2 | -84.2 |
| events:apply_penalties | 0.0 | -13.5 | -13.5 |

**By kind:** resident 2

**Mean failures a seed:** 0.33; bankrupt at the end 0.33
