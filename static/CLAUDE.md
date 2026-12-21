# static: rules for a coding session

**Read `studio/README.md` first for any visual work.** It is the source of truth: the parts, the hard rules, the gates `tools/art/art.py` enforces, how to see the game, and what the image model is known to do. The city's look is data in `studio/world.json`; the art's look is data in `tools/art/style.json`. Where the views stand: `docs/view/STATE.md`. Moved here from the root `CLAUDE.md` on 2026-12-21.

## The pages
- `game.html`: the game page, served at `/` (moved out of `play_server.py` on 2026-12-21). Plain HTML and JavaScript, single braces. `@@NAME@@` markers are filled at import with values from config (`_GAME_PAGE_VALUES` in `c1600/server/play_server.py`): keep them as they are. A change to `game.html` shows after the server restarts.
- `game.css` and `game.js`: the game page's styles and script, split out of `game.html` on 2026-12-21 (served as they are, so a change shows on reload). `game.js` reads the values the server fills in (`FOB_PRICES`, `CHAIN_GROUPS`, `GOOD_NAMES`, `MARKUP`, `ALCABALA_DEFAULTS`, `BUILDING_CATALOGUE_JS`) from `game.html`'s first `<script>`; it has no markers of its own.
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
