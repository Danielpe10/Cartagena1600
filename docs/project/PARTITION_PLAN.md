# Partition plan: three areas in one repository

**Status:** closed 2026-12-21, every phase built (Daniel: "yes close the plan") · written 2026-12-18 from `origin/main` at `062ca5d` · **Owner:** Daniel · ruled 2026-12-18 (`DECISIONS.md` C16 to C19)

## Closed, 2026-12-21

Every phase is built, in the order planned: the baseline (0), the slow tests marked (1a), the tests moved into four folders and `test_sim.py` cut in three (1b), shared worlds measured and dropped (1c), CI by area (1d), the view on a recorded run with its fixture and drift alarm (2), the branches pruned (4a), the records in `Cartagena1600-records` (4b), the documents by area with a state page each and a link check (3), and the large functions (5): `run_turn` is 91 lines of named steps, the game page is `static/game.html` with its values from a route, and the report is retired (V20). The sections below keep what was done and measured in each phase.

Left, none of it required, to be taken up only when work there calls for it:

- **`engine.py` in modules.** *Done 2026-12-23* (Daniel: "move groups out"): seven groups of steps are base classes of `SimEngine` in modules of their own, and `engine.py` went from 3,748 lines to 1,493 (phase 5, below).
- **The older view tests on the fixture.** `tests/view` files written before phase 2 still build a world; moving them would save seconds and stop them testing the live routes (phase 2, "Not done").
- **The quick suite's time in one process.** Phase 1d's third aim (half the phase 0 figure) holds across processes, as CI runs it, but not in one process: the suite grew from 795 tests to over 1,100.
- **The game page's loose ends.** `static/game.js` asks for four elements the page never makes (`ownedBldgControls`, `ownedBldgTitle`, `pendingImportsWrap`, `prodBody`); left until a person plays from the 3D view, which may replace the page.

## Why

One person is running three projects on one trunk: the simulation, the agents that play it, and the views (2D stream, 3D). Today every change pays for all three.

| Cost | Measured |
|---|---|
| Tests | The quick suite takes 14 to 23 minutes in the Docker image on the laptop, 5 to 6 across six processes (`tools/test_fast.py`, 2026-12-15). All 60 test files sit in one folder and CI runs all of them for any change. |
| Documents | 42 documents flat in `docs/`, 112 review notes, 172 screenshots. `CLAUDE.md` is 144 lines and still carries a balance diagnosis it calls superseded. |
| Branches | 24 remote branches, none merged; 15 are `vista-3d-*` and all sit inside `vista-3d-camera`. (This line first said 93 with 56 merged: those were stale entries on one laptop, already deleted on GitHub.) |
| Weight | `docs/shots` is 30.5 MB and `docs/archive` 6.9 MB, against 2.2 MB of game code. |

## The three areas

| Area | Code | Depends on |
|---|---|---|
| **core** | `c1600/sim`, `systems`, `houses`, `buildings`, `orders` | nothing else |
| **agents** | `c1600/brain`, `tools/bake_off.py`, `tools/agent_eval.py`, `tools/agent_cases.py` | core |
| **view** | `c1600/server`, `c1600/map`, `static/`, `studio/`, `tools/art`, `tools/voxel`, `tools/qa` | core, through the turn log and the spectate routes |

One repository stays. The turn log still changes most weeks, and separate repositories would turn each such change into three pull requests.

## Order of work

`0 → 1a → 4a → 1b–1d → 2 → 4b → 3 → 5`

Two steps move many files at once (1b the tests, 3 the documents). Each collides with every open branch that touches those files, so each is one pull request made when few branches are open. That is why the branches are pruned (4a) before either.

---

## Phase 0: baseline (one short session)

1. Bring local `main` level with `origin/main`. Land or close `bake-off` (149 commits behind), `memory-long-run` and `vista-3d-camera`.
2. Run the whole suite once with `--durations=0` and keep the per-test times in `scriptoutputs/` as the figure to beat.
3. The four questions at the end of this page are answered (2026-12-18).

