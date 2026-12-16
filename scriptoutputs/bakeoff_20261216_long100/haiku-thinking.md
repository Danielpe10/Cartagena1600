# Agent evaluation — bake-off haiku-thinking

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2002,2003,2004,2005 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-16 18:01

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -8.3% | 7.3 | -17.5% / 0.1% | 11874.0 (12598.8) | 100.0% | 51.6% | PRICE 74, STAND 44, HIRE 42, HOLD 35, VOTE 24, STOCK 19, REPAIR 9, AYE 3, FIRE 2, ACCEPT 1, REJECT 1 |
| Compañía de Algodón | -10.6% | 21.4 | -38.0% / 9.6% | 14504.1 (15749.9) | 100.0% | 47.5% | PRICE 123, HIRE 87, HOLD 19, VOTE 17, FIRE 15, REPAIR 12, STOCK 10, STAND 9, OFFER 7, GIFT 3, REJECT 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 107, HOLD 58, VETO 25, TAX 9, SAY 1, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -93.5 | -12 | +0 | 93.9 (93.3) / 53.9 (79.2) / 7.2 (30.6) / 49.5 (50.0) | 7.2 (30.6) | vote_cast 62, regidor_turn 36, election_won 10, alcalde_turn 4, motion_voted 3, marriage 1 |
| Compañía de Algodón | -170.5 | -35 | +2.2 | 95.6 (97.8) / 40.6 (90.5) / 7.8 (65.0) / 75.0 (50.0) | 7.8 (65.0) | vote_cast 42, guild_turn 25, regidor_turn 8, gift_governor 3, election_won 2 |

## City and politics

Failed houses 0.2 · workers 527.2 · contentment 79.6 · treasury 720.7 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.36 orders a decision, same move repeated 3.8 decisions running (most 5), hands half idle 52.8 turns, unsold stock over two turns of sales 14.5 turns, unsold at the end 0.0, final price 14.8; Compañía de Algodón — 1.61 orders a decision, same move repeated 5.8 decisions running (most 9), hands half idle 52.8 turns, unsold stock over two turns of sales 8.2 turns, unsold at the end 0.0, final price 14.5.

Guild in force 6.2 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 4. Messages: SAY 1, offer_accepted 117, offer_failed 3, offer_gremio 2, offer_marry 128, offer_rejected 14, offer_sell 5.

## Model

Calls 662 · cost 1.169 USD · typed answers 542 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 5,402,733 (of which cached 0) · out 1,258,363 (of which reasoning, where reported, 0) · per call 8,161 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 537 · cost per decision 0.002178 USD · cost per 100 turns (mean per run) 0.2924 USD · slowest p95 latency 16.867 s

Budget reached (turn, per seed): -, -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2002 | Casa Aguirre | 10451.9 (12674.7) | 70/70 | - |
| 2002 | Compañía de Algodón | 17915.4 (16338.9) | 84/84 | - |
| 2002 | El Gobernador | - (-) | 47/47 | - |
| 2003 | Casa Aguirre | 11708.0 (12561.1) | 78/78 | - |
| 2003 | Compañía de Algodón | 13458.7 (16135.7) | 83/83 | - |
| 2003 | El Gobernador | - (-) | 41/41 | - |
| 2004 | Casa Aguirre | 13694.5 (15034.7) | 79/79 | T76 formed clothing |
| 2004 | Compañía de Algodón | 16589.1 (16143.2) | 81/81 | T76 formed clothing |
| 2004 | El Gobernador | - (-) | 61/61 | T76 formed clothing |
| 2005 | Casa Aguirre | 13030.7 (13019.4) | 70/70 | - |
| 2005 | Compañía de Algodón | 10561.0 (17027.8) | 83/83 | - |
| 2005 | El Gobernador | - (-) | 52/52 | - |

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 46 | 0 | 0 | 1 | 0 | 4.6 |
| Compañía de Algodón | 50 | 0 | 0 | 3 | 0 | 5.4 |
| El Gobernador | 37 | 0 | - | 0 | 0 | 3.8 |
| **Worst** | | **0** | **0** | **3** | **0** | **5.4** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 5094 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 47 | 0 | 0 | 2 | 0 | 6.0 |
| Compañía de Algodón | 51 | 0 | 0 | 2 | 0 | 5.7 |
| El Gobernador | 37 | 0 | - | 0 | 0 | 1.6 |
| **Worst** | | **0** | **0** | **2** | **0** | **6.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 5131 characters (bound 7000)

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 49 | 0 | 0 | 2 | 0 | 5.1 |
| Compañía de Algodón | 43 | 0 | 0 | 1 | 0 | 7.2 |
| El Gobernador | 48 | 0 | - | 0 | 0 | 2.3 |
| **Worst** | | **0** | **0** | **2** | **0** | **7.2** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 5182 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 44 | 0 | 0 | 1 | 0 | 5.5 |
| Compañía de Algodón | 44 | 0 | 0 | 2 | 0 | 4.8 |
| El Gobernador | 41 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **2** | **0** | **5.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 5267 characters (bound 7000)
