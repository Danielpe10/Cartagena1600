# c16-qa — Needs N6, the rest: the old demand tables retired, re-check — 2026-12-21
**Status:** GREEN. The pure move now holds: every turn log matches main's in all 38 worlds I tried (3,290 turns a side). The seven round-1 findings are fixed; one is partly fixed and a second, smaller one is new, both low.
**Level:** 3 (asked: 3; the fix touches `c1600/sim/config.py` and `c1600/systems/needs.py`). **Round:** 2 on this topic. **Took:** about 10 min (16:04 to 16:14).
**Looked at:** commit 4006e30 on `needs-n6-retire` (worktree `<Projects>\c16-needs-retire`), against main at the branch's merge base aab6615. The working tree was clean apart from this note.

## Bottom line
The fill order is now the old table's, era by era (`NEEDS_FILL_STANDINS`). I reran round 1's worlds, and more: longer runs, more seeds, `ciudad` in two eras, a 1650 world from the 1586 start, purses cut to a twentieth, a main save run on by the branch, and two engines in one process. The branch matches main turn for turn in every one of them. The restored and rewritten tests fail when their defects are put back. It can go to a pull request. The two small items below can ride along or wait.

## What I ran
All runs used the interpreter the caller named, with `PYTHONUTF8=1`, `golden.clean_room()` and `PYTHONHASHSEED=0` unless noted. Main is `git archive aab6615` in my scratch folder. Each world ran in its own process, and the turn logs were compared line for line as canonical JSON, with `moved_on_price` taken out of main's.
- **Gate:**
  - `tools/test_fast.py --all` (Docker, 6 workers): 1,126 passed, 4 skipped, 1 failed. The failure is the known container-only `test_run_log` git test. 101 s.
  - The same suite in reverse file order, in one process, in the container: 1,126 passed, 4 skipped, and the same one failure. 370 s. The result does not depend on the order.
  - `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- **Main against the branch, 38 worlds, 3,290 turns a side:**
  - **1600 and 1586 starts:** `cartagena_1600` seeds 1700, 42 and 99, and the 1586 start seeds 1700, 7 and 55, 100 turns each.
  - **Default roster:** seed 1700 for 200 turns, seed 42 for 120, and seeds 7, 3 and 2024 for 100. Also seed 1700 with `PYTHONHASHSEED=12345`, and the 1586 start on the default roster.
  - **`ciudad`:** 100 turns, plus `ciudad` set to the 1600 and the 1650 era.
  - **Later eras:** a 1650 world on seeds 1700 and 42 (100 turns), and from the 1586 start. A 1780 world on seeds 1700 and 42 (100 turns).
  - **Switches:** water off on 1600, default and 1650. Pooled purses on 1600, default and 1650. `DEMAND_AT_OFFER_PRICE=False` on 1600 and default. `RULE_FOUND_ON` and `SKILLS_ENABLED` on default.
  - **Purses that bind:** every class's purse cut to 5% at the start, on default, 1650 and 1600.
  - **Mid-run and extras:** a save and load at turn 20 on 1600 and on default, the prologue, and the player on 1600 and on default.
  - **Probes:** the Governor's reckoning (`market=None`) and the order of goods with a market, at turns 30 to 60.
- **Saves:** a save written by main at turn 20, run on for 60 turns by the branch (`force=True`), against main running on. This covered 1600 seed 42, default seed 7, and 1650 and 1600 worlds on seed 1700.
- **Two engines in one process,** a 1650 world and the 1600 start interleaved for 40 turns, each against itself run alone. I did this on main and on the branch.
- **Defects put back** as `-p` plugins, against `test_needs`, `test_needs_other` and `test_market_households`:
  - the stand-ins table emptied, or swapped;
  - the round-1 fixed order;
  - the spill's buying cleared;
  - a spent offer ending the town's buying of that good;
  - the workshops ignoring `STAPLE_LABOUR_MULT`;
  - the high class's share of a `NEEDS_OTHER` good doubled inside the formula;
  - the high class's cloth at ×10 and inelastic in the table, and its elasticity alone at 0.
- **Money:** the invariant over every branch-side turn, 3,530 turns.

## Earlier findings
1. **The fill order is not a pure move outside the 1600 era: fixed.**
   - `needs.py:234-237` puts the era's stand-ins after `NEEDS_FILL_ORDER` and everything else by name, as the old table did. Water stays in the list only while `WATER_ON`.
   - All 38 worlds above are the same, including every world that diverged in round 1: default seeds 1700, 7 and 42, `ciudad`, 1650, 1780, and default without water. Default seed 1700 is the same over 200 turns.
2. **The documents describe the old order wrongly: fixed.** I checked the `config.py` comment at 467-471, the journal and E78 against the code and the runs.
3. **`BASE_<GOOD>_DEMAND` is also read by the abasto: fixed.** It is named in `config.py:287-289` and in the journal, Kept and Open.
4. **Two `test_needs` tests compared the branch with itself: fixed, with a residual (R2-1).**
   - Both tests now check against `_kept_at_base`, the old formula worked out in the test.
   - Doubling the high class's share inside `needs.demand`'s input fails both.
   - But the high class's cloth at ×10 and inelastic in `NEEDS_OTHER` passes all 31 tests in the three files, because `_kept_at_base` reads the same table.
5. **Deleting `test_substitution.py` left three live behaviours without a test: fixed.** Each test in `tests/core/test_market_households.py` fails with its defect put back:
   - the spent offer, when buying stops at a spent offer;
   - the staple works, when the workshops ignore the multiplier;
   - the spill reaching the price, when `_subst_want` is cleared.
6. **Stale comments: fixed.** The only mention of a retired name left in code is `config.py:463-465`, which says those names are gone. The cerebro comment and `docs/agents/STATE.md` now say the bound no longer runs the case without the needs.
7. **Saves differ by more than their config: fixed (noted).** The journal says so. A main save runs on the branch as on main, which I ran in four worlds.

## Findings
- **R2-1. Low, run. No unit test pins `NEEDS_OTHER`'s own figures; only the golden run does.**
  - **Where:** `tests/core/test_needs.py:161-174` (`_kept_at_base`, used by the tests at 176 and 233) reads `config.NEEDS_OTHER`, and all its tests run at base prices.
  - **What I saw:** with the high class's cloth at ×10 base and elasticity 0, or with only the elasticity at 0, `test_needs`, `test_needs_other` and `test_market_households` all pass. `test_golden_run_has_not_moved` fails in both cases.
  - **Reproduce:** a plugin setting `config.NEEDS_OTHER["cloth"] = dict(..., elasticity=0.0)`, then `pytest tests/core/test_needs.py tests/core/test_needs_other.py -p <plugin>`.
  - **What it breaks:** nothing today. A slip in the table is caught only by a golden failure that does not name its cause, and only on the 1600 roster: indigo and quina never reach the golden run (K5).
  - **Direction:** one test pinning cloth, indigo and quina at base and at a dear price against the figures of aab6615, written out as numbers.
- **R2-2. Low, read. The journal gives the drift range for the wrong worlds.**
  - **Where:** `docs/core/ECONOMY_JOURNAL.md`, N6 the rest, Evidence.
  - **What it says:** "the default roster drifted after 21 to 99 turns".
  - **What round 1 measured:** 25 to 99 on the default roster (seeds 7 and 42). The 21 was the 1650 world, and `ciudad` was 26.
  - **Direction:** "the default roster after 25 to 99 turns, 1650 after 21".

## Acknowledged
- K3: a main save loads on the branch only with `force=True`, as the code version says.
- K5: the golden run does not reach other rosters or later eras. That is behind R2-1, and it is why round 1's finding got past the gate.
- The container-only `test_run_log` failure, as the caller named it.

## Checked and sound
- **The era rule matches the old one, read against `ERA_STANDIN_DEMAND` at aab6615:**
  - a stand-in only when its good is missing and it exists, in the old table's order (molasses, then cured tobacco);
  - in 1650, cured tobacco is a stand-in and molasses falls to name order, which puts it after;
  - `allowed_goods` is set once in `SimEngine.__init__` (`engine.py:630-638`), so the era cannot change mid-run.
- **No state outside the engine:** a 1650 world and the 1600 start interleaved in one process give the same logs as each run alone, on main and on the branch.
- **The Governor's reckoning (`market=None`) and the order of goods with a market** match main at every probe.
- **Money:** `flows.unexplained` is 0 on all 3,530 branch-side turns.
- **`test_the_stand_ins_follow_the_era_as_the_old_table_did`** fails with the stand-ins emptied, swapped, or put back to round 1's fixed order.
- **`tools/golden.py`:** unchanged. The four new tests account for 1,126 against round 1's 1,122.
- **The figures in the journal:** 18,041 against 18,476 people at turn 100. Its nine worlds match mine, which include all of them.

## Not checked
- `ruff check .`: ruff is not installed in the interpreter; GitHub's check will run it.
- The briefing's worst-case figure, 9,979: its test passed in the suite, but I did not measure the figure.

## Asks
None.

## Next
None needed.

## State I left
- `_crew_scratch/tomas/` deleted: main's tree, the runs, the plugins and the scripts.
- My local test runs wrote under the worktree's `logs/` (git-ignored). The Docker runs wrote nothing on the machine.
- Others' files seen and left: the author's `logs/_cmp*`, `logs/_c1.py`, `logs/_main/` and `logs/_t1.py`, and `__pycache__/` folders.
- One untracked file is mine: this note.

## About my brief
Nothing new.
