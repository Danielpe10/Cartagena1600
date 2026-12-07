# Workstream B — Art and the watchable city

**Status:** historical record since 2026-12-07 · **Created:** 2026-12-01 · **Log ends:** 2026-12-01 · **Today's state:** [WORKSTREAMS.md](WORKSTREAMS.md) §2.6; the rules for visual work are in `studio/README.md`

This was the brief the art work started from. It is kept because the decisions register cites its sections (O22, O23). Do not start from it: §2 describes the 16 px placeholder view, §4 and §5 were written for a top-down view before the isometric one was chosen, the branch `art-pipeline` was never created, characters are no longer drawn in code, and `docs/STREAMING.md` (§8) was never written. Of §5, items 1-3 and 7 are done, 4 mostly, 6 is open, 5 and 8 no longer apply. Of §8, sound is done; the title card, the portrait box and the OBS notes are open.

---

## 1. Goal

Make `/spectate` look like a place: a colonial Caribbean port that reads clearly at 1920×1080 on a stream, with characters you can tell apart and a city you can recognise as Cartagena.

Two halves, and the first needs no generated art:

1. **Renderer and map work** so the city stops looking like wallpaper.
2. **An art pipeline** that turns a locked style into game-ready files, repeatably.

## 2. Where things stand

| Piece | Today |
|---|---|
| Map | `c1600/map/city_map.py`: 80×48 tiles, 8 tile codes, 6 zones. Buildings are rectangles of the `BUILDING` code with no identity. |
| Tiles | `static/tileset.png`: 20 tiles of 16 px, drawn in code by `tools/art/build_tileset.py`. |
| Characters | `static/characters.png`: 8 kinds × 4 directions × 4 frames at 16 px, drawn in code by `tools/art/build_characters.py`. Layout described by `static/characters.json`. |
| Spectator view | `static/spectate.html` (plain HTML/JS canvas) + `c1600/server/spectate.py`. Internal resolution 2560×1536 (32 px per tile), scaled to fit. |
| Ships | Three boxes drawn in JS in a 7×10-tile patch of water. |
| Icons, portraits, UI art | None. |
| Sound | None. |

**The main visual problem** (see the first preview screenshot): every `BUILDING` tile draws the same 16 px house sprite, so a 5×4 block is twenty identical little houses. Farms are a flat striped texture. The harbour is a small square. Nothing is taller than one tile, so there is no depth.

**What already works:** 56 houses walk between home, market and dock according to what they did that turn; speech bubbles, thought feed, price ticker, day/night tint. The sprite sheet is read through a manifest, so art at any frame size drops in.

## 3. Scope

**In:** `static/`, `c1600/server/spectate.py`, `c1600/map/city_map.py`, `c1600/map/maps.py`, `tools/art/build_tileset.py`, `tools/art/build_characters.py`, new `tools/art/`, and the HTML/JS inside `c1600/server/play_server.py` only if the game UI should share the new art.

**Out:** simulation logic. `c1600/sim/engine.py`, `c1600/systems/market.py`, `c1600/systems/town.py`, `c1600/sim/config.py`, `c1600/houses/`, `c1600/buildings/`, `c1600/orders/agent_actions.py`, `c1600/brain/` belong to Workstream A.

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
| Source of art | **Decided:** SJinn (`nano-banana-pro`) sheets for buildings, terrain, props, icons and portraits; characters drawn in code for now | Already paid for; see §7. |

## 5. Phase 1 — Renderer and map (no purchased art)

Order matters; each step is visible on its own.

