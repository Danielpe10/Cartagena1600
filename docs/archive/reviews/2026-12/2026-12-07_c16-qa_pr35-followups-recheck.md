# c16-qa — re-check of PR #35 (follow-ups 1, 2, 3, 4 and 7 of PR #32) — 2026-12-07
**Status:** AMBER — the five follow-ups are fixed and each new test fails with its defect put back, but the options cache is still stale after one player route the fingerprint cannot see, and two comments name a route that cannot change the city.
**Looked at:** commit a28e7d3 on `qa-followups-pr32` (one commit on `main` at ebf3237), read through `git archive` into my scratch folder. The main working tree was not touched.

## Bottom line
It can be merged. The gate passes, the golden run is unchanged, and the fingerprint costs about 1% of an options call. It also does not recompute the shared baseline when nothing has changed. Two things should be fixed, in this PR or a follow-up. First, the fingerprint does not read the player's own books (`sim.player` is not in `sim.agents`). Cancelling a supply contract, a route with no gate, therefore still gives a stale table (finding 1). Second, the docstring and a test comment say the fingerprint covers `POST /directives`, and that is false (finding 2).

## What I ran
Interpreter: the one the caller named (Python 3.9). `PYTHONUTF8=1` throughout. All runs were made in the exported tree.
- `tools/build_ontology.py --check`: up to date. `ruff check .`: all checks passed. `tools/golden.py`: **golden run unchanged** (44 s).
- `tests/test_options_and_wake.py`: 8 passed, 90 s. With `-m "not slow"`: 5 passed, 3 deselected, 34 s. `--collect-only`: 433 tests, 18 of them slow. That agrees with the author's 433.
- `tests/test_options_and_wake.py` and `tests/test_sim.py` in reverse order (plugin `reverse_order`): **75 passed**, 16 min (with the other probes running beside it). Not order-dependent.
- Defects put back with pytest plugins (`-p`):
  - `_fingerprint` returns 0: `test_a_change_outside_the_gates_gives_a_fresh_table` fails.
  - `_state_key` set back to the key before PR #32 (no version, no fingerprint): the refresh test and the outside-the-gates test both fail.
  - `politics_news` returns `[]`: `test_politics_wakes...` fails, and `test_a_debt_falling_due_wakes_a_resting_cast_house` fails with `woke == []`, which is the assertion it was written for.
  - `Market.quality_factor` returns 1.0: `test_the_clearing_fills_the_better_good_first...` fails.
- Probes (`cartagena_1600`, seed 1700, 3 turns, house Casa Aguirre, unless named):
  - **Staleness.** Each probe takes a fresh table, makes one change by hand, asks `options()` again, then asks for a fresh table.
  - **Cost and sharing.** `default`/42 after 5 turns (64 agents) and `cartagena_1600`/1700 after 3 (46 agents): the time of `_fingerprint`, and the number of fingerprints and pickles over 4 houses, asked twice.
  - **A brain-driven run.** A Cerebro with a capture provider, a cast of 4 and `wire()`, over 4 turns: options calls, snapshots and version bumps per turn, once with HOLD answers and once with PRICE answers.

## Earlier findings (docs/archive/reviews/2026-12/2026-12-07_c16-qa_pr32-laptop-commits.md)
1. Options cache stale after a change outside the gates: **fixed for what the fingerprint reads** (my reproduction, a rival's `player_price_targets`, now gives a fresh table). It is still open for the player's own state: see new finding 1.
2. The refresh test never ran its refresh branch: **fixed.** The test now uses `PRICE clothing -5%`, asserts that the version moved, and fails with the old key.
3. No test caught the political wake: **fixed.** The new debt test fails with `politics_news` empty. Its window `(due-1, due)` matches `politics_news`, which reports a debt when `due in (turn, turn+1)` (`cerebro_cartagena.py:788`). A wake the turn the loan is made, or one after the due date, would fail it. `PROVIDER_CALLS` is now restored by `monkeypatch.setitem`, and the rest test is marked slow.
4. The quality test passed while the market ignored quality: **fixed.** The new clearing test fails with `quality_factor` at 1.0, and it also checks the plain case (the cheaper offer first).
5, 6. Not part of this PR (the caller listed 1, 2, 3, 4 and 7).
7. A number outside config: **fixed.** `config.QUALITY_FACTOR_FLOOR` is used at `market.py:941`. Its comment, "lowest 0.9", is right (`SKILL_START` 2.0, level 1, premium 0.10).

## Findings
1. **Cancelling a player's supply contract leaves the options table stale (run).** `c1600/orders/agent_actions.py:2082-2097` reads only `sim.agents` and the treasury. `sim.player` is not in `sim.agents` (`engine.add_player`, `engine.py:748`). The route `DELETE /api/player/contract/<cid>` (`c1600/server/play_server.py:5616-5617`) passes no gate, so `STATE_VERSION` does not move either.
   - Reproduction: in `cartagena_1600`, seed 1700, call `add_player`, then `p.add_contract("clothing", A.id, A.name, 30, 60.0)` with A = Casa Aguirre, and run 3 turns. Take a fresh `options(e, A)`, call `p.cancel_contract(id)`, and ask `options(e, A)` again. The second table equals the first. A fresh table differs on every row: "change nothing" cash +660 before, +211 fresh, and the sold and unsold columns differ too.
   - What it breaks: the commit's claim that "a player route ... gives a fresh table". This is advice in a briefing, and the run itself is never touched.
   - Also outside the fingerprint, but not reachable inside a turn today: the Governor's `tax_rate` and the buildings' `ask_prices`. A change to either made by hand also gives a stale table, but the first changes only through gated verbs and the second only inside `run_turn`.
   - Direction: add the player's contracts (or the player's books) to the fingerprint, or have the routes that have no gate clear `_PROJ`. Either way, write in the docstring what the fingerprint does not see.
