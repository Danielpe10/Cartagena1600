# c1600/server: rules for a coding session

Read `docs/view/STATE.md` first: what is built, open and next in the views. This file holds the rules and contracts of the server. Moved here from the root `CLAUDE.md` on 2026-12-21.

## Gotchas
- The game page is `static/game.html` since 2026-12-21, no longer an f-string: write its JavaScript with single braces. `play_server.py` reads it once at import (`_game_page`) and puts in each `@@NAME@@` the value of `_NAME` computed above it (`_GAME_PAGE_VALUES`); a new value gets a marker there and a line in that table. The page served at `/` is `GAME_HTML`. Its styles are `static/game.css` and its script `static/game.js`, served as they are by Flask's static route; only `game.html` has markers, all in its first `<script>` (and the two tax tables), which runs before `game.js`.
- Large edits to `play_server.py` have truncated the file before: make small targeted replacements and check the file still parses.
- The server needs `--player "Name"` for player mode; the player is added in the `__main__` block of `play_server.py` (`_sim.add_player`).
- The root `play_server.py` only starts this folder's `play_server.py`, except `--replay`, which runs `replay.py` and loads no simulation.
- The server refuses to start if something already answers on its port.

## Files
| File | Role |
|------|------|
| `play_server.py` | Flask app, the values the game page is filled with, player REST API (the page itself: `static/game.html`) |
| `spectate.py` | `/spectate`, `/vista3d`, `/api/spectate/{map,state,step,thoughts,voxels,stages,sprite,house/<id>}`; assigns homes and per-turn errands |
| `run_record.py` | The run's record in `logs/runs/` |
| `replay.py` | A recorded run in the spectator view, with no simulation |
| `export_html.py` | The run's `report.html` |

## Contracts
- `/api/player/inventory` → `{"items": [...], "total_value": N, "standing_sells": [...]}`; the front end reads `d.items`.
- `/end_run` POST saves `.txt` + `.html` to `logs/` and a checkpoint of the run's record; the run goes on (the game page's "Guardar Log").
- `/api/map` serves `city_map.snapshot()`.
- `tileset.png` tile → sprite mapping lives in `TILE_SPRITES` / `ZONE_BUILDING_SPRITE` in `play_server.py` (game UI only). The stream view does not use them: it takes its sprites from `studio/world.json` and `static/buildings.json` (`studio/README.md`).

## The run record
Every run is recorded in `logs/runs/<stamp>_s<seed>_<start>/` (`run_record.py`): each turn's log as it ends, the world every `RECORD_SAVE_EVERY` turns (config.py, 10), what the spectator view was told (`view.jsonl.gz`, for `--replay`), and at the end (Ctrl+C or `--turns` reached) the final world, `run.txt`, `report.html`, the brain's thoughts and journal, the agents' decisions and `summary.md`. `--turns N` ends the run at turn N for the game page and the spectator alike (both answer 409 after it). Stop with Ctrl+C once, not by closing the window, and wait for "Partida guardada" (a long run's run.txt and report.html take minutes; the reason, summary.md and the final world are written first).

Tests: `python -m pytest tests/view`. A view-only change runs the view and whole suites in CI (ruling C17).