**Baseline, measured 2026-12-18** on `main` at `062ca5d`, on the laptop, outside Docker, one process: the whole suite, slow tests included, ran in 3 minutes 34 seconds (795 tests), and the quick suite in 2 minutes 38 seconds. `test_sim.py` (since cut in three) alone is 70 of the 163 seconds spent in tests over half a second; `tests/whole/test_mvp_acceptance.py` is 23. Three tests over 7 seconds were not marked slow (34 seconds together) and are marked since: the quick suite then ran in 1 minute 47 seconds. The 14 to 23 minutes above is the same suite inside the Docker image with the worktree mounted.

## Phase 1: tests by area

**1a. Mark the long tests slow (minutes).** Three briefing-budget tests in `test_sim.py` (since cut in three) took 60 of 213 seconds in a quick run on 2026-12-18 (on `bake-off`; check them on `main`). Mark every quick test over 7 seconds, which is the rule `pytest.ini` already states.

**1b. Move the files.** *Whole files moved 2026-12-18 (31 core, 10 agents, 11 view, 8 whole; 895 tests collected before and after). `tests/test_sim.py` moved intact to `tests/whole/`: its split waits for branch `memorable-events`, which edits it. Nine files still imported across areas, listed in `tests/whole/test_areas.py`; on 2026-12-21 their 17 tests that crossed moved to `tests/agents/test_brain_*.py` and `tests/whole/test_run_record_brain.py`, and the list is empty. `golden/`, `agent_cases/` and `conftest.py` stay at `tests/`.* Four folders:

| Folder | Holds | May import |
|---|---|---|
| `tests/core/` | economy, politics, works, saves, the golden run | core only |
| `tests/agents/` | brain, briefing, memory, bake-off, agent cases | core, agents |
| `tests/view/` | spectate, maps, ashes, seat, voxel kit, reports | core, view |
| `tests/whole/` | `test_mvp_acceptance`, `test_structure`, `test_guardrails`, live-run tests | everything |