2. **Two comments name `POST /directives` as a change the fingerprint catches, and it is not one (read).** The docstring at `agent_actions.py:2083` lists it. The comment at `tests/test_options_and_wake.py:68` says that setting a rival's `player_price_targets` is "what POST /directives does". Since ruling A4, `player_gates.directives` always refuses (`c1600/orders/player_gates.py:218-222`). The route only ever set `sim.directives`, which the fingerprint does not read. What breaks: a false statement in code. Direction: name the routes that really bypass the gates (the contract cancel, a reset of the workers, a ship purchase), or say "a host setting an override".

## Acknowledged
- K4: `_PROJ`, `_POOL` and `STATE_VERSION` are module state in `agent_actions`, inside "one world with a cast per process". The fingerprint adds no state: it is computed on each call.

## Checked and sound
- **Cost.** `_fingerprint` takes 5.2 ms on `default` (64 agents) and 3.0 ms on `cartagena_1600` (46). One `options()` call computes it 7 times (once per `_clone`), about 35 ms against roughly 5 s for the call, so under 1%.
- **No needless recomputation.** Over 4 houses the city is pickled once, and asking the same 4 again pickles nothing and gives identical tables. In the brain-driven run there is one snapshot per turn for 4 options calls, with both HOLD and PRICE answers. Orders are applied after all the briefings, so the bumps do not split the baseline. Nothing that `options()` touches (`sim.log` swap, `_use_counters`) moves the fingerprint.
- **`hash(repr(...))`.** The key is compared only within one process, and nothing persists it, so the per-process string hash is enough. Sorting cannot fail on mixed types, because the keys within each dict are unique. Floats are rounded to 6 places, so changes smaller than 1e-6 are ignored, which is harmless.
- **What the fingerprint does see** (run or read): a rival's price target and hands, input orders, gold and stock, a building added (it adds a row), and the hands reset on a player's building (player buildings' agents are in `sim.agents`, `engine.py:869`).
- **Invariants on the changed lines.** No money moves. The one new constant is in config. No new verb. `engine.run_turn`, `play_server.py` and `build_html` are untouched. The golden run is unchanged.

## Not checked
- The full suite: the caller asked for the changed files only.
- Under `PYTHONHASHSEED`: not needed, because the fingerprint never leaves the process (read).
- The same `max(0.5, ...)` floor in `c1600/buildings/base.py:320` (`skill_wage_mult`) predates PR #32 (commit 3b35ef0), so I did not count it against this change. It is the same kind of number outside config as follow-up 7.

## Asks
- None.

## Next
- Next: Walter - trace which player routes change the city with no gate (`DELETE /api/player/contract`, `POST .../workers/reset`, `POST /api/player/ship`), against ruling A4.

## State I left
- The scratch subfolder `_crew_scratch/tomas/` (the exported branch, the plugins and the probes) is deleted. I also deleted one file I had put by mistake in the session's temporary folder. `_crew_scratch/` is left, empty.
- Logs: the tests used pytest's temporary folders, and the probes sent the decision record to `os.devnull` and the journal into the scratch folder. Nothing was written to the main tree's `logs/`.
- Files of others seen and left: the untracked `scriptoutputs/` in the main working tree.
- No commit, branch or worktree. git was used only to read.

## About my brief
- The caller suggested a worktree, but the guide forbids `worktree add`, so I used `git archive`.
