# Agent evaluation — bake-off local-qwen4-35b

Code version `7a0fcd89a7` · provider `local` qwen4-35b-a3b · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 12:15

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 47.9% | 29.8 | 14.8% / 72.6% | 3250.5 (2731.7) | 99.5% | 35.7% | SAY 38, PRICE 34, HIRE 25, STOCK 22, STAND 12, OFFER 10, VOTE 9, ACCEPT 5, DUMP 5, GREMIO 3, FIRE 3, PETITION 2, SPY 2, REJECT 2, GIFT 2, LEAVE 1, AYE 1, REPAIR 1, PROBANZA 1, REBUILD 1 |
| Compañía de Algodón | 21.3% | 42.1 | -25.1% / 57.0% | 4794.0 (3925.5) | 97.4% | 31.0% | PRICE 41, SAY 37, HIRE 28, STOCK 20, OFFER 18, VOTE 9, STAND 8, DUMP 7, GIFT 6, REPAIR 3, ACCEPT 3, (malformed) 2, REBUILD 2, SPY 1, PROBANZA 1, REJECT 1, FIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 38, SAY 33, TAX 15, HOLD 5, VETO 3, GRANT 1, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -4.6 | -9.7 | +4 | 91.1 (82.2) / 64.8 (66.7) / 25.9 (40.4) / 82.6 (50.0) | 25.9 (33.7) | guild_turn 48, alcalde_turn 16, vote_cast 13, broke_floor 7, election_won 4, spied 2, gift_governor 2, licence_granted 1, motion_voted 1 |
| Compañía de Algodón | +7.1 | -22.7 | +7 | 94.8 (94.1) / 63.3 (47.8) / 0.7 (56.7) / 82.6 (50.0) | 0.7 (34.4) | guild_turn 41, vote_cast 12, broke_floor 8, regidor_turn 8, gift_governor 6, alcalde_turn 4, election_won 3, spied 1 |

## City and politics

Failed houses 0.0 · workers 363.3 · contentment 68.4 · treasury 760.1 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.84 orders a decision, same move repeated 4.3 decisions running (most 5), hands half idle 7.3 turns, unsold stock over two turns of sales 8.7 turns, unsold at the end 86.4, final price 20.1; Compañía de Algodón — 2.94 orders a decision, same move repeated 4.7 decisions running (most 5), hands half idle 13.0 turns, unsold stock over two turns of sales 4.3 turns, unsold at the end 15.3, final price 21.3.

Guild in force 20.7 turns per run, 5.0 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 107, offer_accepted 35, offer_buy 8, offer_failed 2, offer_gremio 14, offer_marry 28, offer_rejected 14, offer_sell 2.

## Model

Calls 218 · cost 0 USD · typed answers 191 · text fallbacks 0 · repairs 24 · errors 0

Tokens in 1,429,210 (of which cached 372,388) · out 85,355 (of which reasoning, where reported, 0) · per call 6,556 in

Answers cut off at the token limit 0 · refused 0

Decisions 167 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 27.916 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 5954.4 (3450.8) | 64/64 | T3 formed clothing, T19 breach clothing, T20 breach clothing, T21 breach clothing |
| 2001 | Compañía de Algodón | 6533.2 (4161.9) | 56/56 | T3 formed clothing, T19 breach clothing, T20 breach clothing, T21 breach clothing |
| 2001 | El Gobernador | - (-) | 29/29 | T3 formed clothing, T19 breach clothing, T20 breach clothing, T21 breach clothing |
| 2002 | Casa Aguirre | 4477.3 (2864.3) | 65/66 | T2 formed clothing, T5 joined clothing, T15 floor clothing, T17 breach clothing |
| 2002 | Compañía de Algodón | 4939.1 (3739.4) | 67/70 | T2 formed clothing, T5 joined clothing, T15 floor clothing, T17 breach clothing |
| 2002 | El Gobernador | - (-) | 38/38 | T2 formed clothing, T5 joined clothing, T15 floor clothing, T17 breach clothing |
| 2003 | Casa Aguirre | 3172.5 (2763.2) | 55/55 | T3 formed clothing, T4 floor clothing, T5 joined clothing, T7 breach clothing |
| 2003 | Compañía de Algodón | 3710.1 (4950.3) | 64/66 | T3 formed clothing, T4 floor clothing, T5 joined clothing, T7 breach clothing |
| 2003 | El Gobernador | - (-) | 29/29 | T3 formed clothing, T4 floor clothing, T5 joined clothing, T7 breach clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 0 | 0 | 1 | 0 | 5.0 |
| Compañía de Algodón | 18 | 0 | 0 | 1 | 0 | 3.9 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 2.3 |
| **Worst** | | **0** | **0** | **1** | **0** | **5.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4132 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 1 (GREMIO clothing) | 0 | 1 | 1 | 3.0 |
| Compañía de Algodón | 23 | 1 (OFFER Obraje de Getsemaní: BUY cloth a la pieza) | 0 | 2 | 0 | 2.2 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 2.0 |
| **Worst** | | **1** | **0** | **2** | **1** | **3.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4036 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 0 | 0 | 0 | 0 | 6.5 |
| Compañía de Algodón | 23 | 1 (ACCEPT #10) | 0 | 2 | 0 | 3.0 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 1.7 |
| **Worst** | | **1** | **0** | **2** | **0** | **6.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3976 characters (bound 7000)
