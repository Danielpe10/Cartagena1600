# The obligado del abasto: meat probes (branch `abasto-obligado`, 2026-12-17)

Scenario `cartagena_1600`, rule-driven city, no cast. `main` = origin/main 00b070f (the simulation is unchanged
since). Measured per run: meat the town did not get ÷ what it asked (unmet/asked), mean plaza price of
`cured_meat`, and the largest change in `money_stock()` less the ledger's outside flows in any turn (drift).
Probe script: a 1586 or 1600 start, N turns, one seed; it reads `market.unmet_demand`, `town._last_demand`,
`turn_log["market"]` and the ABASTO events.

## How the design got to its form (1586 start, 100 turns, seed 1700 unless named)

| Version | unmet/asked | mean price | note |
|---|---|---|---|
| `main` | 0.048 | 6.11 | |
| obligado alone sells to the town, ask pinned to his price, ceiling 1.20 | 0.174 | 6.68 | |
| others sell after him, ceiling 1.05 | 0.091 | 7.75 | contract creeps to the ceiling |
| same, the obligado's priority switched off | 0.091 | 7.75 | the order does not matter: he is the only maker |
| same, his ask not touched (`prepare` off) | 0.048 | 6.11 | = `main`: the pinned price is the cause |
| ask capped at his price, not pinned | 0.142 | 6.22 | price fixed; supply still short |

Six seeds of the capped version: unmet 0.262 against 0.193 on `main`, price 8.05 against 7.59. On seed 42 the
butcher often had no meat ("dio 0.0"), was fined three times, forfeited, and the fines took the gold for his
livestock. So the rule-driven makers were given two gates: bid only if the house already sells the town the
duty (`supplied_by`, smoothed by `ABASTO_SUPPLY_SMOOTH`), and not while the plaza's price is over the ceiling.

## As built (both gates), against `main`

1586 start, 100 turns:

| seed | main unmet | branch unmet | main price | branch price | awards | short turns | forfeits |
|---|---|---|---|---|---|---|---|
| 1700 | 0.048 | 0.055 | 6.11 | 6.18 | 22 | 1 | 0 |
| 42 | 0.249 | 0.287 | 7.43 | 7.56 | 9 | 4 | 0 |
| 7 | 0.125 | 0.087 | 6.64 | 6.26 | 23 | 2 | 0 |
| 99 | 0.157 | 0.150 | 7.82 | 7.75 | 13 | 0 | 0 |
| 2024 | 0.398 | 0.375 | 9.71 | 9.68 | 2 | 5 | 1 |
| 314 | 0.183 | 0.181 | 7.81 | 7.93 | 12 | 2 | 0 |
| **mean** | **0.193** | **0.189** | **7.59** | **7.56** | | | |

1600 start, 80 turns:

| seed | main unmet | branch unmet | main price | branch price | awards | short turns |
|---|---|---|---|---|---|---|
| 1700 | 0.149 | 0.144 | 6.50 | 6.59 | 16 | 1 |
| 42 | 0.182 | 0.172 | 7.59 | 7.33 | 12 | 7 |
| 7 | 0.093 | 0.162 | 6.79 | 6.69 | 15 | 2 |
| 99 | 0.120 | 0.120 | 8.02 | 7.94 | 6 | 1 |
| **mean** | **0.136** | **0.150** | **7.23** | **7.14** | | |

Drift 0.0 in every run. No house failed in these probes that did not fail on `main`.

## Scorecard (six seeds, 200 turns, 1586 start)

`eval_econ_abasto-obligado.md` against `eval_econ_abasto-obligado-off.md` (the same code with `ABASTO_ON=False`,
which is `main`'s behaviour): houses failed at the end 3.83 → 3.33; contentment 0.683 → 0.684; spending ÷ asked
0.390 → 0.387; hands ÷ room 0.468 → 0.457; staples' baskets within 0.01. Level.

**Reading.** For the rule city the abasto is neutral: one maker of meat, the contract rarely binds his price, and
a maker that cannot carry the duty does not bid. What it adds is a contract for the agents to play for, and the
machinery for the next staple (bread, water) once there are rival makers.
