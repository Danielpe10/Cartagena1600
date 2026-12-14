# Bake-off: bakeoff_smoke_20261214

Seeds 1700 × 1 repeats · 4 turns · cast Casa Aguirre,Compania de Algodon,El Gobernador · written 2026-12-14 12:30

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

Schema refused: the first HTTP 400 or 422 of the run, after which no schema is sent. The brain files any such answer there, whatever its cause (a bad thinking or effort setting too); read the sheet's own line.

A run that reached its ceiling finished on the free offline writer, so its play is not all the model's. Each contestant's own sheet, with every seed, is in this folder (<name>.md); its console output is <name>.log.
