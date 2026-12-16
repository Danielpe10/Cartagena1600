# Bake-off: bakeoff_qwen4_thinking_rec_20261214

Seeds 1700,7,42 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 21:53

Code version a6d9557149

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b-thinking | yes | 3 | 25.4 (23.0) | 11.1 (1.6) | 18.2 | 100.0 | 33.3 | 4 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b-thinking | qwen4-35b-a3b | 30 | 100.0 | 0 | 3 | 0 | 0 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b-thinking | 0.000 | 0.25 | 0.00000 | 0.000 | 144.6 | 5,642 / 3,367 | 5.6 | 0 | 53.6 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| local-qwen4-35b-thinking | 3 | +18.2 [-10.8, +47.3] | +0.0 [+0.0, +0.0] | +0.5 [-0.7, +1.7] | +0.5 [-1.7, +2.7] | +5.4 [-6.2, +16.9] |

## Is the difference real?

Each contestant against local-qwen4-35b-thinking (the leader on worth, picked from these same runs: that flatters it, so read a narrow "stands" with care, and name the reference in the plan (`--reference`) for the next sitting), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 0 comparisons each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from local-qwen4-35b-thinking | Verdict | Seeds needed |
|---|---|---|---|---|

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
