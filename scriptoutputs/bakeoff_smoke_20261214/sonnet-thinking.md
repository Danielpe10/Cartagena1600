# Agent evaluation — bake-off sonnet-thinking

Code version `ec5fa82e16` · provider `anthropic` claude-sonnet-5-5 · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:06

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 15.9% | - | 15.9% / 15.9% | 1008.3 (893.0) | 100.0% | 0.0% | STOCK 1, PRICE 1, STAND 1 |
| Compañía de Algodón | 8.8% | - | 8.8% / 8.8% | 1714.6 (1528.0) | 100.0% | 0.0% | PRICE 2, HIRE 1, STOCK 1, HOLD 1, VOTE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | HOLD 1, SPEND 1 |

## City and politics

Failed houses 0.0 · workers 218.0 · contentment 45.9 · treasury 286.6 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.5 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 34.3; Compañía de Algodón — 2.0 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.8.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 7 · cost 0.131 USD · typed answers 6 · text fallbacks 1 · repairs 0 · errors 0

Tokens in 53,191 (of which cached 0) · out 2,415 (of which reasoning, where reported, 0) · per call 7,599 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 6 · cost per decision 0.021755 USD · cost per 100 turns (mean per run) 3.2633 USD · slowest p95 latency 4.616 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1299.8 (1121.4) | 3/3 | - |
| 1700 | Compañía de Algodón | 1761.3 (1618.5) | 5/5 | - |
| 1700 | El Gobernador | - (-) | 2/2 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 10.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1632 characters (bound 7000)
