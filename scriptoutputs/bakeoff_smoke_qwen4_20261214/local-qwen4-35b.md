# Agent evaluation — bake-off local-qwen4-35b

Code version `b6bdd9e890` · provider `local` qwen4-35b-a3b · seeds 1700 × 1 · 4 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 13:40

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 19.1% | - | 19.1% / 19.1% | 1106.1 (893.0) | 100.0% | 0.0% | PRICE 3, SAY 2, STOCK 1, STAND 1, GREMIO 1, ACCEPT 1, OFFER 1 |
| Compañía de Algodón | 14.7% | - | 14.7% / 14.7% | 1734.1 (1528.0) | 100.0% | 100.0% | HIRE 6, OFFER 4, PRICE 3, STOCK 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | TAX 3, SAY 2, TARIFF 1, SPEND 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of the four.

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | +1 | +0 | 57.8 (40.0) / 50.0 (50.0) / 93.3 (47.8) / 50.0 (50.0) | 50.0 (40.0) | guild_turn 1 |
| Compañía de Algodón | +0 | +1 | +0 | 84.4 (82.2) / 50.0 (50.0) / 93.3 (47.8) / 50.0 (50.0) | 50.0 (47.8) | guild_turn 1 |

## City and politics

Failed houses 0.0 · workers 233.0 · contentment 47.0 · treasury 277.0 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.33 orders a decision, same move repeated 2.0 decisions running (most 2), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 39.0; Compañía de Algodón — 3.5 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 0.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 35.0.

Guild in force 1.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 2, offer_accepted 3, offer_buy 1, offer_gremio 3, offer_marry 1, offer_rejected 3, offer_sell 1.

## Model

Calls 11 · cost 0 USD · typed answers 11 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 67,169 (of which cached 12,612) · out 5,605 (of which reasoning, where reported, 0) · per call 6,106 in

Answers cut off at the token limit 0 · refused 0

Decisions 9 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 45.899 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1335.1 (1121.4) | 10/10 | T3 formed clothing, T4 joined clothing |
| 1700 | Compañía de Algodón | 1855.8 (1618.5) | 14/14 | T3 formed clothing, T4 joined clothing |
| 1700 | El Gobernador | - (-) | 7/7 | T3 formed clothing, T4 joined clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 3 | 0 | 0 | 0 | 0 | 3.3 |
| Compañía de Algodón | 4 | 0 | 0 | 0 | 0 | 5.0 |
| El Gobernador | 2 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **0** | **0** | **5.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 1734 characters (bound 7000)
