# Bake-off: bakeoff_20261215_long100

Seeds 2001 × 1 repeats · 100 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-16 10:59

Code version 7a0fcd89a7 (commit 21910c31a826, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 1 | 10.3 (-) | -67.6 (-) | -28.6 | 100.0 | 63.1 | 5 |
| haiku-thinking | yes | 1 | -10.4 (-) | 4.2 (-) | -3.1 | 100.0 | 52.5 | 4 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 177 | 83.1 | 0 | 5 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 182 | 83.5 | 0 | 3 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.166 | 0.64 | 0.00117 | 0.166 | 2.6 | 8,113 / 257 | 0.0 | 0 | 6.2 |
| haiku-thinking | 0.324 | 1.20 | 0.00217 | 0.324 | 15.2 | 8,160 / 1,926 | 0.0 | 0 | 30.6 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 1 | -28.6 (one run) | -76.0 (one run) | +0.0 (one run) | +0.0 (one run) | -28.3 (one run) |
| haiku-thinking | 1 | -3.1 (one run) | -76.0 (one run) | -41.5 (one run) | +0.0 (one run) | -53.9 (one run) |

## Is the difference real?

Each contestant against haiku-thinking (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 1 comparison each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku | 1 | -25.5 (one run) | one run: no interval | - |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
