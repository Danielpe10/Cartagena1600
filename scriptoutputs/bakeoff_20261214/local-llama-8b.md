# Agent evaluation — bake-off local-llama-8b

Code version `ec5fa82e16` (re-stamped: see code_version_note in the .json) · provider `local` llama-3.1-8b · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 11:44

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 9.9% | 84.5 | -62.9% / 102.6% | 3324.3 (3320.5) | 93.1% | 26.7% | PRICE 68, SAY 61, STOCK 49, OFFER 37, HOLD 30, DUMP 20, SPY 8, HIRE 7, (malformed) 7, STAND 7, GREMIO 4, GIFT 3, VOTE 3, JOIN 1, REBUILD 1, FIRE 1 |
| Compañía de Algodón | -2.8% | 59.0 | -51.7% / 62.7% | 3295.8 (3995.1) | 89.1% | 30.8% | PRICE 126, SAY 52, OFFER 42, HOLD 26, HIRE 23, (malformed) 15, STOCK 14, DUMP 8, SPY 6, STAND 4, JOIN 1, ACCEPT 1, GREMIO 1, PETITION 1, FIRE 1, GIFT 1 |
| El Gobernador | - | - | - / - | - (-) | 93.8% | - | SAY 66, SPEND 51, TAX 45, (malformed) 11, HOLD 7, TARIFF 6, FINE 5, GRANT 3 |

## City and politics

Failed houses 0.0 · workers 292.3 · contentment 65.2 · treasury 395.8 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 4.38 orders a decision, same move repeated 9.7 decisions running (most 13), hands half idle 2.0 turns, unsold stock over two turns of sales 4.7 turns, unsold at the end 23.6, final price 41.3; Compañía de Algodón — 4.24 orders a decision, same move repeated 15.0 decisions running (most 25), hands half idle 11.7 turns, unsold stock over two turns of sales 8.7 turns, unsold at the end 45.7, final price 42.5.

Guild in force 24.7 turns per run, 4.0 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 177, offer_accepted 61, offer_buy 5, offer_failed 2, offer_gremio 44, offer_lapsed 13, offer_loan 3, offer_marry 36, offer_rejected 13, offer_sell 2.

## Model

Calls 312 · cost 0 USD · typed answers 279 · text fallbacks 6 · repairs 96 · errors 0

Tokens in 1,961,274 (of which cached 1,049,196) · out 175,396 (of which reasoning, where reported, 0) · per call 6,286 in

Answers cut off at the token limit 6 · refused 0

Decisions 184 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 29.108 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 3471.1 (3855.8) | 86/96 | T3 formed clothing, T7 joined clothing, T11 floor clothing, T13 floor clothing |
| 1700 | Compañía de Algodón | 7204.9 (4427.8) | 84/91 | T3 formed clothing, T7 joined clothing, T11 floor clothing, T13 floor clothing |
| 1700 | El Gobernador | - (-) | 64/66 | T3 formed clothing, T7 joined clothing, T11 floor clothing, T13 floor clothing |
| 7 | Casa Aguirre | 1234.2 (3330.1) | 92/95 | T4 formed clothing, T7 breach clothing, T8 breach clothing, T8 joined clothing |
| 7 | Compañía de Algodón | 2000.0 (4140.4) | 87/106 | T4 formed clothing, T7 breach clothing, T8 breach clothing, T8 joined clothing |
| 7 | El Gobernador | - (-) | 63/65 | T4 formed clothing, T7 breach clothing, T8 breach clothing, T8 joined clothing |
| 42 | Casa Aguirre | 8094.9 (3994.7) | 105/113 | T2 formed clothing, T3 joined clothing, T4 floor clothing, T5 floor clothing |
| 42 | Compañía de Algodón | 3393.7 (4208.8) | 114/123 | T2 formed clothing, T3 joined clothing, T4 floor clothing, T5 floor clothing |
| 42 | El Gobernador | - (-) | 55/63 | T2 formed clothing, T3 joined clothing, T4 floor clothing, T5 floor clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 21 | 3 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 2 | 0 | 3.3 |
| Compañía de Algodón | 23 | 1 (OFFER Taller Moreau: BUY raw_cotton a la pieza) | 0 | 5 | 0 | 1.7 |
| El Gobernador | 14 | 1 () | - | 0 | 0 | 2.1 |
| **Worst** | | **3** | **0** | **5** | **0** | **3.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3427 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 1 (HIRE sastrería) | 0 | 1 | 0 | 2.5 |
| Compañía de Algodón | 23 | 3 (HIRE algodonal) | 0 | 5 | 0 | 1.7 |
| El Gobernador | 14 | 1 (TAX bread) | - | 0 | 0 | 3.6 |
| **Worst** | | **3** | **0** | **5** | **0** | **3.6** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3324 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 27 | 2 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 0 | 0 | 1.5 |
| Compañía de Algodón | 28 | 2 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 0 | 0 | 2.1 |
| El Gobernador | 14 | 2 (TAX paper_bundle) | - | 0 | 0 | 2.9 |
| **Worst** | | **2** | **0** | **0** | **0** | **2.9** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3638 characters (bound 7000)
