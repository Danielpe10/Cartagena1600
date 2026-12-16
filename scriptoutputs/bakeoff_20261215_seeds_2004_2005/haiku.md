# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2004,2005 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 13:07

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -2.7% | 77.8 | -57.7% / 52.3% | 3033.7 (2802.6) | 100.0% | 46.2% | HOLD 13, HIRE 9, STOCK 8, PRICE 3, ACCEPT 1 |
| Compañía de Algodón | -41.5% | 0.3 | -41.7% / -41.3% | 2397.7 (4168.4) | 100.0% | 57.1% | PRICE 13, HOLD 10, HIRE 7, STOCK 5, VOTE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 22, VETO 12, HOLD 3, TAX 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | -7 | +0 | 64.5 (84.5) / 35.0 (35.0) / 30.6 (49.5) / 50.0 (50.0) | 17.8 (32.2) | marriage 1 |
| Compañía de Algodón | -50 | -17 | +0 | 83.3 (93.3) / 35.0 (84.4) / 0.6 (69.5) / 50.0 (50.0) | 0.6 (67.8) | vote_cast 2 |

## City and politics

Failed houses 0.0 · workers 282.0 · contentment 61.6 · treasury 496.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.14 orders a decision, same move repeated 3.5 decisions running (most 6), hands half idle 5.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 25.0; Compañía de Algodón — 1.2 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 21.5 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 17.3.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 2. Messages: offer_accepted 23, offer_failed 1, offer_marry 24.

## Model

Calls 112 · cost 0.098 USD · typed answers 94 · text fallbacks 0 · repairs 4 · errors 0

Tokens in 828,464 (of which cached 0) · out 30,383 (of which reasoning, where reported, 0) · per call 7,397 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 90 · cost per decision 0.001089 USD · cost per 100 turns (mean per run) 0.1634 USD · slowest p95 latency 2.782 s

Budget reached (turn, per seed): -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2004 | Casa Aguirre | 5076.5 (3332.8) | 19/19 | - |
| 2004 | Compañía de Algodón | 2689.7 (4582.5) | 19/19 | - |
| 2004 | El Gobernador | - (-) | 22/22 | - |
| 2005 | Casa Aguirre | 1197.0 (2832.4) | 15/15 | - |
| 2005 | Compañía de Algodón | 2530.9 (4341.4) | 18/18 | - |
| 2005 | El Gobernador | - (-) | 17/17 | - |

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 2.0 |
| Compañía de Algodón | 15 | 0 | 0 | 1 | 0 | 2.0 |
| El Gobernador | 16 | 0 | - | 0 | 0 | 2.5 |
| **Worst** | | **0** | **0** | **1** | **0** | **2.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3869 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 0.7 |
| Compañía de Algodón | 15 | 0 | 0 | 1 | 0 | 4.7 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 0.7 |
| **Worst** | | **0** | **0** | **1** | **0** | **4.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3727 characters (bound 7000)
