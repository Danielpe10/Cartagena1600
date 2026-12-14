# Agent evaluation — bake-off haiku

Code version `ec5fa82e16` · provider `anthropic` claude-haiku-5-5 · seeds 1701,1702,1703 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 15:54

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 9.7% | 46.3 | -43.4% / 41.7% | 3381.1 (2881.3) | 100.0% | 51.2% | HOLD 22, HIRE 12, STOCK 10, SAY 7, PRICE 6, REJECT 2, ACCEPT 2 |
| Compañía de Algodón | -15.6% | 23.6 | -38.9% / 8.2% | 3188.1 (3614.2) | 100.0% | 50.0% | HIRE 26, HOLD 13, PRICE 10, SAY 4, STOCK 3, ACCEPT 1, OFFER 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 29, VETO 14, TAX 9, HOLD 4 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -28.7 | -13.3 | +0 | 80.0 (85.9) / 35.6 (55.9) / 44.1 (70.7) / 50.0 (50.0) | 23.7 (49.6) | guild_turn 20, marriage 1 |
| Compañía de Algodón | -26.7 | +5.3 | +0 | 85.9 (92.6) / 35.6 (54.1) / 46.3 (38.9) / 50.0 (50.0) | 23.7 (38.9) | guild_turn 20, marriage 1 |

## City and politics

Failed houses 0.0 · workers 311.0 · contentment 68.8 · treasury 528.0 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.32 orders a decision, same move repeated 2.0 decisions running (most 3), hands half idle 0.3 turns, unsold stock over two turns of sales 0.3 turns, unsold at the end 17.1, final price 26.1; Compañía de Algodón — 1.23 orders a decision, same move repeated 3.7 decisions running (most 4), hands half idle 13.3 turns, unsold stock over two turns of sales 0.3 turns, unsold at the end 3.9, final price 19.6.

Guild in force 6.7 turns per run, 0.0 breaches per run. Runs in which a gremio formed: 1 of 3. Messages: SAY 10, offer_accepted 25, offer_failed 2, offer_gremio 1, offer_marry 29, offer_rejected 3.

## Model

Calls 165 · cost 0.149 USD · typed answers 137 · text fallbacks 1 · repairs 5 · errors 0

Tokens in 1,257,822 (of which cached 0) · out 45,951 (of which reasoning, where reported, 0) · per call 7,623 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 132 · cost per decision 0.001127 USD · cost per 100 turns (mean per run) 0.1653 USD · slowest p95 latency 2.648 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1701 | Casa Aguirre | 1525.8 (2695.5) | 17/17 | - |
| 1701 | Compañía de Algodón | 3111.6 (3709.0) | 17/17 | - |
| 1701 | El Gobernador | - (-) | 21/21 | - |
| 1702 | Casa Aguirre | 4331.2 (3315.1) | 18/18 | - |
| 1702 | Compañía de Algodón | 2201.1 (3601.4) | 18/18 | - |
| 1702 | El Gobernador | - (-) | 14/14 | - |
| 1703 | Casa Aguirre | 5386.9 (3802.2) | 26/26 | T10 formed clothing |
| 1703 | Compañía de Algodón | 5174.6 (4783.0) | 22/22 | T10 formed clothing |
| 1703 | El Gobernador | - (-) | 21/21 | T10 formed clothing |

## How the cast behaved, seed 1701

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 2.7 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 3.3 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 2.0 |
| **Worst** | | **0** | **0** | **1** | **0** | **3.3** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3714 characters (bound 7000)

## How the cast behaved, seed 1702

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 15 | 0 | 0 | 1 | 0 | 2.0 |
| Compañía de Algodón | 16 | 0 | 0 | 1 | 0 | 3.1 |
| El Gobernador | 11 | 0 | - | 0 | 0 | 0.9 |
| **Worst** | | **0** | **0** | **1** | **0** | **3.1** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3813 characters (bound 7000)

## How the cast behaved, seed 1703

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 16 | 0 | 0 | 0 | 0 | 3.8 |
| Compañía de Algodón | 15 | 0 | 0 | 0 | 0 | 1.3 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 0.7 |
| **Worst** | | **0** | **0** | **0** | **0** | **3.8** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3890 characters (bound 7000)
