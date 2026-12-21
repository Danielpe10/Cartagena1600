# c16-qa — is `structure-phase1` fit to merge (the game moved into the `c1600` package) — 2026-12-05
**Status:** AMBER — every claim held in every case I ran (the turn log is byte-identical to `main` in 41 runs, no module is loaded under two names, paths resolve, a save from `main` loads and plays on), but one new test fails on a working copy that ran Python on `main` before the checkout, and four documents still describe the old layout.
**Looked at:** commit fe28410 on `structure-phase1`, against `main` 1d78a91 (its parent; `origin/main` has not moved). Working tree clean.

## Bottom line
The move can be merged: it changes nothing a run does. I compared full turn logs, the run record, the server's routes and the tools between `main` and the branch, and found no difference. Before or just after merging: tell people to delete the leftover `agents/`, `buildings/` and `cerebro/` folders, or relax `tests/test_structure.py:25`. Otherwise the suite goes red on Daniel's laptop after the pull. Then fix the stale lines in `ARCHITECTURE.md`, `STRUCTURE.md`, `CLAUDE.md` and the ontology. Six new files on `human-seat` import the old names. Git merges them without a conflict and they fail at import.

## What I ran
Interpreter: the machine's only Python (3.13). `flask`, `matplotlib`, `pillow`, `numpy` and `ruff` are present. No provider key and no `.env`; every brain ran offline or with a scripted provider.
- Gate on the branch: `tools/build_ontology.py --check` (up to date); full suite `-p no:cacheprovider` **397 passed** (2 min 17 s); the same with the 26 test files in reverse order, **397 passed** (2 min 20 s); `tests/test_structure.py` alone, 5 passed; `tools/golden.py` reported "golden run unchanged"; `ruff check .` reported "All checks passed" (ruff 0.16.9).
- **Claim 1 (turn log unchanged).** I exported `main` with `git archive` into my scratch folder. One probe script ran the same 41 cases in each tree and hashed the whole turn log (sha256 of the sorted JSON). It did this under `PYTHONHASHSEED=0` and again under `777`, about 100 s a tree:
  - All four scenarios (`default`, `frontier`, `ciudad`, `cartagena_1600`) × seeds 1700, 42, 7, 2024 × with and without a player, 40 turns each (32 runs).
  - The 1586 start (`START_1586_THIRDS`) on `cartagena_1600` seeds 42 and 7, on `default` seed 7 and on `frontier` seed 42, mostly with a player.
  - The golden script's orders plus a player and a cast of two. Its 15 orders all passed the gates; they cover guild, join, leave, petitions, stock, price, spy, letter, gift, hire, offer, standing for the Cabildo and the Governor's tax. I ran it on seed 42 for 40 turns, seed 7 for 30 turns with a save and load at turn 15, and seed 1700 for 30 turns with a save and load at turn 10.
  - A cast run with the scripted `_typed` provider from `tests/test_mvp_acceptance.py`, typed orders and the Governor speaking every 4th turn: seed 42 for 20 turns and seed 7 for 12 turns. All 12 of the brain's decisions in a 6-turn check were applied. The brain's thoughts were hashed too.
  - Result: **41 of 41 identical between `main` and the branch, under both hash seeds.** Every hash was also the same under both hash seeds. A run with a save and load in the middle gives the same log as a run without one.
- **Run record and server.** I started the server through the root shim from exported copies of both trees: `python play_server.py --spectate --no-browser --start 1586 --player "Don Diego" --turns 3`, ports 5871 and 5872. Then I called the routes, stepped 4 times (3 × 200, then 409), called `/end_run` and stopped it with SIGINT. `turns.jsonl`, `map.jsonl`, `decisions.jsonl`, `thoughts.json` and `run.txt` are byte-identical between the two trees. `run.json` differs only in the port, the times, the folder and `code_version`. I also ran the CLAUDE.md play command (`--player "Don Diego" --archetype hacendado`): `/`, `/api/player/inventory`, `/api/map` and `POST /turn` answered 200, and Ctrl+C wrote "Partida guardada (server stopped)".
- **Claim 2 (one copy of each module).** A `sitecustomize` hook (on `PYTHONPATH`, scratch only) listed every game module object alive at exit, grouped by file. I ran it on:
  - the server through the shim (58 modules, no file twice, no old name loaded)
  - `python -m c1600.brain.cerebro_cartagena --turns 2`
  - `runs/main.py --turns 3`
  - `tools/` golden, build_ontology `--check`, econ_ledger, skill_effect, works_solvency, politics_count, agent_trial (offline), agent_eval, finish_run
  - `tools/maps/` build_map and preview_ashes
  - `tools/art/` build_tileset, build_characters, ashes preview, touchups, `art.py status`
  - the full test suite (397 passed), including its subprocesses.

  No module was loaded twice in any of them. The one case is `tests/test_sim.py`, loaded as both `test_sim` and `tests.test_sim`; that is a test file and the same on `main`. `main`'s server, for comparison: 51 modules, all under their old top-level names, no file twice, and `play_server` never imported by name.
