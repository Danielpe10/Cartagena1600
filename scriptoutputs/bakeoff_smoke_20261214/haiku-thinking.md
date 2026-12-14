# Agent evaluation — bake-off haiku-thinking

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:03

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 17.0% | - | 17.0% / 17.0% | 1068.5 (893.0) | 100.0% | 100.0% | STOCK 2, PRICE 1, STAND 1 |
| Compañía de Algodón | 9.9% | - | 9.9% / 9.9% | 1693.0 (1528.0) | 100.0% | 0.0% | PRICE 2, HIRE 2 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 4, TAX 1, TARIFF 1 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 46.3 · treasury 160.8 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.0 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 33.5; Compañía de Algodón — 2.0 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.8.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 6 · cost 0.01 USD · typed answers 6 · text fallbacks 0 · repairs 0 · errors 0

Tokens in 43,574 (of which cached 0) · out 12,257 (of which reasoning, where reported, 0) · per call 7,262 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 6 · cost per decision 0.001748 USD · cost per 100 turns (mean per run) 0.2622 USD · slowest p95 latency 14.2 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1311.6 (1121.4) | 4/4 | - |
| 1700 | Compañía de Algodón | 1778.4 (1618.5) | 4/4 | - |
| 1700 | El Gobernador | - (-) | 6/6 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 10.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1638 characters (bound 7000)
