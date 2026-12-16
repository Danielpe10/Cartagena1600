# Agent evaluation — bake-off local-qwen4-35b

Code version `7a0fcd89a7` · provider `local` qwen4-35b-a3b · seeds 2004,2005 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 13:52

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 37.0% | 38.1 | 10.0% / 63.9% | 3845.1 (2802.6) | 98.5% | 42.5% | PRICE 30, SAY 28, STOCK 25, OFFER 18, HIRE 13, STAND 5, GREMIO 4, VOTE 4, ACCEPT 3, REPAIR 3, NAY 1, TASA 1 |
| Compañía de Algodón | 28.9% | 45.9 | -3.5% / 61.4% | 5355.4 (4168.4) | 98.6% | 26.8% | PRICE 34, SAY 26, HIRE 25, STOCK 18, OFFER 10, STAND 8, PETITION 5, VOTE 5, SPY 3, DUMP 3, ACCEPT 3, REJECT 2, REPAY 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SAY 24, SPEND 21, VETO 10, TAX 4, DENY 4, HOLD 3 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +17 | -26 | +0 | 91.2 (84.5) / 74.4 (35.0) / 1.1 (49.5) / 48.9 (50.0) | 1.1 (32.2) | guild_turn 39, broke_floor 6, alcalde_turn 4, regidor_turn 4, election_won 2, vote_cast 2, motion_voted 1, motion_carried 1 |
| Compañía de Algodón | -22 | -31.5 | +4.5 | 93.3 (93.3) / 61.7 (84.4) / 1.1 (69.5) / 100.0 (50.0) | 1.1 (67.8) | guild_turn 22, alcalde_turn 8, regidor_turn 8, vote_cast 6, broke_floor 6, election_won 4, spied 3, debt_paid 1 |

## City and politics

Failed houses 0.0 · workers 352.5 · contentment 66.6 · treasury 965.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.93 orders a decision, same move repeated 4.0 decisions running (most 5), hands half idle 4.5 turns, unsold stock over two turns of sales 4.0 turns, unsold at the end 23.2, final price 21.8; Compañía de Algodón — 3.17 orders a decision, same move repeated 8.0 decisions running (most 11), hands half idle 11.5 turns, unsold stock over two turns of sales 6.0 turns, unsold at the end 34.6, final price 20.4.

Guild in force 23.5 turns per run, 6.0 breaches per run. Runs in which a gremio formed: 2 of 2. Messages: SAY 74, offer_accepted 25, offer_buy 17, offer_failed 5, offer_gremio 6, offer_loan 1, offer_marry 26, offer_rejected 22, offer_sell 2.

## Model

Calls 154 · cost 0 USD · typed answers 136 · text fallbacks 0 · repairs 16 · errors 0

Tokens in 1,021,690 (of which cached 275,305) · out 63,778 (of which reasoning, where reported, 0) · per call 6,634 in

Answers cut off at the token limit 0 · refused 0

Decisions 120 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 29.445 s

Budget reached (turn, per seed): -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2004 | Casa Aguirre | 3665.7 (3332.8) | 62/64 | T4 formed clothing, T23 breach clothing, T24 breach clothing, T25 breach clothing |
| 2004 | Compañía de Algodón | 7397.6 (4582.5) | 63/63 | T4 formed clothing, T23 breach clothing, T24 breach clothing, T25 breach clothing |
| 2004 | El Gobernador | - (-) | 34/34 | T4 formed clothing, T23 breach clothing, T24 breach clothing, T25 breach clothing |
| 2005 | Casa Aguirre | 4642.8 (2832.4) | 71/71 | T3 formed clothing, T8 joined clothing, T22 breach clothing, T23 floor clothing |
| 2005 | Compañía de Algodón | 4189.5 (4341.4) | 79/81 | T3 formed clothing, T8 joined clothing, T22 breach clothing, T23 floor clothing |
| 2005 | El Gobernador | - (-) | 32/32 | T3 formed clothing, T8 joined clothing, T22 breach clothing, T23 floor clothing |

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 1 (VOTE El Gobernador) | 0 | 1 | 0 | 3.0 |
| Compañía de Algodón | 21 | 0 | 0 | 1 | 0 | 2.9 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 4.0 |
| **Worst** | | **1** | **0** | **1** | **0** | **4.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4100 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 0 | 0 | 1 | 0 | 1.3 |
| Compañía de Algodón | 24 | 1 (ACCEPT #43) | 0 | 2 | 0 | 2.5 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 2.1 |
| **Worst** | | **1** | **0** | **2** | **0** | **2.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4109 characters (bound 7000)
