# c16-qa — re-check of memory M0 and M1 after the fix (pull request 52, branch `memory-m1`) — 2026-12-08
**Status:** AMBER — the failing test now passes and every test I ran passes, but the page bound does not hold the worst page (6,800 is passed by the test's own memory with orders that alternate), §6 swaps two figures, and two of the new tests pass with the defect they name put back.
**Looked at:** commit d0fe515 on `memory-m1` (the fix is that one commit over 8c60703); working tree clean apart from this note.

## Bottom line
The RED is gone: `test_house_memory_tabs_reach_the_prompt` passes, and the Governor, the "since" figures, `cut_run` and `_lack` behave as claimed on both live runs. Before merge: correct the swapped "7 of 40 / 14 of 40" in §6 (finding N2), and either make the bound test find the real worst page or stop calling 6,776 "the page with every cap full" (N1). Daniel's answer on A22 (6), mean or every page, decides whether the page must shrink by about 300 characters. The two weak tests (N3) and the houses' lost outcomes (N4) can follow.

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`. Scratch: `_crew_scratch/tomas/` in the worktree. Live runs read only: Daniel's `logs/runs/20261207_160801_s1700_1586` (third run) and `20261208_095054_s1700_1586` (fourth), city `cartagena_1600`, seed 1700.
- Earlier finding 1's reproduction: `tests/test_sim.py::test_house_memory_tabs_reach_the_prompt` passes (2.4 s).
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- `tests/test_agent_behaviour.py`: 14 passed (3.4 s); in reverse order (a scratch plugin that reverses the items): 14 passed; with `PYTHONHASHSEED=7` and `CEREBRO_CAST="Casa Aguirre,El Gobernador"`: 14 passed.
- `tests/test_sim.py -k "memory or tab or prompt or brain or lesson or order"`: 34 passed (24 s). `test_memory_persistence`, `test_live_run_1207`, `test_live_run_1208`, `test_defects_1204`, `test_options_and_wake`: 47 passed (38 s). Not the whole suite (the caller's limit).
- `tools/agent_eval.py --score-run` on both live runs.
- Rendered every saved memory at turn 40 with origin/main f7b7f9f and with the branch (`git archive` copies in scratch); and at every turn 2-40, to count when `HOLD` takes a slot.
- Page-size probes: the test's `_full_memory` and variants (orders refused, passed, alternating; turns 1-60 to 91-150; OFFER kinds as the live runs write them), rendered with main and the branch.
- 15 mutants of the fix's code, each put back in memory by a pytest plugin, run against `test_agent_behaviour.py` (and the slow prompt test for the HOLD mutant). 11 killed, 4 survived: the main-good check for PRICE and for DUMP and the rise that ends a run of cuts (N3), and judging from the first of the four passes shown instead of the first pass in the window (no claim names which; the fourth run shows `STOCK cloth: T33 ... Since T29`).

## Earlier findings (note `2026-12-08_c16-qa_memory-m0-m1.md`)
1. Suite fails on the HOLD-only house: **fixed** (run). The test passes; the mutant that drops HOLD again fails it and `test_agent_behaviour`.
2. Governor and other verbs see nothing of what followed: **changed**. Fixed for the Governor (run: fourth run, turn 40, `SPEND patrols: ... After T36: tax takings 108 (before 98), treasury +143, contentment 0.67 -> 0.68.`, once, under the last order of T36). Still open for a house's other verbs: see N4.
3. "Since" figures for the wrong good and across directions: **fixed** (run). Compañía de Algodón's `PRICE raw_cotton: T37 -20%.` has no figures; Taller Moreau's `PRICE cloth: ... T35 +0%, T36 -15%, T39 -15%. Since T36` starts after the +0%; the hands line names the whole house and the good. The test for the good check is weak: N3.
4. `cut_run` counts a cut with no next row: **fixed** (run). `--score-run` gives 4/18/3/0/10 and 6/21/3/1/10, as the §6 table. The sentence under it is wrong: N2.
5. The bound is not the page with every cap full: **still open, changed**. See N1.
6. `_lack` in the decisions record: **fixed** (run). The test kills the mutant that keeps it; `_gate` and `_lack` are the only underscore keys the orders layer sets.
7. Weak tests: **mostly fixed**. Killed now: brain not passing gate, lack or margin; refused cut counted; refusal after a pass; HOLD count; Office `_since` gone or shown under every order; gap counted; direction ignored; hands unnamed. Survive: N3.
8. Documents: **fixed** for §6's first sentence and §7's M1 cell; a new error in §6: N2.
9. Cut-off JSON loses its good: **fixed** (run; test added). The other two items left as the caller said.

## Findings
**N1. AMBER (run). The bound test does not find the worst page, and 6,800 is passed by ordinary memories.** `tests/test_agent_behaviour.py:64-92`, `house_memory.py:40`. The test fills every kind either all refused (6,776) or all passed (6,757). The same memory with orders refused and passed on alternate turns, so that each passed line carries "(N refused before)", is 6,813. With turns 91-150 instead of 1-60 (three-digit turn numbers): 6,819 refused, 6,872 alternating. With four refused OFFER kinds written as the live runs write them (`OFFER Taller Moreau: BUY cloth 20 a 9.5 la pieza`): 6,910 at turns 1-60, 6,953 at 91-150. Kind names have no cap, so there is no "page with every cap full". On origin/main the same eight memories reach at most 6,652 (all-passed at turns 91-150), so the worst I found grew by about 300 characters, not 314 from 6,462. The bound is read only by the test and the score sheet; nothing at run time holds the page to it. Reproduce: `_full_memory` with `record_order(t, a, t % 2 == 0, "x" * 200)`, then `len("\n".join(m.tabs(61)))`. Breaks: the claims in `house_memory.py:40`, §6 and `DECISIONS.md` A22 that 6,776 is the page with every cap full and that a test holds it at 6,800. Direction: say "the test's page", not "every cap full", or build the test's memory from the longest shapes (alternating, late turns, OFFER kinds) and bound that.

**N2. AMBER (run). §6 swaps the missing turns of the two runs.** `docs/agents/AGENT_MEMORY_DESIGN.md:150` says "the brain missed 7 of 40 turns in the third run and 14 in the fourth". The memories say the opposite: every house of the third run (12-07, 16:08) has no row on 14 of turns 1-40, every house of the fourth (12-08) on 7. Reproduce: count `rows` turns in each `memory.json`. Direction: swap the two figures.

**N3. AMBER (run). Two new tests pass with their defect put back.**
- Main-good check in `_since` (`house_memory.py:146-148`), removed: `test_each_kind_of_order_is_judged_by_what_it_is_for` passes. Its `PRICE raw_cotton` order is at T12 and the tab is read at T12, so no row comes after it and `_since` returns "" anyway. The same holds for DUMP.
- Rise ending a run of cuts (`behaviour.py:111-113`), removed: `test_a_run_of_cuts_ends_when_takings_rise_or_the_price_is_raised` passes. In the `rise` case the cut after the rise is followed by higher takings, so it scores 1 either way.
Direction: read the other good's line at a turn with rows after it, and put two non-rising cuts on each side of the rise (expect 2, the mutant gives 3 or more).

**N4. AMBER (run). A house's other verbs still show nothing of what followed.** `HouseMemory._since` returns "" for JOIN, ACCEPT, REJECT, OFFER, GREMIO, REPAIR, REBUILD (`house_memory.py:173-174`), and the outcome `close_last_order` writes for them is never shown. In the live runs 13 passed orders of these verbs carry one (third run 6 of 14, fourth 7 of 12), e.g. Casa Aguirre `JOIN clothing` at T14: `then: sold 18 for 549 PoE (before 174), cash +292, hands 19 -> 23`. On main the tab showed it. Breaks: §7's M1 cell, read as covering every kind ("what passed judged by what it is for"). Direction: a plain fallback that shows the stored outcome, or say in §7 that these verbs get none.

**N5. Low (run). The Governor loses the city's books when the last order of a turn was refused or was HOLD.** `OfficeMemory.close_last_order` writes the outcome on `orders[-1]`; a refused line and the HOLD line never show it. `SPEND guards 40` then a refused `TAX 9` at T2 gives `['  SPEND guards: T2 40.', '  TAX: REFUSED, T2. Why: ...']`. It did not happen in either live run (no Governor order refused). Direction: attach the outcome to the last passed order of the turn.

**N6. Low (run). HOLD takes one of the four slots.** Third run: on 15 of the 66 house-turns with more kinds than are shown, the HOLD line is one of the four (Obraje de Getsemaní, T20-T24 and T30); fourth run: none of 73. A design choice; noted so it is chosen.

## Acknowledged
None met.

## Checked and sound
- Mean page at turn 40, fourth run, the seven houses: 4,702 on main, 4,610 on the branch; Taller Moreau 4,439 to 4,612 (+173), the other six shorter. The Governor's page 3,764 to 3,477.
- The page sizes in the test: 6,776 refused and 6,757 passed on the branch; 6,462 on main for the refused memory.
- §6 table figures from `--score-run`; "gave 7 and 4" for the old count matches the earlier note.
- No new module state; nothing new keyed by `id()`; golden unchanged; the order dict the caller holds keeps `_lack` while the record does not.

## Not checked
- The whole suite (the caller's limit; CI runs it).
- A live or local-model run with the new tab.
- `.sav` saves with a brain attached (`last_decision` no longer carries `_lack`, so less is at stake).

## Asks
- Ruling A22 (6): "may not grow" for the mean of the cast, or for every page? If every page, the worst page I found must lose about 300 characters.

## Next
- Next: Danilo - "the page with every cap full" (`house_memory.py:40`, §6, A22) against a page that has no cap on kind names.
- Next: Walter - trace why the third run has no memory rows on 14 of 40 turns and the fourth on 7 (the same turns for every house).

## State I left
- `_crew_scratch/tomas/` deleted at the end (the reverse-order plugin, the mutant plugin, the render and size scripts, `git archive` copies of origin/main and 8c60703).
- `PYTHONDONTWRITEBYTECODE=1` throughout; the test runs wrote nothing to `logs/` that I saw beyond what was there. `.pytest_cache/`, `.ruff_cache/`, `logs/` and `studio/maps/cartagena_real.grid.json` (ignored) were already in the worktree; left.
- Nothing written in Daniel's folder; `logs/runs` only read.

## About my brief
Nothing new. `tools/agent_eval.py --score-run` writes nothing, so it can run from the worktree.
