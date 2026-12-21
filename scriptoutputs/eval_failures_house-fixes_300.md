`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 3 | 0 | 3 |
| 42 | 48 | 3 | 0 | 3 |
| 7 | 48 | 5 | 0 | 5 |
| 11 | 48 | 4 | 0 | 4 |
| 99 | 48 | 3 | 0 | 3 |
| 123 | 48 | 4 | 0 | 4 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | Tejar de Turbaco | resident | mill:tile | 222 | 1082 / 1398 (22) | 0 | -33 | — | base:pay_storage_costs -33 |
| 1700 | Horno de Ladrillo | resident | mill:masonry | 253 | 1395 / 1427 (4) | 0 | -72 | — | base:pay_storage_costs -72 |
| 1700 | Calera de la Bahía | resident | mill:stone | 279 | 1076 / 1124 (3) | 0 | -71 | — | base:pay_storage_costs -58, events:apply_penalties -14 |
| 42 | Aserradero del Río | resident | mill:timber | 259 | 1019 / 1046 (3) | 0 | -66 | — | base:pay_storage_costs -39, events:apply_penalties -27 |
| 42 | Calera de la Bahía | resident | mill:stone | 259 | 1300 / 1405 (28) | 0 | -89 | — | base:pay_storage_costs -62, events:apply_penalties -27 |
| 42 | Horno de Ladrillo | resident | mill:masonry | 280 | 1040 / 1058 (1) | 0 | -37 | — | base:pay_storage_costs -23, events:apply_penalties -14 |
| 7 | Tejar de Turbaco | resident | mill:tile | 234 | 1347 / 1357 (1) | 0 | -68 | — | base:pay_storage_costs -41, events:apply_penalties -27 |
| 7 | Horno de Ladrillo | resident | mill:masonry | 245 | 1398 / 1430 (4) | 0 | -88 | — | base:pay_storage_costs -48, events:apply_penalties -40 |
| 7 | Aserradero del Río | resident | mill:timber | 263 | 1056 / 1159 (18) | 0 | -40 | — | base:pay_storage_costs -40 |
| 7 | Calera de la Bahía | resident | mill:stone | 270 | 1186 / 1233 (3) | 0 | -46 | — | base:pay_storage_costs -46 |
| 7 | Madereros del Río | farmer | farm:timber | 292 | 321 / 377 (19) | 0 | -20 | — | base:pay_storage_costs -20 |
| 11 | Horno de Ladrillo | resident | mill:masonry | 235 | 1114 / 1148 (5) | 0 | -94 | — | base:pay_storage_costs -53, events:apply_penalties -40 |
| 11 | Tejar de Turbaco | resident | mill:tile | 236 | 1237 / 1249 (3) | 0 | -85 | — | base:pay_storage_costs -45, events:apply_penalties -40 |
| 11 | Calera de la Bahía | resident | mill:stone | 241 | 1230 / 1358 (16) | 0 | -123 | — | events:apply_penalties -68, base:pay_storage_costs -55 |
| 11 | Aserradero del Río | resident | mill:timber | 251 | 1107 / 1300 (19) | 0 | -134 | — | events:apply_penalties -90, base:pay_storage_costs -44 |
| 99 | Horno de Ladrillo | resident | mill:masonry | 238 | 1245 / 1266 (4) | 0 | -113 | — | base:pay_storage_costs -73, events:apply_penalties -40 |
| 99 | Tejar de Turbaco | resident | mill:tile | 238 | 1595 / 1725 (19) | 0 | -78 | — | events:apply_penalties -40, base:pay_storage_costs -38 |
| 99 | Calera de la Bahía | resident | mill:stone | 242 | 1178 / 1225 (3) | 0 | -86 | — | base:pay_storage_costs -45, events:apply_penalties -40 |
| 123 | La Casa Flamenca | resident | Merchant | 114 | 1321 / 1321 (0) | 975 | -1218 | engine:_credit_step_inner +550, merchant:_deliver +425 | merchant:pay_workers -496, engine:_credit_step_inner -435, market:clear -212 |
| 123 | Horno de Ladrillo | resident | mill:masonry | 285 | 1588 / 1588 (0) | 0 | -53 | — | base:pay_storage_costs -40, events:apply_penalties -14 |
| 123 | Aserradero del Río | resident | mill:timber | 290 | 1595 / 1644 (8) | 0 | -81 | — | base:pay_storage_costs -81 |
| 123 | Calera de la Bahía | resident | mill:stone | 298 | 1267 / 1327 (23) | 0 | -88 | — | base:pay_storage_costs -70, events:apply_penalties -18 |

## All 22 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| base:pay_storage_costs | 0.0 | -49.9 | -49.9 |
| engine:_credit_step_inner | 25.0 | -19.8 | 5.2 |
| events:apply_penalties | 0.0 | -24.5 | -24.5 |
| merchant:pay_workers | 0.0 | -22.6 | -22.6 |
| merchant:_deliver | 19.3 | 0.0 | 19.3 |
| market:clear | 0.0 | -9.6 | -9.6 |

**By kind:** resident 21, farmer 1

**Mean failures a seed:** 3.67; bankrupt at the end 3.67
