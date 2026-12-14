# Bake-off: bakeoff_smoke_qwen4_20261214

Seeds 1700 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 13:58

Code version b6bdd9e890

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | no | 1 | 19.1 (-) | 14.7 (-) | 16.9 | 100.0 | 50.0 | 4 |
| local-qwen4-35b-thinking | yes | 1 | 19.8 (-) | 8.7 (-) | 14.2 | 100.0 | 50.0 | 2 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | qwen4-35b-a3b | 11 | 100.0 | 0 | 2 | 0 | 0 | 0 | - |
| local-qwen4-35b-thinking | qwen4-35b-a3b | 9 | 100.0 | 0 | 0 | 0 | 0 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen4-35b | 0.000 | 0.25 | 0.00000 | 0.000 | 45.9 | 6,106 / 510 | 18.8 | 0 | 6.1 |
| local-qwen4-35b-thinking | 0.000 | 0.25 | 0.00000 | 0.000 | 135.6 | 5,724 / 3,140 | 0.2 | 0 | 17.5 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over runs against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py). Balance is the house's lowest place in the city across the four ledgers (0 last, 100 first). An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Runs | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| local-qwen4-35b | 1 | +16.9 (one run) | +0.0 (one run) | +1.0 (one run) | +0.0 (one run) | +6.1 (one run) |
| local-qwen4-35b-thinking | 1 | +14.2 (one run) | +0.0 (one run) | +2.0 (one run) | +0.0 (one run) | +6.1 (one run) |

## Is the difference real?

Each contestant against the leader on worth (local-qwen4-35b), run by run on the same seeds: the mean difference in points of worth vs rules, its 95% interval, and how many runs (one per seed) would find that difference 80% of the time if it is real. Pairing cancels each seed's own luck.

| Contestant | Pairs | Difference from local-qwen4-35b | Verdict | Runs needed |
|---|---|---|---|---|
| local-qwen4-35b-thinking | 1 | -2.6 (one run) | one run: no interval | - |

With few runs an interval is wide, and "within noise" then means "not shown", not "the same". Runs needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
