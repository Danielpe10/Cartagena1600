# Why houses fail: the failure probe, 18 seeds, the same rains

2026-12-18 · branch `house-failures` (main `aac6ffc` with the probe; the run itself is main's) · see `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md`.

`python tools/failure_probe.py --seeds 1700,42,7,11,99,123,3,5,8,13,21,34,55,89,144,233,377,610 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain --window 20`

| Seed | Houses | Failures | Recoveries | Bankrupt at the end |
|---|---|---|---|---|
| 1700 | 48 | 3 | 0 | 3 |
| 42 | 48 | 0 | 0 | 0 |
| 7 | 48 | 2 | 0 | 2 |
| 11 | 48 | 1 | 0 | 1 |
| 99 | 48 | 0 | 0 | 0 |
| 123 | 48 | 5 | 0 | 5 |
| 3 | 48 | 2 | 0 | 2 |
| 5 | 48 | 2 | 0 | 2 |
| 8 | 48 | 4 | 0 | 4 |
| 13 | 48 | 3 | 0 | 3 |
| 21 | 48 | 3 | 0 | 3 |
| 34 | 48 | 4 | 0 | 4 |
| 55 | 48 | 5 | 0 | 5 |
| 89 | 48 | 1 | 0 | 1 |
| 144 | 48 | 0 | 0 | 0 |
| 233 | 48 | 1 | 0 | 1 |
| 377 | 48 | 1 | 0 | 1 |
| 610 | 48 | 3 | 0 | 3 |

## Each failure (money in and out over the 20 turns before it, by function)

| Seed | House | Kind | Buildings | Failed | Gold: start / peak (turn) | In | Out | Biggest in | Biggest out |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | La Compañía Sevillana | resident | Merchant | 89 | 1052 / 1052 (0) | 398 | -660 | engine:_credit_step_inner +275, merchant:_deliver +123 | merchant:pay_workers -290, engine:_credit_step_inner -243, base:pay_storage_costs -56 |
| 1700 | Minas del Chocó | farmer | farm:gold | 103 | 2251 / 3590 (1) | 550 | -2047 | engine:_credit_step_inner +550 | base:pay_storage_costs -1010, bodega:collect_fees -554, engine:_credit_step_inner -374 |
| 1700 | La Casa Flamenca | resident | Merchant | 153 | 1282 / 1282 (0) | 75 | -247 | engine:_assign_charter_cargo +59, merchant:_deliver +16 | merchant:pay_workers -142, base:pay_storage_costs -63, engine:_credit_step_inner -30 |
| 7 | La Casa Flamenca | resident | Merchant | 121 | 1668 / 1668 (0) | 986 | -1305 | merchant:_deliver +496, engine:_credit_step_inner +275, engine:_assign_charter_cargo +192 | merchant:pay_workers -557, engine:_credit_step_inner -397, market:clear -130 |
| 7 | Tejar de Turbaco | resident | mill:tile | 161 | 1347 / 1357 (1) | 0 | -42 | — | base:pay_storage_costs -29, events:apply_penalties -14 |
| 11 | La Casa Flamenca | resident | Merchant | 94 | 1170 / 1170 (0) | 858 | -1190 | engine:_credit_step_inner +550, merchant:_deliver +269, engine:_assign_charter_cargo +38 | merchant:pay_workers -506, engine:_credit_step_inner -398, market:clear -123 |
| 123 | La Compañía Sevillana | resident | Merchant | 80 | 1232 / 1232 (0) | 440 | -672 | engine:_credit_step_inner +275, merchant:_deliver +122, engine:_assign_charter_cargo +43 | merchant:pay_workers -296, engine:_credit_step_inner -263, base:pay_storage_costs -62 |
| 123 | La Casa Flamenca | resident | Merchant | 81 | 1321 / 1321 (0) | 657 | -1064 | engine:_credit_step_inner +275, engine:_assign_charter_cargo +244, merchant:_deliver +139 | merchant:pay_workers -551, engine:_credit_step_inner -348, base:pay_storage_costs -66 |
| 123 | El Contrabandista | resident | Merchant | 146 | 1313 / 1313 (0) | 1016 | -1231 | merchant:_deliver +520, engine:_credit_step_inner +275, engine:_assign_charter_cargo +221 | engine:_credit_step_inner -402, merchant:pay_workers -392, market:clear -189 |
| 123 | El Armador Criollo | resident | Merchant | 165 | 1066 / 1066 (0) | 306 | -487 | engine:_assign_charter_cargo +250, merchant:_deliver +57 | merchant:pay_workers -343, engine:_credit_step_inner -65, engine:_owner_draws -44 |
| 123 | Minas del Chocó | farmer | farm:gold | 192 | 2216 / 3351 (1) | 275 | -502 | engine:_credit_step_inner +275 | base:pay_storage_costs -183, engine:_credit_step_inner -150, base:_deduct -110 |
| 3 | La Casa Flamenca | resident | Merchant | 100 | 1220 / 1220 (0) | 868 | -1295 | engine:_assign_charter_cargo +456, engine:_credit_step_inner +275, merchant:_deliver +138 | merchant:pay_workers -616, engine:_credit_step_inner -481, market:clear -67 |
| 3 | La Compañía Sevillana | resident | Merchant | 152 | 1303 / 1303 (0) | 483 | -746 | engine:_credit_step_inner +275, merchant:_deliver +208 | merchant:pay_workers -310, engine:_credit_step_inner -251, market:clear -83 |
| 5 | La Casa Flamenca | resident | Merchant | 177 | 2131 / 2131 (0) | 1026 | -1213 | engine:_credit_step_inner +550, engine:_assign_charter_cargo +296, merchant:_deliver +180 | merchant:pay_workers -571, engine:_credit_step_inner -367, market:clear -99 |
| 5 | Calera de la Bahía | resident | mill:stone | 197 | 1065 / 1065 (0) | 0 | -62 | — | base:pay_storage_costs -62 |
| 8 | El Armador Criollo | resident | Merchant | 81 | 1000 / 1000 (0) | 317 | -516 | engine:_credit_step_inner +275, merchant:_deliver +42 | merchant:pay_workers -277, engine:_credit_step_inner -151, base:pay_storage_costs -63 |
| 8 | La Compañía Sevillana | resident | Merchant | 142 | 1743 / 1743 (0) | 217 | -654 | merchant:_deliver +175, engine:_assign_charter_cargo +42 | merchant:pay_workers -296, engine:_credit_step_inner -194, market:clear -100 |
| 8 | El Contrabandista | resident | Merchant | 159 | 2432 / 2432 (0) | 1131 | -1543 | merchant:_deliver +552, engine:_assign_charter_cargo +304, engine:_credit_step_inner +275 | merchant:pay_workers -590, engine:_credit_step_inner -456, market:clear -251 |
| 8 | Tejar de Turbaco | resident | mill:tile | 172 | 1015 / 1015 (0) | 0 | -26 | — | base:pay_storage_costs -26 |
| 13 | La Casa Flamenca | resident | Merchant | 144 | 2050 / 2050 (0) | 826 | -1092 | engine:_assign_charter_cargo +318, engine:_credit_step_inner +275, merchant:_deliver +233 | engine:_credit_step_inner -502, merchant:pay_workers -382, engine:_owner_draws -101 |
| 13 | Tejar de Turbaco | resident | mill:tile | 184 | 1109 / 1109 (0) | 0 | -58 | — | events:apply_penalties -32, base:pay_storage_costs -27 |
| 13 | Calera de la Bahía | resident | mill:stone | 186 | 1342 / 1389 (3) | 0 | -92 | — | base:pay_storage_costs -78, events:apply_penalties -14 |
| 21 | El Armador Criollo | resident | Merchant | 116 | 1045 / 1045 (0) | 305 | -734 | engine:_assign_charter_cargo +186, merchant:_deliver +119 | merchant:pay_workers -334, engine:_credit_step_inner -226, market:clear -71 |
| 21 | La Casa Flamenca | resident | Merchant | 179 | 1445 / 1445 (0) | 814 | -1061 | merchant:_deliver +282, engine:_credit_step_inner +275, engine:_assign_charter_cargo +258 | merchant:pay_workers -555, engine:_credit_step_inner -362, engine:_owner_draws -77 |
| 21 | Horno de Ladrillo | resident | mill:masonry | 193 | 1102 / 1102 (0) | 0 | -36 | — | base:pay_storage_costs -22, events:apply_penalties -14 |
| 34 | La Casa Flamenca | resident | Merchant | 100 | 1709 / 1709 (0) | 964 | -1166 | engine:_credit_step_inner +550, merchant:_deliver +321, engine:_assign_charter_cargo +93 | merchant:pay_workers -513, engine:_credit_step_inner -384, market:clear -110 |
| 34 | Tejar de Turbaco | resident | mill:tile | 136 | 1112 / 1124 (3) | 0 | -46 | — | base:pay_storage_costs -33, events:apply_penalties -14 |
| 34 | Casa de los Genoveses | resident | Merchant | 146 | 1817 / 1817 (0) | 35 | -206 | merchant:_deliver +35 | merchant:pay_workers -136, events:apply_penalties -27, base:pay_storage_costs -24 |
| 34 | Tahona Espinoza | resident | mill:cacao | 195 | 1070 / 1070 (0) | 0 | -117 | — | base:pay_storage_costs -103, events:apply_penalties -14 |
| 55 | La Casa Flamenca | resident | Merchant | 96 | 1174 / 1174 (0) | 608 | -818 | engine:_credit_step_inner +275, merchant:_deliver +219, engine:_assign_charter_cargo +114 | merchant:pay_workers -325, engine:_credit_step_inner -274, market:clear -104 |
| 55 | La Compañía Sevillana | resident | Merchant | 136 | 1622 / 1622 (0) | 491 | -721 | engine:_credit_step_inner +275, engine:_assign_charter_cargo +151, merchant:_deliver +66 | merchant:pay_workers -330, engine:_credit_step_inner -269, events:apply_penalties -45 |
| 55 | Minas del Chocó | farmer | farm:gold | 150 | 2893 / 6553 (60) | 290 | -479 | engine:_credit_step_inner +275, agent_actions:_execute_terms +15 | engine:_credit_step_inner -207, base:pay_storage_costs -205, base:_deduct -30 |
| 55 | Aserradero del Río | resident | mill:timber | 178 | 1381 / 1471 (20) | 0 | -74 | — | events:apply_penalties -45, base:pay_storage_costs -29 |
| 55 | Tejar de Turbaco | resident | mill:tile | 178 | 1212 / 1222 (1) | 0 | -59 | — | base:pay_storage_costs -32, events:apply_penalties -27 |
| 89 | Aserradero del Río | resident | mill:timber | 196 | 1028 / 1028 (0) | 0 | -95 | — | base:pay_storage_costs -68, events:apply_penalties -27 |
| 233 | El Armador Criollo | resident | Merchant | 121 | 1541 / 1541 (0) | 376 | -640 | engine:_credit_step_inner +275, engine:_assign_charter_cargo +70, merchant:_deliver +31 | merchant:pay_workers -294, engine:_credit_step_inner -260, base:pay_storage_costs -70 |
| 377 | La Casa Flamenca | resident | Merchant | 103 | 2238 / 2238 (0) | 708 | -963 | engine:_credit_step_inner +275, merchant:_deliver +219, engine:_assign_charter_cargo +214 | engine:_credit_step_inner -379, merchant:pay_workers -346, base:pay_storage_costs -116 |
| 610 | El Contrabandista | resident | Merchant | 108 | 1419 / 1419 (0) | 1121 | -1260 | engine:_credit_step_inner +550, merchant:_deliver +441, engine:_assign_charter_cargo +130 | merchant:pay_workers -551, engine:_credit_step_inner -287, market:clear -210 |
| 610 | Calera de la Bahía | resident | mill:stone | 186 | 1494 / 1494 (0) | 46 | -157 | censos:_sell +46 | base:pay_storage_costs -130, events:apply_penalties -27 |
| 610 | La Compañía Sevillana | resident | Merchant | 197 | 1428 / 1428 (0) | 71 | -248 | merchant:_deliver +45, engine:_assign_charter_cargo +25, agent_actions:_execute_terms +1 | merchant:pay_workers -132, events:apply_penalties -54, base:pay_storage_costs -52 |

## All 40 failures together: money by function over the window, a failure's mean

| Function | In | Out | Net |
|---|---|---|---|
| engine:_credit_step_inner | 185.6 | -193.3 | -7.7 |
| merchant:pay_workers | 0.0 | -240.8 | -240.8 |
| merchant:_deliver | 126.2 | 0.0 | 126.2 |
| engine:_assign_charter_cargo | 92.6 | 0.0 | 92.6 |
| base:pay_storage_costs | 0.0 | -92.4 | -92.4 |
| market:clear | 0.0 | -42.3 | -42.3 |
| engine:_owner_draws | 0.0 | -33.5 | -33.5 |
| events:apply_penalties | 0.0 | -17.3 | -17.3 |
| bodega:collect_fees | 0.0 | -15.0 | -15.0 |
| base:_deduct | 0.0 | -4.2 | -4.2 |
| censos:_sell | 1.2 | 0.0 | 1.2 |
| agent_actions:_execute_terms | 0.9 | 0.0 | 0.9 |
| market:_fill_raw_agent_trades | 0.0 | -0.9 | -0.9 |
| obras:advance | 0.0 | -0.6 | -0.6 |
| market:_fill_raw_buys | 0.0 | -0.2 | -0.2 |

**By kind:** resident 37, farmer 3

**Mean failures a seed:** 2.22; bankrupt at the end 2.22
