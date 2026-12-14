# Bake-off: bakeoff_haiku_20261214

Seeds 1701,1702,1703 × 1 repeats · 30 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 16:19

Code version ec5fa82e16

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 3 | 9.7 (46.3) | -15.6 (23.6) | -3.0 | 100.0 | 50.6 | 4 |
| haiku-thinking | yes | 3 | 22.0 (17.1) | 73.0 (37.7) | 47.5 | 100.0 | 45.1 | 8 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 165 | 83.0 | 1 | 5 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 158 | 82.9 | 0 | 1 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.149 | 0.25 | 0.00113 | 0.165 | 2.6 | 7,623 / 278 | 0.0 | 0 | 6.3 |
| haiku-thinking | 0.261 | 0.36 | 0.00201 | 0.290 | 13.6 | 7,443 / 1,817 | 0.0 | 0 | 24.8 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 3 | -3.0 [-71.0, +65.0] | -27.7 [-87.3, +32.0] | -4.0 [-38.2, +30.2] | +0.0 [+0.0, +0.0] | -20.5 [-61.7, +20.7] |
| haiku-thinking | 3 | +47.5 [+17.6, +77.5] | -21.7 [-69.6, +26.3] | -8.2 [-17.0, +0.6] | +0.0 [+0.0, +0.0] | -31.3 [-121.9, +59.3] |

## Is the difference real?

Each contestant against haiku (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 1 comparisons each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku-thinking | 3 | +50.5 [-47.2, +148.2] | within noise | 7 |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
