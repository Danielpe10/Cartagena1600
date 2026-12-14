# Agent evaluation — bake-off local-qwen35-9b

Code version `ca5b2bf5b3` · provider `local` qwen3.5-9b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 11:50

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 3.4% | - | 3.4% / 3.4% | 943.6 (893.0) | 100.0% | 100.0% | PRICE 3, HOLD 3, SPY 2, OFFER 1, SAY 1 |
| Compañía de Algodón | 6.0% | - | 6.0% / 6.0% | 1667.7 (1528.0) | 100.0% | 0.0% | PRICE 4, HIRE 3, HOLD 1, SPY 1, OFFER 1, SAY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | TAX 1, SAY 1 |

## City and politics

Failed houses 0.0 · workers 222.0 · contentment 50.2 · treasury 256.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.5 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 37.3; Compañía de Algodón — 2.75 orders a decision, same move repeated 1.0 decisions running (most 1), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 28.4.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: SAY 1, offer_accepted 1, offer_buy 1, offer_marry 1, offer_rejected 1.

## Model

Calls 12 · cost 0 USD · typed answers 12 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 70,594 (of which cached 11,314) · out 6,397 (of which reasoning, where reported, 0) · per call 5,883 in

Answers cut off at the token limit 0 · refused 0

Decisions 10 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 26.519 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1159.9 (1121.4) | 10/10 | - |
| 1700 | Compañía de Algodón | 1715.3 (1618.5) | 11/11 | - |
| 1700 | El Gobernador | - (-) | 2/2 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 0 | 0 | 0 | 0 | 7.5 |
| Compañía de Algodón | 4 | 0 | 0 | 3 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **0** | **0** | **3** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1702 characters (bound 7000)
