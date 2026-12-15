# Vista 3D: the city in blocks, in the browser

*Status: stage 1 built on branch `vista-3d` and watched by Daniel on the real map (2026-12-14: "looking really good"); stage 0: the concept picture approved by Daniel on 2026-12-15 for buildings and light only (`studio/voxels.json` → `concept.approved_for`); its palette is not yet taken into the data. Studio QA of stage 1 and the picture: `reviews/2026-12-15_studio-qa_vista3d-stage1.md` (ship with fixes, as a preview only). Frame rate on Daniel's laptop: 17 to 27 a second, against the target of 60. Handoff: `HANDOFF_2026-12-14_vista_3d.md`. Written 2026-12-14. Owner: art workstream (`static/`, `studio/`). Daniel's rulings of 2026-12-14 are in section 2 and in `DECISIONS.md` V18.*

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
| `tools/qa/shots.py`: fixed-view screenshots in headless Chrome (Playwright) | The model for `tools/qa/shots3d.py` |
| The human seat in the browser (`tools/seat_play.py`) | Stage 5: playing one house in 3D |

**The rule stays:** the view only reads the simulation (studio hard rule). The 3D page asks for the next turn the same
way the isometric page does, and no other way.

## 5. What gets built

| File | What it is |
|---|---|
| `static/vista3d.html` | The page, served at `/vista3d`, with the same URL options as `/spectate` (`speed`, `auto`, `panel`, `crowd`) |
| `static/vista3d/*.js` | City, blocks, people, camera, levels, overlay (speech bubbles and panels stay HTML on top of the 3D canvas) |
| `static/vendor/three/` | A pinned copy of Three.js (MIT), so the stream does not depend on a CDN. Listed in `CREDITS.md` |
| `studio/voxels.json` | The 3D look as data, like `world.json` is the 2D look: block size, palette, each building kind's spec, people's colours by kind |
| `tools/voxel/build_voxels.py` | The generator: building spec in, block model out (`static/voxels/<id>.json`), one per sprite id |
| `tools/voxel/voxel.py` | The gate: checks each model (section 8) and writes a contact sheet for Daniel |
| `tools/qa/shots3d.py` | Fixed 3D views for QA, comparable run to run |
| `tools/voxel/concept.py` | The stage-0 concept picture: compiles the request from `studio/voxels.json`, records the result and its spend, approves or rejects (built 2026-12-14) |
| `c1600/server/spectate.py` | Two routes: `/vista3d` and `/api/spectate/house/<id>`. Nothing else in the server changes |

### 5.1 The blocks

- **Scale (starting values, tuned in stage 1):** one picture tile is 4 by 4 blocks; a storey is 6 blocks high; a
  person is 4 blocks tall. All three are numbers in `studio/voxels.json`, never in code.
- **A building spec is a handful of fields:** footprint, storeys, wall material, wall colour, roof (clay tile, palm
  thatch, flat), balcony (none, wooden, long), door (plain, arched, great door), yard, chimney. Thatched huts, merchant
  houses, the cathedral and the bastions are all specs.
- **The materials come from the city:** coral stone, lime wash in white, ochre and blue, fired clay roof tile, dark
  almond wood for balconies and doors, cobbles, sand, sea. Sources in section 11.