- **Claim 3 (paths).** I served the routes from a working directory inside `docs/`: all 200, and `app.static_folder` is the repository's `static/`. In an exported copy, the art builders wrote to the copy's `static/`, and their output is byte-identical to `main`'s. `build_map` rebuilt `cartagena_real.grid.json` identical to the committed one. Run records, the journal and decisions landed in the copy's `logs/`.
- **Claim 4 (saves).** I loaded a save that `main` wrote at turn 10 of the scripted run on the branch. Unforced, it is refused with the code-version message. Forced, it loads: the classes come from `c1600.*` and nothing is loaded under an old name. Playing 20 more turns gives a log identical to the branch's own uninterrupted run. `main`'s server `world_final.sav` also loaded forced and played 5 more turns with no unexplained money. `code_version` (in a scratch copy): an edit to `c1600/brain/` leaves it unchanged, an edit to `c1600/server/` changes it, and an edit to the root shim does not.
- **Claim 5 (nothing lost).** `git diff -M --name-status main structure-phase1`: no file deleted. 55 renames, 45 files changed in place, 9 new (8 `__init__.py`/shim targets plus `tests/test_structure.py`). I filtered every changed line that is not an import and read what remained, file by file. I found only:
  - import-only changes, including the ones folded onto one line and two `__import__` strings in `agent_actions`;
  - root-path fixes in `play_server`, `spectate`, `run_record`, `real_map`, `ashes_layer`, `ashes_view`, `agent_actions.DECISIONS_FILE`, the brain's `ROOT`/journal and the two art builders;
  - the `sys.path` guards removed from `engine.py` and `spectate.py`;
  - `worldstate`'s `code_version`, `_Unpickler` and `new_module_name`.

  `engine.run_turn` is 1,009 lines before and after. `play_server` (5,768) and `export_html` (2,535) did not grow.
- **Defects put back** (pytest plugins loaded with `-p`, in scratch):
  - Flask serving `static/` from the package folder: caught by `test_the_server_serves_every_file_the_stream_view_asks_for`.
  - `c1600.ROOT` pointing at the package: caught by `test_ashes_layer`.
  - No old-name mapping in the unpickler: caught by `test_a_save_written_before_the_move_names_classes_that_still_load`.
- I trial-merged the open branches with `git merge-tree --write-tree` (it adds loose objects and moves no branch). `git fetch` found `main` unchanged.

## Findings
1. **AMBER (run). `tests/test_structure.py:24-25` fails on a working copy that has run Python on `main`.**
   - What happens: after the checkout, git removes the tracked files but leaves `agents/`, `buildings/` and `cerebro/` behind, each holding only its ignored `__pycache__/`. The test asserts `not os.path.isdir(ROOT/<old package>)`. A fresh clone (CI) passes; Daniel's laptop after `git pull` fails `test_no_module_of_the_game_is_left_at_its_old_name`.
   - Reproduction: in an exported copy of the branch, `mkdir -p agents/__pycache__ buildings/__pycache__ cerebro/__pycache__`, then `python -m pytest tests/test_structure.py -q -p no:cacheprovider` → 1 failed, 4 passed.
   - Claim it breaks: the gate is meant to check the code, not leftovers in the working copy.
   - Direction: assert there is no `.py` file in those folders, or say in `STRUCTURE.md`/the PR to delete them.
2. **AMBER (read). `docs/project/ARCHITECTURE.md` and `docs/project/STRUCTURE.md` state things the code does not do.**
   - `ARCHITECTURE.md:58` still lists "No packages | About 65 files at the root … (a move breaks pickle saves)" as a known gap. Lines 16 and 38 put `agents/` in the layer table.
   - `STRUCTURE.md:30` gives as the package rule "nothing below calls up". The code calls up: `c1600/systems/obras.py:464` and `c1600/systems/muralla.py:290,451` import `orders.agent_actions`; `c1600/sim/engine.py:3049` imports `server.export_html`; `buildings/base.py` imports `houses.casa`; `systems/{fleet,market}.py` import `houses.merchant`. All of this was already so on `main`, and no test checks the rule.
   - Direction: drop the gap line, and state the rule as a target with today's exceptions listed.
3. **AMBER (read). Gone folders are still named in `CLAUDE.md` and the ontology.**
   - `CLAUDE.md:137` says chain changes "must be reflected in `buildings/`". That folder is now `c1600/buildings/`.
   - `studio/ontology.json` gives `archetypes.defined_in` as "agents/profile.py …" and `building_kinds.defined_in` as "buildings/ + …". Both come from literal strings at `tools/build_ontology.py:281-282`, which the move did not touch. The rest of the ontology diff is paths only: I checked it with the folder prefixes stripped.
   - Direction: update the three strings and regenerate the ontology.
