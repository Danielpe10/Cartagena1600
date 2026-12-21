`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 4 | 0 | 4 |
| 42 | 48 | 4 | 0 | 4 |
| 7 | 48 | 4 | 0 | 4 |
| 11 | 48 | 3 | 0 | 3 |
| 99 | 48 | 4 | 0 | 4 |
| 123 | 48 | 3 | 0 | 3 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | Tejar de Turbaco | resident | mill:tile | 226 | 1082 / 1398 (22) | 0 | -71 | — | base:pay_storage_costs -53, events:apply_penalties -18 |
| 1700 | Horno de Ladrillo | resident | mill:masonry | 261 | 1395 / 1427 (4) | 7 | -71 | engine:run_turn +7 | base:pay_storage_costs -57, events:apply_penalties -14 |
| 1700 | Calera de la Bahía | resident | mill:stone | 262 | 1076 / 1124 (3) | 0 | -71 | — | base:pay_storage_costs -58, events:apply_penalties -14 |
| 1700 | Aserradero del Río | resident | mill:timber | 298 | 1468 / 1468 (0) | 0 | -75 | — | base:pay_storage_costs -48, events:apply_penalties -27 |
| 42 | Tejar de Turbaco | resident | mill:tile | 223 | 1531 / 1531 (0) | 0 | -54 | — | base:pay_storage_costs -40, events:apply_penalties -14 |
| 42 | Horno de Ladrillo | resident | mill:masonry | 226 | 1040 / 1058 (1) | 0 | -80 | — | base:pay_storage_costs -66, events:apply_penalties -14 |
| 42 | Calera de la Bahía | resident | mill:stone | 249 | 1300 / 1345 (2) | 0 | -105 | — | base:pay_storage_costs -78, events:apply_penalties -27 |
| 42 | Aserradero del Río | resident | mill:timber | 285 | 1019 / 1046 (3) | 0 | -44 | — | base:pay_storage_costs -30, events:apply_penalties -14 |
| 7 | Tejar de Turbaco | resident | mill:tile | 229 | 1347 / 1357 (1) | 0 | -46 | — | base:pay_storage_costs -33, events:apply_penalties -14 |
| 7 | Aserradero del Río | resident | mill:timber | 240 | 1056 / 1159 (18) | 0 | -62 | — | base:pay_storage_costs -62 |
| 7 | Calera de la Bahía | resident | mill:stone | 266 | 1186 / 1233 (3) | 0 | -56 | — | base:pay_storage_costs -42, events:apply_penalties -14 |
| 7 | Horno de Ladrillo | resident | mill:masonry | 267 | 1398 / 1430 (4) | 0 | -68 | — | base:pay_storage_costs -55, events:apply_penalties -14 |
| 11 | Calera de la Bahía | resident | mill:stone | 239 | 1230 / 1358 (16) | 0 | -73 | — | base:pay_storage_costs -73 |
| 11 | Horno de Ladrillo | resident | mill:masonry | 276 | 1114 / 1148 (5) | 16 | -84 | engine:run_turn +16 | base:pay_storage_costs -57, events:apply_penalties -27 |
| 11 | Tejar de Turbaco | resident | mill:tile | 298 | 1237 / 1249 (3) | 0 | -28 | — | events:apply_penalties -18, base:pay_storage_costs -10 |
| 99 | El Contrabandista | resident | Merchant | 106 | 1754 / 1754 (0) | 275 | -453 | engine:_credit_step_inner +275 | engine:_credit_step_inner -204, merchant:pay_workers -152, base:pay_storage_costs -84 |
| 99 | Horno de Ladrillo | resident | mill:masonry | 226 | 1245 / 1266 (4) | 0 | -94 | — | base:pay_storage_costs -67, events:apply_penalties -27 |
| 99 | Tejar de Turbaco | resident | mill:tile | 237 | 1595 / 1725 (19) | 0 | -72 | — | base:pay_storage_costs -45, events:apply_penalties -27 |
| 99 | Calera de la Bahía | resident | mill:stone | 296 | 1178 / 1225 (3) | 0 | -60 | — | base:pay_storage_costs -60 |
| 123 | Tejar de Turbaco | resident | mill:tile | 222 | 1451 / 1451 (0) | 0 | -50 | — | events:apply_penalties -27, base:pay_storage_costs -23 |
| 123 | Calera de la Bahía | resident | mill:stone | 253 | 1267 / 1386 (25) | 0 | -90 | — | base:pay_storage_costs -63, events:apply_penalties -27 |
| 123 | Horno de Ladrillo | resident | mill:masonry | 288 | 1588 / 1588 (0) | 0 | -89 | — | base:pay_storage_costs -48, events:apply_penalties -40 |

## All 22 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| base:pay_storage_costs | 0.0 | -52.4 | -52.4 |
| engine:_credit_step_inner | 12.5 | -9.3 | 3.2 |
| events:apply_penalties | 0.0 | -17.6 | -17.6 |
| merchant:pay_workers | 0.0 | -6.9 | -6.9 |
| engine:run_turn | 1.0 | 0.0 | 1.0 |

**By kind:** resident 22

**Mean failures a seed:** 3.67; bankrupt at the end 3.67
