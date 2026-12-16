# Bake-off: bakeoff_20261216_long100

Seeds 2002,2003,2004,2005 × 1 repeats · 100 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-16 18:01

Code version 7a0fcd89a7 (commit 7f686086baf1, clean)

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| haiku | no | 4 | -74.2 (38.3) | -61.0 (18.0) | -67.6 | 100.0 | 61.6 | 6 |
| haiku-thinking | yes | 4 | -8.3 (7.3) | -10.6 (21.4) | -9.4 | 100.0 | 49.5 | 9 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| haiku | claude-haiku-5-5 | 742 | 83.8 | 0 | 17 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 662 | 81.9 | 0 | 5 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| haiku | 0.693 | 0.64 | 0.00114 | 0.173 | 2.7 | 8,055 / 257 | 0.0 | 0 | 27.1 |
| haiku-thinking | 1.169 | 1.20 | 0.00218 | 0.292 | 16.9 | 8,161 / 1,901 | 0.0 | 0 | 114.2 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| haiku | 4 | -67.6 [-97.9, -37.2] | -150.5 [-225.0, -76.0] | -31.6 [-44.9, -18.4] | +0.0 [+0.0, +0.0] | -46.4 [-77.8, -15.0] |
| haiku-thinking | 4 | -9.4 [-21.3, +2.4] | -132.0 [-187.5, -76.5] | -23.5 [-35.0, -12.0] | +1.1 [-1.2, +3.4] | -40.3 [-55.0, -25.6] |

## Is the difference real?

Each contestant against haiku-thinking (named in the plan before the runs), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 1 comparison each interval is 95% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from haiku-thinking | Verdict | Seeds needed |
|---|---|---|---|---|
| haiku | 4 | -58.2 [-96.0, -20.4] | behind, and it stands | 4 |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
