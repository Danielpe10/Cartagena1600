# c16-qa — a repair's line no longer promises a date, branch `repair-queue` (#216) — 2026-12-28
**Status:** AMBER — the change is text only, as claimed, and every sentence reads right; but no test holds the order's new line, and one sentence in a view plan becomes false with the merge.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min.
**Looked at:** commit 8d62646 on `repair-queue`; working tree clean. `origin/main` is 90f8695, already in the branch.

## Bottom line
Nothing in the code needs to change. Add one test that sends a real REPAIR through the gates and reads the line (finding 1), and correct one clause in `docs/view/SEAT_STORY_PLAN.md` (finding 2). Both are level 1. With those two in and GitHub's check green, I have nothing left against the merge.

## What I ran
Interpreter: the one the caller named.
- GitHub's check on 8d62646: success on every job (lint and ontology, core, agents, view, whole, `pytest`).
- `ruff check .` passed; ontology up to date; `tools/golden.py` unchanged. `tools/ci_areas.py`: all four suites.
- **Full turn logs, main against the branch**, value by value, same `PYTHONHASHSEED`: `cartagena_1600` from the 1586 start, seeds 1700 and 42 (60 turns) and 99 (40 turns, eight cast houses ordering REPAIR and REBUILD every turn); `cartagena_1600` from 1600, seed 7 (50 turns); `default`, seed 1700 (40 turns). 298 values differ, all of them the chronicle's line for a work opened.
- Quick suite with the test files in reverse order: 1,638 passed, 2 skipped, 1 failed (`test_a_sheet_carries_no_folder_of_this_machine`, explained below).
- Defects put back with a plugin: see finding 1.

## Findings
1. **The order's new line is held by no test** (run). `c1600/orders/agent_actions.py:5013`. This is the change's first claim.

   | Defect put back | Result |
   |---|---|
   | the order's line back to "1 vuelta (220 la primera)" | **passes**: 511 tests (`test_obras`, `test_live_run_1208`, `test_worldstate`, `test_seat_words`, `test_seat_sheets`, all of `tests/agents`, not slow) |
   | the order's line in words the seat does not know | **passes** the whole quick suite, 1,638 tests |
   | the chronicle's line back to "en 1 vuelta" | fails, as it should (`test_obras`, golden run) |
   | the seat's pattern back to the old one | fails, as it should (three cases) |

   - Why: the cases in `tests/view/test_seat_words.py:108-115` are lines typed by hand. The file's opening says "a change to the engine's wording that the scribe no longer knows shows as a failure". It does not: nothing there calls the engine. That sentence predates the branch.
   - What it risks: the next change to this line can leave the seat showing the engine's raw sentence, with every check green.
   - Direction: one test that damages a building, applies `REPAIR` through `agent_actions.apply`, looks for "1 vuelta de obra con los materiales en mano (" in the answer, and checks that `seat_cards.person()` of that answer starts "Empieza la reparación de tu". Tried in scratch: it passes on the branch and fails with either defect, in 0.3 s.
2. **`docs/view/SEAT_STORY_PLAN.md:171` becomes false with the merge** (read). It lists for core: "a '1 vuelta' repair last thirty and more; the order's own line promises one". The line no longer promises one. Line 155 says the same in the present tense ("the order says '1 vuelta'"). Direction: say the words were changed in #216 and that the rule (who gets the material first) is still open.
3. **Small, need not hold the merge:**
   - Founding still promises a date: `agent_actions.py:4506` says "la obra unos 300 a precios de hoy en 3 vueltas", while the chronicle's line for the same work now says "con los materiales en mano". It waits for materials like a repair does.
   - Daniel's ruling of 2026-12-27 ("the words now, the rule after"), cited in the code and the pull request, has no row in `docs/project/DECISIONS.md`.
   - `c1600/brain/undertakings.py:185` keeps 160 characters of an order's answer. The line is 35 characters longer, so the "otras obras abiertas piden" warning is now cut off there (131 of 133 such lines kept that much before, none now). Nothing reads that field back to the model or a page today.

## Checked and sound
- **Text only: holds** (run). On all five runs each differing line is the old one with only the new words changed. Money, every house's gold and stores, the open works and the generator's state are equal at every turn. So are all 891 calls of the order: verdict, gate, cost and queue. Unexplained money 0. The golden diff holds three `log.events.chars` figures and one reason.
- **The seat** (run). All 264 accepted lines through `person()`, old and new: the same sentence each time, singular and plural, repair and rebuild, damaged, in ruins and standing, with and without the warning. For example: "Empieza la reparación de tu secadero, en piedra coralina: unos 184 pesos y, si hay materiales, 1 vuelta (184 pesos la primera). Falta piedra coralina en la ciudad (otras obras necesitan 76 y hay 8): puede tardar más."
- **Other readers** (run and read). Nothing takes the number of turns out of either line except the seat's pattern. The chronicle through the seat reads well for repair, rebuild, new and the Crown's wall. The stream's ticker cuts at 140 characters: none of the 298 lines is cut (longest 132).
- **Grammar.** "1 vuelta de obra" and "2 vueltas de obra" agree, and "(220 la primera)" still points to "vuelta".
- **Truth of the new words** (run). With materials and cash in hand, 52 works from the 1586 start each took exactly the turns quoted: repairs 1; rebuilds in thatch 1, timber 2, stone 4.
- **Save and load** (run): seed 1234, 1586 start, saved with three works just opened; ten turns on, the logs equal the unbroken run's.
- **The briefing's bound:** passes. The bound already fills each event line to the 160 characters a briefing keeps, so longer lines cannot raise it.
- **The economy journal: no entry owed.** The rule is for "a change to the economy"; no rule or number moved. The reason in the golden file's history is the record, as for the two text-only changes before it.
- **The author's one failure:** GitHub passes it (the `agents` job is green and the test has no skip). The cause given is right: the same code passes with pytest's folder outside the tree, and `main` fails with it inside.

