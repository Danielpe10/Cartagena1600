# Agent evaluation — bake-off haiku-thinking

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2004,2005 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-15 13:27

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 65.2% | 17.2 | 53.0% / 77.3% | 4856.1 (2802.6) | 100.0% | 12.5% | PRICE 18, HIRE 11, STOCK 8, VOTE 3, HOLD 3, REPAIR 1, FIRE 1, OFFER 1 |
| Compañía de Algodón | 49.9% | 33.1 | 26.5% / 73.3% | 6223.9 (4168.4) | 100.0% | 33.3% | HIRE 29, PRICE 18, HOLD 5, STOCK 2, FIRE 2, GREMIO 2, VOTE 1, GIFT 1, STAND 1, JOIN 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 27, VETO 11, TAX 4, HOLD 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | +0 | -11 | +0 | 93.3 (84.5) / 35.0 (35.0) / 29.4 (49.5) / 49.5 (50.0) | 17.2 (32.2) | guild_turn 7, vote_cast 5 |
| Compañía de Algodón | -49.7 | -13.5 | +1.5 | 97.8 (93.3) / 52.8 (84.4) / 0.6 (69.5) / 75.0 (50.0) | 0.6 (67.8) | guild_turn 6, vote_cast 3, gift_governor 1 |

## City and politics

Failed houses 0.0 · workers 330.5 · contentment 70.2 · treasury 356.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.35 orders a decision, same move repeated 3.5 decisions running (most 4), hands half idle 10.0 turns, unsold stock over two turns of sales 8.5 turns, unsold at the end 3.5, final price 19.9; Compañía de Algodón — 1.74 orders a decision, same move repeated 6.0 decisions running (most 7), hands half idle 8.5 turns, unsold stock over two turns of sales 4.5 turns, unsold at the end 35.4, final price 20.6.

Guild in force 3.5 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 2. Messages: offer_accepted 24, offer_failed 1, offer_gremio 1, offer_lapsed 1, offer_marry 25.

## Model

Calls 122 · cost 0.211 USD · typed answers 104 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 930,340 (of which cached 0) · out 236,665 (of which reasoning, where reported, 0) · per call 7,626 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 101 · cost per decision 0.002093 USD · cost per 100 turns (mean per run) 0.3523 USD · slowest p95 latency 14.294 s

Budget reached (turn, per seed): -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2004 | Casa Aguirre | 5097.8 (3332.8) | 22/22 | - |
| 2004 | Compañía de Algodón | 7939.9 (4582.5) | 32/32 | - |
| 2004 | El Gobernador | - (-) | 22/22 | - |
| 2005 | Casa Aguirre | 5021.0 (2832.4) | 26/26 | T24 formed clothing, T24 joined clothing, T26 floor clothing, T28 floor clothing |
| 2005 | Compañía de Algodón | 5490.2 (4341.4) | 32/32 | T24 formed clothing, T24 joined clothing, T26 floor clothing, T28 floor clothing |
| 2005 | El Gobernador | - (-) | 22/22 | T24 formed clothing, T24 joined clothing, T26 floor clothing, T28 floor clothing |

## How the cast behaved, seed 2004

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 2 | 0 | 8.7 |
| Compañía de Algodón | 16 | 0 | 0 | 2 | 0 | 5.0 |
| El Gobernador | 16 | 0 | - | 0 | 0 | 3.1 |
| **Worst** | | **0** | **0** | **2** | **0** | **8.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3776 characters (bound 7000)

## How the cast behaved, seed 2005

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 19 | 0 | 0 | 1 | 0 | 8.4 |
| Compañía de Algodón | 20 | 0 | 0 | 1 | 0 | 6.0 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 5.3 |
| **Worst** | | **0** | **0** | **1** | **0** | **8.4** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3651 characters (bound 7000)
