# Vista 3D: the city in blocks, in the browser

*Superseded as a plan, 2026-12-17: `VISTA_PLAN.md` is the one plan for the view since Daniel ruled that the 3D view is going to be the only view (`DECISIONS.md` V19). This file is kept as the record of the 3D view's design, references, stage 1 and the frame-rate work; for what is open and what comes next, read `VISTA_PLAN.md`.*

*Status, 2026-12-15: stage 1 is built on branch `vista-3d` and was watched by Daniel on the real map (2026-12-14: "looking really good"). Stage 0: the concept picture is approved by Daniel for buildings and light only (`studio/voxels.json` → `concept.approved_for`); its palette is not yet taken into the data. Studio QA of stage 1 and the picture: `docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-stage1.md` (ship with fixes, as a preview only; the open fixes are in section 12). Frame rate is measured (section 13): Daniel saw 17 to 27 frames a second on his laptop; the city's shadow is now drawn once, which takes a third off the frame time and removes the long stutters, and the target of 60 is not met. What is built and what is only planned is marked in section 5. Handoff: `HANDOFF_2026-12-14_vista_3d.md`. Written 2026-12-14. Owner: art workstream (`static/`, `studio/`). Daniel's rulings of 2026-12-14 are in section 2 and in `DECISIONS.md` V18.*

The stream view today is isometric pixel art (`static/spectate.html`, ruling V2). This plan adds a second view of the
same city in 3D, made of boxes: buildings of blocks, people with box heads and swinging limbs. The camera can go
down, from the whole city to one street to the inside of one house. Each stage is built, shown to the QA reviewer,
then to Daniel, before the next begins (the pattern of `FX_PLAN.md`).

---

## 1. The short version

- **The 3D view is a second client.** It reads the routes the isometric view already reads (`/api/spectate/map`,
  `/api/spectate/state`) and adds one read-only route for the inside of a house. The simulation does not change.
- **It runs in the browser, on Three.js** (Daniel, 2026-12-14). Same server, same address, an OBS browser source,
  and Claude can check every change with a headless-browser screenshot, as the studio does today.
- **Blocks are made by code, not by an image model.** A generator turns a short building spec into blocks. No image
  model on SJinn makes 3D (checked 2026-12-14). Landmarks are built from specs like every other building (Daniel, Q5).
- **Four levels:** the Caribbean (exists), the city, the street, inside. Going down is a click.
- **Six stages, 0 to 5.** Stages 0 and 1 touch only `static/` and `studio/` and move no golden figure.

## 2. What Daniel ruled (2026-12-14, in session)

1. **3D is wanted, and the boxy look is the look** ("Minecraft-type boxy animation is perfect").
2. **In the browser, not Godot** ("we need to do it on browser then"). Godot was weighed: it has scenes, a block grid
   (GridMap) and an editor for hand-built levels, but it is a second program and language beside Flask, it needs a
   new executable on a laptop with application allowlisting, and it cannot render screenshots on the test runner.
   Revisit only if the game becomes a downloadable game whose levels are built by hand.
