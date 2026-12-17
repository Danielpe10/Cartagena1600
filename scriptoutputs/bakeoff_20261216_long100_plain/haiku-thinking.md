# Agent evaluation — bake-off haiku-thinking

Code version `e95d207d86` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón · 2026-12-16 20:37

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 14.8% | - | 14.8% / 14.8% | 16733.2 (13812.7) | 100.0% | 54.3% | PRICE 19, HIRE 11, STAND 10, HOLD 9, VOTE 7, STOCK 4, AYE 3, DUMP 1, FIRE 1, REPAIR 1 |
| Compañía de Algodón | 29.7% | - | 29.7% / 29.7% | 23409.1 (17015.0) | 100.0% | 35.6% | PRICE 27, HIRE 26, STAND 5, STOCK 4, VOTE 4, FIRE 4, REBUILD 2, GIFT 2, REPAIR 1, HOLD 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -92 | -53 | +0 | 95.6 (95.6) / 62.2 (82.2) / 2.2 (93.3) / 48.9 (50.0) | 2.2 (82.2) | regidor_turn 16, vote_cast 15, election_won 4, motion_voted 3 |
| Compañía de Algodón | -9.9 | -13 | +6 | 100.0 (97.8) / 48.9 (56.7) / 0.0 (27.8) / 100.0 (50.0) | 0.0 (27.8) | vote_cast 12, gift_governor 2 |

## City and politics

Failed houses 0.0 · workers 544.0 · contentment 71.9 · treasury 1511.6 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.35 orders a decision, same move repeated 5.0 decisions running (most 5), hands half idle 56.0 turns, unsold stock over two turns of sales 13.0 turns, unsold at the end 0.0, final price 20.4; Compañía de Algodón — 1.65 orders a decision, same move repeated 9.0 decisions running (most 9), hands half idle 14.0 turns, unsold stock over two turns of sales 8.0 turns, unsold at the end 0.0, final price 21.3.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 19, offer_failed 1, offer_marry 22, offer_rejected 2.

## Model

Calls 118 · cost 0.231 USD · typed answers 98 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 1,095,904 (of which cached 0) · out 242,314 (of which reasoning, where reported, 0) · per call 9,287 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 95 · cost per decision 0.002429 USD · cost per 100 turns (mean per run) 0.2308 USD · slowest p95 latency 17.037 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 16888.9 (14713.7) | 74/74 | - |
| 2001 | Compañía de Algodón | 23425.1 (18060.5) | 85/85 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 49 | 0 | 0 | 2 | 0 | 4.7 |
| Compañía de Algodón | 46 | 0 | 0 | 2 | 0 | 3.5 |
| **Worst** | | **0** | **0** | **2** | **0** | **4.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4925 characters (bound 7000)
