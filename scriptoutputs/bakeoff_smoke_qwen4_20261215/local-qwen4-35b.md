# Agent evaluation — bake-off local-qwen4-35b

Code version `7a0fcd89a7` · provider `local` qwen4-35b-a3b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 11:00

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 7.9% | - | 7.9% / 7.9% | 1014.4 (893.0) | 100.0% | 100.0% | PRICE 3, STOCK 2, SAY 1, STAND 1, OFFER 1, PROBANZA 1, VOTE 1 |
| Compañía de Algodón | 6.1% | - | 6.1% / 6.1% | 1653.9 (1528.0) | 100.0% | 100.0% | PRICE 3, SAY 2, STAND 1, STOCK 1, JOIN 1, HIRE 1, OFFER 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | TAX 2, SAY 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +1 | +0 | 40.0 (40.0) / 50.0 (50.0) / 94.4 (47.8) / 50.0 (50.0) | 40.0 (40.0) | guild_turn 1 |
| Compañía de Algodón | +0 | +0 | +0 | 82.2 (82.2) / 50.0 (50.0) / 45.6 (47.8) / 50.0 (50.0) | 45.6 (47.8) | none |

## City and politics

Failed houses 0.0 · workers 214.0 · contentment 46.6 · treasury 256.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.33 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 36.9; Compañía de Algodón — 3.33 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 31.8.

Guild in force 1.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 4, offer_accepted 2, offer_gremio 1, offer_marry 1.

## Model

Calls 9 · cost 0 USD · typed answers 9 · text fallbacks 0 · repairs 1 · errors 0

Tokens in 52,022 (of which cached 11,589) · out 3,578 (of which reasoning, where reported, 0) · per call 5,780 in

Answers cut off at the token limit 0 · refused 0

Decisions 8 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 31.048 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1209.5 (1121.4) | 10/10 | T4 formed clothing |
| 1700 | Compañía de Algodón | 1717.8 (1618.5) | 10/10 | T4 formed clothing |
| 1700 | El Gobernador | - (-) | 4/4 | T4 formed clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 3 | 0 | 0 | 0 | 0 | 3.3 |
| Compañía de Algodón | 3 | 0 | 0 | 0 | 0 | 3.3 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **5.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1604 characters (bound 7000)
