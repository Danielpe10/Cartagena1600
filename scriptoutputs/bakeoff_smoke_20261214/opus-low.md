# Agent evaluation — bake-off opus-low

Code version `ec5fa82e16` · provider `anthropic` claude-opus-5-5 · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:06

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 10.9% | - | 10.9% / 10.9% | 962.2 (893.0) | 100.0% | 0.0% | STOCK 1, STAND 1, PRICE 1, VOTE 1 |
| Compañía de Algodón | 10.1% | - | 10.1% / 10.1% | 1713.5 (1528.0) | 100.0% | 0.0% | HIRE 3, PRICE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 3, TARIFF 1 |

## City and politics

Failed houses 0.0 · workers 225.0 · contentment 46.7 · treasury 245.1 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.0 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 26.0; Compañía de Algodón — 2.0 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 33.6.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 6 · cost 0.259 USD · typed answers 6 · text fallbacks 0 · repairs 0 · errors 0

Tokens in 43,621 (of which cached 0) · out 4,227 (of which reasoning, where reported, 0) · per call 7,270 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 6 · cost per decision 0.04317 USD · cost per 100 turns (mean per run) 6.4755 USD · slowest p95 latency 8.628 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1244.0 (1121.4) | 4/4 | - |
| 1700 | Compañía de Algodón | 1782.5 (1618.5) | 4/4 | - |
| 1700 | El Gobernador | - (-) | 4/4 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1660 characters (bound 7000)
