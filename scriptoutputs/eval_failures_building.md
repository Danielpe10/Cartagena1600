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
| 99 | El Contrabandista | resident | Merchant | 91 | 1754 / 1754 (0) | 275 | -521 | engine:_credit_step_inner +275 | engine:_credit_step_inner -223, merchant:pay_workers -152, base:pay_storage_costs -119 |
| 123 | La Casa Flamenca | resident | Merchant | 171 | 1321 / 1321 (0) | 948 | -1226 | engine:_credit_step_inner +550, engine:_assign_charter_cargo +267, merchant:_deliver +131 | merchant:pay_workers -580, engine:_credit_step_inner -491, market:clear -96 |

## All 2 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 412.5 | -356.9 | 55.6 |
| merchant:pay_workers | 0.0 | -366.1 | -366.1 |
| engine:_assign_charter_cargo | 133.3 | 0.0 | 133.3 |
| base:pay_storage_costs | 0.0 | -89.0 | -89.0 |
| merchant:_deliver | 65.4 | 0.0 | 65.4 |
| market:clear | 0.0 | -47.8 | -47.8 |
| events:apply_penalties | 0.0 | -13.5 | -13.5 |

**By kind:** resident 2

**Mean failures a seed:** 0.33; bankrupt at the end 0.33
