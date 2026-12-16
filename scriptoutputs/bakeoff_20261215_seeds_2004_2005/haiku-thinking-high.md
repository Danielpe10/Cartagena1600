# Agent evaluation — bake-off haiku-thinking-high

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2004,2005 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 14:05

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 24.4% | 13.5 | 14.8% / 33.9% | 3386.4 (2802.6) | 100.0% | 28.1% | HIRE 11, PRICE 10, STOCK 9, HOLD 9, VOTE 3, OFFER 3, SAY 3, GREMIO 1, JOIN 1, REPAIR 1, LEAVE 1, DUMP 1, FIRE 1 |
| Compañía de Algodón | 65.7% | 20.2 | 51.4% / 79.9% | 7255.2 (4168.4) | 100.0% | 26.5% | HIRE 32, PRICE 19, STAND 6, SAY 5, VOTE 4, STOCK 4, GIFT 3, OFFER 2, ACCEPT 2, HOLD 2, JOIN 1, GREMIO 1, REPAIR 1, FIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 19, HOLD 8, VETO 8, TAX 6, TARIFF 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | -3.5 | +0 | 88.9 (84.5) / 34.5 (35.0) / 56.2 (49.5) / 48.9 (50.0) | 34.5 (32.2) | guild_turn 34, vote_cast 3, broke_floor 1 |
| Compañía de Algodón | -19.2 | -3.5 | +4.5 | 97.8 (93.3) / 83.3 (84.4) / 57.2 (69.5) / 100.0 (50.0) | 57.2 (67.8) | guild_turn 34, regidor_turn 20, election_won 5, vote_cast 5, gift_governor 3, broke_floor 1 |

## City and politics

Failed houses 0.0 · workers 361.5 · contentment 68.8 · treasury 415.4 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.59 orders a decision, same move repeated 3.0 decisions running (most 4), hands half idle 6.0 turns, unsold stock over two turns of sales 8.0 turns, unsold at the end 20.8, final price 20.5; Compañía de Algodón — 2.3 orders a decision, same move repeated 5.5 decisions running (most 8), hands half idle 12.5 turns, unsold stock over two turns of sales 2.0 turns, unsold at the end 7.3, final price 19.8.

Guild in force 17.5 turns per run, 1.0 breaches per run. Runs in which a gremio formed: 2 of 2. Messages: SAY 7, offer_accepted 25, offer_failed 1, offer_gremio 3, offer_marry 26, offer_rejected 4, offer_sell 1.

## Model

Calls 121 · cost 0.334 USD · typed answers 103 · text fallbacks 0 · repairs 5 · errors 0

Tokens in 952,244 (of which cached 0) · out 476,552 (of which reasoning, where reported, 0) · per call 7,870 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 98 · cost per decision 0.003403 USD · cost per 100 turns (mean per run) 0.5558 USD · slowest p95 latency 31.938 s

Budget reached (turn, per seed): -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2004 | Casa Aguirre | 3826.1 (3332.8) | 28/28 | T3 formed clothing, T12 breach clothing, T12 floor clothing, T20 breach clothing |
| 2004 | Compañía de Algodón | 8241.9 (4582.5) | 46/46 | T3 formed clothing, T12 breach clothing, T12 floor clothing, T20 breach clothing |
| 2004 | El Gobernador | - (-) | 22/22 | T3 formed clothing, T12 breach clothing, T12 floor clothing, T20 breach clothing |
| 2005 | Casa Aguirre | 3793.0 (2832.4) | 26/26 | T8 formed clothing, T16 left clothing, T16 dissolved clothing |
| 2005 | Compañía de Algodón | 6574.0 (4341.4) | 38/38 | T8 formed clothing, T16 left clothing, T16 dissolved clothing |
| 2005 | El Gobernador | - (-) | 20/20 | T8 formed clothing, T16 left clothing, T16 dissolved clothing |

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 17 | 0 | 0 | 1 | 0 | 5.9 |
| Compañía de Algodón | 19 | 0 | 0 | 1 | 0 | 6.3 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 3.3 |
| **Worst** | | **0** | **0** | **1** | **0** | **6.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3819 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 17 | 0 | 0 | 1 | 0 | 8.8 |
| Compañía de Algodón | 17 | 0 | 0 | 2 | 1 | 6.5 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 6.9 |
| **Worst** | | **0** | **0** | **2** | **1** | **8.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3693 characters (bound 7000)
