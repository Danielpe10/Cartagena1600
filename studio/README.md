# Cartagena studio

How the watchable city gets made: the art, the map picture and the spectator view. Same pattern as the GVP studio (`<Projects>\DGVP\studio`): **a record in git, files on this computer, one tool, gates in code.**

This file is the source of truth for the studio. Read it at the start of every session. When something is learned that changes how the studio works, write it here in the same session.

**Screenshots are records (since 2026-12-21).** Every path under `docs/shots/` named below is in the sibling repository `../Cartagena1600-records/`, at that same path, not in this one. Write a new shot to `docs/shots/` as before (git ignores it here), then copy it there and push.

Simulation and economy work is a different desk: see `docs/core/WORKSTREAM_ECONOMY_REVIEW.md`.

## The parts

| Part | Where | In git |
|---|---|---|
| The look (view, style line, "never draw" line, palette targets) | `tools/art/style.json` | yes |
| The spend ledger (credits, balance) | `art_raw/ledger.json` | no (V10) |
| Sheet specs (what each generated image must contain) and their results | `tools/art/assets.json` | yes |
| Palette derived from the approved style sheet | `tools/art/palette.json` | yes |
| The tool | `tools/art/art.py` | yes |
| The city as a picture (scale, yards, which sprite goes in which zone, which house lives where) | `studio/world.json` | yes |
| Raw generated images, sliced sprites, contact sheets | `art_raw/` | no (git-ignored) |
| Game-ready sprites and their manifest | `static/buildings/`, `static/buildings.json` | yes |
| Characters | Drawn sheets since 2026-12-01 (ruling V1): `static/characters/`, listed in `static/buildings.json`. The first, code-drawn sheet is still made by `tools/art/build_characters.py` → `static/characters.png` + `.json` | yes |
| The views | `static/spectate.html` (isometric) and `static/vista3d.html` + `static/vista3d/` (the city in blocks, the only view to come: ruling V19), both served by `c1600/server/spectate.py` | yes |

## Who does what

- **Daniel** approves the style sheet and every generated sheet, decides anything that changes how the game looks or plays, runs the server on his laptop, and pays for nothing new without saying so.
- **Claude** writes specs, submits SJinn tasks, records results, slices and publishes, writes the renderer, tests in a headless browser, commits.
- **Code** enforces the order below.

## Hard rules

- **SJinn only** for generation by Claude (connector, signed in as Daniel). Credits are shared with the GVP show: log every spend in the ledger, `art_raw/ledger.json`, which is kept out of git (`art.py record` writes it; `art.py status` sums it). Spend figures are not written in published files.
- **Polish pass (decided 2026-12-01).** SJinn sets each design; Daniel may then redraw an approved object at high resolution in Grok. One object per image, flat pink or magenta backdrop, no shadow, same angle, file named `<id>.jpg` in `art_raw/polish/`. `art.py polish` cuts it into a double-resolution sprite that replaces the plain one on `publish`. Polish a whole set or none: mixed detail levels look like two games.
- **Nothing is generated from an unapproved parent.** `art.py emit` refuses; never work around it.
- **Requests are compiled, never hand-written.** To change a result, change `style.json` or the sheet's spec in `assets.json` and re-emit. Submit exactly what `emit` prints.
- **One reference image per request**: the clean format reference (`style.json` → `reference`: our own approved sprites on pure magenta). The style sheet is a scene on a terrain slab and must not be sent with sheet requests: the model copies the slab and its backdrop.
- **No batches on an unproven recipe.** A layout (grid, aspect ratio, reference image) is proven when one sheet made with it has been approved. Until then, one test sheet at a time. `art.py emit` enforces this.
- **Never list what must not appear.** Naming a thing makes this model draw it. Say what the picture is, and stop.
- **Four objects per sheet, 2×2 at 4:3.** It is the only layout that has passed. Try another layout as a single test sheet, never as a batch.
- **Derive, don't regenerate.** Mirrors, recolours, crops and downscales are made in code.
- **No generated animation, no text from a model.** Walk cycles, water, smoke, signs, labels and UI text are code.
- **The simulation's map is never edited for looks.** `c1600/map/city_map.py` stays 80×48; the picture is widened through `studio/world.json`.
- **Verify every hand-off.** After committing a changed file to the laptop, check there that the change arrived (`grep` for a new line). A file written and committed within seconds can arrive as its older version.
- **The spectator view only reads the simulation.** It must not change game state except by asking for the next turn.
- **No real people's likenesses, no copies of other games' art.** Check SJinn's terms for streaming use before going public.
- Characters were **code-drawn until Daniel said otherwise**; he approved character sheets from 2026-12-01 on, so characters are sheets too, through the same gates (ruling V1).

## Gates (enforced by `art.py`)

1. **Style sheet** approved → recorded in `style.json` (`approved` date). Done 2026-12-01.
2. **Sheet** generated → `record` → pulled or pasted → `pack` (script checks: object count, nothing cut off, **the frame of the picture is flat magenta**) → Claude looks at the raw image and the contact sheet → **Daniel approves** → `approve`. A bad sheet is thrown away with `reject <sheet> --why "..."`; the reason stays in `assets.json`.
3. **Publish** copies only approved sheets into `static/`.

Recording a new result for a sheet clears its approval and moves the old result to `rejected` with a reason.

## The flow for one sheet

```
python tools/art/art.py status
python tools/art/art.py emit <sheet>          # Claude submits this unchanged through SJinn
python tools/art/art.py record <sheet> <task> <url>
python tools/art/art.py sync                  # Daniel, on Windows: sends queued uploads, downloads results; or paste the image into chat
python tools/art/art.py pack <sheet>          # sprites -> art_raw/_packed/, contact sheet -> art_raw/_review/
python tools/art/art.py approve <sheet>       # only after Daniel says yes
python tools/art/art.py polish                # optional: Daniel's Grok redraws in art_raw/polish/ -> double-resolution sprites
python tools/art/art.py publish               # -> static/buildings/ + static/buildings.json
```

Claude's shells cannot reach SJinn's file host. The image reaches Claude either through `pull` on Daniel's laptop or, quicker, by Daniel pasting it into the chat.

After submitting a task the SJinn connector asks for no more tool calls in that turn, so the result is **recorded at the start of the next turn**. Do not tell Daniel to pull before it is recorded.

## Two passes for every object (decided 2026-12-01)

1. **Design (SJinn, Claude).** A sheet of four to sixteen objects sets what each thing is and keeps the set consistent. Daniel approves the sheet.
2. **Polish (Grok, Daniel).** Claude slices the sheet and hands Daniel a zip of the plain sprites, one PNG per object, named by id. Daniel redraws each in Grok and returns a zip of `<id>.jpg`. Claude runs `polish` and `publish`.

This applies to buildings, ships, props and people alike. Until an object is polished the plain sprite is used, so the game never waits on Grok.

**Prompt for Grok** (paste with each sprite; keep it the same for every object so the set matches):

