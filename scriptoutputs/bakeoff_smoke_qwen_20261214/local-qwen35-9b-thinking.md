# Agent evaluation — bake-off local-qwen35-9b-thinking

Code version `ca5b2bf5b3` · provider `local` qwen3.5-9b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 12:28

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 4.0% | - | 4.0% / 4.0% | 938.2 (893.0) | - | - | HOLD 4 |
| Compañía de Algodón | 0.0% | - | 0.0% / 0.0% | 1528.0 (1528.0) | - | - | HOLD 4 |
| El Gobernador | - | - | - / - | - (-) | - | - | HOLD 4 |

## City and politics

Failed houses 0.0 · workers 214.0 · contentment 48.4 · treasury 263.0 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.0 orders a decision, same move repeated 0.0 decisions running (most 0), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 2.0, final price 23.2; Compañía de Algodón — 1.0 orders a decision, same move repeated 0.0 decisions running (most 0), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 4.0, final price 26.9.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_marry 1.

## Model

Calls 12 · cost 0 USD · typed answers 0 · text fallbacks 12 · repairs 0 · errors 0

Tokens in 62,439 (of which cached 0) · out 96,000 (of which reasoning, where reported, 0) · per call 5,203 in

Answers cut off at the token limit 12 · refused 0

Decisions 0 · cost per decision None USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 189.026 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1166.6 (1121.4) | 0/0 | - |
| 1700 | Compañía de Algodón | 1618.5 (1618.5) | 0/0 | - |
| 1700 | El Gobernador | - (-) | 0/0 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 0 | 0 | 0 | 0 | 0 | - |
| Compañía de Algodón | 0 | 0 | 0 | 0 | 0 | - |
| El Gobernador | 0 | 0 | - | 0 | 0 | - |
| **Worst** | | **0** | **0** | **0** | **0** | - |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1196 characters (bound 7000)