1. **Buildings as objects.** In `c1600/map/city_map.py`, turn each connected `BUILDING` rectangle into a record: `{id, kind, col, row, w, h, zone}`. Serve the list in `/api/spectate/map`. In `spectate.html`, draw one sprite per building, anchored at the bottom of its footprint and allowed to rise above it, sorted by row with the actors so people walk behind roofs.
2. **Building kinds.** At least: town house, artisan workshop, mill, bakery, warehouse (bodega), hacienda house, barn, hut, church, Governor's palace, customs house, market stalls, fort bastion, city gate. Assign by zone and by the house that lives there (`c1600/server/spectate.py` already assigns each house a home tile — move that to "home building").
3. **Landmarks.** Place the cathedral, the palace, the customs house and one fort by hand at the coordinates already named in `c1600/map/city_map.py` (`PALACE_COORD`, `PLAZA_COORD`, `MARKET_COORD`, `DOCK_START_COORD`).
4. **A real harbour.** The bay should take the west and south-west edge, with a quay, moored ships and a channel for ships to enter and leave. Ships that the simulation reports as sailing or returning (`fleets` in the payload) should be seen leaving and arriving.
5. **Terrain variety.** Auto-tiling for coast, street edges and field borders; 3–4 variants of street and field so repetition disappears; trees, wells, carts, crates, fences as scattered props.
6. **Signs of the economy.** Crates or sacks outside a house in proportion to its stock; smoke from working workshops; shuttered windows and a "se vende" sign on a bankrupt house; a queue at the market when bread is short.
7. **Camera.** A slow director: every 15–20 s ease towards whoever is speaking (zoom 1.0 → 1.6), then back. Keep the full-map shot as the default.
8. **Placeholder first.** Draw all of the above with code-generated placeholders (extend `tools/art/build_tileset.py` or add `build_buildings.py`) so the renderer is finished and testable before any art is bought.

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

## 7. Phase 2 — Pipeline (decided 2026-12-01: SJinn sheets, gated)

Daniel chose to generate through the **SJinn connector** he already pays for, using what the GVP studio learned (`<Projects>\\DGVP\\studio\\README.md`). No new account. PixelLab stays a fallback for characters only.

**Characters are drawn in code for now** (`tools/art/build_characters.py`). Do not spend credits on characters or animation until Daniel asks.

### Cost
The credit balance is **shared with the GVP show**. One image holds a whole sheet that code slices up, so the full set is about 10–15 images. Log every spend in the ledger, `art_raw/ledger.json` (kept out of git).

### The rules (each one cost GVP real credits to learn)
1. **Lock the look first.** `tools/art/style.json` holds the view, the style line and the "never draw" line. One approved style sheet is passed as image 1 with every request.
2. **Specs, not prompts.** Each sheet is an entry in `tools/art/assets.json` (id, grid, cell contents). `tools/art/compile.py` prints the exact request; submit it unchanged. To change a result, change the spec and re-compile.
3. **Gates.** Nothing is generated from an unapproved parent. Order: style sheet → Daniel approves → one sheet per category → Daniel approves each → variants.
4. **Derive, don't regenerate.** Variants are made locally: mirrors, recolours (roof and wall swaps), crops, downscales. A model is never asked for "the same but…".
5. **No generated animation.** Walk cycles, water, smoke and flags are made in code.
6. **No text from a model.** Signs, labels and UI text are drawn in code.
7. **Script checks before eyes.** `tools/art/pack.py` slices a sheet, removes the background, downsizes to the target grid, re-maps to the locked palette, and rejects cells that are empty, clipped at the edge or off-size. It writes one contact sheet per batch to `art_raw/_review/`; that is what Claude and Daniel look at.
8. **Reuse first.** Check `static/` and `art_raw/approved/` before generating.
9. **Keep everything.** Raw results go to `art_raw/<sheet>/<task>.png` (git-ignored) with task id and URL recorded in `assets.json`; rejected ones keep a one-line reason.

### Known behaviour of the model (from GVP)
- Naming a labelled object makes it draw extras: say what must not appear.
- Several reference images in one request get blended: one reference (the style sheet) per request.
- It is a general image model, not a pixel-grid generator: expect soft edges and off-grid pixels. `pack.py`'s downscale and palette step is what makes the result game-ready. If a category will not survive that step, say so rather than spending more.

