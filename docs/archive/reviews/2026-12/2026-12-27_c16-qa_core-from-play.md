# c16-qa — the core fixes from Daniel's play, branch `core-from-play` (#215) — 2026-12-27
**Status:** AMBER — production is unchanged and the row now says what the works makes, but the stricter hands gate wrongly refuses HIRE at works that never stood idle and were repaired in the last turns; and one Cabildo line, the lapse of a tasa, still prints the raw id.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (first command 19:08, last 19:27).
**Looked at:** commit 87259dd on `core-from-play`; working tree clean. `origin/main` (ae517ea) merges without conflict.

## Bottom line
Fix finding 1 before the merge: `hands_used` already reads the books of the turn before for the tools, and the same row holds the condition the works had when it produced. Finding 2 is two or three one-word changes that finish what 0d5ff90 set out to do. The rest is tests and follow-up. No run is corrupted, no money moved.

## What I ran
Interpreter: the one the caller named. Scratch: `_crew_scratch/tomas/`. "1586" is `cartagena_1600` with `START_1586_THIRDS` on.
- GitHub's check on 87259dd: success on all jobs (lint and ontology, core, agents, view, whole).
- Locally: `ruff check .` passed; `build_ontology.py --check` up to date; `golden.py` unchanged. Whole suite, one process a file: 1523 passed, 2 skipped, 1 failed in 148 s. The failure, `test_bake_off.py::test_a_sheet_carries_no_folder_of_this_machine`, is mine: I put pytest's temporary folder inside the repository. It passed in the reverse run, from an exported tree.
- Test files in reverse order, by area: core 939, agents 283, view 208 (2 skipped), whole 91 (3 skipped); no failure.
- Full turn logs, 1a1d2c5 against the branch, value by value: 1586 seeds 1700, 42 and 123 for 200 turns; 1586 seeds 7 and 99 for 60; default 42, ciudad 11, frontier 5 for 40 to 50; and two runs with twelve houses' works made player-owned, tools added and works damaged by hand (cartagena_1600 123, default 1700, 40 turns).
- `can_make` asked before every `produce`, and the gate's verdict against what each works could really make: six runs of 60 to 80 turns, then five more to sort the causes.
- HIRE 2 previewed at every mill and workshop with room, every third turn, with the branch's books and with main's: four runs of 60 turns.
- Saves at turns 1, 2, 3 and 10, by this branch and by the old code, loaded here (the old ones with force) and run 8 turns on, under other `PYTHONHASHSEED`s.
- 24 defects put back one at a time in exported copies; and the new tests on the old code.
- A trial merge with `seat-play-fixes` (4768874) by `merge-tree --write-tree`: no conflict; seat, Cabildo and can-make tests on it, 192 passed; ontology up to date.

## Findings
1. **The gate refuses hands at a works that made all it could, for up to three turns after its repair** (run). `c1600/orders/agent_actions.py:634-642` judges past turns by today's condition. A works that was damaged (half output) and is now sound is held to twice what it could do. Main has the same fault, but there the missing tools often hid it; here it shows.
   - Reproduce: 1586, seed 42, 20 turns, `preview(e, "Taller Moreau", [{"verb":"HIRE","n":2,"where":"mill"}], e.turn)`. The telar made 7, 14, 14, every batch it could; `hands_used` gives (35, 60). It is refused with "hicieron 35 de las 60 piezas que podían; primero insumo", with input in store for 96 pieces against 24. Main accepts the same order.
   - How often, every works judged every turn, five runs of 60 turns (1586 seeds 1700, 42, 7, 99; default 1700): the branch adds 276 correct refusals and 79 wrong ones. In 69 of the 79 the condition changed inside the window.
   - Direction: take the condition from the same row of the turn before that gives the tools (`rowb` of the turn itself is too late: repairs finish after production). Tried in a probe, this cures all 69. The other 10 are borderline: shares of one store, or whole-piece rounding.
   - It matters most at the 1586 start, where repairs are the main work of the first act.
