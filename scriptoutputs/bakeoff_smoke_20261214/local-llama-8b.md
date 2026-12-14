# Agent evaluation — bake-off local-llama-8b

Code version `ec5fa82e16` · provider `local` llama-3.1-8b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:04

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 7.2% | - | 7.2% / 7.2% | 982.9 (893.0) | 100.0% | 0.0% | PRICE 2, HOLD 2, STAND 1, SPY 1, STOCK 1, OFFER 1 |
| Compañía de Algodón | 5.8% | - | 5.8% / 5.8% | 1674.1 (1528.0) | 88.9% | 0.0% | PRICE 6, HIRE 4, OFFER 4, STAND 1, SAY 1, STOCK 1, SPY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SAY 3, TAX 2, SPEND 2, GRANT 1 |

## City and politics

Failed houses 0.0 · workers 226.0 · contentment 50.5 · treasury 229.5 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 4.0 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 43.0; Compañía de Algodón — 4.5 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 28.6.

Guild in force 2.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 2, offer_accepted 2, offer_gremio 3, offer_marry 1, offer_rejected 1.

## Model

Calls 12 · cost 0 USD · typed answers 12 · text fallbacks 0 · repairs 4 · errors 0

Tokens in 69,633 (of which cached 42,478) · out 6,180 (of which reasoning, where reported, 0) · per call 5,803 in

Answers cut off at the token limit 0 · refused 0

Decisions 8 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 17.285 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1202.4 (1121.4) | 8/8 | T3 formed clothing |
| 1700 | Compañía de Algodón | 1712.7 (1618.5) | 16/18 | T3 formed clothing |
| 1700 | El Gobernador | - (-) | 8/8 | T3 formed clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 2 | 0 | 0 | 0 | 0 | 5.0 |
| Compañía de Algodón | 4 | 1 (OFFER Obraje de Getsemaní: GREMIO cloth postura) | 0 | 0 | 0 | 2.5 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **1** | **0** | **0** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1531 characters (bound 7000)
