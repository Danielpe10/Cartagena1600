# The view: one plan

*Status, 2026-12-17: written the day Daniel ruled that the 3D view is going to be the only view ("3d is going to
be the only view", in session; `DECISIONS.md` V19). It joins and replaces two plans: `VISTA_3D_PLAN.md` (the 3D
view, 2026-12-14) and `FX_PLAN.md` (motion, weather and sound in the isometric view, 2026-12-07). Both are kept as
records of how each thing was built, measured and reviewed; where they and this plan differ on what is open or
what comes next, this plan is the later word. Statements here about what is built were read from the code and git
on 2026-12-17 and were not tested again for this plan. Owner: art workstream (`static/`, `studio/`,
`tools/voxel/`, `tools/qa/`). Since: `vista-3d-camera` (PR #115) and `vista-3d-rulings` (PR #121) merged on 2026-12-21, and the `vista-3d-*` branches were deleted the same day, each with no commit left that was not on `main`.*

**Ruled the same day** (section 9, questions 1 to 4; Daniel: "assumptions are right"): the isometric view stays
in the repository, keeps working and keeps streaming until the 3D view passes A, B1 and C1 to C4 of section 7,
and is retired only then, on his word; the Caribbean fleet map stays 2D; the game page for a human seat is not
part of this plan until stage F. The freeze of 2026-12-24 no longer holds this plan back (Daniel, 2026-12-17:
"forget about the dec freeze gotta keep moving"): the work goes on in the order of section 7.

---

## 1. The short version

- **One view.** The city is shown in 3D blocks in the browser (`/vista3d`, Three.js), and that is the view the
  stream uses. The isometric view (`/spectate`) stops being developed today. Nothing new is built in it.
- **What the isometric view does that the 3D view does not is now a list of work**, not a second product:
  section 6. Smoke, building crews, the crowds that follow trade, boats and wakes, the notables, the panels and
  the ticker are the large ones.
- **The view only reads the simulation.** No rule and no golden figure moves for any of this.
- **Looks are approved only on Daniel's word**, from a live look. Every hand-off to him comes with a live link.
- **Six lines of work, A to F** (section 7). A and B are what stands between today and a stream in 3D.

## 2. Rulings in force

| Ruling | Daniel | Where recorded |
|---|---|---|
| 3D, boxy, in the browser on Three.js, not Godot | 2026-12-14 | `DECISIONS.md` V18 |
| **The 3D view is going to be the only view** | 2026-12-17 | `DECISIONS.md` V19 |
| Box people drawn in code are a stand-in; redone from approved art before a stream | 2026-12-14 | `VISTA_3D_PLAN.md` §2 |
| Gemini in its chat only, no keys; landmarks by specs, not hand-shaped | 2026-12-14 | the same |
| Shapes are made in the browser from specs in `studio/voxels.json` ("go with the mix") | 2026-12-15 | `VISTA_3D_PLAN.md` §9 |
| A dated record of pictures and figures for every visual or performance change | 2026-12-15 | `docs/shots/vista3d/` |
| The concept picture is approved for buildings, light and ground tone only | 2026-12-15 | `studio/voxels.json` `concept.approved_for` |
| Two lights, dry and rainy, very different; not four seasons | 2026-12-16 | `light.seasons_about` |
| The follow camera glides to the next speaker; one voice a turn; bubbles and name tags are for developers | 2026-12-16 | `HANDOFF_2026-12-17_vista_3d.md` §5 |
| Palette from the concept approved; step 2.4 approved as built | 2026-12-16 | `concept.palette_taken` |
| Shadows warm and crisp, and the dry light that came with them | 2026-12-17 | `light.seasons_about` |
| Palette measured again under that light (tile, plaza, market) | 2026-12-17 | `concept.palette_refit` |
| **Streets, gates and avenues are packed earth; the plaza keeps the cream.** This overrules "street one cream with the plaza" of the same morning and departs from the concept picture | 2026-12-17 | `concept.dirt_streets` |
| The rainy light: overcast, faint shadows, a nearer haze | 2026-12-17 | `light.seasons_about` |
| Darkened corners where a wall meets the ground | 2026-12-17 | `light.corners` |
| The sea's edge: shallows, foam, a swell | 2026-12-17 | `weather.sea` |
| Left as they are ("all okey"): the sea's strong blue under the rainy light; foam that never leaves the inside corners of the shore; shallows and foam along the wooden bridge; the bare plot's colour beside the earth streets | 2026-12-17 | here |
| Sound: do not wear out the approved music; common sounds are fine; wind and waves separate the songs; do not clutter | 2026-12-06, 2026-12-07 | `FX_PLAN.md`, rules and "The music, traced" |
| `fx=0` keeps the short sounds exactly as they were before places | 2026-12-14 | `FX_PLAN.md` stage 3 |
| **The people (B1):** the governor navy, the landowner's breeches grey, the smuggler's hat olive (changed in `people` the same day); enslaved Africans may look enslaved, with free working men of colour (libertos) beside them. The first people concept rejected on studio QA's REDO; a second, a line-up of every kind, sent | 2026-12-18 | `concept_people.about`, `docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-people-concept.md` |
| **The people's line-up approved with QA's notes**; the governor's breeches and hat navy, the trader's hat plum, the merchant's breeches navy, a brown cap for the townsman (changed in `people`); María Mulata, the 2D notable, to be made in blocks too ("we're only missing her") | 2026-12-18 | `concept_people.approved_for`, `concept_maria` |
| **María Mulata's concept approved with fixes**: papaya, not watermelon; no teeth showing, the line-up's closed smile; the jug at her hip; a white dress; her own skin; hair in a bun. Her 2D sprite and stall keep the watermelon for now (Daniel: "3D only for now") | 2026-12-18 | `concept_maria.approved_for` |
| **María's basket rests on a white cloth pad**, not on her hair (dark hair under the basket read as a visor): "the cloth pad is fine, keep it" | 2026-12-18 | `people.maria_mulata.pad` |
| **María in blocks keeps nine colours** (skin, dress and pad, hair, coral, basket, papaya flesh and skin, flowers, jug), not the five or six of her concept's notes: "nine colours ok"; her branch merged into `vista-3d-camera` | 2026-12-19 | `people.maria_mulata` |
| **The ruins darkened toward soot** (studio QA's finding 4: the pale blue ruins read clean): "darken the ruins toward soot"; a ruin's walls go 0.7 of the way to soot (were 0.35); with the grime its lower wall is about 0.75, short of a burnt house's 0.85, while its smoked upper part and charred top are as dark or darker. *Superseded the same day by the row below: `burn.was` now names the plain wall's share of the house colour (0.6).* **Studio QA 2026-12-19: SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-ruins-soot-maria-merge.md`) | 2026-12-19 | `props.ruin.burn.was` |
| **The ruins' burn marks brought back from the house colour**: every share of the way to soot is read from the house's own colour, not from a colour already darkened (studio QA, 2026-12-19: the marks had half their contrast). The plain wall 0.6, patches 0.75, the smoked upper part 0.82, the fire's mark over a window 0.95, the broken top at soot; on a pale wall the top against the wall about 2.3:1 (2.5:1 before the darkening, 1.6:1 at 0.7). The trade: the plain wall is lighter than the approved 0.75, the ruin as a whole about 0.76 of the way to soot; the contact sheet's ruins with no house colour went dark too. **Studio QA 2026-12-19: SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-ruins-marks.md`) | 2026-12-19 | `props.ruin.burn` |
| **The fire's mark over a ruin's window kept apart from the hole**: at 0.95 it ran into the black window hole and read as a taller window (studio QA's observation 3). Daniel: lighten it to 0.85; the recheck (`docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-ruins-lick.md`, SHIP WITH FIXES) found the mark then lost on the two-thirds of windows on the smoked upper part, and no single share mends it. Built from its option (b): back at 0.95, with half a block of plain wall between the hole and the mark (`lick_gap`). **Rechecked 2026-12-21, SHIP** (`-ruins-lick-r2.md`): all 60 windows read as hole and mark apart | 2026-12-21 | `props.ruin.burn.lick`, `lick_gap` |
| **The ruins and burnt houses approved from a live look** ("Ruins look very good now along with burnt houses"); the window fire mark's shape left as it is | 2026-12-21 | `props.ruin`, `kit.scorched` |
| **The wounded cathedral of 1586 burnt too** ("only cathedral looks weird, with big hole but almost intact in colour"): every colour of it 0.65 of the way to soot, its tiles 0.75, the broken wall's steps charred | 2026-12-21 | `props.cathedral.burnt` |
| **B3, the colour rulings**: ochre and rose walls, both; white and blue walls, both; the trees stand out from the garden ground (leaves `#55893c` → `#2f5e2a`, 1.09:1 → about 2:1 on gardens); stalls in thatch or cloth, both (`thatch_share` 0.35) | 2026-12-21 | `trees.leaves`, `props.stall.thatch_share` |
| **The moon throws only a faint shadow** ("only problem I see now is shadows at midnight"): the sun's shadow fades to 0.25 of its strength as night falls. Studio QA 2026-12-21 (`docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-rulings.md`): at 0.25 the stalls' and props' shadows are gone at midnight, not faint (people keep their blob shadows); about 0.5 would keep a faint one. Daniel saw it live at 0.25 and approved it | 2026-12-21 | `weather.night.shadow` |
| **Today's changes approved from a live look** (the burnt cathedral, B3, the night shadows: "looking really good"); **C3's whole-city shadows kept as built**, the 2048 map at the farthest ("shadows are good too") | 2026-12-21 | `light.shadows` |
| **The Cross of Burgundy everywhere** ("need cross burgundy everywhere"): every flag of Spain is the red saltire on white; the pirate keeps black. Done in the 3D view the same day (the galleons were red, yellow, red). In the 2D art only `static/ships/galeon.png` still flies red, yellow, red: a redraw by the art pipeline (Daniel's polish) | 2026-12-18 | `studio/voxels.json` `ships.about`; `docs/shots/vista3d/2026-12-18/README.md` |
| **The three B2 concept pictures approved as targets, with studio QA's notes** (`art_raw/concept/landmarks_concept_1.jpg`, `harbour_concept_1.jpg`, `poor_concept_1.jpg`; `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-b2-concepts.md`): "yes approve all three". What each is a target for, and what not, is in its `approved_for` | 2026-12-21 | `concept_landmarks`, `concept_harbour`, `concept_poor` |
| **The 1586 start is the one that counts**: "don't worry about 1600 start we should only be focusing on 1585 start as is only real start right now". The 1600 layer's full stone rings are left as they are; the wall is judged on the 1586 start, where it rises stretch by stretch as the simulation builds it (E31), and a piece still going up is drawn cut down, as the 2D view draws it | 2026-12-21 | `props.bastion.works_frac`; `worksFrac`, `risingCut` |
| **The plaza's fountain stays** (studio QA noted that Cartagena in 1600 drank from cisterns and water carriers): "keep fountain" | 2026-12-21 | `props.fountain` |
| **The landmarks keep their places on the map and fit their plots** ("make sure landmark still fit plaza and it's organised"). Checked the same day against the map (`logs/b2/plaza_fit.png`, not kept): the cathedral on the plaza's west side (11x8), the palace (9x4) and the town hall (8x4) side by side on the north side, the fountain in the plaza: the concept's arrangement. The customs house stands on its own Plaza de la Aduana toward the harbour, as in the city, not at the Plaza Mayor's corner as the concept draws it; it takes the concept's look, not its place. The cathedral is built within its plot (the concept's nave is 2.5:1, the plot 1.4:1) | 2026-12-21 | here |
| **Each named head wears one accent** (studio QA of B1: 23 merchant heads alike): "add accents"; a broad hat band or a sash at the waist, colour and place by the name's hash, heads only, never the crowd; the governor has none | 2026-12-21 | `people.accent` |
| **Block grain on stone, coral and trim** ("concept cathedral really beautiful but right now on 3d looking bland": "approved"): every stone of a stone face a shade lighter or darker, two blocks long in a running bond, strength 0.11; lime-washed walls, roofs, wood and ground stay flat; the dry sky's light raised 0.88 → 1.02 so shaded faces keep their colour. No measurable frame cost | 2026-12-21 | `light.grain`, `light.seasons.dry.sky_power` |
| **The 1600 cathedral in coral** ("coral is fine"), replacing the ochre ruled 2026-12-16 from the 2D art for this cathedral only; with a lower side aisle under a lean-to, wide arches on the tower's bell stage, and the light pole-and-plank scaffold (a heavy braced frame was tried: "scaffold looks weird now it was better before") | 2026-12-21 | `props.cathedral`, the `catedral_sin_torre` rule |
| **Crosses read upright**: the bar raised on every cross (from above, a bar at the middle read as a cross upside down), and the town hall's cross turned to stand in its bell gable ("cross seems like it goes in other direction as of building facade") | 2026-12-21 | `crossAt` in `static/vista3d/main.js` |

## 3. Rules

From both plans; each still holds.

1. **The view only reads the simulation** (studio hard rule). It asks for the next turn the one way the
   isometric page does, and no other.
2. **Motion that means something comes first.** Where a sight or sound can come from the turn log, it does:
   smoke where something was made, a crowd where trade is high, a salute when a fleet comes home. Decoration
   (wind, clouds, glints, swell) is the backdrop.
3. **Sound is sparse.** A quiet bed, plus events, one at a time. The approved music rests; it never plays wall to
   wall.
4. **Anything that keeps time runs on the audio clock**, never on a JavaScript timer.
5. **Anything meant to run for hours is tested for hours**, or the note says it was not.
6. **Every effect can be switched off from the URL**, for OBS, for QA and for a before-and-after picture.
7. **The look is data.** Colours, sizes, strengths and speeds are in `studio/voxels.json`, never in code.
   That file is written whole by scripts (`json.dumps(..., indent=2, ensure_ascii=False)` and a final newline).
8. **Models write specs and judge pictures; code writes the blocks; every gate looks at pictures, not code.**
9. **A new piece of art follows the studio's flow** (`studio/README.md`). No copies of other games' art.
10. **Review agents report and never fix.** Colours and looks are approved by Daniel alone.
11. **Nothing private in anything committed.**

## 4. What it is made of

| Part | File | State |
|---|---|---|
| The page | `static/vista3d.html`, served at `/vista3d` | Built |
| The city, people, camera, light, weather, sea | `static/vista3d/main.js` (one file, about 3,900 lines) | Built |
| Three.js 0.187.0, pinned | `static/vendor/three/` | Built |
| The look as data | `studio/voxels.json`, served at `/api/spectate/voxels` | Built |
| Sound | `static/music.js`, `static/ambience.js`, `static/sfx/`, `static/music/` (shared with the isometric page) | Built |
| What the page reads | `/api/spectate/map`, `/state`, `/thoughts`, `/step`, `/voxels`, `/stages` in `c1600/server/spectate.py` | Built |
| The inside of a house | `/api/spectate/house/<id>`, read-only; `/vista3d?room=<id>` | Built 2026-12-21 (D): the route and the rooms |
| The gate on the look data, and the contact sheet | `tools/voxel/voxel.py check`, `sheet`; `/vista3d?sheet=N` (31 pages) | Built |
| Fixed pictures, in software | `tools/qa/shots3d.py` | Built; always asks for the dry light |
| Frame time on the graphics chip | `tools/qa/fps3d.mjs` (sets `quick`, `compare`, `causes`, `corners`, `sea`) | Built |
| The concept picture's request and record | `tools/voxel/concept.py` | Built; its `approve` step fails on Python 3.9 |
| The isometric page | `static/spectate.html`, `/spectate`, `studio/world.json`, the sprite sheets, `tools/qa/shots.py`, `tools/qa/soak.py` | Built; frozen today. Building heights in 3D are still read from its sprites (section 9, question 5) |

**Levels.** The Caribbean (fleets, routes; exists in 2D), the city, the street (the follow camera), inside a
building (not built).

## 5. Where the 3D view stands

Built and approved by Daniel unless the row says otherwise; brought up to date 2026-12-22 (it had stood since
2026-12-17). The detail of each is in section 7, in `VISTA_3D_PLAN.md` §9, §12 and §13 and in the dated folders of
`docs/shots/vista3d/`.

| What | State |
|---|---|
| Ground from the map's tiles; both maps; the 1586 layer | Built. A redraw writes only the tiles that changed |
| House kit: walls by kind, doors, windows on every wall, balconies, wings, chimneys, three roof shades | Built, step 2.4 approved. Open: houses against the cathedral's long sides; roofs that meet |
| Ruins, works, rubble, scaffolds | Built. Since 2026-12-18 a ruin, works or burnt house takes its building's colour (B4) |
| Landmarks, wall, bastions, gates, harbour, shipyard, small things | Second cuts of the landmarks, the wall and harbour and the poor housing built 2026-12-21 against three approved pictures (B2); the ruins and burnt houses approved from a live look the same day |
| Stalls, sacks, fountain, lanterns, trees | Built |
| People: block figures by kind from the approved line-up, walking home and to their errands, a wandering crowd | Built 2026-12-21 (B1); María Mulata from her own approved concept; an accent on each named head. Faces (eyes, brows, a nose, a mouth, beards by kind) built 2026-12-22, through studio QA; 2 to 5 ms a frame uncapped (B1); waiting for Daniel's look |
| Rooms and halls: a house's works and bodega, the Cabildo, the Governor's hall | Built 2026-12-21 (D), read-only from the turn log |
| Animals, trades, and the sounds that go with them | Built 2026-12-21 and 2026-12-22 (E); E is complete |
| A human seat at a desk over the 3D view (`/play3d`) | Built 2026-12-22 (F); a seat game played through |
| Camera: orbit, whole city, plaza, follow (`c`, `?follow=1`) | Built. The three items open on 2026-12-17 (no line-of-sight check, bubbles not kept apart, right-drag springing back while following) were built 2026-12-18 (B5, section 7) |
| Name tags and speech bubbles | Built; for developers |
| Light: dry and rainy, warm crisp shadows drawn once, darkened corners | Built and approved, 2026-12-17 |
| Colours: the concept's palette, measured again; earth streets | Built and approved, 2026-12-17. B3 ruled 2026-12-21 (both, both, trees stand out, both) |
| Weather: wind, cloud shadows, rain streaks and splashes, the crowd going in under rain | Built (ported from the isometric view) |
| Night: blue light, lit windows, lanterns and torches | Built (ported) |
| Sea: glints, ships that ride the swell, shallows, foam, swell | Built; the edge approved 2026-12-17 |
| Sound: the ambience, the town's music, louder near harbour and market | Built (ported). Open: whether "no spanish music" meant the music was missing |
| Top line and key help | Built; one line, not the isometric page's panels |
| Frame time | The floor is 30 frames a second (C1). Every view holds the screen's 60 on the laptop's AMD chip in a visible window, in Chrome and Edge, on the 1586 start and the standard map (C5, 2026-12-21). The three-hour soak (C4, run 4): the screen's 60 in every shown minute after the first ten, no error, the page's memory flat; the server's grows 1.2 MB a turn; a window minimised or covered slows the music and stops the game. OBS and a second machine not read |
| Studio QA | Each step reviewed before Daniel's look; the notes are in `docs/archive/reviews/2026-12/`, the last `2026-12-22_studio-qa_vista3d-faces.md`. The earth streets were not reviewed |

## 6. What the isometric view does that the 3D view does not

This is the list the ruling of 2026-12-17 turns into work. "In 3D" was read from `static/vista3d/main.js` on
2026-12-17 by searching for each thing; nothing was run to prove a thing absent.

| What the isometric view has | Built there in | In 3D | Line of work |
|---|---|---|---|
| Top bar with the city's figures (people, contentment, treasury, tax, sea), the turn bar and the week | the page | One line: year, turn, people, houses | A1 |
| Side panel: the thought feed, the list of deals | the page | No | A1 |
| Bottom ticker: prices and news | the page | No | A1 |
| Floating money numbers over trades | the page | No | A1 |
| The notables (named townsfolk with a day's round and spoken lines) | the page, `MAP.notables` | No | A2 |
| Smoke where something was made over a fire; smouldering ruins | `FX_PLAN.md` stage 2 | No | A3 |
| Building crews: dust, hammer blows, chips, only where a work went forward | stage 2 | No | A3 |
| Crowds that follow the city: market full when trade is high, the wharf when fleets come home, fewer out at night, fewer when the town is unhappy | stage 2 | Only the rain sends people in. The crowd wanders near home | A4 |
| Small boats crossing the bay; a ship sailing in when fleets come home; moorings at night and in rain; lanterns | stage 2 | Ships stand and ride the swell; none moves | A5 |
| Wakes behind anything that moves; rings where rain lands on the sea | stage 2 | No wakes. Splashes on the ground, not on the sea | A5 |
| Surf: crests running in to the land | stage 2 | Replaced by the foam line of 2026-12-17; not rougher in wind | done, see A5 |
| A salute of three guns when a ship comes in; the rigging's creak near the harbour | stage 3 | Built (A6, 2026-12-17): she fires as she comes in, from her side; the creak as before | A6, to be heard |
| Short sounds placed left or right by where their place lies in the picture | stage 3 | Built (A6, 2026-12-17): harbour, market and the saluting ship each given a side | A6, to be heard |
| The sound map (`?sounds=1`, key `n`) | stage 3 | Built (A6, 2026-12-17), in English as the isometric page's | A6 |
| One switch for every effect (`fx=0`) | rule 6 | Built (A7, 2026-12-17), beside the separate switches; night keeps its lights (question 12) | A7 |
| A fixed camera from the URL (`cam`) | the page | `view=`, `shot=`, `follow=1` | done |
| The Caribbean fleet map | the game page | Not part of the 3D page | question 2 |

Never built in either view, carried over from `FX_PLAN.md` (carts, hammers near a works, the crier's drum and the mixer's `sfx`
built in E, 2026-12-21; the market's murmur, a dog and the crier's voice on 2026-12-22):
music cues for festivals (the fleet's built in E; the simulation has no festivals); long shadows at sunset; roofs that darken in the wet; people out on the piers (the piers are not
walkable ground in the map); the notables' lines taking notice of the hour. Its stage 5, the animals and the
trades, was built in E (2026-12-21).

## 7. The work, in order

Each item is built, shown to studio QA, then to Daniel with a live link, before the next. An item is done when
its "done when" holds and the day's folder in `docs/shots/vista3d/` has its pictures and figures.

### A. The 3D view does what the isometric view does

Done and approved 2026-12-17: A1 (`vista-3d-screen`), A3 with the 1586 layer's burnt, ruined and unfinished
houses (`vista-3d-smoke-crews`), A4 (`vista-3d-crowds`), A2 (`vista-3d-notables`), A5 (`vista-3d-boats`). Pictures and figures:
`docs/shots/vista3d/2026-12-17/`. Built 2026-12-17, waiting for Daniel to listen and look: A6 (`vista-3d-sound`)
and A7 (`vista-3d-fx`). All seven went through studio QA the same evening (three notes in `docs/archive/reviews/`,
`2026-12-17_studio-qa_vista3d-a*.md`, all SHIP WITH FIXES); A6's and A7's fixes and the plainly broken ones of A1 to
A3 are made (`vista-3d-qa-fixes`); what is left is listed at the end of the day's record.

| # | What | Done when |
|---|---|---|
| A1 | **The screen.** The city's figures, the turn and the week; the thought feed; deals; the ticker; money numbers. In Spanish, no raw ids, readable at 1920 by 1080 (checklist F and G) | A viewer learns from the 3D page everything the isometric page told them; `panel=0` still clears it for OBS |
| A2 | **The notables**, with their rounds and their lines; a line takes notice of the hour | They walk and speak in 3D; no daytime line at night |
| A3 | **Smoke and crews.** Plumes from the houses the server already lists each turn; smouldering ruins on the 1586 layer; dust and hammer blows at the works the server lists as busy | Seen on the 1586 layer from turn 2; none from a building being rebuilt; none at night for the crews |
| A4 | **Crowds that follow the city**, from the three figures the server already sends (market, wharf, contentment), and fewer out at night | Market fuller on a busy turn, thinner streets when gloomy, visibly fewer at night; nobody on water or roofs |
| A5 | **Boats.** Small boats crossing the bay, a ship sailing in when fleets come home, moorings at night and in rain, lanterns, wakes, rain on the sea | No boat on land, through a pier or another boat; the galleon arrives bow first |
| A6 | **Sound by place and event.** Left and right by place; the salute when the ship of A5 comes in; the sound map | Daniel hears where a sound comes from; the one-hour soak is run on the remade creak and salute, in a real browser |
| A7 | **One switch for all effects** (`fx=0`), beside the separate ones | A picture with `fx=0` shows the bare city |

### B. The look is fit for a stream

| # | What | Needs |
|---|---|---|
| B1 | **The people from approved art**: proportions, dress and colours by kind, named heads told apart, readable from the whole-city view | A concept picture of the people, a paid run that Daniel starts (question 6). **Daniel, 2026-12-18: start it.** The request is prepared (`concept.py people emit`, `studio/README.md` of that day); it is sent from a session with the SJinn connector. **María Mulata built in blocks 2026-12-18** (branch `vista-3d-maria`, `makeSeller` in `static/vista3d/main.js`, `people.maria_mulata` in `studio/voxels.json`) from her concept and its fixes; the basket rests on a white cloth pad, as dark hair under it read as a visor. **Studio QA 2026-12-18** (`docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-maria-blocks.md`) and its recheck (`-maria-blocks-recheck.md`): SHIP. Nine colours accepted and merged into `vista-3d-camera` 2026-12-19 **Built 2026-12-21** (`vista-3d-people`, `makeFigure`): the eight kinds from the approved line-up and nine townsfolk in the crowd (`people.crowd`); frame time unchanged (7.9 ms against 8.1). Studio QA (`docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-people-b1.md`): SHIP WITH FIXES, fixed, re-check SHIP. Named heads told apart by an accent each (`people.accent`, Daniel 2026-12-21): close up and in the follow view; from the plaza view and farther the name tags tell them apart (studio QA, `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-accents.md`). **Faces built 2026-12-22** (Daniel: "but people dont have faces yet"; "yes start the faces"; `addFace` in `static/vista3d/main.js`, `people.face` in `studio/voxels.json`): the approved line-up's eyes, brows, a nose and a mouth on every head, beards by kind picked by the name, a closed smile on María and the women who sell; Doña Dhyna Luna and her two pupils have looks of their own (they walked as grown vecinos), she with round spectacles. `?faces=0` turns them off. Studio QA (`docs/archive/reviews/2026-12/2026-12-22_studio-qa_vista3d-faces.md`): AMBER (Doña Dhyna Luna wore her stand-in's goatee; mouths lost on the darkest skin; the moustache split by the nose read as a second pair of eyes; the ruff hid the governor's beard), all fixed; re-check GREEN for the look, and its three small notes fixed too (a red beard goes red-brown, no ruff showing between mouth and beard, a bun for Doña Dhyna and long hair for the girls, as the line-up drew the girl). **Frame cost, 2026-12-22** (`fps3d.mjs` set `faces`, two runs, a hidden browser with no frame cap on the AMD chip, 136 people): the faces are about 1,000 more boxes (3,529 against 2,502, 41% more), still one draw; the plaza 13 to 17 ms against 11 to 12, close up 13 to 14 against 9, the whole city 18 to 20 against 15 to 18. Of that, moving the extra boxes each frame is 0.35 ms (timed in the page); the rest is within the noise between runs. Well inside the floor of 30 frames a second; if a visible reading ever needs it, the faces can be drawn only near the eye |
| B2 | **Landmarks, the wall and harbour, poor housing**: second cuts against an approved picture each | The same, one picture each. **The three pictures approved as targets 2026-12-21** (rulings above; `concept_landmarks`, `concept_harbour`, `concept_poor`). **Landmarks' second cut built 2026-12-21** (the cathedral, palace and customs house; studio QA `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-landmarks-b2.md`). **The wall's second cut built 2026-12-21**: the wall along its line in the concept's section, pointed bastions on its corners, open at the gates; the quay sheds under a gable (studio QA `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-harbour-wall-b2.md`). On the 1586 start (the one that counts, ruling above) a wall piece still going up is drawn cut down to its stage's share, as the 2D view; the Caleta breastwork standing off the line is the history's. Left for Daniel: the sheds' length and the quay's cargo (map data). **Poor housing's second cut built 2026-12-21**: the bohío as its own shape (`props.hut`), daub or cane walls under a hipped or gabled thatch, a door and shutter, a picketed yard all round with a gate, pots and a hen, a clay stove under a lean-to that glows at night, a papaya or plantain; each hut varies its roof, wall height and tone (studio QA `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-poor-b2.md`). **Wells and hammocks built 2026-12-23** (`hutWell`, `hammockAt`; `props.hut.well_share`, `well`, `hammock`): the side yard behind a hut holds its plant as before, or else the concept's well (a square curb of grey stones round a dark mouth, two posts, a windlass, a little plank roof) or a hammock of cotton slung between two posts above the fence, a coloured band at each end; of the 91 huts with a side yard on the 1586 start, 61 plants, 12 wells, 18 hammocks; 336 boxes more in a city of 28,076. Studio QA (`docs/archive/reviews/2026-12/2026-12-23_studio-qa_vista3d-poor-wells.md`): SHIP WITH FIXES (the hammock hid under the fence and its post stood in a picket; the well's bright water read as a basin), fixed; first re-check found the raised hammock's cloth floating apart, fixed; second re-check SHIP. Left: doors facing the street (every building in the 3D view faces one way, the view's convention) and a yard for the long choza (its plot is one tile wide) |
| B3 | **The rulings still open on colour**: ochre and rose walls; white and blue walls; leaves against garden ground; thatch or cloth on the stalls | Daniel's word, from a live look. **Ruled 2026-12-21**: both, both, trees stand out, both (rulings above); built on `vista-3d-rulings` |
| B4 | **Kit leftovers**: houses against the cathedral's long sides; roofs that meet; a ruin or works that takes after its building | Built 2026-12-18 (`vista-3d-camera`; `docs/shots/vista3d/2026-12-18/`): houses stand farther in on shared sides; ruins, works and burnt houses take their building's colour. The cathedral's houses stand across a 1.3-tile street on the map: not changed. **Studio QA 2026-12-18** (`docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-b4-b5-b7.md`, SHIP WITH FIXES): the burnt houses read sound again; fixed 2026-12-19 (soot 0.85, a near-black roof). The pale blue ruins (finding 4): Daniel, 2026-12-19, "darken the ruins toward soot"; burn 0.35 → 0.7; studio QA 2026-12-19: SHIP. **Rechecked 2026-12-19, SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-b4-b5-b7-recheck.md`). |
| B5 | **Camera**: a line-of-sight check for the follow camera; bubbles kept apart; right-drag while following | Built 2026-12-18 (`vista-3d-camera`; `docs/shots/vista3d/2026-12-18/`): the eye swings round a hidden speaker, right-drag is off while following; bubbles kept apart 2026-12-17. **Studio QA 2026-12-18** (same note, SHIP WITH FIXES): the eye kept every rise and climbed to about 56 degrees in four minutes; fixed 2026-12-19, it settles back to the street (28 degrees on average over four minutes, the street's own 26). The help line says right-drag does nothing while following. **Rechecked 2026-12-19, SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-b4-b5-b7-recheck.md`, `..._b5-recheck-2.md`). |
| B6 | **The whole contact sheet** rendered under today's light and colours, to QA, then to Daniel | Rendered and through QA 2026-12-18 (`docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-sheet.md`, SHIP WITH FIXES; the four first fixes made; `docs/shots/vista3d/2026-12-18/sheet_fixed/`). Waiting for Daniel's look |
| B7 | **Light and weather not built in either view**: long shadows at sunset; roofs that darken in the wet; the dry-to-rainy ease watched | Built 2026-12-18 (`vista-3d-camera`; `docs/shots/vista3d/2026-12-18/`): the sun sinks and warms over the evening, the shadow drawn again in 6 steps; roofs and earth darken under rain and dry after; the ease watched (it happens at the turn's start, in the dark). **Studio QA 2026-12-18** (same note, SHIP WITH FIXES); fixed 2026-12-19: 30 sunset steps, not 6 (no frame over 17 ms in the whole-city view); a squall half as hard as the hardest soaks the town and it dries over 30 s, seen drying after the rain; the patache and the balandra fly the Cross of Burgundy too. **Rechecked 2026-12-19, SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-b4-b5-b7-recheck.md`). |

### C. It runs well on the machine that streams

| # | What |
|---|---|
| C1 | **Set the floor** (question 7) and read the frame time on the streaming machine, at 1920 by 1080, in a visible browser. Nothing has been seen on a real graphics chip: the 8192 shadow map, the corners, the sea's edge. **Read 2026-12-18 on the laptop (`docs/shots/vista3d/2026-12-18/`, C1):** the floor of 30 holds in every view on its own AMD chip (the whole city 35 to 40, the rest about 60); every view 60 on the NVIDIA chip with its own screen; the 1586 layer stalls 130 to 200 ms once a turn (mended in C2). OBS and another streaming machine not read |
| C2 | **Fewer triangles in the buildings**: they are still whole boxes, about a million triangles on the real map; the ground is already faces only. **Done 2026-12-18 (`docs/shots/vista3d/2026-12-18/`, C2):** the ground's tiles merged into faces of up to 16 by 16 (179,000 faces to 8,800), its shade per tile kept in a small picture; the buildings' hidden faces dropped (a quarter) and the rest drawn only when they face the eye and are in view. The whole city 341,000 triangles a frame, not 1.08 million (the plaza 128,000): 48 frames a second on the AMD chip with turns arriving (35 before) on the 1600 layer, 54 (40) on 1586. The picture is the same within the measure's noise. The 1586 hitch mended with it: a redraw is spread over seven to nine frames, keeps its shaders, the bay and the ground's faces when they did not change; the worst frame with turns arriving 25 to 37 ms in every view but the whole city (71), from 130 to 200. **Studio QA 2026-12-18** (`docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-c2-c3.md`, SHIP WITH FIXES): the picture unchanged; the plumes and crews were placed in one frame after a 1586 redraw. Fixed 2026-12-19: placed over frames; the worst frame over a fresh 1586 run's first 15 turns 67 ms (the review's 84 and 100). Left: one step of the bay's rebuild, up to 65 ms, when the shore changes. `cull=0` described as it is. **Rechecked 2026-12-19, SHIP** (`docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-c2-recheck-3.md`): the bay is made on the side, cut by time, and the boats and ships are kept across a rebuild; from turn 2 of a fresh 1586 run no frame over 34 ms in the review's runs. Left: one frame of 83 to 100 ms at turn 1 (also before; cause not found). **Traced 2026-12-24** (a fresh page on the recorded 1586 run, each shader program logged with the frame it was built in): the first frames built shaders as they first drew a thing. three.js draws the sun's shadow before it counts the scene's lights, so at the first frame it built the shadow's shaders as for a scene with no light and at the second built them again (92 to 159 ms); the smoke's blocks, made in the first frame but drawn only once there is smoke, built theirs in the third (59 to 70 ms); the rain's at the first rain (19 to 52 ms). Now every shader of the scene is built before the first frame, side by side (`renderer.compileAsync`, which counts the lights first), and once more in the background after it; none of the three is built in a frame of its own (one of about 20 ms is left near frame 25). The first frame itself, which makes the crowd, the animals and the trades (400 to 700 ms in the test browser), is the page's loading, before anything moves. **The boats' way across the bay** (`seaSearch`, breadth-first over the whole map) took up to 76 ms in a frame all through a run, 9 of 46 searches in a minute over 10 ms: it made two arrays of the map's size each time. They are kept now, a tile counted seen by the search's number, in the same order of search: the same path on all 49 searches of a run, both computed; the longest 68 ms to 32, the 90th percentile 22 to 12. |
| C3 | **The whole-city view**, which is the slow one (about 30 frames a second on an integrated chip). **Done 2026-12-18 (`docs/shots/vista3d/2026-12-18/`, C3):** after C2 its cost was the shadow's 8192 map read from far off (four to six texels a pixel); smaller maps (4096, 2048) are kept beside it and each frame uses the smallest whose texel is no wider than 1.3 pixels (`?sfar=0`: one map). The whole city holds 60 on the laptop's AMD chip on both layers, paused or with turns arriving (35 in C1, 48 in C2); the near views keep the 8192 map and look the same. Left: one frame of 50 to 70 ms a turn in some views. **Traced and mostly mended 2026-12-23** (a fresh 1586 run with turns every 3 s, a test copy of the page timing each part of a frame and the work between frames): the long frame at most turns was not the redraw but the animals and the trades, made again from nothing at every change of the map (`spawnAnimals` 115 to 400 ms in one frame, `spawnTrades` 11 to 38), which also sent every dog, hen, crier and bread woman back to their first spot once a turn. They are now made again only when what places them changes (`animalKey`, `tradeKey`: the landmarks, the piers, the slaughterhouse, the stalls, the harbour's water); otherwise they stay, and one a new building stands on steps to the nearest open tile (`keepAnimals`, `keepTrades`; across 13 map changes none moved more than 0.8 tile). Each turn's worst frame: median 213 ms before, 64 after; turns with a frame over 100 ms, 40 of 50 before, 2 of 44 after. The city's faces are also cut by time now (`scale.redraw_ms`, 10), not in two halves of 40 to 75 ms; replayed on the recorded 1586 run, the frames a redraw step held fell (10 against 38, 46 against 59), within the noise for each turn's worst. **The frame after a redraw mended 2026-12-23** (the replayed 1586 run, a test copy of the page waiting on the chip after each part of that frame): the shadow drawn again whole took 1 ms; the time was the new faces sent to the graphics chip all at once in the first frame that drew them, about 17 MB, 12 to 83 ms, and the line-of-sight grid and the dark corners' map made in the frame of the swap (6 to 52 ms). Now the city keeps two sets of buffers, the one drawn and the other, which a redraw fills and sends over five frames, `scale.upload_mb` (4) at a time, before the two change places in one frame (`citySets`, `cityUpload`); a set is made a fifth larger than it needs, and the second is made at the first build, so no redraw sends one whole. The sight grid is cut by time (`sightMaker`), and the corners' map is drawn and sent in frames of its own. The frame after the swap waits 1 ms on the chip, not 12 to 83. Each step of a redraw timed by the frame it held, page on `main` against the new one, on fresh replays: the longest step of each redraw, median 111 and 76 ms before, 46 and 46 after; the swap's frame, median 107 and 73 before, 18 and 21 after. The city drawn alone after 20 redraws, flat and by its normals from three eyes, matched a fresh page on the same map pixel for pixel. **The redraw's other long steps cut by time 2026-12-23**: the tile and walk grids are made aside and put in place whole (`tileMaker`); the ground's preparation yields and writes nothing before its last step (`groundMaker`; most turns it finds no tile changed); the buildings' boxes are made between yields (`cityStartMaker`, `placementsMaker`), and while they are not whole nothing places animals or trades from them, the lamps keep their old mesh, the ships and trees sway on from the lists their mesh was made from (`moverSrc`), and the caches of cluttered and crowned tiles wait for the boxes to be whole (`boxesGen`; keyed on the map's revision, they were read in the frames between the new map and its boxes and kept the old ones a turn). Each step's held frame, the page on `main` against this one, two pairs on fresh replays: the buildings' boxes, median 93 and 99 ms to 37 and 34; the ground 66 and 77 to 42 and 36; the walk grid 45 and 51 to 38 and 34 (the test browser's ordinary frame is 30 to 40 ms). Each redraw's longest step, median 97 and 99 to 75 and 90: it is now the first picture after the swap, about 60 ms on both pages, of which the page's own work is about 25 (left; one frame of 623 ms once, cause not found). **A town announced during a redraw was dropped** (`reloadMap` returned while one was running): the view stayed a turn behind, or for good once the turns stopped; on `main` the city after the 20 turns of the recorded run differed from a fresh page's on the same map (30,175 boxes against 30,001). Now it is drawn after the one in hand (`mapWant`, at most two more); after the 20 turns every box, lamp, moving box, the tile, walk and ground grids and the city's pixels match a fresh page's, in two runs. **The first picture after the swap, and the figures, 2026-12-23**: in the frame of the new city's first picture the bay asked what had changed (`bayKey`: a hash of every tile and, for each placement, a search of its surroundings for water), 4 to 50 ms, median about 13; a loop made once a redraw is never made fast by the browser, so it ran ten times slower than the same loop warmed. The search is now four reads of a table of the water tiles summed from the top left, and the whole is cut by time (`bayKeyMaker`); the key the same as before on all 18 redraws of the recorded run. That frame, held, median 68 and 71 ms on `main` to 49 and 50 (two pairs; each redraw's longest step 110 and 83 to 94 and 85, within the test browser's noise). The profile's 13% in `updateMatrixWorld` was the people and the animals: every figure's joints were worked out every frame, in or out, in view or not. Now a figure in, or whose reach (a bound, whatever its joints' turns, `figSeen`) is out of the eye's view of that frame, is drawn at no size and its joints are left (`figViewSet`, run after the camera's own update; only when the shadow is drawn once, as in `frame` mode a figure out of view can throw its shadow into it; `?cullfig=0`: as before). Checked over about 1,700 frames in the plaza, the whole city, the follow view, five near views and fast drags: no box of a figure left out ever touched the view (a box's bounds against the view, which errs toward touching). The people's update, page time a second, `main` against this: the plaza 175 to 43 ms, following 268 to 50, the whole city 280 to 233 (every figure is in view there); `updateMatrixWorld` 189 to 24, 294 to 21, 298 to 249. Left: the animals' own walking and turning, 65 to 170 ms a second. **The animals' and the people's update mended 2026-12-24** (a CPU profile of each line): every joint of every animal, legs, neck, tail and wings, was set every frame, in or out, in view or not, and setting one works out its turn again; then every figure in view, still or not, had its joints' matrices made again. Now an animal is posed only when it is shown and in view, a joint is set only when its turn changes (`jx`), and an animal come to rest is still, not easing toward still for ever; an animal, or a figure of the crowd, the trades and the heads, whose joints and props all stand as in its last frame drawn (`figStill`, a figure's every node against its last; two in three of the figures in view, in a frame) keeps its boxes as they were. Checked in a test copy that posed every animal and figure afresh each frame and compared, over about 4,100 frames in the plaza, the follow view, the whole city, fast drags and near a hen: 435,000 joints and 4.9 million animal boxes, 14.8 million people's boxes, none different (at most 6 in 100 million, the buffer's own rounding). The rooms pose their people once, apart, and are not touched. Page time a second, `main` and this side by side on one replay, three pairs: the people's update in the plaza 76 to 86 ms to 22 to 28, the animals' 103 to 115 to 54 to 65; in the whole city the people 219 to 235 to 135 to 149, the animals 165 to 169 to 139 to 147 (all in view, most of them moving). **Studio QA 2026-12-18** (same note, SHIP WITH FIXES): the speed holds; on the 2048 map the whole city's small shadows all but go, and the map's change while zooming steps the shadows in one frame. Daniel to choose a 2048 or a 4096 floor from a visible window. **Daniel, 2026-12-21: kept as built (2048), "shadows are good too".** |
| C4 | **A soak of hours** in a real browser and in OBS: sound, memory, a map redraw on the 1586 layer. The music's clock fell 8 minutes behind in an hour in a hidden test browser and that was never explained. **Run 2026-12-22/23** (`tools/qa/soak3d.mjs`; runs 2 to 4 in `logs/soak3d/`, git-ignored; faces included): **run 4**, three hours on the 1586 start, turns 56 to 598, a blank tab in front ten minutes an hour and the window minimised ten more. No page error; no short sound started over one of its own kind; the page's memory 160 MB at the start and 162 at the end (at most 278), the renderer's geometries and textures flat (20 and 8); the page's elements 198 to 349; three forced map redraws of about 0.47 s each, which leave nothing behind. Shown, after its first ten minutes, every minute's frames 17.6 ms median and 18.2 at the 95th percentile (the screen's 60), and the music's clock keeps time (0.1 s in 40 minutes); in the first ten minutes the 95th percentile reached 120 to 620 ms and the clock lost 11 s (cause not found; the screen was found locked at minute 11). **The music's clock, explained:** it keeps time when the page is shown and behind a blank tab, and runs at 80 to 90% of real time, about 11 s lost a minute, whenever the window is minimised (run 4: 338 s in 30 minimised minutes; a three-minute test reproduces it). The music is plain buffers on the audio clock, nothing the page's throttling slows: it is the browser's sound in a minimised window. **Two findings for the stream:** (1) on Windows, Chrome treats a window covered by other windows as hidden: in run 3 the page was hidden 160 minutes of 180 under the desktop's windows, the game stopped (the page asks for the turns: turns 53 to 56 in three hours) and the music fell behind as when minimised. A stream captures the page in OBS's own browser source, or in a Chrome started with `--disable-features=CalculateNativeWinOcclusion` (the soak's), never a minimised or covered window. (2) The server's memory grows about 1.2 MB a turn without levelling off (78 MB at turn 56, 754 at turn 598): the engine keeps every turn's whole log in `SimEngine.log` and nothing trims it, about 1 MB a turn (the tracer, `docs/archive/reviews/2026-12/2026-12-23_c16-tracer_spectator-memory-growth.md`); a 1,500-turn stream would reach about 2 GB. The fix is core's (a log kept to its last turns; the recorder's `turns.jsonl` keeps them all), and waits for Daniel. **Left:** frame times and sound read with the laptop unlocked and its screen on for an hour (run 4's screen was locked); OBS, which is not installed |
| C5 | **Edge, the standard map, a second machine**. **Read 2026-12-21 on the laptop's own AMD chip, visible window, frame cap kept** (`docs/shots/vista3d/2026-12-21/c5/`, in the records repository): every view of set `c1` holds the screen's 60 in Chrome and in Edge, on the 1586 start and on the standard map, turns arriving or paused (the whole city 59; it was 35 to 40 in C1). Edge's worst frame with turns arriving is longer on the 1586 start (69 to 102 ms against Chrome's 50 to 64), its 95th percentile 17 to 20 ms. Left: a second machine |

### D. Inside a building (the old stage 3)

Click a building to go down. One room per kind (bodega, workshop, mill, the Cabildo, the Governor's hall). Stock
stands as crates and sacks counted from the house's inventory, cash as a chest. One new read-only route,
`/api/spectate/house/<id>`. Done when a test shows the room's contents match the turn log.

**The route built 2026-12-21** (`spectate_house` in `c1600/server/spectate.py`): a house by its id or its name, read from the last turn log's agent only: its cash, income and costs this turn, loans, fields, the goods in its own store, in others' bodegas and sold last turn, and each building with its workers against its room for them, condition, fields and what it made this turn; a bodega also its capacity, how full it is, its dock workers and clerks and each tenant's goods. Goods named in Spanish, and each building's `uses` and `makes`. A recorded run (`--replay`) has no rooms (404). `tests/view/test_house_room.py` reads every house of two real turns back against the log.

**The rooms built 2026-12-21** (`/vista3d?room=<house id or name>`; `i` on a followed head of house; ←/→ another works, Esc or the panel's link back to the city). **Into them from the city** (2026-12-21): a double-click on a head of house, or on his house (the building nearest his home, within 3 tiles), opens his room; on the Cabildo or the palace, its hall; `i` with no one followed opens the hall the eye is on. Three approved concepts (`concept_rooms`, `concept_rooms_food`, `concept_rooms_works` in `studio/voxels.json`) and their look in `props.room`. Each works is a doll's-house cutaway at the person's scale: a walled room, a yard or an open-sided shed by `props.room.kinds` (Daniel: the trapiche and the drying and kiln works are outdoor things; the flour mill indoors, by analogy with the trapiche's sweep). The house's goods stand in lots in the room that uses or makes them, the rest in its bodega; the chest shows its cash; a hand at each filled place, a stool where one is missing; a bodega's tenants under their colours. Built: bodega, the farms, telar, sastrería, alambique, trapiche, molino de harina, secadero, molino de cacao, confitería, panadería, tasajería, chacinería, saladero, ahumadero, aserradero, ladrillar, tejar, calera, fundición and ferrería. The tabaquería, herrería, botica and tintorería built after `concept_halls` (below). The other works (ceca, the añil and quina works) stand at a plain work table until a picture gives them their own. Studio QA notes: `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-rooms-concept.md`, `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-rooms.md` and `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-trade-rooms.md`. The Cabildo and the Governor's hall are not houses. **Their route built 2026-12-21** (`/api/spectate/hall/cabildo`, `/api/spectate/hall/gobernador`, `spectate_hall`): read from the turn log's `cabildo`, `governor` and `residencia` only. The Cabildo gives its seats (alcaldes first), the term, the next election, the candidates and the last vote, motions and price caps (tasas). The Governor's hall gives the governor, the treasury, the tax rate, the situado and the garrison, the budget lines with how well each works, the tariffs, what he has built, open petitions, and his residencia standing. `tests/view/test_hall_room.py`. Their concept picture (`concept_halls`: the two halls and the tabaquería, herrería, botica and tintorería) **approved with fixes 2026-12-21**. **The halls built in blocks the same day:** `/vista3d?hall=cabildo` and `/vista3d?hall=gobernador`, the same cutaway as the rooms (`props.room.halls`). In the Cabildo, a chair for each seat, filled by the house that holds it in its own kind, the alcaldes at the table's ends, the candidates on the waiting bench, a paper for each motion, the jar of the last vote, a notice on the board for each tasa, the clerk and the chest of three keys. In the Governor's hall, the governor on the dais under the canopy, a paper and a petitioner for each open petition, the treasury in the strongbox, the Cross of Burgundy, and two halberdiers (one when no guard budget is spent). Esc, or the panel's link, leads back to the building in the city. **The four works from the same picture built the same day** (`props.room.works`), with Daniel's fixes: the tabaquería's rollers at a long table with loose leaf, the rolls dark twists tied and packed in open crates; the herrería's hearth under its hood, one leather bellows on a frame, a big anvil with the smith at it, the quench tub, tongs and hammers on the wall, and a rack of hoes and machetes for the tools held; the botica's cupboards of blue-and-white jars, the counter with mortar and balance, bark and herbs on a rail, a brazier with its copper pot; the tintorería's three vats of indigo, the copper on its fire, cloth drying on poles, a dyer lifting cloth on a pole. No house in the 1586 run holds one yet, so `/vista3d?work=<type:chain>` draws a made-up works (`/api/spectate/sample/<kind>/<chain>`, marked in its panel as not from the run). The money chest stays in every room (Daniel, 2026-12-21).

### E. Animals, trades and the sounds that want recordings (the effects plan's stage 5 and the rest of its stage 3)

Pelicans and gulls over the harbour, vultures over the slaughterhouse, dogs, chickens, water carriers with
donkeys, vendors who gesture; the market's murmur, carts, hammers near a works, the town crier, music cues, the
mixer. In 3D these are block figures from specs, not sprite sheets; each kind wants an approved picture first.

**The animals built 2026-12-21** from `concept_animals` (approved with fixes the same day; their look and numbers in `studio/voxels.json` → `animals`, the code in `static/vista3d/main.js`, "Animals"). Block figures in one instanced mesh of their own, at the 0.9-tile person's scale: lean yellow-tan street dogs about the market, the plaza and the quay, some lying; a rooster, two or three hens and chicks in a yard by the huts, pecking; small black pigs by the huts; a grey donkey with a pack saddle, a halter and two clay jars a tile behind each water carrier, in when he is in; gulls circling over the harbour's water and standing on the piers; brown pelicans in echelon low over the water, in the flying gull's pose, and standing on the piers; black vultures (zopilotes) on the slaughterhouse roof and mostly on the ground about it; turkey vultures (gualas, red head) soaring high over it. The flying birds circle only over water (a low bird never crosses a roof) and rise over a ship below them; nothing stands on a crate, stall or cargo. Chickens and birds go in at dusk, each at its own moment; the flying birds climb away before a squall. With the sun's shadow drawn once, each animal has a soft patch under it, as the people do. `?animals=0`: none; a fixed shot has none unless `?animals=1`. Cost: about half a millisecond a frame on the whole city (`node tools/qa/fps3d.mjs <server> animals`). Studio QA: `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-animals.md`.

**The trades built 2026-12-21** from `concept_trades` (approved with fixes the same day; their looks in `studio/voxels.json` → `people`, their numbers in `trades`, the code in `static/vista3d/main.js`, "Trades"). People of the line-up at work, at the 0.9-tile person's scale:
- **The stall keepers:** a keeper at the end of each working stall's counter, turned along it with hands on it, who now and then raises an arm to call out. The fruit and bread stalls are kept by women in the line-up's women's colours, and the cloth seller measures blue cloth along his rod.
- **The crier and his drummer:** the town crier, faceless in purple with his hat, walks between the plaza, the palace and the market and reads his paper at each; his drummer in red follows on his track and beats at his side.
- **The ox-cart:** two oxen yoked to a cart with solid wheels, loaded with barrels and sacks, the carter in grey with his goad. It goes between a halt on the quay and one in a street by the market, on a road of its own clear of crates and trees.
- **At the quay's edge:** the fisherman, his throwing net hanging from his fist in a cone of mesh, and the fish seller at his board, holding a fish up by the tail.
- **The bread women:** women with cassava bread on their heads, walking the streets round the market and the plaza. The concept's back row works the streets and the quay, not the plaza's paving.

All go in out of market hours, each at its own moment; the cart goes in only at a halt. `?trades=0`: none; a fixed shot has none unless `?trades=1`. Cost: about a millisecond a frame over the plaza, within the noise on the whole city (`node tools/qa/fps3d.mjs <server> trades`). Studio QA: `docs/archive/reviews/2026-12/2026-12-21_studio-qa_vista3d-trades.md`.

**The sounds of the animals and trades, first part, 2026-12-21** (`static/ambience.js`, shared with the isometric page; the 3D page's `placeNear`). The ambience has four moving places that the 3D page reports each frame: the cart, the nearest busy works, the crier and the nearest dog. Each is reported with how near it is, which side of the picture it is on, and whether it is busy. A sound that belongs to one of them is heard only near it, so the isometric page, which reports none, sounds exactly as before. Like the sea and the salute, these are made in code:
- **Hammers** near a busy works, by day: a few blows, each a click, a ring and a thud, sometimes two quick chisel taps.
- **The ox-cart** while it rolls: the solid wheels' rumble, a knock as a flat comes round, and the ungreased axle's squeal.
- **The crier's drummer:** a roll and three strokes when the crier begins to read, if he is near. It waits for the next quiet, as the salute does, and never plays over a song or a salute; it is dropped if no quiet comes within 25 s, and plays at most once a minute.

Measured at the page's output in a laptop speaker's band (a 300 Hz high-pass), their loudest moments stand 8 to 14 dB over the wind and sea (Daniel first heard none: they sat 1-2 dB over it, partly below 300 Hz). **The cathedral's bell** ("only missing some church bells for the cathedral"; the bell made in code was dropped on 2026-12-07): a recording, CC0 from Wikimedia Commons, Cologne cathedral's great bell, chosen by Daniel of three ("keep bell_2"). By day every 80-200 s, from its first strike, heard across the town and louder from its side near the cathedral; only in the 3D view. The sound map names them in Spanish. `?try=drum,hammer,cart,bell` plays each once after the first click, to judge by ear. The mixer has `?sfx=` (the short sounds against the bed, 0..2) beside `vol` and `amb`. To hear one: `Ambience.hear('hammer' | 'cart' | 'drum' | 'bell')`. `tests/view/test_sounds.py`.

Not yet: a dog's bark, the market's murmur and the crier's own voice. None in the public domain was fit (Wikimedia Commons has modern streets, sirens and English talk), so they would be made with SJinn like the street cries, on Daniel's word.

**The fleet's music cue, 2026-12-21** (`Music.cue` in `static/music.js`, asked by the 3D page's salute): when a ship salutes the town, the town's next song is brought forward, to start once the salute is over and at least 30 s after the last song ended, so the fleet's arrival is answered with music without a song on a song. With no song due (or one already on the clock) it does nothing; the sea's rests are as before after it. It uses the approved songs, no new music. Measured with `?ship=1&rest=200`: the next song moved from 205 s to 75 s. The festivals' cue cannot be built: the simulation has no festivals.

**The bark, the crier's voice and the market's murmur, 2026-12-22.** Daniel: "yes" to SJinn for the two with no free recording (two clips, 100 credits each).
- **The dog's bark** (`dog_1`, `dog_2`): from the nearest dog, by day and only near one, every 30-80 s; about 13 dB over the bed at its loudest.
- **The crier's voice** (`bando`): after his drum, "¡Oíd, oíd! Por mandado del señor gobernador se hace saber a todos los vecinos de esta ciudad." (the words checked by transcription), from his side, as loud as he is near; the drum waits for a quiet long enough for both. About 16 dB over the bed.
- **The market's murmur**: a public-domain recording (PDsounds on Wikimedia Commons, "Flea market in the rain"), looped without a seam under everything, by day, only near the stalls (the market's place, as the street cries), thinner in the rain, stepping back under a song or a short sound; never on the isometric page. About 12 dB over the bed at the stalls, steady. Daniel first heard none: it sat about 6 dB over, and the first readings were taken while it was still fading in. Of three offered by ear (with a restaurant's walla and a festival crowd), Daniel kept this one ("keep murmur 1", 2026-12-22); `?murmur=N` stays, to try another recording.

`?try=bando,dog_1,dog_2` plays them after the first click. E is complete.

### F. Play (the old stage 5)

The human seat in 3D: walk your own head of house, give orders at your own desk. Done when a seat game is
played through in 3D.

**F1, the desk over the 3D view, built 2026-12-22.** `python tools/seat_play.py --view 3d` opens `/play3d`: the 3D page with
the seat's own desk (`static/seat.js`, the same cards, letters, preview and seal as `/play`, the isometric seat, which is
unchanged). The turn passes only through the desk: the city never steps by itself, space and the right arrow do nothing,
and a key typed in a desk field is not the city's. The hour holds at mid-morning while the desk is open, and each sealed
turn plays one day through. The follow camera keeps to the seat's own head of house, whoever speaks (`c` lets the eye go
and brings it back). `i` or a double-click opens a house or a hall as in the spectator view, and Esc leads back to `/play3d`.
A new seat game now starts in 1586, after Drake's fire (Act I, `--start 1600` for the other city); a continued game keeps
the start it was saved with, and a save from before counts as 1600. `tests/view/test_seat.py` plays both pages' routes and
a 1586 game to its end and on from its save.

Walking: Daniel chose follow for now (question 17, "follow is fine for now", 2026-12-22); sending him stays a possible F2. The order cards, rebuilt 2026-12-22 after Daniel found them "disorganised, sloppy and unintelligible": `tools/seat_cards.py` gives each kind of order a Spanish card (a section, a title, one sentence on what it does, the figure or choice set as a sentence, the facts read from the engine's note, the risk in red), in six sections (Tu taller; Dinero y deudas; Gremio, abastos y obras; Cabildo y Gobernador; Favores y honra; En la sombra). The engine's help lines stay as the model reads them; the order sent is still the engine's own example with the person's figure in it. A choice lists only what the order takes (the candidates for a vote, never the Governor for a denunciation), a motion's yes and no are one card, a price change shows the price it leaves, and the scribe's check uses the cards' words. `tests/view/test_seat_cards.py` fails if a note stops being read.

**A seat game played through in 3D, 2026-12-22.** A browser (Chrome on the graphics chip) played a new 1586 game as Casa
Aguirre on `/play3d` from turn 1 to the end of Act I: each turn it answered letters, chose up to three cards with its own
figures (149 orders of 18 kinds over the act), checked them with the scribe and sealed. 96 turns in 18 minutes, the end
screen reached ("Casa laureada", the laurel of Sombra; second in Caudal), no page error. Frame time at every eighth turn:
16.7 ms median, the 95th percentile at most 50 ms (once, turn 88) and mostly 17; the page's memory 56 to 146 MB, with no
climb. The scribe refused 5 of the 149 before they were sent, all of them orders the engine's help offered: hands for a
workshop with no cloth (twice), a guild floor equal to the one standing (twice), a wall bid above the house's own. Those
are the engine's offers (`c1600/orders/agent_actions.py`, core), left as they are here. The desk's line for the last turn
now gives the orders in the cards' words too (`seat_cards.said`). F is done; sending the head of house (question 17) stays
a possible F2.

### When the isometric view is retired

After A, B1 and C1 to C4 pass and Daniel says so (question 1, ruled 2026-12-17). Retiring it means: `--spectate` opens `/vista3d`;
`CLAUDE.md`, `studio/README.md` and the OBS note name the 3D page; `/spectate`, `static/spectate.html`,
`tools/qa/shots.py` and their tests are removed or kept as an archive, by his choice; the sprite sheets stay for
as long as building heights are read from them (question 5).

## 8. Gates

1. **Parent approved.** Nothing is generated from an unapproved concept picture; approvals are dated in
   `studio/voxels.json`.
2. **The look data can be built** (`python tools/voxel/voxel.py check`; run by `tests/view/test_voxel_kit.py`).
3. **Pictures.** The fixed views render with no page errors on the real map and the standard map
   (`tools/qa/shots3d.py`), before and after.
4. **Frame time** is read apart, on the graphics chip (`tools/qa/fps3d.mjs`), with the change on and off, more
   than once, and not worse than before by more than a tenth on the widest view unless Daniel accepts the cost.
5. **Second eye.** The studio's QA (`studio/crew/qc.md`), a fresh reviewer who did not make the change; its note
   is filed in `docs/archive/reviews/` as returned.
6. **Daniel watches, and listens where there is sound**, from a live link; his words and the date are recorded
   in `studio/voxels.json`, this plan and the day's record.
7. **A record is kept**: a dated folder in `docs/shots/vista3d/` with before and after, the figures, and a
   `README.md` saying what each file shows, how it was taken and what was not done.
8. **Sound and long runs**: an hour or more with the tab in the background part of the time, in a real browser,
   then the music and the short sounds checked for drift or stacking; or the note says it was not run.

## 9. Questions for Daniel

| # | Question | Proposed |
|---|---|---|
| 1 | "The only view": is the isometric view retired once the 3D view passes section 7's list, or sooner? Until then, which one does a stream use? | Retired after A, B1 and C1 to C4; the isometric view streams until then. **Daniel, 2026-12-17: yes ("assumptions are right")** |
| 2 | The Caribbean fleet map: stays 2D, or is it to be in blocks too? | Stays 2D. **Daniel, 2026-12-17: yes ("assumptions are right")** |
| 3 | The game page a human plays on: does "the only view" reach it before stage F? | No. **Daniel, 2026-12-17: yes ("assumptions are right")** |
| 4 | The feature freeze is 2026-12-24 and the release candidate 2026-12-29 (`RUN_REVIEW_2026-12-08.md`). Which of A to C come before the freeze? | A1, A3 and A4 before; the rest after the release candidate. **Daniel, 2026-12-17: yes ("assumptions are right")** **Overruled the same day: "forget about the dec freeze gotta keep moving".** |
| 5 | Building heights are read from the 2D sprites. Keep the sprite sheets as the source, or write the heights into `studio/voxels.json` so the 3D view stands alone? | Write them into the data when the isometric view is retired |
| 6 | Concept pictures for the people, the landmarks, the wall and harbour, and poor housing: one paid run each, started by Daniel | People first |
| 7 | The frame-rate floor, and on which machine | 30 on the laptop at its own screen size; 60 at 1920 by 1080 on the machine that streams, read there. **Daniel, 2026-12-18: "30 fps floor on the laptop".** |
| 8 | People stand on a dark patch instead of casting a real shadow. Accepted? | Yes, until the people are redone |
| 9 | The real map's north-west shore is one straight line. Exempt? | Daniel decides **Daniel, 2026-12-21: "ok": left as one straight line.** |
| 10 | "no spanish music" (2026-12-16) was read as "the music is missing" and the town's music was added to the 3D page. Right? | Daniel says **Daniel, 2026-12-21: "yes": the town's music stays.** |
| 11 | The studio's checklist says streets in town are paved (B2). Streets are earth now | Change the checklist's line to match the ruling **Daniel, 2026-12-21: "yes, dirt is good": `studio/crew/qc.md` B2 now says streets in town are earth.** |
| 12 | Night under `fx=0`: keep the lit windows, lanterns and torches, or put back the flat night as the isometric page's `fx=0` does (QA A5-A7, finding 2)? | Keep them: in 3D the night is the light **Daniel, 2026-12-21: "yes": kept.** |
| 13 | The salute: as she comes in (built) or at her berth? With two ships coming in, should the big fleet's galleon be the one that salutes? | As she comes in; the galleon first **Daniel, 2026-12-21: "yes": as built.** |
| 14 | The sound map is in English, as the isometric page's, but the Spanish help line offers it to viewers. Spanish, or off the help line? | Spanish **Daniel, 2026-12-21: "si": the sound map is in Spanish.** |
| 15 | `panel=0` on the 3D page also hides the top bar, the ticker and the money numbers; on `/spectate` it hides only the side panel. Which? | As `/spectate`: the side panel only **Daniel, 2026-12-21: "ok": `panel=0` hides only the side panel.** |
| 16 | A1 still lacks from the isometric page: the mood mark over a speaker, bankrupt houses' people faded, the followed person's errand in the tag, lines of speakers off the picture as a caption at the foot (QA A1-A2, finding 4). All four? | All four, with the label fixes. **Daniel, 2026-12-18: all four; the help line to fade after a few seconds (finding 8); of the stock sentences (finding 9), only the grammar slip mended.** Done the same day |
| 17 | F, "walk your own head of house": the eye follows him as he goes about by himself (built in F1), or the person sends him (click a place, he walks there), and a place opens its part of the desk (his house: the whole desk; the market: prices and stock; the Cabildo: standing and motions; another house's door: a letter to it)? The simulation does not know where he is: places would only order the desk | Follow first (F1); sending him, if wanted, as F2. **Answered 2026-12-22: follow for now** |

## 10. How to see it and check it

```
python play_server.py --spectate --no-browser --map cartagena_real --start 1586
```
Then `http://localhost:5000/vista3d?follow=1`. Open one page, not two: each asks for the next turn on its own
clock. Keys: `c` follow, `m` sound, `n` sound map, `f` whole city, `0` plaza, space pause, right arrow one turn.

Switches: `view=` or `shot=<all|plaza|close|harbour|street|follow|back>` (a shot is paused and holds the sea,
ships and trees still), `season=dry|rainy`, `rain=0..1`, `day=0..1` (0.95 is night), `corners=0`, `sea=0`,
`clouds=0|1`, `shadows=off|frame`, `music=0`, `amb=0`, `sounds=1` (the sound map), `fx=0` (every effect off; one back with its own switch set to 1), `panel=0`, `perf=1`, `fps=1`, `sheet=N`, `smap=4096`,
`sfit=0`, `soft=1`, `sun=x,y,z`, `fullground=1`, `sfar=0` (one shadow map at every distance), `rect=N` (the ground's largest face, in tiles; 16), `cull=0` (every building face that is kept drawn every frame, whichever way it faces; the faces dropped as hidden stay dropped, so it is not the drawing before C2: studio QA of C2, 2026-12-18), `crowd=N`, `speed=`, `auto=0`, `smoke=0`, `stages=0` (every
house whole on the 1586 layer), `at=column,row,distance` (the eye on any spot), `pull=market,wharf,content`
(the crowd's figures forced), `notables=0`, `boats=0`, `ship=1|2` (a ship comes in now; in a fixed shot, at her berth).

Checks: `python tools/voxel/voxel.py check`; `python -m pytest tests/view/test_voxel_kit.py tests/whole/test_structure.py
-q`; `python tools/qa/shots3d.py <base> <out_dir> [views]`; `node tools/qa/fps3d.mjs <base> <set> <out_dir>`.

Traps, from the handoff of 2026-12-17 and since:
- A frame time from a hidden browser on a busy machine moves by a third or more between runs. Take several.
- The shot tool draws in software; a page that waits on `requestAnimationFrame` never finishes there.
- Two pictures compare only under the same light and the same switches.
- The city's shadow is drawn once; people cast none.
- Each effect in the shading is its own small wrapper round a material (`clouded`, `cornered`, `seaed`). A new
  one must read nothing beyond the map: the sea beyond the map turned to foam that way (2026-12-17).
- A mouse click does not reach a bubbling listener in the 3D page; the sound modules listen in the capture phase.
- A key named `GOOGLE_API_KEY` in the game's `.env` switches the game's brain to Gemini. Port 8090 is the
  bake-off's local model.

## 11. Where the detail is

| For | Read |
|---|---|
| How each effect of the isometric view was built, what it cost, and what QA found | `FX_PLAN.md` |
| The 3D view's first design, the references, stage 1 as built, the frame-rate work of 2026-12-15 | `VISTA_3D_PLAN.md` |
| Every picture and figure, by day | `docs/shots/vista3d/<date>/README.md` |
| The reviewers' notes | `docs/archive/reviews/` |
| The last handoff | `HANDOFF_2026-12-17_vista_3d.md` (written before the work of 2026-12-17) |
| The studio's rules and the art flow | `studio/README.md`, `studio/crew/qc.md` |
