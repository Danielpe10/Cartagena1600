# c16-qa — branch `fleet-people`, re-check of the AMBER fixes — 2026-12-16
**Status:** AMBER — five of seven findings are fixed and every test I put a defect into now fails, but F2 and F1 are only partly fixed: on the turn a class's stake runs out, its visitors still overspend it from the residents' purse, and contentment still counts what they bought that turn.
**Level:** 3 (asked: re-check; the fix touches `c1600/systems/town.py` and `c1600/sim/engine.py`). **Round:** 2 on this topic. **Took:** about 35 min, 18:06 to 18:40 (the reverse-order suite took 22 of them).
**Looked at:** commit 50e9b12 on `fleet-people`; working tree clean (this note aside).

## Bottom line
Money is still exact on every turn I ran, the gate is clean, and the new tests catch all six defects I put back. What remains is one cause seen twice: the stake is checked only after the market has spent it. Visitors who land with a stake take their headcount share of the class's spending on that turn even when it is larger than the stake. The overdraw is down about 15 to 25 per cent, not stopped (F2), and that turn's contentment still counts their purchases (F1). Daniel's ruling on F2 (the asks below) decides the fix; it does not need another round of tests.

## Earlier findings
| # | Was | Now | How I know |
|---|---|---|---|
| F1 | Residents' contentment counted visitors' purchases | **Changed, mostly fixed.** Open on the turn a class's stake runs out (new finding R1) | run |
| F2 | Visitors kept buying after their stake was spent | **Changed, partly fixed.** They stop the turn after; the overdraw on the last turn remains (R2) | run |
| F3 | Three connections had no test | **Fixed.** `class_shares`, `needs.headcount_ratio` and the engine's fever hook each fail a `test_f3_*` test when broken | run |
| F4 | An old save on a fleet turn kept 1.8 and landed people too | **Fixed.** `test_f4_*` fails with the reset taken out; the 1bf8a60 save from turn 3 loads and runs with no unexplained money | run |
| F5 | A probe figure did not reproduce in the image | **Fixed.** The committed `where.py` re-run at 50e9b12 gives the appended turn-200 row exactly (middle 64,530, bankrupt 3) | run |
| F6 | Small statements in documents | **Fixed.** The config comment, plan §2 (briefing, contentment, buying), E45 in `DECISIONS.md`, and the class contentment in the journal (0.704 → 0.552 middle, matching `eval_econ_fleet-people-qa1.md`) | read |
| F7 | The stake counted toward the wealth boost | **Fixed.** `town.py` `consumer_demand` takes the stake out of the fullness | read |

## What I ran
All runs used the Docker image `cartagena-game:latest` (Python 3.12), on a copy of the worktree inside each container.
- Gate: `build_ontology.py --check` (up to date), `ruff check .` (all passed), `tools/golden.py` (unchanged); `test_fleet_people.py`, `test_live_run_1207.py` and `test_calendar.py`: 39 passed.
- Quick suite with the files in reverse order: 666 passed, 2 skipped, 23 deselected (22 min 5 s, beside other containers).
- Defects put back (a plugin in scratch), each run against `test_fleet_people.py` and the golden test:

| Defect | Test that now fails |
|---|---|
| `class_shares` reads `strata_fracs` | `test_f3_the_visitors_change_who_buys_each_good` (and golden) |
| `needs.headcount_ratio` counts residents only | `test_f3_the_needs_count_the_visitors` |
| The engine draws for fever but drops the outbreak | `test_f3_a_fever_the_landing_brings_runs_in_the_city` (and golden) |
| `residents_share` always 1.0 (F1 undone) | `test_f1_*` (and golden) |
| `fleet_buying` is everyone ashore (F2 undone) | `test_f2_*` (and golden) |
| The 1.8 reset in `_fleet_people` undone (F4) | `test_f4_*` |

