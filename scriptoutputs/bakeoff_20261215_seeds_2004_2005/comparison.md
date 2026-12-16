# Bake-off: bakeoff_20261215_seeds_2004_2005

Seeds 2004,2005 × 1 repeats · 30 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-15 21:58

Code version 7a0fcd89a7 (commit df5bbab66f51, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 2 | -2.7 (77.8) | -41.5 (0.3) | -22.1 | 100.0 | 51.7 | 6 |
| haiku-thinking | yes | 2 | 65.2 (17.2) | 49.9 (33.1) | 57.5 | 100.0 | 22.9 | 7 |
| haiku-thinking-high | yes | 2 | 24.4 (13.5) | 65.7 (20.2) | 45.0 | 100.0 | 27.3 | 8 |
| local-qwen4-35b | no | 2 | 37.0 (38.1) | 28.9 (45.9) | 33.0 | 99.0 | 34.6 | 11 |
| local-qwen35-9b | no | 2 | -14.1 (42.6) | -4.1 (7.0) | -9.1 | 91.3 | 35.2 | 6 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 112 | 83.9 | 0 | 4 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 122 | 85.2 | 0 | 3 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking-high | claude-haiku-5-5 | 121 | 85.1 | 0 | 5 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| local-qwen4-35b | qwen4-35b-a3b | 154 | 88.3 | 0 | 16 | 0 | 0 | 0 | - |
| local-qwen35-9b | qwen3.5-9b | 158 | 88.6 | 0 | 31 | 0 | 0 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.098 | 0.25 | 0.00109 | 0.163 | 2.8 | 7,397 / 271 | 0.0 | 0 | 4.3 |
| haiku-thinking | 0.211 | 0.36 | 0.00209 | 0.352 | 14.3 | 7,626 / 1,940 | 0.0 | 0 | 20.6 |
| haiku-thinking-high | 0.334 | 0.36 | 0.00340 | 0.556 | 31.9 | 7,870 / 3,938 | 0.0 | 0 | 38.3 |
| local-qwen4-35b | 0.000 | 0.25 | 0.00000 | 0.000 | 29.4 | 6,634 / 414 | 26.9 | 0 | 49.2 |
| local-qwen35-9b | 0.000 | 0.25 | 0.00000 | 0.000 | 26.5 | 6,380 / 495 | 16.4 | 0 | 39.2 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 2 | -22.1 [-372.8, +328.6] | -25.0 [-215.6, +165.6] | -12.0 [-69.2, +45.2] | +0.0 [+0.0, +0.0] | -40.9 [-72.3, -9.4] |
| haiku-thinking | 2 | +57.5 [-13.9, +129.0] | -24.9 [-213.5, +163.8] | -12.2 [-167.9, +143.4] | +0.8 [-8.8, +10.3] | -41.1 [-210.8, +128.5] |
| haiku-thinking-high | 2 | +45.0 [+15.1, +74.9] | -9.6 [-165.2, +146.0] | -3.5 [-92.4, +85.4] | +2.2 [-7.3, +11.8] | -4.2 [-71.2, +62.8] |
| local-qwen4-35b | 2 | +33.0 [-2.0, +67.9] | -2.5 [-8.9, +3.9] | -28.8 [-209.8, +152.3] | +2.2 [-7.3, +11.8] | -48.9 [-119.8, +21.9] |
| local-qwen35-9b | 2 | -9.1 [-168.9, +150.7] | -25.0 [-215.6, +165.6] | -23.5 [-48.9, +1.9] | +6.8 [-2.8, +16.3] | -40.0 [-82.3, +2.2] |

## Is the difference real?

Each contestant against haiku-thinking (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 4 comparisons each interval is 98.75% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku | 2 | -79.6 [-1198.7, +1039.4] | within noise | 5 |
| haiku-thinking-high | 2 | -12.5 [-179.3, +154.2] | within noise | 5 |
| local-qwen4-35b | 2 | -24.6 [-171.0, +121.8] | within noise | 3 |
| local-qwen35-9b | 2 | -66.6 [-420.6, +287.3] | within noise | 3 |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
