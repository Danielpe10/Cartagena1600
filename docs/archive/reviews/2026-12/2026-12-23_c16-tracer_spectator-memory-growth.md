# c16-tracer — why the spectator server grows about 1.2 MB a turn — 2026-12-23
**Status:** AMBER — the growth is a record kept on purpose (every turn's full log stays in memory), with no bound anywhere; it will reach about 2 GB by turn 1500.
**Level:** 1 (a trace; nothing changed). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** branch vista-3d-soak (main plus view-only changes) for the code paths; the measurement ran from that worktree. Nothing in the repository was edited.

## Bottom line
`SimEngine.log` appends each turn's whole log dict (`engine.py:2074`) and nothing ever trims it. A turn log is 370 to 575 KB as JSON, and about 1 MB or more as live Python objects. It is a leak in effect, not a defect in one system: two keys hold 70% of it, `relations` (82 MB of 232 MB at turn 250) and `agents` (81 MB). The fix belongs to core (the engine owns the list); the smallest one is a cap on `self.log` to the last N turns, but the whole-history readers listed below must be settled first. I did not change anything.

## What I ran
Free, headless, the interpreter the caller named, `PYTHONUTF8=1`, `clean_room`: `cartagena_1600`, seed 1700, `START_1586_THIRDS` on (the roster and start the soak used), 250 turns, `tracemalloc` (8 frames), snapshots at turns 50 and 250, plus a deep size count of `e.log` and of everything else on the engine. Script and output: `logs/memtrace/trace.py`, `logs/memtrace/out1.txt` in the soak worktree (git-ignored).

| | turn 50 | turn 250 |
|---|---|---|
| traced Python memory | 38.8 MB | 268.3 MB |
| `e.log` deep size | 36.0 MB | 231.8 MB |
| the rest of the engine | about 3.6 MB | about 9.6 MB |
| last turn log as JSON | 368 KB | 575 KB |

- Growth: 229 MB over 200 turns = 1.15 MB a turn traced, 0.98 MB a turn for `e.log` alone. The soak saw 1.2 MB a turn. The match says the view layer adds almost nothing; the engine's own log is the growth.
- The brain is `offline` (`pick_provider`, `cerebro_cartagena.py:137`; `run.json` of the live run says `"provider": "offline"`). No model, no key.
- `e.log` by key at turn 250 (MB): `relations` 82.1, `agents` 81.3, `people` 21.1, `agent_actions` 9.4, `trades` 7.8, `town` 4.0, `messages` 3.5.
- The writers, by traceback: `relations.py:135-137` (`snapshot()` copies every pair's `by` and `events`, called at `engine.py:3096`), `houses/base.py:342` (`ask_prices`, per house per turn, called from `engine.py:3045`), `houses/casa.py:434` (`stored`), `systems/people.py:300-315` (`people.snapshot()`, `engine.py:3088`). Each snapshot is a fresh copy, so nothing is shared between turns.
- The log is also what the recorder writes: the live run's `turns.jsonl` is 319 MB and `world_latest.sav` 116 MB at turn about 600 (the save pickles the whole engine, log included, every 10 turns, `run_record.py:179-181`). The save is also a transient spike in memory.

## Findings
1. **`engine.py:2074` `self.log.append(turn_log)` with no bound** (run). The only readers inside `c1600` that need more than the last entry: `export_txt` (`engine.py:3383`), `censos.report_lines(self.log)` (`engine.py:3616`), and the gates, which read the last `AGENT_HIRE_USE_TURNS` turns (`agent_actions.py:2556`, which already cuts the log to that for its copies: proof that a short log is enough there). The server reads only `sim.log[-1]` (`spectate.py:1206, 1344, 1389`), and `engine.py:3098, 3187` read `[-1]`. Projection, not measured past turn 598: the per-turn size grows too (368 to 575 KB), so at 1.2 to 1.5 MB a turn the process reaches about 1.8 to 2.2 GB at turn 1500, and a 1,500-turn save about 300 MB. Owner: core (`c1600/sim/engine.py`). Smallest fix: keep `self.log` as the last N turns (N at least `_CLONE_LOG_TURNS`, say 30), after deciding what `export_txt`, the end-of-run report and `censos.report_lines` do with a short log (they would need the recorder's `turns.jsonl`, which already holds every turn on disk). Touches: golden run (it reads `e.log[-1]`, `golden.py:109`, and tests that count `len(e.log)`), the money invariant not at all, the save format (the log shrinks).
2. **Smaller, separate:** `engine.market` grows 2.7 to 7.5 MB over the same 200 turns (about 0.025 MB a turn, run): about 40 MB more by turn 1500. Not the cause; named so it is not missed after finding 1 is fixed.
3. **`run_record.RunRecorder.turn` (`run_record.py:166`) is not a holder:** it writes each turn to disk and keeps nothing (read, and the live folder confirms it).

## Acknowledged
None met.

## Checked and sound
The recorder, the brain (offline), `spectate.py`'s module state (`_homes`, `_last_fleet_state`, `_stage_png`: small dicts keyed by house or stage, read only, not run) and the browser (flat, per the caller) do not add to the growth.

## Not checked
The live server's own heap (not touched, as asked); `replay.ViewWriter` and `spectate.view_record` buffers (the headless run has no view; the match with the soak's slope says they are small, but I did not measure them); behaviour past turn 598; whether a log cap changes any golden figure (not tried; I do not edit).

## Asks
None.

## Next
Next: Tomas - a 1,500-turn stream will pass 2 GB; a run on a small machine ends by memory, not by `--turns`.
Next: Bruno - the live run's `world_latest.sav` is 116 MB at turn about 600 and `turns.jsonl` 319 MB: both are the same log, saved whole.

## State I left
Scratch is under the soak worktree's `logs/memtrace/` (git-ignored, as the caller asked; not deleted, the caller may want `out1.txt`). No server started. Nothing written to `logs/decisions.jsonl` (`clean_room` sends it to nowhere).

## About my brief
The brief names `_crew_scratch/<name>/` while the caller named `logs/memtrace/`; the caller's path was used.
