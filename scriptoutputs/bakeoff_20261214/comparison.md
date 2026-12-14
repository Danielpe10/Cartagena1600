# Bake-off: bakeoff_20261214

Seeds 1700,7,42 × 1 repeats · 30 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 14:19

Code version ec5fa82e16

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-llama-8b | no | 3 | 9.9 (84.5) | -2.8 (59.0) | 3.6 | 92.0 | 28.8 | 25 |
| haiku | no | 3 | 9.6 (44.5) | -14.6 (19.2) | -2.5 | 100.0 | 37.4 | 8 |
| haiku-thinking | yes | 3 | 46.8 (16.4) | 40.1 (25.0) | 43.5 | 100.0 | 45.0 | 8 |
| sonnet-thinking | yes | 3 | 47.0 (44.1) | 30.3 (12.8) | 38.6 | 99.5 | 36.6 | 6 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-llama-8b | llama-3.1-8b | 312 | 89.4 | 6 | 96 | 0 | 6 | 0 | - |
| haiku | claude-haiku-5-5 | 161 | 83.2 | 0 | 4 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 163 | 83.4 | 0 | 2 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| sonnet-thinking | claude-sonnet-5-5 | 173 | 72.8 | 20 | 1 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-llama-8b | 0.000 | 0.25 | 0.00000 | 0.000 | 29.1 | 6,286 / 562 | 53.5 | 0 | 85.9 |
| haiku | 0.142 | 0.15 | 0.00109 | 0.158 | 2.9 | 7,467 / 271 | 0.0 | 0 | 6.1 |
| haiku-thinking | 0.280 | 0.15 | 0.00209 | 0.311 | 15.0 | 7,701 / 1,891 | 0.0 | 0 | 26.6 |
| sonnet-thinking | 3.148 | 1.15 | 0.02498 | 3.498 | 4.6 | 7,655 / 289 | 0.0 | 0 | 9.5 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| local-llama-8b | 3 | +3.5 [-128.7, +135.8] | - | - | - | - |
| haiku | 3 | -2.5 [-64.2, +59.2] | - | - | - | - |
| haiku-thinking | 3 | +43.4 [+23.9, +63.0] | - | - | - | - |
| sonnet-thinking | 3 | +38.6 [-0.5, +77.8] | - | - | - | - |

Mando, Honra, Sombra and balance were not recorded for local-llama-8b, haiku, haiku-thinking, sonnet-thinking (sheets from before 2026-12-14): only a new run gives them.

## Is the difference real?

Each contestant against haiku-thinking (the leader on worth, picked from these same runs: that flatters it, so read a narrow "stands" with care, and name the reference in the plan (`--reference`) for the next sitting), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 3 comparisons each interval is 98.33% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| local-llama-8b | 3 | -39.9 [-240.5, +160.7] | within noise | 17 |
| haiku | 3 | -46.0 [-120.8, +28.9] | within noise | 5 |
| sonnet-thinking | 3 | -4.8 [-40.8, +31.2] | within noise | 33 |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
