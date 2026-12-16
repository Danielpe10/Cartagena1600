# Agent evaluation — bake-off local-qwen4-35b

Code version `a6d9557149` · provider `local` qwen4-35b-a3b · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 23:28

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 33.4% | 20.1 | 18.9% / 56.4% | 4476.3 (3396.2) | 98.5% | 31.2% | SAY 41, PRICE 33, STOCK 32, HIRE 26, OFFER 17, STAND 14, VOTE 9, SPY 8, ACCEPT 5, DUMP 4, GREMIO 3, PETITION 2, GIFT 2, PROBANZA 1, REJECT 1, REPAIR 1, DENOUNCE 1 |
| Compañía de Algodón | 1.3% | 11.8 | -9.9% / 13.6% | 4144.2 (3998.5) | 99.1% | 41.0% | PRICE 52, SAY 46, STOCK 23, HIRE 22, OFFER 19, STAND 14, VOTE 11, DUMP 6, SPY 4, GREMIO 4, ACCEPT 2, REPAIR 2, HOLD 2, AYE 1, DENOUNCE 1 |
| El Gobernador | - | - | - / - | - (-) | 99.0% | - | SPEND 38, SAY 34, TAX 20, HOLD 6, VETO 2, INQUIRE 2, DISMISS 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -2.6 | -0.3 | +10.3 | 94.8 (89.6) / 81.1 (67.0) / 50.4 (63.7) / 99.6 (50.0) | 49.6 (63.7) | guild_turn 67, alcalde_turn 13, regidor_turn 12, vote_cast 11, election_won 7, spied 7, broke_floor 5, gift_governor 2, marriage 2, petition_granted 1, denounced 1, unseated 1, debt_paid 1 |
| Compañía de Algodón | -36.7 | -20 | +5.3 | 92.6 (95.6) / 64.4 (87.0) / 28.9 (55.2) / 98.2 (50.0) | 26.7 (55.2) | guild_turn 55, regidor_turn 18, vote_cast 13, broke_floor 11, election_won 5, spied 4, marriage 1, denounced 1, debt_paid 1 |

## City and politics

Failed houses 0.0 · workers 328.7 · contentment 63.6 · treasury 576.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.9 orders a decision, same move repeated 4.3 decisions running (most 6), hands half idle 3.0 turns, unsold stock over two turns of sales 5.7 turns, unsold at the end 38.5, final price 24.0; Compañía de Algodón — 3.23 orders a decision, same move repeated 3.7 decisions running (most 4), hands half idle 10.3 turns, unsold stock over two turns of sales 7.0 turns, unsold at the end 1.4, final price 21.5.

Guild in force 26.0 turns per run, 5.3 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 116, offer_accepted 47, offer_buy 11, offer_failed 5, offer_gremio 17, offer_marry 39, offer_rejected 19, offer_sell 4.

## Model

Calls 231 · cost 0 USD · typed answers 204 · text fallbacks 0 · repairs 27 · errors 0

Tokens in 1,519,126 (of which cached 403,285) · out 90,790 (of which reasoning, where reported, 0) · per call 6,576 in

Answers cut off at the token limit 0 · refused 0

Decisions 177 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 71.388 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 6158.4 (3937.1) | 82/82 | T3 formed clothing, T5 joined clothing, T20 breach clothing, T21 breach clothing |
| 1700 | Compañía de Algodón | 4419.5 (4412.9) | 69/70 | T3 formed clothing, T5 joined clothing, T20 breach clothing, T21 breach clothing |
| 1700 | El Gobernador | - (-) | 27/27 | T3 formed clothing, T5 joined clothing, T20 breach clothing, T21 breach clothing |
| 7 | Casa Aguirre | 3961.0 (3330.1) | 75/77 | T2 formed clothing, T2 formed raw_cotton, T2 joined raw_cotton, T6 floor clothing |
| 7 | Compañía de Algodón | 3731.5 (4140.4) | 71/72 | T2 formed clothing, T2 formed raw_cotton, T2 joined raw_cotton, T6 floor clothing |
| 7 | El Gobernador | - (-) | 41/41 | T2 formed clothing, T2 formed raw_cotton, T2 joined raw_cotton, T6 floor clothing |
| 42 | Casa Aguirre | 4992.4 (3994.7) | 45/46 | T3 formed clothing, T10 joined clothing, T14 breach clothing, T15 floor clothing |
| 42 | Compañía de Algodón | 4781.4 (4208.8) | 70/70 | T3 formed clothing, T10 joined clothing, T14 breach clothing, T15 floor clothing |
| 42 | El Gobernador | - (-) | 34/35 | T3 formed clothing, T10 joined clothing, T14 breach clothing, T15 floor clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 25 | 0 | 0 | 3 | 0 | 0.4 |
| Compañía de Algodón | 20 | 1 (ACCEPT #19) | 0 | 2 | 0 | 2.5 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 2.3 |
| **Worst** | | **1** | **0** | **3** | **0** | **2.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3981 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 1 (HIRE sastrería) | 0 | 2 | 0 | 0.9 |
| Compañía de Algodón | 21 | 1 (VOTE Minas del Chocó) | 0 | 2 | 0 | 2.9 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 4.7 |
| **Worst** | | **1** | **0** | **2** | **0** | **4.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3819 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 1 (SPY Obraje de Getsemaní) | 0 | 1 | 0 | 1.0 |
| Compañía de Algodón | 24 | 0 | 0 | 2 | 0 | 3.8 |
| El Gobernador | 16 | 1 (DISMISS Compañía de Algodón) | - | 0 | 0 | 3.1 |
| **Worst** | | **1** | **0** | **2** | **0** | **3.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3980 characters (bound 7000)
