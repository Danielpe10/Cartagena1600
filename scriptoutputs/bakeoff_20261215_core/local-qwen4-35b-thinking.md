# Agent evaluation — bake-off local-qwen4-35b-thinking

Code version `7a0fcd89a7` · provider `local` qwen4-35b-a3b · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 19:29

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 21.7% | 45.4 | -15.8% / 72.1% | 2902.8 (2731.7) | 98.9% | 37.0% | PRICE 43, SAY 40, STOCK 23, STAND 15, OFFER 12, VOTE 12, HIRE 11, GIFT 7, RESOLVE 2, AYE 2, SPY 2, FIRE 1, PROBANZA 1 |
| Compañía de Algodón | 72.7% | 65.5 | 12.5% / 142.5% | 7034.0 (3925.5) | 100.0% | 32.7% | SAY 56, PRICE 42, HIRE 22, STOCK 17, STAND 14, VOTE 11, GIFT 7, SPY 3, ACCEPT 3, HOLD 2, DUMP 2, REPAIR 2, REJECT 2, AYE 2, FIRE 1, JOIN 1, PROBANZA 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 57, SAY 29, TAX 13, VETO 5, TARIFF 1, HOLD 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +25.3 | +25.3 | +9 | 86.7 (82.2) / 87.4 (66.7) / 93.7 (40.4) / 82.2 (50.0) | 83.0 (33.7) | guild_turn 81, alcalde_turn 24, regidor_turn 18, vote_cast 14, election_won 11, gift_governor 7, motion_carried 2, motion_voted 2, spied 2 |
| Compañía de Algodón | +21.1 | -14.3 | +9 | 96.3 (94.1) / 67.7 (47.8) / 31.9 (56.7) / 83.0 (50.0) | 28.1 (34.4) | guild_turn 52, regidor_turn 18, vote_cast 14, gift_governor 7, election_won 7, broke_floor 6, alcalde_turn 6, spied 2, motion_voted 2, unseated 1 |

## City and politics

Failed houses 0.0 · workers 308.3 · contentment 68.3 · treasury 815.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.84 orders a decision, same move repeated 5.0 decisions running (most 5), hands half idle 4.0 turns, unsold stock over two turns of sales 8.3 turns, unsold at the end 52.7, final price 32.6; Compañía de Algodón — 3.35 orders a decision, same move repeated 4.7 decisions running (most 6), hands half idle 10.3 turns, unsold stock over two turns of sales 4.7 turns, unsold at the end 5.5, final price 27.8.

Guild in force 27.0 turns per run, 2.0 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 122, offer_accepted 30, offer_buy 7, offer_failed 2, offer_gremio 5, offer_marry 27, offer_rejected 7.

## Model

Calls 205 · cost 0 USD · typed answers 178 · text fallbacks 0 · repairs 22 · errors 0

Tokens in 1,319,320 (of which cached 124,461) · out 638,841 (of which reasoning, where reported, 0) · per call 6,436 in

Answers cut off at the token limit 0 · refused 0

Decisions 156 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 123.072 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 5937.6 (3450.8) | 62/64 | T4 formed clothing, T14 joined clothing, T27 breach clothing, T28 breach clothing |
| 2001 | Compañía de Algodón | 4680.6 (4161.9) | 55/55 | T4 formed clothing, T14 joined clothing, T27 breach clothing, T28 breach clothing |
| 2001 | El Gobernador | - (-) | 32/32 | T4 formed clothing, T14 joined clothing, T27 breach clothing, T28 breach clothing |
| 2002 | Casa Aguirre | 2412.5 (2864.3) | 45/45 | T3 formed clothing |
| 2002 | Compañía de Algodón | 9068.3 (3739.4) | 78/78 | T3 formed clothing |
| 2002 | El Gobernador | - (-) | 43/43 | T3 formed clothing |
| 2003 | Casa Aguirre | 3004.1 (2763.2) | 66/66 | T3 formed clothing, T5 joined clothing, T17 breach clothing, T18 breach clothing |
| 2003 | Compañía de Algodón | 8070.7 (4950.3) | 59/59 | T3 formed clothing, T5 joined clothing, T17 breach clothing, T18 breach clothing |
| 2003 | El Gobernador | - (-) | 31/31 | T3 formed clothing, T5 joined clothing, T17 breach clothing, T18 breach clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 1 (VOTE Casa Aguirre) | 0 | 2 | 0 | 3.0 |
| Compañía de Algodón | 18 | 0 | 0 | 1 | 0 | 2.8 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 1.7 |
| **Worst** | | **1** | **0** | **2** | **0** | **3.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3849 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 1 | 0 | 6.2 |
| Compañía de Algodón | 19 | 0 | 0 | 3 | 0 | 1.1 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 4.0 |
| **Worst** | | **0** | **0** | **3** | **0** | **6.2** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3979 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 21 | 0 | 0 | 2 | 0 | 5.2 |
| Compañía de Algodón | 19 | 0 | 0 | 1 | 0 | 5.3 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 4.6 |
| **Worst** | | **0** | **0** | **2** | **0** | **5.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4022 characters (bound 7000)
