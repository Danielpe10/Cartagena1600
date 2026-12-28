# c16-qa — re-check of the core fixes from Daniel's play, branch `core-from-play` (#215) — 2026-12-28
**Status:** AMBER — the hands gate is mended and the good is named, but the new test does not hold the tools half of what it says it holds: the old defect put back passes it, all of `tests/core` and the golden run.
**Level:** 3 (asked: re-check; the fix touches `c1600/orders`, `buildings` and `systems`). **Round:** 2 on this topic. **Took:** about 15 min of work, over two sittings (27 December 21:12 to 28 December 08:22).
**Looked at:** commit 8dcdb69 on `core-from-play`; working tree clean. `origin/main` is b777796, with no change under `c1600/` since the branch left it; a trial merge has no conflict.

## Bottom line
The code is right in every case tried. Change one list in one test (finding 1 below) before the merge; that is a level 1 change and needs no third round from me. The missing skill and capital case should not block.

## Round 1's findings
1. **HIRE refused after a repair: fixed** (run). Same five runs, every works judged every turn:

   | | right refusals | wrong refusals | added to main's, right | added to main's, wrong | idle works let through |
   |---|---|---|---|---|---|
   | main | 2,468 | 67 | - | - | 279 |
   | 87259dd | 2,743 | 120 | 276 | 79 | 4 |
   | 8dcdb69 | 2,747 | 14 | 279 | 10 | 0 |

   The 79 are down to 10, so 69 are cured. In all 14 left the works was sound throughout. They are:
   - 4 at the first judged turn, also refused on main: the log's first turn has no turn before, so it is judged by its own closing tools (6), when it began with none.
   - 7 in houses with two works (Compañía de Algodón, Charcutería La Salchicha, Trapiche Hernández, Confitería Porras): the books' tools are up to 1.4 above what the store held when this works' turn came. The likely cause is the other works wearing the shared store first.
   - 3 in houses with one works (Calera de la Bahía, Saladero El Ancla, Rancho del Norte): the books keep tools to one decimal (`c1600/houses/base.py:341`), 3.4 for 3.37, which tips one whole piece.
   - In all 10 the works really made 80 to 92% of what it could, against a line of 80%. Not worth a change.
2. **Raw ids: fixed** (run for the lapse, read for the other three). All four lines go through the name helper. The golden file moved by -1 and -5 in the chronicle's text and nowhere else.
3. **The gate's per-turn figures not held by a test: half fixed.** See finding 1 below.
4. **A wrong shared sum caught only in part: still open, as the author says.** Missing skill and missing capital each still pass all five tests of `test_can_make.py`. It should not block: skills are off (`SKILLS_ENABLED`), capital is 0 in the golden run, and `produce` gives the same figures as main. It should be done before skills are switched on.
5. **28 goods with no Spanish name: still open, as the author says.** It predates the branch.
6. **Small ones:** the self-comparing assertion is fixed. `can_make` one piece high on a works with capital: still open. The journal's review entry is written.

## New findings
1. **The test does not tell the tools of the books before from the tools of the same turn** (run). `tests/core/test_can_make.py:174` (the line `books([12] * turns, [4.5] + [0.0] * (turns - 1) + [4.5], sound)`) puts 4.5 tools at both ends. The right reading sees 4.5, 0, 0 and the wrong one 0, 0, 4.5: the same sum. The comment there, "the last turn's own store counts for nothing", is not tested.
   - Reproduce: in `hands_used` read `me.get("inventory")` in place of `was.get("inventory")`. `test_can_make.py` 5 passed; `tests/core` (not slow) 926 passed; golden run unchanged.
   - It matters: with that defect the five runs give 241 wrong refusals, against 14.
   - Direction: end the list with no tools, `[4.5] + [0.0] * turns`. Tried in scratch: the right code passes, the defect fails (24 against 32).
2. **Two stale lines in the journal's entry** (read). `docs/core/ECONOMY_JOURNAL.md:1860` says `test_can_make.py` has 4 tests; it has 5. The review paragraph says "The other 10 are not traced"; they are, above.
3. **The three texts in `_enact` are held by nothing** (run). "sin efecto" and "se rompe el gremio" with the raw id put back pass `test_cabildo.py` and the golden run. The lapse is held by the golden run only. Small; one assertion each would do.

## The defects put back in `test_can_make.py`

