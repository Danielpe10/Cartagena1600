# Cartagena 1600 — foundation plan: the project as a software factory

**Status:** written 2026-12-03; step 0 merged (pull request 1); step 1 merged (pull request 2), reviewed by QA twice and corrected on `foundation-step1-fixes` (pull request 3); step 4's crew built on `crew` (pull request 4); steps 2, 3, 5 and 6 not started · **Owner:** Daniel · **Extends:** the "Proposed tidy-up" in `docs/README.md`, from the documents to the whole project.

**Aim.** The game logic is about to grow: the Holy Office, Portuguese networks, the Church, bondage and resistance (S2-S5), then quality of goods, maestros and a larger cast. Each of those is a new system. This plan is the groundwork that lets several coding sessions add systems in parallel without breaking each other or the economy, and lets a change be checked before it reaches `main`.

**How this was measured.** A fresh clone of `main` at `25801f0`, 2026-12-03 (110 commits). Counts come from the code and the git history. The tests were run: 126 pass in 27 seconds on Python 3.12 with nothing installed but pytest.

---

## 1. What a factory needs, and what this project has

A software factory is a loop: a unit of work with a way to accept it, a maker, a gate the maker cannot skip, a reviewer who did not make the work, a human decision where one is needed, and a record of what happened.

| Part of the loop | Art and map | Simulation and agents |
|---|---|---|
| Unit of work | A sheet in `tools/art/assets.json` | A section of a design document; no one list |
| Rules in data | `studio/world.json`, `tools/art/style.json` | `c1600/sim/config.py`, `c1600/sim/resources.py`, the generated `studio/ontology.json` |
| Gate in code | `tools/art/art.py` refuses a step out of order | The tests exist, but nothing runs them before a commit lands |
| Independent reviewer | `studio/crew/qc.md`: reports, never fixes; 40 reviews logged | None |
| Human decision | Daniel approves a sheet before it is published | Decisions are recorded in the documents; nothing waits for them |
| Record | The studio log | Score sheets in `scriptoutputs/`, which git ignores |

The art side is a complete loop. The simulation side has good instruments and no loop round them.

### Instruments the simulation already has

- **Same seed, same run** (`test_same_seed_same_run`).
- **Money moves only through named flows** (`test_money_only_moves_through_named_flows`, `c1600/sim/ledger.py`).
- **One vocabulary, generated from the code** (`tools/build_ontology.py --check`, run by the tests).
- **One verb table and the same gates** for agents, rule-driven houses and the Governor (`agent_actions.VERBS`).
- **A token budget per briefing**, kept by a test.
- **A score sheet with a code version** (`tools/agent_eval.py`), so two sheets can be compared.
- **Guardrail tests** for speech and the chronicle (`tests/whole/test_guardrails.py`).

These are the right instruments. Steps 0-6 put them to work.

---

## 2. What is missing, by what it will cost as the logic grows

| # | Gap | Evidence | What it costs |
|---|---|---|---|
| 1 | **The engine has no seams** | `engine.run_turn` is 989 lines; `c1600/sim/engine.py` imports about 30 modules. `c1600/orders/agent_actions.py` is 2,805 lines with 177 `getattr`/`hasattr` calls. The S1 commit on `society-s1` edits `c1600/sim/engine.py`, `c1600/orders/agent_actions.py`, `c1600/sim/config.py` and `c1600/systems/people.py` | Every new system edits the same four files. Two sessions working in parallel will collide, and a system cannot be switched off or tested alone |
| 2 | **The world cannot be saved** | Nothing wrote the whole world out: `to_dict` exists for `HouseMemory`, the guild book, the player's house and the trade directives only. State is spread over `SimEngine` attributes and the modules' own books; six modules use `global` | No replay, no "load turn 40 and try the other choice", no long-running or multiplayer world. Already listed as an open problem (A6) |
| 3 | **`turn_log` is not typed** | A plain dict with 25 keys written in `c1600/sim/engine.py`; read by `c1600/server/play_server.py`, `c1600/server/spectate.py`, the brain, the tools and `c1600/server/export_html.py` (retired 2026-12-21, V20) | A renamed key breaks the stream view or a tool without any test failing |
| 4 | **No gate before `main`** | No CI, no `requirements.txt`, no committed `.claude/`. All 110 commits are on `main`. The economy log records two sessions committing from the same folder | A broken commit is found by the next session, not by the one that made it |
| 5 | **Evidence is not kept** | `scriptoutputs/` is ignored by git: 71 agent runs, about 51 USD of model calls, exist on one laptop | A finding in a document cannot be checked against its sheet from a clone; a lost disk loses the record |
| 6 | **No backlog** | The repository has no issues. `studio/README.md` is 783 lines and changed in 60 commits; `AGENT_SYSTEM_DESIGN.md` has a header that still says "nothing built" | A session must read hundreds of lines to learn what to do next, and two sessions can pick the same thing |
| 7 | **Cost per decision** | `docs/agents/TOKEN_ECONOMY.md`: 94% of paid decisions were HOLD; T2-T7 are open | The cast cannot grow past three |

