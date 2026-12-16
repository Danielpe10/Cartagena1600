# Agent evaluation — bake-off local-qwen4-35b-thinking

Code version `a6d9557149` · provider `local` qwen4-35b-a3b · seeds 1700,7,42 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 21:53

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 25.4% | 23.0 | 8.7% / 51.6% | 1008.1 (762.7) | 100.0% | 33.3% | PRICE 10, STOCK 5, OFFER 4, SAY 4, STAND 3, VOTE 3, HIRE 2, GREMIO 1, ACCEPT 1, SPY 1 |
| Compañía de Algodón | 11.1% | 1.6 | 9.5% / 12.6% | 1870.5 (1666.1) | 100.0% | 33.3% | PRICE 9, HIRE 9, SAY 4, STAND 3, STOCK 2, OFFER 2, VOTE 2 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 12, SAY 5, TAX 3 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +0.7 | +1 | 46.6 (30.4) / 50.0 (50.0) / 74.4 (44.8) / 66.7 (50.0) | 39.6 (30.4) | guild_turn 2, spied 1 |
| Compañía de Algodón | +0 | +0.3 | +0 | 85.9 (82.9) / 50.0 (50.0) / 58.2 (44.8) / 49.6 (50.0) | 46.3 (44.8) | guild_turn 1 |

## City and politics

Failed houses 0.0 · workers 219.0 · contentment 50.4 · treasury 302.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.11 orders a decision, same move repeated 2.3 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.3 turns, unsold at the end 0.0, final price 41.1; Compañía de Algodón — 3.05 orders a decision, same move repeated 3.3 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 36.5.

Guild in force 0.7 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 2 of 3. Messages: SAY 6, offer_accepted 8, offer_buy 4, offer_failed 1, offer_gremio 2, offer_marry 8, offer_rejected 5.

## Model

Calls 30 · cost 0 USD · typed answers 30 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 169,254 (of which cached 9,536) · out 101,004 (of which reasoning, where reported, 0) · per call 5,642 in

Answers cut off at the token limit 0 · refused 0

Decisions 27 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 144.551 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1219.4 (1121.4) | 10/10 | T4 formed clothing |
| 1700 | Compañía de Algodón | 1772.9 (1618.5) | 10/10 | T4 formed clothing |
| 1700 | El Gobernador | - (-) | 8/8 | T4 formed clothing |
| 7 | Casa Aguirre | 1089.9 (941.4) | 10/10 | T3 formed clothing |
| 7 | Compañía de Algodón | 2000.0 (1776.7) | 14/14 | T3 formed clothing |
| 7 | El Gobernador | - (-) | 6/6 | T3 formed clothing |
| 42 | Casa Aguirre | 1382.1 (911.9) | 14/14 | - |
| 42 | Compañía de Algodón | 2048.7 (1841.9) | 7/7 | - |
| 42 | El Gobernador | - (-) | 6/6 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 0 | 0 | 0 | 0 | 7.5 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 6.7 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1706 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 3 | 0 | 0 | 0 | 0 | 10.0 |
| Compañía de Algodón | 4 | 0 | 0 | 0 | 0 | 5.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1698 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 0 | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 3.3 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1639 characters (bound 7000)
