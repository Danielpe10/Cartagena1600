`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 1 | 0 | 1 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 0 | 0 | 0 |
| 11 | 48 | 0 | 0 | 0 |
| 99 | 48 | 1 | 0 | 1 |
| 123 | 48 | 1 | 0 | 1 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | Almacén del Barrio | resident | bodega: | 275 | 160 / 1040 (2) | 5 | -30 | base:_credit +5 | base:_deduct -30 |
| 99 | El Contrabandista | resident | Merchant | 91 | 1754 / 1754 (0) | 275 | -521 | engine:_credit_step_inner +275 | engine:_credit_step_inner -223, merchant:pay_workers -152, base:pay_storage_costs -119 |
| 123 | La Casa Flamenca | resident | Merchant | 171 | 1321 / 1321 (0) | 948 | -1226 | engine:_credit_step_inner +550, engine:_assign_charter_cargo +267, merchant:_deliver +131 | merchant:pay_workers -580, engine:_credit_step_inner -491, market:clear -96 |

## All 3 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 275.0 | -238.0 | 37.0 |
| merchant:pay_workers | 0.0 | -244.1 | -244.1 |
| engine:_assign_charter_cargo | 88.9 | 0.0 | 88.9 |
| base:pay_storage_costs | 0.0 | -59.4 | -59.4 |
| merchant:_deliver | 43.6 | 0.0 | 43.6 |
| market:clear | 0.0 | -31.8 | -31.8 |
| base:_deduct | 0.0 | -10.0 | -10.0 |
| events:apply_penalties | 0.0 | -9.0 | -9.0 |
| base:_credit | 1.5 | 0.0 | 1.5 |

**By kind:** resident 3

**Mean failures a seed:** 0.50; bankrupt at the end 0.50
