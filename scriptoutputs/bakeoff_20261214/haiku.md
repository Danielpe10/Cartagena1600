# Agent evaluation — bake-off haiku

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:25

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 9.6% | 44.5 | -41.1% / 42.4% | 3937.7 (3320.5) | 100.0% | 36.6% | HIRE 19, STOCK 15, HOLD 14, PRICE 7, OFFER 2, SAY 2 |
| Compañía de Algodón | -14.6% | 19.2 | -30.7% / 6.7% | 3380.9 (3995.1) | 100.0% | 38.1% | HOLD 23, HIRE 21, PRICE 4, STOCK 2 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 32, TAX 10, HOLD 10, VETO 3 |

## City and politics

Failed houses 0.0 · workers 317.3 · contentment 69.3 · treasury 292.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.28 orders a decision, same move repeated 4.7 decisions running (most 8), hands half idle 3.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 5.4, final price 22.4; Compañía de Algodón — 1.11 orders a decision, same move repeated 2.0 decisions running (most 3), hands half idle 12.3 turns, unsold stock over two turns of sales 0.3 turns, unsold at the end 4.0, final price 22.8.

Guild in force 2.3 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 3. Messages: SAY 2, offer_accepted 37, offer_failed 1, offer_gremio 2, offer_marry 41, offer_rejected 5.

## Model

Calls 161 · cost 0.142 USD · typed answers 134 · text fallbacks 0 · repairs 4 · errors 0

Tokens in 1,202,117 (of which cached 0) · out 43,555 (of which reasoning, where reported, 0) · per call 7,467 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 130 · cost per decision 0.001092 USD · cost per 100 turns (mean per run) 0.1578 USD · slowest p95 latency 2.927 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 5491.7 (3855.8) | 19/19 | T24 formed clothing |
| 1700 | Compañía de Algodón | 3068.0 (4427.8) | 16/16 | T24 formed clothing |
| 1700 | El Gobernador | - (-) | 20/20 | T24 formed clothing |
| 7 | Casa Aguirre | 1959.8 (3330.1) | 21/21 | - |
| 7 | Compañía de Algodón | 3319.4 (4140.4) | 16/16 | - |
| 7 | El Gobernador | - (-) | 18/18 | - |
| 42 | Casa Aguirre | 5087.9 (3994.7) | 19/19 | - |
| 42 | Compañía de Algodón | 4491.1 (4208.8) | 18/18 | - |
| 42 | El Gobernador | - (-) | 17/17 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 4.0 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 2.7 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 2.3 |
| **Worst** | | **0** | **0** | **0** | **0** | **4.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3782 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 0 | 0 | 3.8 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 0.7 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **0** | **0** | **5.4** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3832 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 2 | 0 | 0.7 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 1.3 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 0.8 |
| **Worst** | | **0** | **0** | **2** | **0** | **1.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3741 characters (bound 7000)