3. **His answers to the plan's five questions** (section 10), the same day:
   - Q1, second view or stream view: "Yes". Read as the proposal: a second view until stage 4 passes; then it may
     become the stream view. **To confirm with Daniel.**
   - Q2, box people drawn in code: yes, for the first 3D look ("I know how you draw claude it aint good but if you
     want for first 3d look go ahead"). So the code-drawn people are a stand-in, redone from approved art later
     (section 5.2).
   - Q3, stages 0 and 1 before the freeze, the rest after the release candidate: yes.
   - Q4, a Gemini key for the reviewer: **no keys; chat only.** Gemini is used in its chat, by Daniel (section 6).
   - Q5, landmarks: by specs, like every other building.

What "boxy" means here is a style shared by many games, not a copy of one: no textures, skins, proportions or names
from any existing game (studio hard rule, "no copies of other games' art").

## 3. The four levels

| Level | What you see | Where it comes from | Built |
|---|---|---|---|
| 0. Caribbean | Fleets, routes, pirate risk | The existing fleet map | Exists (2D); stays 2D |
| 1. City | The walled city in blocks, people moving, ships at the quay | `/api/spectate/map` (tiles, placements), `/api/spectate/state` (agents, homes, errands) | Stage 1 |
| 2. Street | The camera follows one head of house on their errand, speech bubbles over heads | The same, plus `thoughts` | Stage 2 |
| 3. Inside | A bodega, a workshop, the Cabildo room. Stock stands as crates, cash as a chest, hands at work | A new route, `/api/spectate/house/<id>`, read-only, from the turn log's agent (`inventory`, `buildings`, `gold`) | Stage 3 |

Inside is where 3D earns its cost: the economy becomes something you can see. A bodega that hoards bread is a room
full of sacks; a house near ruin has an empty chest.

## 4. What it builds on

| Exists | Used for |
|---|---|
| `c1600/map/city_map.py`: 80 by 48 tiles, zones, walkability | Ground: each tile code becomes a block type (street = cobble, dock = planks, water = sea, field = earth) |
| `studio/world.json` and `c1600/server/spectate.py` `_placements()`: every building's sprite id, picture tile and footprint, on both maps and the 1586 layer | Where each block building stands. The 3D view never lays out the city itself |
| `/api/spectate/state`: each agent's kind, home, errand, target, gold; prices, events, trades, fleets | Who walks where, and what they are doing |
| `static/buildings.json`: each sprite id's footprint | The footprint each block model must fill |
| `tools/qa/shots.py`: fixed-view screenshots in headless Chrome (Playwright) | The model for `tools/qa/shots3d.py`, which needs no Playwright: it starts the Chrome or Edge on the machine itself |
| The human seat in the browser (`tools/seat_play.py`) | Stage 5: playing one house in 3D |

**The rule stays:** the view only reads the simulation (studio hard rule). The 3D page asks for the next turn the same
way the isometric page does, and no other way.

## 5. What gets built

| File | What it is | Built |
|---|---|---|
| `static/vista3d.html` | The page, served at `/vista3d`, with the same URL options as `/spectate` (`speed`, `auto`, `panel`, `crowd`) | Stage 1 |
| `static/vista3d/*.js` | City, blocks, people, camera, levels, overlay (speech bubbles and panels stay HTML on top of the 3D canvas) | Stage 1, as one file, `main.js`: city, people, camera, name tags and bubbles. No levels yet |
| `static/vendor/three/` | A pinned copy of Three.js (MIT), so the stream does not depend on a CDN. Listed in `CREDITS.md` | Stage 1 (0.187.0) |
| `studio/voxels.json` | The 3D look as data, like `world.json` is the 2D look: block size, palette, each building kind's spec, people's colours by kind | Stage 1: scale, ground, walls, roofs, rules by sprite name, props, people, light and shadows, the concept picture. No per-building specs yet |
| `tools/voxel/build_voxels.py` | The generator: building spec in, block model out (`static/voxels/<id>.json`), one per sprite id | **Not to be built** (Daniel, 2026-12-15, section 9): `main.js` shapes each building in the browser from the specs in `voxels.json` |
| `tools/voxel/voxel.py` | The gate: checks the specs (`check`) and takes the contact sheet for Daniel (`sheet`) | 2026-12-15 |
| `tools/qa/shots3d.py` | Fixed 3D views for QA, comparable run to run | Stage 1 |
| `tools/qa/fps3d.mjs` | Frame time on the machine's graphics chip, one cost switched off at a time (section 13). Needs Node | 2026-12-15 |
| `tools/voxel/concept.py` | The stage-0 concept picture: compiles the request from `studio/voxels.json`, records the result and its spend, approves or rejects | 2026-12-14. Its `approve` step fails on Python 3.9 (`write_text(newline=...)` needs 3.10); the approval of 2026-12-15 was written with the same fields by hand |
| `c1600/server/spectate.py` | Routes: `/vista3d`, `/api/spectate/voxels` (serves `studio/voxels.json`) and `/api/spectate/house/<id>`. Nothing else in the server changes | The first two, stage 1. The house route: **no, stage 3** |

### 5.1 The blocks

- **Scale (starting values, tuned in stage 1):** one picture tile is 4 by 4 blocks; a storey is 6 blocks high; a
  person is 4 blocks tall. All three are numbers in `studio/voxels.json`, never in code. **As built:** a block is
  0.25 of a picture tile, a person is 0.9 of a tile tall, and there is no storey height: each building's height is
  read from its approved 2D sprite and rounded to whole blocks (`scale` in `voxels.json`).
- **A building spec is a handful of fields:** footprint, storeys, wall material, wall colour, roof (clay tile, palm
  thatch, flat), balcony (none, wooden, long), door (plain, arched, great door), yard, chimney. Thatched huts, merchant
  houses, the cathedral and the bastions are all specs.
- **The materials come from the city:** coral stone, lime wash in white, ochre and blue, fired clay roof tile, dark
  almond wood for balconies and doors, cobbles, sand, sea. Sources in section 11.
- **How it is drawn:** the city is cut into chunks; each chunk is one mesh, with the faces between touching blocks
  removed (the method of the Three.js manual's "Voxel Geometry" page). People are instanced. Target: 60 frames a
  second at 1920 by 1080 on the laptop, with every house and a crowd of 100.
- **As built, this is partly so.** The ground is one mesh of visible faces (since 2026-12-15); the buildings are one
  instanced mesh of whole boxes, about 13,000 on the real map. There are no chunks. The people are one instanced mesh (since
  2026-12-15). Section 13 has what each of these costs and the order to fix them in.

### 5.2 The people

- **A box figure:** head, body, two arms, two legs, each on a pivot at its joint. The walk is a sine swing of arms
  and legs in code; the studio rule "no generated animation" holds.
- **One colour scheme per kind** (hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador,
  vecino), from `studio/voxels.json`. Named heads of house get a hat or a sash so the stream can tell them apart.
- **This departs from V1** (characters are sheets since 2026-12-01) for the 3D view only. Daniel allowed it for the
  first 3D look (Q2) and does not rate Claude's drawing, so the figures are a stand-in. **Before the 3D view goes on
  a stream, the people are redone from approved art:** proportions, colours and dress taken from the stage-0 concept
  picture or from the approved character sheets, and approved by Daniel like any sheet.

## 6. Who does what

| Who | Job | Checked 2026-12-14 |
|---|---|---|
| **Claude** | Writes the plan, the generator, the client, the routes, the tests; runs the gates; asks the crew for review | |
| **Daniel** | Approves the style, each stage and every generated image; decides what changes how the game looks | |
| **SJinn** | Images only: the stage-0 concept picture, the block faces (16-pixel textures) if code-drawn ones are not enough, a trailer later | No SJinn model makes 3D or meshes |
| **Gemini** | **Chat only, no keys** (Daniel, Q4). (a) Quick concept riffs before any SJinn credit is spent. (b) The second eye: Claude hands Daniel the fixed screenshots and one review prompt (kept the same every stage); Daniel pastes both into Gemini chat and pastes the answer back, and Claude files it in `docs/archive/reviews/` | The Gemini API host answers from Daniel's laptop, but no key is used, by ruling |
| **Local model** (Qwen4 on llama.cpp) | Bulk building specs: given a kind and a short brief, it writes the spec fields under a JSON schema the server holds. Free and offline | Runs on the laptop; measured in the bake-off (pull request #75, `TOKEN_ECONOMY.md` §8 on that branch) |
| **Grok** | Daniel's concept riffs and polish in Grok chat, as today. Not needed for the 3D build | The xAI API does not answer from Daniel's laptop (TLS refused); it works from the second laptop |

**Why no model writes the blocks themselves.** Language models can write block worlds, but a benchmark of five
frontier models on Three.js block worlds (WorldBench, 2026) found that judging the code alone gave full credit for
four of five features that had been removed; only a judge that looks at rendered frames caught them. So models here
write specs and judge pictures, the generator writes the blocks, and every gate looks at screenshots, not code.

**Two traps, written down before they bite:**

1. **A Gemini key named `GOOGLE_API_KEY` in the game's `.env` would switch the game's brain to Gemini**, because the
   brain picks the first key it finds and that one comes first (`c1600/brain/CLAUDE.md`, "Providers"; the root `CLAUDE.md`'s "Agent brain" until 2026-12-21). The studio uses no key
   (Q4); if one is ever added for any reason, it must not carry that name.
2. **Port 8090 belongs to the bake-off's local model.** A local model for the studio runs on port 8091, so a bake-off
   run is never disturbed.

## 7. Spending

| Item | Ceiling, unless Daniel says more |
|---|---|
| SJinn | Stage 0: one concept picture. Block faces: one test sheet, the studio's single-test-sheet rule |
| Gemini | Chat only, by Daniel: no API spend (Q4) |
| Local model | Free |
| Claude | The session's own work |

## 8. Gates

Like `tools/art/art.py`, the gates are in code, and nothing moves to the next step without passing.

1. **Concept approved** (stage 0) and recorded in `studio/voxels.json` (`approved` date). Nothing is generated from an
   unapproved parent.
2. **Model check** (`voxel.py check`): each block model fills its sprite's footprint from `buildings.json`; colours are
   all in the palette; no floating blocks; height within its kind's range.
3. **Screenshots** (`shots3d.py`): the fixed views render with no page errors, at or above the frame-rate floor.
   **As built:** `shots3d.py` renders in software, where frame rate means nothing, so it checks the pictures only.
   Frame time is measured apart, by `tools/qa/fps3d.mjs` on the graphics chip. **The floor itself is not set:** Q6.
4. **Second eye:** the studio's QA (`studio/crew/qc.md`), and Gemini in its chat through Daniel (section 6), compare
   the views with the approved concept picture; the notes go in `docs/archive/reviews/`.
5. **Daniel approves** the contact sheet and the views.
6. **A record is kept** (Daniel, 2026-12-15: "make sure we leave trace of our evidence of the building of this game,
   ie screenshots"). Each day of work on the view leaves a dated folder in `docs/shots/vista3d/` with the fixed views
   before and after, Daniel's own screenshots where he sent them, the measuring tool's result files, and a `README.md`
   saying what each file shows and how it was taken. The first is `docs/shots/vista3d/2026-12-15/`. Since 2026-12-21 these folders are records (ruling C16): they are kept in the sibling repository `../Cartagena1600-records/` at the same path, and git ignores `docs/shots/` here. A day's folder is still written to `docs/shots/vista3d/<date>/`, then copied there and pushed.
7. **Long runs:** before 3D goes on a stream, a soak test of hours (`tools/qa/soak.py`'s pattern), or the note says it
   was not run (`FX_PLAN.md` rule 5).

## 9. Stages

| Stage | What | Done when | Touches |
|---|---|---|---|
| 0. Style | One concept picture: "Cartagena de Indias, 1600, built of blocks", made on SJinn (or riffed first in Gemini chat by Daniel); palette taken from it | Daniel approves the picture | `studio/voxels.json` |
| 1. City spike | Ground from the tile map; each placement as a plain block box of its footprint and storeys, coloured by zone; box people walking home and to their errands; orbit camera; `/vista3d`. **Built 2026-12-14** (section 12) | It runs on both maps at the frame-rate floor; Daniel watches it. **Watched 2026-12-14; the floor is not set (Q6) and 60 is not reached (section 13)** | `static/`, two lines in `spectate.py` |
| 2. Street | The generator and the building kit (walls, roofs, balconies, doors); the follow camera (`c` key, as today); speech bubbles; day light from the turn's season | Contact sheet of all kinds approved; QA note | `static/`, `studio/`, `tools/voxel/` |
| 3. Inside | Click a building to go down; one room per kind (bodega, workshop, mill, the Cabildo, the Governor's hall); stock as crates and sacks counted from the house's inventory, cash as a chest | The room's contents match the turn log, checked by a test | The new read-only route, `static/` |
| 4. Finish | Landmarks from their own specs (cathedral, palace, customs house, bastions), the people redone from approved art (Q2), sea and smoke in 3D, the stream overlay | Soak test passed; Daniel approves it for a stream | `static/`, `studio/` |
| 5. Play | The human seat in 3D: walk your own head of house, give orders at your own desk | A seat game is played through in 3D | `tools/seat_play.py`'s page |

**Stage 2, the order of work** (begun 2026-12-15, branch `vista-3d-stage2`):

| Step | What | State |
|---|---|---|
| 2.1 | The ordinary house kit as data (`kit` in `studio/voxels.json`): wall palettes by kind of house, four doors, framed windows, short and long balconies on brackets, a lower wing on a share of houses, chimneys on workshops, roof courses in two tones. The real map carries no zones, so until now every house there took the one default white | First cut built 2026-12-15; pictures in `docs/shots/vista3d/2026-12-15/` (`10_`, `11_`). Colours are placeholders. Not yet through QA; not yet seen by Daniel |
| 2.2 | The contact sheet: a page mode that stands one of every kind in a row, and `tools/voxel/voxel.py check` (the specs can be built as written: colours, palettes, doors, balconies, shares, shapes, prefixes, heights) | **Built 2026-12-15.** `/vista3d?sheet=N` (ten pages then, 31 since 2026-12-16; an ordinary house stands three times, since its colour and wing go by its place); `python tools/voxel/voxel.py sheet` takes every page; `check` passes and is run by `tests/view/test_voxel_kit.py`. First sheet: `docs/shots/vista3d/2026-12-15/12_contact_sheet_*.jpg`. Not yet through QA. **Seen by Daniel in his browser the same day; his one note, that the scorched houses looked like sound ones, is answered** (`kit.scorched`; pictures `13_`, `14_`). Three of each ordinary house is meant: it shows the variety |
| 2.2b | The studio QA's first three fixes on the kit (`docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-kit.md`: ship with fixes; the sheet not ready for Daniel to approve kinds): the balcony read as a cross or a beam; wing roofs ran into the house and the neighbours; things that are not houses stood as houses | **Built 2026-12-15** (branch `vista-3d-kit-fixes`): a box balcony with posts and a rail, no balcony over an awning; a house stands in from its plot and a wing's roof stops at the house wall; shapes for the pillory, wells, crosses, palisades, vats and open sheds; `obra_*` unroofed (still a low solid block, not walls going up). Second sheet: `15_` in the day's record. **Not done from that note:** kinds that cannot be told apart (casona, hacienda and meson; casa_alta and casa_esquina; the shops; the workshops), doors that look alike, the awning that reads as a table, colour that does not follow wealth. Pale blue and rose walls stay (Daniel, 2026-12-15). Not back through QA |
| 2.2c | Ruins and works told apart (Daniel on the second sheet, 2026-12-16: "ruins and constructions look about the same") | **Built 2026-12-16** (branch `vista-3d-ruins`): shapes `ruin`, `works`, `rubble`, `stack` and `scaffold` in `studio/voxels.json` (`kinds.rules`, `props`) and `static/vista3d/main.js`. A ruin is broken, sooty walls of uneven height with fallen stones; a works is clean walls of one height with a scaffold and stacked materials. Pictures and one frame reading: `docs/shots/vista3d/2026-12-16/`. A ruin or works does not yet take after its building. Not yet through QA |
| 2.3 | Specs for what is still a plain box: landmarks (cathedral, palace, customs house, convents), the wall and bastions, quays, wells, crosses, the pillory | **First cuts built 2026-12-16** (branch `vista-3d-landmarks`; Daniel: "build first cuts", with no concept picture approved, Q10 still open). Shapes `bastion`, `garita`, `tower`, `gate`, `rampart`, `church` (towers, bell gable, dome, broken tower, scaffold by rule), `palace` (arcade, balcony, turret by rule), `convent`, `quay`, `crane`, `shipyard`, and the small things (`cannon`, `cart`, `crates`, `barrels`, `anchor`, `barricade`); wells, crosses and the pillory were done in 2.2b. Pictures: `docs/shots/vista3d/2026-12-16/` (`04_` to `11_`). **Second cut the same day of the cathedral and the houses of government**, after Daniel's word on the first ("closer to the 2d image"; "government buildings look sloppy check references"): shapes `cathedral` and `civic`, each building read off its sprite in `static/buildings/` (references and results: `12_`, `13_`, `14_`); `palace` is gone. **The rest checked against their sprites the same day** (branch `vista-3d-landmarks-2`; references and results `15_`, `16_`): the castle, the battery, gates, walls, the parish churches, the convents, both hospitals, the quay shed and the small things were changed where they did not follow their picture; what still departs is listed in that folder's README. Not approved. **Studio QA 2026-12-16: ship with fixes** (`docs/archive/reviews/2026-12/2026-12-16_studio-qa_vista3d-landmarks.md`); its list was worked the same day on branch `vista-3d-qa-landmarks` (sheet, defences, look-alike pairs, cathedrals, ruins and works by what they were, harbour things); what is left is listed in `docs/shots/vista3d/2026-12-16/README.md`. **Re-check the same day: ship with fixes** (`docs/archive/reviews/2026-12/2026-12-16_studio-qa_vista3d-landmarks-recheck.md`: 26 of 34 fixed, one piece broken); its faults worked on branch `vista-3d-qa-recheck`, the rest listed in the same README. Not checked a third time. |
| 2.4 | The open stage-1 faults that the kit can answer: fused roofs (A1), the plaza's centre (D2), the tree against its neighbour (D3) | **Built 2026-12-16** (branch `vista-3d-city-faults`): open market stalls with wares (shape `stall`), sacks, bales and the hay rick (shape `sacks`); small things in the open stand on the ground around them, not on a dark plot (B3, `ground.open_shapes`); the ceiba's crown kept on its plot, a palm with fronds; houses further in from their plots, shorter eaves and three roof shades (`kit.inset`, `kit.roof_tones`); the portales stop short of the cathedral. Seen on the 1586 layer only, which has no fountain. Pictures and one frame reading: `docs/shots/vista3d/2026-12-16/` (`22_`). Not through QA **Approved as built by Daniel, 2026-12-16, in session** ("2.4 approved"): awnings, stall colours, the ceiba and the terraces stay as they are |
| 2.5 | The follow camera (`c`), bubbles in the follow view, day light from the turn's season | **Built 2026-12-16** (branch `vista-3d-follow`): `c` or `?follow=1` keeps the eye with whoever spoke last (`camera` in `studio/voxels.json`); a bubble has the speaker's name and a pointer, larger for the one followed; the state's season picks the day's light (`light.seasons`; `?season=N` to look). Seen in still pictures only, not in motion. Pictures and one frame reading: `docs/shots/vista3d/2026-12-16/` (`23_`). No rain, no night. Not through QA **After studio QA and Daniel's rulings (2026-12-16):** two lights, dry and rainy, by the calendar's season (not four); the eye glides to the next speaker however far, rising over the city; it follows one voice a turn and never the nameless crowd. |
| 2.6 | The concept's palette into the data (Q9); contact sheet to QA, then to Daniel | **Started 2026-12-16.** First cut: nine colours moved toward the concept picture by measured ratio (`studio/voxels.json` → `concept.palette_taken`; pictures `34_` to `36_` in `docs/shots/vista3d/2026-12-16/`). **Approved by Daniel, 2026-12-16, in session** ("palette aproved"). Studio QA's note on it: `docs/archive/reviews/2026-12/2026-12-16_studio-qa_vista3d-palette.md`, advice for follow-up. **2026-12-17:** Daniel approved the shadows and the changed dry light after a live run ("shadows approved"); the palette was measured again under that light and four colours (tile, plaza, market, ground 15) moved, **approved by Daniel the same day** ("colours approved"); on his ruling ("street one cream with the plaza") the street then took the plaza's colour, which he approved ("street approved") (`concept.palette_refit`; `docs/shots/vista3d/2026-12-17/`). The rainy light is no longer a placeholder: an overcast sky, faint shadows and a nearer haze, **approved by Daniel the same day** ("rainy light approved"; same folder, `08_` to `14_`). Darkened corners where a wall meets the ground (`light.corners`), about a tenth of the frame time at the plaza on an integrated chip, **approved by Daniel the same day** ("corners approved"; `15_` to `21_`). The sea's edge: shallows, foam and a swell (`weather.sea`), **approved by Daniel the same day** after a live look ("sea's edge approved"; `22_` to `27_`). Studio QA's note on the day: `docs/archive/reviews/2026-12/2026-12-17_studio-qa_vista3d-light-corners-sea.md` (ship with fixes; its one bug fixed). Then Daniel overruled the one cream: streets, gates and avenues are a packed-earth tone, the plaza keeps the cream ("streets should be more like dirt roads", "dirt streets approved"; `concept.dirt_streets`; `28_` to `32_`) |

**A departure from section 5, ruled by Daniel on 2026-12-15 ("go with the mix"):** the plan had a Python generator
write one block model a sprite id into `static/voxels/`. Instead the shaping stays in the browser, from the specs, as
in stage 1: a house's shape depends on its plot (its size, its wing, its colour by place), not only on its sprite
id, so one model an id would lose the variety. Landmarks get specs of their own (step 2.3); if a landmark built from
a spec never looks right, that one may become a hand-shaped model file (section 11, `VOXLoader`). The gate checks
the specs (`voxel.py check`) and the contact sheet's picture, not model files. So `tools/voxel/build_voxels.py` of
section 5 is not built and `tools/voxel/voxel.py` is this gate.

**Against the MVP calendar.** The feature freeze is 2026-12-24 and the release candidate 2026-12-29
(`RUN_REVIEW_2026-12-08.md`). Stages 0 and 1 change no rule and no golden figure, so they can run beside the
release work behind their own URL. Stage 2 onwards is after the release candidate unless Daniel says otherwise (Q3). **He said otherwise on 2026-12-15,
in session: stage 2 begins now, while stage 1's QA finishes** ("let's get working on stage 2 while stage 1 qa
finishes"). Stage 2 still touches only `static/`, `studio/` and `tools/voxel/`, so no rule or golden figure moves.

## 10. Questions for Daniel

| # | Question | Proposed | Daniel, 2026-12-14 |
|---|---|---|---|
| Q1 | After stage 1: is the 3D view a second view or the future stream view? | Second view until stage 4 passes; the isometric view stays the stream | "Yes": read as the proposal, **to confirm** |
| Q2 | Box people in 3D are drawn in code, not from character sheets (a departure from V1, for the 3D view only) | Yes | Yes, for the first look; redone from approved art before a stream |
| Q3 | Stages 0 and 1 before the freeze, the rest after the release candidate? | Yes | Yes. **Changed 2026-12-15: stage 2 begins now** |
| Q4 | A Gemini API key for the studio's reviewer? | Yes, with a ceiling | **No keys; chat only** |
| Q5 | Landmarks hand-shaped in MagicaVoxel or generated from specs like every other building? | Specs first | By specs, like the others |

**Open since 2026-12-15, not yet put to Daniel as rulings:**

| # | Question | Proposed |
|---|---|---|
| Q6 | What is the frame-rate floor of gate 3, and on which machine? The plan says 60 at 1920 by 1080 "on the laptop", but that laptop has an integrated graphics chip and a 1366 by 768 screen (section 13) | A floor of 30 on this laptop at its own screen size for stages 1 and 2; 60 at 1920 by 1080 on the machine that will stream, measured there before stage 4 passes |
| Q7 | The real map's north-west shore is one straight line (QA note, B5). Is the plan's straight wall line exempt? | Daniel decides |
| Q8 | People now stand on a dark disc instead of casting a real shadow (section 13). Is that look accepted? | Yes for stages 1 and 2; looked at again when the people are redone from approved art |
| Q9 | Should the concept picture's palette be taken into `studio/voxels.json` now, for buildings and light, or with stage 2's kit? | With stage 2's kit, so the colours and the shapes are approved together |
| Q10 | More concept pictures for what the first does not settle: landmarks, the wall and harbour, poor housing, people | One picture each, asked for when its stage begins; Daniel starts paid runs himself |

## 11. References (found 2026-12-14)

**Drawing blocks in the browser**
- Three.js manual, Voxel (Minecraft-like) Geometry: chunks, hidden faces removed. <https://threejs.org/manual/en/voxel-geometry>
- Three.js `VOXLoader`, for MagicaVoxel files if landmarks are hand-shaped. <https://threejs.org/docs/pages/VOXLoader.html>
- `voxel-three`: a block world as one instanced mesh, with greedy meshing (needs Three.js 0.180 or later). <https://cdn.jsdelivr.net/npm/voxel-three@0.3.0/README.md>
- Voxel Sculptor: a one-file Three.js block editor with greedy meshing per chunk, a readable example. <https://kody-w.github.io/learnwithkody/examples/voxel-sculptor/>

**Box people**
- Three.js forum, procedural animation and skeletons: box limbs on pivots, no skeleton needed. <https://discourse.threejs.org/t/procedural-animation-and-skeletons/2670>
- Codrops, "Creating 3D Characters in Three.js". <https://tympanus.net/codrops/2021/10/04/creating-3d-characters-in-three-js/>
- Dustin Pfister's "Weird Walk" examples: a walk cycle from sine waves. <https://dustinpfister.github.io/2022/04/18/threejs-examples-weird-walk-one>

**Models and blocks**
- WorldBench: Evaluating LLMs on Three.js Voxel World Generation (arXiv 2610.10622): judge rendered frames, not code. <https://arxiv.org/pdf/2610.10622>
- VoxelCodeBench (arXiv 2604.02580): models writing code that places blocks. <https://arxiv.org/abs/2604.02580>

**Working guides, drafted 2026-12-15** (on branch `guides-from-books`, pull request #77; drafts, not approved)
- `studio/guides/GUIDE_block_shapes_that_read.md`: rules for shapes built from boxes that read at a distance, and proposed additions to the studio's QA checklist. From *Low Poly 3D Modeling in Blender* (Sullins, Packt, 2024). Read before stage 2's kit.
- `studio/guides/GUIDE_fast_city_and_crowd.md`: the order of measurements that section 13 followed, then what to try. From *Data Structures and Algorithms for Game Programming in C++* (Li and Yeh, Packt) and *Mastering C++ Game Animation Programming* (Dunsky, Packt, 2025).

**Placeholder art, if ever needed** (CC0, credit optional): Kenney's block and building kits. <https://kenney.nl/assets/voxel-pack>

**The city**
- Cartagena's colonial houses: coral stone, brick, lime, almond wood, clay tile; wooden balconies; great doors; courtyards. <https://m.colombiaone.com/wordpress/c/4/i/166404/gems-colombia-colonial-houses-cartagena-de-indias-historic-center>, <https://www.nomadotravel.app/en/guides/cartagena-colonial-architecture-guide>
- Universidad Jorge Tadeo Lozano, house types of the walled city (PDF): a source to check before stage 2's kit. <https://www.utadeo.edu.co/files/node/publication/field_attached_file/pdf-tipologias-_pag-_web.pdf>
- Most of today's walled city is 17th and 18th century; a 1600 city has more thatch and timber and less stone. `MAP_1586.md` and `LORE_1586.md` govern what stands when.

## 12. Stage 1, as built (2026-12-14)

**How to see it.** Start the server as usual (`python play_server.py --spectate`) and open
`http://localhost:5000/vista3d`. The same URL options as `/spectate`: `speed`, `auto=0`, `panel=0`, `crowd=N`
(default 60 here), plus `fps=1`. Mouse: drag to turn, wheel to zoom, right-drag to move. Keys: space pause, → next
turn, `f` whole city, `0` the plaza, `+`/`-` speed. **Open `/spectate` or `/vista3d`, not both:** each asks for the
next turn on its own clock, so two open pages play turns twice as fast.

**What it does**
- The ground from the map's tiles, a box per picture tile, its colour and height from `studio/voxels.json`.
- Every placement of `/api/spectate/map` as blocks: a lime-washed or stone body, a stepped roof (clay tile, thatch or
  flat), a door and, on two-storey houses, a wooden balcony on the face the camera sees. Ruins and works stand
  roofless. Ships, palms, ceibas and props have their own simple shapes. **Each height is read from the building's
  approved 2D sprite**, so the skyline follows the art; no new drawing was made.
- All of it is one instanced mesh: one draw call for the whole city (17,426 boxes on the standard map, counted
  2026-12-14; about 186,000 on the real map, from its 2.2 million triangles, 2026-12-15).
- The plaza's fountain and the lanterns have their own shapes (2026-12-15): the fountain had been drawn as a house.
  Wells, crosses and the pillory are still plain boxes.
- The city's shadow is drawn once, and again when the map changes; each person stands on a dark disc, all the discs
  one draw call (2026-12-15, section 13). `light.shadows` in `voxels.json` holds the switch and the disc's look.
- The ground is one mesh of the faces that can be seen, not a box a tile, and all the people are one instanced mesh
  (2026-12-15, section 13).
- The houses from `/api/spectate/state` walk home and to their errands by the same path search as `/spectate`; a
  crowd wanders; names show over people near the camera; a house's spoken line shows as a bubble for nine seconds.
- Both maps: the standard 80 by 48 city and the real plan (`--map cartagena_real`), islands, bridges and all.
- `tools/qa/shots3d.py` takes five fixed views (`all`, `plaza`, `close`, `harbour`, `street`) with the Chrome or Edge
  on the machine, headless, in software. About 10 seconds a view on the standard map, 45 on the real one.

**Seen by Daniel**, 2026-12-14, on his laptop: the real map (`--map cartagena_real`), played to turn 89 with the brain offline ("looking really good").

**Checked:** the fast test suite passes (603); `tests/whole/test_mvp_acceptance.py` now also asks for `/vista3d` and
`/api/spectate/voxels`. Screenshots of both maps were looked at by Claude.

**Not yet, or not checked**
- **Frame rate is below the target** (section 13). Open with `fps=1` to see it.
- **The studio QA's fixes are open** (`docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-stage1.md`): A1 roofs whose steps run
  in different directions fused into each other, and a building hard against a landmark's front, B3 the dark ground patch in the plaza, C1 stone sections of the wall that do not line up, D2 the plaza's
  centre (the fountain is now drawn; the centre is still not open), D3 the plaza tree's canopy not clear of what stands beside it (now the fountain's basin), E4 name tags
  cut by the screen edge, and people who cannot be told apart at city zoom. G2 (the `fps` readout) shows only with
  `fps=1`. B5 waits for Q7. **Re-check the same day** (`docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-shadow-recheck.md`), after
  the fountain and the shadow change: still ship with fixes, as a preview only; the city's shadows lost nothing; D2
  partly fixed, the rest open. It found the first disc hard-edged and warm grey against soft blue-grey shadows: the
  disc now fades at its edge in the shadows' colour (two enlarged screenshots compared by Claude; not back through
  QA). Its largest remark stands: the view's shadows are blurred and blue-teal, the approved concept's crisp and warm.
- Landmarks (cathedral, palace, customs house) are plain large boxes until stage 2 gives them specs.
- The wall is a low stone rim; ships are small.
- Names show through walls when the camera is near.
- When the 1586 layer changes the town, the whole city is rebuilt at once (a short pause).
- The concept picture is approved for buildings and light only (2026-12-15), and its palette is not yet taken, so every colour in `studio/voxels.json` is still a placeholder. Landmarks, the wall and harbour, poor housing and people have no approved picture.
- The people are Claude's stand-in (Q2).
- No soak test.

## 13. Frame rate, as measured (2026-12-15)

**The machine.** Daniel's laptop: an integrated AMD Radeon Vega 8, screen 1366 by 768. He saw 17 to 27 frames a
second in his own browser, at turn 6 on the real map. So that reading was not at 1920 by 1080, and this laptop is
not the machine the target of 60 was written for (Q6).

**How.** `node tools/qa/fps3d.mjs http://127.0.0.1:5001 compare` (and `causes`), against a server on the real map
with the brain offline. The tool opens `/vista3d` in a hidden Chrome on the graphics chip with the frame cap off,
paused, at 1920 by 1080 unless said, and changes one switch per row. **Read rows against each other, never alone:**
a hidden browser with no cap is faster than Daniel's visible one, and the same row moved by up to a third between
runs. One case (no crowd, no shadows) measured 5 ms in the morning and 21 ms in the afternoon on the same code; why
is not known (heat, or other work on the machine). The figures below are each from one run.

**What was changed.** The whole city was being drawn into the shadow map every frame, though neither the sun nor a
building moves. It is now drawn once (`light.shadows.redraw` = `once`). People cannot cast into a shadow drawn once,
so each stands on a dark disc.

| View | Every frame: ms a frame | Once: ms a frame | Every frame: slowest 5% | Once: slowest 5% |
|---|---|---|---|---|
| Plaza | 37.8 | 23.6 | 273 | 29 |
| Whole city | 48.3 | 40.2 | 107 | 52 |
| Close | 38.1 | 26.2 | 255 | 30 |
| Street | 52.5 | 42.3 | 325 | 45 |
| Plaza, crowd of 300 | 42.2 | 25.3 | 71 | 31 |
| Plaza at 1366 by 768 | 28.5 | 18.0 | 188 | 25 |

About a third off the average, and the long stutters of 200 to 300 ms are gone. The look in the close view is the
same but for the disc under the one person in frame. Daniel watched it in the browser on 2026-12-15 with the first,
hard-edged disc ("3d looking good"); Q8 stays open for the soft one.

**What still costs, after the change** (plaza, one run of the `causes` set; baseline 24 to 27 ms):

| Switched off | ms a frame | Reading |
|---|---|---|
| Nothing (baseline) | 24.3, 27.1 | |
| Shadows altogether | 19.1 | Reading the soft shadow costs about 5 ms; in the whole-city view about 14 (38.1 against 24.3) |
| Half the pixels each way | 16.4 | About 8 ms is per pixel. A pixel ratio below 1 would buy it, at the cost of a soft picture |
| The crowd (0 people beyond the houses) | 26.4 | No gain at the plaza: within the noise |
| Crowd raised to 300 | 27.9 | The same |
| Name tags and bubbles | 23.9 | No gain |
| Moving the people | 23.5 | No gain |
| Crowd and shadows both | 20.6 | So about 20 ms is the city itself: 2.2 million triangles, most of them faces nobody can see |
| Turns arriving every 3 s | 29.9, worst frame 82 | No hitch found when a turn arrives |

With every person in view (whole city) the people are 870 more draw calls and about 5 ms.

**The order of work this gives, for stage 2:**
1. **Fewer triangles in the city:** the chunks with hidden faces removed that section 5.1 already asks for. It is
   the largest cost left and it is the same in every view.
2. **A cheaper shadow read:** try the plain filter and a smaller map now that the map is drawn once, and judge the
   edge by eye. In an earlier run, before the change, neither moved the frame time.
3. **People instanced by body part**, as section 5.1 asks. It matters for the whole-city view and for large crowds.
4. **The pixel ratio** only if the first three are not enough.

**Done since, 2026-12-15 (branch `vista-3d-stage1-fixes`): the ground as faces.** The ground was 173,250 of the
real map's 186,000 boxes, twelve triangles each, though only a tile's top can be seen, and a side where the next
tile is lower. It is now one mesh of those faces alone; buildings are still whole boxes. Triangles drawn: 2.23
million down to 0.51 million. The harbour screenshot is the same before and after (compared by Claude).

| Row (one run of `causes`, after) | ms a frame | Before, from the table above |
|---|---|---|
| Plaza | 13.7, 13.4 | 24.3, 27.1 |
| Plaza, no shadows | 8.7 | 19.1 |
| Plaza, half the pixels each way | 7.6 | 16.4 |
| Plaza, crowd 0 / crowd 300 | 12.4 / 13.2 | 26.4 / 27.9 |
| Whole city | 22.1 | 38.1 |
| Whole city, no shadows | 17.9 | 24.3 |
| Turns arriving every 3 s | 15.1, worst frame 99 | 29.9, worst 82 |

So item 1 of the order above is largely done for the ground. What is left, by size: the people's draw calls in the
whole-city view (about 9 ms: 17.9 against 8.7 with shadows off in both), reading the soft shadow (about 5 ms), and
the pixels (about 6 ms at the plaza). In the hidden test browser the plaza is now above 60 frames a second on this
laptop and the whole city about 45; a visible browser will be slower, and Daniel has not yet read the figure in his.

**Done since, the same day: the people as one instanced mesh.** A person's joints are kept out of the scene and
every box of every person is drawn in one call. Draw calls with the whole city in view: 900 down to 5. Whole city,
no shadows: 17.9 ms down to 14.3; whole city with shadows: 22.1 down to 20.7; plaza: 13.5 down to 10.7 and 14.3 in
two rows of one run, so no clear change there. Three people in the harbour screenshot look the same before and
after (compared by Claude). **The studio QA's evening note** (`docs/archive/reviews/2026-12/2026-12-15_studio-qa_vista3d-evening.md`): ship
with fixes, as a preview only; the three changes can stay; the ground lost a dark hairline at tile edges; the soft
patch now sits with the city's shadows; one commoner's face is lighter after instancing, cause not known; new fault
G3, the speech bubble has no pointer; A1, B3, C1, D3, E4 and people at city zoom still open. What is left in the whole-city view is mostly reading the soft shadow (about 6 ms).

**In Daniel's own browser, the same afternoon: 60 frames a second** at turn 28, plaza view, in the top bar of his
screenshot (`docs/shots/vista3d/2026-12-15/09_owner_browser_1355_turn28_60fps.jpg`), against 18 in the morning
(`01_...18fps.jpg`). The whole day's pictures and figures are in that folder.

**Not done:** no measurement on the standard map, in Edge, or on any other machine; no profile of where the
browser's own time goes; no check with the page visible. The first run of the day (before the change, a cooler
machine) had the old plaza frame at 20 to 22 ms and "no shadows" at 6.7; those figures are not comparable with the
tables above and are kept only in this sentence.
