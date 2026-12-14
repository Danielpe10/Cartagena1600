# Bake-off: bakeoff_smoke_20261214

Seeds 1700 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 16:59

Code version ec5fa82e16

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-llama-8b | no | 1 | 7.2 (-) | 5.8 (-) | 6.5 | 96.3 | 0.0 | 4 |
| haiku | no | 1 | 7.5 (-) | 1.0 (-) | 4.2 | 100.0 | 0.0 | 1 |
| haiku-thinking | yes | 1 | 17.0 (-) | 9.9 (-) | 13.4 | 100.0 | 50.0 | 2 |
| sonnet | no | 1 | 14.2 (-) | 4.3 (-) | 9.2 | 100.0 | 0.0 | 1 |
| sonnet-thinking | yes | 1 | 15.9 (-) | 8.8 (-) | 12.4 | 100.0 | 0.0 | 1 |
| opus-low | yes | 1 | 10.9 (-) | 10.1 (-) | 10.5 | 100.0 | 0.0 | 2 |
| grok-4.20 | no | 1 | -1.0 (-) | 11.6 (-) | 5.3 | 92.9 | 100.0 | 4 |
| grok-4.20-reasoning | yes | 1 | 29.8 (-) | 14.9 (-) | 22.4 | 93.9 | 50.0 | 4 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-llama-8b | llama-3.1-8b | 12 | 100.0 | 0 | 4 | 0 | 0 | 0 | - |
| haiku | claude-haiku-5-5 | 8 | 100.0 | 0 | 2 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| haiku-thinking | claude-haiku-5-5 | 6 | 100.0 | 0 | 0 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| sonnet | claude-sonnet-5-5 | 8 | 62.5 | 3 | 0 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| sonnet-thinking | claude-sonnet-5-5 | 7 | 85.7 | 1 | 0 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| opus-low | claude-opus-5-5 | 6 | 100.0 | 0 | 0 | 0 | 0 | 0 | output_config.format.schema: Invalid schema: Enum value 'cloth' does not match declared type '['string', 'null… |
| grok-4.20 | grok-4.20-0309-non-reasoning | 13 | 100.0 | 0 | 5 | 0 | 0 | 0 | - |
| grok-4.20-reasoning | grok-4.20-0309-reasoning | 11 | 100.0 | 0 | 2 | 0 | 0 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-llama-8b | 0.000 | 0.25 | 0.00000 | 0.000 | 17.3 | 5,803 / 515 | 61.0 | 0 | 2.9 |
| haiku | 0.007 | 0.25 | 0.00120 | 0.180 | 3.4 | 7,455 / 315 | 0.0 | 0 | 0.3 |
| haiku-thinking | 0.010 | 0.25 | 0.00175 | 0.262 | 14.2 | 7,262 / 2,043 | 0.0 | 0 | 1.1 |
| sonnet | 0.156 | 0.51 | 0.03112 | 3.890 | 6.0 | 7,558 / 434 | 0.0 | 0 | 0.6 |
| sonnet-thinking | 0.131 | 0.96 | 0.02176 | 3.263 | 4.6 | 7,599 / 345 | 0.0 | 0 | 0.5 |
| opus-low | 0.259 | 1.93 | 0.04317 | 6.476 | 8.6 | 7,270 / 704 | 0.0 | 0 | 0.8 |
| grok-4.20 | 0.092 | 0.25 | 0.01148 | 2.296 | 4.5 | 6,702 / 422 | 33.6 | 0 | 0.9 |
| grok-4.20-reasoning | 0.258 | 0.30 | 0.02870 | 6.457 | 102.4 | 6,653 / 6,618 | 19.8 | 0 | 11.8 |

## The four ledgers, against the rules

A house is judged by four ledgers (GAME_CONCEPT.md section 5), and the brief tells the model so. Each cell is the mean over seeds against the same house on its rules, with its 95% interval in brackets; a run's figure is the mean over the houses the model played, and the repeats of a seed are averaged into one figure. Caudal is worth, in %. Mando, Honra and Sombra are the engine's points for deeds (laurels.py); a house ruined by the end is remembered for nothing, 0 on all three. Balance is the house's lowest place in the city on Caudal, Mando and Honra (0 last, 100 first); Sombra, the hidden ledger, is shown beside it and not counted in it. Caudal decides the bake-off; the other columns are reported beside it. An interval that holds 0 does not tell the contestant from the rules.

| Contestant | Seeds | Caudal: worth vs rules % | Mando vs rules, points | Honra vs rules, points | Sombra vs rules, points | Balance vs rules, places |
|---|---|---|---|---|---|---|
| local-llama-8b | 1 | +6.5 (one run) | - | - | - | - |
| haiku | 1 | +4.2 (one run) | - | - | - | - |
| haiku-thinking | 1 | +13.4 (one run) | - | - | - | - |
| sonnet | 1 | +9.2 (one run) | - | - | - | - |
| sonnet-thinking | 1 | +12.4 (one run) | - | - | - | - |
| opus-low | 1 | +10.5 (one run) | - | - | - | - |
| grok-4.20 | 1 | +5.3 (one run) | - | - | - | - |
| grok-4.20-reasoning | 1 | +22.4 (one run) | - | - | - | - |

Mando, Honra, Sombra and balance were not recorded for local-llama-8b, haiku, haiku-thinking, sonnet, sonnet-thinking, opus-low, grok-4.20, grok-4.20-reasoning (sheets written before the bake-off recorded them): only a new run gives them.

## Is the difference real?

Each contestant against grok-4.20-reasoning (the leader on worth, picked from these same runs: that flatters it, so read a narrow "stands" with care, and name the reference in the plan (`--reference`) for the next sitting), seed by seed on the same seeds: the mean difference in points of worth vs rules, its interval, and how many seeds (one run each) would show that difference 80% of the time if it is real. Pairing cancels each seed's own luck. With 7 comparisons each interval is 99.29% (Bonferroni), so that a false "stands" anywhere in the table stays near one time in twenty.

| Contestant | Pairs | Difference from grok-4.20-reasoning | Verdict | Seeds needed |
|---|---|---|---|---|
| local-llama-8b | 1 | -15.9 (one run) | one run: no interval | - |
| haiku | 1 | -18.1 (one run) | one run: no interval | - |
| haiku-thinking | 1 | -8.9 (one run) | one run: no interval | - |
| sonnet | 1 | -13.1 (one run) | one run: no interval | - |
| sonnet-thinking | 1 | -10.0 (one run) | one run: no interval | - |
| opus-low | 1 | -11.9 (one run) | one run: no interval | - |
| grok-4.20 | 1 | -17.1 (one run) | one run: no interval | - |

With few seeds an interval is wide, and "within noise" then means "not shown", not "the same". Seeds needed assumes the difference and its spread seen here; it is a guide to the next sitting, not a promise.

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