| Defect | Result |
|---|---|
| today's hands | fails, as it should |
| the same turn's tools | **passes** |
| today's tools | fails, as it should |
| today's condition | fails, as it should |
| the same turn's condition | fails, as it should |
| no skill in the sum; no capital in the sum | both pass (round 1's finding 4) |

## What I ran
Interpreter: the one the caller named. Runs are 60 turns: `cartagena_1600` with `START_1586_THIRDS` on, seeds 1700, 42, 7 and 99; `default` seed 1700. "Wrong" means the works made at least 80% of what `can_make` said just before each `produce`.
- GitHub's check on 8dcdb69: success on every job.
- Locally: `ruff check .` passed; ontology up to date; golden run unchanged; `test_can_make.py`, `test_cabildo.py` and `tests/whole`, 124 passed, 1 skipped.
- **`produce` unchanged: holds.** Full turn logs of main and the branch, value by value, on all five runs: only the Cabildo's texts and the chronicle differ. No number moved; unexplained money 0.
- Save at turn 15, seed 1234, 1586 start: `hands_used` is equal at load, and equal 8 turns on to the unbroken run, for all 26 works.

## Acknowledged
K3 (a save is a pickle tied to its code).

## Not checked
- The whole suite and the reverse order of test files, locally. GitHub ran the suite; round 1 ran the reverse order, and the fix adds no state.
- 1,552 of 9,537 verdicts: the works had no recorded `produce` in at least one of the three turns, so there was no truth to judge by.
- A works sold inside the window, where a sister works of the same kind and chain takes its place in the books. The gate matched works by place before this branch too.
- A model cast (it costs money); the seat's page in a browser.

## Asks
None.

## Next
None.

## State I left
`_crew_scratch/tomas/` deleted. `merge-tree` added loose objects; no branch moved. Test runs may have added lines to `logs/`. This note is not committed.

## About my brief
The guide asks for `-r2`; the caller asked for `-recheck`, which `tools/review_rounds.py` also reads as round 2.

## Round 3 — 2026-12-28
**Status:** GREEN — the tools test now fails with the old defect put back, no file under `c1600/` differs from 8dcdb69, and the gate passes.
**Level:** 1 (tests and documents only). **Round:** 3 on this topic. **Took:** about 5 min.
**Looked at:** commit 165da8d on `core-from-play`; working tree clean. `origin/main` is d35b4e7.

Nothing blocks the merge. The approach needs no second look: round 3 is one list in one test, not a fault in the code.

**Round 2's new findings**
1. **The tools test: fixed** (run). With the same turn's tools in `hands_used` it fails, 24 against 32. On the right code it passes.
2. **The journal: fixed** (read). It says 5 tests, and there are 5. Its account of the 14 refusals left agrees with the table above.
3. **The Cabildo's lines: three of four are held** (run). The raw id was put back in one line at a time:

   | Line | `test_cabildo.py` |
   |---|---|
   | "sin efecto: rige una tasa más baja de ..." | fails, as it should |
   | "el gremio de ... ya no existía" | fails, as it should |
   | "Vence la tasa del Cabildo sobre ..." | fails, as it should |
   | "se rompe el gremio de ..." (a live guild) | passes |

   The fourth does not matter for the merge: it is a text only, right today, and makes the same call as the line under it. One small thing: the comment at `tests/core/test_cabildo.py:671` lists "a guild broken", which no assertion there covers. Add the assertion or drop the words when the file is next opened.

**What I ran** (the interpreter the caller named)
- `tests/core -m "not slow"`: 926 passed, 14 deselected, 128 s. Lint passed, ontology up to date, golden run unchanged.
- GitHub's check on 165da8d: success on every job, `pytest` (the required one) included.
- `main` has moved since round 2 (#208 and #214: the seat's words, no change in the simulation). A trial merge has no conflict. On the merged tree: ontology up to date, golden run unchanged, the seat's tests with `test_can_make.py` and `test_cabildo.py` 192 passed. The seat's new chronicle wording reads this branch's new lines correctly (old and new forms of seven lines compared).

**Still open, accepted as not blocking:** skill and capital in the shared sum are held by no test (do it before skills are switched on); 28 goods have no Spanish name; `can_make` is one piece high on a works with capital.

**Not checked:** the slow tests locally (GitHub ran them); a browser.

**State I left:** `_crew_scratch/tomas/` deleted. `git fetch` run; `merge-tree` added loose objects; no branch moved. Test runs may have added lines to `logs/`. This section is not committed.

**About my brief:** the guide asks for a separate `-r3` note; the caller asked for a section here, so `tools/review_rounds.py` will count two rounds, not three.
