# Agent evaluation — bake-off haiku

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:02

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 7.5% | - | 7.5% / 7.5% | 886.7 (893.0) | 100.0% | 0.0% | STOCK 2 |
| Compañía de Algodón | 1.0% | - | 1.0% / 1.0% | 1589.0 (1528.0) | 100.0% | 0.0% | HIRE 2, PRICE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | TAX 2, SPEND 2 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 46.6 · treasury 297.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.0 orders a decision, same move repeated 0.0 decisions running (most 0), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 2.0, final price 24.6; Compañía de Algodón — 1.5 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 22.7.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 8 · cost 0.007 USD · typed answers 8 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 59,638 (of which cached 0) · out 2,520 (of which reasoning, where reported, 0) · per call 7,455 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 6 · cost per decision 0.001203 USD · cost per 100 turns (mean per run) 0.1805 USD · slowest p95 latency 3.388 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1205.0 (1121.4) | 2/2 | - |
| 1700 | Compañía de Algodón | 1635.4 (1618.5) | 3/3 | - |
| 1700 | El Gobernador | - (-) | 4/4 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 10.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 5.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1600 characters (bound 7000)
