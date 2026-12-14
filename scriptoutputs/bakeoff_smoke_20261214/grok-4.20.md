# Agent evaluation — bake-off grok-4.20

Code version `ec5fa82e16` · provider `xai` grok-4.20-0309-non-reasoning · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 10:59

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -1.0% | - | -1.0% / -1.0% | 869.2 (893.0) | 78.6% | 100.0% | STOCK 4, PRICE 4, HIRE 3, OFFER 2, GREMIO 1 |
| Compañía de Algodón | 11.6% | - | 11.6% / 11.6% | 1767.6 (1528.0) | 100.0% | 100.0% | PRICE 2, HIRE 2, STOCK 2 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 5, TAX 1 |

## City and politics

Failed houses 0.0 · workers 223.0 · contentment 46.0 · treasury 243.1 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.5 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 24.2; Compañía de Algodón — 3.0 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 2.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 27.1.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 1. Messages: offer_accepted 1, offer_gremio 1, offer_marry 1, offer_rejected 1.

## Model

Calls 13 · cost 0.092 USD · typed answers 13 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 87,121 (of which cached 29,312) · out 5,483 (of which reasoning, where reported, 0) · per call 6,702 in

Answers cut off at the token limit 0 · refused 0

Decisions 8 · cost per decision 0.011479 USD · cost per 100 turns (mean per run) 2.2958 USD · slowest p95 latency 4.547 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1110.3 (1121.4) | 11/14 | - |
| 1700 | Compañía de Algodón | 1806.9 (1618.5) | 6/6 | - |
| 1700 | El Gobernador | - (-) | 6/6 | - |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 4 | 3 (HIRE sastrería) | 0 | 2 | 0 | 5.0 |
| Compañía de Algodón | 2 | 0 | 0 | 0 | 0 | 10.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 10.0 |
| **Worst** | | **3** | **0** | **2** | **0** | **10.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1726 characters (bound 7000)
