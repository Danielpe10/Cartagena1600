# Agent evaluation — bake-off haiku-thinking

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:51

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 46.8% | 16.4 | 27.9% / 57.0% | 5178.0 (3320.5) | 100.0% | 44.2% | PRICE 26, HIRE 16, STOCK 8, STAND 7, VOTE 6, HOLD 2, FIRE 2, OFFER 1, REPAIR 1, DUMP 1 |
| Compañía de Algodón | 40.1% | 25.0 | 13.9% / 63.8% | 5761.6 (3995.1) | 100.0% | 45.8% | HIRE 45, PRICE 28, STAND 5, FIRE 5, VOTE 4, STOCK 3, OFFER 2, SAY 1, DUMP 1, LEAVE 1, REPAIR 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 33, HOLD 9, TAX 6, VETO 3, TARIFF 2 |

## City and politics

Failed houses 0.0 · workers 334.3 · contentment 67.8 · treasury 382.6 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.52 orders a decision, same move repeated 3.0 decisions running (most 4), hands half idle 2.0 turns, unsold stock over two turns of sales 8.3 turns, unsold at the end 7.5, final price 19.5; Compañía de Algodón — 1.87 orders a decision, same move repeated 6.7 decisions running (most 8), hands half idle 8.3 turns, unsold stock over two turns of sales 5.3 turns, unsold at the end 15.5, final price 18.8.

Guild in force 3.3 turns per run, 0.3 breaches per run. Runs in which a gremio formed: 1 of 3. Messages: SAY 1, offer_accepted 36, offer_failed 1, offer_gremio 2, offer_marry 44, offer_rejected 10, offer_sell 1.

## Model

Calls 163 · cost 0.28 USD · typed answers 136 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 1,255,300 (of which cached 0) · out 308,232 (of which reasoning, where reported, 0) · per call 7,701 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 134 · cost per decision 0.002087 USD · cost per 100 turns (mean per run) 0.3107 USD · slowest p95 latency 15.027 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 4930.7 (3855.8) | 23/23 | - |
| 1700 | Compañía de Algodón | 7253.5 (4427.8) | 28/28 | - |
| 1700 | El Gobernador | - (-) | 18/18 | - |
| 7 | Casa Aguirre | 5175.6 (3330.1) | 27/27 | T8 formed clothing, T17 breach clothing, T17 left clothing, T17 dissolved clothing |
| 7 | Compañía de Algodón | 4716.2 (4140.4) | 43/43 | T8 formed clothing, T17 breach clothing, T17 left clothing, T17 dissolved clothing |
| 7 | El Gobernador | - (-) | 19/19 | T8 formed clothing, T17 breach clothing, T17 left clothing, T17 dissolved clothing |
| 42 | Casa Aguirre | 6271.3 (3994.7) | 24/24 | - |
| 42 | Compañía de Algodón | 6005.3 (4208.8) | 26/26 | - |
| 42 | El Gobernador | - (-) | 16/16 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 13 | 0 | 0 | 0 | 0 | 7.7 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 4.0 |
| El Gobernador | 11 | 0 | - | 0 | 0 | 7.3 |
| **Worst** | | **0** | **0** | **0** | **0** | **7.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3754 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 18 | 0 | 0 | 2 | 0 | 7.2 |
| Compañía de Algodón | 22 | 0 | 0 | 1 | 0 | 5.9 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 8.3 |
| **Worst** | | **0** | **0** | **2** | **0** | **8.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3994 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 7.3 |
| Compañía de Algodón | 14 | 0 | 0 | 0 | 0 | 5.7 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 3.6 |
| **Worst** | | **0** | **0** | **0** | **0** | **7.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3831 characters (bound 7000)
