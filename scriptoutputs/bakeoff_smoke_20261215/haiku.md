# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 09:45

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 13.0% | - | 13.0% / 13.0% | 975.7 (893.0) | 100.0% | 0.0% | STOCK 2, PRICE 1 |
| Compañía de Algodón | 1.5% | - | 1.5% / 1.5% | 1526.6 (1528.0) | 100.0% | 0.0% | HIRE 2, STOCK 1, PRICE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 3, TAX 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +0 | +0 | 46.7 (40.0) / 50.0 (50.0) / 47.8 (47.8) / 50.0 (50.0) | 46.7 (40.0) | none |
| Compañía de Algodón | +0 | +0 | +0 | 82.2 (82.2) / 50.0 (50.0) / 47.8 (47.8) / 50.0 (50.0) | 47.8 (47.8) | none |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 45.8 · treasury 276.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.5 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 33.5; Compañía de Algodón — 1.33 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 4.0, final price 27.0.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 8 · cost 0.007 USD · typed answers 8 · text fallbacks 0 · repairs 1 · errors 0

Tokens in 61,911 (of which cached 0) · out 2,455 (of which reasoning, where reported, 0) · per call 7,739 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 7 · cost per decision 0.00106 USD · cost per 100 turns (mean per run) 0.1855 USD · slowest p95 latency 2.94 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1267.5 (1121.4) | 3/3 | - |
| 1700 | Compañía de Algodón | 1642.6 (1618.5) | 4/4 | - |
| 1700 | El Gobernador | - (-) | 4/4 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 6.7 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1656 characters (bound 7000)
