# c16-qa — pins, lint gate and two type-hint imports (branch `ci-pins-lint`) — 2026-12-05
**Status:** AMBER — every claim holds in the cases I ran, but the CI comment names a test file this branch does not have, a renamed pin would silently skip the Flask tests, and two documents still say the requirements are unpinned.
**Looked at:** commit 0ae717d on `ci-pins-lint` (parent 6177c13, `main`); working tree clean.

## Bottom line
Fit to merge as far as behaviour goes. The turn log, the golden run, the tests and saves are the same as on `main`, and the lint gate catches the defect it was built for. Before merging, fix the CI comment (or merge after `player-gates`), and make the install step fail when it does not find four pins. Ask Daniel to update K9 and the security brief.

## What I ran
Interpreter: the one the caller named (`python`, 3.13 here; CI uses 3.12). `ruff` on the PATH is 0.16.9, the pinned version. `python -m ruff` is a second install, 0.17.6.
- `ruff check .` in the worktree and in a clean `git archive` of HEAD: "All checks passed!" with both ruff versions.
- The same `ruff.toml` on a clean export of `main`: 2 errors (`PlayerBuilding` in `engine.py`, `SimEngine` in `player.py:659`). So the gate catches the defect this commit fixes.
- `python tools/build_ontology.py --check`: up to date, exit 0. `python -m pytest tests -q -p no:cacheprovider`: 243 passed (53 s). `python tools/golden.py`: unchanged.
- The CI line `grep -E '^(flask|flask-cors|pytest|ruff)==' requirements.txt`: 4 lines (`flask==3.1.3`, `flask-cors==6.0.5`, `pytest==9.1.1`, `ruff==0.16.9`). `requirements.txt` has LF line endings.
- The pins against what is installed here: flask 3.1.3, flask-cors 6.0.5, pillow 13.0.0.post1, numpy 2.5.3, matplotlib 3.11.2 and pytest 9.1.1 match exactly. ruff matches the binary on the PATH.
- Import order, in clean exports of `main` and HEAD, `python -I`: `import player, engine` and `import engine, player` both work. On HEAD, `engine.PlayerBuilding is player.PlayerBuilding`. `typing.get_type_hints(SimEngine.add_player_building)` resolves to `PlayerBuilding`.
- Saves across versions: scenario `cartagena_1600`, seed 1700, a player with a farm, 5 turns, then save. Loading a `main` save on HEAD, a HEAD save on `main`, and each on itself (with `force=True`) gave the same state in all four cases: 3 more turns run, player gold 49,639.6, and the building's class is `player.PlayerBuilding`.
- Turn log: scenario `default`, seed 1700, a player added, 15 turns, SHA-1 of the whole log: `09ba54f1…` on both `main` and HEAD.

## Findings
**F1 (read, run) — the CI comment names a test that is not on this branch.** `.github/workflows/tests.yml:31-32` says Flask is installed "so the server's routes are tested too (tests/test_player_gates.py)". That file exists only on `player-gates` (commit b09433b). On this branch no test imports Flask (`grep` over `tests/`), so installing it changes nothing yet. This is a false statement in a workflow comment. Direction: merge after `player-gates`, or word the comment for what is there.

**F2 (run) — if a pin is renamed, the Flask tests stop running and nobody is told.** The install step keeps only lines that match `^(flask|flask-cors|pytest|ruff)==` exactly. Repro: change `flask==` to `Flask==` in a copy of `requirements.txt`. The grep returns 3 lines with exit 0, and pip installs without Flask. `tests/test_player_gates.py` (on `player-gates`) starts with `pytest.importorskip("flask")`, so its tests would be skipped and CI would stay green. The same happens if the pin changes to `~=` or `>=`. A missing pytest or ruff fails loudly; a missing Flask does not. Direction: fail the step unless the grep finds 4 lines (or install with `pip install -r` plus a check), and/or turn the skip into a failure in CI.

**F3 (read) — two documents still say the requirements are unpinned.**
- `crew/ACKNOWLEDGED.md:15` (K9: "gives lower bounds, not pinned versions").
- `.claude/agents/c16-security.md:25` ("`requirements.txt` (unpinned lower bounds)").

Both are out of date once this branch merges. Only Daniel edits these two files: see Asks.

## Acknowledged
- K3 (saves are pickles tied to the code version). Any edit to `engine.py` or `player.py` changes `worldstate.code_version()`, so a save from `main` refuses to load on this branch without `force=True`. That is by design, and `force=True` loads it unchanged (above).
- K9 (unpinned requirements): resolved by this branch; see F3.

## Checked and sound
- No behaviour change: same turn-log hash, golden unchanged, 243 tests pass.
- No import cycle: `player` imports `engine` only under `TYPE_CHECKING`, and both modules use `from __future__ import annotations`, so neither annotation is evaluated at run time.
- Pickles still name `player.PlayerBuilding`; the new name in `engine` does not enter a save.
- `ruff.toml` excludes `_crew_scratch`, `art_raw` and `qa_out`. A wider `--select F` run finds 72 more items (unused imports, unused variables, and two F811 in `engine.py:94` that are also on `main`); none comes from this commit, and the brief's choice of rules leaves them out on purpose.

## Not checked
- Whether pillow 13.0.0.post1, numpy 2.5.3 and matplotlib 3.11.2 install on Python 3.12, the version the header names: CANNOT TELL. I may not reach PyPI, and here they run on 3.13. CI installs only the four tool pins, so it does not check them either.
- The workflow on GitHub itself (it runs on the pull request).

## Asks
- K9 in `crew/ACKNOWLEDGED.md` and line 25 of the security brief: remove them, or reword them to "pinned since 2026-12-05", once this branch merges?

## Next
Next: Sofia - read the pinned versions and the CI install step against the security brief (supply chain; F2).

## State I left
`_crew_scratch/tomas/` made for the exports and probes, then deleted. `_crew_scratch/` stays, empty and git-ignored: it did not exist in this worktree before I started, and the guide says never to delete it. The test and golden runs appended to `logs/` in this worktree as usual. This note is not added or committed.

## About my brief
Nothing new. A second ruff on the machine (`python -m ruff` is 0.17.6, `ruff` is 0.16.9) could mislead a reviewer about which version passed. I ran both.
