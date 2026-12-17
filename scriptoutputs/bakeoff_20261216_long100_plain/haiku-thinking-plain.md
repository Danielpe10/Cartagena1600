# Agent evaluation — bake-off haiku-thinking-plain

Code version `e95d207d86` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón · 2026-12-16 21:01

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -5.7% | - | -5.7% / -5.7% | 13553.8 (13812.7) | 100.0% | 57.8% | PRICE 17, HOLD 12, HIRE 10, VOTE 7, STOCK 5, STAND 2 |
| Compañía de Algodón | -18.6% | - | -18.6% / -18.6% | 14682.1 (17015.0) | 100.0% | 49.0% | PRICE 34, HIRE 26, FIRE 5, HOLD 4, STOCK 4, REPAIR 3, VOTE 3, GIFT 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -140 | -57 | +0 | 95.6 (95.6) / 24.4 (82.2) / 2.2 (93.3) / 48.9 (50.0) | 2.2 (82.2) | vote_cast 14 |
| Compañía de Algodón | -11.9 | -18 | +3 | 97.8 (97.8) / 51.1 (56.7) / 0.0 (27.8) / 100.0 (50.0) | 0.0 (27.8) | vote_cast 7, gift_governor 1 |

## City and politics

Failed houses 0.0 · workers 539.0 · contentment 70.8 · treasury 1338.6 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.15 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 2.0 turns, unsold stock over two turns of sales 10.0 turns, unsold at the end 0.0, final price 22.0; Compañía de Algodón — 1.6 orders a decision, same move repeated 5.0 decisions running (most 5), hands half idle 80.0 turns, unsold stock over two turns of sales 7.0 turns, unsold at the end 0.0, final price 18.9.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 18, offer_marry 22, offer_rejected 4.

## Model

Calls 119 · cost 0.231 USD · typed answers 99 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 1,094,410 (of which cached 0) · out 242,413 (of which reasoning, where reported, 0) · per call 9,197 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 96 · cost per decision 0.002403 USD · cost per 100 turns (mean per run) 0.2306 USD · slowest p95 latency 17.918 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 13880.3 (14713.7) | 61/61 | - |
| 2001 | Compañía de Algodón | 14694.4 (18060.5) | 85/85 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 46 | 0 | 0 | 2 | 0 | 3.0 |
| Compañía de Algodón | 50 | 0 | 0 | 0 | 1 | 4.8 |
| **Worst** | | **0** | **0** | **2** | **1** | **4.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4793 characters (bound 7000)
