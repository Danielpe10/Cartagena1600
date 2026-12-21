# c16-qa — PR #42 (memory-persistence) re-check after the fix — 2026-12-07
**Status:** AMBER. Finding 1 is fixed: a memory from another turn, seed or scenario is refused, and the brain is left exactly as it would be with no memory. Findings 2-5 are fixed. One new problem, found by reading: on the server, the `memory.json` written at a save turn will usually be refused next to that same save. Nothing loads it today, which is why this is AMBER and not RED.
**Looked at:** commit 47fa69f on `origin/memory-persistence` (fix commit over 8bc7f3e), exported with `git archive` to a scratch folder.

## What I ran
Python 3.9 (the venv the caller named), `PYTHONUTF8=1`, in the export.
- `tools/build_ontology.py --check`: up to date.
- `tests/test_memory_persistence.py tests/test_run_record.py`: 21 passed, 1 skipped (47 s). Reverse order: the same result (24 s). `tests/test_structure.py`: 5 passed.
- The repro from my first note: `_memory_after(40)` with cast Casa Aguirre, `save_memory`, then `load_memory(path, world={"turn": 0, ...})` beside a new `SimEngine(seed=1700, scenario="cartagena_1600")` (`sim.turn` is 0). Also a scenario mismatch at turn 40, a full match at turn 40, and a list in place of a dict.
- Tests of the tests. Four pytest plugins put a defect back, one at a time, over `test_memory_persistence.py`: `from_dict` drops `lessons_refused`; `load_memory_state` ignores `world`; load drops `tempers` and `voices`; `_check_memory_entry` does nothing.
- I did not run the golden run or the full suite. The change does not touch the simulation, the author reports golden unchanged, and GitHub runs the whole suite.

## Earlier findings
1. **Fixed.** A memory saved at turn 40 is refused next to a world at turn 0, with the reason "it remembers up to turn 40, the world is at turn 0". After the refusal, `mem`, the voice lines (`memory`) and `_tempers` are all empty, the same as in a brain that never loaded anything. So the cast house is asked exactly as often as with no memory. I checked this through the brain's state; I did not count model calls over 30 turns again. A seed or scenario mismatch is refused. The matching world (turn 40) loads. A file of the wrong type gives "not a memory file". `play_server.py:5750` passes `_sim.turn`, `args.seed` and `args.scenario`, which `scenario_for` has already resolved (`:5713`).
2. **Fixed.** `memory_state` carries `tempers` and `voices`, and load puts them back. Removing that restore fails `test_no_saved_field_is_lost`.
3. **Fixed.** The bad shapes from my first note load nothing and raise nothing, and "El Gobernador" without `kind` loads as `OfficeMemory`. Disabling `_check_memory_entry` fails the shape test.
4. **Fixed.** With `lessons_refused` dropped in `from_dict`, `test_no_saved_field_is_lost` fails. With the refusal removed, `test_a_memory_from_another_turn_seed_or_scenario_is_refused` fails. One weakness remains: in `test_the_record_writes_memory_at_a_save_turn...`, the stub `brain_memory` returns `"turn": sim.turn` itself. The test therefore shows that the recorder writes seed and scenario at the save turn, but it says nothing about which turn a real brain's memory is at (see N1).
5. **Fixed.** `FOUNDATION_PLAN.md`, `AGENT_ARCHITECTURE_REVIEW.md` F6 and `AGENTS_AND_WORLD.md` now say that the memory loads only beside the same world at the same turn, and that no flag resumes the world and the memory together. That is true of the code. Small point: the A6 line gives the memory save as "since 2026-12-06", and the two new lines give 2026-12-07. K6 is left for Daniel, as the commit says.
6. **Changed, as claimed.** `memory_state` returns a deep copy (`json.loads(json.dumps(...))`) made under `_lock`, so `json.dump` in the recorder no longer reads live lists. The brain's step still changes the memories without the lock, so the copy itself can still catch a turn half written. This is known and was not claimed fixed.

## New findings
N1. **AMBER (read): on the server, a checkpoint's `memory.json` usually trails its world and would be refused next to it.** `spectate.py:951` calls `brain().submit(tl)`, which with the background brain only queues the turn, and then `on_turn` → `RunRecorder.turn` (`run_record.py:178-181`). At a save turn that writes `world_latest.sav` and `memory.json` at once. The houses' rows for turn t are added later, on the brain's thread (`cerebro_cartagena.py:2084`, `m.observe` in `_brief_cast`). If the brain is still busy, the queued turn is replaced and that turn is never observed (`submit`, `turns_skipped`). So the file's `"turn"` (the newest row) is t-1 or lower beside `"world_turn": t`, and with a slow model it can be several turns lower. `load_memory_state` compares `state["turn"]` with the world's turn and ignores `world_turn`. A future resume from that checkpoint's world and memory would therefore be refused ("remembers up to turn t-1, the world is at turn t"). Whether it is refused would depend on how fast the model was. The end-of-run write (`run_record.py:247`) has the same race. The caller's suspicion is right. Nothing loads such a pair today, since no flag resumes the world. Repro (read): any background-brain run with a model slower than zero seconds; compare `turn` and `world_turn` in a checkpoint's `memory.json`. Breaks: the claim that the memory is written "beside the world" so a run can go on from both. Direction: decide the match on the `world_turn` the recorder writes, with the memory's own turn at or below it, or have the recorder snapshot after the brain has processed turn t. Add a test with a brain whose memory trails the world.
N2. **Low (read): `load_memory` without `world` still loads anything.** `world` is optional, and with `None` no check runs. The server passes it, and the only other callers are tests. Worth knowing for the resume flag to come.

## Checked and sound
- A refusal is decided before any state is touched. Voice lines and tempers are restored only after the refusal check, and tempers only for houses that loaded and for names in `PERSONAS`.
- An older file without `"turn"` falls back to its newest row and is refused against turn 0, which the test also covers.
- The new code adds no global state, no draw from a random generator and no money path. The ontology is up to date.

## Not checked
- The server itself (port 5000 is in use by a live run; no server started).
- The full suite, golden, ruff (the author ran them, and GitHub runs the suite).

## Asks
- For Daniel, through the caller: when the resume flag is built, should the memory match the world on `world_turn` and tolerate a memory a few turns behind, or must the recorder wait for the brain?

## Next
- Next: Walter - trace `memory.json` `turn` against `world_turn` in a checkpoint of a live background-brain run.

## State I left
The export, plugins and repro script are in the session scratch folder `tomas/` (re47, plug), and this note is in `tomas/notes/docs/archive/reviews/`. I did not touch the main tree, its branch or `logs/`. I ran `git fetch origin memory-persistence`. I started no server and ran one test process at a time.
