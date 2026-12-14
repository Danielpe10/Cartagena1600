# Agent evaluation — bake-off local-qwen4-35b

Code version `b6bdd9e890` · provider `local` qwen4-35b-a3b · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 15:55

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 39.4% | 16.7 | 26.3% / 58.2% | 4525.1 (3320.5) | 97.2% | 30.9% | SAY 36, PRICE 34, STOCK 28, HIRE 20, OFFER 18, STAND 9, VOTE 8, SPY 7, DUMP 4, GIFT 4, JOIN 2, PETITION 2, PROBANZA 1, REPAIR 1, DENOUNCE 1, (malformed) 1, RESOLVE 1 |
| Compañía de Algodón | 10.0% | 19.2 | -5.7% / 31.4% | 4392.1 (3995.1) | 98.9% | 37.7% | SAY 51, PRICE 37, HIRE 23, STOCK 23, STAND 16, OFFER 9, VOTE 9, SMUGGLE 4, DUMP 3, GIFT 2, REPAIR 2, GREMIO 2, FIRE 1, SPY 1, ACCEPT 1, AYE 1, TASA 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 55, SAY 42, TAX 16, HOLD 5, TARIFF 2, VETO 2, FINE 1, INQUIRE 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of the four.

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -9.5 | -31.3 | +10.3 | 96.3 (89.6) / 78.5 (67.0) / 0.7 (63.3) / 99.3 (50.0) | 0.7 (43.3) | guild_turn 44, regidor_turn 16, vote_cast 10, broke_floor 9, spied 6, election_won 4, gift_governor 3, petition_granted 2, denounced 1, debt_paid 1, motion_carried 1 |
| Compañía de Algodón | -24.4 | -14.7 | +9.7 | 93.3 (95.6) / 77.8 (87.0) / 28.9 (55.2) / 82.2 (50.0) | 17.0 (42.6) | guild_turn 50, regidor_turn 26, election_won 8, vote_cast 8, broke_floor 6, smuggled 4, debt_paid 2, gift_governor 2, unseated 1, caught 1, convicted 1, spied 1, marriage 1, motion_voted 1, motion_carried 1 |

## City and politics

Failed houses 0.0 · workers 316.0 · contentment 65.6 · treasury 735.1 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 2.81 orders a decision, same move repeated 3.0 decisions running (most 3), hands half idle 8.0 turns, unsold stock over two turns of sales 8.0 turns, unsold at the end 35.5, final price 26.3; Compañía de Algodón — 3.1 orders a decision, same move repeated 4.0 decisions running (most 5), hands half idle 6.0 turns, unsold stock over two turns of sales 4.3 turns, unsold at the end 10.2, final price 23.7.

Guild in force 21.3 turns per run, 5.0 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 124, offer_accepted 31, offer_buy 15, offer_failed 5, offer_gremio 6, offer_marry 40, offer_rejected 26, offer_sell 2.

## Model

Calls 214 · cost 0 USD · typed answers 187 · text fallbacks 0 · repairs 24 · errors 0

Tokens in 1,396,994 (of which cached 173,738) · out 84,080 (of which reasoning, where reported, 0) · per call 6,528 in

Answers cut off at the token limit 0 · refused 0

Decisions 163 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 47.102 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 4871.0 (3855.8) | 68/68 | T6 formed clothing, T6 joined clothing, T13 breach clothing, T18 breach clothing |
| 1700 | Compañía de Algodón | 4622.4 (4427.8) | 61/61 | T6 formed clothing, T6 joined clothing, T13 breach clothing, T18 breach clothing |
| 1700 | El Gobernador | - (-) | 36/36 | T6 formed clothing, T6 joined clothing, T13 breach clothing, T18 breach clothing |
| 7 | Casa Aguirre | 4456.7 (3330.1) | 51/53 | T5 formed clothing, T7 joined clothing, T8 breach clothing, T9 breach clothing |
| 7 | Compañía de Algodón | 3902.4 (4140.4) | 68/69 | T5 formed clothing, T7 joined clothing, T8 breach clothing, T9 breach clothing |
| 7 | El Gobernador | - (-) | 41/41 | T5 formed clothing, T7 joined clothing, T8 breach clothing, T9 breach clothing |
| 42 | Casa Aguirre | 6320.9 (3994.7) | 57/60 | T3 formed clothing, T17 breach clothing, T18 breach clothing, T29 breach clothing |
| 42 | Compañía de Algodón | 5531.7 (4208.8) | 58/59 | T3 formed clothing, T17 breach clothing, T18 breach clothing, T29 breach clothing |
| 42 | El Gobernador | - (-) | 47/47 | T3 formed clothing, T17 breach clothing, T18 breach clothing, T29 breach clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 21 | 0 | 0 | 1 | 0 | 3.3 |
| Compañía de Algodón | 19 | 0 | 0 | 1 | 0 | 1.6 |
| El Gobernador | 11 | 0 | - | 0 | 0 | 0.9 |
| **Worst** | | **0** | **0** | **1** | **0** | **3.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4085 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 1 (VOTE Obraje de Getsemaní) | 0 | 1 | 0 | 1.0 |
| Compañía de Algodón | 21 | 1 (VOTE Obraje de Getsemaní) | 0 | 1 | 1 | 1.9 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 2.9 |
| **Worst** | | **1** | **0** | **1** | **1** | **2.9** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4005 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 22 | 1 (HIRE sastrería) | 0 | 1 | 0 | 0.9 |
| Compañía de Algodón | 20 | 1 (GREMIO clothing) | 0 | 0 | 0 | 0.5 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 3.3 |
| **Worst** | | **1** | **0** | **1** | **0** | **3.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3907 characters (bound 7000)
