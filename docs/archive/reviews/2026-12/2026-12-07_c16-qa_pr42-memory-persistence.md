# c16-qa — PR #42 (memory-persistence): the brain's memory saved and loaded — 2026-12-07
**Status:** RED — `--memory`, the only way the server loads a memory, puts it into a new world at turn 0: the cast house is then not asked for 39 turns, with no error, and after that its briefing shows both runs' books mixed.
**Looked at:** commit 8bc7f3e on `memory-persistence` (6aca8c7 plus a merge of `main` 747e079), exported with `git archive`; working tree of the export clean.

## Bottom line
A save then load in the middle of a run gives the same HouseMemory, field by field, and the same briefing except for two pieces of brain state that are not in `memory.json` (finding 2). But the flag the PR adds loads the memory into a fresh world, and there the memory does damage. Fix finding 1 before merge: check the memory against the world it is loaded into, or load it only together with that world's save. Findings 2-6 can follow.

## What I ran
Interpreter: the one the caller named (Python 3.9), `PYTHONUTF8=1`, in exported trees outside the main folder. Scenario `cartagena_1600`, seed 1700, cast `Casa Aguirre`, a scripted stand-in model (as `tests/test_sim._scripted`). Every figure below is from that city.
- `tools/build_ontology.py --check`: up to date. `tests/test_memory_persistence.py`: 5 passed (8 s). `tools/golden.py`: unchanged.
- `test_memory_persistence.py test_run_record.py test_sim.py` (slow tests included), then in reverse order: 84 passed, 1 skipped each time (4 min 47 s, 4 min 58 s).
- A resume script: run A to turn N, saving the world (`sim.save`) and the memory (`save_memory`) at turn S; run B in a new process loads both and plays on. The prompts of turns S+1..N are compared line by line. Two cases: S=20, N=32, `decide_every` 8; S=78, N=84, `decide_every` 1 (Casa Aguirre's head dies on turn 76).
- The `--memory` route: a memory saved at turn 40, loaded into `SimEngine(seed=1700, scenario="cartagena_1600")` at turn 0, which is what `play_server.py --memory` does. 30 and 52 turns, against 30 turns with no memory.
- Six bad memory files, each loaded into a fresh brain and run for 3 turns.
- Test of the tests: a pytest plugin that makes `HouseMemory.from_dict` drop `lessons_refused` (and one that drops `calendar_quiet` and `creed_turn`).
- `git merge-tree --write-tree` against current `origin/main` (d9d7d46) and against PR #43: both clean. The combined tree of #42 and #43: ontology check up to date, `test_memory_persistence`, `test_run_record`, `test_defects_1204` 27 passed 1 skipped, golden unchanged.

## Findings
1. **RED (run): `--memory` loads a memory into a world at turn 0; the house sleeps, then sees two runs' books as one.** `c1600/server/play_server.py:5749-5752` loads the file into the brain of a world that starts at turn 0 (there is no flag to resume the world itself, as the PR's own doc line says). `HouseMemory.wake_reasons` (`c1600/brain/house_memory.py:114`, `since = turn - last["turn"]`) then gives a negative "since", so there is no check-in and no "order refused" wake. Measured: with a memory from turn 40, the model was asked on **no** turn of 30 (`cast_turns_rested` 30); without the memory it was asked on 13 of 30. The first ask came on turn 40. At turn 40 the briefing reads "80 turns at the helm", and "Earlier" lists turns 1-10, 11-20 and 21-30 twice (the old run's and this one's). In the meantime the rule moves that stand aside for a cast house (for example `agent_actions.py:2980`, read) do not run either. `memory.json` records no turn, seed, scenario or cast, so nothing can notice the mismatch. Repro: save a memory at turn 40 of a cast run; `Cerebro(cast=["Casa Aguirre"]).load_memory(path)` beside a new `SimEngine(seed=1700, scenario="cartagena_1600")`; run 30 turns and count the provider calls. Breaks: the PR's claim that the memory lets the run "go on where the run stopped"; it changes a run without an error. Direction: write turn, seed, scenario and cast into `memory.json` and refuse or warn when the world does not match, or make `--memory` resume both the world and the memory.
2. **AMBER (run): a mid-run save and load does not give the same briefing.** Two parts of the brain's state are not in `memory_state` (`c1600/brain/cerebro_cartagena.py:2086`). One is `Cerebro.memory`, the voice lines not to repeat (`:1589`): after a resume at 20, "Voice: do not open with" differs on turns 25-31, and nothing else does. The other is `_tempers`, the new head after a succession (`:2123`): after a resume at 78, the "Who:" line goes back from the new head's *Cautious Merchant* to the dead head's *Aggressive Speculator* on every turn 79-84. Every HouseMemory field matched at the end in both cases. Repro: the resume script above with S=78. Breaks: the docstring "what a restart needs to go on where the run stopped". Today no route resumes a world with a brain, hence AMBER. Direction: put `_tempers` and the voice lines in `memory_state`.
3. **AMBER (run): a bad file that is valid JSON is not "ignored, never fatal".** Two cases fail at load, which on the server means it does not start: `"version": [1]` gives TypeError (`cerebro_cartagena.py:2094`), and `"houses"` given as a list gives AttributeError (`:2097`). Three cases load, after which every brain turn raises: `rows` as numbers (TypeError), an order without `"outcome"` (KeyError), and an entry named "El Gobernador" without `"kind"`, which loads as a `HouseMemory` and has no `observe_office` (AttributeError; `memory_from_dict`, `house_memory.py:782`). On the server the brain's thread counts these as errors, and the whole cast is silent for the run. A missing file, a directory, truncated JSON and a newer version are ignored as claimed. Direction: check each entry's shape inside the `try`, parse the version inside it, and load "El Gobernador" only as `OfficeMemory`.
4. **AMBER (run): the round-trip tests miss a dropped field.** The fixture `_memory_after(22)` leaves `lessons_refused` empty. With `from_dict` changed to drop it, all 5 tests pass (plugin `-p`). Dropping `calendar_quiet` and `creed_turn` is caught. No test covers finding 1. Read: the checkpoint path (`RunRecorder.turn` writing `memory.json` every `RECORD_SAVE_EVERY` turns) is untested, since the test calls `rec._try` directly. Direction: a fixture with every field non-empty, and a test of `turn()` at a save turn.
5. **AMBER (read): documents left stale.** `docs/project/FOUNDATION_PLAN.md:114` and `:125` still say the brain's memory is not saved. The heading `docs/agents/AGENT_ARCHITECTURE_REVIEW.md:42` still reads "F6. Memory does not persist". `crew/ACKNOWLEDGED.md` K6 also (see Asks). The new lines in `AGENTS_AND_WORLD.md` are true, but they do not say that `--memory` loads into a world at turn 0.
6. **Low (read): the lock in `memory_state` protects nothing.** `memory_state` takes `self._lock`, but `_brief_cast` changes the memories without it. `to_dict` also returns the live lists, and the recorder's `json.dump` reads them after the lock is released (`run_record.py:260-266`). A checkpoint's `memory.json` can therefore mix two turns, or fail with "dictionary changed size", which `_try` records in run.json's errors, leaving a `.tmp` behind. I did not reproduce it. Direction: copy under a lock that the brain's step also holds.

