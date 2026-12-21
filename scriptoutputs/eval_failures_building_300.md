`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 1 | 0 | 1 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 0 | 0 | 0 |
| 11 | 48 | 0 | 0 | 0 |
| 99 | 48 | 1 | 0 | 1 |
| 123 | 48 | 0 | 0 | 0 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | La Compañía Sevillana | resident | Merchant | 231 | 1052 / 1570 (188) | 550 | -870 | engine:_credit_step_inner +550 | base:pay_storage_costs -369, engine:_credit_step_inner -350, merchant:pay_workers -124 |
| 99 | Saladero El Ancla | resident | mill:fish | 253 | 1242 / 6741 (129) | 7277 | -8546 | market:fill +5850, engine:_credit_step_inner +825, market:_fill_raw_agent_trades +602 | market:_fill_raw_agent_trades -3870, bodega:collect_fees -2382, base:_deduct -1146 |

## All 2 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| market:fill | 2924.8 | 0.0 | 2924.8 |
| market:_fill_raw_agent_trades | 301.2 | -1934.8 | -1633.5 |
| bodega:collect_fees | 0.0 | -1190.9 | -1190.9 |
| engine:_credit_step_inner | 687.5 | -196.8 | 490.6 |
| base:_deduct | 0.0 | -572.8 | -572.8 |
| market:_fill_raw_buys | 0.0 | -267.6 | -267.6 |
| engine:_owner_draws | 0.0 | -234.8 | -234.8 |
| base:pay_storage_costs | 0.0 | -204.1 | -204.1 |
| merchant:pay_workers | 0.0 | -62.0 | -62.0 |
| obras:advance | 0.0 | -31.0 | -31.0 |
| events:apply_penalties | 0.0 | -13.5 | -13.5 |

**By kind:** resident 2

**Mean failures a seed:** 0.33; bankrupt at the end 0.33
