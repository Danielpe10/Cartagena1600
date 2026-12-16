# Agent evaluation — bake-off haiku-thinking

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-16 10:59

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -10.4% | - | -10.4% / -10.4% | 12008.7 (13812.7) | 100.0% | 52.2% | PRICE 24, HIRE 10, HOLD 9, VOTE 7, STOCK 4, REPAIR 2, STAND 2, DUMP 1 |
| Compañía de Algodón | 4.2% | - | 4.2% / 4.2% | 18501.8 (17015.0) | 100.0% | 52.7% | PRICE 60, HIRE 24, STOCK 5, REPAIR 4, FIRE 3, HOLD 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 22, HOLD 17, VETO 13, TAX 2, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -140 | -58 | +0 | 95.6 (95.6) / 26.7 (82.2) / 2.2 (93.3) / 50.0 (50.0) | 2.2 (82.2) | vote_cast 13 |
| Compañía de Algodón | -12 | -25 | +0 | 97.8 (97.8) / 26.7 (56.7) / 0.0 (27.8) / 50.0 (50.0) | 0.0 (27.8) | none |

## City and politics

Failed houses 0.0 · workers 536.0 · contentment 74.1 · treasury 668.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.26 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 11.0 turns, unsold stock over two turns of sales 21.0 turns, unsold at the end 108.4, final price 15.2; Compañía de Algodón — 1.7 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 69.0 turns, unsold stock over two turns of sales 8.0 turns, unsold at the end 26.0, final price 17.0.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 19, offer_marry 20, offer_rejected 1.

## Model

Calls 182 · cost 0.324 USD · typed answers 152 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 1,485,200 (of which cached 0) · out 350,596 (of which reasoning, where reported, 0) · per call 8,160 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 149 · cost per decision 0.002173 USD · cost per 100 turns (mean per run) 0.3238 USD · slowest p95 latency 15.154 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 13177.3 (14713.7) | 66/66 | - |
| 2001 | Compañía de Algodón | 18813.4 (18060.5) | 97/97 | - |
| 2001 | El Gobernador | - (-) | 55/55 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 47 | 0 | 0 | 1 | 0 | 4.3 |
| Compañía de Algodón | 57 | 0 | 0 | 1 | 2 | 6.5 |
| El Gobernador | 45 | 0 | - | 0 | 0 | 2.0 |
| **Worst** | | **0** | **0** | **1** | **2** | **6.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4879 characters (bound 7000)