2. **The commonest Cabildo line about a good still prints its id** (run). `c1600/systems/cabildo.py:422`: "Vence la tasa del Cabildo sobre fresh_fish." It appears 18, 22 and 17 times in 200 turns (1586, seeds 1700, 42, 123). Also raw in `_enact`: "sin efecto: rige una tasa más baja de fresh_fish (2)" (`agent_actions.py:3853`) and both BREAK results (`:3861`, `:3862`). 0d5ff90 claims the tasa's text and its enactment; the "sin efecto" result is an enactment. Direction: the same helper on those four.
3. **The gate's per-turn figures are not held by a test** (run). Two defects pass all of `test_can_make.py`: hands taken from today instead of that turn (`can_make(good, None, ...)`), and tools from the same turn's books instead of the turn before. `_books` writes one figure for all turns, so the two readings agree. Direction: a case where hands and tools change inside the window, with a repair in it (finding 1).
4. **A wrong shared sum is caught only in part** (run). Since `produce` and the row now use one function, "row equals made" cannot see an error in that function. Missing staple extra, wrong player rate and halved tools bonus are caught by the new tests. Missing wear and missing condition pass them, and are caught by the golden run only. Missing **skill** and missing **capital** pass all 939 core tests and the golden run (skills are off, capital is 0 in those runs). Direction: one test of `can_make` against a figure written out by hand, with capital, skill on and a damaged works.
5. **Goods outside the chronicle's 19 names still print in English** (run). "tasa de livestock a 5.5 la pieza" came up in seed 42. 28 goods have no name there, `tools`, `cut_timber`, `cal` and `livestock` among them; the new test fixes "cut timber" as expected. The brain's and the seat's tables name them. Those tables also disagree with the chronicle's: cloth is "paño", "tela", "tela"; cured meat "carne", "cecina", "carne curada". So a cast house's motion and a rule house's motion on one good read differently. Not made worse here. Direction: one table of names in the foundations layer.
6. **Small ones.**
   - `test_can_make.py`: "asking wears no tool" reads `held` after the asking and compares it with itself, so it proves nothing. Other lines do catch a row that wears tools.
   - `can_make` is read before the turn's capital wear: a works with 300 of capital said 30 and made 29. Its docstring says it is what `produce` makes. No house in the golden run holds capital.
   - The journal's "Review. Not yet reviewed" needs this note, and its "How often is not measured" can take the figures below.

## The questions asked
1. **`produce` unchanged: holds.** In all ten comparisons the logs differ only in the Cabildo's motion and event texts and the chronicle; money equal, unexplained 0. Farms and cisterns are not touched.
2. **`can_make` before `produce`: holds.** Over 9,000 calls with input for every batch, no mismatch; the author's 719 of 1,100 is right. `tools_bonus` writes nothing. Two works sharing one tool: rows 13 and 9, made 13 and 8, as the journal's Open says.
3. **The data is recorded and survives a save.** The books at load, and 8 turns later, equal those of the unbroken run, for old saves too: the log always carried hands and tools. Turns 1 and 2: not judged. At turn 3 the first turn has no turn before and uses its own closing tools, which reads too high if the tools came that turn (4 wrong refusals in the five runs, all on main too).
4. **How often HIRE is refused.** Of the previewed orders main accepted, the branch refuses 50 of 772 on three 1586 seeds and 30 of 286 on default 1700. Six went the other way. These are rule-driven worlds, not model-played ones. Wrong lock-out: finding 1.
5. **Old defects put back.** On the old code both new Cabildo tests fail for the right reason. A: the menu listing every candidate, the helper keeping the one voted for, and one vote only: all caught. B: five defects, all caught. C: findings 3 and 4; on the old code three of its four tests fail on the missing method, the fourth on the figure.
6. **The import is allowed.** Orders sit above world, and the ontology check passes. It uses a private name (`chronicle._g`) from two modules; finding 5 is the better home.
7. **No scorecard: acceptable.** The journal's rule asks for one, but two earlier entries skipped it where no figure moved, and the ground is true here: three of the scorecard's six seeds over its full 200 turns gave the same figures.
8. **The seat.** Nothing breaks or double-counts, on this branch or on the trial merge. To follow when both are on main:
   - Drop `seat_sheets.real_output` and `row["real"]`. It leaves out the turn's wear of tools, so it now disagrees with the row: `can_make` in 149 of 1,121 rows, `enough_for` in 176 (1586, seed 1700, 40 turns). The sheet would say 10 where the gate says 9.
   - Keep "counting the tools" on the page: it needs `tools` and `mult`, which the row does not carry.
   - Correct the comments that say the books' row leaves the tools out, and the test `test_a_works_sheet_counts_the_tools_the_house_holds`.
   - `seat_cards.chronicle`'s own singular for one regidor is then unused; it does no harm.

## Acknowledged
K3 (a save is a pickle tied to its code), K10 (long files; `run_turn` did not grow).

## Checked and sound
VOTE: menu and order agree; a vote for another candidate still moves; a withdrawn candidate's ballots are voided, so "you voted for X" never names one who no longer stands. `enough_for` and `can_make` now count the same tools and staple extra, so the input gate compares like with like.

## Not checked
- A run with a model cast (it costs money), so how often models are refused is not known.
- The seat's page in a browser.

## Asks
None.

## Next
None.

## State I left
`_crew_scratch/tomas/` deleted. `merge-tree` added loose objects; no branch moved. The test runs may have added lines to `logs/`. This note is not committed.

## About my brief
On Windows, pytest's temporary folder has to stay inside the repository on this machine, and one test in `tests/agents/test_bake_off.py` then fails. The guide could say so.