Two smaller things, for the same reason as gap 1: `export_html.build_html` is one function of 2,418 lines and `c1600/server/play_server.py` is 5,734 lines with the page as an f-string. They are stable today. Leave them until something has to change there. *2026-12-21: the page moved to `static/game.html` (`PARTITION_PLAN.md`, phase 5); `play_server.py` is about 870 lines; `export_html` is retired (V20).*

---

## 3. The steps

Order matters: each step gives the next one its safety net. Steps 0-2 come before S2.

### Step 0 — a gate and a way to set up (built on `foundation-step0`)

| Item | State |
|---|---|
| `requirements.txt`: Python 3.12, a `.venv` in the project root; what each package is for | Built |
| `.github/workflows/tests.yml`: the ontology check and the tests on every pull request to `main` and every push to it | Built; the same two commands pass on a fresh clone |
| `.gitignore`: score sheets (`scriptoutputs/eval_*.json`, `eval_*.md`) are kept; trial dumps stay ignored; `.venv/` ignored | Built |
| Commit the score sheets that exist | **Daniel's laptop**: they are only there. `git add scriptoutputs/eval_*` after this branch is merged. Check the folder's size first; if it is over a few MB, keep the JSON and drop the Markdown |
| Protect `main`: require the `pytest` check | **Daniel**, in the repository settings, after the first green run |
| One worktree per workstream, merged by pull request | **Daniel's laptop**. `society-s1` is the first: open it as a pull request and let the gate run on it. Then either create `economy-review` and `art-pipeline` as worktrees or edit the two briefs to name the branches in use |

Art sheets are large and reviewed by eye, not by the tests. They can keep going to `main` through a pull request that the art session merges itself once the check is green; the point of the gate is that the simulation's tests ran.

### Step 1 — one world state, saved and replayed (built on `foundation-step1`, corrected on `foundation-step1-fixes`)

**Built 2026-12-03, and corrected the same day after an independent QA review** (`docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`, verdict RED on the first version):

| Item | Where |
|---|---|
| `sim.save(path)` and `SimEngine.load(path)` | `c1600/sim/worldstate.py`; the file is a JSON header line (turn, seed, code version, checksum of the body) and the body |
| Save at 20, load, run 10 = 30 turns straight, turn log for turn log | `tests/core/test_worldstate.py` |
| Agents' standing orders and the cast survive a save | same file |
| A second world built, run, saved or loaded in the same process does not change the first | same file |
| The same seed gives the same full log in another process | same file |
| Load refuses a save from other code, from other config values, or damaged | same file |
| The golden run: two rule runs and one scripted run with 15 agent orders; nine headline figures and the size of every turn-log key | `tools/golden.py`, `tests/golden/rule_city.json` |

**Found on the way, and fixed:**

- Shipment IDs came from a counter shared by every engine in the process, so the same seed gave different IDs from the second run on. Each engine now owns its counter (`SimEngine.shipment_ids`) and puts it in use at the start of each turn, as it does with its ledger. House IDs get the same treatment (`SimEngine._use_counters`).
- A merchant's `active_routes` was listed in the order of a set, which Python changes from one process to the next. Sorted now.

**What the QA review found in the first version, and what was done:**

