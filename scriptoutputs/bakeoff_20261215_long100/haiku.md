# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-16 10:28

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 10.3% | - | 10.3% / 10.3% | 15912.8 (13812.7) | 100.0% | 58.3% | HOLD 33, HIRE 10, STOCK 9, PRICE 6, OFFER 1 |
| Compañía de Algodón | -67.6% | - | -67.6% / -67.6% | 5767.8 (17015.0) | 100.0% | 68.0% | HOLD 17, PRICE 15, HIRE 14, STOCK 8, FIRE 4, ACCEPT 1, SAY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | HOLD 22, SPEND 13, TAX 10, VETO 4 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -140 | -23 | +0 | 97.8 (95.6) / 26.7 (82.2) / 81.1 (93.3) / 50.0 (50.0) | 26.7 (82.2) | guild_turn 48 |
| Compañía de Algodón | -12 | +23 | +0 | 82.2 (97.8) / 26.7 (56.7) / 81.1 (27.8) / 50.0 (50.0) | 26.7 (27.8) | guild_turn 48 |

## City and politics

Failed houses 0.0 · workers 487.0 · contentment 78.8 · treasury 974.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.16 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 16.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 20.0; Compañía de Algodón — 1.15 orders a decision, same move repeated 5.0 decisions running (most 5), hands half idle 79.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 12.0.

Guild in force 48.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 1, offer_accepted 20, offer_gremio 1, offer_marry 21, offer_rejected 2.

## Model

Calls 177 · cost 0.166 USD · typed answers 147 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 1,435,980 (of which cached 0) · out 45,442 (of which reasoning, where reported, 0) · per call 8,113 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 142 · cost per decision 0.001171 USD · cost per 100 turns (mean per run) 0.1663 USD · slowest p95 latency 2.609 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 16235.3 (14713.7) | 59/59 | T52 formed clothing |
| 2001 | Compañía de Algodón | 5858.3 (18060.5) | 60/60 | T52 formed clothing |
| 2001 | El Gobernador | - (-) | 49/49 | T52 formed clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 51 | 0 | 0 | 0 | 0 | 1.6 |
| Compañía de Algodón | 52 | 0 | 0 | 4 | 0 | 1.3 |
| El Gobernador | 39 | 0 | - | 0 | 0 | 0.3 |
| **Worst** | | **0** | **0** | **4** | **0** | **1.6** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4740 characters (bound 7000)
