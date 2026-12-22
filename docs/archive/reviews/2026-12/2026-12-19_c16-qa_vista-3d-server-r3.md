# c16-qa — PR #115 (`vista-3d-camera`): the server and brain lines of the 3D view, re-check 2 — 2026-12-19
**Status:** AMBER — A and B are fixed and the gate is green on 42829d8. What holds the status is C alone: under the guide, a test weaker than it looks counts as AMBER. It is not a reason to hold the pull request.
**Round 3: the guide asks whether the approach is in question. It is not.** Each round shrank the open list (8, then 3, then 1 low). Nothing found in one round came back in the next.
**Level:** 2. **Round:** 3 on this topic. **Took:** about 7 min (10:35 to 10:42).
**Looked at:** commit 42829d8 on `vista-3d-camera` (pushed). Worktree clean apart from this note. Range: cd4389a..42829d8.

## Bottom line
Mergeable as far as the simulation and the server go. The open item is C, one test that does not exercise the routes. It can be done in this pull request or after it, and Daniel can choose (Asks).

## Earlier findings
| # | Round 2 | Now | How I know |
|---|---|---|---|
| A | `STRUCTURE.md` said both routes fall back | **Fixed** | Read: `docs/project/STRUCTURE.md:31` says the stages route falls back and the sprite route has no fallback and needs numpy and Pillow. This matches what I ran in round 2 (200 and 500). |
| B | "del herramientas" on the ticker | **Fixed** | Run on real text, 100 turns each of `default` 42 and `cartagena_1600` 1700, with the offline brain and a cast of three: 4,831 event lines and 800 order answers. Every "del <raw id>" found becomes "de <name>": "del tools" → "de herramientas", "del cured_meat" → "de cecina", "del wine_cask" → "de vino", and 7 more forms. "de chocolate", "de piedra" and "de teja" (96 hits) stay as they were. "Casa del Puerto" and "desde tools" (→ "desde herramientas") come out right. The new test fails with round 2's `_goods_es` put back (1 failed, 17 passed). |
| C | Two tests check less than they look | **Open, low** (unchanged by choice) | Read. The voice test reads the source text. The text tests call the helpers, not the routes. |

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`. Brain offline, journal sent to my scratch folder, decisions file to nowhere (`golden.clean_room`).
- GitHub check for 42829d8: `lint and ontology`, `core`, `agents`, `view`, `whole`, `pytest` all **success** (15:35 to 15:39 UTC).
- `tools/golden.py`: unchanged. `ruff check` on `spectate.py` and the test file: clean.
- `pytest tests/view/test_spectate_text.py`: 18 passed. With round 2's `_goods_es` put back by a plugin: 1 failed.
- The probe described under B, and the made-up lines below.

## Findings
D. **Low (run, on a made-up line only). A correct "del" before an id that is already a Spanish word is lost.** `spectate.py:321-323`. `_goods_es("el precio del chocolate sube")` gives "el precio de chocolate sube". `chocolate` is the only masculine id that is its own Spanish name; `cal`, `teja` and `piedra` are feminine, so correct Spanish never puts "del" before them. Neither run produced "del chocolate", and no file in `studio/` or `c1600/` contains it (grep). Direction, only if it ever shows: rewrite "del" only when the id differs from its Spanish name.

## Acknowledged
- K10: `spectate.py` +2 lines net this round; `run_turn` and `play_server.py` untouched.

## Not checked
- The rest of the range is this round's documents.

## Asks
- Round 3, by the guide: should C be done in this pull request (one test that gets `/api/spectate/state` with a refused order and an `IMPORT` trade), or merge now and file it as a later task? The approach itself needs no change.

## Next
- None.

## State I left
- Scratch folder `_crew_scratch/tomas/` deleted (a defect plugin and a brain journal).
- Test and simulation runs may append to `logs/` in this folder, as in rounds 1 and 2. No server touched.
- This note uncommitted.

## About my brief
- Nothing new.
