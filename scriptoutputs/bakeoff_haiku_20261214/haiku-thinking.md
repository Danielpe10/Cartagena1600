# Agent evaluation — bake-off haiku-thinking

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1701,1702,1703 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 16:19

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 22.0% | 17.1 | 2.5% / 34.0% | 3823.2 (2881.3) | 100.0% | 45.2% | PRICE 20, HIRE 17, STOCK 10, VOTE 5, HOLD 5, STAND 5, ACCEPT 1, OFFER 1 |
| Compañía de Algodón | 73.0% | 37.7 | 39.2% / 113.7% | 6465.3 (3614.2) | 100.0% | 45.0% | HIRE 36, PRICE 27, VOTE 7, STAND 6, STOCK 2, FIRE 1, HOLD 1, JOIN 1, REPAIR 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 31, VETO 14, HOLD 10, TAX 5, TARIFF 2 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -24.7 | -14.7 | +0 | 88.9 (85.9) / 47.4 (55.9) / 30.0 (70.7) / 50.0 (50.0) | 12.6 (49.6) | vote_cast 8, guild_turn 8, regidor_turn 4, marriage 1, election_won 1 |
| Compañía de Algodón | -18.7 | -1.7 | +0 | 97.1 (92.6) / 50.0 (54.1) / 18.9 (38.9) / 50.0 (50.0) | 13.3 (38.9) | vote_cast 12, regidor_turn 8, guild_turn 7, election_won 2 |

## City and politics

Failed houses 0.0 · workers 333.7 · contentment 66.4 · treasury 322.5 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.43 orders a decision, same move repeated 3.0 decisions running (most 4), hands half idle 1.7 turns, unsold stock over two turns of sales 4.7 turns, unsold at the end 10.7, final price 21.1; Compañía de Algodón — 1.91 orders a decision, same move repeated 6.0 decisions running (most 8), hands half idle 6.3 turns, unsold stock over two turns of sales 0.7 turns, unsold at the end 20.6, final price 22.0.

Guild in force 2.7 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 3. Messages: offer_accepted 26, offer_failed 2, offer_gremio 1, offer_lapsed 1, offer_marry 30, offer_rejected 2.

## Model

Calls 158 · cost 0.261 USD · typed answers 131 · text fallbacks 0 · repairs 1 · errors 0

Tokens in 1,176,020 (of which cached 0) · out 287,061 (of which reasoning, where reported, 0) · per call 7,443 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 130 · cost per decision 0.002009 USD · cost per 100 turns (mean per run) 0.2901 USD · slowest p95 latency 13.595 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1701 | Casa Aguirre | 2762.6 (2695.5) | 20/20 | T23 formed clothing, T23 joined clothing |
| 1701 | Compañía de Algodón | 7924.4 (3709.0) | 27/27 | T23 formed clothing, T23 joined clothing |
| 1701 | El Gobernador | - (-) | 25/25 | T23 formed clothing, T23 joined clothing |
| 1702 | Casa Aguirre | 4441.0 (3315.1) | 25/25 | - |
| 1702 | Compañía de Algodón | 5986.3 (3601.4) | 27/27 | - |
| 1702 | El Gobernador | - (-) | 19/19 | - |
| 1703 | Casa Aguirre | 4926.8 (3802.2) | 22/22 | - |
| 1703 | Compañía de Algodón | 6656.4 (4783.0) | 34/34 | - |
| 1703 | El Gobernador | - (-) | 18/18 | - |

## How the cast behaved, seed 1701

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 0 | 0 | 6.7 |
| Compañía de Algodón | 15 | 0 | 0 | 2 | 1 | 5.3 |
| El Gobernador | 16 | 0 | - | 0 | 0 | 4.4 |
| **Worst** | | **0** | **0** | **2** | **1** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3749 characters (bound 7000)

## How the cast behaved, seed 1702

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 14 | 0 | 0 | 1 | 0 | 6.4 |
| Compañía de Algodón | 13 | 0 | 0 | 1 | 0 | 8.5 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **1** | **0** | **8.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3649 characters (bound 7000)

## How the cast behaved, seed 1703

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 1 | 0 | 7.5 |
| Compañía de Algodón | 15 | 0 | 0 | 1 | 0 | 8.0 |
| El Gobernador | 13 | 0 | - | 0 | 0 | 5.4 |
| **Worst** | | **0** | **0** | **1** | **0** | **8.0** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3889 characters (bound 7000)
