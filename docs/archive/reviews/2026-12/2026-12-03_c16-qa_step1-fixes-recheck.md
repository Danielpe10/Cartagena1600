# c16-qa (Tomas) — re-check of the step 1 fix (5709b6a) against the 10 findings of QA_2026-12-03_steps_0_1 — 2026-12-03

**Status:** AMBER — both RED findings are fixed and I could not break the fix in the cases tried; what is left is three parts of the fix that no test protects, one decorative test line, and statements in the plan that say "fixed, with tests" where it is not.
**Looked at:** `git diff e3de382..5709b6a`, run on commit 5b2e254, branch `crew` (the simulation code there is the same as 5709b6a; only `tools/build_ontology.py` came later). Working tree: no tracked file modified; six untracked notes by other agents in `docs/archive/reviews/`.

## Bottom line
The fix does what it says for the two things that made the first version RED: a world saved with a cast resumes exactly, and a second world built, run, saved or loaded beside a first no longer changes the first. The config check and the wider golden run also hold. It is fit to keep. Before step 2 leans on it, add the three missing tests (finding A) and correct the two "fixed" statements in `docs/project/FOUNDATION_PLAN.md:101` (findings B, D).

## What I ran
Python `<Projects>\venv\Scripts\python.exe`, Windows 11, all from the repository root. Scratch scripts were in `_crew_scratch/tomas/`.

| Run | Result |
|---|---|
| `python tools/build_ontology.py --check` / `python tools/golden.py` | "ontology up to date" / "golden run unchanged", exit 0 both |
| `python -m pytest tests -q -p no:cacheprovider` | 137 passed, 37 s |
| Test files in reverse order | 137 passed, 50 s |
| `tests/test_worldstate.py` alone; its 11 tests in reverse order | 11 passed, 7.6 s; 11 passed |
| Same file with `CEREBRO_CAST="Casa Aguirre"` in the environment; `tools/golden.py` with it; `tools/golden.py` under `PYTHONHASHSEED` 1 and 2 | 11 passed; unchanged; unchanged |
| Save in one process, straight run in a second, load in a third (`PYTHONHASHSEED` 22 / 11 / 33), 4 scenarios, with and without a cast of two houses, cast not set in the loading process; turns 21-35 hashed turn by turn | 8 of 8 identical |
| Same with `config.SKILLS_ENABLED = True` in the saving process | load without the switch refuses, naming it; with the switch, identical to the straight run; control: the switch does change the run |
| Second world built / built and run / built, run, saved and loaded, before turn 2, 3, 4, 6 of a first world, 3 scenarios (36 cases, the 12 of the first review among them) | 0 with duplicate shipment IDs, 0 with a log different from the first world alone |
| Two worlds taking turns alternately, 25 turns, 3 pairs of scenarios | each identical to itself alone |
| A first world with a player and two buildings, a second world with a player built and run in between | first world's log identical; house IDs 57, 58 in both |
| `agent_actions.options()` called before turns 6, 10, 15 or never | real log identical; the real counter no longer moves (31 → 31) |
| 150 turns in each of 4 scenarios, watching `Agent._id_counter` around `_use_counters` | never moved by it; no duplicate house IDs |
| Code at e3de382 (`git archive` into scratch) against today's, 5 scenario/seed pairs, 60 turns, full log hash, different hash seeds | 5 of 5 identical: the fix changes nothing for one world per process |
| 17 defects put back in memory by a pytest plugin, one at a time, against `tests/test_worldstate.py` | 12 caught, 5 not (findings A, C) |
| 22 constants changed in memory against the golden run | 17 caught; the 5 not caught leave the turn log unchanged and are in K5 |
| 12 bad files given to `worldstate.load` | finding D |

## Earlier findings

