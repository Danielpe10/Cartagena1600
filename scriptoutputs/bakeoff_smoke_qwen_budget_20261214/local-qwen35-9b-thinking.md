# Agent evaluation — bake-off local-qwen35-9b-thinking

Code version `ca5b2bf5b3` · provider `local` qwen3.5-9b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 13:20

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 5.8% | - | 5.8% / 5.8% | 961.2 (893.0) | 80.0% | 100.0% | OFFER 3, STOCK 3, HOLD 3, PRICE 2, (malformed) 2, GIFT 2 |
| Compañía de Algodón | 12.1% | - | 12.1% / 12.1% | 1765.1 (1528.0) | 100.0% | 0.0% | PRICE 5, HIRE 2, SAY 2, HOLD 1, OFFER 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 2, HOLD 1 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 52.3 · treasury 284.1 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.75 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 34.0; Compañía de Algodón — 2.75 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 33.4.

Guild in force 3.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 2, offer_accepted 3, offer_gremio 2, offer_marry 1.

## Model

Calls 13 · cost 0 USD · typed answers 13 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 76,878 (of which cached 17,192) · out 46,795 (of which reasoning, where reported, 0) · per call 5,914 in

Answers cut off at the token limit 0 · refused 0

Decisions 10 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 87.074 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1186.0 (1121.4) | 12/15 | T2 formed clothing, T4 floor clothing |
| 1700 | Compañía de Algodón | 1814.0 (1618.5) | 11/11 | T2 formed clothing, T4 floor clothing |
| 1700 | El Gobernador | - (-) | 3/3 | T2 formed clothing, T4 floor clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 1 (STOCK cloth) | 0 | 2 | 0 | 7.5 |
| Compañía de Algodón | 4 | 0 | 0 | 1 | 0 | 7.5 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **1** | **0** | **2** | **0** | **7.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1593 characters (bound 7000)