| Finding | Done |
|---|---|
| The first fix reset the shipment counter whenever an engine was built, which gave a world already running duplicate shipment IDs and, in 2 of 12 cases, different money. A regression | The counter belongs to the engine; a test builds, runs, saves and loads a second world beside the first and compares the first's whole log |
| The cast (`agent_actions.PERSISTENT_HOUSES`) was not saved; a world resumed without it ran differently from the first turn | Saved and restored; a test shows the difference without it and equality with it |
| A config value changed in memory (`SKILLS_ENABLED`) was in neither the save nor the code version | Every config constant is stored; load refuses when one differs, naming it |
| The golden run saw money only: 8 of 22 changed constants caught; its result depended on `CEREBRO_CAST` and on test order; a NaN passed | Scripted run and per-key sizes added; the run sets its own cast and order table; whole numbers exact, non-finite refused. Of the constants it missed that a run can reach, it now catches the six re-tried (happiness, residencia, guild fine, petition and offer lapse, spy cost) and the lapse of agent orders |
| The module said a missing piece of module state fails the tests; it does not | The claim is removed. A test checks each listed piece is restored; a missing one can only be found by review until step 2 |
| `load()` left other worlds' orders in the table | Partly. Load drops an order only when a loaded building took its id; a test covers that. The orders of another world still alive stay: there is one order table per process until step 2 (`crew/ACKNOWLEDGED.md`, K4) |
| Header not checked against the body; raw errors on bad files | Fixed after the second review. The body's checksum, and the header's turn, seed and house count, are compared with the world loaded. Every bad file tried (empty, cut, edited, a header that is not an object, a body that is not a saved world) raises `ValueError`; a test holds each |
| The tests wrote to `logs/` | Fixed for `tests/core/test_worldstate.py` and `tools/golden.py`. `tests/agents/test_brain.py` (cut from `test_sim.py` on 2026-12-21) still writes `logs/_test_decisions.jsonl` |
| False or stale statements in this document | Corrected above, and again after the second review |

**The second review** (`docs/archive/reviews/2026-12/2026-12-03_c16-qa_step1-fixes-recheck.md`, verdict AMBER) found three parts of the fix that no test protected, one test line that did nothing, and the overclaims corrected in the table above. Done since: a test for house IDs when another world is built beside or a world is loaded; a test that load puts the world's counters in use and drops leftover orders; the golden test now sets the cast and an order itself and checks the run ignores both; `agent_actions.options()` puts the real world's counters back in use; the player ID base is imported, not repeated as a number. Each new test fails when its defect is put back.

**Still not caught by the golden run** (the run never reaches the code): houses failing (`RESIDENCIA_MAX_FAILED_HOUSES`), the guild join rule (`GREMIO_RULE_JOIN_MIN`), slums, piracy risk, the other scenarios, the player's paths, later eras.

**Not as first planned:** the body of a save is a Python pickle, not JSON. The engine holds some sixty kinds of object; writing each to JSON by hand is the cross-cutting edit step 2 exists to avoid. So a save is tied to the code version that wrote it (load refuses another unless forced), and it must only be loaded if this project wrote it. Each system gets `to_dict` / `from_dict` as it moves into the registry, and the body becomes JSON when the last one has.

**Still open in step 1:**

- The agent brain's memory is not in the world's save. Since 2026-12-07 it is written beside it (`memory.json` in the run folder, at every save turn and at the end) and `Cerebro.load_memory` puts it back, refusing one from another turn, seed or scenario. No flag yet resumes world and memory together, so a live agent run still cannot be resumed from the server.
- The whole turn log is in every save: about 90 KB a turn in `cartagena_1600` (36 MB at turn 400) and 125 KB with the default roster of 56 houses.
- The cast, the order table, the alcabala rates and the ledger in use live in modules and are shared by every world in the process, as is the player ID counter. `worldstate._collect_module_state` saves the order table, the cast, the player ID counter and the alcabala rates; the ledger, the shipment counter and the house-ID counter belong to the engine, which puts them in use each turn. Two worlds with different casts cannot run side by side. Step 2 moves this state into the engine.

The first plan, for reference:

- Gather what a turn reads and writes into one object that can be written to JSON and read back: houses and their buildings, the market, the town, the Governor, the fleets, and each system's book (guilds, debts and favour, intel, Cabildo, people, residencia).
- `SimEngine.save(path)` and `SimEngine.load(path)`. Test: run 20 turns, save, load, run 10 more; the result equals 30 turns straight.
- **A golden run.** The rule-driven city on two seeds for 40 turns, with a short list of figures (money stock, failed houses, employment, contentment, treasury) kept in a file. A test compares within a tolerance. It costs no tokens and takes seconds, so it runs in the gate.
- A change that moves the figures on purpose updates the file in the same pull request, with a line saying why. That line is the record of every balance change.

This closes the world half of A6: a rule-driven world survives a restart. The agent half: the brain's memory is saved and loads (2026-12-07); a server flag that resumes world and memory together is not built. It is the base for replay.

### Step 2 — a system registry

Today a new system is wired by hand into the turn, the verbs, the briefing and the log. The registry makes a system one module that declares its parts:

