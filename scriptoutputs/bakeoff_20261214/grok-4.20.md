# Agent evaluation — bake-off grok-4.20

Code version `ec5fa82e16` · provider `xai` grok-4.20-0309-non-reasoning · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 12:34

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | 11.5% | 36.7 | -27.8% / 44.8% | 3664.5 (3320.5) | 93.3% | 41.4% | STOCK 56, PRICE 42, HIRE 39, OFFER 27, GIFT 17, SAY 8, VOTE 6, STAND 2, FIRE 2, GREMIO 2, ACCEPT 2, HOLD 2, JOIN 1 |
| Compañía de Algodón | 41.7% | 22.2 | 20.4% / 64.7% | 5572.9 (3995.1) | 91.6% | 39.6% | STOCK 68, HIRE 47, PRICE 43, OFFER 19, VOTE 7, STAND 5, ACCEPT 3, SAY 2, GREMIO 1, (malformed) 1, HOLD 1 |
| El Gobernador | - | - | - / - | - (-) | 99.2% | - | SPEND 115, TAX 12, SAY 5, VETO 1 |

## City and politics

Failed houses 0.0 · workers 353.7 · contentment 66.9 · treasury 595.2 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.1 orders a decision, same move repeated 10.0 decisions running (most 13), hands half idle 7.7 turns, unsold stock over two turns of sales 3.0 turns, unsold at the end 28.5, final price 22.1; Compañía de Algodón — 3.23 orders a decision, same move repeated 12.0 decisions running (most 14), hands half idle 8.0 turns, unsold stock over two turns of sales 7.7 turns, unsold at the end 53.9, final price 17.8.

Guild in force 23.7 turns per run, 5.3 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 14, offer_accepted 43, offer_buy 17, offer_failed 4, offer_gremio 15, offer_marry 40, offer_rejected 25.

## Model

Calls 251 · cost 2.063 USD · typed answers 224 · text fallbacks 0 · repairs 57 · errors 0

Tokens in 1,805,293 (of which cached 419,328) · out 98,711 (of which reasoning, where reported, 0) · per call 7,192 in

Answers cut off at the token limit 0 · refused 0

Decisions 167 · cost per decision 0.012354 USD · cost per 100 turns (mean per run) 2.2923 USD · slowest p95 latency 5.117 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 4533.7 (3855.8) | 101/106 | T4 formed clothing, T4 joined clothing, T6 breach clothing, T7 breach clothing |
| 1700 | Compañía de Algodón | 5330.5 (4427.8) | 76/89 | T4 formed clothing, T4 joined clothing, T6 breach clothing, T7 breach clothing |
| 1700 | El Gobernador | - (-) | 47/47 | T4 formed clothing, T4 joined clothing, T6 breach clothing, T7 breach clothing |
| 7 | Casa Aguirre | 2403.8 (3330.1) | 53/59 | T8 formed clothing, T9 joined clothing, T21 breach clothing, T22 breach clothing |
| 7 | Compañía de Algodón | 6820.3 (4140.4) | 63/66 | T8 formed clothing, T9 joined clothing, T21 breach clothing, T22 breach clothing |
| 7 | El Gobernador | - (-) | 44/45 | T8 formed clothing, T9 joined clothing, T21 breach clothing, T22 breach clothing |
| 42 | Casa Aguirre | 5785.1 (3994.7) | 41/44 | T4 formed clothing, T5 joined clothing, T22 breach clothing, T23 breach clothing |
| 42 | Compañía de Algodón | 5887.1 (4208.8) | 47/48 | T4 formed clothing, T5 joined clothing, T22 breach clothing, T23 breach clothing |
| 42 | El Gobernador | - (-) | 41/41 | T4 formed clothing, T5 joined clothing, T22 breach clothing, T23 breach clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 27 | 4 (HIRE sastrería) | 0 | 2 | 0 | 6.7 |
| Compañía de Algodón | 24 | 4 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 2 | 0 | 4.6 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 5.0 |
| **Worst** | | **4** | **0** | **2** | **0** | **6.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3829 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 20 | 2 (HIRE sastrería) | 0 | 1 | 1 | 8.0 |
| Compañía de Algodón | 20 | 3 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 2 | 0 | 7.0 |
| El Gobernador | 15 | 1 (SPEND patrols) | - | 0 | 0 | 8.7 |
| **Worst** | | **3** | **0** | **2** | **1** | **8.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3941 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 17 | 2 (HIRE sastrería) | 0 | 2 | 0 | 5.9 |
| Compañía de Algodón | 16 | 1 (OFFER Obraje de Getsemaní: GREMIO clothing postura) | 0 | 3 | 0 | 6.2 |
| El Gobernador | 14 | 0 | - | 0 | 0 | 5.7 |
| **Worst** | | **2** | **0** | **3** | **0** | **6.2** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3892 characters (bound 7000)
