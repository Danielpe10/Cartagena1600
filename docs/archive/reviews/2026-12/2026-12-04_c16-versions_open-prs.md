# c16-versions - map of the 12 open pull requests and the order to land them - 2026-12-04

**Status:** AMBER - nothing lost and every PR to `main` is green and clean, but `main` is unprotected, #12 has never been checked (its base is not `main`), and the construction pair (#11/#12) will conflict with the clock/rulings stack (#14) in `engine.py`, `tests/golden/rule_city.json`, `tests/test_politics.py`, `tests/test_sim.py`.
**Looked at:** `origin/main` = `139666e` after `git fetch`; heads as listed below; GitHub public API (GET). Used `git merge-tree --write-tree` (adds loose objects, moves no branch). Nothing checked out. Tree-level merges only; the gate was not run on any merged tree.

## Bottom line
Land with "Create a merge commit" only: **#14, then #4, then #8, then #12 (after a merge of `main` into `construction-works`, hand work)**. #14 fully contains #13, #10, #9, #7, #6, #5, #3, so those seven close as merged once #14 lands. #11 is fully contained in #12, so it closes when #12 lands (or land #11 first and then #12). Re-run `tools/golden.py` and the suite after #14, and again after #12.

## Containment (`git merge-base --is-ancestor <head> origin/<branch>`)
| PR | branch -> base | head | commits over main | contained in |
|---|---|---|---|---|
| 14 | rulings-1204b -> main | e659af2 | 26 | none (top of the stack) |
| 13 | rulings-1204 | 6943ba4 | 25 | #14 |
| 10 | clocks-calendar | 09d10a8 | 18 | #14, #13 |
| 9 | clocks-words | df51cda | 16 | #14, #13, #10 |
| 7 | clocks-voyages | b802421 | 15 | #14, #13, #10, #9 |
| 6 | governor-chest | eaea839 | 14 | #14, #13, #10, #9, #7 |
| 5 | small-defects | 8ddde75 | 3 | #14, #13, #10, #9, #7, #6 |
| 3 | foundation-step1-fixes | fdcdf5c | 2 | #14 ... #5 and #4 |
| 4 | crew -> main | 7708c88 | 16 | none (but its 2 code commits are #3's; the rest is crew files and notes) |
| 8 | art-ashes -> main | 29e0a0e | 11 | none |
| 12 | construction-works -> construction-goods | 48a3ef4 | 29 | none |
| 11 | construction-goods -> main | df4497b | 11 | #12 |
Your belief holds: #13 contains #5, #6, #7, #9, #10 and #3; #14 contains #13 (one commit more, e659af2). Four independent tops: #14, #4, #8, #12.

## Checks and mergeability (API, 2026-12-04)
All 12 report `mergeable: true`, `mergeable_state: clean`. Check `pytest` on the head sha: success for #14 (20:52Z), #13 (20:40Z), #11 (17:03Z), #10 (16:23Z), #9 (15:20Z), #8 (16:29Z), #7 (15:13Z), #6 (15:08Z), #5 (15:06Z), #4 (20:37Z), #3 (2026-12-03 19:31Z). **#12: no check run at all** (the workflow runs on pull requests to `main` only; its base is `construction-goods`). `main` branch `protected: false`.

## Dry-run merges (tree only)
- main + each of #14, #13, #4, #8, #11, #12 alone: no conflict.
- #14 + #8: none. #14 + #4: **conflict in `docs/project/DECISIONS.md` only** (both add rulings; a hand merge of text, keep both).
- #14 + #11: conflicts in `tests/golden/rule_city.json`, `tests/test_politics.py`, `tests/test_sim.py`.
- #14 + #12 (includes #11): the same three plus `engine.py`. Both sides also touch `config.py`, `governor.py`, `town.py`, `agent_actions.py`, `studio/ontology.json`, `export_html.py`, `play_server.py`, `buildings/farm.py`, `cerebro/cerebro_cartagena.py`; those merged by text. So the golden file conflicts: after resolving, regenerate it with `tools/golden.py`, regenerate `studio/ontology.json` (`tools/build_ontology.py`), and run the suite.
- #8 touches only `docs/view/WORKSTREAM_ART.md`, `studio/README.md` and `docs/archive/reviews/2026-12/2026-12-04/`: no overlap with the others.

## Crew review notes (in `docs/archive/reviews/`)
| PR | note | verdict |
|---|---|---|
| 3 | 2026-12-03_c16-qa_step1-fixes-recheck | AMBER, fit to keep |
| 5, 6, 7, 9, 10 | 2026-12-04_c16-qa_clocks-and-defects (reviewed cc2ef08, i.e. up to #10 before its last fix) | AMBER, fit to merge; speech-scrub damage and model-call cost raised. Head 09d10a8 ("review fixes") is after the note and not re-reviewed |
| 13 | 2026-12-04_c16-qa_rulings-1204 (reviewed 16a3c3c) | AMBER, fit to merge; two later commits (e0dabba fixes, 6943ba4 Daniel's answers) not re-reviewed |
| 14 | none for e659af2 (contentment, simple interest, effect at base, golden re-written, 337 lines) | NO REVIEW |
| 11 | 2026-12-04_c16-qa_pr11-construction-goods (reviewed head df4497b) | AMBER, fit to merge |
| 12 | 2026-12-04_c16-qa_pr12-construction-works (reviewed head 48a3ef4) | AMBER, fit to merge with 1586 start off (the default) |
| 4 | no note about the crew branch itself (it carries the notes above) | NO REVIEW |
| 8 | none (art notes under `docs/archive/reviews/2026-12/2026-12-04/` are the art session's) | NO REVIEW |
Also on `construction-contracts` (not a PR, worktree at 418b113): Tomas note on 9d2287c, AMBER. The stack/landing note (2026-12-04_c16-versions_stack-and-landing) already says construction-goods/works need a hand merge of `main` after the stack.

## Landing order
1. #14 (merge commit). Then close #13, #10, #9, #7, #6, #5, #3 as contained (GitHub will show them merged anyway once their commits are on `main`).
2. #4 (crew); first resolve `docs/project/DECISIONS.md` in a merge of `main` into `crew` (text only).
3. #8 (any time; independent).
4. #12: the owner merges `main` into `construction-works`, resolves the four files, regenerates golden and ontology, pushes; retarget #12 to `main` so the `pytest` gate runs; merge; close #11 as contained.
Blockers: #12's base; golden/engine conflicts; #14 and #4 with no review; #13 and #10 post-review commits.

Next: Tomas - review e659af2 (#14 over #13) and a merged tree main+#14+#12 after the conflict hand-merge.
Next: Laura - `docs/archive/reviews/2026-12/2026-12-04_c16-versions_stack-and-landing.md` says clocks-calendar has no pull request; it is now #10, and the stack's tops are #14 and not clocks-calendar.
Not verifiable here: the other laptop's uncommitted work; the gate on any merged tree. Scratch `_crew_scratch/versions/` left (prs.json only).
