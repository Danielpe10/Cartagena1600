# Why houses fail: 300 turns, six seeds, the draw as now and with losses carried forward

2026-12-18 · branch `house-failures` · see `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md` §4.

## The draw as now

`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 6 | 0 | 6 |
| 42 | 48 | 3 | 0 | 3 |
| 7 | 48 | 4 | 0 | 4 |
| 11 | 48 | 4 | 0 | 4 |
| 99 | 48 | 4 | 0 | 4 |
| 123 | 48 | 9 | 0 | 9 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | La Compañía Sevillana | resident | Merchant | 89 | 1052 / 1052 (0) | 398 | -660 | engine:_credit_step_inner +275, merchant:_deliver +123 | merchant:pay_workers -290, engine:_credit_step_inner -243, base:pay_storage_costs -56 |
| 1700 | Minas del Chocó | farmer | farm:gold | 103 | 2251 / 3590 (1) | 550 | -2047 | engine:_credit_step_inner +550 | base:pay_storage_costs -1010, bodega:collect_fees -554, engine:_credit_step_inner -374 |
| 1700 | La Casa Flamenca | resident | Merchant | 153 | 1282 / 1282 (0) | 75 | -247 | engine:_assign_charter_cargo +59, merchant:_deliver +16 | merchant:pay_workers -142, base:pay_storage_costs -63, engine:_credit_step_inner -30 |
| 1700 | Calera de la Bahía | resident | mill:stone | 232 | 1076 / 1124 (3) | 0 | -49 | — | base:pay_storage_costs -49 |
| 1700 | Aserradero del Río | resident | mill:timber | 271 | 1468 / 1468 (0) | 0 | -62 | — | events:apply_penalties -45, base:pay_storage_costs -17 |
| 1700 | Tahona Espinoza | resident | mill:cacao | 282 | 1193 / 1238 (5) | 0 | -66 | — | base:pay_storage_costs -38, events:apply_penalties -27 |
| 42 | Calera de la Bahía | resident | mill:stone | 230 | 1300 / 1345 (2) | 0 | -77 | — | base:pay_storage_costs -50, events:apply_penalties -27 |
| 42 | Horno de Ladrillo | resident | mill:masonry | 238 | 1040 / 1058 (1) | 7 | -42 | engine:run_turn +7 | base:pay_storage_costs -28, events:apply_penalties -14 |
| 42 | Aserradero del Río | resident | mill:timber | 247 | 1019 / 1046 (3) | 0 | -72 | — | events:apply_penalties -40, base:pay_storage_costs -31 |
| 7 | La Casa Flamenca | resident | Merchant | 121 | 1668 / 1668 (0) | 986 | -1305 | merchant:_deliver +496, engine:_credit_step_inner +275, engine:_assign_charter_cargo +192 | merchant:pay_workers -557, engine:_credit_step_inner -397, market:clear -130 |
| 7 | Tejar de Turbaco | resident | mill:tile | 161 | 1347 / 1357 (1) | 0 | -42 | — | base:pay_storage_costs -29, events:apply_penalties -14 |
| 7 | Calera de la Bahía | resident | mill:stone | 205 | 1186 / 1233 (3) | 0 | -88 | — | base:pay_storage_costs -61, events:apply_penalties -27 |
| 7 | Horno de Ladrillo | resident | mill:masonry | 211 | 1398 / 1429 (4) | 8 | -79 | engine:run_turn +8 | base:pay_storage_costs -52, events:apply_penalties -27 |
| 11 | La Casa Flamenca | resident | Merchant | 94 | 1170 / 1170 (0) | 858 | -1190 | engine:_credit_step_inner +550, merchant:_deliver +269, engine:_assign_charter_cargo +38 | merchant:pay_workers -506, engine:_credit_step_inner -398, market:clear -123 |
| 11 | Calera de la Bahía | resident | mill:stone | 206 | 1230 / 1287 (6) | 0 | -62 | — | base:pay_storage_costs -62 |
| 11 | Horno de Ladrillo | resident | mill:masonry | 209 | 1114 / 1148 (5) | 0 | -77 | — | base:pay_storage_costs -63, events:apply_penalties -14 |
| 11 | Aserradero del Río | resident | mill:timber | 228 | 1107 / 1216 (13) | 0 | -54 | — | base:pay_storage_costs -40, events:apply_penalties -14 |
| 99 | Calera de la Bahía | resident | mill:stone | 214 | 1178 / 1225 (3) | 0 | -105 | — | base:pay_storage_costs -64, events:apply_penalties -40 |
| 99 | Tejar de Turbaco | resident | mill:tile | 220 | 1595 / 1620 (7) | 0 | -80 | — | events:apply_penalties -40, base:pay_storage_costs -39 |
| 99 | Horno de Ladrillo | resident | mill:masonry | 237 | 1245 / 1264 (4) | 0 | -39 | — | events:apply_penalties -27, base:pay_storage_costs -12 |
| 99 | Aserradero del Río | resident | mill:timber | 249 | 1431 / 1431 (0) | 0 | -53 | — | base:pay_storage_costs -39, events:apply_penalties -14 |
| 123 | La Compañía Sevillana | resident | Merchant | 80 | 1232 / 1232 (0) | 440 | -672 | engine:_credit_step_inner +275, merchant:_deliver +122, engine:_assign_charter_cargo +43 | merchant:pay_workers -296, engine:_credit_step_inner -263, base:pay_storage_costs -62 |
| 123 | La Casa Flamenca | resident | Merchant | 81 | 1321 / 1321 (0) | 657 | -1064 | engine:_credit_step_inner +275, engine:_assign_charter_cargo +244, merchant:_deliver +139 | merchant:pay_workers -551, engine:_credit_step_inner -348, base:pay_storage_costs -66 |
| 123 | El Contrabandista | resident | Merchant | 146 | 1313 / 1313 (0) | 1016 | -1231 | merchant:_deliver +520, engine:_credit_step_inner +275, engine:_assign_charter_cargo +221 | engine:_credit_step_inner -402, merchant:pay_workers -392, market:clear -189 |
| 123 | El Armador Criollo | resident | Merchant | 165 | 1066 / 1066 (0) | 306 | -487 | engine:_assign_charter_cargo +250, merchant:_deliver +57 | merchant:pay_workers -343, engine:_credit_step_inner -65, engine:_owner_draws -44 |
| 123 | Minas del Chocó | farmer | farm:gold | 192 | 2216 / 3351 (1) | 275 | -502 | engine:_credit_step_inner +275 | base:pay_storage_costs -183, engine:_credit_step_inner -150, base:_deduct -110 |
| 123 | Compañía de Algodón | resident | farm:textiles, mill:textiles, workshop:textiles | 206 | 1087 / 10468 (55) | 3885 | -6815 | market:fill +3120, engine:_credit_step_inner +550, market:_fill_raw_agent_trades +216 | base:pay_storage_costs -3950, base:_deduct -1693, engine:_owner_draws -626 |
| 123 | Calera de la Bahía | resident | mill:stone | 245 | 1267 / 1311 (2) | 0 | -58 | — | base:pay_storage_costs -58 |
| 123 | Aserradero del Río | resident | mill:timber | 269 | 1595 / 1639 (8) | 0 | -54 | — | base:pay_storage_costs -28, events:apply_penalties -27 |
| 123 | Tahona Espinoza | resident | mill:cacao | 276 | 1323 / 1390 (65) | 0 | -102 | — | base:pay_storage_costs -75, events:apply_penalties -27 |

## All 30 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| base:pay_storage_costs | 0.0 | -215.8 | -215.8 |
| engine:_credit_step_inner | 110.0 | -89.0 | 21.0 |
| market:fill | 104.0 | 0.0 | 104.0 |
| merchant:pay_workers | 0.0 | -102.5 | -102.5 |
| base:_deduct | 0.0 | -61.1 | -61.1 |
| merchant:_deliver | 58.1 | 0.0 | 58.1 |
| engine:_owner_draws | 0.0 | -36.2 | -36.2 |
| engine:_assign_charter_cargo | 34.9 | 0.0 | 34.9 |
| bodega:collect_fees | 0.0 | -21.1 | -21.1 |
| events:apply_penalties | 0.0 | -19.5 | -19.5 |
| market:clear | 0.0 | -19.1 | -19.1 |
| market:_fill_raw_buys | 0.0 | -11.3 | -11.3 |
| market:_fill_raw_agent_trades | 7.2 | -2.5 | 4.6 |
| obras:advance | 0.0 | -4.5 | -4.5 |
| agent_actions:_execute_terms | 0.7 | 0.0 | 0.7 |
| engine:run_turn | 0.5 | 0.0 | 0.5 |

**By kind:** resident 28, farmer 2

**Mean failures a seed:** 5.00; bankrupt at the end 5.00

## Losses carried forward (`OWNER_DRAW_CARRIES_LOSSES=True`)

`python tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --set OWNER_DRAW_CARRIES_LOSSES=True --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 4 | 0 | 4 |
| 42 | 48 | 2 | 0 | 2 |
| 7 | 48 | 4 | 0 | 4 |
| 11 | 48 | 4 | 0 | 4 |
| 99 | 48 | 3 | 0 | 3 |
| 123 | 48 | 4 | 0 | 4 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | Calera de la Bahía | resident | mill:stone | 249 | 1076 / 1125 (34) | 0 | -80 | — | base:pay_storage_costs -53, events:apply_penalties -27 |
| 1700 | Horno de Ladrillo | resident | mill:masonry | 254 | 1395 / 1427 (4) | 0 | -86 | — | base:pay_storage_costs -46, events:apply_penalties -40 |
| 1700 | Tejar de Turbaco | resident | mill:tile | 261 | 1082 / 1398 (22) | 0 | -60 | — | events:apply_penalties -40, base:pay_storage_costs -19 |
| 1700 | Aserradero del Río | resident | mill:timber | 292 | 1468 / 1468 (0) | 0 | -17 | — | base:pay_storage_costs -17 |
| 42 | Tejar de Turbaco | resident | mill:tile | 236 | 1531 / 1531 (0) | 0 | -35 | — | base:pay_storage_costs -35 |
| 42 | Horno de Ladrillo | resident | mill:masonry | 244 | 1040 / 1058 (1) | 0 | -43 | — | base:pay_storage_costs -43 |
| 7 | Tejar de Turbaco | resident | mill:tile | 225 | 1347 / 1357 (1) | 0 | -50 | — | base:pay_storage_costs -36, events:apply_penalties -14 |
| 7 | Horno de Ladrillo | resident | mill:masonry | 226 | 1398 / 1430 (4) | 0 | -62 | — | base:pay_storage_costs -49, events:apply_penalties -14 |
| 7 | Calera de la Bahía | resident | mill:stone | 234 | 1186 / 1233 (3) | 0 | -97 | — | base:pay_storage_costs -70, events:apply_penalties -27 |
| 7 | Aserradero del Río | resident | mill:timber | 285 | 1056 / 1158 (18) | 0 | -33 | — | events:apply_penalties -18, base:pay_storage_costs -15 |
| 11 | Horno de Ladrillo | resident | mill:masonry | 176 | 1114 / 1148 (5) | 0 | -50 | — | base:pay_storage_costs -36, events:apply_penalties -14 |
| 11 | Tejar de Turbaco | resident | mill:tile | 205 | 1237 / 1249 (3) | 0 | -47 | — | base:pay_storage_costs -33, events:apply_penalties -14 |
| 11 | Calera de la Bahía | resident | mill:stone | 259 | 1230 / 1496 (34) | 0 | -82 | — | base:pay_storage_costs -68, events:apply_penalties -14 |
| 11 | Aserradero del Río | resident | mill:timber | 273 | 1107 / 1271 (19) | 0 | -59 | — | events:apply_penalties -40, base:pay_storage_costs -18 |
| 99 | Horno de Ladrillo | resident | mill:masonry | 257 | 1245 / 1266 (4) | 0 | -38 | — | base:pay_storage_costs -38 |
| 99 | Calera de la Bahía | resident | mill:stone | 263 | 1178 / 1225 (3) | 0 | -49 | — | base:pay_storage_costs -49 |
| 99 | Tejar de Turbaco | resident | mill:tile | 299 | 1595 / 1724 (19) | 0 | -33 | — | base:pay_storage_costs -33 |
| 123 | Tejar de Turbaco | resident | mill:tile | 212 | 1451 / 1451 (0) | 0 | -60 | — | base:pay_storage_costs -60 |
| 123 | Horno de Ladrillo | resident | mill:masonry | 239 | 1588 / 1588 (0) | 0 | -68 | — | base:pay_storage_costs -55, events:apply_penalties -14 |
| 123 | Calera de la Bahía | resident | mill:stone | 243 | 1267 / 1311 (2) | 0 | -57 | — | base:pay_storage_costs -57 |
| 123 | Aserradero del Río | resident | mill:timber | 263 | 1595 / 1644 (8) | 0 | -64 | — | base:pay_storage_costs -37, events:apply_penalties -27 |

## All 21 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| base:pay_storage_costs | 0.0 | -41.3 | -41.3 |
| events:apply_penalties | 0.0 | -14.4 | -14.4 |

**By kind:** resident 21

**Mean failures a seed:** 3.50; bankrupt at the end 3.50
