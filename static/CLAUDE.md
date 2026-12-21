# static: rules for a coding session

**Read `studio/README.md` first for any visual work.** It is the source of truth: the parts, the hard rules, the gates `tools/art/art.py` enforces, how to see the game, and what the image model is known to do. The city's look is data in `studio/world.json`; the art's look is data in `tools/art/style.json`. Where the views stand: `docs/view/STATE.md`. Moved here from the root `CLAUDE.md` on 2026-12-21.

## The pages
- `game.html`, `game.css`, `game.js`: the game page, served at `/` (moved out of `play_server.py` on 2026-12-21). Plain HTML and JavaScript, single braces, served as they are, so a change shows on reload. What it needs from config (`FOB_PRICES`, `CHAIN_GROUPS`, `GOOD_NAMES`, `MARKUP`, `ALCABALA_DEFAULTS`, `BUILDING_CATALOGUE_JS`) `game.js` reads from `/api/game/page-values` before the game starts; it then builds the Gobernador's tariff and alcabala sliders where `game.html` has `<!--fill:tariff-rows-->` and `<!--fill:alcabala-rows-->`.
- `report.html`: not a page that is served but the run's report, which `c1600/server/export_html.py` fills and writes to `report.html` in the run's folder (moved out of `build_html` on 2026-12-21). Plain HTML and JavaScript, single braces. Each `@@name@@` gets the value of that name in `build_html`'s `values` table: keep the markers as they are, and prove a change with `tools/turn_fingerprint.py`, which hashes each world's report. Its styles and script are `report.css` and `report.js` (no markers), put into each report where `report.html` has `@@report_css@@` and `@@report_js@@`, so the report stays one file; the data the script reads is declared in `report.html`'s first `<script>`. A change to any of the three shows in the next report written, not in an open one. An element `report.js` asks for must be made by `report.html` or `export_html.py` (`tests/view/test_report_page.py`): a missing one stops the script and every chart after it.
- `spectate.html`: the full-screen stream view (walking sprites, speech bubbles, thought feed, price ticker). Plain HTML/JS/canvas, *not* an f-string: edit freely.
- `vista3d.html` and `vista3d/`: the city in blocks. It reads the same routes as `/spectate`.
- The view advances the simulation itself: do not also click "next turn" in the game page while streaming.
- Agents in the game page's own city canvas are still static dots; only `/spectate` animates them.

## Seeing a change without a simulation
`python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz` (add `--view vista3d`) plays twenty recorded turns: no world, no brain, no model. Pages, scripts, sprites, `studio/voxels.json` and `static/buildings.json` are read as they are now; the map's layout is the recorded one, so after a change to `studio/world.json` or to the placements use a live run, or record again with `python tools/record_view.py`.

## Streaming
Add `http://localhost:5000/spectate?speed=12` as an OBS browser source at 1920×1080. URL params: `speed` (seconds per turn), `auto=0` (start paused), `panel=0`, `crowd=N`. Keys: space, →, +/−.

## Art
- `characters.json` describes the sprite sheet (frame size, frames, directions, kinds). The client reads it, so art at any frame size drops in: replace `characters.png`, edit the JSON. Placeholder sheet: `tools/art/build_characters.py`; tileset (5×4 tiles, 16 px): `tools/art/build_tileset.py`.
- Kinds: hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador, vecino.
