# View: the state of the views

*State page of the view area. Written 2026-12-21 from the documents and the code named below; nothing here was looked at on screen or measured again for this page. Update it when a change lands.*

## What this area is

`studio/README.md` stays the source of truth for visual work. This page says where things stand and points into it.

| Folder | What it owns |
|---|---|
| `c1600/server/` | `play_server.py` (the Flask app, the game page's values from config, the player's routes; the page is `static/game.html`), `spectate.py` (the spectator routes, homes and errands), `run_record.py` (a run's record in `logs/runs/`), `replay.py` (a recorded run served with no simulation) |
| `c1600/map/` | The 80 by 48 city (`city_map.py`), the real plan map (`real_map.py`, `plan_lots.py`), the Caribbean chart (`maps.py`), the 1586 layer (`ashes_layer.py`, `ashes_view.py`) |
| `static/` | The isometric page `spectate.html`; the 3D page `vista3d.html` and `vista3d/main.js`; Three.js r187 in `vendor/three/`; sprites and `buildings.json`; sound (`music.js`, `ambience.js`, `sfx/`, `music/`); the seat's `seat.js` (the desk, on `/play`), and on `/play3d` `seat/dock.js` (the seat's screen) with `seat/places.js` (the houses' flags on the map, the small plan) |
| `studio/` | The rules (`README.md`), the city's look (`world.json`), the 3D look (`voxels.json`), the plan maps (`maps/`), the reviewer (`crew/qc.md`), `guides/` |
| `tools/art/`, `tools/maps/`, `tools/voxel/`, `tools/qa/` | The art pipeline (`art.py`), map builders, the 3D kit's gate and concept requests, screenshots, frame time, soak runs |
| `tests/view/` | The view's tests; `fixtures/` holds a recorded run |

The pages are `/spectate` and `/vista3d`. The routes they read, all in `c1600/server/spectate.py`:

| Route | Read by |
|---|---|
| `/api/spectate/map`, `/state`, `/thoughts`, `/step` (POST: the next turn) | both pages |
| `/api/spectate/voxels` (`studio/voxels.json`, read on every call) | 3D |
| `/api/spectate/stages` (the drawn family a building takes in each 1586 stage) | 3D |
| `/api/spectate/sprite/<sid>/<stage>.png` (a building in a 1586 stage) | isometric |

The game page at `/` reads `/api/game/page-values`, `/api/map` and the player routes in `play_server.py`.

Rules that hold:
- The views only read the simulation. They change nothing except by asking for the next turn (`studio/README.md`, "Hard rules").
- The simulation does not use the map (`studio/README.md`, log of 2026-12-02). `city_map.py` stays 80 by 48; the picture is widened through `studio/world.json`. `c1600.map` and `c1600.server` are the top layer, "view" (`c1600/__init__.py`).
- The city's look is data in `studio/world.json`, the art's look in `tools/art/style.json`, the 3D look in `studio/voxels.json`. Scripts write `voxels.json` whole (`docs/view/VISTA_PLAN.md`, rule 7).
- The game page is `static/game.html`, `game.css` and `game.js` since 2026-12-21, plain HTML and JavaScript with single braces, served as they are; its values from config come from `/api/game/page-values` (`c1600/server/CLAUDE.md`). Before, it was an f-string in `play_server.py` with every brace doubled.
- Large edits to `play_server.py` have truncated it before. Make small edits and check that the file still parses.
- The gates of `tools/art/art.py`: nothing is generated from an unapproved parent (`emit` refuses); a sheet is recorded, packed and checked (object count, nothing cut off, a flat magenta frame), then approved by Daniel; `publish` copies only approved sheets (`studio/README.md`, "Gates").
- Looks are approved only by Daniel, from a live look. Review agents report and never fix (`docs/view/VISTA_PLAN.md`, rules 8 to 10).

## How to see it

```
python play_server.py --spectate                    # a live run; opens /spectate
python play_server.py --spectate --start 1586       # the city after Drake's fire, on the real map's 1586 layer
python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz --view vista3d
```
- The 3D page in a live run: `http://localhost:5000/vista3d` (the full command is in `docs/view/VISTA_PLAN.md` §10). Open one page, not two: each asks for the next turn on its own clock.
- Isometric URL parameters (read in `static/spectate.html`): `speed` (seconds a turn), `auto=0`, `panel=0`, `crowd=N`, `cam`, `fx=0`, `music`, `amb`, `rest`, `sounds`, `vol`. Keys: space, right arrow, + and -, `c`, `f`, `0`.
- 3D switches and keys (`follow=1`, `shot=`, `season=`, `fx=0`, `panel=0`, `sheet=N` and others): `docs/view/VISTA_PLAN.md` §10.
- OBS: `http://localhost:5000/spectate?speed=12` at 1920 by 1080 (`static/CLAUDE.md`). The isometric view streams until the 3D view passes its list (ruling V19, question 1).
- The replay, built 2026-12-21 (`c1600/server/replay.py`; `docs/project/PARTITION_PLAN.md`, phase 2). `--replay` takes a run's folder or a `view.jsonl.gz` file; it also takes `--view vista3d`, `--from-turn N`, `--speed`, `--port`, `--no-browser`. It loads no simulation, no brain and no model. The fixture is 20 turns of the 1586 start, seed 1700. After the last turn `step` answers 409.
- Every live run writes `view.jsonl.gz` in its folder under `logs/runs/`, so any run the view has shown can be replayed.
- What a replay does not show: the map's layout is the recorded one. After a change to `studio/world.json` or to the placements in `spectate.py`, use a live run or record again with `python tools/record_view.py`. The pages, scripts, sprites, `studio/voxels.json` and `static/buildings.json` are read as they are now.
- A change to Python or to `studio/world.json` needs the server stopped (Ctrl+C) and started again. The page is never cached (`studio/README.md`, "Seeing the game").

## What is built

| What | Document |
|---|---|
| Isometric view: walking sprites, bubbles, thought feed, ticker, homes and errands. Frozen since 2026-12-17: nothing new is built in it | `studio/README.md`; `docs/view/VISTA_PLAN.md` §1 |
| Its effects, stages 1 to 4 (wind, sea and sound; smoke, crews, crowds, boats; sound by place; light and weather), all on `main`, not every item of them (`docs/view/VISTA_PLAN.md` §6 lists what was never built). Stage 5 not built | `docs/view/FX_PLAN.md` (its status line) |
| The real plan map and the standard map; `--map` chooses | `studio/README.md`, "The real-plan map build" |
| The 1586 layer: ruins, scorched houses, works and rebuilding stages, tied to the simulation's buildings | `docs/view/MAP_1586.md`, `docs/view/ART_ACT1_ASHES.md`; `c1600/map/ashes_view.py` |
| 3D page and data: `static/vista3d/main.js`, `studio/voxels.json`, the contact sheet (`?sheet=N`) | `docs/view/VISTA_PLAN.md` §4 |
| 3D line A: A1 to A5 approved 2026-12-17; A6 (sound by place, the salute) and A7 (`fx=0`) built 2026-12-17 | `docs/view/VISTA_PLAN.md` §7 A |
| 3D line B: B4, B5 and B7 built 2026-12-18, rechecked SHIP 2026-12-19; B3's colour rulings built 2026-12-21 (pull request #121); María Mulata in blocks (SHIP, 2026-12-18) | `docs/view/VISTA_PLAN.md` §2, §7 B |
| 3D line C: C2 and C3 done 2026-12-18, rechecked SHIP 2026-12-19; C3's 2048 shadow map kept by Daniel 2026-12-21; C1 read on the laptop 2026-12-18 | `docs/view/VISTA_PLAN.md` §7 C |
| Approved from a live look on 2026-12-21: the ruins and burnt houses, the burnt cathedral of 1586, B3, the faint night shadow | `docs/view/VISTA_PLAN.md` §2 |
| The Caribbean chart under the game page's fleets (Mapa tab): Natural Earth coasts, period names by the run's start year, one projection with the overlay (2026-12-21) | `c1600/map/maps.py`; `tools/maps/build_caribbean_coast.py`; `tests/view/test_caribbean_map.py` |
| The run record: each turn's log, the world every 10 turns, run.txt and summary.md at the end, and `view.jsonl.gz` | `c1600/server/CLAUDE.md`, "The run record"; `c1600/server/run_record.py` |
| The replay, the fixture and the drift test | `docs/project/PARTITION_PLAN.md`, phase 2 |
| Art pipeline: 184 sprites published in `static/buildings.json` (the studio's log gives 184 on 2026-12-07; the manifest holds 184 today) | `studio/README.md`, log of 2026-12-07 |

## What is open

- **The Plaza Mayor recomposed (ruling V22, 2026-12-23)**, merged on Daniel's word the same day: the cabildo across the square from the palace, the stalls on the Plaza de la Aduana, nine casonas round the square as the richest houses' seats (`studio/README.md`, log of 2026-12-23).
- **Thatch that follows the middle class (ruling V23, 2026-12-23)**, merged the same day; not yet watched over a long run: most of the 1586 town outside the stone core in thatch, rebuilt from the plaza outward as the families of middle income and up grow (`studio/README.md`, log of 2026-12-23).
- **A6 and A7** wait for Daniel to listen and look. A6's one-hour soak in a real browser is not recorded as run (`docs/view/VISTA_PLAN.md` §7 A).
- **B1, the people:** the line-up concept was approved with QA's notes on 2026-12-18 and María is built. The plan does not mark B1 done; the people were a stand-in, not approved for a stream (§5, §7 B).
- **B2:** landmarks, the wall and harbour, and poor housing are first cuts with no approved concept picture. Each needs a paid run that Daniel starts (§5, question 6).
- **B6:** the whole contact sheet went through studio QA on 2026-12-18 and waits for Daniel's look.
- **C1, C4, C5:** OBS and another streaming machine not read; the soak of hours run 2026-12-23 (C4: no error, the page's memory flat over 540 turns; the music's clock slows only in a minimised or covered window, and Chrome on Windows treats a covered window as hidden, so a stream captures in OBS's browser source; the server's memory grows 1.2 MB a turn, as the engine keeps every turn's log, a core fix waiting for Daniel; frame times with the screen on and OBS still to read); Edge, the standard map and a second machine not measured. C2's long frames at turn 1 traced 2026-12-24 to shaders built as things were first drawn, the sun's shadow's twice (three.js draws the shadow before it counts the lights); they are now built before the first frame and once more after it, and the boats' search across the bay keeps its arrays (the longest 68 ms to 32, the same paths) (§7 C). C3's long frame a turn on the 1586 start traced 2026-12-23 to the animals and trades made again at every map change, now kept (each turn's worst frame, median 213 ms to 64); the frame after a redraw mended the same day: it was the new faces sent to the graphics chip all at once (12 to 83 ms), not the shadow (1 ms); they now go in parts into a second set of buffers, and the sight grid is cut by time (each redraw's longest step, median 111 and 76 ms to 46). Those three steps were cut by time the same day (the boxes 93 to 37 ms, the ground 66 to 42, the walk grid 45 to 38, medians), and a town announced during a redraw is no longer dropped (the view stayed a turn behind, or for good once the turns stopped). The bay's check of what changed, 4 to 50 ms in the frame of the new city's first picture, was cut by time the same day (that frame's median 68 and 71 ms to 49 and 50), and figures indoors or out of view are no longer posed every frame (the people's update in the close views 175 to 268 ms of page time a second to 43 to 50). The animals' and the people's update mended 2026-12-24: an animal is posed only when shown and in view, a joint set only when it turns, and an animal or a figure as it was in its last frame drawn keeps its boxes (`figStill`); the same boxes, checked against a fresh posing every frame. The two together, page and test copy side by side: the plaza about 190 ms a second to 85, the whole city about 390 to 285 (every figure is in view there, and most of them move).
- The earth streets were not reviewed by studio QA (§5).
- **Questions for Daniel** with no ruling yet (`docs/view/VISTA_PLAN.md` §9): 5, building heights from the 2D sprites or in `studio/voxels.json`; 6, the paid concept runs after the people; 8, people on a dark patch instead of a shadow; 9, the real map's straight north-west shore; 10, whether "no spanish music" meant the music was missing; 11, the checklist says streets are paved, they are earth; 12, night under `fx=0`; 13, when the ship salutes; 14, the sound map in Spanish or off the help line; 15, what `panel=0` hides in 3D.
- In the 2D art only `static/ships/galeon.png` still flies red, yellow, red, not the Cross of Burgundy: a redraw (§2, 2026-12-18). María's 2D sprite keeps the watermelon ("3D only for now").
- The game page's own city canvas still shows static dots; only the spectator pages animate (`static/CLAUDE.md`).
- The older tests in `tests/view` still build a world (`docs/project/PARTITION_PLAN.md`, phase 2, "Not done"). A grep for `SimEngine` on 2026-12-21 finds eight such files, among them `test_ashes_view.py`, `test_run_record.py` and the four `test_spectate_*.py`.
- Work on the 3D view goes on in another session (`vista-3d-rulings` merged as #121 on 2026-12-21; the work after it is on a local branch). Only what is on `main` is described here.

## What is next

The order of `docs/view/VISTA_PLAN.md` §7. Each item is built, shown to studio QA, then shown to Daniel with a live link, before the next.

1. Close line A: Daniel listens to A6 and looks at A7.
2. Line B: B1, the people from the approved line-up; B2, one concept picture each, then second cuts (the poor huts' wells and hammocks 2026-12-23, through studio QA); B6, Daniel's look at the contact sheet. B1's people built 2026-12-21; their faces 2026-12-22 (`people.face`, `addFace`; Doña Dhyna Luna and her pupils in looks of their own), through studio QA, waiting for Daniel's look.
3. Line C: C1 on the streaming machine and in OBS; C4, a soak of hours; C5, Edge, the standard map, a second machine.
4. Retire the isometric view once A, B1 and C1 to C4 pass and Daniel says so. Then `--spectate` opens `/vista3d`, the documents name the 3D page, and `/spectate` and its tools are removed or archived by his choice (§7, "When the isometric view is retired").
5. D, inside a building: built 2026-12-21, `/vista3d?room=<id>` from the read-only route `/api/spectate/house/<id>` (`docs/view/VISTA_PLAN.md` §D). From the city: a double-click on a head of house or his house opens his room, on the Cabildo or the palace its hall; `i` with no one followed, the hall the eye is on. The halls built the same day: `/vista3d?hall=cabildo` and `/vista3d?hall=gobernador`, from `/api/spectate/hall/<which>` and an approved concept (`concept_halls`). The tabaquería, herrería, botica and tintorería built from the same concept; no house in the 1586 run holds one, so `/vista3d?work=workshop:tobacco` (and iron, quina, indigo) shows a made-up one. Left: the ceca, añil and quina works (no picture).
6. E, animals, trades and the sounds that want recordings; each kind needs an approved picture first. The animals built 2026-12-21 from `concept_animals`: dogs, chickens, pigs, donkeys with the water carriers, gulls, pelicans and the two vultures. The trades built the same day from `concept_trades`: stall keepers who call out, the crier and his drummer, the ox-cart, the fisherman, the fish seller and the bread women. Their sounds in part: hammers near a works, the ox-cart, the crier's drum, made in code and heard near their places; the cathedral's bell (a CC0 recording Daniel chose); and the mixer's `?sfx=` (`docs/view/VISTA_PLAN.md` §E). On 2026-12-22: the fleet's music cue (a salute brings the next song forward), the dog's bark and the crier's voice (made with SJinn on Daniel's word) and the market's murmur (a public-domain recording). E is complete; a festivals' cue cannot be built, the simulation has none.
7. F, the human seat in 3D. F1 built 2026-12-22: the desk over the 3D view (`tools/seat_play.py --view 3d`, `/play3d`), the eye on the seat's own head, the seat's games starting in 1586. Walking: follow for now (`docs/view/VISTA_PLAN.md` question 17). The order cards in Spanish, by section (`tools/seat_cards.py`, 2026-12-22). A game played through to the end of Act I in the browser, 2026-12-22: F is done.
8. The seat's screen (`docs/view/SEAT_UI_PLAN.md`, ruling V21): the city always in view, a bar with four tabs (PERSONA, CASA, GREMIO, CABILDO) and their sub-tabs, each house and works on the map. S1, the dock, built 2026-12-22 on `/play3d` (`static/seat/dock.js`); it waits for Daniel's ten turns. S3, a place on the map for every works, built the same day (`static/seat/places.js`, `/api/spectate/places`): flags in each house's colour, a click that opens the right sheet, the small plan; since 2026-12-23, on the 1586 start a home or a lot is the door of a house that stands (farms keep an open field with a staked lot). S4 built 2026-12-23: the family, the dealings and the books' projection are laid out from data (`tools/seat_sheets.py`), so no sheet prints a line written for the brain. The rest of S2 and S5 built the same day: two works of one name told apart on the sheet and the map, keys (1 to 4, Enter, Esc), the first turns' hints, the room and the halls opened in a frame over the picture, both screen sizes checked. The host and its four modules moved into `c1600/server/` the same day, in a pull request of their own (`tools/seat_play.py` and `tools/seat_desk.py` still start them). Open: Daniel's own turns on the dock, and a first-time player's Act I.
9. The seat's screen, second part (`docs/view/SEAT_STORY_PLAN.md`, ruling V24 of 2026-12-23): a works' standing, settings in place of cards, follow-up, the plaza, history. Six stages, T1 to T6. T1 and T2 built 2026-12-23: each works' sheet shows its flow, its accounts and why it stood idle, and its price, hands and input are settings (a slider, steppers) that stay. T3 and T4 built the same day: after the seal the turn's report shows first (each order, carried out or refused, and why), each sheet carries a strip of the orders given there last turn, and every turn's orders are kept for the game and saved with the desk (CASA, "Órdenes dadas"); the bar's "Plaza" button opens the market sheet (every good's price, the usual price, the last turns, what was sold and by whom, what the town's people wanted and did not get), which takes the place of "Ventas y compras". T5 and T6 built the same day: small charts of the last turns on each works' sheet and on Resumen, from series the host keeps and saves; Dinero's table of debts; Las casas filtered and sorted; the plaza's price on the thin cards; switches for standing and voting; the rivals' plans hidden and "vuelta" and "pesos" on the seat's page; a sub-tab with no order to give is not shown. The plan's six stages are built; what is left is in its last section. After Daniel's first play (ruling V25, the same day): a works' sheet says what holds it back and what an open repair waits for, letters and offers read in Spanish, and PERSONA has one page for each house, Relaciones, in place of Tratos and Las casas; four things found in play wait on core (the plan, "For core"). On 2026-12-24 (ruling V26) letters, gifts and loans went to one place, a house's page of Relaciones, which also says how that house looks at the seat's; Favores y honra and the Cartas sheet are gone, Abastos y obras is under CABILDO, and a works' sheet counts the tools the house holds. The same day (ruling V27) the seat's words got a standard, `docs/view/SEAT_WORDS.md`, and one pass over the dock, the cards and the sheets; the crew's screen editor (`c16-ux`, ruling C21) reviews a screen against it.

The gates (§8): an approved parent; `tools/voxel/voxel.py check` passes; fixed pictures render with no page errors on both maps; frame time read on the graphics chip, not worse by more than a tenth on the widest view unless Daniel accepts; studio QA's note filed; Daniel watches and listens from a live link; a dated folder in `docs/shots/vista3d/`; an hour or more for sound and long runs, or the note says it was not run.

## Read for a task

| If you work on | Read |
|---|---|
| Sprites, sheets, the image service, the art flow | `studio/README.md`: "Hard rules", "Gates", "The flow for one sheet", "Two passes for every object", "Known behaviour of the model" |
| The plan map, the wall, the plaza | `studio/README.md`: "The real-plan map build: stages and gates (2026-12-02)" and the log after it |
| The 1586 layer | `docs/view/MAP_1586.md`, `docs/view/ART_ACT1_ASHES.md`, `docs/archive/HANDOFF_2026-12-04_ashes_and_construction.md` |
| The 3D view | `docs/view/VISTA_PLAN.md`; then `docs/view/VISTA_3D_PLAN.md` §12 and §13; the traps in `docs/archive/HANDOFF_2026-12-17_vista_3d.md` §6 |
| Block shapes, frame rate, the crowd | `studio/guides/GUIDE_block_shapes_that_read.md`, `studio/guides/GUIDE_fast_city_and_crowd.md` (drafts) |
| An effect of the isometric view | `docs/view/FX_PLAN.md` |
| The replay or the fixture | `c1600/server/replay.py`, `docs/project/PARTITION_PLAN.md` phase 2, `tests/README.md` |
| The run record | `c1600/server/CLAUDE.md`, "The run record"; `c1600/server/run_record.py` |
| Daniel's rulings on the view | `docs/project/DECISIONS.md` (V1 to V19), `docs/view/VISTA_PLAN.md` §2 |
| Where a new file goes | `docs/project/STRUCTURE.md` |

## Instruments

- `python -m pytest tests/view` runs the view's suite; `python tools/ci_areas.py` says which suites a change needs.
- The fixture `tests/view/fixtures/view_1586_s1700.jsonl.gz` is read by `tests/view/test_replay.py`. `tests/whole/test_view_drift.py` fails when the live answers change shape: then run `python tools/record_view.py` and commit the fixture.
- `python tools/art/art.py status` shows the sheets; its gates are in `studio/README.md`.
- `python tools/voxel/voxel.py check` (also run by `tests/view/test_voxel_kit.py`) and `sheet`, the contact sheet.
- `tools/qa/shots3d.py` (fixed 3D pictures), `tools/qa/fps3d.mjs` (frame time, Node 22), `tools/qa/seat_dock.mjs` (plays the seat's screen by clicking and checks the places on the map, Node 22), `tools/qa/shots.py` and `tools/qa/soak.py` (isometric, Playwright), `tools/qa/census.py` (the map by square) (`tools/README.md`).
- The studio's reviewer, `studio/crew/qc.md`: a fresh reviewer; its notes are filed in `docs/archive/reviews/2026-12/`. Code goes to `c16-qa`.
- Screenshots: `docs/shots/` is git-ignored here. The files are in the sibling private repository `../Cartagena1600-records/`, at the same path (`docs/README.md`).
