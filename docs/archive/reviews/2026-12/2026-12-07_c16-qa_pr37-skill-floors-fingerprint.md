# c16-qa — PR #37 (skill floors in config; options fingerprint sees the player's orders, routes and ships) — 2026-12-07
**Status:** AMBER — the claims hold in every case tried, but the new test passes with half the fix removed, and the new docstring says something false about the gated routes.
**Looked at:** commit 6731007 on `skill-floors-config` (one commit on `main` 5942d41); main working tree clean except the untracked `scriptoutputs/`. All runs in exported trees (`git archive` of 6731007 and of 5942d41) under `_crew_scratch/tomas/`.

## Bottom line
The fix works. In the old tree, a sell floor set or cancelled, or a route added or cancelled, between two `options()` calls gives a stale table. In the new tree all of them give the fresh table. The key stays the same while nothing changes (no pickle on the second call), and the fingerprint costs about 1-1.6 ms, about 0.1% of one `options()`. Before merging, two things should change. The test should cover the standing sell (and the standing buy), because a fingerprint without them still passes. The docstring should stop saying the gated routes record no decision.

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`, in the exported tree of 6731007.
- `tools/build_ontology.py --check`: up to date. `ruff check .`: all passed. `tools/golden.py`: "golden run unchanged" (9 s).
- `pytest tests/test_options_and_wake.py -q -p no:cacheprovider`: 10 passed (28 s). The same file with its tests in reverse order: 10 passed (21 s). The full suite was not run, as the caller asked.
- Probe `_crew_scratch/tomas/probe.py` on both trees (cartagena_1600 and default, seed 1700). It adds the player, gives it 5,000 more gold, runs 3 turns, posts a standing buy for clothing (Casa Aguirre's good) and runs one more turn. Then:
  - P1: `options()` twice, with `pickle.dumps` counted.
  - P2/P3: each change made between two `options(e, "Casa Aguirre")` calls, and the second table compared with one computed from an empty `_PROJ`.

| change between calls (cartagena_1600) | key moved old / new | second table fresh old / new | table really changed |
|---|---|---|---|
| nothing (P1) | no / no; 0 pickles on the 2nd call in both | - | - |
| cancel standing buy | yes / yes (market row) | yes / yes | no |
| post standing buy | no / yes | yes / yes | no |
| buy a ship | yes / yes (gold) | yes / yes | no |
| add route | no / yes | **no / yes** | yes |
| cancel route | no / yes | **no / yes** | yes |
| set sell floor | no / yes | **no / yes** | yes |
| cancel sell floor | no / yes | **no / yes** | yes |

  Cost of `_fingerprint`: cartagena_1600 0.94 ms new and 0.83 ms old, 35 live buy orders after a turn. Default 1.63 ms new and 1.59 ms old, 55 live buy orders. That is 0.12-0.13% of one `options()` call (0.8-1.2 s).
- Test the test: two pytest plugins loaded with `-p`, running the new test and the contract test (`-k "fingerprint or cancelling"`). `mut_old` puts back the 5942d41 `_fingerprint`: the new test fails. `mut_nosells` hides `_standing_buys` and `_standing_sells` from the fingerprint: **both pass**.
- A gate check, run directly: `player_gates.sell_floor` and `player_gates.buy_order` with the player. `STATE_VERSION` went 0 → 1 → 2, and two records `{"by": "player"}` were written to a scratch decisions file.

## Findings
1. **AMBER (run). The new test does not guard the standing sells and buys.** `tests/test_options_and_wake.py:199-215` appends a ship, a route and a market `BuyOrder`. It never calls `set_sell_floor` / `cancel_sell_floor` or `post_buy_order` / `cancel_buy_order`. With `_standing_buys` and `_standing_sells` removed from the fingerprint (plugin `mut_nosells`), the test passes. The table above shows that the sell floor is a case where the table really goes stale without the fix. A buy order is still caught by the `market.buy_orders` row, so the gap is the sell floor. Reproduce: `PYTHONPATH=<scratch>;<tree> python -m pytest tests/test_options_and_wake.py -p mut_nosells -k fingerprint`, with a plugin that empties the two lists around `_fingerprint`. Breaks: "a test that passes with the feature broken". Direction: add a `set_sell_floor` and a `cancel_sell_floor` step to the test (better still, the cancel through `options()`, like the contract test).
2. **AMBER (run + read). The docstring at `c1600/orders/agent_actions.py:2089-2090` is false.** It says the player's gated routes "record no agent decision". In fact `player_gates._record` (`player_gates.py:50`) calls `agent_actions._decide`. That writes the decision to `DECISIONS_FILE` and adds 1 to `STATE_VERSION` on a pass (shown above: 0 → 2 after two gated calls). So the gated routes already move the cache key. The fingerprint is needed for the six routes with no gate and for a host setting an override. Direction: say that in the docstring.

## Acknowledged
- K1 (`crew/ACKNOWLEDGED.md`): its new text is true against `play_server.py`. 14 `/api/player/*` routes write. 8 call `player_gates` (dispatch and route add only in part). 6 do not: `ship`, `DELETE buy_order`, `DELETE sell_floor`, `workers/reset`, `DELETE contract`, `DELETE route`. `/directives` POST always refuses (`player_gates.directives`, `standing`). The text is within its limit and before its date.
- K4: the cast and the order table are module state. The probe cleared them by hand.

## Checked and sound
- `_plain`: every object it meets is a plain dict (ships `player.py:359`, routes `player.py:775`) or a dataclass of str/float/bool (`StandingBuyOrder`, `StandingSellOrder`, `BuyOrder`). No repr carries an address. `BuyOrder._filled` is read, but `options()` works on a pickled clone and does not touch it on the real sim: the fingerprint was the same before and after `options()` in both scenarios. `_filled` moves only inside `run_turn` (`market.py:485`, `player.py:548`), and the turn is already in the key.
- The player is never in `sim.agents` (`engine.py:748`), so the new rows are always added when there is a player. The `market.buy_orders` row is added with or without a player.
- Skill floors: `SKILL_OUTPUT_FLOOR` 0.1 and `SKILL_WAGE_FLOOR` 0.5 are the values the code used before. No other copy of the formula exists (only `base.py:315,320`). The comments "lowest 0.9" and "lowest 0.94" are right for levels 1-5 (`SKILL_MIN`/`SKILL_MAX`, `base.py:309,333`). The golden run did not move.
- `docs/project/DECISIONS.md:177`: "/directives is always refused; most routes pass; six do not: ship, cancel contract, route, standing buy or sell, reset of hands" matches the route list above.
- The docstring's "about 1% of options()" is conservative: I measured about 0.1%.
- House invariants on the changed lines: no money moves, no random draws, no new verb, no engine growth. The constants are in config.

## Not checked
- The full suite and the slow tests (the caller asked for the changed file only).
- The Flask routes themselves (I called the player's methods and the gates directly).
- `CEREBRO_OPTIONS_WORKERS > 1`: the worker processes receive the blob, and the key is computed in the parent, so this is read and not run.

## Asks
None.

## Next
Next: Walter - the six ungated routes (ship purchase first) are still open under A4. This change only makes the cache see them.

## State I left
Scratch `_crew_scratch/tomas/` (two exported trees, the probe, two plugins, the golden run's logs inside the exported tree) is deleted. The decisions file the gate check wrote to scratch was removed. Nothing written to the main tree's `logs/`. Files of others seen and left: untracked `scriptoutputs/`.

## About my brief
Nothing missing.