| # | Earlier finding | Now | Evidence (run unless marked) |
|---|---|---|---|
| 1 | The cast is not saved | **fixed** | 8 cross-process cases identical with the cast unset in the loading process; `test_the_cast_is_saved_with_the_world` fails when the restore is removed |
| 2 | Counter reset gives a live world duplicate shipment IDs and other money | **fixed** | 36 cases, no duplicates, logs identical; the original reproduction now prints the same money for both lines; the old defect put back makes 5 tests fail |
| 3 | Golden test depends on `CEREBRO_CAST` and on test order | **fixed**, test of it weak | passes with the variable set, alone and through `tools/golden.py`; reverse order passes. The line in the test that claims to check this does nothing (finding C). In the full suite with the variable set, the older `test_sim.py::test_a_lapsed_buy_order_hands_buying_back_to_the_house_rule` still fails (outside this change) |
| 4 | Golden run sees money only; tolerance; NaN | **changed** (much narrower) | of the 14 it missed: 9 now caught (happiness, residencia, both Cabildo constants, `AGENT_ACTION_TTL`, guild fine, petition and offer lapse, spy cost), 5 still not reached (`GREMIO_RULE_JOIN_MIN`, `RESIDENCIA_MAX_FAILED_HOUSES`, `SLUM_THRESHOLD_MED`, `PIRATE_BASE_RISK`, `PIRATE_ZONE_YUCATAN`): K5. Happiness +0.0099 now reported; NaN and inf reported. The plan's claim "catches the six re-tried and the lapse of agent orders" is true |
| 5 | A config value changed in memory is in neither the save nor the code version | **fixed** | 487 constants stored (20 KB); refusal names the constant; a dict entry changed in place is seen; removing the check fails a test |
| 6 | "A missing piece of module state makes the test fail" is false | **fixed** for the statement; test gaps remain | the sentence is gone (`worldstate.py:18-20` now says the opposite). Skipping the restore of overrides, cast, player counter, alcabala rate, rates or ledger each fails `test_load_restores_each_piece_of_module_state`. Skipping `sim._use_counters()` does not (finding A) |
| 7 | `load()` adds to the order table without clearing it | **still open**; the plan says fixed | finding B |
| 8 | False or stale statements in `FOUNDATION_PLAN.md` | **fixed** but one | lines 44-46, 87, 165 corrected (25 turn-log keys agrees with `studio/ontology.json`). Line 73 still heads the step "(built on `foundation-step1`)". "Step 1 merged (pull request 2)": CANNOT TELL from here |
| 9 | The whole turn log is in every save | **still open**, now stated | `worldstate.py:29` and the plan's "still open" list say it. Save at turn 0 is 156 KB (was 136; the config is 20 KB). Not in `crew/ACKNOWLEDGED.md` |
| 10 | Smaller points | **changed** | Fixed: body checksum (cut or edited body refused); `*.world.<pid>.tmp` ignored and none left; flush to disk before the rename; `tests/test_worldstate.py` and `tools/golden.py` no longer write to `logs/decisions.jsonl` (478,932 bytes before and after four runs). Still open: header fields against the body, and raw errors for some bad files (finding D); `code_version()` still covers every `.py` in the root and no test checks what it covers (now said in its docstring); the Python version is written to the header and never compared (read) |

## Findings (new, most serious first)

**A. Three parts of the fix can be removed without any test failing — run.** AMBER, weak tests.
- House-ID half of `_use_counters` (`engine.py:688-690`). With it removed all 11 tests pass, and the defect is real: a world with a player, a `frontier` world built beside it, then a building bought: the new house gets ID 24, already used, and the log differs (as committed: ID 57, log identical). `test_a_second_world_does_not_change_the_first` only builds `default` beside `default`, and no house is made after the second world.
- `sim._use_counters()` in load (`worldstate.py:117`): removed, all pass. `tests/test_worldstate.py:146` checks the saved numbers, which the pickle carries anyway, not that they are in use.
- The removal of leftover orders (`worldstate.py:107-109`): removed, all pass.
- Reproduction of the first, from the root (prints `24 1` with the second line, `57 0` without it):
```python
import sys, os; sys.path.insert(0, os.getcwd())
import engine, agents.merchant as mm, agent_actions as aa; aa.DECISIONS_FILE = os.devnull
engine.SimEngine._use_counters = lambda self: mm.use_ids(self.shipment_ids)     # the house half removed
from engine import SimEngine; from player import BUILDING_CATALOGUE
e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600"); p = e.add_player(); p.gold += 5000
for _ in range(5): e.run_turn()
SimEngine(seed=7, verbose=False, scenario="frontier")
p.add_player_building(e, sorted(BUILDING_CATALOGUE)[0], operating_budget=200)
ids = [a.id for a in e.agents]; print(e.agents[-1].id, len(ids) - len(set(ids)))
```
- Direction: one test with a different scenario beside, a house made after it, and a house made straight after a load.

