# c16-qa — PR #115 (`vista-3d-camera`): the server and brain lines of the 3D view — 2026-12-19
**Status:** AMBER — nothing here changes a run or the golden figures and the gate is green, but the new text cleaning in `spectate.py` has no test (three defects put back, 106 tests still pass), and the deals panel still shows a raw `IMPORT`.
**Level:** 2 (asked: 2; `c1600/server/spectate.py`, `c1600/brain/cerebro_cartagena.py`; no file reaches level 3). **Round:** 1 on this topic. **Took:** about 15 min (10:06 to 10:21).
**Looked at:** commit 4a6cd16 on `vista-3d-camera` (merge of `origin/main` 4535176 in), worktree clean apart from git-ignored files.

## Bottom line
It is safe to mark ready as far as the simulation is concerned: the golden run is unchanged, GitHub's gate passed on 4a6cd16, and the new route answers `{}` with status 200 and does not crash when `tools/art`, numpy or Pillow is missing. Before or soon after merging, add a test for `_goods_es`, `_thoughts_es`, the three new `_PARTY` names and the `costo` pattern. Put `IMPORT` (and `STOCK`, `FLOTA`, `AGUADORES`) in `_PARTY`. Translate before `_clip`, not after.

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`. Brain offline only (`CEREBRO_PROVIDER=offline`, no `.env` in the worktree), journal sent to my scratch folder, decisions file to nowhere (`golden.clean_room`).
- GitHub check for 4a6cd16 (public API): `lint and ontology`, `view`, `agents`, `whole`, `pytest` all **success** (run 50502746180, 15:06 to 15:10 UTC). `areas` chose view, agents and whole; core was not needed by its rule.
- `python tools/golden.py`: **golden run unchanged** (3 s).
- `python tools/build_ontology.py --check`: **ontology up to date** (37 s).
- `pytest tests/view/test_ashes_view.py -p no:cacheprovider`: 19 passed (3 s).
- Tests of the tests, with a defect put back by a pytest plugin in my scratch folder (`-p tomas_defect`):
  - On `tests/view/test_ashes_view.py`: en_obra built ruin-first, **1 failed**; the route answering `{}`, **1 failed**. The new test catches both.
  - On `tests/view tests/whole/test_mvp_acceptance.py -m "not slow"`, for each of three defects (`_goods_es` made a no-op; `CORONA`/`EXTERIOR`/`CAMPO` taken out of `_PARTY`; the `(costo …)` parenthesis put back on the ticker line): **106 passed, 3 skipped** each time (52 s each).
- Probe `probe_es.py`: offline brain wired with `agent_actions.wire`, three cast houses. Each event's line was compared through `_event_line_raw` and `_event_line`, and each thought's `action_result` before and after `_goods_es`.
  - `cartagena_1600`, seed 1700, 40 turns: 1,006 events, 64 lines changed; 160 thoughts, 8 changed.
  - `default`, seed 42, 100 turns: 2,137 events, 153 lines changed; 400 thoughts, 63 changed.
  - Every replacement, grouped by the text around it: each id was a good in a good's place ("compró 3.8 madera", "arancel (pan:21.6)", "el insumo (oro en polvo)", "44% del vino robado"). I found no mangled word.
- Ticker length: `default` 42, `cartagena_1600` 1700 and `default` 1700, 100 turns each: 7,492 lines, none over `TICKER_CHARS`. A made-up line goes over (finding 3).
- Trade parties: `default` 42 and `cartagena_1600` 1700, 40 turns each. I counted every buyer or seller that is not a house, and the ones that reach the six deals shown (finding 2).
- The route with `tools/art` missing (`spectate._ROOT` pointed at an empty path), with `numpy` blocked and with `PIL` blocked: each gave 200 and `{}`. Normally it gives 200 with 30, 59 and 59 entries.
- The two views' tables: for every building in each stage, the route's family is the same one the PNG route's `drawn()` picks, including its `k in sprites` filter: 0 differences. No building is in two families of one table.

## Findings
1. **AMBER (run). The new text cleaning has no test.** `c1600/server/spectate.py:305-326` (`_PARTY` additions, `_goods_es`, `_thoughts_es`) and `:385` (the `costo ` pattern). The offline line at `c1600/brain/cerebro_cartagena.py:1454` is not tested either (grep finds no test that names it). With each of the three defects above put back, `tests/view` and `test_mvp_acceptance.py` pass in full. Reproduce: plugin that sets `spectate._goods_es = lambda t: t`, then `pytest tests/view tests/whole/test_mvp_acceptance.py -m "not slow" -p <plugin>`. Breaks: the house rule that a claimed fix has a test that fails without it. Direction: one test in `tests/view/test_spectate_ticker.py` that feeds a "(costo …)" event with `12×cut_timber` and a thought whose `action_result` is "(gold_dust)", and reads a `CORONA` trade from `_build_state`'s trades.
2. **AMBER (run). Raw `IMPORT` still reaches the deals panel.** `spectate.py:305-306` names `CORONA`, `EXTERIOR` and `CAMPO`. The trades also carry `IMPORT`, `STOCK`, `FLOTA` and `AGUADORES`, and `:551-552` passes these through as they are. `IMPORT` was a party in the six deals shown in 13 of 40 turns on `cartagena_1600` seed 1700 and 4 of 40 on `default` seed 42; the first was turn 7, "TOWN ← IMPORT, paper_bundle 5 × 46.2". The other three were not among the six in these runs. Breaks: the PR's claim that names are put in Spanish "before viewers see them". Direction: add the four to `_PARTY`, or show any all-capitals party through one table shared with the ledger's names.
3. **Low (run, on a made-up line). `_goods_es` runs after `_clip`, so a ticker line can go over `TICKER_CHARS`.** `spectate.py:363-365` translates the line only after `:398-400` has cut it to 140. A 136-character line with "del tools y gold_dust" comes out at 146 characters. None of the 7,492 real lines did. The same order also yields "44% del herramientas robado" (a real event in the `default` run). Direction: translate the description before `_clip`.
4. **Low (run). The route needs numpy and Pillow only to read three dicts, and it fails without a word.** `spectate.py:598-620` imports `tools/art/ashes.py`, which imports numpy and PIL at the top. A server copy that lacks either one, or lacks `tools/art`, answers `{}`, and the 3D view draws every house whole. No log line says so. The route also leaves `tools/art` at the front of `sys.path` for the process, as the sprite route at `:1127-1130` already did on `main`. Today no module name collides with it (I checked: `art`, `ashes`, `touchups`, `build_*`). Direction: put `SCORCHED_OF`, `RUIN_OF` and `WORKS_OF` in data the game owns (a `c1600/map` module or a JSON in `studio/`), so the route needs neither `tools/` nor numpy, and print one line when it falls back.
5. **AMBER (read; on `main` before this branch, and the branch adds a place).** `studio/ontology.json` → `code_layout.outside_the_package."tools/"` says "scripts people run; never imported by the game", and so does `docs/project/STRUCTURE.md:31`. That has been false since 2026-12-05: `spectate_stage_sprite` imports `tools/art/ashes.py`, and `c1600/map/real_map.py:48` loads `tools/maps/build_map.py`. This route is the third place. The layer rule itself holds: the check reads only imports between `c1600` modules, and `--check` passes. Direction: the same as finding 4, or say in `build_ontology.py` and `STRUCTURE.md` which game modules read `tools/` and why.
6. **AMBER (read). Statements in documents this branch edits.**
   - `docs/README.md:66`: the `FX_PLAN.md` row says both "not yet on `main`" and "all its branches are on `main`". The second is true (#66, #71 to #74).
   - `docs/view/VISTA_PLAN.md:87`: says `main.js` is "about 2,100 lines". It has 3,895 (2,007 on `main`).
   - `docs/view/VISTA_PLAN.md:91`: "What the page reads" lists map, state, thoughts and step, but not `/api/spectate/stages`, which the page reads at `main.js:3824`.
7. **Low (read). The new test's comment is false.** `tests/view/test_ashes_view.py:350` says "CI installs pytest only". `.github/workflows/tests.yml` installs flask, Pillow and numpy, so the test runs in CI and is not skipped. The test also adds `tools/art` to `sys.path` for the rest of the session. Direction: fix the comment.
8. **Low (run; outside this change, on `main` too).** The ticker writes "encargó 6 de chocolate de maracaibo" in lower case. The route ids changed at `spectate.py:391-393` have no `maracaibo`.

**Answers to the questions asked.**
- Simulation results: no change. The golden run is unchanged. The changes only format what the routes send: `_thoughts_es` copies each dict, and the brain's own thoughts and the run record keep the raw text.
- Layers: the rule holds. The server reaching into `tools/` was already done on `main`, but it breaks a written statement (finding 5).
- Mangling by `_goods_es`:
  - None found in real text. Matching is longest-first and exact-case, between word boundaries, and `_` counts as part of a word, so "cloth" never matches "clothing" or `cut_timber`. The Spanish ids (`cal`, `teja`, `piedra`, `chocolate`) map to themselves.
  - A text that is not a string passes through unchanged, and so does a thought that is not a dict.
  - A thought with no `action_result` gains `action_result: null`; both pages test it as falsy (`spectate.html:1562`, `main.js:3658`).
  - The only faults are the length and grammar of finding 3.
- The route without `tools/art`: safe; it answers 200 and `{}`, and the page falls back (`main.js:3824-3825`).
- The new test is worth having: it fails on both route defects I tried. The text functions are untested (finding 1).

## Acknowledged
- K10: `c1600/server/play_server.py` is not touched; `spectate.py` grows by 51 lines, all helpers and one route, none in `run_turn`.

## Checked and sound
- No money moves: no line touches `ledger`, an engine book or a random draw. The offline voice change is one string; its `rng.choice` draws the same number of times.
- `_GOOD_RE` is built once from `cerebro.GOOD_ES`, which nothing changes at run time (grep). Ties of the same length keep dict order, so the result is the same for any `PYTHONHASHSEED`. Two threads building it at once do no harm.
- The stages tables match the PNG route's choice for all 148 entries. `en_obra` puts the drawn works first, then the ruin, as `drawn(WORKS_OF) or drawn(RUIN_OF)` does.
- The notables' lines in `studio/maps/cartagena_real.world.json` are now strings or `{say, hour}`. The server only passes them on (`spectate.py:1071`), and `spectate.html:1331-1332` handles both forms.

## Not checked
- The 3D page itself, the look data and the docs' visual claims: studio QA's work, as asked.
- The suite in reverse order, a save and load, the money invariant: level 3 only, and no claim is about them.
- The full quick suite in one process: GitHub's check for 4a6cd16 ran it (view, agents, whole) and passed. I did not run `core`, which the area rule skipped. The golden run, which core checks, I ran myself.
- `ruff check .`: read from the check (`lint and ontology`, success).

## Asks
- Should the stage tables (`SCORCHED_OF`, `RUIN_OF`, `WORKS_OF`) move out of `tools/art/ashes.py` into data the game owns, so that "tools are never imported by the game" becomes true again? The other way is to write the three exceptions into the rule.

## Next
- Next: Danilo - `studio/ontology.json` `outside_the_package."tools/"` and `docs/project/STRUCTURE.md:31` say tools are never imported by the game; `spectate.py` (twice) and `real_map.py` import from them.
- Next: Walter - trace `state.trades[].seller` in `/api/spectate/state` for every party that is not a house (`IMPORT`, `STOCK`, `FLOTA`, `AGUADORES`), on the 2D and 3D deal panels.

## State I left
- Scratch folder `_crew_scratch/tomas/` deleted (`probe_es.py`, `tomas_defect.py`, outputs, the brain journal).
- Logs: `logs/_test_runs/`, `logs/cerebro_journal.txt` and `logs/decisions.jsonl` changed at 10:13, while my test runs were going. The servers on ports 5000 and 5001 also write to `logs/` in this folder, so I cannot tell which writer each change came from. I did not touch the servers.
- Files of others seen and left alone: `logs/qa_ruins3/` (10:16), `logs/fix/`, `logs/qa_2026-12-17/`, `logs/qa_b4b5b7/`.
- A read-only `find` I ran in the background has finished. It listed, besides the two logs above, files written by others while I worked: `logs/fix/ruin/` (pictures and a `main_prev.js`) and `logs/qa_b4b5b7/`. I left them alone.

## About my brief
- The brief says to read GitHub's check at level 2. The area rule leaves out `core`, and `core` is where the golden run is checked, so a level 2 change to the server never gets a golden check in CI. I ran the golden run myself because the caller asked about it. A line in the brief on what the area rule leaves out would help.