| A system declares | Today it lives in |
|---|---|
| Its turn phases, each with a place in the order | Lines inside `run_turn` |
| Its verbs: parameters, gates, executor, help text | `agent_actions.VERBS` and branches in `_apply_act` |
| Its state, with `to_dict` / `from_dict` (step 1) | Attributes on the engine or the module |
| Its briefing tab and that tab's token budget | `cerebro_cartagena.build_unified_prompt` |
| Its `turn_log` keys (step 3) | Assignments in `run_turn` |
| Its constants | A block in `c1600/sim/config.py` |
| Its on/off switch | A constant, where one exists |

- `run_turn` becomes a loop over the registered phases in a declared order. The order is data and a test prints it.
- This is A7 (verb registry) made wider. Do the verbs first, since the table already exists.
- Move one system first as the pattern: `c1600/systems/gremios.py` is small and well tested. Then politics, intel, Cabildo, and calidad from `society-s1`. The core (hire, produce, price, clear, tax) moves last or stays.
- A test runs the golden city with each optional system off, so a system that cannot be switched off is found at once.

**Done when:** a new system is one new module, one new test file and one line that registers it, and its pull request does not touch `c1600/sim/engine.py` or `c1600/orders/agent_actions.py`.

### Step 3 — a typed `turn_log`

- A `TypedDict` or dataclass for the log and its parts, in one module, with each key's owner (step 2).
- A test checks a real turn's log against it, and the ontology file lists the keys so the studio side reads the same list.
- The readers (`c1600/server/spectate.py`, the brain, the tools) use the names from that module.

### Step 4 — the factory's roles for code, committed

In `.claude/agents/`, in the repository, so every session has the same crew:

| Role | What it does | Rule |
|---|---|---|
| **Simulation reviewer** | Reads a pull request's diff against a checklist: money through the ledger, constants in `c1600/sim/config.py`, random draws through the engine's seeded generator, a test for each new gate, no new edit to `run_turn`, the document's status updated | Reports, never fixes; the same rule as `studio/crew/qc.md` |
| **Evaluator** | Runs the golden city and, when asked, a paid score sheet; compares with the last sheet of the same code version | Reports figures, not opinions |
| **Historian** | Checks a new system's facts and names against the period and the guardrails (F1-F6) | Reports; Daniel decides |

**As built (2026-12-03):** seven roles, not three, in `.claude/agents/c16-*.md`, described in `docs/project/CREW.md`: QA (Tomas), versions (Vera), money bridge (Bruno), tracer (Walter), librarian (Laura), definitions (Danilo) and security (Sofia). Daniel ruled the same day that these seven are the crew this step needs; there is no separate evaluator or historian. Tomas runs the golden city, and Danilo checks a change against the rulings, the guardrails among them. The paid score sheet stays a job for a session Daniel starts.

And one **definition of done** for a system, kept in `CLAUDE.md`: its module, its tests, the ontology current, its briefing tab inside the budget, the golden run unchanged or updated with a reason, its document's status line, and a score sheet if it changes what agents can do.

### Step 5 — a backlog

- One GitHub issue per piece of work (S2, T2, A4, a QA item that did not pass), with a label for its line (`agents`, `world`, `art`, `foundation`) and the test or review that accepts it.
- The documents keep what they are good at: the design, and a log that is only added to. The "what is next" tables move to the issues, and a session starts from an issue.
- Add the status header from the tidy-up (`Status · Owner · Last updated`) to each long document, and move the dated logs out of `AGENTS_AND_WORLD.md` and `studio/README.md` once step 2 has stopped the code citing their section numbers.

### Step 6 — cost, before the cast grows

T2 (the wake gate) and T7 (cost in the score sheet, with a ceiling kept by a test) from `docs/agents/TOKEN_ECONOMY.md`. They are small, and T7 is the same idea as the golden run: a figure that a test keeps.

---

## 4. Decisions for Daniel

1. **Steps 0-2 before S2?** Recommended. S1 is already written and can merge as it is; it then becomes one of the systems moved in step 2.
2. **Protect `main`** so that the check must pass. Recommended once the first run is green.
3. **Keep the score sheets in git**, or keep only a summary file if the folder is large.
4. **Issues as the backlog**, or a single `docs/BACKLOG.md` if the work should stay readable offline.

## 5. What this plan does not do

- It does not change the game's rules or any number.
- It does not rewrite `c1600/server/play_server.py` or `c1600/server/export_html.py` (the latter retired 2026-12-21, V20).
- It does not add a database: saved state is files (a pickle today, JSON after step 2) until the multiplayer world needs more.
