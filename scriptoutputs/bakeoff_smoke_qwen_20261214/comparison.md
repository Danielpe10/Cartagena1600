# Bake-off: bakeoff_smoke_qwen_20261214

Seeds 1700 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 12:28

Code version ca5b2bf5b3

Worth is the house's worth at the end against the same house on its rules, same seed (agent_eval.py). Spread (sd) is between runs: a difference smaller than the spread is not a difference.

## Play

| Contestant | Thinks | Runs | Casa Aguirre worth vs rules % (sd) | Compañía de Algodón worth vs rules % (sd) | Mean | Orders passed % | Forecasts right % | Longest same move |
|---|---|---|---|---|---|---|---|---|
| local-qwen35-9b | no | 1 | 3.4 (-) | 6.0 (-) | 4.7 | 100.0 | 50.0 | 2 |
| local-qwen35-9b-thinking | yes | 1 | 4.0 (-) | 0.0 (-) | 2.0 | - | - | 0 |

## Answers

| Contestant | Model that answered | Calls | Typed % | Text fallbacks | Repairs | Errors | Cut off | Refused | Schema refused |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen35-9b | qwen3.5-9b | 12 | 100.0 | 0 | 2 | 0 | 0 | 0 | - |
| local-qwen35-9b-thinking | qwen3.5-9b | 12 | 0.0 | 12 | 0 | 0 | 12 | 0 | - |

## Cost and speed

| Contestant | Cost USD | Ceiling a run | Per decision USD | Per 100 turns USD | p95 s | Tokens in / out a call | Cached % | Budget stops | Minutes |
|---|---|---|---|---|---|---|---|---|---|
| local-qwen35-9b | 0.000 | 0.25 | 0.00000 | 0.000 | 26.5 | 5,883 / 533 | 16.0 | 0 | 3.5 |
| local-qwen35-9b-thinking | 0.000 | 0.25 | - | 0.000 | 189.0 | 5,203 / 8,000 | 0.0 | 0 | 37.4 |

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
