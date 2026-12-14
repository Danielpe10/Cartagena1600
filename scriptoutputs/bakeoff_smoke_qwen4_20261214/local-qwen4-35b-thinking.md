# Agent evaluation — bake-off local-qwen4-35b-thinking

Code version `b6bdd9e890` · provider `local` qwen4-35b-a3b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 13:58

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 19.8% | - | 19.8% / 19.8% | 1164.4 (893.0) | 100.0% | 100.0% | OFFER 5, PRICE 3, STOCK 2, STAND 1, HIRE 1, JOIN 1, PROBANZA 1, GIFT 1, SAY 1 |
| Compañía de Algodón | 8.7% | - | 8.7% / 8.7% | 1695.6 (1528.0) | 100.0% | 0.0% | PRICE 3, GREMIO 1, OFFER 1, STOCK 1, HIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | TAX 2, SAY 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of the four.

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +2 | +0 | 57.8 (40.0) / 50.0 (50.0) / 94.4 (47.8) / 50.0 (50.0) | 50.0 (40.0) | guild_turn 2 |
| Compañía de Algodón | +0 | +2 | +0 | 82.2 (82.2) / 50.0 (50.0) / 94.4 (47.8) / 50.0 (50.0) | 50.0 (47.8) | guild_turn 2 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 47.7 · treasury 273.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 4.0 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 36.9; Compañía de Algodón — 2.33 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 35.0.

Guild in force 2.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: offer_accepted 1, offer_buy 3, offer_gremio 2, offer_marry 1, offer_rejected 5.

## Model

Calls 9 · cost 0 USD · typed answers 9 · text fallbacks 0 · repairs 0 · errors 0

Tokens in 51,519 (of which cached 104) · out 28,264 (of which reasoning, where reported, 0) · per call 5,724 in

Answers cut off at the token limit 0 · refused 0

Decisions 9 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 135.588 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1343.9 (1121.4) | 16/16 | T2 formed clothing |
| 1700 | Compañía de Algodón | 1759.0 (1618.5) | 7/7 | T2 formed clothing |
| 1700 | El Gobernador | - (-) | 3/3 | T2 formed clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 0 | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 6.7 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1698 characters (bound 7000)