- Money and overdraw: 60 turns each on `cartagena_1600` seeds 1700 and 42, `default` 1700 and 7, `ciudad` 3. Worst unexplained 0.0 in all, no sail cut short by the purse.
- The 1bf8a60 save from turn 3 (fleet in, 1.8) loaded with `force=True` and run 3 turns: no unexplained money.
- Re-counted the journal's QA entry against `eval_econ_fleet-people-qa1.md` (means, 19 → 22 failed, the class contentments): they agree.

## Findings
**R1 — On the turn a class's stake runs out, contentment still counts what its visitors bought (run).** `engine.py:2222` runs `town.fleet_spent()` after the market, and it sets the stake to 0. `engine.py:2392` runs `update_happiness`, which reads `residents_share` (`town.py:231`, used at `town.py:967`). By then the class's visitors are no longer "buying", so the share is 1.0, though they bought in the market that turn. Measured: I recorded the share the market saw (before `fleet_spent`) and reran contentment with it. Contentment as counted is higher by 0.01 to 0.045 on those turns: 2 turns in 60 on `cartagena_1600` seed 1700, 6 on `default` 1700, 7 on `default` 7, 10 on `ciudad` 3. Reproduce: spy `Town.fleet_spent` to store `{c: residents_share(c)}` before it runs; in `update_happiness`, when that differs from the current share, run a deepcopy with the stored share and diff `strata_happiness`. Breaks: the F1 fix, on exhaustion turns. **Direction:** take the residents' share as the market saw it (before `fleet_spent`), for example kept on the town for the turn.

**R2 — The visitors still overspend their stake on the turn it runs out (run).** `town.py:281` clamps the stake at 0; nothing limits the visitors' share of that turn's spending to what they hold. Their headcount share of the class's spending (sized by the whole class purse, residents' savings included) can be larger than their stake, and the difference is the residents' money. Paid beyond the stake over 60 turns, before → after the fix: `default` 1700 1,126 → 946; `default` 7 1,936 → 1,450; `ciudad` 3 5,021 → 3,983; `cartagena_1600` 1700 48 → 71; 42: 70. Money is conserved. The journal (QA entry) says F2 is fixed with "Now they stop buying"; that is true from the next turn only. **Direction:** cap the visitors' part of the class's buying at their stake within the turn (for example, the purse the market gives the visitors' share is the stake), or write the one-turn overshoot down as intended.

**R3 — Middle-class contentment now sits at the threshold (run, observation).** In `eval_econ_fleet-people-qa1.md` the middle class's contentment from turn 50 on is 0.552, against the 0.55 the scorecard sets for the city, and against 0.704 on `main`. The journal names it and its cause (the staples, plan step 3). Not a fault of the code; a figure Daniel should see before the pull request.

## Acknowledged
- K3/K11: old saves need `force=True` (F4 is inside that).
- K4: one cast per process; the fleet's flows did not cross worlds in round 1 and the fix adds no module state.

## Checked and sound
- `fleet_buying` changes buying only: lodging, rents and the slum index still count everyone ashore (`test_f2_*`, read).
- `consumer_fracs` still returns `strata_fracs` itself when no visitor buys.
- The `_fleet_people` reset touches only events named as the fleet, and only their `demand_mult`.
- `run_turn` did not grow (the reset is in `_fleet_people`).
- The golden file names its reason for the move.

## Not checked
- The 200-turn, six-seed scorecard was not re-run; I re-ran seed 1700's `where.py` only.
- The two-engine and `PYTHONHASHSEED` checks of round 1 were not repeated: the fix adds no module state and no random draw (read).

## Asks
- F2: when a class's visitors have spent their stake, is "they stop buying the next turn" the rule (the builder's default), or should they never spend more than their stake, even within the turn?

## Next
- Next: Bruno - the visitors' headcount share of class spending against their stake, turn by turn, on `ciudad` seed 3 (R2).

## State I left
- Scratch `_crew_scratch/tomas/` deleted; containers `qa-fleet-*` removed. Runs wrote only inside their containers.
- Nothing else written.

## About my brief
- Nothing new.
