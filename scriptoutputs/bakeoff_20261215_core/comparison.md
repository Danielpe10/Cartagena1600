# Bake-off: bakeoff_20261215_core

Seeds 2001,2002,2003 × 1 repeats · 30 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-15 21:19

Code version 7a0fcd89a7 (commit df5bbab66f51, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 3 | -42.6 (14.8) | -39.4 (24.0) | -41.0 | 100.0 | 48.0 | 5 |
| haiku-thinking | yes | 3 | 45.3 (8.2) | 78.1 (7.9) | 61.7 | 100.0 | 31.6 | 11 |
| haiku-thinking-high | yes | 3 | 45.4 (19.5) | 80.8 (22.7) | 63.1 | 100.0 | 29.6 | 10 |
| local-qwen4-35b | no | 3 | 47.9 (29.8) | 21.3 (42.1) | 34.6 | 99.0 | 33.4 | 5 |
| local-qwen4-35b-thinking | yes | 3 | 21.7 (45.4) | 72.7 (65.5) | 47.2 | 99.6 | 34.9 | 6 |
| local-qwen35-9b | no | 3 | -12.6 (35.9) | 41.9 (7.6) | 14.6 | 94.9 | 38.3 | 8 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 162 | 83.3 | 0 | 5 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 162 | 83.3 | 0 | 2 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking-high | claude-haiku-5-5 | 179 | 84.9 | 0 | 4 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| local-qwen4-35b | qwen4-35b-a3b | 218 | 87.6 | 0 | 24 | 0 | 0 | 0 | - |
| local-qwen4-35b-thinking | qwen4-35b-a3b | 205 | 86.8 | 0 | 22 | 0 | 0 | 0 | - |
| local-qwen35-9b | qwen3.5-9b | 226 | 87.6 | 1 | 36 | 0 | 1 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.143 | 0.25 | 0.00110 | 0.159 | 2.8 | 7,559 / 258 | 0.0 | 0 | 6.0 |
| haiku-thinking | 0.273 | 0.36 | 0.00206 | 0.304 | 15.7 | 7,516 / 1,872 | 0.0 | 0 | 26.6 |
| haiku-thinking-high | 0.491 | 0.36 | 0.00332 | 0.546 | 33.3 | 7,976 / 3,894 | 0.0 | 0 | 56.1 |
| local-qwen4-35b | 0.000 | 0.25 | 0.00000 | 0.000 | 27.9 | 6,556 / 392 | 26.1 | 0 | 64.7 |
| local-qwen4-35b-thinking | 0.000 | 0.25 | 0.00000 | 0.000 | 123.1 | 6,436 / 3,116 | 9.4 | 0 | 323.5 |
| local-qwen35-9b | 0.000 | 0.25 | 0.00000 | 0.000 | 28.2 | 6,321 / 481 | 12.3 | 0 | 55.0 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 3 | -41.0 [-77.5, -4.6] | -19.3 [-90.0, +51.3] | -7.0 [-7.0, -7.0] | +0.0 [+0.0, +0.0] | -27.4 [-57.9, +3.1] |
| haiku-thinking | 3 | +61.7 [+45.5, +77.9] | -16.7 [-75.9, +42.6] | -4.5 [-8.2, -0.8] | +0.0 [+0.0, +0.0] | -27.2 [-57.2, +2.8] |
| haiku-thinking-high | 3 | +63.1 [+57.5, +68.8] | -13.6 [-76.6, +49.3] | -1.2 [-14.4, +12.1] | +1.0 [-1.2, +3.2] | +0.4 [-21.1, +21.8] |
| local-qwen4-35b | 3 | +34.6 [-54.7, +123.9] | +1.3 [-60.2, +62.8] | -16.2 [-54.3, +21.9] | +5.5 [-2.3, +13.3] | -20.7 [-73.1, +31.7] |
| local-qwen4-35b-thinking | 3 | +47.2 [+11.4, +82.9] | +23.2 [-22.3, +68.6] | +5.5 [-14.2, +25.2] | +9.0 [-10.7, +28.7] | +21.5 [-33.8, +76.8] |
| local-qwen35-9b | 3 | +14.6 [-33.6, +62.9] | -19.3 [-90.0, +51.3] | -13.8 [-29.8, +2.1] | +4.5 [-3.0, +12.0] | -27.6 [-57.2, +2.0] |

## Is the difference real?

Each contestant against haiku-thinking (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 5 comparisons each interval is 99% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku | 3 | -102.7 [-201.1, -4.3] | behind, and it stands | 4 |
| haiku-thinking-high | 3 | +1.4 [-27.7, +30.5] | within noise | 154 |
| local-qwen4-35b | 3 | -27.1 [-195.7, +141.6] | within noise | 17 |
| local-qwen4-35b-thinking | 3 | -14.5 [-86.8, +57.7] | within noise | 12 |
| local-qwen35-9b | 3 | -47.1 [-131.5, +37.4] | within noise | 5 |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