### Sheets planned
| Sheet | Contents | Grid |
|---|---|---|
| style | one small scene; reference only, not sliced | — |
| buildings-town | town house ×2, workshop, mill, bakery, tavern, customs house, market stalls | 4×2 |
| buildings-civic | church, palace, fort bastion, city gate, wall straight, wall corner | 3×2 |
| buildings-country | hacienda house, barn, hut ×2, sugar mill, well | 3×2 |
| harbour | warehouse ×2, quay pieces, crane, galleon, sloop, fishing boat | 4×2 |
| terrain | street, plaza, sand, grass, 3 crop fields, water, dock planks | 3×3 |
| props | crates, barrels, sacks, cart, palm, ceiba, cannon, fence, lantern, stall | 4×4 |
| icons-1, icons-2 | goods from `resources.BASE_PRICES`, 20 per sheet | 5×4 |
| portraits | 12 character kinds, bust | 4×3 |

### Alternatives kept in reserve
| Option | Use it for | Catch |
|---|---|---|
| PixelLab | Characters with real 4-direction walk cycles, if code-drawn ones are not good enough | New account; about $0.01–0.08 per asset |
| Free packs (Kenney CC0, LPC with attribution) | Crowd filler, props, UI frames | Generic European medieval; LPC needs credits on stream |
| Commissioned pixel artist | Landmarks and the title card | Slowest and costliest |

### Rules for generated art
- No real people's likenesses, no copies of existing games' sprites or characters.
- Check SJinn's licence terms for commercial and streaming use before the stream goes public; keep `static/CREDITS.md`.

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
- `python tools/art/build_tileset.py && python tools/art/build_characters.py` (and any new builder) still produce a complete placeholder set, so the game runs from a clean clone with no purchased art.
- No console errors in the browser over a 30-minute run; frame rate target in §8 met.

## 10. Rules of engagement

- **Coordinate, don't collide.** This workstream owns the files in §3. Do not edit simulation modules; write the need under "Requests for A".
- `GAME_HTML` in `c1600/server/play_server.py` is an f-string where JS braces must be doubled. Put new front-end work in `static/` instead.
- Keep `c1600/server/spectate.py`'s payload backward-compatible: add fields, don't rename them.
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

- 2026-12-03 — **Wall works progress** in `turn_log` (stones laid, or share of the wall built), once the wall contracts of `GAME_CONCEPT.md` §6 exist, so the view can raise the wall as the city pays for it (`docs/ART_ACT1_ASHES.md` §4). Until then the view goes by year.

## 13. Log

- 2026-12-01 — Brief written. Spectator view v1 exists with code-drawn placeholders. No style decisions made yet.
- 2026-12-01 — Pipeline decided: SJinn sheets with GVP-style gates; characters in code. Style sheet v1 submitted (task `676e4dad-7be6-447f-8637-d369cf236922`), awaiting Daniel's approval. `compile.py`, `pack.py` and `assets.json` are not written yet.
- 2026-12-01 — **Isometric decided.** Style sheet v1 came out isometric and Daniel approved it and chose to keep it. The 80×48 square map stays; `/spectate` must draw it as diamonds (64×32 px tiles). §4 and §5 above were written for a top-down view: read them with that change. First buildings sheet: top row sliced cleanly into 4 sprites (`art_raw/_packed/buildings-town-a/`); bottom row had terrain from the style sheet bleeding in and was re-specified as `buildings-town-b` with an explicit no-terrain rule (`style.json` → `sheet_rule`). SJinn's file host is unreachable from Claude's shells: Daniel runs `python tools/art/art.py pull`, or pastes the image into chat.
- 2026-12-01 — **Isometric renderer v1 in `/spectate`.** Ground and city wall are drawn in code; `c1600/server/spectate.py` packs every BUILDING block of the map with published sprites (mirrored ones swap footprint) and puts stalls on the market ring; objects and people are depth-sorted; the camera eases in on the speaker (`cam=0` or key `c` turns that off). Known gaps: buildings are tall for a one-tile street grid, so many streets are hidden behind roofs; code-drawn characters do not match the art; farms have fields but no farm buildings; ships are still boxes; houses are not yet tied to the building their trading house owns. 10 sprites published, 8 sheets specified and unspent.
