# Agent evaluation — bake-off haiku-thinking-high

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 12:23

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 45.4% | 19.5 | 27.7% / 66.3% | 3755.7 (2731.7) | 100.0% | 34.8% | HIRE 24, PRICE 18, STOCK 16, STAND 9, VOTE 8, OFFER 5, HOLD 3, SAY 3, DUMP 2, FIRE 2, REJECT 1, GREMIO 1, ACCEPT 1 |
| Compañía de Algodón | 80.8% | 22.7 | 55.3% / 98.7% | 6868.2 (3925.5) | 100.0% | 24.5% | HIRE 48, PRICE 29, OFFER 9, STOCK 4, FIRE 4, VOTE 4, STAND 3, JOIN 3, SAY 3, GIFT 2, HOLD 2, REPAIR 2, REJECT 2, AYE 1, LEAVE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 40, HOLD 13, TAX 7, VETO 3, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -24 | +4.3 | +0 | 91.8 (82.2) / 47.0 (66.7) / 58.9 (40.4) / 49.3 (50.0) | 44.8 (33.7) | guild_turn 31, vote_cast 13, regidor_turn 6, election_won 2, broke_floor 1 |
| Compañía de Algodón | -3.2 | -6.7 | +2 | 97.1 (94.1) / 58.2 (47.8) / 24.1 (56.7) / 83.3 (50.0) | 24.1 (34.4) | guild_turn 26, regidor_turn 4, vote_cast 4, gift_governor 2, election_won 1, motion_voted 1, broke_floor 1 |

## City and politics

Failed houses 0.0 · workers 363.3 · contentment 71.4 · treasury 531.6 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.83 orders a decision, same move repeated 4.0 decisions running (most 5), hands half idle 1.7 turns, unsold stock over two turns of sales 5.7 turns, unsold at the end 45.0, final price 20.7; Compañía de Algodón — 2.1 orders a decision, same move repeated 8.3 decisions running (most 10), hands half idle 15.7 turns, unsold stock over two turns of sales 9.0 turns, unsold at the end 69.9, final price 19.9.

Guild in force 10.7 turns per run, 0.7 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 6, offer_accepted 37, offer_gremio 8, offer_marry 29, offer_rejected 6, offer_sell 6.

## Model

Calls 179 · cost 0.491 USD · typed answers 152 · text fallbacks 0 · repairs 4 · errors 0

Tokens in 1,427,686 (of which cached 0) · out 697,075 (of which reasoning, where reported, 0) · per call 7,976 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 148 · cost per decision 0.00332 USD · cost per 100 turns (mean per run) 0.5459 USD · slowest p95 latency 33.305 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 4405.8 (3450.8) | 28/28 | T27 formed clothing, T27 joined clothing |
| 2001 | Compañía de Algodón | 8269.8 (4161.9) | 44/44 | T27 formed clothing, T27 joined clothing |
| 2001 | El Gobernador | - (-) | 26/26 | T27 formed clothing, T27 joined clothing |
| 2002 | Casa Aguirre | 4072.7 (2864.3) | 35/35 | T16 formed clothing, T16 joined clothing, T23 left clothing, T27 breach clothing |
| 2002 | Compañía de Algodón | 7049.9 (3739.4) | 35/35 | T16 formed clothing, T16 joined clothing, T23 left clothing, T27 breach clothing |
| 2002 | El Gobernador | - (-) | 19/19 | T16 formed clothing, T16 joined clothing, T23 left clothing, T27 breach clothing |
| 2003 | Casa Aguirre | 4594.4 (2763.2) | 35/35 | T17 formed clothing, T18 breach clothing |
| 2003 | Compañía de Algodón | 7688.7 (4950.3) | 38/38 | T17 formed clothing, T18 breach clothing |
| 2003 | El Gobernador | - (-) | 19/19 | T17 formed clothing, T18 breach clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 17 | 0 | 0 | 2 | 1 | 5.9 |
| Compañía de Algodón | 21 | 0 | 0 | 1 | 2 | 4.8 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 6.0 |
| **Worst** | | **0** | **0** | **2** | **2** | **6.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3954 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 2 | 0 | 6.9 |
| Compañía de Algodón | 16 | 0 | 0 | 2 | 0 | 6.2 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **2** | **0** | **6.9** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3847 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 18 | 0 | 0 | 1 | 1 | 7.8 |
| Compañía de Algodón | 19 | 0 | 0 | 2 | 1 | 4.2 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **2** | **1** | **7.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3868 characters (bound 7000)
