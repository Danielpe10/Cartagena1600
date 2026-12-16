# Agent evaluation — bake-off local-qwen4-35b-thinking

Code version `a6d9557149` · provider `local` qwen4-35b-a3b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 20:16

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 18.4% | - | 18.4% / 18.4% | 1122.6 (893.0) | 100.0% | 0.0% | STOCK 2, PRICE 2, SAY 1, STAND 1 |
| Compañía de Algodón | 8.4% | - | 8.4% / 8.4% | 1676.6 (1528.0) | 100.0% | 0.0% | SAY 2, HIRE 2, PRICE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 4, TAX 2, SAY 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +0 | +0 | 57.8 (40.0) / 50.0 (50.0) / 47.8 (47.8) / 50.0 (50.0) | 47.8 (40.0) | none |
| Compañía de Algodón | +0 | +0 | +0 | 82.2 (82.2) / 50.0 (50.0) / 47.8 (47.8) / 50.0 (50.0) | 47.8 (47.8) | none |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 46.3 · treasury 288.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.0 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 36.9; Compañía de Algodón — 2.5 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.8.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: SAY 5, offer_accepted 1, offer_marry 1.

## Model

Calls 6 · cost 0 USD · typed answers 6 · text fallbacks 0 · repairs 0 · errors 0

Tokens in 31,580 (of which cached 65) · out 12,479 (of which reasoning, where reported, 0) · per call 5,263 in

Answers cut off at the token limit 0 · refused 0

Decisions 6 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 70.993 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1327.3 (1121.4) | 6/6 | - |
| 1700 | Compañía de Algodón | 1754.7 (1618.5) | 5/5 | - |
| 1700 | El Gobernador | - (-) | 8/8 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 10.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1697 characters (bound 7000)
