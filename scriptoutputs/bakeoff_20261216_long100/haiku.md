# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2002,2003,2004,2005 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-16 16:07

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -74.2% | 38.3 | -99.5% / -17.3% | 3077.3 (12598.8) | 100.0% | 67.4% | HOLD 110, STOCK 57, PRICE 32, HIRE 6, STAND 5, FIRE 5, OFFER 2, VOTE 2, ACCEPT 2, SAY 1 |
| Compañía de Algodón | -61.0% | 18.0 | -78.7% / -35.9% | 6275.7 (15749.9) | 100.0% | 55.8% | HOLD 128, HIRE 49, PRICE 30, STOCK 27, ACCEPT 3, REJECT 2, REPAIR 1, FIRE 1, SAY 1, STAND 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | HOLD 74, VETO 63, SPEND 62, TAX 11, DENY 2, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -124.5 | -26.5 | +0 | 41.7 (93.3) / 26.7 (79.2) / 0.8 (30.6) / 50.0 (50.0) | 0.6 (30.6) | vote_cast 7, marriage 1 |
| Compañía de Algodón | -176.5 | -36.8 | +0 | 80.0 (97.8) / 26.7 (90.5) / 2.2 (65.0) / 50.0 (50.0) | 2.2 (65.0) | marriage 3 |

## City and politics

Failed houses 0.2 · workers 463.0 · contentment 75.7 · treasury 750.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.1 orders a decision, same move repeated 3.8 decisions running (most 6), hands half idle 22.2 turns, unsold stock over two turns of sales 1.0 turns, unsold at the end 0.0, final price 16.5; Compañía de Algodón — 1.14 orders a decision, same move repeated 3.2 decisions running (most 4), hands half idle 51.8 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 18.7.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 4. Messages: SAY 2, offer_accepted 99, offer_failed 1, offer_gremio 2, offer_lapsed 4, offer_marry 121, offer_rejected 18.

## Model

Calls 742 · cost 0.693 USD · typed answers 622 · text fallbacks 0 · repairs 17 · errors 0

Tokens in 5,976,794 (of which cached 0) · out 190,400 (of which reasoning, where reported, 0) · per call 8,055 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 605 · cost per decision 0.001145 USD · cost per 100 turns (mean per run) 0.1732 USD · slowest p95 latency 2.73 s

Budget reached (turn, per seed): -, -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2002 | Casa Aguirre | 1598.9 (12674.7) | 51/51 | - |
| 2002 | Compañía de Algodón | 3486.5 (16338.9) | 58/58 | - |
| 2002 | El Gobernador | - (-) | 52/52 | - |
| 2003 | Casa Aguirre | 10385.3 (12561.1) | 57/57 | - |
| 2003 | Compañía de Algodón | 5816.8 (16135.7) | 70/70 | - |
| 2003 | El Gobernador | - (-) | 55/55 | - |
| 2004 | Casa Aguirre | 1116.1 (15034.7) | 53/53 | - |
| 2004 | Compañía de Algodón | 5610.5 (16143.2) | 60/60 | - |
| 2004 | El Gobernador | - (-) | 55/55 | - |
| 2005 | Casa Aguirre | 59.1 (13019.4) | 66/66 | - |
| 2005 | Compañía de Algodón | 10917.2 (17027.8) | 55/55 | - |
| 2005 | El Gobernador | - (-) | 51/51 | - |

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 50 | 0 | 0 | 7 | 0 | 1.0 |
| Compañía de Algodón | 51 | 0 | 0 | 1 | 0 | 0.4 |
| El Gobernador | 50 | 0 | - | 0 | 0 | 0.2 |
| **Worst** | | **0** | **0** | **7** | **0** | **1.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4535 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 47 | 0 | 0 | 0 | 0 | 3.0 |
| Compañía de Algodón | 59 | 0 | 0 | 1 | 0 | 2.7 |
| El Gobernador | 50 | 0 | - | 0 | 0 | 0.4 |
| **Worst** | | **0** | **0** | **1** | **0** | **3.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4698 characters (bound 7000)

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 50 | 0 | 0 | 6 | 0 | 2.0 |
| Compañía de Algodón | 52 | 0 | 0 | 1 | 0 | 1.7 |
| El Gobernador | 45 | 0 | - | 0 | 0 | 0.2 |
| **Worst** | | **0** | **0** | **6** | **0** | **2.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4688 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 54 | 0 | 8 | 9 | 0 | 5.2 |
| Compañía de Algodón | 52 | 0 | 0 | 0 | 0 | 2.3 |
| El Gobernador | 45 | 0 | - | 0 | 0 | 1.1 |
| **Worst** | | **0** | **8** | **9** | **0** | **5.2** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4444 characters (bound 7000)