- Sort a test by what it asserts, not by what it imports. A first pass by imports puts 21 files under agents only because they start a brain offline.
- **Done 2026-12-21.** `test_sim.py` (65 tests, 1,568 lines) is cut in three: `tests/core/test_sim.py` (33 tests: determinism, the turn log, money, guilds, letters, families, hiring), `tests/agents/test_brain.py` (29: the cast, the briefing and its budget, memory, lessons) and `tests/whole/test_ontology.py` (3). No test changed; 910 are collected before and after. Branch `memorable-events` edits one briefing test (9 lines) and re-applies them in `test_brain.py`; since the same day that test and its `_fill_every_list` are in `tests/agents/test_briefing_bound.py`, with the other budget test in `test_briefing_budget.py`, so `pytest-xdist` runs the slow checks beside the rest (the agents suite's longest file was `test_brain.py`, 67 s).
- A new test in `tests/whole/` checks the "may import" column, the way the ontology check holds the layers.
- Things that name test paths and must move with them: `tools/golden.py`, `tests/golden/`, `tests/agent_cases/`, `tools/test_fast.py` and the folder `tests/view/test_seat.py` keeps for itself.

**1c. Shared worlds.** *Closed 2026-12-21: measured first, and the premise did not hold.* This step assumed that building a world is what costs. It is not:

| Measured on the laptop, scenario `cartagena_1600`, seed 1700 | Time |
|---|---|
| Building a world | under 0.01 s |
| One turn of the rule city | about 0.025 s (100 turns: 2.3 s) |
| Saving or loading a world at turn 30 | 0.06 s |

- Tests repeat the same plain run 57 times, but 24 of those are runs of 3 or 4 turns, a tenth of a second each. Sharing them would save a second or two and tie tests to one another.
- The time is elsewhere. Of 275 seconds measured in the whole suite, 56 tests take 240, and one test took 42: the ontology check, which parsed the same source files 2,015 times.
- **Done instead:** `tools/build_ontology.py` parses each file once (`_tree` is cached): the check went from about 57 seconds to about 4, with the same output. That shortens the test, CI's lint job and every `--check` by hand. In `tests/whole/test_mvp_acceptance.py` two tests ran the same hundred turns of seed 1700; they now read one run.
- **What is left is the brain's tests**, not worlds: the briefing-budget tests (about 45 seconds, already marked slow) and two acceptance tests with a scripted cast (about 25). They are slow in building and weighing briefings, which is the brain's own cost and worth a profile of its own.

**1d. CI by area.** *Built 2026-12-19 (`tools/ci_areas.py` holds the rules; `tests/whole/test_ci_areas.py` tests them). Its first run, with all four suites side by side: core 1.4 minutes, agents 0.8, view 0.9, whole 2.8, lint and ontology 0.9; about 3 minutes from start to finish, against about 7 for the single job before. `whole` is the longest because it holds `test_sim.py`. `pytest-xdist` is not used in CI yet.* *2026-12-21: each suite now runs with `pytest-xdist` (`-n auto --dist loadfile`); the measured times are in that pull request.* In `.github/workflows/tests.yml`:

| A pull request touches | Runs |
|---|---|
| core | core, agents, view, whole |
| agents only | agents, whole |
| view only | view, whole |
| documents only | two layout tests (`test_guardrails.py`, `test_areas.py`); no lint. The document-link check of phase 3 joins them |
| a file no rule names (CI, requirements, `tests/conftest.py`, a new folder) | everything |
| push to `main` | everything, slow tests included |

- One first job works out the changed areas; the suites are jobs with an `if`. One last job, the only required check, passes when every job that ran passed. A required check that is skipped by a path filter would block the merge.
- Run with `pytest-xdist` (`-n auto --dist loadfile`), already pinned in `requirements.txt`.

**Done when:** a view-only pull request is checked in under 2 minutes; `python -m pytest tests/core -m "not slow"` is the command for economy work; the phase 0 figure for the whole quick suite is at least halved.

*Checked 2026-12-21.* Two of the three hold. A view-only pull request takes 89 to 108 seconds on GitHub from the first job to the last (`vista-3d-people`, `vista-3d-rulings`, `vista-3d-landmarks`). `tests/core -m "not slow"` is the command `c1600/sim/CLAUDE.md` gives. The third does not hold, measured as phase 0 was: the quick suite in one process (`tools/test_fast.py --workers 1`, in the Docker image) ran in 2 minutes 44 seconds, against 2 minutes 38 on 2026-12-18; the suite has since grown from 795 tests to 1,054. Across six processes (`tools/test_fast.py`) it ran in 1 minute 30 seconds, 43% under the baseline. In CI each suite now runs across the runner's processors (`pytest-xdist`, #129), and the longest suite's test step is under 80 seconds.

## Phase 2: the view on a recorded run

Both views read seven routes: `/api/spectate/map`, `state`, `thoughts`, `step`, `voxels`, `stages` and `sprite`. A run's record keeps `turns.jsonl`, `map.jsonl`, `run.json` and `thoughts.json`. Nothing replays a record today.

1. **Find what `state` needs.** List what the `state` route reads from the live simulation beyond the turn log (`_placements` in `spectate.py` is 314 lines of homes and errands).
2. **Record the answers.** The recorder also writes what `state` and `thoughts` answered each turn, and `map` once. This is exact and needs no second implementation of placements.
3. **Replay.** `python play_server.py --replay <run folder>` serves the same routes from the files; `step` moves a cursor. It builds no `SimEngine`.
4. **A fixture.** One short run (20 turns, compressed) is committed under `tests/view/fixtures/`. View tests and 3D work use it.
5. **A drift alarm.** A test in `tests/whole/` checks that a live turn's answers have the same keys as the fixture's. It runs on core changes, so a turn-log change that would break the view fails there.

**Done when:** `/vista3d` plays the fixture with `c1600.sim.engine` never imported, and `tests/view` passes without building a world.

**Built 2026-12-21** (`c1600/server/replay.py`, `tools/record_view.py`). What was built, and where it differs from the steps above:

- **Step 1.** Beyond the turn log, `state` reads the live simulation for where each building stands (`_building_sites`), the crowd (the whole log), the weather (the seed), and on the 1586 layer the year, the wall and the map's revision (`ashes_view.Driver`); the thoughts come from the brain. So the answers are recorded, not rebuilt.
- **Step 2.** A live server writes `view.jsonl.gz` in the run's folder: each turn's `step` answer, the thoughts as they arrive, and the map **whenever it changes**, not once. Measured on the 1586 start, seed 1700: the map answer is 440 KB and changes on 26 of the first 30 turns. Its ground tiles are written only when they change, and the file is compressed: about 15 KB a turn. Only turns the spectator view asks for are recorded; a run played from the game page has no view record.
- **Step 3.** `python play_server.py --replay <run folder or file>` (`--view vista3d`, `--from-turn N`, `--speed`, `--port`). Checked on a real six-turn run in the Docker image: every answer the same as the live server gave, 0.014 s a turn against 0.47 s. The pages were fetched, not looked at in a browser.
- **Step 4.** `tests/view/fixtures/view_1586_s1700.jsonl.gz`: 20 turns, 263 KB, the same bytes on every recording (the offline writer, inside the turn, giving no orders). `tests/view/test_replay.py` reads it.
- **Step 5.** `tests/whole/test_view_drift.py`: three live turns, read back from their own record exactly, and compared field by field with the fixture's.

**What a replay does not show.** The record holds the map as it was answered, so a change to `studio/world.json` or to the placements in `spectate.py` is not in an old record: record again to see it. The pages, the scripts, the sprites, `studio/voxels.json` and `static/buildings.json` are read as they are now.

**Not done.** `tests/view` still builds a world in the files written before this (`test_ashes_view.py`, `test_run_record.py`, `test_seat.py` and others): they test the live routes and the recorder, which need one. The new tests need none. Moving the others onto the fixture is a later step, test by test, where the test is about the picture and not about the route. *Measured 2026-12-21 and left as it is:* the whole view suite, slow tests included, spends about 38 seconds in tests, 23 of them in `test_seat.py`, which plays a game end to end and needs the live server. The other files that build a world add about 8 seconds, and on GitHub the view suite's test step takes about 30. Moving them would save seconds and stop them testing the live routes.

## Phase 4a: prune the branches (before phase 1b)

1. **Done 2026-12-18.** GitHub already deletes a branch when its pull request merges. `art-ashes` (`8ecd658`) and `prologue-1585` (`a0d89d5`) were deleted: their work is on `main`.
2. **The `vista-3d-*` branches were deleted 2026-12-21**, after `vista-3d-camera` (#115) and `vista-3d-rulings` (#121) merged: 14 on GitHub, each checked to hold no commit that was not on `main`, and their local copies. `briefing-targets`, `play-1586` and `workstreams-review-1207` held text that is not on `main` (pull requests 38 and 44 were closed unmerged): on 2026-12-21 each was tagged `archive/<name>` (`67327da`, `5efc730`, `1868340`, checked on GitHub to be the branch's commit) and deleted; `git switch -c <name> archive/<name>` brings one back. `vista-plan` (nothing off `main`) was deleted the same day, and the 68 old `refs/remotes/pr/*` and `prmerge/*` copies on Daniel's laptop. GitHub then held `main`, `memorable-events` and `memory-long-run`.
3. Remove the worktrees whose branch is gone. *Done 2026-12-21: the `vista-3d` ones, `estates`, `plain-persona` and `partition-plan`.*
4. From then on a branch is deleted when its pull request merges (the repository setting does this).

## Phase 4b: records out of git

1. A sibling repository, `Cartagena1600-records`, takes `docs/shots/`, `docs/archive/` images and the bake-off folders in `scriptoutputs/`. **Created 2026-12-21, private** (Daniel, 2026-12-21). It holds the 456 files of the bake-offs of 14 to 17 December, byte for byte as on branch `bake-off` at `fce3bc0`, at the paths they had in the game; that branch is deleted. `docs/shots/` (376 files, 67 MB) and `docs/archive/claude-outputs/` (6 files, 7 MB) moved on 2026-12-21, after `vista-3d-camera` landed: 382 files, byte for byte as on `main` at `19731a8`. The four April write-ups stay in `docs/archive/`.
2. The game repository keeps the score sheets (`eval_*.md`) and one summary page per bake-off, each naming where its record is.
3. **Done 2026-12-21.** `.gitignore` names one bake-off folder only, and ignores `docs/shots/` and `docs/archive/claude-outputs/`. `tests/whole/test_records.py` fails on a tracked file over 1 MB outside `static/`, and on any tracked file in a records folder.
4. **Two laptops.** Each laptop clones the records next to the game, so `../Cartagena1600-records` resolves on both. The records are optional: the game, the tests and CI never read them, and a tool that needs them says "records folder not found" when they are absent. Records are only added, in new dated folders, never edited. The bake-off tool ends by printing the commit-and-push command for the records, so a run is not left on one laptop (built 2026-12-21: `bake_off.records_note`).
5. History is not rewritten. The repository is public with open branches, and the 82 MB already in history is paid once per clone.

## Phase 3: documents by area

**Layout.**

```
docs/
  core/      economy, politics, society, needs, construction, units and time
  agents/    agent system, memory, token economy, local models, bake-off
  view/      FX, 3D, maps, art acts        (studio/README.md stays the source of truth)
  world/     lore, prologue, game concept, sources
  project/   DECISIONS, CREW, STRUCTURE, ARCHITECTURE, DOCKER, this plan
  archive/   every dated page: reviews by month, STATUS_*, HANDOFF_*, RUN_REVIEW_*, findings
```

1. **One `STATE.md` per area**, at most 150 lines: what is built, what is open, what is next. It takes over from `AGENTS_AND_WORLD.md` as the entry point and from "Open problems" in `CLAUDE.md`. Everything else is either a design (stable) or dated (archive).
2. **Move by script.** Code, tests and tools cite 33 documents about 330 times (`STRUCTURE.md` 24, `PLAN_FLEET_WATER_ABASTO_CENSOS.md` 19, `FX_PLAN.md` 18). A table of old to new paths drives `git mv` and rewrites every citation in one commit. File names and section numbers do not change, so "§21" stays true.
3. **A link check.** A test fails when code cites a document that does not exist. This makes the move safe and keeps it so.
4. **`CLAUDE.md`.** The root file shrinks to about 60 lines: the summary, the direction, the three areas, how to run and test, and the rules that hold everywhere. The superseded balance diagnosis goes to the archive. Gotchas move next to their code as nested files: `c1600/server/CLAUDE.md` (the f-string page, truncation), `c1600/brain/CLAUDE.md` (providers, typed orders), `static/CLAUDE.md`.
5. **Crew notes** go to `docs/archive/reviews/YYYY-MM/`.

**Done when:** a session on one area reads the root `CLAUDE.md`, that area's `STATE.md` and nothing else to start; the link check is green.

**Steps 2, 3 and 5 built 2026-12-21.** 46 documents moved into the six folders and the 151 files of the crew's notes into `docs/archive/reviews/2026-12/`; 908 citations rewritten in 286 files, by one table of old to new paths. Counted then, over every tracked file and not code alone, which is why it is more than the 330 above. `tests/whole/test_doc_links.py` is the link check, and also holds `docs/` to the map and the six folders; it runs in CI's `docs` suite. `tools/review_rounds.py` reads the month folders, and `crew/GUIDE.md` tells the crew to write there.

- **Where a dated page went.** Every page with a date in its name is in `archive/`, also the ones still in use: `STUDY_HOUSE_FAILURES_2026-12-18.md` (rulings asked, not given), `BAKEOFF_PLAN_2026-12-15.md`, `ECONOMY_REVIEW_2026-12-09.md`. One rule with no exceptions was chosen over judging each page; the area's `STATE.md` is to point at the ones in use.
- **A comment that names a document without its folder** (`FX_PLAN.md`, stage 2) was left as written: the name is still one file.
- **Branches open during the move** (`vista-3d-rulings`, `estates-demand`, `memory-long-run`, `plain-persona`): git follows a renamed file, so their edits to a document merge into its new place. A document or crew note they add in the old place fails the link check's first test when they merge `main`, and is moved then.
- **Steps 1 and 4 built the same day.** `docs/core/STATE.md`, `docs/agents/STATE.md`, `docs/view/STATE.md`, each under 150 lines, written from the documents and checked against the code (where they differed, the page follows the code). The root `CLAUDE.md` went from 146 lines to about 50. What it held moved: the rules of a folder to a `CLAUDE.md` in that folder (`c1600/sim`, `c1600/houses`, `c1600/brain`, `c1600/server`, `static`; the plan named three, and the simulation's and the houses' rules needed their own), the state to the state pages, the superseded balance diagnosis to `docs/archive/BALANCE_DIAGNOSIS_2026-12.md`. The two workstream briefs are no longer named in it: their branches were never created (`docs/README.md`).
- **The trial, 2026-12-21: done.** A new session was given a core task ("town health ... how it is right now") and nothing else. The root `CLAUDE.md` worked unread: the session set the work at level 3 and named the journal's scorecard, the `c16-qa` review and the golden run behind a switch. It did not open `docs/core/STATE.md` at first, and searched instead; nor `c1600/sim/CLAUDE.md`, which is loaded only when a file in its folder is opened with the Read tool. Told to read both before writing a design page, it found in them the build rules it needed, and listed what they lacked: the older systems (slum sickness, yellow fever, sanitation, the families' deaths; also `RETORNO_ON` and `TIENDAS_ON`, switched on and not named), the turn's named steps, the two clocks (E13), the open demography question, the families' own dice, the briefing's token budget, where a design page goes. Each was checked against the code and added the same day: `docs/core/STATE.md`, `c1600/sim/CLAUDE.md`, a new `c1600/systems/CLAUDE.md` with one line for each system, and the root `CLAUDE.md` (open your folder's guide yourself; the main folder stays on `main`). `tests/whole/test_state_pages.py` keeps the lists whole: a switch in `config.py` not named on the state page, or a module in `c1600/sim` or `c1600/systems` without its line, fails, and so does a name that is gone. The core page is 157 lines, over the 150 aimed at.
- The stale statements the state pages' writers found in older documents were listed in the pull request, and corrected in 16 files by #127 the same day.

