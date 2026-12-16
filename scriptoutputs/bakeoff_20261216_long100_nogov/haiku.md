# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón · 2026-12-16 18:14

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -51.1% | - | -51.1% / -51.1% | 7042.8 (13812.7) | 100.0% | 48.9% | HOLD 35, HIRE 10, STOCK 4, PRICE 1, ACCEPT 1 |
| Compañía de Algodón | -82.8% | - | -82.8% / -82.8% | 2822.8 (17015.0) | 100.0% | 43.1% | PRICE 20, STOCK 18, HOLD 18, HIRE 4 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -140 | -51 | +0 | 91.1 (95.6) / 26.7 (82.2) / 4.4 (93.3) / 50.0 (50.0) | 4.4 (82.2) | marriage 1 |
| Compañía de Algodón | -12 | -25 | +0 | 62.2 (97.8) / 26.7 (56.7) / 1.1 (27.8) / 50.0 (50.0) | 1.1 (27.8) | none |

## City and politics

Failed houses 1.0 · workers 443.0 · contentment 68.4 · treasury 1335.8 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.02 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 75.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 22.2; Compañía de Algodón — 1.15 orders a decision, same move repeated 3.0 decisions running (most 3), hands half idle 81.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 13.1.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 17, offer_marry 19, offer_rejected 2.

## Model

Calls 124 · cost 0.129 USD · typed answers 104 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 1,125,555 (of which cached 0) · out 33,537 (of which reasoning, where reported, 0) · per call 9,077 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 102 · cost per decision 0.001268 USD · cost per 100 turns (mean per run) 0.1293 USD · slowest p95 latency 4.441 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 7196.4 (14713.7) | 51/51 | - |
| 2001 | Compañía de Algodón | 3106.9 (18060.5) | 60/60 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 50 | 0 | 0 | 0 | 0 | 0.4 |
| Compañía de Algodón | 52 | 0 | 0 | 4 | 0 | 2.5 |
| **Worst** | | **0** | **0** | **4** | **0** | **2.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4565 characters (bound 7000)
