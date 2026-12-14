# Agent evaluation — bake-off grok-4.20-reasoning

Code version `ec5fa82e16` · provider `xai` grok-4.20-0309-reasoning · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 11:11

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 29.8% | - | 29.8% / 29.8% | 1262.0 (893.0) | 81.8% | 0.0% | STOCK 4, HIRE 4, PRICE 1, STAND 1, VOTE 1 |
| Compañía de Algodón | 14.9% | - | 14.9% / 14.9% | 1756.5 (1528.0) | 100.0% | 100.0% | HIRE 5, PRICE 3, OFFER 1, STAND 1, SAY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 4, TAX 2 |

## City and politics

Failed houses 0.0 · workers 234.0 · contentment 48.3 · treasury 311.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.75 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.7; Compañía de Algodón — 3.67 orders a decision, same move repeated 3.0 decisions running (most 3), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.8.

Guild in force 1.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: offer_accepted 2, offer_gremio 1, offer_marry 1.

## Model

Calls 11 · cost 0.258 USD · typed answers 11 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 73,186 (of which cached 14,464) · out 72,801 (of which reasoning, where reported, 67,547) · per call 6,653 in

Answers cut off at the token limit 0 · refused 0

Decisions 9 · cost per decision 0.0287 USD · cost per 100 turns (mean per run) 6.4575 USD · slowest p95 latency 102.392 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1456.0 (1121.4) | 9/11 | T4 formed clothing |
| 1700 | Compañía de Algodón | 1860.2 (1618.5) | 11/11 | T4 formed clothing |
| 1700 | El Gobernador | - (-) | 6/6 | T4 formed clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 1 (HIRE sastrería) | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 6.7 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **1** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1730 characters (bound 7000)
