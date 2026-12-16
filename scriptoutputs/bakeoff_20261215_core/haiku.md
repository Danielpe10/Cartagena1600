# Agent evaluation — bake-off haiku

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 11:00

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -42.6% | 14.8 | -51.4% / -25.6% | 1559.0 (2731.7) | 100.0% | 43.9% | HOLD 28, HIRE 6, STOCK 6, PRICE 4, STAND 1 |
| Compañía de Algodón | -39.4% | 24.0 | -64.4% / -16.6% | 2559.5 (3925.5) | 100.0% | 52.2% | HIRE 18, PRICE 15, HOLD 13, STOCK 9, OFFER 1, ACCEPT 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 25, HOLD 15, TAX 5, TARIFF 3, VETO 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -30.7 | -7 | +0 | 55.5 (82.2) / 34.4 (66.7) / 0.7 (40.4) / 50.0 (50.0) | 0.7 (33.7) | none |
| Compañía de Algodón | -8 | -7 | +0 | 72.6 (94.1) / 34.4 (47.8) / 20.7 (56.7) / 50.0 (50.0) | 12.6 (34.4) | marriage 1 |

## City and politics

Failed houses 0.0 · workers 289.7 · contentment 66.3 · treasury 589.8 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.0 orders a decision, same move repeated 1.3 decisions running (most 2), hands half idle 5.0 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 19.6; Compañía de Algodón — 1.16 orders a decision, same move repeated 3.0 decisions running (most 5), hands half idle 18.7 turns, unsold stock over two turns of sales 0.0 turns, unsold at the end 0.0, final price 18.8.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 3. Messages: offer_accepted 28, offer_gremio 1, offer_lapsed 1, offer_marry 29, offer_rejected 1.

## Model

Calls 162 · cost 0.143 USD · typed answers 135 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 1,224,555 (of which cached 0) · out 41,792 (of which reasoning, where reported, 0) · per call 7,559 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 130 · cost per decision 0.001103 USD · cost per 100 turns (mean per run) 0.1593 USD · slowest p95 latency 2.812 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 2567.7 (3450.8) | 15/15 | - |
| 2001 | Compañía de Algodón | 2614.3 (4161.9) | 17/17 | - |
| 2001 | El Gobernador | - (-) | 14/14 | - |
| 2002 | Casa Aguirre | 1391.3 (2864.3) | 15/15 | - |
| 2002 | Compañía de Algodón | 1331.6 (3739.4) | 19/19 | - |
| 2002 | El Gobernador | - (-) | 20/20 | - |
| 2003 | Casa Aguirre | 1356.6 (2763.2) | 15/15 | - |
| 2003 | Compañía de Algodón | 4129.2 (4950.3) | 21/21 | - |
| 2003 | El Gobernador | - (-) | 16/16 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 0.7 |
| Compañía de Algodón | 16 | 0 | 0 | 1 | 0 | 0.6 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 0.8 |
| **Worst** | | **0** | **0** | **1** | **0** | **0.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3574 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 2.0 |
| Compañía de Algodón | 16 | 0 | 0 | 0 | 0 | 1.9 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 2.5 |
| **Worst** | | **0** | **0** | **0** | **0** | **2.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3808 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 2.0 |
| Compañía de Algodón | 17 | 0 | 0 | 0 | 0 | 1.2 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 0.8 |
| **Worst** | | **0** | **0** | **0** | **0** | **2.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3726 characters (bound 7000)