- **How it is drawn:** the city is cut into chunks; each chunk is one mesh, with the faces between touching blocks
  removed (the method of the Three.js manual's "Voxel Geometry" page). People are instanced. Target: 60 frames a
  second at 1920 by 1080 on the laptop, with every house and a crowd of 100.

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
| **Gemini** | **Chat only, no keys** (Daniel, Q4). (a) Quick concept riffs before any SJinn credit is spent. (b) The second eye: Claude hands Daniel the fixed screenshots and one review prompt (kept the same every stage); Daniel pastes both into Gemini chat and pastes the answer back, and Claude files it in `docs/reviews/` | The Gemini API host answers from Daniel's laptop, but no key is used, by ruling |
| **Local model** (Qwen4 on llama.cpp) | Bulk building specs: given a kind and a short brief, it writes the spec fields under a JSON schema the server holds. Free and offline | Runs on the laptop; measured in the bake-off (pull request #75, `TOKEN_ECONOMY.md` §8 on that branch) |
| **Grok** | Daniel's concept riffs and polish in Grok chat, as today. Not needed for the 3D build | The xAI API does not answer from Daniel's laptop (TLS refused); it works from the second laptop |

**Why no model writes the blocks themselves.** Language models can write block worlds, but a benchmark of five
frontier models on Three.js block worlds (WorldBench, 2026) found that judging the code alone gave full credit for
four of five features that had been removed; only a judge that looks at rendered frames caught them. So models here
write specs and judge pictures, the generator writes the blocks, and every gate looks at screenshots, not code.

**Two traps, written down before they bite:**

1. **A Gemini key named `GOOGLE_API_KEY` in the game's `.env` would switch the game's brain to Gemini**, because the
   brain picks the first key it finds and that one comes first (`CLAUDE.md`, "Agent brain"). The studio uses no key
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
4. **Second eye:** the studio's QA (`studio/crew/qc.md`), and Gemini in its chat through Daniel (section 6), compare
   the views with the approved concept picture; the notes go in `docs/reviews/`.
5. **Daniel approves** the contact sheet and the views.
6. **Long runs:** before 3D goes on a stream, a soak test of hours (`tools/qa/soak.py`'s pattern), or the note says it
   was not run (`FX_PLAN.md` rule 5).

## 9. Stages

| Stage | What | Done when | Touches |
|---|---|---|---|
| 0. Style | One concept picture: "Cartagena de Indias, 1600, built of blocks", made on SJinn (or riffed first in Gemini chat by Daniel); palette taken from it | Daniel approves the picture | `studio/voxels.json` |
| 1. City spike | Ground from the tile map; each placement as a plain block box of its footprint and storeys, coloured by zone; box people walking home and to their errands; orbit camera; `/vista3d`. **Built 2026-12-14** (section 12) | It runs on both maps at the frame-rate floor; Daniel watches it | `static/`, two lines in `spectate.py` |
| 2. Street | The generator and the building kit (walls, roofs, balconies, doors); the follow camera (`c` key, as today); speech bubbles; day light from the turn's season | Contact sheet of all kinds approved; QA note | `static/`, `studio/`, `tools/voxel/` |
| 3. Inside | Click a building to go down; one room per kind (bodega, workshop, mill, the Cabildo, the Governor's hall); stock as crates and sacks counted from the house's inventory, cash as a chest | The room's contents match the turn log, checked by a test | The new read-only route, `static/` |
| 4. Finish | Landmarks from their own specs (cathedral, palace, customs house, bastions), the people redone from approved art (Q2), sea and smoke in 3D, the stream overlay | Soak test passed; Daniel approves it for a stream | `static/`, `studio/` |
| 5. Play | The human seat in 3D: walk your own head of house, give orders at your own desk | A seat game is played through in 3D | `tools/seat_play.py`'s page |

**Against the MVP calendar.** The feature freeze is 2026-12-24 and the release candidate 2026-12-29
(`RUN_REVIEW_2026-12-08.md`). Stages 0 and 1 change no rule and no golden figure, so they can run beside the
release work behind their own URL. Stage 2 onwards is after the release candidate unless Daniel says otherwise (Q3).

## 10. Questions for Daniel

| # | Question | Proposed | Daniel, 2026-12-14 |
|---|---|---|---|
| Q1 | After stage 1: is the 3D view a second view or the future stream view? | Second view until stage 4 passes; the isometric view stays the stream | "Yes": read as the proposal, **to confirm** |
| Q2 | Box people in 3D are drawn in code, not from character sheets (a departure from V1, for the 3D view only) | Yes | Yes, for the first look; redone from approved art before a stream |
| Q3 | Stages 0 and 1 before the freeze, the rest after the release candidate? | Yes | Yes |
| Q4 | A Gemini API key for the studio's reviewer? | Yes, with a ceiling | **No keys; chat only** |
| Q5 | Landmarks hand-shaped in MagicaVoxel or generated from specs like every other building? | Specs first | By specs, like the others |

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
- All of it is one instanced mesh: one draw call for the whole city (17,426 boxes on the standard map, counted 2026-12-14).
- The houses from `/api/spectate/state` walk home and to their errands by the same path search as `/spectate`; a
  crowd wanders; names show over people near the camera; a house's spoken line shows as a bubble for nine seconds.
- Both maps: the standard 80 by 48 city and the real plan (`--map cartagena_real`), islands, bridges and all.
- `tools/qa/shots3d.py` takes five fixed views (`all`, `plaza`, `close`, `harbour`, `street`) with the Chrome or Edge
  on the machine, headless, in software. About 10 seconds a view on the standard map, 45 on the real one.

**Seen by Daniel**, 2026-12-14, on his laptop: the real map (`--map cartagena_real`), played to turn 89 with the brain offline ("looking really good").

**Checked:** the fast test suite passes (603); `tests/test_mvp_acceptance.py` now also asks for `/vista3d` and
`/api/spectate/voxels`. Screenshots of both maps were looked at by Claude.

**Not yet, or not checked**
- **Frame rate on Daniel's laptop GPU is not measured.** The screenshots render in software, where frame rate means
  nothing. Open with `fps=1` to see it.
- Landmarks (cathedral, palace, customs house) are plain large boxes until stage 2 gives them specs.
- The wall is a low stone rim; ships are small.
- Names show through walls when the camera is near.
- When the 1586 layer changes the town, the whole city is rebuilt at once (a short pause).
- The concept picture is approved for buildings and light only (2026-12-15), and its palette is not yet taken, so every colour in `studio/voxels.json` is still a placeholder. Landmarks, the wall and harbour, poor housing and people have no approved picture.
- The people are Claude's stand-in (Q2).
- No soak test.
