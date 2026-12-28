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