> Redraw this exact object as high-resolution pixel art in the same isometric view. Keep its design, colours, proportions and angle exactly. Add finer detail to roof tiles, stone, wood, windows and doors. One object only, centred, filling most of the frame. Flat solid magenta background (#FF00FF) to every edge. No shadow on the background, no ground, no text, no border.

## Seeing the game

```
cd <Projects>\Cartagena_1600
python play_server.py --spectate
```

To work on the view without running the simulation, play a recorded run: `python play_server.py --replay tests/view/fixtures/view_1586_s1700.jsonl.gz` (twenty turns of the 1586 start), or `--replay logs/runs/<folder>` for any run the spectator view has shown; add `--view vista3d` for the city in blocks. It starts at once, plays the same every time and needs no model. The pages, scripts, sprites, `studio/voxels.json` and `static/buildings.json` are read as they are now; the map's layout is the recorded one, so after a change to `studio/world.json` or to the placements, use a live run (or record again: `python tools/record_view.py`). How it works: `c1600/server/replay.py`.

Python changes (`c1600/server/spectate.py`, `studio/world.json`) need the server **stopped (Ctrl+C) and started again**. The page itself is never cached. If the view looks old, the server is old.

Mouse: drag to move, wheel to zoom. Keys: space pause · → next turn · +/− speed · `c` camera follows speakers · `f` whole city · `0` back to the plaza. URL: `?speed=12&cam=0&panel=0&crowd=90`.

## Known behaviour of the model (nano-banana-pro)

- It ignored "top-down" and drew the style sheet **isometric**. Daniel kept it; the game is isometric now.
- It **copies the terrain slab** of the style sheet under objects unless told not to (`style.json` → `sheet_rule`).
- Eight objects on one 16:9 sheet crowded the bottom row; **four to six per sheet** came out clean.
- A "row of three stalls" comes back as three objects: list them as three cells.
- Results are JPEG: soft edges and a pink fringe on the magenta. `pack` shaves two pixels and re-maps to the palette.
- Shadows on the magenta come back purple; the key removes them.
- The style sheet has no strong red, yellow or blue: `style.json` → `targets.accents` adds them to the palette.
- From GVP: naming a labelled object draws extras; several reference images get blended.

**Grok (polish):** given a sliced sprite and asked for a tight magenta backdrop it returns 1408×1408 with a hot-pink backdrop that differs per image (`polish` keys on each image's own border colour). Asked without that, it uses beige and may paint a shadow in: reject those. It keeps the design but can change proportions slightly; footprints are kept from the plain sprite.

## Known gaps (2026-12-01)

*A record of 2026-12-01; several are closed since (the characters are drawn sheets, V1). Where the views stand today: `docs/view/STATE.md`.*

- 10 sprites cover 160+ plots: heavy repetition. Eight sheets are specified and unspent.
- Houses are not tied to the building their trading house owns (`world.json` → `house_buildings` is written but not wired).
- Farms are fields only; ships are boxes; the city wall, ground and water are code-drawn.
- Characters are flat code sprites and do not match the art.
- Buildings inside one block still overlap each other.

## Log

- 2026-12-01 — Studio set up. Style sheet approved (isometric). `buildings-town-a` and `-b` approved and published: 10 sprites. Isometric renderer v1, then widened 2× with yards and a movable camera.
- 2026-12-01 — Grok polish pass adopted: all 10 sprites replaced by double-resolution redraws (no credits). Manifest sprites now carry `scale`.
- 2026-12-01 — **A costly mistake.** Nine design sheets were submitted at once and Daniel rejected all of them: mixed backgrounds. Causes, all Claude's: (1) the terrain bleed seen on the first sheet was patched with a longer prompt instead of removing its source, the style sheet used as reference; (2) that patch listed everything not to draw, which this model treats as a shopping list, a lesson already written down from GVP; (3) the one clean result was 4 objects at 4:3, and the batch used 6 to 16 objects at 16:9, a layout that had only ever failed; (4) nine were sent before one had been looked at. Fixes are now rules above and gates in `art.py`: clean reference image, short sheet rule, 2×2 at 4:3, one test sheet until a layout is proven, automatic backdrop check, `reject`. All specs were re-cut into 18 sheets of four.
- 2026-12-01 — **Recipe proven.** Test sheet `buildings-country-1` (clean reference, short prompt, 2×2 at 4:3) came back on flat magenta with four separate buildings, as detailed as the Grok redraws; Daniel approved. `pack` now cuts the double-resolution sprite straight from such sheets, so the Grok pass is optional for them. 14 sprites published. Twelve more sheets submitted and recorded (ten object sheets, plus `props-1` and `characters-front-1` as first tests of those subjects).
- 2026-12-01 — Eleven more sheets approved and published: **58 sprites**. City laid out from `studio/world.json`: landmarks first (cathedral, palace, customs house, mint), zone pools, one farm building per field, props in the yards, ships at moorings. `characters-front-1` came back with **seven figures instead of four** (clean otherwise): held for Daniel's verdict. Grok pass dropped for sheets made with the clean reference. **Bug found:** `c1600/server/spectate.py` on the laptop had silently stayed at its pre-widening version, because a file copied to the hand-off folder and committed within the same few seconds can be read stale. Rule: wait, then verify on the laptop with `grep` after every commit of a changed file.

### 2026-12-01 (later) — lots, people, four more sheets
- **Daniel: "buildings look all crumbled together".** Cause: blocks were packed wall to wall with no space between
  sprites, and half the buildings were mirrored (light from the wrong side). Now `c1600/server/spectate.py` builds each block in
  straight rows along its streets: a gap between neighbours, an alley between rows, fronts lined up on the street,
  low sprites preferred in the front row, **no mirroring**. Landmarks stand alone and centred on their own block; the
  customs house goes to the port. All of it is data under `lots`, `landmarks`, `yard` in `studio/world.json`.
  Rule: a building is never mirrored; a block is never packed solid.
- Blocks are drawn as packed earth with a kerb so streets read as streets. The inner wall ring is a walkable street.
- `characters-front-1` approved with the seven figures it returned (asked for four). People are sized by height
  (`px_h` in the spec), published with the other sprites (kind `people`) and worn by actors through `people` in
  `world.json`. One drawing per person: mirrored when heading right, the walk is a hop in code. No back view yet.
- Sent: `props-2`, `props-3`, `props-4`, `characters-front-2`. `characters-front-3` waits until
  front-2 has been seen: character sheets have returned the wrong count once, so they go one at a time.
- Device note: `/tmp` on the device VM holds other sessions' files; write scratch scripts under `$HOME` with a
  project-specific name.

### 2026-12-01 (later still) — street fronts, the wall, the harbour
- **Rows behind rows are gone.** A two-row block always hid its back row (a building hides about three tiles behind
  it at this camera angle; an alley cannot fix that). Blocks are now built only along the two streets that face the
  camera, one row each; the far side is a yard. Rule: nothing is placed where another building will stand in front of it.
- **The wall is art.** `wall` in `world.json`: `muralla` sections on every run of WALL on the map's outer edge,
  `baluarte` on the four corners, `puerta` in the south opening. Side walls use the section mirrored, the one
  allowed exception to the no-mirror rule. Remove the `wall` entry to get the code-drawn wall back.
- **The harbour is furnished.** `fixtures` in `world.json` (simulation coordinates, like `ships`): piers, cranes,
  the shipyard, cargo. Six ships moored.
- Known: the south gate opens onto the sea, because the simulation's map ends there.

### 2026-12-01 (evening) — yards planted, sixteen more sprites
- `props-2/3/4` and `characters-front-2` approved (all four came back with the right count and a clean backdrop).
  81 sprites published. Trees and wells fill the yards; fountain, cross and lanterns on the plaza; cannon, anchor,
  bales on the quay; haystacks in the fields. The governor, monopolist, smuggler and townsman wear their own art.
- `pack` now joins the nearest blobs when a sheet returns more pieces than cells (the cannon and its shot).
- Objects that are not a tile wide carry `px_w` or `px_h` in the spec (palm, cross, lantern).
- `characters-front-3` generated and recorded, not yet seen.

### 2026-12-01 (night) — the Plaza Mayor set out by hand
- Daniel: make the central plaza historic (church, government building, a monument). `plaza_mayor` in `world.json`
  now places it by hand: governor's house, cathedral (drawn 1.4x so it dominates), mint and a great house on the
  north side; great houses and notaries on the west; stone cross at the centre, fountain, trees. The two near
  sides stay open so the camera sees in. They stand on the wide streets round the square; the map is untouched.
- There is no statue sprite; the cross stands in. A fixture may carry `scale`.
- `characters-front-3` approved: 85 sprites, 15 people.

## QA reviewer (added 2026-12-01)
An independent reviewer checks the picture before Daniel is asked to look. It is a **fresh agent that has not seen
the work being made**; it is given only `studio/crew/qc.md` (the checklist) and the standard screenshots from
`python tools/qa/shots.py <server url> <out dir>` (nine fixed views, so runs can be compared). It answers every
checklist item PASS / FAIL / CANNOT TELL with file and place, and ends with a verdict. **It reports and never fixes.**
The director (Claude) fixes the FAILs, reruns the shots, and tells Daniel what failed and what was left.
Run it after any change to placement, ground, wall, harbour, plaza or people, and before a stream.
A new rule in this README gets a matching line in `qc.md` in the same session.

### 2026-12-01 — roads
- Daniel: farm roads should be dirt, and the brown strips in town should be clean tiles. A street tile that touches
  a field is now drawn as a dirt road; the two trade streets to the port (DOCK tiles) are flagstones, not planks.

### 2026-12-01 — first QA review (verdict: SHIP WITH FIXES)
Failed: A1 neighbours cutting into each other, B4/C1 gap in the west wall, C3 cargo piled on a crane, D3 lanterns on
stalls, E3 one person drawn over a roof, E4 bubble squeezed at the screen edge.
- Fixed: `lots.gap` 1 -> 2; yard trees keep a tile clear of walls; mint and great house moved off the cathedral;
  the wall gap is now the harbour mouth (`sea` in `world.json` shows those tiles as water, so the bay opens to the
  sea); cargo spread out; lanterns moved inside the square; no stall next to a hand-placed building; bubble keeps
  its width at the edge; open sea and bay nearer in colour.
- Not fixed: E3 (cause not found; one case in nine views). A4 (yellow balcony house may be lit from the other side:
  it is the sprite, not mirroring). The fixes were checked by the director on three views, not re-reviewed.
- Open observations, all real: gate opens on the sea; city is a slab with no land outside; quay and barrio are
  sparse and repetitive; hut cooking fires read as traffic cones; offline lines repeat; ticker mixes English and
  Spanish and shows raw ids ("12.0×bread"); "cerebro: offline" visible; money numbers collide; a bubble whose
  speaker is off screen pins to the corner with no tail.

### 2026-12-01 — after the first review
- **People behind or on top of buildings: fixed at the cause.** Everything was sorted back-to-front by one number
  per object, which cannot be right for a building several tiles wide: someone standing in front of its far end
  was drawn before it. Each person is now placed against every object they touch on screen (in front if their
  feet are past its footprint on either near side, behind otherwise). Rule: never fix a draw-order bug by nudging
  a depth number.
- Trade streets drawn like every other street (Daniel: the squared tiles did not match the town).
- Viewer text: ticker events in Spanish from `events` in `world.json`, raw ids and "12.0×" cleaned; the brain's
  status only with `?debug=1`; money numbers stack instead of colliding; a bubble whose speaker is out of view is
  a caption at the foot of the picture; offline lines avoid what anyone in town said lately, with more of them.
- Barrio built tighter (`lots.zone_gap`) with a fourth hut kind; warehouses, cargo and lanterns on the quay.
- `qc.md` gained section G (text on screen).

### 2026-12-01 — second QA review (verdict: SHIP WITH FIXES)
E3 (people against buildings) PASSED on about 150 figures; four cases too small to settle. Failed: A1 on the plaza
(governor's house into the cathedral; three houses chained on the west side), A2 (wells hidden behind buildings),
D3 (trees, lanterns and stalls stacked on the plaza), E1 (people 1.3-2x door height), G1 ("PoE").
- Fixed: plaza buildings spread out, apothecary removed; yard things are never placed where a building stands in
  front of them; plaza lanterns removed, trees moved in from the corners, no stall within two tiles of a
  hand-placed building; people drawn at 1.05 (door height); "pesos" everywhere a viewer reads; a speaker at the
  foot of the screen gets the caption at the top; a speaker with nothing fresh says what was said longest ago.
- Not re-reviewed after these fixes (director checked plaza and close-up).
- Open, from the reviewer: governor's house looks like any merchant house; wall is person-height; mills stand on
  dry blocks; a mine among flat fields; the yellow half-timbered house reads northern European; basin and open sea
  meet in a hard seam; barrio looks stamped; badges over heads unexplained; many goods show the same % change;
  import lines read like log entries.

### 2026-12-01 — "too well organised"
- Daniel: the town now looks too regular; wants it more real without going back to clutter.
- `lots.irregular` (0-1) added, **off by default**, previewed at 0.8: shared walls near the plaza, varied gaps,
  setbacks, uncentred rows, thin blocks at the edge. Still one row per camera-facing street, so nothing is hidden.
- Sheets `civic-2` (governor's palace, tall wall, gate, bastion) and `housing-2` (inn, balcony house, two bohíos)
  generated and recorded, not yet seen.

### 2026-12-01 (night) — civic-2 and housing-2 in
- Both sheets approved (clean, four each). 93 sprites. Wall, gate and bastions use the tall versions (`wall` in
  `world.json`); `muralla_alta` is specified five tiles long so it stands about four people tall. The new
  governor's palace is on the plaza; the old arcaded house is the cabildo on the west side. `meson`,
  `casa_balcon`, `bohio`, `bohio_largo` replace `posada`, `casa_esquina`, `choza_monte`, `choza_larga` in the pools.
- A stretch of wall shorter than one section still gets a section (the gate had gaps beside it).
- Known: the palace flies the later red-and-yellow flag (spec error); a period flag needs a redraw.
- Other work in this folder (economy, agents) belongs to another session: commit art files by name, never `git add -A`.
- 2026-12-01: Daniel chose the irregular layout, tighter than the 0.8 preview: `lots.irregular` = 0.5.

### 2026-12-01 — third QA review (verdict: SHIP WITH FIXES), on the build before `irregular` was turned on
E3 passed again (three cases too small to settle). C1 passed: the new wall, gate and bastions join. Failed: A1/A2
(packed corner north-west of the plaza; palace against the bell tower; the house at an L-corner over its
neighbour; huts overlapping), A5 (three hut styles in one yard), D3 (palm in front of the big tree), F3 (the
palace's 1785 flag), G2 (import lines read like log entries), G5 (one line from two speakers).
- Fixed: plaza's north side re-spaced; one more tile where a block's two rows meet; barrio back to two hut kinds
  and a two-tile gap; palms moved; **flag repainted as the Cross of Burgundy by `tools/art/touchups.py`** (run it
  after `pack`, before `publish`; a touch-up is code with its reason, never a hand edit); import lines stripped
  of the log's labels and bookkeeping; the town remembers the last 40 lines said, not 14.
- `qc.md` A1 now says a terrace (shared side wall in one row) is intended, since `irregular` is on.
- Not re-reviewed. Open: no close screenshot of the palace or inn in the standard set; basin and sea meet in a
  hard seam; the inn is nearly as long as the palace.
- The one-line change in `c1600/brain/cerebro_cartagena.py` is NOT committed: that file also holds the other
  session's uncommitted work.

### 2026-12-01 — music
- `static/music.js`: the town's music, made in the browser with the Web Audio API (no files, no licence): a cumbia
  groove (güiro, llamador, tambora, bass) under a Spanish guitar line in A minor, form: groove, A A B A, repeat.
  It slows and softens at night, the drums get busier with trade, and there is a drum fill when news arrives.
  Key `m` mutes; `?music=0` turns it off; `?vol=0..1` sets the level. A normal browser only plays after a click
  or key press (the status shows "♪ clic para oír"); an OBS browser source plays at once.
- Checked without ears: rendered offline, no clipping (peak 0.57), energy spread across bass, guitar and melody.
  **Nobody has listened to it in the game yet**; Daniel judges the tune from the two MP3 previews.
- SJinn `seed-audio-1-0` music test: one clip. Result
  https://edit.comfyonline.app/result/d2ab704f-c3be-454d-8fb9-dde46e883f02.mp3 (task 6a9fad5c). Not heard by Claude
  (that host is unreachable from here).
- 2026-12-01: `static/music.js` plays `static/music/town.mp3` when that file exists (looped with a crossfade, muffled at night, the code band adds only the drum fill for news); otherwise the code band plays. Tested with a stand-in file, not with the SJinn clip.

### 2026-12-02 — music ran "too fast" after a couple of hours
- Cause (mine): each pass of the recorded track was started from a JavaScript timer. A tab left in the background
  has its timers held back; on catching up, the code started many passes at once, stacked. Not the server.
- Fix: the tail is folded into the head once and ONE looping source plays, timed by the audio clock. The code band
  schedules 1.5 s ahead and, if it falls behind, starts a clean bar instead of catching up.
  Rule: nothing that must keep time is driven by a timer; and anything meant to run for hours is tested for hours,
  or said not to be.
- Not tested for hours. `town.mp3` is 16.6 s, about 113 bpm: a 14.6 s loop.
- 2026-12-02: rotation. `music.js` loads whichever of `static/music/town.mp3`, `town2.mp3` ... `town6.mp3` exist and
  weaves them into one long loop (each clip twice, cross-faded, last into first), still one looping source.
  Three more clips generated with the first as reference audio: tasks c19bdb99 (livelier),
  a660c659 (calmer), 100c70a9 (festive, flute). Not heard by Claude.
  The MP3s are not in git (`static/music/` is untracked): they are Daniel's downloads.
- 2026-12-02: Daniel rejected the three extra SJinn clips ("sounds everywhere", "soundslop"); they were never
  installed. The rotation is now made only from what he approved: `town.mp3` (the SJinn clip), `town2.mp3` (the
  same clip 12% slower), `town3.mp3` (the code band's night tune, rendered), `town4.mp3` (the clip 12% faster).
  Slower/faster were made with ffmpeg `atempo` (pitch unchanged), no SJinn spend. Rule: vary an approved piece by
  deriving from it, never by asking the model for "more like this".
- The music no longer changes at "night" unless a turn lasts 45 s or more: at 12 s a turn the two-second night
  made the sound dip and wobble every turn.
- 2026-12-02: hand-off bug, second kind: a BINARY file sent to the laptop arrived changed (each MP3 5,802 bytes larger, different checksum). Rule: after sending any binary file, compare its md5 on both sides; if it differs, send it as base64 text and decode it there.
- 2026-12-02: Daniel's correction: `town4.mp3` is the night tune 12% faster, not the SJinn clip faster. Rotation: SJinn clip, SJinn clip slower, night tune, night tune faster.
- 2026-12-02: Daniel approved the four-file rotation. The MP3s are now in git.

### 2026-12-02 — map facts, back views
- **The simulation does not use the map.** `c1600/map/city_map.py` is read only by `c1600/server/spectate.py`, `c1600/server/play_server.py` (`/api/map`)
  and `tools/build_ontology.py`. A second, larger or real-shaped map is therefore a picture-side job; the sim's
  houses, prices and turns do not change. (The earlier rule "never edit city_map for looks" stays for the standard
  map; a new map is a new file.)
- Daniel's references for a real Cartagena map (18th-century plans by Jefferys and a French engraver; a street
  painting) are in the chat of this date. They show the city about 150 years after 1600: the full wall, Getsemaní
  as a second walled island, San Felipe on its hill.
- Back views: test sheet `characters-back-2`, drawn from the approved front sheet as its reference (spec field
  `reference` on a sheet; `emit` treats it as its own unproven layout). Task 404102cc, not yet seen.
- QA shots: two close views added (palace, inn); eleven in all.

### 2026-12-02 — fourth QA review (verdict: SHIP WITH FIXES), eleven views
Passed everything except A1 (one case: a house in a block's +c row stood directly behind the inn on the corner,
its whole front covered) and G4 (money numbers from different people running together). E3 passed again. The
uneven layout, the re-spaced plaza and the repainted flag all read as intended.
- Fixed: the corner plot always goes to the +c row; money numbers are laid out each frame so none touch, and none
  are drawn under the top bar. Not re-reviewed.
- Open observations: the barrio looks stamped and sparse (one hut drawn thirteen times); a house whose end wall is
  covered by its terrace neighbour can lose its only door; the same house pairings repeat; a person behind a
  building shows as head and shoulders over the ridge and reads as standing on the roof; a name tag can cover
  another person; "Quien quiera X, que venga" from two speakers with one word changed; the Governor says the city
  is calm while morale falls; decimals use a point, not a comma.
- 2026-12-02: the A1 case was not the lots at all: the cabildo (a hand-placed plaza building) stood two tiles in front of the block north-west of the square. Moved the west side of the plaza two tiles south. Lesson: read which sprite is which before changing the rule that places them.

### 2026-12-02 — the country round the city; back views
- Daniel chose: dress the standard map first, then build a second map from the real plan, harbour facing the camera.
- **Standard map dressed** (`outside` in `world.json`, drawn by the spectator only, `pad` 30 picture tiles): sea to
  the north and west with the harbour mouth opening into it (one water, no seam), beach, land to the south and
  east with a noisy coast, a dirt road from the south gate, fields, farms, palms, ships at sea. The world's
  coordinates now run from -pad; nothing in the simulation changed.
- **Back views**: `characters-back-2` approved (all four match their fronts) and in the game: a person heading up
  the screen shows the `_back` sprite, mirrored for up-left. `characters-back-1` (7) and `-back-3` (4) sent:
  tasks a25e524c, 183d6f5f.
- `qc.md`: B4 reworded, B5 added (outside the wall). QA shots: three views added (south, sea, east); fourteen.
- Next: the real-plan map as a second map file (not started).

### 2026-12-02 — the real-plan map: first outline
- `studio/maps/cartagena_real.json`: the plan as data (walls, bastions, plazas, landmarks, bridges, land, mangrove,
  fort), traced by eye from the Jefferys plan, in a frame turned so the streets run along the grid: the Caribbean
  is at the back of the game's view, the harbour, Bocagrande, Getsemani and Manga at the front. 385 x 450 picture
  tiles (the standard city is 160 x 96).
- `python tools/maps/build_map.py cartagena_real` builds the tile grid and two pictures for checking: `.sketch.png`
  (flat, labelled) and `.view.png` (as the camera sees it). Nothing in the game reads it yet.
- **Size.** The ground is pre-drawn into one canvas; at this size that canvas would be about 13,000 x 6,700 px
  (some 350 MB), past what a browser will take. The ground must be drawn in chunks as the camera moves before this
  map can run. With that, 6 to 8 times today's city is realistic; untested.
- Order of work: Daniel corrects the outline -> chunked ground + map choice at start -> lots with narrow streets
  and terraces -> art (wall on the diagonal, bridge, fort, churches).
- 2026-12-02: outline v2 after review: main streets placed by hand (`avenues`: gate - Coches - Aduana - Plaza Mayor -
  Santo Domingo; Calle Real; the Media Luna and Trinidad streets in Getsemani), gates marked, coasts bent by noise
  (`coast_wobble`), more mangrove islets, labels that never overlap, period note (licence: around 1600-1650).
  Daniel: the outline "looks strong and authentic"; asked for diagonal wall pieces, clear bridge and gates,
  continuous house fronts, institutional blocks with their own art.

## The real-plan map build: stages and gates (2026-12-02)
Daniel: "this is a pretty big build, make sure you use our studio standards". So it runs like an episode: each
stage has one deliverable, one gate, and nothing starts on a parent that has not passed its gate.

| # | Stage | Deliverable | Gate (who) |
|---|-------|-------------|-----------|
| 1 | Outline | `studio/maps/cartagena_real.json` + `.sketch.png` + `.view.png` | **Daniel approves the outline** (v1 praised; v2 with his refinements not yet seen) |
| 2 | Engine | ground drawn in pieces; map chosen at start (`--map`); standard map unchanged | QA reviewer passes B6 and the rest on the STANDARD map |
| 3 | Ground | the real map walkable with code-drawn ground only: streets, plazas, water, coast, bridges | QA reviewer on the real map; then Daniel |
| 4 | Lots | buildings from existing sprites: narrow streets, continuous fronts, institutions on their plots | QA reviewer (A1-A6); then Daniel |
| 5 | Art | new sheets: wall on the diagonal, bridge, fort, churches | one TEST sheet first; each sheet approved before it is placed |
| 6 | Life | people, houses' homes and errands, ships, music on the big map; a soak run of an hour or more | QA reviewer + the soak log; then Daniel |

Rules for this build (the studio's, applied):
- **Data, not code.** The city's shape lives in the plan file; a correction is numbers and a rebuild. The standard
  map and its `world.json` are not touched by this build.
- **One file, one owner.** Art-side commits name their files; the economy session's files are never swept in.
- **Verify every hand-off** by checksum (text and binary) before running what was sent.
- **Reviewer before Daniel.** Nothing is shown as done that the QA reviewer has not seen, or it is said plainly.
- **Spend is announced before it is made**, one test sheet before any batch on a new recipe.
- **Anything meant to run for hours is run for hours** before it is called done (stage 6).
- **Every rule learned goes into this file and `qc.md` in the same session.**

Stage 2 so far: the ground is drawn in pieces (`makeChunk` in `static/spectate.html`): 2048-px pieces, two made per
frame, forty kept. Checked on the standard map by the director (no errors, same picture); reviewer running.

### 2026-12-02 — fifth QA review (fourteen views; verdict: SHIP WITH FIXES)
**B6 passed**: the ground in pieces shows no missing piece and no seam, by eye and by a pixel scan. E3 passed.
Back views seen and read correctly for two of the four characters; the other two were facing the camera in every view.
Failed: A1 (the notaries' house across the cabildo's front, west of the plaza), A3 (huts outside the wall ringed by
crop rows), B5 (sea texture stopping on a straight line at the end of the drawn world; north and west shores a
strip of one width), E2 (people on the hidden walk under the wall where the bay reaches it), G3 (a caption at the
top of the screen), G4 (two faded numbers close together), G5 (one sentence from two speakers).
- Fixed: notaries' house removed; no crops within four tiles of a farmstead outside, no tree within three; the
  sea's texture fades before the world's edge; a second, longer noise bends every shore, and the north and west
  land is wider; nobody walks the wall's inner walk where water touches it; a caption is always at the foot.
- Not fixed: G4 (the two numbers did not touch). G5 could not be re-checked: the review ran on the cloud copy's
  older brain; the fix is in the laptop's `c1600/brain/cerebro_cartagena.py`, which the other session is also changing.
- Open: the south road still ends square on the beach; the plaza's north buildings back straight onto the fields.
- Stage 2 of the map build: the ground-in-pieces half has passed its gate. The choice of map at start is not built.

### 2026-12-02 — the real-plan map: outline approved, map chosen at start, ground walkable (stages 1-3)
- **Stage 1 gate passed:** Daniel approved outline v2 ("approved").
- **Stage 2 done.** `python play_server.py --spectate --map cartagena_real` shows the plan map; without `--map` the
  standard map runs as before. `c1600/map/real_map.py` offers a plan map under `city_map`'s names (the simulation still reads
  no map); `spectate.use_map()` swaps it in. The plan's `roles` say which plaza is the market, where the governor
  sits, where ships are met and which parts are plaza district and port. The map's look is its own file,
  `studio/maps/cartagena_real.world.json` (people and event lines stay those of `world.json`).
- **Ground at several levels of detail.** Zoomed out, pieces cover twice the side at half the detail per level; from
  level 2 a tile is one flat colour. The top level is drawn once at the start and shows under any finer piece that
  is not ready. Path-finding keeps its working arrays between calls (0.8 ms across the real map).
- **Stage 3 done, ground only:** sea paler in the shallows and darkening to the open-sea colour away from land;
  beach, grass, mangrove, gardens, main streets, gateways, timber bridges, the fort on its hill; the wall and fort
  are code-drawn blocks until stage 5. 320 townspeople; houses live within 55 tiles of the market.
- **Sixth and seventh QA reviews** (29 views: 14 standard, 15 of the real map, `tools/qa/shots.py` picks the list by
  map). Standard map: the ground passed both times (no seam, blank, blur or colour step). Real map, sixth: failed
  B5/B6 (land cut straight at the plan's edge, hidden under a haze), E2 (people showing on top of the wall),
  G1/G2 (raw ids and English in the ticker). Fixed: land that would run off the plan now ends in a coast
  (`edge_sea` in the plan, wider in the corners); the tile a standing wall hides is not walked on; the ticker drops
  raw event ids, bracketed figures and `(stock=...)`, and names the fleet routes; a name tag stays on screen and is
  hidden when its person is out of the picture; El Reducto moved off the bridge head. Seventh: real map ground and
  people passed; the one ground failure left (a point of land aimed at the east corner) was fixed after it and
  checked by the director only.
- **Rules learned:** a map never shows a cut edge: land ends in a coast before the plan does, and the sea reaches
  the open-sea colour before the edge. Anything drawn standing up in the ground layer hides the tile behind it:
  that tile is not walkable. A server left running keeps its old code: stop every server before a review run.
- **Open, real map:** bare slivers of block inside the Plaza de los Coches paving; the Media Luna causeway is a
  sawtooth of planks (stage 5 art); the shallow band has boxy corners seen from far; farmers live in town because
  no fields are within reach (fields outside the wall belong to stage 4). **Open, both maps:** floating numbers can
  land on a marker or a person; a rowing boat on the sand by the harbour mouth (standard); "(1 atacadas)" in the
  top bar and one sentence from two speakers come from the other session's side. No soak run yet.

### 2026-12-02 (afternoon) — real-plan map: stage 3 passed, bridges, stage 4 (houses)
- **Stage 3 gate passed:** Daniel saw the ground ("looking really good... go ahead on following stages"), with two
  notes: roads will need work, bridges need love.
- **Bridges** are drawn whole (`drawBridges`): one straight deck from bank to bank over the tiles people cross on,
  with piles, a shadow, planks and a rail each side. Tile by tile a slanting bridge came out as a sawtooth.
  The plan's bridges reach the client in the map snapshot. **Streets** on a plan map get lighter stones and a drain
  down the middle of a two-tile street. Still to do on roads: narrow side streets and hand-placed bends are plan work.
- **Stage 4, houses (`c1600/map/plan_lots.py`, settings in `studio/maps/cartagena_real.world.json` under `lots_plan`):**
  each block is built as a colonial block: a row of houses wall to wall on the camera's street, patios, further rows
  behind. About 2,000 houses, 550 patio trees and wells; cathedral, governor's palace, Inquisition palace and customs
  house at their places on the plan; four churches wear the cathedral until stage 5; plazas get a centrepiece,
  corner trees, and stalls on the Plaza de los Coches.
- **Far views:** from ground level 2 the buildings are drawn into the ground pieces, and people are ordered by
  position only from level 1; 2,700 sprites and 330 people would otherwise be sorted against each other every frame.
- **Rule learned:** something that crosses the grid at a slant (a bridge, later the wall) is drawn as one piece along
  its own line, never tile by tile.

### 2026-12-02 — eighth QA review: the real map with houses (verdict: SHIP WITH FIXES)
Failed: A1/A2 (houses cut into every church; the governor's palace jammed behind the cathedral; piles of three in
the warehouse blocks), A3 (single houses on scraps of block in the paving), D1/D2 (the cathedral did not face the
square and was no bigger than a parish church; vacant lots inside the Plaza Mayor), B6 (the pale water round the
land had straight, diamond-shaped edges), plus small ones: a palm before a door, the same house several times
running, huts stuck to houses in Getsemani. Far views had no holes and no missing buildings.
- Fixed: an institution stands where its front is on a street or plaza and keeps two tiles clear all round; the
  cathedral (now 1.6) and the governor's palace have their own spots on the north side of the Plaza Mayor, both
  facing it; blocks under 80 tiles or under 5 wide become paving (`min_block` in the plan); rows are three tiles
  apart; never the same house twice running; no patio tree right before a door; huts are patio items, not row
  houses; the sea's depth bands are grown by turns 4 and 8 ways and bent by noise.
- **Not re-reviewed:** these fixes were checked by the director only.
- Open: building sprites look soft at middle zooms next to the crisp ground (A5, also on the standard map); a
  bubble in the widest views points at its own name tag (G3); a person behind a tower reads as on it (E2);
  money numbers over buildings (G4); the city is an even orange speckle from far off until the wall, the fort
  and distinct churches exist (stage 5).
- **Rules learned:** an institution's ground is kept clear well beyond its footprint, because its art is wider
  and taller than the tiles it stands on, and its door always gives on a street or plaza. Distance bands grown
  four ways come out as diamonds: alternate with eight ways and bend them with noise.

### 2026-12-02 — stage 5: the wall in art, three sheets ordered
- Daniel: yes to the test sheet, "any visual assets needed wanted do in this run".
- **The wall needed no new art.** A slanting stretch is built as a saw-tooth of whole `muralla_alta` sections,
  always stepping to the outside of the town (`_walls` in `c1600/map/plan_lots.py`); `baluarte_alto` on every corner of the
  plan, `puerta_alta` on every gate. 310 pieces. Slanted wall art was dropped: sections drawn along the two
  diagonals would not sort against people and would not tile.
- **Ordered:** `iglesias-1` (Santo Domingo, the Jesuit church,
  San Francisco with its cloister, La Trinidad), `fuerte-1` (the castle, a shore battery, a sentry box, the San
  Lazaro hospital), `conventos-1` (two convents, the slaughterhouse, a town hospital). All three use the proven
  buildings recipe, so they went together; nothing on a new recipe was batched.
- The map's world file already names them: a landmark written `own|stand-in` wears the stand-in until its own
  sprite is published; the castle and the San Lazaro hospital are under `outside`.
- Not reviewed yet: the wall in art (director only).

### 2026-12-02 — stage 5 art in: churches, fort, convents
- `iglesias-1`, `fuerte-1`, `conventos-1` pulled, packed (12 of 12 PASS), approved on Daniel's "all looks great"
  and published (120 sprites). On the map: four churches in their own art, two convents at four places, the
  slaughterhouse, a hospital, the castle on its hill (scale 1.6), the San Lazaro hospital.
- **Daniel on the Jesuit church:** "looks weird, different front and back" (a pink stone front on a white house:
  the spec asked for a college wing). `iglesia_compania` is published but unused. Ordered `civic-3`: `iglesia_jesuitas` as one stone building, plus `palacio_inquisicion`, `cabildo`,
  `mercado`. The map's world file names all four already.
- **Rule learned:** one building is one material all round unless the mix is the point; a wing in another finish
  reads as two buildings glued together.
- Not reviewed yet: the wall in art and the new buildings (director only). The reviewer runs once `civic-3` is in.

### 2026-12-02 — civic-3 in; the wharf
- `civic-3` pulled, packed (4 of 4 PASS), approved on Daniel's "looking good", published (124 sprites): the Jesuit
  church as one stone building, the Inquisition palace, the council house on the Plaza Mayor, a market hall by the
  Plaza de los Coches.
- **Daniel: "I don't see the pier muelle, or where the ships dock?"** The real map had no harbour. Now: the plan has
  a quay outside the wall on the Bahia de las Animas (`quays`, built by `c1600/map/real_map.py`: a paved strip out from the
  outermost wall tile, row by row) and a gate to it (Puerta de la Aduana); `c1600/map/plan_lots.py` `harbour` lays four
  piers out from the quay, a ship moored at each, a boat beside, a crane and cargo on the stones; ships at anchor
  and a shore battery are under `outside`. Merchants' dock errands go to the quay's tiles.
- Ticker: the simulation's "Population grew ..." line is said in Spanish.
- Reviewer running on 22 views (wall in art, new buildings, wharf).

### 2026-12-02 — ninth QA review: wall in art, new buildings, wharf (verdict: SHIP WITH FIXES)
New buildings passed (clear ground, a street or plaza before each, each unlike the cathedral), bar the council
house standing across a warehouse front. Piers, ships, cranes and cargo passed. Failed: the gatehouses stood free
inside the wall and missed their bridges, and the wharf gate was walled off from its quay (C1); slits at the
saw-tooth joints, holes at the bridge heads, wall teeth standing in water (B4); sections drawn through bastions
(C1); five boats on land (B5); a straight edge on the pale water at the map's border (B5); English in the ticker
(G1/G2); a market stall cut by a gatehouse.
- Fixed in `_walls`: the wall's line passes exactly through every gate and the gatehouse stands in it, turned to
  the wall (a gate by a corner of the plan becomes that corner); neighbouring sections share a tile; a section that
  would run into a bastion is slid back to its edge; whatever the wall stands on becomes strand. A ship under
  `outside` is moved to the nearest spot that is all water. No stall within five tiles of a gate. The sea fades to
  the open-sea colour over thirty tiles at the border. Ticker: "(llega ...)" notes dropped.
- **Not re-reviewed:** checked by the director on four views only.
- Open: the council house over the warehouse front; no stalls on the Plaza Mayor; a man behind a house reads as on
  its roof; bubble and tag can cover a landmark; one sentence from two speakers; the castle has no road; the
  bridges land on bare strand outside; the slaughterhouse and town hospital were in no review view.
- **Rule learned:** a gate is a point the wall must pass through, not a thing set near it; anything built from
  pieces is checked at its joints, its ends and where it meets water.

### 2026-12-02 — far-view walls, folders, a Grok polish sample
- **Daniel: "when zoomed out far enough walls move, also walls are weird at some angles."** My bug: the buildings
  baked into the far ground pieces ignored `flip`, so every wall section running the other way was drawn unmirrored
  as a row of loose panels, and jumped when the zoom crossed into the baked level. Fixed; checked both sides of the
  threshold. **Rule: anything drawn in two code paths (live and baked) is compared across the switch.**
- **Sprites in folders:** `publish` writes `static/buildings`, `characters`, `items`, `ships` (70 / 30 / 16 / 8); the
  manifest carries each path. Files left in the old place are deleted, or set aside in `static/_to_delete/` when
  the shell may not delete.
- **Grok polish sample (Inquisition palace):** through `art.py polish` it sits well beside its neighbours; Grok had
  cast a shadow on the backdrop, which left a pink fringe: `polish` now keys out darker pink too.

### 2026-12-02 — "weird wall intersections"; a wharf worth the name
- **Daniel: "you still haven't fixed weird wall intersections."** Right: the far-view fix was a different fault.
  Seen close, a wall section's art ends in a flat cut, so wherever the saw-tooth turned, two sections crossed with
  their cut ends showing; ten turns to a stretch made it the look of the whole wall. Now a slanting stretch takes
  long straight steps (`run`: three sections) and every turn gets a tower (`joint`). The old 3x3 bastion stands in
  until `torreon` is published.
- **Daniel: "pier is way too small and insignificant... integrate better with map and flow... aduana building
  should be bigger."** The quay is now 15 tiles deep and 45 long, south of the bridge where the channel opens into
  the bay (further north a pier reaches Getsemani's wall); four piers three sections long; a street from the Plaza
  de la Aduana through the Puerta de la Aduana onto the stones; royal warehouses beside the plaza; cargo across
  the apron; what is built outside (the battery) stands on strand.
- **Ordered `harbour-2`:** `torreon`, `muelle_grande` (a wharf twice a
  pier's width), `tinglado` (quay shed), `aduana_real` (7x4). Reference: the approved wall sheet, for the stone.
- Not reviewed: the new wall and wharf (director only).
- **Rule learned:** look at a joint at full zoom before calling pieces "joined"; a straight piece needs its own
  corner piece wherever it turns.

### 2026-12-02 — the wall drawn whole; a smaller wharf; Grok redraws
- **Daniel: "walls now go over water and look even worse... wharf blocks the river sea and looks way too crowded,
  we need to use dead space... make sure we're using our studio for this."** Twice that hour work went to him
  before the reviewer saw it. Back to the rule: reviewer first.
- **Wall:** the long-step saw-tooth bulged up to nine tiles out over the water and left paved wedges inside. Sprite
  sections are gone from the plan map. The curtain wall is drawn by the view as one piece along the plan's own
  line (`drawWalls`, `wall.drawn` in the map's world file), like the bridges: faces the camera sees, a walk on top,
  a parapet with merlons, in the stone colours sampled from `muralla_alta`. Art is kept for the bastions and
  gatehouses; a gate at a bridge head is turned so the bridge runs through its arch.
- **Tenth QA review** (first drawn wall): layout passed (continuous, nothing over water or houses); look failed
  ("a low road with bollards", flat grey, a third of the bastions' height); dead paved band inside; quay with no
  edge; cargo piled into itself. Redone: 78 px high, sampled stone, coursed blocks, parapet; trees along the walk
  and a yard of carts and goods by each gate (`ring`); a stone lip on the quay; cargo spaced.
- **Wharf:** quay 7 deep, three short piers, three ships; the channel to Getsemani stays open.
- **Grok redraws:** Daniel dropped 65 (two zips). Through `art.py polish`: 50 in; 15 are cut off by their own
  frame and were not used (casa_esquina, casa_tienda, castillo, choza_larga, choza_monte, convento_huerta,
  fundicion, granero, iglesia_san_francisco, matadero, meson, mina, puerta_alta, taller, trapiche): they need a
  redraw with clear margin on every side. `polish` now keys Grok's graded hot-pink backdrop and no longer saves a
  clipped redraw. `taller` lost its earlier polish to a clipped one and is back on its plain sprite.
- `harbour-2` is recorded but not pulled; `torreon` is no longer needed.
- **Rules learned:** a wall made of straight art pieces can only follow the grid; on a slant it is drawn. A
  redraw must leave margin all round or it is refused.

### 2026-12-02 — eleventh QA review (the redone wall, the walk, the redraws): SHIP WITH FIXES
Buildings passed: old and new sprites read as one family, no pink fringe. Wall: the long sides now read as stone;
failed on trees and goods drawn on top of the parapet, the wall running unbroken past the gatehouse doors, steep
sides still reading as a road, no visible quay edge, one prop five times.
- Fixed: nothing is placed where the wall stands between it and the camera; the wall stops either side of every
  gatehouse and shows its cut end; the walk is paved, merlons larger and closer; the quay's stone lip is drawn from
  the water tile (drawn from the quay tile it was painted over by the next tile); anchors off the cargo list.
- **Found while checking:** people walking in straight lines across the water. Blocking more tiles behind the taller
  wall left more people starting on tiles they cannot walk, and `findPath` answered "no path" with a straight line.
  Now a start or goal that cannot be walked is snapped to the nearest tile that can, and no path means stay.
- **Rules learned:** the ground layer is painted back to front, so anything that hangs below a tile's edge belongs
  to the tile in front. "No path" must never fall back to a straight line.
- Twelfth review running on both maps (22 + 14 views) before this goes to Daniel.

### 2026-12-02 — twelfth QA review, both maps (real map: SHIP WITH FIXES; standard map: SHIP)
- Real map, fixed: nothing on the parapet; the wall stops at the gatehouses (three of four gates); quay edge;
  anchors gone; nobody on water, wall or mangrove in any view where people can be made out.
- Real map, open: (1) the sides of the wall that run toward the camera show almost no face and read as a paved
  ramp (San Diego east side, Media Luna, Getsemani west side); (2) at the Media Luna gate the wall's walk starts at
  the doorway and the causeway meets the tower, not the door; (3) a stray orange fragment on the ground by the
  fort; (4) three identical cranes, each boom in a pile of goods; (5) gate doors drawn shut while people pass;
  two pale mounds behind the causeway rail; people standing in the garden rows.
- Standard map: no regression from the redraws. Two scale outliers to fix when convenient: the orange one-storey
  house with the blue door is too big, the plank shed outside the wall too small.
- Shown to Daniel after this review.

### 2026-12-02 — the wall's foot; Grok redraws of people, ships and props
- **Wall, review item 1** (sides running toward the camera read as a ramp): the wall now has a sloped foot
  (`WALL_BATTER`): its base stands 0.9 tile out from the top on the outside, half that inside, so a stone face
  shows on every side, and a wall running at the camera shows both. As Cartagena's walls are built.
- **Daniel dropped 54 more redraws** (people front and back, ships, props). 51 in; `ancla`, `arbusto`, `ceiba` are
  cut off by their frame and keep the old sprite. With the 50 buildings: 101 of 124 sprites are redraws.
  Still to redraw: the 18 cut off by their frame, and five never sent: `baluarte_alto`, `bateria`, `bodega`,
  `bodega_grande`, `bohio`.
- `polish` works on what is in `art_raw/polish/`; it takes about two seconds a file, so a big drop is cut in
  batches (the device shell stops a command at three minutes).
- Thirteenth review running on both maps before this goes to Daniel.

### 2026-12-02 — thirteenth QA review, both maps (SHIP WITH FIXES on both)
- Redrawn people, ships and props: PASS on both maps (size, no fringe, no holes, one family with the buildings).
- Wall: the sides seen across (sea wall, San Diego north, Compania) now pass. Still failing: (1) the sides that
  run toward the camera still read as a ramp: the walk is the street's colour and the face a thin sliver;
  (2) no parapet on the town side, so from inside the walk merges with the paving; (3) at gatehouses the sloped
  face runs under the tower and ends in a pointed wedge, with a notch and a stray merlon beside some gates;
  (4) the Media Luna gate: the walk starts at the doorway.
- Next on the wall: a walk in its own darker stone with a parapet and merlons on both edges; no slope at a cut
  end so the wall meets a gatehouse square; shorter cut so the gatehouse covers the ends.
- Other: a stray orange fragment by the castle; a farmer drawn on the church tower (standard map); money numbers
  on walls; one sentence from two speakers.
- Shown to Daniel after this review.

### 2026-12-02 — wall: fourteenth and fifteenth QA reviews (verdict both times: DO NOT SHOW YET)
- Done between them: a walk in its own darker stone; parapet and merlons on both edges; cut ends square; the wall
  runs in under the gatehouse art; flags along the walk (lines across it read as steps); the Media Luna gate moved
  off the corner into the north wall, the causeway leaves from it, a bastion on the corner.
- Passing now: every side seen at a slant (sea wall, San Diego north, the wharf side); no steps; continuous;
  bastions on corners.
- Still failing: (1) runs that go straight toward the camera read as a flat road with kerbs: seen end-on a wall is
  mostly its top, and no texture changes that; (2) on runs straight across the screen the parapet reads as
  separate cubes; (3) a dark wedge at the foot of each quay gatehouse; (4) the Media Luna gatehouse and its new
  bastion collide, and the wall stubs out past the gatehouse at the Getsemani bridge.
- **Rule learned:** four passes on looks did not fix a fault of geometry. When a review fails the same item twice,
  stop tuning and change the approach.
- Told Daniel plainly; build on the laptop is this one, not passed.

### 2026-12-02 — the wall passes (sixteenth to eighteenth QA reviews; last verdict: SHOW)
- **Daniel chose to bend the plan.** Three stretches pointed straight at the camera and could only show their tops.
  Their corners moved so every stretch stands about twenty degrees or more off the camera's line: San Pedro Martir
  to [92,30], San Jose to [272,109], a new corner at [150,222] where El Reducto stands; the Media Luna gate to
  [202,78] with its causeway. Noted in the plan (`wall_note`): the outline is off the real plan by that much there.
- Merlons are spaced evenly on the screen whichever way a wall runs.
- At a gate the wall is no longer cut: it runs on under the gatehouse art, upright there, and its sloped foot grows
  back over a tile and a half either side. Cut ends had shown as wedges, stubs and gaps.
- Review 16: do not show (road-like runs, cube parapet, wedges, Media Luna). 17: runs and parapet fixed; do not
  show, narrowly, for the gate joins. 18: **SHOW**; no regression; every stretch shows a stone face.
- Open, closest view only: quay-side gate doors sit on a band of wall with the left tower's foot above ground; a
  sheer cut in the foot left of each quay gate; faint merlons through the bridge end at the Getsemani gate.
- **Rule learned:** a piece that meets art is not cut to fit the art; it runs under it and the art covers the join.

### 2026-12-02 — gates line up (nineteenth QA review: SHOW)
- **Daniel: "walls and gates do not line up."** The gatehouse art stands square to the grid; after the plan was
  bent the wall ran at a slant through almost every gate. Each gate now has its own straight stretch of wall, four
  tiles either side, along the grid axis nearest the wall there (written into the plan's wall lists, so the tiles,
  the drawn wall and the placement agree). The gatehouse stands a tile toward its door, so the doorway is on the
  ground. The bridge between the towns runs straight from gate centre to gate centre; the Media Luna causeway
  starts at its gate; a bridge that ends at a gate runs in under the gatehouse.
- Reviewer: every gatehouse square to its wall, doors on the ground, bridge straight, no regression. Open: a
  wedge-shaped fin where the slanting wall meets the Aduana gate's straight stretch; the Getsemani end of the
  bridge meets the gatehouse's side, since its door faces into town.
- **Rule learned:** art that can only stand square to the grid needs the ground it stands on made square, not
  the art turned.

### 2026-12-02 — harbour-2 in (twentieth and twenty-first QA reviews; last verdict: SHOW)
- `harbour-2` pulled, packed (4 of 4 PASS), approved and published: `aduana_real` (the long customs house),
  `muelle_grande` (a wharf section twice a pier's width), `tinglado` (quay shed), `torreon` (not used now).
- First review: DO NOT SHOW. `publish` had read the wharf the wrong way round (2x4 for art that is 4x2), so each
  wharf came out as two narrow decks running along the quay, one floating; ships on the decks; a house over the
  customs house's end, its arcade facing a block. Fixed: `anchor_x` set in the spec; a pier is laid with its long
  side out into the bay whatever the footprint says; the customs house stands on the north side of the Plaza de
  la Aduana facing it, and every landmark keeps three tiles clear round it; quay sheds, cranes and cargo are laid
  so none stands in another.
- Second review: SHOW. Open: a rowboat drawn into a galleon's side; a speaker ring on a church roof; money numbers
  over each other on the plaza.
- **Rule learned:** check a new sprite's footprint direction in the game before placing it in numbers.

### 2026-12-02 (evening) — stage 6 begun: the country outside the walls (QA reviews 22-24; last: SHOW)
- Daniel: "go ahead" on stage 6.
- **Country** (`country` in the plan, built by `real_map._country`): fields in rows of uneven plots on the mainland,
  Bocagrande and Manga, a one-tile track round each, farmyards (`farmstead` in the map's world file: a house, a
  barn, trees), dirt roads (new tile `ROAD`, 17): from the causeway to the castle's ramp, to the San Lazaro
  hospital, inland, along Bocagrande. Every patch of tracks is joined to the roads over land, biggest first.
  Roads never cross the strand. Fields and roads are walkable; farmers now walk out over the causeway.
- **People across both towns:** houses within 170 tiles of the market (was 55); 420 townspeople (was 320).
- Reviews: 22 failed (castle road short, a stamped grid, road into the sea, no inland road); 23 better; 24 SHOW.
  Open: Bocagrande still reads as a laid-out lattice from the widest view; Manga and Bocagrande have no road into
  town (no gate there on the plan); one track onto the beach on Bocagrande.
- **Soak test** (`tools/qa/soak.py`): headless Chrome with music on, camera director on, sampling every minute:
  fps, page memory, ground pieces, people off walkable ground, people stuck on an errand, music clock against the
  wall clock, page errors, server memory; a screenshot every ten minutes. First run: 70 minutes, in progress.
- `Music.debug()` reports the music clock for the soak test.

### 2026-12-02 (night) — first long run of the real map (58 minutes)
- `tools/qa/soak.py` on the real map, music on, camera director on, 12 s a turn. The cloud machine restarted at
  minute 58, so the run is two minutes short of the hour; nothing in the game stopped it.
- **Passed:** frame rate 34-57 (median 43) all through, no decline; page memory flat (62 MB at the start, 59 at the
  end, never above 80); ground pieces held at 25; nobody off walkable ground in any sample; nobody stuck on an
  errand; no page errors; **music: the recorded tracks played as one looping source at rate 1 for the whole run,
  the music clock 0.3 s behind the wall clock after 58 minutes**, so the "too fast after a couple of hours" fault
  did not come back.
- **Found:** the server's memory grows about 2 MB a minute (56 to 170 MB in 58 minutes). Traced: `c1600/sim/engine.py` keeps
  every turn's full log in `sim.log`, agent and building snapshots included, about 400 KB a turn. Not the view's
  code; the economy session's file. At 12 s a turn that is about 120 MB an hour, a gigabyte over an eight-hour
  stream. Suggested to them: keep the last few hundred turns in memory and write older ones to disk.
- Ticker: "Growth stalled ..." said in Spanish; "tasa=..." figures dropped.

### 2026-12-02 (night) — the wall, option A: dressed in the approved art (QA reviews 25-28: not passed)
- Daniel: the wall is the weakest point of the map; chose A (dress the drawn wall in the approved art) and
  commissioned C as the alternative.
- **A, as it stands:** each face is painted with the stone of `muralla_alta`, cut from the art and laid in strips
  (the strip takes as many columns of the art as it is wide on screen, so blocks keep their size); the corbel row
  is left out; merlons are cut from the art; the walk is flagstones; bends are closed in the stone's own average
  colour. Close up the wall is drawn in pieces of its own at full size (the ground pieces are half size, which
  had turned the stone to grain); the pieces are cropped to the wall, about 15% of frame time in software
  rendering.
- Reviews 25-28: close up and on stretches across the screen the wall now sits with the bastions. Still failing:
  stretches seen nearly edge-on read as grain at mid zoom; bends show as plain bands; merlons a shade too pale.
- **Rule applied:** the same items failed twice: tuning stopped, Daniel to judge A against C.
- **C commissioned:** `walls-across-1`: wall sections running straight
  across the screen, with the approved wall sheet as reference; a sheet may now set its own `view` line in
  `art.py`. Recorded, waiting for Daniel's sync.

### 2026-12-02 (night, later) — the wall: C's sheet used as dressing; grain fixed (QA reviews 29-31: SHOW)
- `walls-across-1` came back as sections running along the grid, not across the screen, so it does not replace A.
  Cut from it instead (`static/walls/`): the garita (sentry box), a barred postern, eight moss patches. Settings in
  `cartagena_real.world.json` under `wall.texture.dressing`. Garitas stand on the walk at the outer parapet every
  ~26 tiles, clear of bastions and gates; posterns low in long outer faces; moss clipped to its own face.
- **Grain at mid zoom was the cause, not the geometry:** from mid zoom the wall is drawn into ground pieces at a
  quarter scale, and the full-size stone shrunk in one step turned to noise. The texture now has halved copies
  (mipmaps) and each face draws from the nearest one.
- **Corbel steps:** the approved art's foot falls 0.536 px per px, not 0.5; the stone drifted 8 px across the strip
  and jumped at every repeat. `slope` fitted on the art (residual < 1 px); `skip_top` 58 really drops the corbels.
- Merlons darkened by pixel (`merlon_tone` 0.68; a canvas `filter` did not take). Bending the 2:1 sea walls was
  dropped: any single elbow makes one leg worse, and steps mean the saw-tooth Daniel rejected.
- Rule learned: **measure an art sheet's slope before unshearing it**; the nominal 2:1 is not what the model draws.
- Rule learned: when a reviewer's finding contradicts my own context, check the pixels, not the context (I misnamed
  the harbour wall as Getsemani's and the reviewer was right that the garita was on the quay side; that is outer).
- Open nits: postern opening tapers at the bottom; garita finial ragged at close zoom; a grass strip under a bridge.

### 2026-12-02 (late) — the Plaza Mayor made the town's heart (QA reviews 32-34: SHOW; sheets await Daniel)
- Daniel: the cathedral and government house looked "miniscule, unimportant"; the square was a big empty field.
- **Art:** `plaza-1` (cathedral, governor's palace with portales and Burgundy flags, two arcaded house rows) and
  `plaza-2` (cabildo with double arcade and bell turret, great fountain, justice column, arcade stall). Footprints set to the art as drawn: cathedral, house rows and cabildo face +c, palace +r.
  plaza-2 came back on a muted magenta (hue 325): the key now accepts up to 332.
- **Composed square** (`lots_plan.plaza_set` in the world file, step 0 of `plan_lots.place`): exact placements in
  plan coordinates, ground claimed as building ground, optional turn, `pad` keeps a walk-clear ring (fountain,
  column). Only the west and north sides can show a front to the square in this view, so the cathedral and an
  arcaded row stand on the west, palace and cabildo on the north either side of the Calle Real. A stand-in sprite
  is drawn up to the ground it is given until the art is published.
- The square has its own paving (border, kerb, cross paths, alternating flags; `MAP.plaza_mayor`), and one stroll
  in six now ends there.
- Bug found: an empty per-plaza spec fell back to the town-wide default and put a cross inside the fountain and
  palms at the corners; an empty spec now means "nothing added".
- Rule learned: **never run `art.py publish` in the cloud copy**: it rewrites the manifest from what is packed there
  and cleared the cloud's sprite folders (restored from the laptop). Publish only on the laptop.
- Open nits: palm over the lantern by the cathedral steps; crowd bunches between fountain and cabildo at wide zoom;
  a money number clipped at the screen edge; the left stall's awning covers the palace's first arch corner.

### 2026-12-02 (late) — Doña Dhyna Luna joins the town (QA reviews 35-37: SHOW; sheet awaits Daniel)
- Daniel: his grandmother Dhyna Luna, who had a finca called Medialuna: a very happy, joyful grandmother,
  dark-haired, glasses, a teacher. In 1600 she is a *maestra de amiga* (women who taught girls letters, prayers
  and sewing at home); round spectacles are of the period. Sheet `characters-luna-1`: her front and back, two pupils (Isabelita, Juanita). Hair grey darkened after review.
- `notables` in the world file: named people of the view with a day of stops (dwell, in town or not), followers,
  and their own lines. She lives at the farm east of the Media Luna causeway (Finca Medialuna), teaches by the
  Plaza de la Trinidad, sometimes takes the girls to the Plaza Mayor. Her lines jump the speech queue; she speaks
  only standing still, turned to us; the girls stand just down-screen of her.
- **Two old walking bugs found on the way:** nobody could cross between the city and Getsemani (the tiles behind
  the drawn wall were closed, gate and bridge tiles included), and the Media Luna causeway came ashore two beach
  tiles short of the mainland track (`_land_bridges` lays the joining road). The crowd now crosses both ways.
- `art.py publish <sheet>` (merge one sheet, delete nothing; `--preview` only in a working copy). The full publish
  now refuses when approved sprites are not packed in that copy (it had wiped the cloud copy twice).
- Rule learned: **a named character's spot needs open ground in front of it** (down-screen): a first school spot
  behind the Trinidad church hid her. Pick it by computation, not by eye.
- Plaza del Reloj looked up: in 1600 the square inside the Boca del Puente was the Plaza de Mercaderes (later
  del Esclavo, de la Yerba, de los Coches); the gate itself was begun in 1601. Proposed to Daniel, not built yet.

### 2026-12-02 (late) — Plaza de Mercaderes and María Mulata (QA reviews 38-40; one item not passed)
- Daniel: yes to the Plaza de Mercaderes (the 1600 name of today's Plaza de los Coches, inside the Boca del
  Puente) and a character from a painting he showed (signed E. Grau Araújo), named by him María Mulata: an original
  figure in its spirit (white dress, coral necklace, clay jug, flowers and watermelon), not a copy of it.
- Sheets `characters-maria-1` (María front and back, stonemason front and back) and `mercaderes-1` (Boca del
  Puente half built in scaffolding, cut stone, tripod hoist, her stall).
- Built: the square renamed; the merchants' arcade on its west edge (where the Portal de los Dulces is); her stall;
  stone and hoist kept five tiles off the wall; `wall.gate_art` gives a named gate its own art (same size only).
  María: Getsemaní to her stall, the Plaza Mayor fountain, back; vendor calls ("¡Patilla, patilla fresca!").
  Two stonemasons (Maese Andrés, Gaspar) at the gate.
- A named person standing at a stop keeps her tile and the three in front of her clear of walkers.
- Gates: only tiles in line with the bridge's length are walkable (the cheeks on the wall line are closed), with a
  short approach lane; walkers on tiles the wall hides from us ('veiled') are not drawn.
- **Not passed (3 rounds):** walkers on the last paved tiles beside the wall can still read as standing between
  the merlons (the drawn wall is wider on screen than its tiles). Same family as the old 'people behind towers'
  item. Rule applied, tuning stopped: next approach is to test walkers against a pixel mask of the wall as drawn.

### 2026-12-02 (end of night) — handoff
- Session state, open items and lessons are in `studio/HANDOFF_art_map.md` (also in the claude.ai Project as
  `claude/art_map_handoff.md`). Start the next art/map session there.
- Crew: `studio/crew/art_director.md` (the maker: sheets, map, named people, hand-off) beside `crew/qc.md` (the
  reviewer). The procedure lives here, in the repo; the claude.ai skill `cartagena-art-map-studio` only points here.

### 2026-12-03 — Act I "Ashes": the city after Drake (proposal and code prototype; not in the view)
- Daniel: the game starts after Drake's raid (1586): the city in ruins, walls in disrepair, everyone broke; show
  buildings at stages of neglected, burnt and destroyed, made from the standing art. Brief: `docs/view/ART_ACT1_ASHES.md`.
- History point raised: there was no stone wall in 1586 (our own `period_note`), so the proposal shows the wall
  rising over the century instead of crumbling. Daniel to decide.
- `tools/art/ashes.py`: stages derived in code from published sprites, no credits. Contact sheet
  `docs/shots/ashes_stages_v1.png`. Works: descuidada, solar, en obra, the wall's four stages. Half: chamuscada.
  Fails: en ruinas (burnt shell) except on `casa_alta`. Two rounds; tuning stopped by the rule.
- **Rule learned:** colour cannot find a roof: ochre and cream walls fall inside the terracotta and thatch ranges.
  Any effect aimed at the roof needs a roof mask per sprite.
- Not seen by the QA reviewer: nothing is in the view yet, and the checklist judges the view.

### 2026-12-03 — Daniel's decisions on Act I; `ruinas-1` ordered
- Turn 1 by thirds: one razed, one damaged, one standing. The 1586 ruins are the field works (cask trench at La
  Caleta, El Boquerón, a burnt galley), not a town wall; the stone wall rises over the century.
- Rebuilding is gameplay ("C"): `docs/core/REBUILDING_SYSTEM.md` (simulation line). The view infers stages from money until
  the system writes `condition` to the log.
- `ruinas-1` (four burnt shells matching casa_alta, casa_baja, bohio, bodega footprints): spend approved.
  The sheet carries its own `view` line: the shared one says "showing its roof", which would put roofs on shells.

### 2026-12-03 — `ruinas-1` back: four shells, clean (awaits Daniel)
- Task `ac7fe964`, recorded; downloaded from this machine directly (the file host answered here). `pack`: four
  PASS, flat backdrop. The warehouse shell came out arched and ochre (closer to `taberna` than the timber `bodega`):
  same footprint, usable for both. Not approved, not published.
- Construction economy reviewed for the rebuilding system: `docs/core/CONSTRUCTION_ECONOMY_REVIEW.md`.

### 2026-12-03 — `ruinas-1` approved; `ruinas-2` and `ruinas-3` ordered
- Daniel approved `ruinas-1`. It covers 37 of 86 building sprites (`ashes.RUIN_OF`); coverage and the buildings that
  did not exist in 1586 are in `docs/view/ART_ACT1_ASHES.md` §3a.
- Ordered together (layout proven): `ruinas-2` (cask trench, El Boquerón battered, burnt galley, rubble heap) and
  `ruinas-3` (timber warehouse, mill, church, arcaded civic shells).
- Builders: Daniel chose the contractor model after the historical check (`CONSTRUCTION_ECONOMY_REVIEW.md` §5a).

### 2026-12-03 — `ruinas-2` and `ruinas-3` back (both clean; await Daniel)
- `pack`: 8 of 8 PASS. ruinas-2: cask trench, El Boquerón battered, burnt galley (on its own sand patch), rubble.
  ruinas-3: timber frame, mill, church shell, arcaded civic shell.
- Out of place: the mill came with a **water wheel**; Cartagena had no streams for one (its mills were worked by
  animals or by hand). Daniel to judge; the shell can serve without the wheel only by a redraw.

### 2026-12-03 — `ruinas-2` and `ruinas-3` approved; `ruinas-4` ordered
- Daniel approved both. `ashes.RUIN_OF` now maps timber buildings, churches and convents, and the arcaded civic
  buildings to their ruins.
- `ruinas-4`: a mule mill (`ruina_tahona`) to replace the water-wheel mill, a burnt trapiche,
  scaffolding (`andamio`) for the "en obra" stage of any house, a materials pile (`materiales_obra`) for works sites.

### 2026-12-04 — `ruinas-4` back (clean; awaits Daniel); handoff
- Task `f40b1143`, `pack` 4 of 4 PASS: mule mill with its beam (no water wheel), burnt trapiche with three rollers and
  a cracked copper pan, scaffolding, materials pile (coral stone, lime casks, tiles, timber).
- The build and review agents for the construction slices stalled without output. Where everything stands and what
  comes next: `docs/archive/HANDOFF_2026-12-04_ashes_and_construction.md`.

### 2026-12-04 — the 1586 map layer (branch `world-1586`; not in the view)
- Daniel took every recommendation of `docs/view/MAP_1586.md` (D1-D15). Built as **data, a reader and a preview**:
  `studio/maps/cartagena_real.ashes.json` (named by the world file's `ashes`), `c1600/map/ashes_layer.py` (`show`, `ground`),
  `tests/view/test_ashes_layer.py`, `tools/maps/preview_ashes.py` → `docs/shots/map_1586_turn1.png`, `map_1600.png`
  (and `*_core.png`). `ashes.NOT_BEFORE` now reads the layer's dates. No spend; nothing published.
- Turn 1: 460 of 1678 houses, thirds 153/153/154 with half the stone core razed, no wall, empty harbour, the La
  Caleta neck with its trench, El Boquerón and two burnt galleys (markers until `ruinas-2` is published here),
  Getsemaní holding the friary and the slaughterhouse. D14: `period_note` corrected, anchorage moved off Manga.
- Not seen by the QA reviewer: `qc.md` judges the live view, and the layer is not in it. The previews are for
  Daniel's eye; a review comes with the wiring.
- `real_map` now builds only the git-ignored grid when it is missing (`build_map.write_grid`). Before, loading the
  map also redrew `cartagena_real.sketch.png` and `.view.png`; those committed pictures already differ from a fresh
  build of the plan, so redrawing them is a deliberate map pass, not a side effect.
- **Rule learned:** a tool that reads a map never rewrites the map's committed pictures; pictures are redrawn on purpose.

### 2026-12-06 — `ruinas-1`, `-2`, `-3` published on the laptop (160 sprites)
- `pull` fetched the four ruin sheets here (the file host answered); `pack`: 16 of 16 PASS.
- Published one sheet at a time, the three Daniel approved on 2026-12-03: 12 sprites added, none removed or
  changed (old and new manifest compared entry by entry). The 1586 view now has its own shells, the cask trench,
  El Boquerón blown up, the burnt galley and the rubble; `ashes_view.STAND_IN` falls away for those with no code change.
- `ruinas-4` (mule mill, trapiche, scaffolding, materials pile) is packed and still awaits Daniel: not published.
- Not yet seen by the QA reviewer in the live view.

### 2026-12-06 — the 1586 view was half drawn: works on the approved shells; `ruinas-4` approved; two sheets ordered
- Daniel, on the live view: scorched houses with black blobs on the roofs, black spiky shells, "only half done".
  Cause: only `en ruinas` used the approved ruins. `en obra` (about 300 houses at turn 1, most of the town) cut its
  own shell in code, and `chamuscada` is the code stage that cannot find a roof.
- `en obra` now stands on the approved shell of the house's family. `ruinas-4` approved by Daniel and published
  (164 sprites): the scaffolding (`andamio`) and the materials pile stand at every house under works
  (`ashes.works_on`), and `molino` and `trapiche` have their ruins.
- Ordered, spend approved by Daniel ("approved get it done"): `chamuscadas-1` (a scorched house per family:
  two-storey, one-storey, hut, arched warehouse; `ashes.SCORCHED_OF`) and `obras-1` (the cathedral under works and
  damaged, a large well-head, the stake-and-brushwood bank, a cleared lot; `ashes.WORKS_OF`). The view takes each
  the moment it is published; until then code, as before.
- `tools/qa/census.py`: the map by lettered square from its data (stage, and whether each picture is drawn, code
  or a stand-in; overlaps; unpublished sprites), worst squares first, with the tile to point the camera at.
- **Rule learned:** when a sheet is published, check each stage that could use it, not only the one it was drawn for.

### 2026-12-06 (later) — Daniel rejects the pasted scaffolding; the works stage becomes a drawing
- Daniel, on the scaffolding and materials set on a shell in code, and on the cathedral's code shell: "this looks
  terrible, all images like this are terrible, rework this whole image and concept".
- The live view now shows approved art or the neglected house, nothing else: no burn or shell cut in code, no
  picture pasted on another. `en obra` is a drawn building (`ashes.WORKS_OF`), else the plain approved shell.
  A building with no art for its stage shows as neglected (the census still counts it, as a stage that cannot be read).
- `obras-2` ordered, back and packed (4 of 4 PASS): the four house families being rebuilt, scaffold drawn as part of
  each. The lime casks came out green, not white. Awaits Daniel, with `chamuscadas-1` and `obras-1`.
- **Rule learned:** never compose a stage by pasting one sprite on another. A stage is one drawing or it is not shown.

### 2026-12-06 (night) — three sheets approved and published; the cathedral redrawn (`obras-3`, awaits Daniel)
- Daniel approved `chamuscadas-1`, `obras-2` and `obras-1` except its cathedral ("bigger, grander, but less built").
  Published: 176 sprites. `catedral_obra` is published and not used.
- `obras-3` ordered and back: `catedral_en_obra` (walls a third up, columns, the great doorway, a treadwheel crane),
  and the works stage for churches, arcaded buildings and timber buildings. 4 of 4 PASS after two fixes to `pack`:
  - the cathedral is so large that the objects' rectangles overlap, and each sprite carried a corner of its
    neighbour: where rectangles overlap, a sprite now keeps only its own connected pixels (`_own_masks`);
  - the timber frame's plank pile was a fifth object and the two big rectangles were joined instead: the smallest
    piece now joins its nearest neighbour. Checked on all 44 recorded sheets without writing: only `obras-3` changes.
- A mistake to avoid: repacking every sheet to check a change overwrote `art_raw/_packed` (older sheets do not
  repack byte for byte today). Restored from a copy taken first; nothing published changed. The review pictures
  of the older sheets in `art_raw/_review` were redrawn by that run.
- **Rule learned:** to test a change to `pack`, compare its decisions in memory; never repack an approved sheet.

### 2026-12-07 — the cathedral from the source and from Daniel's picture (`catedral-1`, awaits Daniel)

- Daniel supplied Isaza Londoño's article and a photograph of the cathedral as it stands, and said: make it like this. The source overturns both earlier drawings: in 1586 the church was roofed and nearly finished, without its tower, and shot open on one side. It was not a building site a third up. `obras-3`'s `catedral_en_obra` should not be used; its other three cells are unaffected.
- `catedral-1` (150 credits, 4 of 4 PASS): the same church four times: with the tower, shot open, under repair, whole without the tower. Read against Daniel's own picture of the church, made the same night, it is the weaker drawing: cream tower instead of pink, one plain roof with no raised nave, paler walls. The damaged and repair states are the useful part.
- Next, if Daniel agrees: his picture becomes the standing cathedral, and the other states are drawn from it as the reference image, so all four are one building. That needs the picture as a file.
- `docs/world/LORE_1586.md` §12 records the cost and the quarrels of the great works; `ART_ACT1_ASHES.md` §2 and `MAP_1586.md` D15 corrected.
- Later the same night Daniel approved `catedral-1` and `obras-3`; both published (176 → 184 sprites, none removed or changed). The cathedral's works stage is `catedral_reparo`. `catedral_en_obra` (obras-3) is published and unused, as `catedral_obra` is. Not yet used: `catedral_herida` (no stage for "just hit"), `catedral_sin_torre` and `catedral_torre` (the standing cathedral is still the older `catedral_mayor`, a different drawing).
- Daniel: go ahead. The standing cathedral on the real map is now `catedral_sin_torre` (was `catedral_mayor`, a different drawing); in 1586 it shows `catedral_herida`, from 1587 `catedral_reparo`, from 1612 it stands whole. The sheet was drawn with its front on the left-front wall and the plaza needs it on the right-front, so the plaza set turns it (`"flip": true`, as it already does for the cabildo): its light comes from the wrong side. **Lesson for the next cathedral sheet: say "the long side runs up and to the left, the front faces right" in the view line.** Stage pictures from the same sheet stand on the same base line unscaled (`spectate.py`). Checked from the pictures the server serves, side by side; not seen in a browser (Playwright does not install on this laptop's Python 3.9).

### 2026-12-07 — the Plaza Mayor made bigger; burnt and rebuilding mixed (branch `plaza-1586`; approved by Daniel)
- Daniel, on the live view: make the square bigger over the houses south of it, keep the governor's palace and
  the arcaded Cabildo, the wounded cathedral, more stalls; and mix the burnt and the works over the whole town.
- The plan's Plaza Mayor is `[62, 214, 24, 19]` (was 16 x 14): the blocks south and east of it are gone. Three rows of
  stalls with goods in the east half, lanes between; the west half open. The 1586 barricades moved to the new street
  ends; the fountain's ground (no fountain in these years) is paved by a terrain patch of the 1586 layer.
- The palace and the Cabildo stand as the plaza set draws them from 1586 (`MAP_1586.md` D16 changed: the sources'
  two town houses are the history, the grand buildings the picture). The cathedral shows wounded until 1590.
- A big ceiba (drawn 1.5x) in the middle of the square, on Daniel's word. No source puts a tree on the colonial
  Plaza Mayor; it is a picture choice.
- `ashes_view.house_stage`: a building's works go through its houses a few at a time (`config.ASHES_WORKS_AT_ONCE`,
  0.35): done ones stand, the crew's are en obra, the rest keep their fire stage. Seed 1700 at turn 8: 113 en obra,
  61 chamuscada, 50 en ruinas, 35 descuidada, 179 en pie (before: about 300 en obra and 5 burnt at turn 2).
- Reviewer (`qc.md`): FIX FIRST on the first pass (an earth patch where the fountain's ground was kept, a barrel
  barricade left inside the square); both fixed. Open: blocks whose buildings have no works yet stay all burnt.
- Daniel: "approved ... very good work".
- 2026-12-07, later (branch `ceiba-centre`): the ceiba stands on the square's exact centre (it was 1.5 tiles toward the
  cathedral). The square is 24 wide, so its ground is 4 wide and a new plaza-set option `scale` keeps the tree at 1.5;
  the middle row of stalls moved one tile east. Daniel: "centre the ceiba". Checked on a screenshot of the real view.
- 2026-12-07, later still (branch `plaza-clear`): the three stalls between the cathedral, the palace and the ceiba are gone,
  and the governor's palace and the cabildo moved four tiles east, so the pair is centred on the square's north side
  (the palace stood two tiles past its west edge, part hidden by the cathedral). Daniel: "remove the stalls between
  cathedral and ceiba ... move two big houses more centered on the plaza". Checked on a screenshot of the real view.
- 2026-12-07, last (branch `plaza-stalls`): eight more stalls and two piles of goods in the square's south-west (rows at
  r 228 and r 231), and the 1586 barricade at plan [69, 233] removed: its rubble lay inside the square beside the stalls.
  Two barricades remain (33 field-work pieces become 32). Daniel: "missing some stalls also remove rubble there".
- 2026-12-07, corrected (branch `plaza-west-open`): that reading was wrong. Daniel meant the stalls between the
  cathedral and the tree to go, not more of them. Every stall and pile west of the ceiba (plan c < 74) is out: the eight
  added above and the two older ones with their sacks. The square's west half is open; stalls stand east and south of
  the tree only. Checked on a screenshot of the real view.

### 2026-12-07 — FX stage 1: wind, clouds, sea and town sounds; songs spaced out (branch `fx-1`; approved by Daniel)
- Plan for the whole effort: `docs/view/FX_PLAN.md` (five stages, gates). Daniel, 2026-12-06: the city should feel
  alive; "don't abuse the ones we have I really like" (the music); common sounds are fine.
- One wind for the town drives the trees' lean (`palma`, `arbusto`, `ceiba`), the ships' roll, the cloud shadows,
  the wave glints and the wind's sound. `?fx=0` turns the motion off.
- `static/ambience.js`: sea, wind and the cathedral bell, made in code. One stroke at each turn, three with news;
  the Angelus at dusk when a turn lasts 45 s or more. `?amb=0` off, `?amb=0..1` level. `m` mutes everything.
- The music trace: four approved files woven into a ~2.4-minute loop that ran wall to wall (~25 times an hour).
  Now one full pass, then a rest (`?rest=180` default, `rest=0` never rests) on the audio clock.
- Checked in headless Chrome on the real map: no page errors, 416 trees and 40 clouds at 82 fps, rest observed
  (pass 139 s, back after the rest). **Nobody has listened to the bed or the bell yet; not run for hours; no QA
  review yet.**
- 2026-12-07, after Daniel watched the preview: clouds cut to a third and half as dark; trees swing more; the bell
  dropped; songs now play one at a time, each twice through, with ~75 s of wind and sea between them; during a song
  nothing else sounds. Short sounds in the gaps, one at a time: gulls, rooster, donkey from Wikimedia Commons
  (public domain / CC0), five street cries made with SJinn and checked by transcription (`static/sfx/SOURCES.md`).
  Not yet heard by anyone.
- 2026-12-07, later: Daniel watched and listened to the preview (with the 1586 ruins art): "this looks and sounds
  really good". FX stage 1 approved. Not yet run for hours; no QA review.
- 2026-12-18: the people's concept picture (3D plan B1, question 6), asked for by Daniel ("start the people concept
  run"). Prepared, not sent: `concept_people` in `studio/voxels.json`, compiled by `python tools/voxel/concept.py
  people emit` (the tool now keeps one entry per picture; the city's stays `concept`). Image 1 is today's box people
  in the market at the stream's close camera (`docs/shots/vista3d/2026-12-18/b1/people_reference_close_1600.jpg`,
  a full crowd with `pull=1,0,1`); image 2 is the approved city concept, for colours and light. Nano-banana-pro, 2K,
  16:9, about 150 credits as the city's. It goes out from a session with the SJinn connector: upload image 1,
  `concept.py people reference <url>`, `people emit`, submit unchanged, `people record <task> <url>`; QA, then Daniel.
- 2026-12-18, later: sent from Claude Code, where the SJinn connector now answers too (it was claude.ai only):
  task `411a3efe`, 150 credits (balance 15,745 to 15,595), recorded with `concept.py people record`. This machine's
  shell reaches SJinn's file host (`curl` of the result link), so no `sync` was needed to look at it; the picture is
  kept in the git-ignored `art_raw/concept/`. Studio QA next, then Daniel.

### 2026-12-23 — the Plaza Mayor recomposed (branch `plaza-mayor-ring`; ruling V22, awaits Daniel's look)

- Asked from a marked-up 3D picture: the cabildo opposite the governor's house, the stalls to another plaza, big
  houses of the most important houses round the square. `plaza_set` in `studio/maps/cartagena_real.world.json`:
  the cabildo at plan [60, 235], across the street south of the square, its front to the square (the avenue at
  c 69-71 keeps it from standing exactly opposite); the stalls and their goods moved whole (+19, -21) onto the
  Plaza de la Aduana, so the market crowd gathers there; nine casonas wall to wall, two beside the palace, four
  on the east side, three on the south, each with a `seat` and the side its front looks to (`face`). The ceiba
  stays in the middle.
- The 3D view turns a set item with `face` (`turnBuilt` in `static/vista3d/main.js`): built facing +r on a plot of
  the same centre, then its boxes and lamps turned a half or quarter turn. The isometric view (frozen, V19) draws
  them as before, fronts to the camera.
- The seats: when the view first sees the houses it gives seat n to the n-th richest (`_assign_seats` in
  `c1600/server/spectate.py`); that house's head lives there, its works keep their own site in its district. On
  the 1586 start, seed 1700: the six Grande Haciendas, then Saladero El Ancla, Aserradero del Río, Molino del Río.
- 1586: the spared box of the fire (`burn.spared`) widened over the new fronts, so none is razed; some are shown
  scorched or under works, as the simulation's buildings they are tied to are. The view's fixture recorded again.

### 2026-12-23 (later) — the ceiba twice as big; thatch that follows the middle class (ruling V23, awaits Daniel's look)

- The Plaza Mayor's ceiba at scale 3 on ground 6 by 6 at the square's middle ("x2 in size all around"). The 3D
  tree's crown, trunk and tiers now grow with its scale (only its height did), and a centred set item stands on
  its ground's middle in 3D too (it stood a tile off). Its ground stays paved (`walk`): as building ground it
  showed as a dark square under the tree.
- Thatch ("downgrade most of the city housing to thatch ... progress to brick stone as middle income families
  grow"; Daniel chose the middle-class head count as the driver and a stone core with thatch round it). In the
  1586 layer the areas outside the stone core start 85-95% thatch, and a thatch hut now stands on plots of 2 by 3
  (bohío) and 3 by 2 (rancho) as well as 2 by 2; casonas never. With the simulation driving, what is left of
  each area's thatch is `ashes_layer.thatch_left`: all of it at the start, none when the town's people of middle
  income and up are twice their number at the start (kept on the world as `sim.ashes_middle0`), in steps of
  2%. Each area thatches exactly its share, the houses farthest from the Plaza Mayor first, so the town is rebuilt
  from the plaza outward. Measured on 1586, seed 1700 (449 houses standing): 50% thatch at the start (core 8 of
  191, the rest 215 of 258). In a rule-driven run of 100 turns (seed 1700) those families grow with the town, not
  by promotion (the middle and high shares stay near 40%): a fifth more by turn 40, half again by about turn 65,
  twice by turn 100. So a fifth of the thatch is rebuilt by turn 40, two fifths by turn 60, three quarters by
  turn 80, all of it by turn 100. Not yet watched over a long run.
