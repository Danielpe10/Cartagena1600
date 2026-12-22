# c16-qa — PR #115 (`vista-3d-camera`): the server and brain lines of the 3D view, re-check — 2026-12-19
**Status:** AMBER — all eight findings of round 1 are fixed or answered, and the gate is green on cd4389a, including core; one sentence the fix added to `docs/project/STRUCTURE.md` is false (the sprite route has no fallback).
**Level:** 2 (asked: re-check; the fix touches `c1600/server/spectate.py` and `tools/build_ontology.py`, both level 2). **Round:** 2 on this topic. **Took:** about 6 min (10:29 to 10:35).
**Looked at:** commit cd4389a on `vista-3d-camera` (pushed), worktree clean apart from git-ignored files and this note. Range re-checked: 4a6cd16..cd4389a.

## Bottom line
The code is ready as far as the simulation goes. The text cleaning is now tested; every defect I put back fails a test. The deals show no raw party, and no ticker line goes over 140. The stages route logs its fallback and leaves `sys.path` as it found it. One word to fix: `docs/project/STRUCTURE.md:31` says both routes that import `tools/art/ashes.py` have a fallback, but the sprite route answers 500 without numpy or Pillow. The "del herramientas" line you asked for comes from a real run; it is below (R1-3).

## Earlier findings
| # | Round 1 | Now | How I know |
|---|---|---|---|
| 1 | Text cleaning untested | **Fixed** | Run: 8 defects put back one at a time (`_goods_es` no-op, `_PARTY` names removed, the `costo` parenthesis back, cut before naming, no cut, Maracaibo lower case, `_thoughts_es` no-op, `@` left in). Each fails at least one test of `tests/view/test_spectate_text.py` (3, 7, 1, 1, 1, 1, 1, 1 failures). `test_offline_voice.py` fails on `main`'s brain file, which has the old line (grep: 1 hit). |
| 2 | Raw `IMPORT` in the deals | **Fixed** | Run: 100 turns each on `default` 42, `cartagena_1600` 1700 and `default` 1700. No buyer or seller in any trade (not only the six shown) is left in capitals. |
| 3 | Line over `TICKER_CHARS`; "del herramientas" | **Length fixed; grammar still open** | Run: 7,492 lines, none over 140, and no snake_case word left in a line. Grammar, real lines: `cartagena_1600` seed 1700 turn 42, "¡SAQUEO! Filibusteros abordaron la flota de La Casa Flamenca en alta mar: 50% del tools robado (0.5 unidades)." becomes "… 50% del herramientas robado …". The same template gives "del cecina" (`default` 42 turn 24), "del melaza" (turn 20), "del embutidos" and "del cigarros". The words come from `c1600/systems/fleet.py:351`, `f"{lost_frac:.0%} del {fleet.cargo_good} robado "`. |
| 4 | Route silent, `tools/art` left on `sys.path` | **Fixed** (numpy and Pillow still needed, as stated) | Run: with `tools/art` missing, or numpy or PIL blocked, the route answers 200 and `{}` and logs "WARNING in spectate: /api/spectate/stages: no stage tables (...)". `tools/art` is off `sys.path` afterwards. With everything present: 30, 59 and 59 entries, and `tools/art` still off. `ashes.py` makes no import after load time, so taking the folder off the path cannot break it later (grep). |
| 5 | "tools/ never imported by the game" | **Fixed, with one false clause** (finding A below) | Read: the ontology and `STRUCTURE.md` name both imports; `build_ontology.py --check` passes. |
| 6 | Three document statements | **Fixed** | Read: `docs/README.md:66` no longer says "not yet on `main`". `main.js` has 3,895 lines ("about 3,900"). The routes row names `/voxels` and `/stages`. |
| 7 | Test comment | **Fixed** | Read. |
| 8 | "maracaibo" | **Fixed** | Run: the test passes, and fails with lower case put back. |

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`. Simulations through `golden.clean_room`; no brain run this round.
- GitHub check for cd4389a: `lint and ontology`, `core`, `agents`, `view`, `whole`, `pytest` all **success** (15:29 to 15:31 UTC). This time `core`, which holds the golden test, ran as well.
- `tools/golden.py`: unchanged. `tools/build_ontology.py --check`: up to date. `ruff check` on the five changed Python files: clean.
- `pytest tests/view tests/agents/test_offline_voice.py -p no:cacheprovider`: 117 passed, 3 skipped (32 s).
- `pytest tests/view/test_spectate_text.py tests/agents/test_offline_voice.py` with each defect plugin: 18 passed clean; the failures are in the table above.
- Probes: the route under three missing parts; trades, ticker lines and "del" lines over three 100-turn runs (as in the table).

## Findings
A. **AMBER (run). `docs/project/STRUCTURE.md:31` says both routes that import `tools/art/ashes.py` have "a fallback"; the sprite route has none.** `spectate_stage_sprite` (`spectate.py:1139-1142`) imports `ashes` outside any `try`. With numpy or PIL blocked, `GET /api/spectate/sprite/casa_balcon/chamuscada.png` answers **500** (traceback `ModuleNotFoundError`), while `/api/spectate/stages` answers 200. Reproduce: set `sys.modules["numpy"] = None` before importing `c1600.server.spectate`, register `spectate.bp` on a Flask app, and GET both routes. Direction: say "the stages route with a fallback, the sprite route without", or give the sprite route the same fallback.
B. **Low (run). "del" before a feminine or plural good on the ticker.** See R1-3 above for the lines and their source. This is not new to the branch: before it the line read "del tools". The translation only makes it visible. Direction: the viewer's line could say "de la carga" or use an article taken with the good's name. The simulation's own text is the economy's to change, not this branch's.
C. **Low (read). Two tests check less than they look.**
   - `test_offline_voice.py` checks the source text of `offline_thought` for "se cansan de tanto", not the lines it produces. Another rewording with the same fault would pass.
   - `test_spectate_text.py` tests the helpers, not that `_build_state` and `/api/spectate/thoughts` call them. Taking `_thoughts_es(...)` out of a route would pass.
   Direction, if worth it: one test that gets `/api/spectate/state` from a world with a refused order and an `IMPORT` trade.

## Acknowledged
- K10: `spectate.py` grows by 42 lines this round, all in helpers and the stages route; `run_turn` and `play_server.py` are untouched.

## Checked and sound
- `_event_line_raw` now returns a pair; its only caller is `_event_line` (grep over `c1600`, `tools`, `tests`). Lines taken from `world.json` and the two growth lines are still returned uncut, as before.
- The `_PARTY` names change only the `trades` list of the state payload. Nothing in the engine reads them.

## Not checked
- `static/vista3d/main.js` and `studio/voxels.json` changes in this range (the ruins' burn marks): studio QA's, filed SHIP.
- Whether "su almacén" reads well for `STOCK` in "seller → buyer": wording, the studio's call.

## Asks
- None new. Round 1's question stands: should the stage tables move out of `tools/art/ashes.py`, or stay as the two named exceptions now written down?

## Next
- Next: Walter - trace the pirate loss line `fleet.py:351` ("% del {good} robado") to the ticker, for its article with feminine and plural goods.

## State I left
- Scratch folder `_crew_scratch/tomas/` deleted (one defect plugin).
- No server touched. Test runs append to `logs/` in this folder (the tests' own logs). The servers on ports 5000 and 5001 write there too.
- This note uncommitted; round 1's note is committed in 317045e.

## About my brief
- Nothing new.
