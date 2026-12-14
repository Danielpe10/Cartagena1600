# Agent evaluation — bake-off grok-4.20-reasoning

Code version `ec5fa82e16` · provider `xai` grok-4.20-0309-reasoning · seeds 1700,7,42 × 1 · 30 turns · temperature default · cast: Casa Aguirre, Compañía de Algodón, El Gobernador · 2026-12-14 16:26

## Agents (mean over seeds)

| Agent | Worth vs rules | Spread (sd) | Worst / best run | Cash (rules) | Orders passed | Forecasts right | Verbs used |
|---|---|---|---|---|---|---|---|
| Casa Aguirre | -17.6% | 38.1 | -57.2% / 18.8% | 2324.1 (3320.5) | 96.4% | 32.3% | STOCK 53, PRICE 38, OFFER 32, HIRE 26, GIFT 17, STAND 16, VOTE 15, SPY 15, SAY 13, ACCEPT 4, LEAVE 4, GREMIO 4, JOIN 3, FIRE 2, PETITION 2, REJECT 2, RESOLVE 1, REPAIR 1, AYE 1 |
| Compañía de Algodón | 65.0% | 12.8 | 53.1% / 78.6% | 6484.8 (3995.1) | 99.0% | 47.2% | HIRE 61, PRICE 44, SAY 19, STAND 15, OFFER 11, VOTE 11, GIFT 11, ACCEPT 5, GREMIO 4, LEAVE 3, REPAIR 2, SPY 2, HOLD 1, RESOLVE 1, PETITION 1, JOIN 1, FIRE 1 |
| El Gobernador | - | - | - / - | - (-) | 100.0% | - | SPEND 69, TAX 22, SAY 17, HOLD 4, VETO 2, DENY 2 |

## City and politics

Failed houses 0.0 · workers 384.7 · contentment 73.3 · treasury 474.3 · largest unexplained money in a turn 0.0

Behaviour (mean per run): Casa Aguirre — 3.45 orders a decision, same move repeated 4.7 decisions running (most 7), hands half idle 9.3 turns, unsold stock over two turns of sales 5.3 turns, unsold at the end 35.6, final price 17.5; Compañía de Algodón — 3.18 orders a decision, same move repeated 10.0 decisions running (most 11), hands half idle 7.7 turns, unsold stock over two turns of sales 4.7 turns, unsold at the end 40.2, final price 17.9.

Guild in force 15.7 turns per run, 0.7 breaches per run. Runs in which a gremio formed: 3 of 3. Messages: SAY 47, offer_accepted 44, offer_buy 18, offer_failed 3, offer_gremio 22, offer_marry 42, offer_rejected 33.

## Model

Calls 236 · cost 5.956 USD · typed answers 209 · text fallbacks 0 · repairs 34 · errors 0

Tokens in 1,693,369 (of which cached 215,040) · out 1,626,166 (of which reasoning, where reported, 1,523,811) · per call 7,175 in

Answers cut off at the token limit 0 · refused 0

Decisions 175 · cost per decision 0.034036 USD · cost per 100 turns (mean per run) 6.6182 USD · slowest p95 latency 85.843 s

Budget reached (turn, per seed): -, -, -

## Per seed

| Seed | Agent | Worth (rules) | Orders passed | Gremio events |
|---|---|---|---|---|
| 1700 | Casa Aguirre | 1650.2 (3855.8) | 72/72 | T4 formed clothing, T4 joined clothing, T8 floor clothing, T9 left clothing |
| 1700 | Compañía de Algodón | 7235.1 (4427.8) | 55/55 | T4 formed clothing, T4 joined clothing, T8 floor clothing, T9 left clothing |
| 1700 | El Gobernador | - (-) | 30/30 | T4 formed clothing, T4 joined clothing, T8 floor clothing, T9 left clothing |
| 7 | Casa Aguirre | 2852.4 (3330.1) | 90/94 | T2 formed clothing, T3 floor clothing, T6 joined clothing, T9 left clothing |
| 7 | Compañía de Algodón | 7393.2 (4140.4) | 85/87 | T2 formed clothing, T3 floor clothing, T6 joined clothing, T9 left clothing |
| 7 | El Gobernador | - (-) | 47/47 | T2 formed clothing, T3 floor clothing, T6 joined clothing, T9 left clothing |
| 42 | Casa Aguirre | 4744.3 (3994.7) | 78/83 | T9 formed clothing, T15 breach clothing, T16 breach clothing, T16 left clothing |
| 42 | Compañía de Algodón | 6444.7 (4208.8) | 54/54 | T9 formed clothing, T15 breach clothing, T16 breach clothing, T16 left clothing |
| 42 | El Gobernador | - (-) | 39/39 | T9 formed clothing, T15 breach clothing, T16 breach clothing, T16 left clothing |

## How the cast behaved, seed 1700

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 22 | 0 | 0 | 1 | 0 | 5.5 |
| Compañía de Algodón | 20 | 0 | 0 | 1 | 0 | 4.5 |
| El Gobernador | 12 | 0 | - | 0 | 0 | 7.5 |
| **Worst** | | **0** | **0** | **1** | **0** | **7.5** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3780 characters (bound 7000)

## How the cast behaved, seed 7

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 26 | 1 (HIRE sastrería) | 0 | 2 | 1 | 5.0 |
| Compañía de Algodón | 23 | 1 (GREMIO clothing) | 0 | 1 | 0 | 5.2 |
| El Gobernador | 16 | 0 | - | 0 | 0 | 6.2 |
| **Worst** | | **1** | **0** | **2** | **1** | **6.2** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3981 characters (bound 7000)

## How the cast behaved, seed 42

| House | Decisions | Longest run of one order refused | Orders with no hands at work (not rebuilding) | Longest run of price cuts with takings not rising | Hire undone by dismiss (or reverse) within 2 turns | Plans written per ten decisions |
|---|---|---|---|---|---|---|
| Casa Aguirre | 24 | 1 (HIRE sastrería) | 0 | 1 | 0 | 5.0 |
| Compañía de Algodón | 17 | 0 | 0 | 1 | 0 | 6.5 |
| El Gobernador | 15 | 0 | - | 0 | 0 | 8.7 |
| **Worst** | | **1** | **0** | **1** | **0** | **8.7** |
| Target | | 2 or less | 2 or less | 3 or less | 0 | 2.0 or less |

Memory page, mean length: 3750 characters (bound 7000)
