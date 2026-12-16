# Bake-off: bakeoff_smoke_20261215

Seeds 1700 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-15 09:48

Code version 7a0fcd89a7 (commit df5bbab66f51, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 1 | 13.0 (-) | 1.5 (-) | 7.2 | 100.0 | 0.0 | 1 |
| haiku-thinking | yes | 1 | 16.4 (-) | 12.1 (-) | 14.2 | 100.0 | 0.0 | 2 |
| haiku-thinking-high | yes | 1 | 16.2 (-) | 11.0 (-) | 13.6 | 100.0 | 0.0 | 2 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 8 | 100.0 | 0 | 1 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 7 | 100.0 | 0 | 1 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking-high | claude-haiku-5-5 | 7 | 100.0 | 0 | 1 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.007 | 0.25 | 0.00106 | 0.185 | 2.9 | 7,739 / 307 | 0.0 | 0 | 0.3 |
| haiku-thinking | 0.012 | 0.25 | 0.00199 | 0.298 | 15.4 | 7,452 / 1,914 | 0.0 | 0 | 1.2 |
| haiku-thinking-high | 0.017 | 0.25 | 0.00276 | 0.413 | 23.1 | 7,450 / 3,232 | 0.0 | 0 | 1.8 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 1 | +7.2 (one run) | +0.0 (one run) | +0.0 (one run) | +0.0 (one run) | +3.4 (one run) |
| haiku-thinking | 1 | +14.2 (one run) | +0.0 (one run) | +0.0 (one run) | +0.0 (one run) | +3.9 (one run) |
| haiku-thinking-high | 1 | +13.6 (one run) | +0.0 (one run) | +0.0 (one run) | +0.0 (one run) | +3.9 (one run) |

## Is the difference real?

Each contestant against haiku-thinking (the leader on worth, picked from these same runs: that flatters it, so read a narrow "stands" with care, and name the reference in the plan (`--reference`) for the next sitting), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 2 comparisons each interval is 97.5% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku | 1 | -7.0 (one run) | one run: no interval | - |
| haiku-thinking-high | 1 | -0.7 (one run) | one run: no interval | - |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
