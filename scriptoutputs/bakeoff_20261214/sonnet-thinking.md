# Agent evaluation — bake-off sonnet-thinking

Code version `ec5fa82e16` · provider `anthropic` claude-sonnet-5-5 · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 11:01

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 47.0% | 44.1 | -3.9% / 72.5% | 5260.7 (3320.5) | 100.0% | 31.7% | HIRE 16, PRICE 14, HOLD 13, STOCK 11, VOTE 6, STAND 2, FIRE 1 |
| Compañía de Algodón | 30.3% | 12.8 | 21.0% / 44.9% | 5257.9 (3995.1) | 98.5% | 41.5% | HIRE 24, PRICE 17, HOLD 17, STOCK 7, STAND 7, VOTE 4 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 36, HOLD 19, VETO 3, TAX 2 |

## City and politics

Failed houses 0.0 · workers 310.7 · contentment 68.0 · treasury 392.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.23 orders a decision, same move repeated 3.0 decisions running (most 4), hands half idle 7.3 turns, unsold stock over two turns of sales 5.3 turns, unsold at the end 7.1, final price 23.3; Compañía de Algodón — 1.38 orders a decision, same move repeated 4.0 decisions running (most 6), hands half idle 6.0 turns, unsold stock over two turns of sales 2.3 turns, unsold at the end 19.9, final price 24.1.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 3. Messages: offer_accepted 29, offer_failed 4, offer_marry 39, offer_rejected 6.

## Model

Calls 173 · cost 3.148 USD · typed answers 126 · text fallbacks 20 · repairs 1 · errors 0

Tokens in 1,324,287 (of which cached 0) · out 49,915 (of which reasoning, where reported, 0) · per call 7,655 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 126 · cost per decision 0.024982 USD · cost per 100 turns (mean per run) 3.4975 USD · slowest p95 latency 4.634 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 6643.0 (3855.8) | 23/23 | - |
| 1700 | Compañía de Algodón | 5357.5 (4427.8) | 21/21 | - |
| 1700 | El Gobernador | - (-) | 17/17 | - |
| 7 | Casa Aguirre | 3199.0 (3330.1) | 18/18 | - |
| 7 | Compañía de Algodón | 5997.7 (4140.4) | 30/31 | - |
| 7 | El Gobernador | - (-) | 21/21 | - |
| 42 | Casa Aguirre | 6891.3 (3994.7) | 17/17 | - |
| 42 | Compañía de Algodón | 5265.4 (4208.8) | 15/15 | - |
| 42 | El Gobernador | - (-) | 20/20 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 1 | 0 | 5.0 |
| Compañía de Algodón | 14 | 0 | 0 | 1 | 0 | 5.7 |
| El Gobernador | 11 | 0 | - | 0 | 0 | 6.4 |
| **Worst** | | **0** | **0** | **1** | **0** | **6.4** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3471 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 6.0 |
| Compañía de Algodón | 17 | 1 (HIRE telar) | 0 | 1 | 0 | 7.1 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 6.2 |
| **Worst** | | **1** | **0** | **1** | **0** | **7.1** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3692 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 13 | 0 | 0 | 1 | 0 | 7.7 |
| Compañía de Algodón | 13 | 0 | 0 | 1 | 0 | 6.9 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 1.4 |
| **Worst** | | **0** | **0** | **1** | **0** | **7.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3549 characters (bound 7000)
