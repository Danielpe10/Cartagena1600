# Agent evaluation — bake-off haiku-thinking

Code version `7a0fcd89a7` · provider `anthropic` claude-haiku-5-5 · seeds 2001 × 1 · 100 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón · 2026-12-16 18:38

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 17.0% | - | 17.0% / 17.0% | 16889.4 (13812.7) | 100.0% | 40.5% | PRICE 25, HIRE 10, VOTE 7, HOLD 5, STOCK 3, STAND 2, ACCEPT 1, GREMIO 1 |
| Compañía de Algodón | -5.7% | - | -5.7% / -5.7% | 16017.3 (17015.0) | 100.0% | 32.1% | PRICE 31, HIRE 27, FIRE 8, HOLD 4, STOCK 3, VOTE 3, SAY 2, GIFT 2, REPAIR 2, OFFER 1 |

## The four ledgers

Caudal is worth, above. Mando, Honra and Sombra are the engine's points for deeds (laurels.py), against the same house on its rules. Place is where the house stands in the city on each ledger, 0 last to 100 first; balance is its lowest place of Caudal, Mando and Honra (Sombra, the hidden ledger, is shown beside it).

| Agent | Mando vs rules | Honra vs rules | Sombra vs rules | Place: Caudal / Mando / Honra / Sombra (rules) | Balance (rules) | Deeds |
|---|---|---|---|---|---|---|
| Casa Aguirre | -140 | -82 | +0 | 100.0 (95.6) / 24.4 (82.2) / 0.0 (93.3) / 48.9 (50.0) | 0.0 (82.2) | vote_cast 16, guild_turn 3, broke_floor 3 |
| Compañía de Algodón | -11.9 | -13 | +6 | 97.8 (97.8) / 51.1 (56.7) / 2.2 (27.8) / 100.0 (50.0) | 2.2 (27.8) | vote_cast 7, guild_turn 5, gift_governor 2 |

## City and politics

Failed houses 0.0 · workers 510.0 · contentment 67.5 · treasury 1837.9 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 1.26 orders a decision, same move repeated 4.0 decisions running (most 4), hands half idle 52.0 turns, unsold stock over two turns of sales 3.0 turns, unsold at the end 0.0, final price 21.4; Compañía de Algodón — 1.51 orders a decision, same move repeated 8.0 decisions running (most 8), hands half idle 60.0 turns, unsold stock over two turns of sales 23.0 turns, unsold at the end 74.6, final price 22.0.

Guild in force 5.0 turns per run, 3.0 breaches per run. Runs in which a gremio formed: 1 of 1. Messages: SAY 2, offer_accepted 19, offer_failed 1, offer_gremio 1, offer_marry 22, offer_rejected 3.

## Model

Calls 121 · cost 0.242 USD · typed answers 101 · text fallbacks 0 · repairs 3 · errors 0

Tokens in 1,151,765 (of which cached 0) · out 253,523 (of which reasoning, where reported, 0) · per call 9,519 in

Answers cut off at the token limit 0 · refused 0 · schema refused: HTTP 400 from https://api.anthropic.com/v1/messages: {"type":"error","error":{"type":"invalid_request_error","message":"output_config.format.schema: Invalid sch

Decisions 98 · cost per decision 0.002469 USD · cost per 100 turns (mean per run) 0.2419 USD · slowest p95 latency 15.856 s

Budget reached (turn, per seed): -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 2001 | Casa Aguirre | 17217.4 (14713.7) | 64/64 | T20 formed clothing, T24 breach clothing, T25 breach clothing, T26 breach clothing |
| 2001 | Compañía de Algodón | 17024.8 (18060.5) | 88/88 | T20 formed clothing, T24 breach clothing, T25 breach clothing, T26 breach clothing |

## How the cast behaved, seed 2001

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 43 | 0 | 0 | 1 | 0 | 5.6 |
| Compañía de Algodón | 55 | 0 | 0 | 2 | 1 | 4.9 |
| **Worst** | | **0** | **0** | **2** | **1** | **5.6** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 4941 characters (bound 7000)