## Acknowledged
- K6 (the brain's memory is not in a save; a live agent run cannot be resumed): still true for resume, and now partly built. Its line needs Daniel's word (Asks).
- K4 (cast and order table shared per process): the resume tests ran A and B in separate processes for this reason.

## Checked and sound
- `to_dict`, then JSON, then `memory_from_dict` gives back every field of HouseMemory and OfficeMemory, `calendar_quiet` and `creed_turn` included. The Governor keeps his kind when `"kind"` is present.
- Loading memory does not touch a rule-only run (read: `self.mem` is read only on cast paths, lines 1733, 1771, 2063, 2079). The golden run is unchanged.
- Houses in the file that are not in the world, or not in the cast, are carried along and never read (read).
- `memory.json` holds only `to_dict` output. A written file has no key, path or user name (scanned). The `--memory` path is a command-line argument and is read as JSON, not pickle; no route takes a path.
- Both test orders gave the same result. Merges with current `main` and with PR #43 are clean.

## Not checked
- The server itself (no server started: port 5000 is Daniel's), with a real or local model.
- Whether the world's people records hold the new head's temperament, which would let the brain recover it without saving `_tempers`.
- The full suite (the caller ran the fast one).

## Asks
- Should `--memory` refuse a memory from another turn, seed or scenario, or warn and load it anyway, or should it become a resume of world and memory together?
- K6: close it, or narrow it to "a live agent run cannot be resumed from the server"?

## Next
- Next: Laura - `FOUNDATION_PLAN.md` lines 114 and 125, and `AGENT_ARCHITECTURE_REVIEW.md` F6, against what this PR built.

## State I left
Exported trees, scripts and probe outputs were in a scratch folder outside the repository. All deleted except this note. Test runs in the exports wrote `logs/` there; those were deleted with them. The main working tree, its branch and `logs/` were not touched. `git fetch` and `git merge-tree --write-tree` were run (the latter adds loose objects only).

## About my brief
The guide puts scratch in `_crew_scratch/tomas/` inside the repository. The caller forbade writing to the main tree during the live run, so I used the session's scratch folder instead. The interpreter named is Python 3.9; `requirements.txt` says 3.12.