**B. `docs/project/FOUNDATION_PLAN.md:101` says "`load()` left other worlds' orders in the table ... Fixed, with tests". It is not fixed for a world still alive, and there is no test — run.** AMBER, false statement.
- `worldstate.py:107-109` removes only entries whose `id` a loaded building happens to share. World X gives `PRICE clothing -10%` at turn 4; world Y (turn 30, no orders) is loaded and its host calls `aa.expire(Y, Y.turn)`: `aa.active_count()` is 1 after the load and 0 after Y's expire; X's price target is never lifted (`{'clothing': 20.94}` at the end, `{}` alone) and X's log differs from X alone.
- The behaviour is inside K4 (one order table per process) and the docstring at `worldstate.py:103-104` warns about the cast. The plan's row is what is wrong. Direction: reword the row, or key the table by engine.

**C. `tests/test_worldstate.py:246` does nothing — run.** AMBER, weak test.
- `monkeypatch.setenv("CEREBRO_CAST", ...)` comes after `agent_actions` was imported; the variable is read once, at import (`agent_actions.py:445`). With `golden.clean_room` changed in memory so that it keeps the cast it finds, the test still passes; it fails (102 figures) only when the variable is really in the environment: `CEREBRO_CAST="Casa Aguirre" python -m pytest tests/test_worldstate.py`.
- The same for the order table: with `clean_room` changed so that it keeps the orders it finds, the file alone and the full suite (137) still pass.
- The protection itself works (finding 3 above). Direction: set `aa.PERSISTENT_HOUSES` in the test before `golden.run()`.

**D. "One kind of error" and "header checked against the body" hold in part — run.** AMBER, false statement (commit message; `worldstate.py:156`; plan line 101).
- `ValueError` with the project's message: empty file, cut file, edited body, header without body, format 1.
- Raw errors: first line `[]`, `null` or `12` → `AttributeError` (`worldstate.py:159`); a body with a right checksum that is not the expected dict → `TypeError`, or `KeyError: 'config'` (`worldstate.py:174`).
- A header edited to `turn 7, seed 1, houses 3, python 2.7.0` loads; `read_header()` says 7, the world is at turn 16, seed 1700. Only the body's checksum is compared.
- Direction: check the header is a dict, and compare turn and seed with the loaded world.

**E. `engine.py:688` has the literal `9000` — read.** Low; bends "no magic numbers". It repeats `player._PLAYER_ID_BASE` (`player.py:232`) with a comment; if that base moves, house IDs above it are silently left out of the count. Direction: import the name.

**F. After `agent_actions.options()` the shipment counter in use is the copy's — run; no effect found.** Low. `agent_actions.py:1955-1962` puts back the ledger, the rates and the order table, not `merchant._ids` (`_ids is e.shipment_ids` is False after the call). Every draw today happens inside `run_turn` or after `_use_counters`, so the real log is identical. A draw made between turns would take the copy's number. Direction: restore it there too, or say why not.

**G. `CLAUDE.md:54` still describes the golden run as "two seeds as nine figures" — read.** Low. It is three runs and 84, 84 and 86 figures. The plan's "still not caught" list (after line 101) leaves out the guild join rule, which K5 has.

## Acknowledged
- K3: the save is a pickle, tied to the code version.
- K4: the cast and the order table are per process. Run: loading a world with no cast beside a world with one replaces the first world's cast and its log changes; finding B is the order-table side.
- K5: the five constants the golden run does not reach are all in its list.
- K6: the brain's memory is not saved (read).
- K10: `run_turn` grew by one line (`engine.py:1728`), explained in the commit.

## Checked and sound
- The nine headline figures of the two rule runs in `tests/golden/rule_city.json` equal the e3de382 file to its rounding; the file's history has a reason for each of its two later changes. The scripted run gives 15 orders and all 15 pass.
- `_canon` gives the same config text in every process tried (no memory addresses in the 487 values; cross-process loads are not refused).
- A deep copy of the engine (`options()`) takes its own counter; the real one is untouched.
- The player's ID counter is still shared by the process (second world's player is 9001, alone 9000); it does not appear in the turn log (run).
- Tolerances: whole numbers exact; `ABS = 1e-4`; money within one part in a million (0.05 on 77,513.98 passes, by design).