## Phase 5: the large functions (built 2026-12-21)

*Started 2026-12-21 (Daniel: "start the run_turn split, waive review for pure moves"; ruling C20).* Each step is a pure move, proved by `tools/turn_fingerprint.py`: nine worlds (three seeds on the 1600 start, two on 1586, the default scenario, every off switch on, a player with a building, a contract and a ship, the prologue), every turn log and every saved world hashed before and after. Checked that it catches a change: one more draw on the engine's dice and a rounding in the turn log both show from the turn they happen. The golden run is not enough alone: it keeps headline figures of one world. `tests/whole/test_guardrails.py` holds `run_turn` at its new length after each step.

- **First pull request (#137):** the opening (the people's year, the sweeps, the rule houses, the Cabildo), 0b the royal depot, 1 the Governor, 2 the world's events, 4 to 5c the town: `run_turn` from 997 lines to 844.
- **Second pull request:** every other step, 16 methods from `_houses_decide` to `_snapshots`; the bodegas' headcount, a function inside `run_turn` used by two steps, became a static method. `run_turn` is 91 lines: one call a step, in turn order, the step numbers kept. Every method keeps its lines as they were, so a step reads as before.
- **What is left of the `run_turn` item:** nothing required. The steps are methods of `SimEngine` in `engine.py` (still about 3,600 lines); moving groups of them into modules of their own is possible later, with the same proof.
- **Third pull request (2026-12-22): groups out of `engine.py`** (Daniel: "move groups out"). A group of steps becomes a class of its own module, a base class of `SimEngine`, each method's lines as they were: `self` is still the engine, so nothing that calls a step changes, and a saved world still holds a `SimEngine`. First the sea trade, `c1600/sim/sea_trade.py` (`SeaTradeSteps`: the imports delivered, the merchants' and the bodegas' import orders, the charters' cargo, the pirates, the merchants sailing, the Governor's import; 536 lines), then what the engine prints and `export_txt`, `c1600/sim/reporter.py` (`Reporter`, 424 lines; the module the engine's docstring had named since the Step 8 split). `engine.py` goes from 3,748 lines to 2,812. Proof: `tools/turn_fingerprint.py`, the same hashes after each move; and since its worlds run quiet, the printed turns, the final report and `export_txt` of three worlds (1600, the default scenario, a player; 12 turns), the same byte for byte. `tools/build_ontology.py` counts a base class's methods as the engine's own; of the systems map only the first writer named for the turn log's `events` changed (`_credit_step` for `_pirate_attacks`: both write it, and the first is taken in file order). Next groups, the same way: the player's methods (about 450 lines), the bodegas' deposits and fees, credit and the chains' respawn.
- **Fourth pull request (2026-12-22): three groups more**, the same way and with the same two proofs after each: the player's house, `c1600/sim/player_steps.py` (`PlayerSteps`: the house and its buildings, licence requests, gifts, a work abandoned, contracts, routes, ships; 430 lines); the bodegas, `c1600/sim/bodega_steps.py` (`BodegaSteps`: deposits, withdrawals, headcounts, the paper they need, storage and bodega fees; 121); credit, `c1600/sim/credit_steps.py` (`CreditSteps`: loans, the gold put back to work, the chains begun again; 299). `engine.py` goes from 2,812 lines to 1,921, its own methods `__init__`, `run_turn`, the turn's steps that are not in a group, and saving and loading. Each move left its section headers behind; they went with their methods. `tools/build_ontology.py` now orders the engine's methods by when a turn reaches them, from `run_turn` along its calls, and not by file, so the first writer it names for a key of the turn log no longer changes when a method moves: `events` is now set in `run_turn`, which makes it, and the keys are listed in the turn's order. Left in `engine.py` that could go the same way: the strata's income and the owners' draws (about 150 lines), the slums and sickness, the city's growth.
- **Fifth pull request (2026-12-23): the last two groups.** The season's money, `c1600/sim/income_steps.py` (`IncomeSteps`: the taxes into the treasury, the wages, the strata's income, the owners' draws; 190 lines), and the town's own turn, `c1600/sim/town_steps.py` (`TownSteps`: the reserve, labour pool, storage decay and rain; the slums and the slum sickness; the city's growth; 229). The same two proofs after each, and the systems map unchanged but for the two modules, since the ontology orders methods by the turn. `engine.py` is 1,493 lines: `__init__` (about 400) and the worlds' rosters, `run_turn`, the short steps that call the systems in order (the opening, the royal depot, the Governor, the world's events, the houses' decisions, the market, after it, the works, the end of the turn, the snapshots), and saving and loading. **The item is done:** what is left in `engine.py` is the orchestration itself, which is what the engine is for (root `CLAUDE.md`: the engine only orchestrates).

- **`run_turn`** (1,015 lines, 82 branches). Extract one named phase at a time into a method, in turn order. The golden run must be byte-identical after each. This is the "system registry" step of `FOUNDATION_PLAN.md`.
- **`GAME_HTML`** (`play_server.py`, 5,787 lines). The page moves to `static/` as plain HTML and JavaScript reading the JSON routes that exist. `export_html.build_html` (2,374 lines) follows the same way.
  - *Step 1, 2026-12-21: moved.* The page is `static/game.html`, its braces single. `play_server.py` (5,795 lines to about 870) reads it once at import and fills its ten `@@NAME@@` markers with the eight values the f-string held (tariff and alcabala rows, the prices, chains and names as JSON, the markup, the building catalogue). Proof: the page served at `/` is the same, byte for byte (SHA-256 of `GAME_HTML` and of the response, 288,399 bytes, before and after). The three tests that read the page's text read `static/game.html` now.
  - *Step 2, 2026-12-21: split.* The styles are `static/game.css` (394 lines) and the script `static/game.js` (3,687); `game.html` is 870 lines. The six values the server fills in are declared together in the page's first `<script>`, ahead of `game.js` (one of them, the building catalogue, used to sit halfway down the script). Proof: putting the two files back in the page gives the old page again but for that block; and the old and the new page, each on its own server with the same seed, opened in a headless Chrome, played three turns and every tab clicked, gave the same text, the same 137 functions, the same 199 style rules, the same computed style and place for every element but the new `<script>` tag, the same pixels in all 15 screenshots, and no script error on either.
  - *Step 3, 2026-12-21: a route.* The page is served as it is; what it needs from config comes from `/api/game/page-values`, which `game.js` reads before the game starts, and from which it builds the Gobernador's tariff and alcabala sliders (Python built them before). Proof: the sliders' HTML built in JavaScript from the route is the same, byte for byte, as Python's, and the six values the same, key order too; in the browser, as in step 2, the page's HTML (scripts left out), text, computed styles and every input's value were the same at all 15 steps, with no script error. The screenshots matched but for 8 pixels at the corners of the turn button on some of them, which on a second run fell on the other page: the button's anti-aliasing, not the change.
  - *Then:* `export_html.build_html`, the same way (below), until it was retired.
- **`export_html.build_html`** (2,374 lines). *Retired on 2026-12-21 (V20), after the steps below: the report is no longer written, and `export_html.py` and `static/report.*` are gone.* The report is a file written to disk, not a page that is served, so it stays one self-contained file: its parts move to `static/` and are put together when it is written.
  - *Step 1, 2026-12-21: moved.* The page is `static/report.html` (1,630 lines), its braces single; `export_html.py` goes from 2,601 lines to 1,099. Its 154 fields are 111 `@@name@@` markers: a bare name keeps its name (70 of them), and the 57 fields that were expressions got 41 names (`gov_treasury`, `poor_color`, ...), all in a `values` table where the f-string stood. `_fill_report` fills them in one pass, so text from the run is never read as a marker. `tools/turn_fingerprint.py` now hashes the report each of its nine worlds writes; before and after, every report is the same, byte for byte (and a one-character change to the page is caught). A pure move (C20). The guardrails that look for retired words read `static/report.html` too, and the one for contentment's name the game page's files, which it had lost in steps 1 to 3.
  - *Step 2, 2026-12-21: split.* The styles are `static/report.css` (173 lines) and the script `static/report.js` (735), with no markers; `_fill_report` puts them back in, so the report is still one file. The data the script reads is declared in one block, the report's first `<script>`, with the six chart datasets that were written into the charts (the Gini twice, as before). `report.html` is 744 lines. The convent's chart script (`_convent_card`) is put in after `report.js`, in the same `<script>`. Proof: the reports of four worlds (the 1586 start, a player, seed 42, censos off), old and new, differ only by comments, script tags and the six datasets, each the same JSON; opened in a headless Chrome, every tab clicked and the turn slider moved, they gave the same text, HTML, computed styles, inputs, charts (each one's datasets and points), script errors and functions at all nine steps of each, and with the web font blocked the same pixels in all 36 screenshots (with it, which font Chart.js got first is a race between runs).
  - *Found, not changed:* on main, the report's script stops at `updateGovPanel` (it sets an element the page no longer has), so every chart after it is never drawn: treasury, spending, tax, the governor's Gini, money flow, population, contentment by stratum, the building fund and the convent's. Step 2 keeps that as it is.
  - *Fixed, 2026-12-21:* `updateGovPanel` filled a read-only governor panel the report no longer had (the turn slider's `renderTurn` shows the same figures in `metaGov`), and a Live Mode script polled a `/data` route the server never had, from a button the page did not have: both are gone. Every chart now draws, and the price heatmap and the directives button (which posts to `/directives` when the report is opened from the server) come back. In a headless Chrome, four worlds' reports went from five script errors to none and from 9 charts to 18 (17 with censos off); the 9 that drew before are the same, and the text, inputs and other tabs' pixels are unchanged but for the heatmap. `tests/view/test_report_page.py` failed if the report's script asked for an element nobody made (gone with the report, V20).

Neither is what costs time today.

## Risks

| Risk | Guard |
|---|---|
| A file move conflicts with open branches | Phases 1b and 3 are each one pull request, made after 4a, with no other branch open on those folders |
| A moved test silently stops running | Compare the count of collected tests before and after each move; it must be equal |
| Shared worlds leak state between tests | Each test loads its own copy; state kept in modules is restored by the load (`_collect_module_state`) |
| The recorded answers drift from the live ones | The drift alarm of phase 2, step 5 |

## Questions for Daniel

1. **Records:** ~~a sibling repository, or release files on GitHub?~~ **Ruled 2026-12-18: a sibling repository.**
2. **CI:** ~~a core change runs all four suites, or core and whole only?~~ **Ruled 2026-12-18: a core change runs all four suites.**
3. **Crew:** ~~a QA note only for core changes, or for every area as now?~~ **Ruled 2026-12-18: a QA note is required only for core changes** (C18; it amends the three levels of C14). Confirmed 2026-12-21 in the reading recorded (levels 1 and 2 need no note) and written into `crew/GUIDE.md`, Tomas's brief, `CREW.md` and the root `CLAUDE.md` the same day.
4. **Documents:** ~~`docs/world/` as a fourth folder, or inside `docs/core/`?~~ **Ruled 2026-12-18: `docs/world/` is a fourth folder for lore and history.**

All four are ruled and indexed in `DECISIONS.md` as C16 to C19.
