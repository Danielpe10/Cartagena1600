# Agent evaluation — bake-off haiku-thinking

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 11:27

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 45.3% | 8.2 | 36.4% / 52.7% | 3753.3 (2731.7) | 100.0% | 41.0% | HIRE 19, PRICE 15, STOCK 13, HOLD 6, STAND 6, VOTE 3, FIRE 2, REPAIR 1, DUMP 1 |
| Compañía de Algodón | 78.1% | 7.9 | 72.4% / 87.2% | 7273.4 (3925.5) | 100.0% | 22.2% | HIRE 38, PRICE 24, FIRE 6, STOCK 4, REPAIR 2, VOTE 2, HOLD 2, ACCEPT 1, OFFER 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 35, HOLD 10, TAX 6, VETO 3, TARIFF 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -25.3 | -3.7 | +0 | 91.8 (82.2) / 47.8 (66.7) / 1.8 (40.4) / 50.0 (50.0) | 1.8 (33.7) | vote_cast 10, alcalde_turn 4, election_won 1 |
| Compañía de Algodón | -8 | -5.3 | +0 | 97.1 (94.1) / 35.2 (47.8) / 20.7 (56.7) / 50.0 (50.0) | 11.9 (34.4) | vote_cast 5, marriage 1 |

## City and politics

Failed houses 0.0 · workers 337.7 · contentment 66.1 · treasury 300.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.51 orders a decision, same move repeated 4.7 decisions running (most 6), hands half idle 3.7 turns, unsold stock over two turns of sales 5.3 turns, unsold at the end 50.0, final price 20.8; Compañía de Algodón — 1.67 orders a decision, same move repeated 6.7 decisions running (most 11), hands half idle 17.3 turns, unsold stock over two turns of sales 6.0 turns, unsold at the end 30.3, final price 21.7.

Guild in force 0.0 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 0 of 3. Messages: offer_accepted 28, offer_marry 28, offer_rejected 1, offer_sell 1.

## Model

Calls 162 · cost 0.273 USD · typed answers 135 · text fallbacks 0 · repairs 2 · errors 0

Tokens in 1,217,629 (of which cached 0) · out 303,242 (of which reasoning, where reported, 0) · per call 7,516 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 133 · cost per decision 0.002056 USD · cost per 100 turns (mean per run) 0.3038 USD · slowest p95 latency 15.655 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 5060.6 (3450.8) | 24/24 | - |
| 2001 | Compañía de Algodón | 7791.7 (4161.9) | 29/29 | - |
| 2001 | El Gobernador | - (-) | 21/21 | - |
| 2002 | Casa Aguirre | 4373.6 (2864.3) | 23/23 | - |
| 2002 | Compañía de Algodón | 6536.5 (3739.4) | 28/28 | - |
| 2002 | El Gobernador | - (-) | 20/20 | - |
| 2003 | Casa Aguirre | 3768.0 (2763.2) | 26/26 | - |
| 2003 | Compañía de Algodón | 8531.9 (4950.3) | 26/26 | - |
| 2003 | El Gobernador | - (-) | 15/15 | - |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 6.7 |
| Compañía de Algodón | 17 | 0 | 0 | 2 | 0 | 6.5 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 4.3 |
| **Worst** | | **0** | **0** | **2** | **0** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3933 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 1 | 0 | 5.0 |
| Compañía de Algodón | 16 | 0 | 0 | 0 | 1 | 8.1 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **0** | **0** | **1** | **1** | **8.1** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3588 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 13 | 0 | 0 | 0 | 0 | 3.1 |
| Compañía de Algodón | 15 | 0 | 0 | 1 | 1 | 6.0 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 4.6 |
| **Worst** | | **0** | **0** | **1** | **1** | **6.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3630 characters (bound 7000)