## Not checked
- Linux (the workflow's machine): only this Windows Python was allowed. CANNOT TELL whether the 254 figures match there within `1e-6`.
- `play_server.py` was not started. Two threads in one process (a brain inside `options()` while the engine runs a turn): the copy puts its own counters and ledger in use; CANNOT TELL whether a host does this.
- Which test files still append to `logs/decisions.jsonl`: it grew from 0.48 MB to 2.1 MB during my full-suite runs, but other agents were running in this folder at the same time.
- `docs/` and `crew/` files added after 5709b6a, as instructed.

## Asks
1. Finding 9 (the whole turn log in every save): add it to `crew/ACKNOWLEDGED.md` until step 2, or have it trimmed now?
2. Finding B: is one order table per process acceptable until step 2 (then reword the plan), or should `load()` refuse while another world's orders are in the table?

## Next
- Next: Bruno - `flows.unexplained` is -0.10 at turn 29 of `cartagena_1600` seed 1700 (0.01 on four other turns); the invariant says about 0, the golden file records 0.1 as normal.
- Next: Danilo - "fixed" in `docs/project/FOUNDATION_PLAN.md:101` against findings B and D; `CLAUDE.md:54`.

## State I left
No tracked file changed; no git command that writes was run (`git archive` to a scratch folder only). `_crew_scratch/tomas/` deleted (the empty `_crew_scratch/` left for the other agents). Git-ignored side effects: `logs/decisions.jsonl` and `logs/_test_decisions.jsonl` grew through the full-suite runs; `__pycache__/` folders. Files not mine, left alone: six `docs/archive/reviews/2026-12/2026-12-03_c16-*` notes (bridge, definitions, librarian, security, tracer, versions).

## About my brief
- **Python.** `crew/GUIDE.md:9` and `CLAUDE.md:28` say "a `.venv` in the repository root"; there is none in this worktree and this machine allows one interpreter only. I had it from the caller. The guide should say where the machine's rule is written, and that `-p no:cacheprovider` is wanted here.
- **Scratch folder.** The guide says "delete the folder when you finish"; with other agents in the same tree that would delete their work. It should say: your own subfolder `_crew_scratch/<name>/`, delete only that.
- **Note length and shape.** The guide caps a note at about 400 words unless RED; a re-check of ten findings with evidence cannot fit, and `c16-qa.md` asks for "what you ran" and "the state you left", which the guide's layout has no heading for. I added both. The guide's example file name (`_c16-qa_step1-fixes`) and the older note's name (`QA_2026-12-03_...`) follow different patterns.
- **`git archive`** is not in the guide's read-only list. I used it (it writes nothing to the repository) to run the old code beside the new; the brief's step "old code against new" needs it or `git worktree`, which is forbidden.
- **How to put a defect back.** `c16-qa.md` step 3 says "monkeypatch, never an edit" but not how to do that for a whole test file. I wrote a pytest plugin in scratch loaded with `-p` and `PYTHONPATH`; one line saying so would save time.
- **`studio/ontology.json`, `state_outside_the_engine`.** The `named_in_worldstate` hint is wrong in three rows after this fix: `Agent._id_counter` is true only because the text search matches `PlayerCasa._id_counter` (worldstate no longer names it; the engine's `_use_counters` handles it); `ledger.CURRENT` is false although `worldstate.py` calls `ledger.use`; `merchant._ids` is false although the engine carries it. A column "who restores it" would be more use than a text search.
- **Constants outside `config.py`.** `CABILDO_TERM` and `CABILDO_RULE_TASA_TRIGGER` are defaults in `cabildo.py:27-32`, read through config. The invariant "constants live in `config.py`" and the ontology do not mention this pattern; I had to find it when two constants of the first review "did not exist". Such a default is in a save's config only once someone sets it on `config`.
- **K4** lists the cast, the order table, the alcabala rates and the ledger; `PlayerCasa._id_counter` is the same kind of state and is not listed.
- **K5** and the plan's own list differ by one item (the guild join rule).
- **`docs/project/DECISIONS.md`** had nothing that bears on this job except O1 (`SKILLS_ENABLED`); the brief could say so and save the read.
- **The task's claims.** The brief says to take claims from commit messages, tests and the plan. For a re-check it should also say: read the earlier note's reproductions and run them first; that was the fastest part of this job.
- **Status words.** The guide's RED ("would send the next session the wrong way") could be read to cover a false "fixed" in a plan (findings B, D); `c16-qa.md` puts a false statement in a document at AMBER. I followed `c16-qa.md`.
