# Workstream B — Art and the watchable city

**Status:** open · **Created:** 2026-12-01 · **Branch:** `art-pipeline` · **Runs in parallel with:** [Workstream A — Economy review](WORKSTREAM_ECONOMY_REVIEW.md)

This is a self-contained brief. A fresh session should be able to start from this file and `CLAUDE.md` alone.

---

## 1. Goal

Make `/spectate` look like a place: a colonial Caribbean port that reads clearly at 1920×1080 on a stream, with characters you can tell apart and a city you can recognise as Cartagena.

Two halves, and the first needs no generated art:

1. **Renderer and map work** so the city stops looking like wallpaper.
2. **An art pipeline** that turns a locked style into game-ready files, repeatably.

## 2. Where things stand

| Piece | Today |
|---|---|
| Map | `city_map.py`: 80×48 tiles, 8 tile codes, 6 zones. Buildings are rectangles of the `BUILDING` code with no identity. |
| Tiles | `static/tileset.png`: 20 tiles of 16 px, drawn in code by `build_tileset.py`. |
| Characters | `static/characters.png`: 8 kinds × 4 directions × 4 frames at 16 px, drawn in code by `build_characters.py`. Layout described by `static/characters.json`. |
| Spectator view | `static/spectate.html` (plain HTML/JS canvas) + `spectate.py`. Internal resolution 2560×1536 (32 px per tile), scaled to fit. |
| Ships | Three boxes drawn in JS in a 7×10-tile patch of water. |
| Icons, portraits, UI art | None. |
| Sound | None. |

**The main visual problem** (see the first preview screenshot): every `BUILDING` tile draws the same 16 px house sprite, so a 5×4 block is twenty identical little houses. Farms are a flat striped texture. The harbour is a small square. Nothing is taller than one tile, so there is no depth.

**What already works:** 56 houses walk between home, market and dock according to what they did that turn; speech bubbles, thought feed, price ticker, day/night tint. The sprite sheet is read through a manifest, so art at any frame size drops in.

## 3. Scope

**In:** `static/`, `spectate.py`, `city_map.py`, `maps.py`, `build_tileset.py`, `build_characters.py`, new `tools/art/`, and the HTML/JS inside `play_server.py` only if the game UI should share the new art.

**Out:** simulation logic. `engine.py`, `market.py`, `town.py`, `config.py`, `agents/`, `buildings/`, `agent_actions.py`, `cerebro/` belong to Workstream A.

**Contract with A:** this workstream reads the payload of `/api/spectate/state` and `/api/spectate/step`. A has agreed not to change the `turn_log` fields that payload is built from. If more data is needed (for example which building a house owns, or stock levels to show crates), write it under "Requests for A" below.

## 4. Decisions needed from Daniel before generating anything

These lock the style. Changing them later means regenerating everything.

| Decision | Recommendation | Why |
|---|---|---|
| Tile size | 32 px | Matches the view's internal 32 px per tile, so no scaling blur; 16 px is too small to read on stream. |
| Character frame | 48×48 px, drawn 1.5 tiles tall | Readable hats and clothes; cheapest PixelLab character tier is 48 or 64 px. |
| View | Top-down ¾ (RPG style), buildings show a front face and roof | Lets buildings be taller than their footprint and overlap what is behind them. |
| Palette | One fixed palette of ~32 colours, warm: ochre walls, terracotta roofs, turquoise sea, deep green | Every generated piece is re-mapped to it, which is what makes mixed sources look like one game. |
| Outline | 1 px dark outline on characters and objects, none on terrain | Separates actors from ground at stream bitrate. |
| Language of on-screen text | Spanish (current) | Matches the voice lines. Confirm if the stream audience is English-speaking. |
| Source of art | PixelLab API for characters and objects; hand clean-up in Aseprite or LibreSprite where needed | See §7 for cost and alternatives. |

## 5. Phase 1 — Renderer and map (no purchased art)

Order matters; each step is visible on its own.

