# Agent evaluation — bake-off local-llama-8b

Code version `ce5deba9a6` · provider `local` llama-3.1-8b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 09:42

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 3.1% | - | 3.1% / 3.1% | 932.4 (893.0) | 86.7% | 0.0% | PRICE 4, STOCK 3, SAY 2, OFFER 2, HOLD 2, HIRE 1, SPY 1 |
| Compañía de Algodón | 7.9% | - | 7.9% / 7.9% | 1696.7 (1528.0) | 92.3% | 0.0% | PRICE 4, HIRE 3, OFFER 2, SAY 2, HOLD 1, SPY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SAY 4, TAX 2, SPEND 2, HOLD 2 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 46.3 · treasury 282.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.75 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 49.6; Compañía de Algodón — 4.33 orders a decision, same move repeated 3.0 decisions running (most 3), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 47.1.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: SAY 5, offer_accepted 1, offer_gremio 2, offer_marry 1.

## Model

Calls 14 · cost 0 USD · typed answers 14 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 77,627 (of which cached 44,491) · out 7,530 (of which reasoning, where reported, 0) · per call 5,545 in

Answers cut off at the token limit 0 · refused 0

Decisions 9 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 17.37 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1155.8 (1121.4) | 13/15 | - |
| 1700 | Compañía de Algodón | 1745.8 (1618.5) | 12/13 | - |
| 1700 | El Gobernador | - (-) | 10/10 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 1 (HIRE sastrería) | 0 | 0 | 0 | 2.5 |
| Compañía de Algodón | 3 | 1 (OFFER Casa Aguirre: GREMIO clothing postura) | 0 | 0 | 0 | 3.3 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **1** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1590 characters (bound 7000)
