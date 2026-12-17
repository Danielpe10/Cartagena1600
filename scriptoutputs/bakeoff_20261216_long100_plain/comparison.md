# Bake-off: bakeoff_20261216_long100_plain

Seeds 2001 × 1 repeats · 100 turns · cast Casa Aguirre,Compania de Algodon · written 2026-12-16 21:01

Code version e95d207d86 (commit 52a59e4cf08e, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku-thinking | yes | 1 | 14.8 (-) | 29.7 (-) | 22.2 | 100.0 | 45.0 | 9 |
| haiku-thinking-plain | yes | 1 | -5.7 (-) | -18.6 (-) | -12.2 | 100.0 | 53.4 | 5 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku-thinking | claude-haiku-5-5 | 118 | 83.1 | 0 | 3 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking-plain | claude-haiku-5-5 | 119 | 83.2 | 0 | 3 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku-thinking | 0.231 | 1.20 | 0.00243 | 0.231 | 17.0 | 9,287 / 2,054 | 0.0 | 0 | 24.2 |
| haiku-thinking-plain | 0.231 | 1.20 | 0.00240 | 0.231 | 17.9 | 9,197 / 2,037 | 0.0 | 0 | 23.7 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku-thinking | 1 | +22.2 (one run) | -51.0 (one run) | -33.0 (one run) | +3.0 (one run) | -53.9 (one run) |
| haiku-thinking-plain | 1 | -12.2 (one run) | -76.0 (one run) | -37.5 (one run) | +1.5 (one run) | -53.9 (one run) |

## Is the difference real?

Each contestant against haiku-thinking (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 1 comparison each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku-thinking-plain | 1 | -34.4 (one run) | one run: no interval | - |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
