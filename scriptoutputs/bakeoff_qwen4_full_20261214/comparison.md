# Bake-off: bakeoff_qwen4_full_20261214

Seeds 1700,7,42 × 1 repeats · 30 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 15:55

Code version b6bdd9e890

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | no | 3 | 39.4 (16.7) | 10.0 (19.2) | 24.7 | 98.7 | 34.3 | 5 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | qwen4-35b-a3b | 214 | 87.4 | 0 | 24 | 0 | 0 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | 0.000 | 0.25 | 0.00000 | 0.000 | 47.1 | 6,528 / 393 | 12.4 | 0 | 110.0 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city across the four ledgers (0 last, 100 first). An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| local-qwen4-35b | 3 | +24.7 [-18.5, +67.9] | -16.9 [-96.3, +62.5] | -23.0 [-64.7, +18.7] | +10.0 [-3.0, +23.0] | -34.1 [-52.5, -15.7] |

## Is the difference real?

Each contestant against local-qwen4-35b (the leader on worth, picked from these same runs: that flatters it, so read a narrow "stands" with care, and name the reference in the plan (`--reference`) for the next sitting), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 0 comparisons each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from local-qwen4-35b | Verdict | Seeds needed |
|---|---|---|---|---|

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.

**Note added after the run (2026-12-14): balance.** This run began before ruling A28 (DECISIONS.md) was committed, and its sheet counted balance as the lowest place over all four ledgers, Sombra included; the balance column above is that rule's. By A28, the lowest place on Caudal, Mando and Honra, recomputed from the places the sheet stored, Qwen4's balance against the rules is -44.5 [-90.4, +1.5]: within noise. A rebuild of this file keeps the stored figures. See docs/TOKEN_ECONOMY.md section 8.
