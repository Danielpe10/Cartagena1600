`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 4 | 0 | 4 |
| 42 | 48 | 3 | 0 | 3 |
| 7 | 48 | 4 | 0 | 4 |
| 11 | 48 | 4 | 0 | 4 |
| 99 | 48 | 4 | 0 | 4 |
| 123 | 48 | 4 | 0 | 4 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | Tejar de Turbaco | resident | mill:tile | 222 | 1082 / 1398 (22) | 0 | -33 | — | base:pay_storage_costs -33 |
| 1700 | Calera de la Bahía | resident | mill:stone | 273 | 1076 / 1124 (3) | 0 | -73 | — | base:pay_storage_costs -59, events:apply_penalties -14 |
| 1700 | Horno de Ladrillo | resident | mill:masonry | 277 | 1395 / 1427 (4) | 0 | -97 | — | base:pay_storage_costs -52, events:apply_penalties -45 |
| 1700 | Aserradero del Río | resident | mill:timber | 284 | 1468 / 1468 (0) | 0 | -77 | — | base:pay_storage_costs -50, events:apply_penalties -27 |
| 42 | Tejar de Turbaco | resident | mill:tile | 255 | 1531 / 1531 (0) | 0 | -47 | — | base:pay_storage_costs -34, events:apply_penalties -14 |
| 42 | Calera de la Bahía | resident | mill:stone | 261 | 1300 / 1411 (28) | 0 | -101 | — | base:pay_storage_costs -74, events:apply_penalties -27 |
| 42 | Horno de Ladrillo | resident | mill:masonry | 280 | 1040 / 1058 (1) | 0 | -40 | — | base:pay_storage_costs -27, events:apply_penalties -14 |
| 7 | Tejar de Turbaco | resident | mill:tile | 232 | 1347 / 1357 (1) | 0 | -68 | — | base:pay_storage_costs -41, events:apply_penalties -27 |
| 7 | Horno de Ladrillo | resident | mill:masonry | 245 | 1398 / 1430 (4) | 0 | -88 | — | base:pay_storage_costs -48, events:apply_penalties -40 |
| 7 | Aserradero del Río | resident | mill:timber | 256 | 1056 / 1159 (18) | 0 | -55 | — | base:pay_storage_costs -41, events:apply_penalties -14 |
| 7 | Calera de la Bahía | resident | mill:stone | 267 | 1186 / 1233 (3) | 0 | -47 | — | base:pay_storage_costs -47 |
| 11 | Horno de Ladrillo | resident | mill:masonry | 235 | 1114 / 1148 (5) | 0 | -94 | — | base:pay_storage_costs -53, events:apply_penalties -40 |
| 11 | Tejar de Turbaco | resident | mill:tile | 236 | 1237 / 1249 (3) | 0 | -85 | — | base:pay_storage_costs -45, events:apply_penalties -40 |
| 11 | Calera de la Bahía | resident | mill:stone | 241 | 1230 / 1358 (16) | 0 | -123 | — | events:apply_penalties -68, base:pay_storage_costs -55 |
| 11 | Aserradero del Río | resident | mill:timber | 251 | 1107 / 1300 (19) | 0 | -134 | — | events:apply_penalties -90, base:pay_storage_costs -44 |
| 99 | El Contrabandista | resident | Merchant | 108 | 1754 / 1754 (0) | 275 | -519 | engine:_credit_step_inner +275 | engine:_credit_step_inner -247, merchant:pay_workers -152, base:pay_storage_costs -93 |
| 99 | Horno de Ladrillo | resident | mill:masonry | 232 | 1245 / 1266 (4) | 0 | -90 | — | base:pay_storage_costs -63, events:apply_penalties -27 |
| 99 | Tejar de Turbaco | resident | mill:tile | 262 | 1595 / 1725 (19) | 0 | -42 | — | base:pay_storage_costs -42 |
| 99 | Calera de la Bahía | resident | mill:stone | 263 | 1178 / 1225 (3) | 0 | -55 | — | base:pay_storage_costs -55 |
| 123 | La Casa Flamenca | resident | Merchant | 114 | 1321 / 1321 (0) | 975 | -1218 | engine:_credit_step_inner +550, merchant:_deliver +425 | merchant:pay_workers -496, engine:_credit_step_inner -435, market:clear -212 |
| 123 | Horno de Ladrillo | resident | mill:masonry | 285 | 1588 / 1588 (0) | 0 | -53 | — | base:pay_storage_costs -40, events:apply_penalties -14 |
| 123 | Aserradero del Río | resident | mill:timber | 290 | 1595 / 1644 (8) | 0 | -81 | — | base:pay_storage_costs -81 |
| 123 | Calera de la Bahía | resident | mill:stone | 298 | 1267 / 1327 (23) | 0 | -88 | — | base:pay_storage_costs -70, events:apply_penalties -18 |

## All 23 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 35.9 | -29.7 | 6.2 |
| base:pay_storage_costs | 0.0 | -53.1 | -53.1 |
| merchant:pay_workers | 0.0 | -28.2 | -28.2 |
| events:apply_penalties | 0.0 | -23.7 | -23.7 |
| merchant:_deliver | 18.5 | 0.0 | 18.5 |
| market:clear | 0.0 | -9.2 | -9.2 |

**By kind:** resident 23

**Mean failures a seed:** 3.83; bankrupt at the end 3.83