4. **AMBER, minor (read). Dead `sys.path` entries pointing at the removed `cerebro/` folder.** They are in:
   - `tests/conftest.py:14`;
   - `tests/test_guardrails.py:7`, `test_mvp_acceptance.py:27`, `test_run_record.py:6,62`, `test_calendar.py:61,82,109`, `test_local_provider.py:11`, `test_sim.py:148,1062,1098,1184`, `test_small_defects.py:12`, `test_run_report.py:13`, `test_defects_1204.py:6`;
   - `tools/agent_trial.py:21`, `agent_eval.py:22`, `build_ontology.py:19`, `finish_run.py:12`.

   They are harmless today: the folder is gone, or holds only `__pycache__`. They point at a name that no longer exists. Direction: remove them in the same clean-up as finding 1.

## Acknowledged
- K3: a save is a pickle tied to its code version. The forced load of an old save works (above).
- K10: `play_server.py` "about 5,700 lines". The long file is now `c1600/server/play_server.py`, unchanged in size; the root `play_server.py` is a 12-line shim. See Asks.

## Checked and sound
- The full turn log matches `main` in 41 cases: four scenarios, four seeds, with and without a player, the 1586 start, scripted orders through the gates, a typed-order cast, a save and load in the middle, two hash seeds.
- The run record files match `main`.
- The root shim: `runpy` runs `c1600.server.play_server` as `__main__`, and nothing in the server process imports it again by name. `main` had the same shape: `play_server` ran as `__main__` and nobody imported it by name.
  - `runs/main.py:75` imports `start_server`, which exists neither here nor on `main` (the `--play/--live` path was already broken). It is not run in the server process.
  - Ctrl+C, `--turns` and `/end_run` finish the record through the shim.
- Flask's `static_folder` is the repository root's `static/`, whatever the working directory.
- The closed-root guard still catches a new root module (tried in a scratch copy).
- `STRUCTURE.md`'s old-name table covers all 40 root modules of `main`, the three folders and the two builders.
- Dockerfile, compose and CI keep commands that work as written.
- No money, constant, gate or `DEFAULTS` table changed. No golden update was needed.

## Not checked
- `tools/qa/shots.py`, which needs Playwright and a browser, and `tools/qa/soak.py`: CANNOT TELL whether they run, beyond reading their one import change.
- Windows path separators in `code_version`'s exclusion: read only. `os.path.join` and `relpath` agree on Windows.
- Docker build and run: CANNOT TELL; I did not build the image. Its CMD is unchanged.

## Asks
- K10 now names a 12-line shim. Should the line read `c1600/server/play_server.py`, or stay as it is until K10 is reviewed on 2027-01-15?
- Crew files name paths that no longer exist (only Daniel edits these). Fix them now, or rely on `STRUCTURE.md`'s table?
  - `.claude/agents/c16-tracer.md:16`: `agents/casa.py`, `agents/merchant.py`, `cerebro/cerebro_cartagena.py`.
  - `c16-definitions.md:21`: `cerebro/`.
  - Bare old root names that now live in `c1600/`: `c16-tracer.md` lines 13-18, `c16-security.md` 21-22, `c16-bridge.md` 13 and 15, `c16-definitions.md` 14, `c16-qa.md` 27, and `crew/ACKNOWLEDGED.md` K3, K10 and K11.
  - `crew/GUIDE.md` names none.

## Next
- Next: Laura - `ARCHITECTURE.md` (the no-packages gap, `agents/` in the layer table), `STRUCTURE.md:30`'s layer rule against the import graph, `CLAUDE.md:137`.
- Next: Vera - open branches after this merge. `human-seat` merges with only a `.gitignore` conflict, but its `tools/seat_desk.py` (`from engine import SimEngine`, `import agent_actions`, `import cerebro_cartagena`) and `tools/seat_play.py` (`import spectate`, `import play_server`, `import relations, people`) would fail at import. `society-s1` conflicts in `c1600/orders/agent_actions.py` and `c1600/sim/engine.py`, and its new `tests/test_calidad.py` does `import config`. `art-ashes` merges cleanly.

## State I left
- I deleted my scratch folder `_crew_scratch/tomas/`. It held the export of `main`, two exports of the branch, the probes, the hook and the plugins, and the servers' logs. All server, tool and record runs wrote into those exports, not into the repository's `logs/`, `static/`, `studio/` or `scriptoutputs/`. My test runs left `logs/` unchanged (25 files before and after).
- I wrote this note, not committed. The working tree was otherwise clean; no files of others were seen. I used `git merge-tree --write-tree` (loose objects only) and `git fetch`.
- The servers ran on 127.0.0.1 ports 5871-5873. All were stopped, and nothing is left running.

## About my brief
- Point 4 of my brief ("CEREBRO_CAST is read once …") and the save tips helped. The guide asks for the interpreter the caller names; none was named, and this machine has one Python (3.13, not the 3.12 `requirements.txt` gives), so I used that one.
- The brief's file names (`cabildo.py`, `config.py`, `politics.py`) are now under `c1600/`.
