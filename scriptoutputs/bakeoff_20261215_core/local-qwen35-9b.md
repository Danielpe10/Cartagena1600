# Agent evaluation — bake-off local-qwen35-9b

Code version `7a0fcd89a7` · provider `local` qwen3.5-9b · seeds 2001,2002,2003 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 21:19

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -12.6% | 35.9 | -34.6% / 28.8% | 2419.9 (2731.7) | 89.8% | 41.4% | PRICE 33, HIRE 30, HOLD 14, OFFER 12, SAY 12, STOCK 11, SPY 6, DUMP 5, ACCEPT 3, FIRE 1 |
| Compañía de Algodón | 41.9% | 7.6 | 33.3% / 47.7% | 5530.9 (3925.5) | 98.4% | 35.2% | HIRE 43, PRICE 37, HOLD 14, SAY 13, OFFER 12, SPY 3, STOCK 2, DUMP 1, ACCEPT 1, FIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 96.6% | - | SPEND 30, HOLD 28, SAY 20, TAX 6, (malformed) 3, VETO 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -30.7 | -19.7 | +6 | 74.1 (82.2) / 33.3 (66.7) / 0.0 (40.4) / 100.0 (50.0) | 0.0 (33.7) | guild_turn 22, spied 6, broke_floor 6 |
| Compañía de Algodón | -8 | -8 | +3 | 96.3 (94.1) / 33.3 (47.8) / 20.7 (56.7) / 81.5 (50.0) | 12.9 (34.4) | guild_turn 47, broke_floor 5, spied 3, marriage 1 |

## City and politics

Failed houses 0.0 · workers 345.0 · contentment 70.0 · treasury 929.5 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.99 orders a decision, same move repeated 6.0 decisions running (most 8), hands half idle 3.3 turns, unsold stock over two turns of sales 2.7 turns, unsold at the end 17.4, final price 17.9; Compañía de Algodón — 2.15 orders a decision, same move repeated 5.0 decisions running (most 6), hands half idle 9.3 turns, unsold stock over two turns of sales 7.0 turns, unsold at the end 38.3, final price 21.4.

Guild in force 17.7 turns per run, 3.7 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 40, offer_accepted 28, offer_buy 11, offer_failed 3, offer_gremio 6, offer_lapsed 3, offer_marry 25, offer_rejected 13, offer_sell 5.

## Model

Calls 226 · cost 0 USD · typed answers 198 · text fallbacks 1 · repairs 36 · errors 0

Tokens in 1,428,528 (of which cached 175,651) · out 108,686 (of which reasoning, where reported, 0) · per call 6,321 in

Answers cut off at the token limit 1 · refused 0

Decisions 162 · cost per decision 0.0 USD · cost per 100 turns (mean per run) 0.0 USD · slowest p95 latency 28.163 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 4444.5 (3450.8) | 40/43 | T12 formed clothing, T13 joined clothing, T23 breach clothing, T24 breach clothing |
| 2001 | Compañía de Algodón | 6025.6 (4161.9) | 47/47 | T12 formed clothing, T13 joined clothing, T23 breach clothing, T24 breach clothing |
| 2001 | El Gobernador | - (-) | 20/20 | T12 formed clothing, T13 joined clothing, T23 breach clothing, T24 breach clothing |
| 2002 | Casa Aguirre | 1874.1 (2864.3) | 24/29 | T10 formed clothing |
| 2002 | Compañía de Algodón | 5521.3 (3739.4) | 32/33 | T10 formed clothing |
| 2002 | El Gobernador | - (-) | 36/39 | T10 formed clothing |
| 2003 | Casa Aguirre | 1876.0 (2763.2) | 50/55 | T8 formed clothing, T10 joined clothing, T17 breach clothing, T18 breach clothing |
| 2003 | Compañía de Algodón | 6599.8 (4950.3) | 45/46 | T8 formed clothing, T10 joined clothing, T17 breach clothing, T18 breach clothing |
| 2003 | El Gobernador | - (-) | 29/29 | T8 formed clothing, T10 joined clothing, T17 breach clothing, T18 breach clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 21 | 1 (HIRE sastrería) | 0 | 0 | 1 | 8.1 |
| Compañía de Algodón | 20 | 0 | 0 | 1 | 0 | 9.0 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 6.2 |
| **Worst** | | **1** | **0** | **1** | **1** | **9.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3665 characters (bound 7000)

## How the cast behaved, seed 2002

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 19 | 3 (HIRE sastrería) | 0 | 0 | 0 | 6.8 |
| Compañía de Algodón | 19 | 1 (HIRE sastrería) | 0 | 0 | 0 | 7.4 |
| El Gobernador | 16 | 3 (SPEND gold_bar) | - | 0 | 0 | 8.1 |
| **Worst** | | **3** | **0** | **0** | **0** | **8.1** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3653 characters (bound 7000)

## How the cast behaved, seed 2003

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 23 | 4 (HIRE sastrería) | 0 | 1 | 0 | 5.7 |
| Compañía de Algodón | 19 | 1 (OFFER Casa Aguirre: SELL clothing a la pieza) | 0 | 0 | 0 | 6.8 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 7.5 |
| **Worst** | | **4** | **0** | **1** | **0** | **7.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3837 characters (bound 7000)