## Acknowledged
K3 (a save is a pickle tied to its code).

## Not checked
- The 28 slow tests on this machine, apart from the briefing's bound; GitHub ran them.
- The seat's page and the stream in a browser; a model cast (it costs money).
- The branch `repair-queue-b`.

## Asks
None.

## Next
None.

## State I left
`_crew_scratch/tomas/` deleted; the empty `_crew_scratch/` stays (git-ignored). `git fetch` run; no branch moved. Test runs may have added lines to `logs/`. This note is not committed.

## About my brief
Not from this change: with another `PYTHONHASHSEED`, `main` writes the keys of `town.substituted` and `fiel.short` in another order. The values are the same. A comparison of full logs has to fix the hash seed or sort the keys.

# Round 2 — 2026-12-28
**Status:** GREEN — both findings of round 1 are fixed, the merge of `main` is resolved rightly, and the gate passes here and on GitHub.
**Level:** 3 (the branch carries core and golden files; the fix itself is tests and documents). **Round:** 2 on this topic. **Took:** about 15 min.
**Looked at:** commit 836411c on `repair-queue`; `origin/main` is a06c5a9, already in the branch.

## Bottom line
Nothing is left against the merge of #216 at 836411c. Three small items stay open by choice (below).

## What I ran
- GitHub's check on 836411c: success on every job (`areas`, lint and ontology, core, agents, view, whole, `pytest`).
- Here: `ruff check .` passed; ontology up to date; `tools/golden.py` unchanged; `tools/ci_areas.py` names all four suites; those suites, not slow: 1,689 passed, 2 skipped.
- Four defects, each put into its own exported copy of 836411c in scratch, against `test_obras.py`, `test_seat_words.py`, `test_seat_guard.py` and the golden run. The copy with no defect passes (242).

  | Defect put back | What catches it |
  |---|---|
  | the order's old words | `test_rebuild_and_repair_gates` (core) and `test_the_seat_reads_the_repair_line_the_orders_layer_writes_today` (view) |
  | the order in words the seat does not know | the same two |
  | the seat's old pattern | the new view test and the three typed cases |
  | the chronicle's old words | `test_the_works_lines_agree_in_gender_and_number` and the golden run |

## Earlier findings
1. **The order's line held by no test: fixed** (run). See the table.
2. **`docs/view/SEAT_STORY_PLAN.md`: fixed** (read). Both sentences agree with the code: the wording changed in #216, who is served first is still open.
3. Small ones:
   - The ruling has its row, E84: **fixed.**
   - Founding still promises a date (`agent_actions.py:4506`, "en 3 vueltas"): **open, accepted.**
   - `c1600/brain/undertakings.py:185` keeps 160 characters of an answer, so the warning about other open works is cut there: **open, accepted**; nothing reads that field back today.

## Checked and sound
- **The merge** (run and read). The one conflict was in `tests/view/test_seat_words.py`. `main`'s form ("1 vuelta: 76 pesos") is in the old-wording cases and the new-wording ones; the four-turn case rightly keeps "(75 pesos la primera)". All pass.
- **`c1600/`** (run). Against `origin/main` the branch changes one string in `agent_actions.py` with its comment, one in `obras.py`, and one pattern in `seat_cards.py`: line for line what 8d62646 changed against its own `main`. What else moved under `c1600/` since then is `main`'s (`seat_cards.py`, `seat_play.py`, `seat_sheets.py`).
- **The guard gathers both reworded lines** (run). From the source: `agent_actions.py:5013` and `obras.py:284`, no bad form. From its played game: eight of the order's lines, repair and rebuild, one turn and several, each rewritten rightly; the chronicle's line does not come up in those six turns.
- **What the guard does not do** (run). It passes with the order in words the seat does not know: the line then reads "Reparas tu sastrería dañada en piedra coralina: unos 222 pesos a precios de hoy...", raw in tone but with no form on its list. It looks for bad forms, as its header says, not for unmatched lines. The new view test is what holds this line. Not a finding on this branch.
- **E84** (read). The row has the table's five columns and its number is used once. `repair-queue-b` is on origin (d4637c1) and is not merged. Its figures match the branch's own journal: 12 / 9 / 11 / 12 / 12 / 10 rebuilds abandoned by seed, and a player's new building abandoned on turn 6.

## Not checked
- Daniel's words quoted in E84: a session quote, which I cannot verify.
- The journal's figures on `repair-queue-b`: read there, not re-run.
- The full-log comparison, the reverse order, and the save and load of round 1 were not repeated: the simulation's code is the same as at 8d62646.
- The 28 slow tests on this machine; GitHub ran the suites.

## Asks
None.

## Next
None.

## State I left
`_crew_scratch/tomas/` deleted. Test runs may have added lines to `logs/`. This section is not committed.

## About my brief
The guide asks for one note a round (`-r2`); the caller asked for this section in the first note, so `tools/review_rounds.py` may count one round here.
