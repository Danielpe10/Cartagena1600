# c16-qa — retiring the end-of-run HTML report (V20, branch `retire-report`) — 2026-12-21
**Status:** AMBER — the four claims hold in every case I tried, but several documents still describe the retired report as live, the server's own `CLAUDE.md` contract among them.
**Level:** 3 (asked: 3; `c1600/sim/engine.py`, `c1600/systems/censos.py`, `c1600/server/run_record.py`, and also `c1600/__init__.py`). **Round:** 1 on this topic. **Took:** about 12 min (16:12 to 16:24).
**Looked at:** commit 1bddc1f on `retire-report` (draft PR #151), base 971015c. Working tree clean apart from the author's files under `scriptoutputs/`. `main` has since moved to f1a1e6e (#153), and I also tested a trial merge with it.

## Bottom line
The simulation is unchanged, and nothing in the code calls the report any more. The run record still writes everything else and records a failed `run.txt`, and the test changes still test something real (mutants below). Before marking the PR ready, fix the stale statements: F1 is the important one, because a contract in `c1600/server/CLAUDE.md` still says `/end_run` writes `.html`. F2 to F5 are other documents. The rest is small, and F7 needs one answer from Daniel about `c1600/map/maps.py`.

## What I ran
All runs use the interpreter the caller named (pytest only), or the Docker image `cartagena-game:latest` (flask, matplotlib, pytest; it has no pytest-xdist). Each Docker run used a copy of the tree on the container's own disk, split into shards by file.
- Gate: `ruff check --no-cache .` passed. `tools/build_ontology.py --check` said up to date. `tools/golden.py` said unchanged (cartagena_1600, seed 1700). GitHub's check for 1bddc1f was success on all seven runs (lint and ontology, areas, core, agents, view, whole, pytest).
- Full suite, forward, in 8 shards: 1130 passed, 2 failed, 4 skipped, about 2 min. The suite in reverse file order, in 4 shards: 1130 passed, the same 2 failed, 4 skipped. Both failures come from the environment. `tests/agents/test_run_log.py::test_the_git_state...` is known to fail in the container. `test_guardrails.py::test_code_names_the_branch...` fails only because of the author's untracked `scriptoutputs/retire_docs.py`: with that file removed in the container, the changed files pass (34 passed, 1 skipped).
- Trial merge with `origin/main` f1a1e6e (`git merge-tree --write-tree`, which adds loose objects and moves no branch): no conflict. On the merged tree, the ontology is up to date, the golden run is unchanged, and the full suite gives 1129 passed with only the known `test_run_log` failure.
- Claim 1: I ran `tools/turn_fingerprint.py`'s `fingerprint()` on a `git archive` of main and on the branch. All 9 worlds, 310 turns and saved-world bodies are the same. My own probe used other seeds and hash seeds, plus a save and load in the middle. cartagena_1600 seed 99 ran 20 turns with a save and load at turn 8, PYTHONHASHSEED 11 on main and 12 on the branch. The default roster with seed 5 and a player ran 12 turns with a save and load at turn 6, hash seeds 13 and 14. Every turn hash is the same, and `flows.unexplained` is 0.0 every turn. I also saved a world on main and loaded it on the branch: refused without `force` (a new code version, K3), and with `force` the next 6 turns are the same as on main.
- Claim 3 and 4, mutants put back in memory through a pytest plugin, run against `tests/view/test_run_record.py`:

| Mutant | Result |
|---|---|
| `_try` re-raises | 3 failed |
| `_try` swallows without noting the error | 1 failed |
| `report.html` written again after `run.txt` | 2 failed |
| `run.txt` step removed | 5 failed |
| `finish_run` ignores a stale `run.txt` | 1 failed |
| `run.json` loses `files` after a failed export | **0 failed** (F9) |

- `runs/main.py --turns 2 --no-txt --quiet` runs. `--no-html` is now refused by argparse, and nothing in the repository passes it.

## Findings
- **F1 (read, AMBER).** `c1600/server/CLAUDE.md:22`, under Contracts, still reads "`/end_run` POST saves `.txt` + `.html` to `logs/`". Since this change the route writes only the `.txt` (`play_server.py:174-193`). Repro: `git grep -n "end_run" c1600/server/CLAUDE.md`. Breaks: a false statement in a guide. Direction: drop "+ `.html`".
- **F2 (read, AMBER).** `docs/project/PARTITION_PLAN.md:174` still says "*Next:* `export_html.build_html`, the same way". Line 179 says, in the present tense, that "`tests/view/test_report_page.py` fails if the report's script asks for an element nobody makes", but this change deletes that test. Direction: mark both as past.
- **F3 (read, AMBER).** `docs/project/FOUNDATION_PLAN.md:46` lists `c1600/server/export_html.py` among the readers of `turn_log`. Line 52 calls `export_html.build_html` "stable today", and line 190 says the plan "does not rewrite ... `c1600/server/export_html.py`". Direction: note it as retired (V20).
- **F4 (read, AMBER).** `docs/core/SOCIETY_FAITH_INQUISITION.md:32` and `:156` give item F3 (retire the cosmetic "Esclavos / Palenque inminente" gauge) as living in `c1600/server/export_html.py`. With that file gone, F3 is either done or moot, and the document does not say which. Direction: close F3 with V20.
- **F5 (read, AMBER).** `docs/project/ARCHITECTURE.md:40`, the line this change wrote, gives `c1600/map/plan_lots.py 452` as the row's largest file. The row also names `tools/`, which holds `tools/art/art.py` (761 lines) and `tools/bake_off.py` (653), and it names `build_*.py`, which matches no file. It also gives `export_html.py` as 2,535 lines, its size before the move; it had 1,102 lines when it was deleted. Repro: `wc -l tools/*.py tools/*/*.py c1600/map/*.py`. Direction: correct the figure, or name the column's scope.
- **F6 (read, low).** A comment at `compose.yaml:63` says that on stop the server writes "world, run.txt, report.html...". Direction: drop `report.html`.
- **F7 (read, low).** `c1600/map/maps.py` now has no caller: its only importer was `export_html.py:29` (`_build_caribbean_map_b64`). `requirements.txt:18-19` still pins matplotlib "for the Caribbean map (maps.py)", and `docs/view/STATE.md:12` lists `maps.py` as part of "the real plan map". Direction: retire it with the report or say why it stays (Asks).
- **F8 (read, low).** The old-name table at `c1600/sim/worldstate.py:173` still maps `export_html` to `c1600.server.export_html`, which no longer exists. It has no effect, because no save pickles anything from that module (claim 1's save and load runs agree). Direction: drop the name.
- **F9 (run, low; the gap was already there).** No test checks that `run.json` lists its `files` after an export fails: the mutant that drops `files` after a failed `run.txt` passes all of `test_run_record.py`. On main, the same mutant (on `report.html`) failed only by accident: `report.html` failed wherever matplotlib was missing, and `finish_run` then did not refuse. The reworked test has the same structure as before, so this change did not weaken it. Direction: assert `meta["files"]` in `test_every_turn_is_written_and_the_end_writes_the_rest`.
- **F10 (read, cosmetic).** At `tests/view/test_run_record.py:38-39`, the stand-in that breaks `export_txt` is named `no_summary` and raises "no summary", although `summary.md` is the file the test asserts is written. The comment at `:108` still says "its old txt/html land in out/logs". Direction: rename it, and fix the comment.
- **Seen, not caused by this change (read).** `static/game.html:355` loads `<img src="/caribbean_map">`, and `game.js:2246` draws the fleet overlay over it, but no route `/caribbean_map` exists in `c1600/server/` (on main either). `maps.render_caribbean_map_png` was written for that route. Hand-off to Walter.

## Acknowledged
- K3: a save from main is refused on the branch unless forced, as for any change to the code.
- K10: the change adds a dated remark to the line. Its "`run_turn` is 91 lines" is true (I counted 91, from `def` to `return`).

## Checked and sound
- Claim 2: `git grep` outside `docs/archive` for `export_html`, `report.html`, `build_html`, `report.js`, `report.css`, `_fill_report`, `_convent_card` and `no-html` finds no call left in code, routes, `static/game.js` (`saveRunLog` reads only `d.ok` and `d.error`), `tools/finish_run.py`, `run_record` or the tests. The same holds on the merged tree.
- The layer exception for `c1600.sim.engine` to `c1600.server.export_html` is removed in `c1600/__init__.py`, and the ontology's counts drop by exactly the edges that go (the check passes).
- Every deleted test (`test_report_page.py`, the HTML halves of `test_censos_report.py`, `test_report_data_cannot_end_the_script_block`, the report pages in the guardrail lists) tested only deleted code. The `run.txt` halves stay.
- The `/end_run` route still holds the step lock and checkpoints the record: `test_the_game_page_end_run_is_a_checkpoint...` passes in Docker with flask.
- `engine.run_turn` and `play_server.py` do not grow. No money path, constant or random draw is touched.

## Not checked
- The game page in a browser (its "Guardar log" button). I read the code only.
- `tools/test_fast.py`: the image lacks pytest-xdist, and the tool would fetch it from PyPI, a host the guide does not allow. I used my own shards instead.

## Asks
- `c1600/map/maps.py` and matplotlib: should they go with the report (nothing calls them now), or stay for a `/caribbean_map` route that the game page asks for and the server does not have?
- K10 in `crew/ACKNOWLEDGED.md` was edited by this change. Is a dated remark from a session acceptable there, or do only you edit that file, as its header says?

## Next
- Next: Walter - trace the game page's `<img src="/caribbean_map">` (`static/game.html:355`): no route serves it.
- Next: Laura - the stale report mentions in F2 to F6.

## State I left
- My scratch folder, `scriptoutputs/tomas/` (the caller's choice of folder, in place of `_crew_scratch/tomas/`; it held the exported trees, logs and probes), is deleted.
- My test runs in the venv created the empty folders `logs/` and `logs/_test_runs/` in the worktree, and I left them.
- I left the author's files `scriptoutputs/retire.py` and `scriptoutputs/retire_docs.py` alone. Loose git objects remain from one `merge-tree --write-tree`.

## About my brief
- The guide's quick route, `tools/test_fast.py`, installs pytest-xdist from PyPI when the image lacks it, which conflicts with the guide's "no other host". The image named in `docs/project/DOCKER.md` (built 2026-12-06) has no xdist.
- `test_code_names_the_branch...` walks every `.py` file under the root except `logs`, `runs` and dot or underscore folders. A git-ignored scratch script in `scriptoutputs/` therefore fails the suite locally, so a reviewer's own scratch can turn a run red.