1. **Buildings as objects.** In `city_map.py`, turn each connected `BUILDING` rectangle into a record: `{id, kind, col, row, w, h, zone}`. Serve the list in `/api/spectate/map`. In `spectate.html`, draw one sprite per building, anchored at the bottom of its footprint and allowed to rise above it, sorted by row with the actors so people walk behind roofs.
2. **Building kinds.** At least: town house, artisan workshop, mill, bakery, warehouse (bodega), hacienda house, barn, hut, church, Governor's palace, customs house, market stalls, fort bastion, city gate. Assign by zone and by the house that lives there (`spectate.py` already assigns each house a home tile — move that to "home building").
3. **Landmarks.** Place the cathedral, the palace, the customs house and one fort by hand at the coordinates already named in `city_map.py` (`PALACE_COORD`, `PLAZA_COORD`, `MARKET_COORD`, `DOCK_START_COORD`).
4. **A real harbour.** The bay should take the west and south-west edge, with a quay, moored ships and a channel for ships to enter and leave. Ships that the simulation reports as sailing or returning (`fleets` in the payload) should be seen leaving and arriving.
5. **Terrain variety.** Auto-tiling for coast, street edges and field borders; 3–4 variants of street and field so repetition disappears; trees, wells, carts, crates, fences as scattered props.
6. **Signs of the economy.** Crates or sacks outside a house in proportion to its stock; smoke from working workshops; shuttered windows and a "se vende" sign on a bankrupt house; a queue at the market when bread is short.
7. **Camera.** A slow director: every 15–20 s ease towards whoever is speaking (zoom 1.0 → 1.6), then back. Keep the full-map shot as the default.
8. **Placeholder first.** Draw all of the above with code-generated placeholders (extend `build_tileset.py` or add `build_buildings.py`) so the renderer is finished and testable before any art is bought.

**Manifests** — one JSON per sheet, read by the client, so swapping art never needs a code change:

- `static/characters.json` (exists): `frame_w, frame_h, frames, directions, kinds`
- `static/buildings.json` (new): per kind `{image, w_tiles, h_tiles, sprite_w, sprite_h, anchor_x, anchor_y, variants}`
- `static/tiles.json` (new): tile code → sprite(s), auto-tile rules, variants
- `static/props.json`, `static/icons.json`, `static/portraits.json` (new)

## 6. Phase 2 — Asset list

| Set | Count | Spec |
|---|---|---|
| Characters | 8 kinds: hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador, vecino. Add soldado, estibador, fraile, mujer del mercado for the crowd → 12 | 48 px, 4 directions; walk (4–6 frames), idle (2–4), one work action (4) |
| Buildings | ~20 kinds, 2 variants of the common ones | 32 px grid, footprints 2×2 to 6×4 tiles, ¾ view |
| Terrain | water (animated, 4 frames), sand, street, plaza, field (3 crops), grass, dock planks, wall | 32 px, with transitions |
| Ships | galleon, sloop, fishing boat | 8 directions, sails up and furled |
| Props | ~25: crates, barrels, sacks, cart, well, palm, ceiba tree, market stall, cannon, cross, fence, lantern | 32 px grid |
| Goods icons | ~40, one per good in `resources.BASE_PRICES` | 32 px, for the ticker and trade list |
| Portraits | 12, one per character kind, 3 moods each if budget allows | 96–128 px, for the thought cards |
| UI | panel frame, card frame, speech bubble, mood marks, title plate | 9-slice where it stretches |

## 7. Phase 2 — Pipeline

### PixelLab (recommended)

Needs an account and an API key, which Daniel creates. Put the key in `.env` as `PIXELLAB_API_KEY` (the file is git-ignored). Their API reference written for coding assistants is at `https://api.pixellab.ai/v2/llms.txt` — read it before writing any call; do not rely on the endpoint names below without checking.

Prices seen on `pixellab.ai/pixellab-api` on 2026-12-01 (the page calls them estimates that vary with GPU time):

| Asset | Endpoint seen | Count | Est. cost |
|---|---|---|---|
| Characters, 4 directions, 64 px | `create-character-with-4-directions` ~$0.012 | 12 | $0.15 |
| Animations, 4 frames, per direction | `animate-character` v3 ~$0.013 | 12 × 3 × 4 | $1.86 |
| Terrain tilesets, 32 px | `create-tileset` ~$0.010 | 8 | $0.08 |
| Buildings | 1-direction object ~$0.08 | 30 | $2.40 |
| Ships, 8 directions | 8-direction object ~$0.08 | 3 | $0.24 |
| Props | `map-objects` ~$0.010 | 25 | $0.25 |
| Goods icons, 64 px | image ~$0.007 | 40 | $0.29 |
| Portraits | pro image ~$0.08 | 36 | $2.88 |
| **One pass** | | | **≈ $8** |

