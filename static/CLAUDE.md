# static: rules for a coding session

**Read `studio/README.md` first for any visual work.** It is the source of truth: the parts, the hard rules, the gates `tools/art/art.py` enforces, how to see the game, and what the image model is known to do. The city's look is data in `studio/world.json`; the art's look is data in `tools/art/style.json`. Where the views stand: `docs/view/STATE.md`. Moved here from the root `CLAUDE.md` on 2026-12-21.

## The pages
- `game.html`, `game.css`, `game.js`: the game page, served at `/` (moved out of `play_server.py` on 2026-12-21). Plain HTML and JavaScript, single braces, served as they are, so a change shows on reload. What it needs from config (`FOB_PRICES`, `CHAIN_GROUPS`, `GOOD_NAMES`, `MARKUP`, `ALCABALA_DEFAULTS`, `BUILDING_CATALOGUE_JS`) `game.js` reads from `/api/game/page-values` before the game starts; it then builds the Gobernador's tariff and alcabala sliders where `game.html` has `<!--fill:tariff-rows-->` and `<!--fill:alcabala-rows-->`.
- `spectate.html`: the full-screen stream view (walking sprites, speech bubbles, thought feed, price ticker). Plain HTML/JS/canvas, *not* an f-string: edit freely.
- `vista3d.html` and `vista3d/`: the city in blocks. It reads the same routes as `/spectate`.
- `seat/dock.js`: the seat's screen on `/play3d` (`tools/seat_play.py --view 3d`): a bar with four tabs and a panel under the city, which is never covered. Its plan and stages: `docs/view/SEAT_UI_PLAN.md`. `seat/places.js`, loaded before it, draws the houses' flags on the 3D map and the small plan; it reads the 3D page only through `window.Vista3D` (`kit`, `look`, `follow`, `eachFrame`), so keep those four calls when changing `vista3d/main.js`. The dock opens a works' room and the two halls in a frame (`/vista3d?room=...&embed=1`): keep `embed=1` (no bars, no link back, Esc handed to the frame's owner) when changing the room. `seat.js` is the older desk, kept as it is for the isometric `/play`. Check a change by playing it: `node tools/qa/seat_dock.mjs http://127.0.0.1:<port>`.
- The view advances the simulation itself: do not also click "next turn" in the game page while streaming.
- Agents in the game page's own city canvas are still static dots; only `/spectate` animates them.

## Seeing a change without a simulation
`python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz` (add `--view vista3d`) plays twenty recorded turns: no world, no brain, no model. Pages, scripts, sprites, `studio/voxels.json` and `static/buildings.json` are read as they are now; the map's layout is the recorded one, so after a change to `studio/world.json` or to the placements use a live run, or record again with `python tools/record_view.py`.

## Streaming
Add `http://localhost:5000/spectate?speed=12` as an OBS browser source at 1920×1080. URL params: `speed` (seconds per turn), `auto=0` (start paused), `panel=0`, `crowd=N`. Keys: space, →, +/−.

## Art
- `characters.json` describes the sprite sheet (frame size, frames, directions, kinds). The client reads it, so art at any frame size drops in: replace `characters.png`, edit the JSON. Placeholder sheet: `tools/art/build_characters.py`; tileset (5×4 tiles, 16 px): `tools/art/build_tileset.py`.
- Kinds: hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador, vecino.
