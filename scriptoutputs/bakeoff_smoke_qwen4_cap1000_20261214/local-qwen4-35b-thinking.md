# Agent evaluation — bake-off local-qwen4-35b-thinking

Code version `a6d9557149` · provider `local` qwen4-35b-a3b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 20:26

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 12.5% | - | 12.5% / 12.5% | 1026.3 (893.0) | 100.0% | 0.0% | SAY 5, PRICE 3, STOCK 2, GREMIO 1, STAND 1, OFFER 1, GIFT 1 |
| Compañía de Algodón | 8.9% | - | 8.9% / 8.9% | 1728.0 (1528.0) | 100.0% | 100.0% | SAY 6, PRICE 3, STOCK 3, OFFER 2, HIRE 1, JOIN 1, STAND 1, VOTE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 3, TAX 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +6 | +1 | +0 | 48.9 (40.0) / 100.0 (50.0) / 94.4 (47.8) / 50.0 (50.0) | 48.9 (40.0) | guild_turn 1 |
| Compañía de Algodón | +0 | +1 | +0 | 82.2 (82.2) / 48.9 (50.0) / 94.4 (47.8) / 50.0 (50.0) | 48.9 (47.8) | guild_turn 1 |

## City and politics

Failed houses 0.0 · workers 218.0 · contentment 46.3 · treasury 166.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 4.67 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 36.9; Compañía de Algodón — 4.5 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 35.0.

Guild in force 1.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 8, offer_accepted 1, offer_gremio 2, offer_marry 1, offer_rejected 1.

## Model

Calls 11 · cost 0 USD · typed answers 11 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 66,787 (of which cached 9,912) · out 17,485 (of which reasoning, where reported, 0) · per call 6,072 in

Answers cut off at the token limit 0 · refused 0

Decisions 9 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 66.554 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1261.1 (1121.4) | 14/14 | T3 formed clothing |
| 1700 | Compañía de Algodón | 1762.4 (1618.5) | 18/18 | T3 formed clothing |
| 1700 | El Gobernador | - (-) | 4/4 | T3 formed clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 3 | 0 | 0 | 0 | 0 | 6.7 |
| Compañía de Algodón | 4 | 0 | 0 | 0 | 0 | 2.5 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1685 characters (bound 7000)
