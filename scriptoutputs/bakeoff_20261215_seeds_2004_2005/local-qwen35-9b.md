# Agent evaluation — bake-off local-qwen35-9b

Code version `7a0fcd89a7` · provider `local` qwen3.5-9b · seeds 2004,2005 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 21:58

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -14.1% | 42.6 | -44.2% / 16.0% | 2546.4 (2802.6) | 87.5% | 35.3% | PRICE 21, HIRE 19, SAY 10, HOLD 10, OFFER 7, SPY 5, ACCEPT 4, (malformed) 3, STOCK 3, REPAIR 2, DUMP 1, REBUILD 1, REJECT 1, FIRE 1 |
| Compañía de Algodón | -4.1% | 7.0 | -9.1% / 0.8% | 4086.4 (4168.4) | 86.5% | 35.1% | HIRE 37, PRICE 25, OFFER 12, SAY 11, SPY 5, HOLD 5, ACCEPT 4, STOCK 3, DUMP 1, FIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 18, HOLD 13, SAY 7, VETO 4, TAX 3 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | -27 | +7.5 | 67.8 (84.5) / 35.5 (35.0) / 27.8 (49.5) / 98.9 (50.0) | 18.9 (32.2) | guild_turn 10, spied 5, broke_floor 3 |
| Compañía de Algodón | -50 | -20 | +6 | 93.3 (93.3) / 35.5 (84.4) / 1.1 (69.5) / 98.9 (50.0) | 1.1 (67.8) | guild_turn 6, spied 4, broke_floor 3, marriage 1 |

## City and politics

Failed houses 0.0 · workers 350.0 · contentment 60.8 · treasury 271.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.26 orders a decision, same move repeated 3.5 decisions running (most 4), hands half idle 7.5 turns, unsold stock over two turns of sales 2.0 turns, unsold at the end 4.0, final price 20.7; Compañía de Algodón — 2.54 orders a decision, same move repeated 5.0 decisions running (most 6), hands half idle 11.5 turns, unsold stock over two turns of sales 0.5 turns, unsold at the end 0.0, final price 20.5.

Guild in force 6.0 turns per run, 3.0 breaches per run. Runs in which a gremio formed: 2 of 2. Messages: SAY 28, offer_accepted 26, offer_buy 11, offer_failed 4, offer_gremio 5, offer_lapsed 3, offer_marry 23, offer_rejected 8, offer_sell 3.

## Model

Calls 158 · cost 0 USD · typed answers 140 · text fallbacks 0 · repairs 31 · errors 0

Tokens in 1,008,063 (of which cached 165,152) · out 78,265 (of which reasoning, where reported, 0) · per call 6,380 in

Answers cut off at the token limit 0 · refused 0

Decisions 109 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 26.472 s

Budget reached (turn, per seed): -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2004 | Casa Aguirre | 3867.7 (3332.8) | 36/41 | T2 formed clothing, T7 breach clothing, T8 breach clothing, T9 breach clothing |
| 2004 | Compañía de Algodón | 4163.7 (4582.5) | 50/55 | T2 formed clothing, T7 breach clothing, T8 breach clothing, T9 breach clothing |
| 2004 | El Gobernador | - (-) | 23/23 | T2 formed clothing, T7 breach clothing, T8 breach clothing, T9 breach clothing |
| 2005 | Casa Aguirre | 1580.0 (2832.4) | 41/47 | T11 formed clothing, T12 breach clothing, T13 breach clothing, T15 breach clothing |
| 2005 | Compañía de Algodón | 4377.0 (4341.4) | 40/49 | T11 formed clothing, T12 breach clothing, T13 breach clothing, T15 breach clothing |
| 2005 | El Gobernador | - (-) | 22/22 | T11 formed clothing, T12 breach clothing, T13 breach clothing, T15 breach clothing |

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 18 | 2 (HIRE sastrería) | 0 | 1 | 0 | 6.7 |
| Compañía de Algodón | 22 | 2 (HIRE algodonal) | 0 | 1 | 0 | 5.9 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 2.7 |
| **Worst** | | **2** | **0** | **1** | **0** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3798 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 21 | 2 (HIRE sastrería) | 0 | 2 | 0 | 5.7 |
| Compañía de Algodón | 19 | 4 (HIRE sastrería) | 0 | 0 | 0 | 7.4 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **4** | **0** | **2** | **0** | **7.4** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3491 characters (bound 7000)