Expect four or five attempts per asset before one is right: **budget $30–40**. Check whether API use needs a subscription tier on top; the API page did not list plan prices.

Build `tools/art/generate.py`:

- Reads `tools/art/assets.yaml` — one entry per asset: id, kind, size, prompt, reference image, endpoint.
- One **style reference** image per category (one character, one building, one tile), approved by Daniel first, passed with every call.
- Writes raw results to `art_raw/<id>/<n>.png` (git-ignored) and never overwrites; picking is a separate step.
- `tools/art/pack.py` takes the picked files, re-maps them to the locked palette, checks size and transparency, builds the sheets and writes the manifests into `static/`.
- Prints the spend per run and stops at a `--budget` limit.

### Alternatives

| Option | Use it for | Catch |
|---|---|---|
| Retro Diffusion (API, or $65 Aseprite extension that runs locally) | Tiles and items; a second opinion on style | Another account; animation is API-only |
| Grok / other general image models | Concept art, key art, stream overlays, portraits to be redrawn | Not true pixel grid; needs downscaling and clean-up |
| Free packs (Kenney CC0, LPC with attribution) | Crowd filler, props, UI frames | Generic European medieval; LPC licences need credits on stream |
| Commissioned pixel artist | Landmarks and the title card, where identity matters most | Slow and the costliest per piece |
| Code-drawn (`build_*.py`) | Placeholders, water animation, simple props | Low ceiling |

### Rules for generated art

- No real people's likenesses, no copies of existing games' sprites or characters.
- Keep prompts and seeds in `assets.yaml` so any piece can be regenerated.
- Check the licence terms of whichever service is used before the stream goes public, and keep a `static/CREDITS.md`.

## 8. Phase 3 — Stream polish

- Title card and "starting soon" / "intermission" screens that the view can show on a key press.
- A corner box for the speaking character's portrait and name.
- Ambient sound: harbour, market murmur, church bell on turn change. Music is a separate licensing question — raise it with Daniel before adding any.
- OBS scene notes in `docs/STREAMING.md`: browser source URL, size, audio routing, recommended `speed`.
- Performance: hold 60 fps at 1920×1080 with 56 houses and a crowd of 60 on a mid-range machine while OBS is encoding. Measure before and after Phase 1.

## 9. Acceptance

- At 1920×1080, a first-time viewer can point to the harbour, the market, the palace and the farms within five seconds.
- No building footprint is drawn as a repeated tile.
- Each of the 8 house kinds is recognisable by silhouette at normal zoom.
- A bankrupt house, a working workshop and a house with a full yard look different.
- All art loads through manifests; replacing a PNG and its JSON changes the look with no code edit.
- `python build_tileset.py && python build_characters.py` (and any new builder) still produce a complete placeholder set, so the game runs from a clean clone with no purchased art.
- No console errors in the browser over a 30-minute run; frame rate target in §8 met.

## 10. Rules of engagement

- **Coordinate, don't collide.** This workstream owns the files in §3. Do not edit simulation modules; write the need under "Requests for A".
- `GAME_HTML` in `play_server.py` is an f-string where JS braces must be doubled. Put new front-end work in `static/` instead.
- Keep `spectate.py`'s payload backward-compatible: add fields, don't rename them.
- Test in a real browser at 1920×1080 after each step and keep a screenshot in `docs/shots/` so progress is visible.
- Paying for anything, creating accounts and accepting a service's terms are Daniel's to do.

## 11. How to start

```bash
git checkout -b art-pipeline
pip install flask flask-cors pillow
python play_server.py --spectate          # see the current state
```

Then §5 step 1 (buildings as objects) with placeholders.

## 12. Requests for Workstream A

_(empty — add here when B needs data the simulation does not expose)_

## 13. Log

- 2026-12-01 — Brief written. Spectator view v1 exists with code-drawn placeholders. No style decisions made yet.
