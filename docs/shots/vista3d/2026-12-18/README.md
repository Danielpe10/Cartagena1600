# Vista 3D, 2026-12-18: the follow camera (B5); the kit's leftovers (B4); the whole contact sheet (B6); the Cross of Burgundy; light and weather (B7); the frame-rate floor (C1); fewer triangles and the 1586 hitch (C2); the whole-city view (C3)

*What this folder is: the pictures and figures behind plan items B5 and B4 of `docs/VISTA_PLAN.md`. Branch
`vista-3d-camera`, on top of `vista-3d-qa-fixes`. B5, B4 and B7 are not through studio QA; B6 is (its note is filed). The sections follow in that order.*

## What was wrong

The studio QA note on step 2.5 (`docs/reviews/2026-12-16_studio-qa_vista3d-step25.md`, finding 2): the follow camera
took no account of what stood between it and the person. On the 1600 layer the followed speaker was behind a roof or
a tree in 11% of the samples, with the bubble pointing at the roof; on the 1586 layer under 1%. The same note found
that right-drag while following moved the view, which then sprang back to the person.

## What changed

- **A line-of-sight test.** The line from the eye to the followed person's head, and to the chest, is tested against
  the city's own boxes (trees and ships at rest included), kept in a grid of tiles and walked tile by tile.
- **The swing.** When both lines are cut for 0.3 s, the eye swings round the person at the same distance. It takes
  the smallest turn (25° to 180° either way) or rise (up to 45°) that clears the line, over 0.9 s. A degree of rise
  costs one and a half of turn, so the street view is kept where it can be. After a swing, or a search that finds
  nothing, it waits 1.5 s before it looks again.
- **Room round the eye.** An eye closer than 1.5 tiles to a building counts as hidden, and a swing never ends there.
  Without this, an eye at arm's length from a great roof passed the test while the roof filled the picture
  (Herrería de Herrera, in a first run).
- **Not while the hand turns the view, and not during a glide.** The hand's drag stops a swing at once.
- **Right-drag does nothing while following.** Pan is off while the camera follows, and back on when it stops.
- **The followed person's tag gives way to their own bubble.** With the head at the very top of the picture, the
  bubble comes down over it and covered the errand tag (1 sample in 200). The tag is now placed after the bubble.

The numbers are in `studio/voxels.json`, `camera.sight` (`wait_s`, `swing_s`, `rest_s`, `turns`, `rises`, `room`).
`?sight=0` gives the camera as it was, to compare.

## How it was measured

A probe (`logs/refit/sight.mjs`, scratch, git-ignored) opens the follow view with `probe=1` and asks the page every
0.25 s whether the followed person is hidden. That answer comes from three.js's own `Raycaster` on the drawn city and
moving meshes, not from the grid the camera uses, so the camera is not marking its own work. "Settled" leaves out the
samples taken during a glide or a swing. Test servers on the real map, offline brain, 12 s a turn, in a hidden Chrome
on the real graphics chip; two browsers at a time.

| Run | Settled samples | Hidden | Longest hidden | Roof in the eye's face | Swings |
|---|---|---|---|---|---|
| 1600, before (`sight=0`), 4 runs | 318 to 488 | 7.4% to 11.9% | 1.5 to 1.75 s | 9 of 488 in one run | — |
| 1600, after, 180 s | 527 | 1 (0.2%) | 0.25 s | 0 | 1 |
| 1586, before, 3 runs | 354 to 380 | 1.4% to 4.2% | 0.75 to 2 s | 0 | — |
| 1586, after, 180 s | 551 | 7 (1.3%) | 0.25 s | 0 | 5 |

QA measured 11% (99 of 917) on 1600 and under 1% on 1586; the before runs agree. How many hidden moments a run has
depends on who speaks and where they walk, so the swing count varies between runs.

**The two tests agree.** In the before runs of the last version, the samples both tests called hidden were 44, three's
test alone 0, the grid alone 1. A first version walked the line in 0.35-tile steps and left out everything under 0.3
high; three's test then saw 10 hidden samples in 68 that the grid did not. Both were mended.

**Cost.** In the follow view, one browser, 40 s: 60 frames a second with the test and without, the update step 1.06
against 1.14 ms (noise). Building the grid adds 9 ms to a redraw of the 1600 map (54,489 boxes) and 6 ms on 1586.

**Labels after the change**, 75 s each (`logs/refit/features.mjs`): plaza at 12 s a turn, follow at 12 s, and follow
at 3 s on 1586: 375 samples each, no overlaps of any kind, nothing over an edge, no page errors.

All quick tests pass (`pytest -m "not slow"`), and `voxel.py check` passes.

## Files

| File | What it shows |
|---|---|
| `01_hidden_speakers_before_1586.jpg` | Before (`sight=0`), 1586 layer: Herrería de Herrera behind a gate tower, Minas del Chocó behind a roof, each bubble pointing at stone |
| `02_swings_start_and_after.jpg` | After: each row is a swing as it starts (left) and 1.3 s later (right). Casa Aguirre behind a house; Pesquera del Caribe behind a stall, then a roof; Obraje de Getsemaní behind a roof; Casa de Moneda behind a house (1600). Each is in view after |
| `sight_after_fix.json` | The figures above |

## Not done, and seen

- Right-drag was not tried with a mouse: pan is switched off through the orbit control's own setting.
- A fixed picture (`shot=`) is left alone: the swing would make two pictures of one view differ.
- Some pairs in the runs caught the start of a glide to the next speaker in their second picture; they are not in
  `02`, since they show the glide and not the swing.
- One picture in about 50, taken with three browsers on one graphics chip, came out broken: blocks of pale blue and
  garbage over half the frame. Nothing like it was seen in any other picture. It looks like a fault of the capture,
  but that was not proven.
- Smoke is not tested: a plume can stand between the eye and the person.
- Not through studio QA. Daniel has not looked.

## B4: the kit's leftovers (Daniel, 2026-12-18: "go on with B4")

Three items, from the studio QA note on step 2.4 (`docs/reviews/2026-12-16_studio-qa_vista3d-step24.md`) and the plan.

### Houses against the cathedral's long sides: a street, not a fault of the kit

Measured on the 1600 layer, with a new probe hook (`window.__boxesIn`, with `probe=1`) that lists the city's boxes over
a patch of ground:

- The four houses behind the cathedral stand on plots in rows 287 to 289; the cathedral's plot starts at row 290.
  No plot touches the cathedral's but the arcade's (`portales_a`), at its corner.
- Between the houses' walls (row 288.86) and the cathedral's piers (290.16) there is a street 1.30 tiles wide; from
  the houses' balconies to the piers, 0.97.
- The "cream house at the pier" of the other long side stands 2 tiles off.
- The cathedral rises to 5 tiles, the houses to 2.75. From the city's camera, at about 45 degrees, a two-storey house
  hides about two tiles of ground behind it, so the street cannot be seen from either side
  (`07_cathedral_north_side_from_the_north_1600.jpg`: from the north the houses seem built onto the wall).

Nothing was changed. To part them to the eye the street on the map would have to be wider: that is Daniel's map.
`?at=` now takes a direction as well (`at=column,row,distance,dx,dy,dz`), so a picture can be taken from any side.

### Roofs that meet

No two plots overlap on either map, and two houses whose plots touch stood 2 x `kit.inset` (0.36 tile) apart, their
eaves 0.16. From the city's camera the near roof ran into the far one.

- Now a house stands in by `kit.shared_inset` (0.3 tile) on a side its plot shares with another building, and by
  `kit.inset` (0.18) on its street sides as before. Two neighbours stand 0.6 apart, and a strip of wall shows
  between their roofs. Quays, forts and broken walls stay flush.
- A house's ridge now goes by its plot's shape: with the sides uneven, a square house could otherwise turn its
  ridge (seen when every side was tried at 0.4).
- 1,248 of the 1,683 buildings on the 1600 layer have a shared side; no plot one tile wide lies between two
  neighbours, so none gets thin. A 2-tile house between two neighbours is now 1.4 wide, against 1.64.
- **It is a change to the whole town's look, which Daniel approved at step 2.4.** From the plaza camera the gain is
  small: the roofs at the plaza's lower left stand a little apart, but the near roof still covers the far one's
  lower edge, as near things do (`04`). If it is not worth it, `kit.shared_inset` set to 0.18 puts every house back.

### A ruin, a works or a burnt house takes after its building

On the 1586 layer a building that is burnt, in ruins or going up was built from its family's entry alone: every burnt
tall house one grey, every ruin its family's colour, every works ochre or white.

- The page now keeps the building a stage was (`was`), and a ruin's, a works' and a burnt house's walls take the
  colour that building has when sound: the same pick the house kit makes for that plot. So a burnt street is the same
  street, and a house rebuilt comes back as it was.
- A burnt house's colour goes `kit.scorched.soot` (0.45) of the way to soot; it keeps its house's roof shade and wing.
- A ruin's goes `props.ruin.burn.was` (0.35) of the way first, then is grimed, smoked and charred as before. Without
  that first share a pale blue ruin read clean, which Daniel turned down on 2026-12-17 ("look too clean to be ruins").
- A works keeps its house's colour without soot: it is a house going up.

### How the pictures were taken

Each pair is the same moment of the same game, the left with the page's script as it was (fed from git to the test
browser only; the server and its files were not touched), the right with the change. Real graphics chip, 1920 by 1080.

| File | What it shows |
|---|---|
| `03_shared_sides_plaza_before_after_1600.jpg` | The plaza, 1600 layer: before, after |
| `04_shared_sides_plaza_lower_left_before_after.jpg` | Its lower left at full size: the three roofs QA named |
| `05_ruins_burnt_take_after_before_after_1586.jpg` | A burnt street on the 1586 layer: before, grey and ochre ruins and grey burnt houses; after, each in its own house's colour, sooted |
| `06_works_take_after_before_after_1586.jpg` | Works going up on the 1586 layer: before, all ochre or white; after, each in its own house's colour |
| `07_cathedral_north_side_from_the_north_1600.jpg` | The cathedral's north side from the north: the 1.3-tile street is hidden by the houses |

### Measured

| | 1600 before | 1600 after | 1586 before | 1586 after |
|---|---|---|---|---|
| Boxes in the city | 54,489 | 54,990 (+0.9%) | 21,650 | 21,610 |
| Placing the buildings, ms | 25 | 28 | 16 | 16 |

The plaza after, one browser, 30 s: 61 frames a second on 1600 and 60 on 1586; no label overlaps, no page errors. All
669 quick tests pass, and `voxel.py check` passes.

### Not done, and seen

- No line of the map was moved.
- The ruins of churches, the cathedral's own ruin and works, and the burnt sugar press are as before: they are not
  built from a house's colour.
- A first try put a comment in the middle of a line of the page's script; the browser refused the page for a few
  minutes before the next picture showed it. The script is now checked as a module, the way the browser reads it.
- Not through studio QA. Daniel has not looked.

## B6: the whole contact sheet under today's light (Daniel, 2026-12-18: "go on with B6")

The contact sheet builds every building, ship and prop sprite id of the game in blocks, on pages of its own, each piece
labelled with its id (`?shot=sheetN`). Earlier QA saw some of its pages, in software renders. Now all 31 were rendered
on the real graphics chip, in the dry light with a shadow map of 4096 (the settings of `tools/qa/shots3d.py`), and
given to the studio's QA.

**Before QA, one fault of the sheet's own:** the help line lay across the foot of every page (it lay there on every
earlier sheet too: the sheet's start never reached the code that hides it on a bare picture). It is now hidden at the
start of any bare view.

**The QA note:** `docs/reviews/2026-12-18_studio-qa_vista3d-sheet.md`, filed as returned. Verdict SHIP WITH FIXES: the
sheet may go to Daniel as a true picture of where the kit stands, once four fixes are in. Of 146 pieces, 55 read as
their sprite, 63 partly, 28 not; the finished cathedrals, churches, convents, hospitals and houses of government
(pages 8, 11 to 17) are the strong part, 19 of 20. The pages it reviewed are `sheet/` (and `sheet/00_index.jpg`).

**The four first fixes, made:**

1. **The small boats sank under the board** (page 28: only a mast, a net and two rails showed). A placed ship stands a
   block below the street, on the water; the sheet's board has no water. On the sheet, ships now stand on the board.
2. **The pirate ship flew Spain's flag** (page 19), where its picture flies black. It flies black now
   (`ships.flag_pirate`). The galleons keep the red, yellow, red of their own approved sprite; QA notes that flag
   dates from 1785, which is a question for Daniel about the sprite.
3. **Both wells read as gallows** (pages 1 and 24): a square trough under a tall frame of two posts and a beam. Now
   after their pictures: `pozo` a round stone curb, two short posts under a little tiled roof, the windlass and
   bucket; `pozo_grande` a round curb on a round stone base, two stone pillars under a wooden beam, the pulley, the
   bucket on the rim, the trough beside (`props.well`).
4. **Labels on the wrong piece** (pages 25, 29, 30): a label lay on the ground in front of its piece, and the next row's
   taller pieces covered it, so it read as theirs. Each label now floats just above its own piece's highest block
   (ships and trees included). And the page line said "1 piezas"; it says "1 pieza".

`sheet_fixed/` is the whole sheet again after the fixes, rendered the same way (31 pages and its index).
`08_sheet_first_fixes_before_after.jpg`: `pozo_grande`, `pozo` and `barco_pirata`, before and after (the fourth row
missed the boats; page 28 of `sheet_fixed/` shows them).

**Still open from the note, for Daniel's look first** (its ranked list, 4 to 10): the burnt houses read as sound grey
houses, with no hole in the roof; `mina` is an ordinary house; the huts are boxes under a flat lid with no door
(`choza` square, its sprite round); the door-and-balcony on `casa_alta`, `casa_balcon`, `casa_esquina` and `posada`
reads as a T; eleven trades are still the plain default house; `arbusto` is a bare cube; `hacienda` is a town house.
Earlier findings still standing: the bastion's point, `catedral_reparo` without its crane, `astillero`,
`obra_iglesia`'s bell gable, and the step 2.4 list (stalls, sacks, bales, hay rick, ceiba, palm, bush). The stalls'
colours are Daniel's open ruling (B3).

Checked: no page errors on any of the 62 renders; all quick tests pass; `voxel.py check` passes. The sheet after the
fixes was looked at by me, not by QA again.

## The Cross of Burgundy everywhere (Daniel, 2026-12-18: "need cross burgundy everywhere")

In the 3D view the governor's houses and the castle already flew the Cross of Burgundy; the galleons flew Spain's red,
yellow and red, from their sprite. Every ship of the 3D view (placed or sailing in) now flies the red saltire on
white (`ships.flag`, `ships.flag_cross` in `studio/voxels.json`); the pirate keeps black.
`11_galleon_cross_of_burgundy_sheet20.jpg`: the galleon of sheet page 20, enlarged.

In the 2D art, which the isometric page draws, one sprite still flies red, yellow, red: `static/ships/galeon.png`.
`castillo`, `casa_gobierno` and `palacio_gobernador` already fly Burgundy. Looked at: the 8 ship sprites and the
buildings likeliest to fly one (forts, bastion, battery, barracks, the governors', customs, council and palace houses,
16 in all); the other building sprites were not opened. Sprites are never drawn by hand (`studio/README.md`): the galleon is for Daniel's polish pass.

## B7: light and weather (Daniel, 2026-12-18: "go on with B7")

Three things the plan names, none built before in either view.

**Long shadows at sunset.** The sun stood still all day and the city's shadow was drawn once, for speed. All day it
still stands where `light.sun_dir` puts it, the approved light. From 0.6 of the turn's day to dusk (0.78) it now sinks
toward a low western sun (`light.sunset.dir`), its light warms toward `light.sunset.sun` and its strength goes to 0.8
of the day's; the shadow is drawn again at each of 6 steps. Under the rainy light 0.4 of the warmth comes through.
`09_sunset_plaza_day_0.40_0.66_0.72_0.77.jpg`: the plaza at noon and through the evening (`shot=plaza&day=...`). On
the way round the sun passes high, so at 0.66 the shadows are short for a moment; at 0.72 and 0.77 they reach across
the square. At 0.77 the square is dim: the low sun is in the west, and the faces the camera sees are turned from it.
Whether that is too dull for a stream is Daniel's to say; `light.sunset.dir` is one line.

**Wet roofs.** Under rain what faces the sky goes darker: the city's blocks (roofs, wall tops, stalls) by up to 0.3, the
earth by 0.15, never the sea (`weather.wet`). It wets in about 2 s as a squall builds and dries at an eighth a second
after it. `10_wet_roofs_dry_and_wet_rainy_light.jpg`: the plaza under the rainy light, dry and in full rain; the
picture's mean light goes 91 to 80.

**The dry-to-rainy ease, watched.** A minute of live play at 12 s a turn, the light read every 0.2 s
(`light_b7.json`). The light changes from dry to rainy and back as the calendar does, at the start of a turn, so in the
dark: the switches came at 0.003 to 0.016 of the day, with the night at 0.80 to 0.96. By 0.05 of the day the sky is
close to the new light and by about 0.15 it has settled. The change is not seen happening. The light and the season
alternate every two turns, which is the game's calendar (a turn is a season of it).

Found and mended in the watching: under the rainy light the evening sun grew brighter than noon (0.80 to 1.12), because
the evening's strength was one fixed figure, above the overcast sun's. It is now a share of the day's: 0.64 to 0.70
in the rainy evening against 0.70 at noon; 2.2 to 2.9 in the dry against 2.9.

**Cost.** Frame gaps over 40 s, about three evenings, twice each way: 99% of frames at 17.1 ms with the sunset, 17.0
without; the slowest frame 33 and 19.5 ms with it, 17.4 and 23.2 ms without. No frame over 50 ms.

Not done: no sunrise (the morning keeps the day's sun); a fixed picture (`shot=`) stands at 0.4 of the day unless
`day=` is given; the wet darkening has no shine. Not through studio QA. Daniel has not looked.

## C1: the frame-rate floor, read in a visible browser (Daniel, 2026-12-18: "30 fps floor on the laptop, go on with C1")

**The floor:** 30 frames a second on the laptop (plan question 7). This laptop is the machine measured. It has two
graphics chips: an integrated AMD Radeon 610M, which drives its own panel (1920 by 1200 at 125%, 60 Hz), and an
NVIDIA GeForce RTX 5060 Laptop, which drives the external screen (1920 by 1080). Chrome uses the AMD chip unless told
otherwise; it was on mains power, Balanced plan.

**How:** `tools/qa/fps3d.mjs` gained a visible mode (`C16_VISIBLE=1`, a real window placed by `C16_WIN`, the page at
the window's own size), `C16_VSYNC=1` (the screen's frame cap kept, so the figures are what a viewer gets),
`C16_GPU=high` (the NVIDIA chip), `C16_SHOTS=1` (a picture of each row), and three sets: `c1` (the stream's views with
turns arriving at 12 s a turn, then paused), `c1why` (one cost off at a time) and `c1look`. The full 8192 shadow map
was used in every row. Test servers on the real map, offline brain.

| Frames a second (mean) | Panel, AMD | External 1920x1080, AMD | Panel, NVIDIA | External 1920x1080, NVIDIA | Panel, AMD, 1586 layer |
|---|---|---|---|---|---|
| Plaza, turns arriving | 59.5 | 55.1 | 52.5 | 59.9 | 59.2 |
| Whole city, turns arriving | **34.8** | **37.0** | 58.4 | 59.9 | **40.3** |
| Close | 59.9 | 59.9 | 49.6 | 59.9 | 59.5 |
| Street | 59.7 | 59.9 | 38.5 | 59.9 | 59.3 |
| Harbour | 59.7 | 59.9 | 45.5 | 59.9 | 59.2 |
| Follow | 59.7 | 55.8 | 43.9 | 59.9 | 59.3 |
| Plaza, paused | 59.2 | 63.2 | 37.0 | 59.9 | 59.9 |
| Whole city, paused | 57.3 | 42.9 | 58.8 | 59.9 | 45.8 |

(`c1/fps3d_c1_*.json`: also the 95th-percentile and the worst frame of each row.)

**What it says:**

- **The floor holds on the laptop's own chip in every view.** The whole city is the only view near it: 33 to 37 with
  turns arriving on the 1600 layer, 40 on 1586. With the frame cap off it stays at 33 to 37 whatever is switched off
  (labels, smoke, the crowd, every effect with `fx=0`, turns paused: `c1why`): the whole city's cost is drawing a
  million triangles over the whole picture, which is C2 and C3's work.
- **On the NVIDIA chip and its own screen, every view holds 60**, the whole city included: the stream's size, at the
  screen's cap.
- **The NVIDIA chip on the laptop's panel is worse than the AMD's** (37 to 58): the panel is wired to the AMD chip, so
  each frame is copied across, and frames miss the screen's beat (they come at 17 or 33 ms). For the stream: run the
  browser (or OBS) on the NVIDIA chip and show it on the screen that chip drives. Windows chooses the chip per program
  (Settings, Display, Graphics); that setting is Daniel's to make, not changed here.
- **The 1586 layer stalls once a turn.** With turns arriving every view there had one frame of 130 to 200 ms; paused,
  none. It is the town redrawn as houses change their stage each turn. The mean does not show it; a viewer would see
  a hitch once a turn. Not mended here: it belongs with C4 (a map redraw on the 1586 layer) or C2.
- **Seen on a real chip in a visible window, at last:** the 8192 shadow map (crisp), the darkened corners (faint at
  these distances) and the sea's edge (shallows, foam, glints). `c1/laptop_amd_*.jpg` and `c1/external_nvidia_*.jpg`:
  the plaza, the close view and the harbour on each.

**Not sure, and not done:** visible windows are touchy. Twice a run stopped drawing after its first row (the page
reported itself hidden; the window was likely covered or moved while the laptop was in use), and those runs were
repeated. The same row moved by up to a quarter between runs (the whole city paused: 57 and 43 on the AMD chip). With
the frame cap off, single frames of 0.6 to 1.3 s appeared that no capped run had; those runs are kept only for the
comparison of costs. OBS itself, and the machine that will stream, if it is not this laptop, were not measured. Not
through studio QA.

## C2: fewer triangles, and the 1586 hitch (Daniel, 2026-12-18: "go on with C2 and fix the 1586 hitch")

**What was found first:** the buildings were not the main cost. With the frame cap off on the AMD chip, the whole
city ran at 39 to 41 frames a second; without the buildings 44, without the ground 77, without both 156, and at half
the resolution no faster. The view was bound by triangles, and the ground's 179,000 one-tile faces (360,000
triangles) cost more than the buildings' 330,000 faces.

**What changed** (all in `static/vista3d/main.js`):

- **The ground** merges tiles of one height and one colour into faces of up to 16 by 16 tiles (`?rect=N` sets the
  size); a wall along the ground's steps merges the same way. Each tile's shade, which the old mesh carried on its
  own corners, is kept in a small picture (one pixel a tile) that the shader reads. 179,000 faces became about
  8,800. That picture is read at the middle of each pixel's covered part (`centroid`) and a hair inside the face:
  read at the pixel's centre, which on a face's edge can lie outside it, it took the next tile's shade and left
  blue specks along the ground's edges. Merging only within one colour keeps the line between street and plaza
  straight; merged across colours, it was a staircase.
- **The buildings** lose the faces nobody can see: a box's bottom on the ground and any face pressed against another
  box (a quarter of them on both layers). The rest are sorted by the way they face and by 32-tile blocks, and each
  frame draws only the blocks in view whose faces turn towards the eye. The hidden faces stay in the mesh and are
  drawn only when the shadows are drawn (once, and at each step of the sunset): without them light leaked beside
  pilasters and under ledges. `?cull=0` draws every kept face every frame; the faces dropped as hidden stay dropped, so it is not the drawing before C2 (studio QA, 2026-12-18: 917,000 triangles against 1,075,000).
- **A redraw** (the map changes: each turn on the 1586 layer) keeps its shaders instead of compiling them anew,
  rewrites only the ground's changed tiles (and its faces only when a height or a colour changed), keeps the bay
  and its boats when nothing near the water moved, and is spread over seven to nine frames (the city's faces in two,
  the bay in three when it is made again). `window.__rebuild.steps` holds each step's time.

**Measured, frame rates** (visible window on the laptop's panel, AMD chip, screen cap kept, `c1` set as in C1;
`c2/fps3d_c1_laptop_vsync_c2.json` and `..._1586_c2.json`):

| | 1600 before (C1) | 1600 after | 1586 before (C1) | 1586 after |
|---|---|---|---|---|
| Whole city, turns arriving: mean fps | 34.8 | **48.1** | 40.3 | **54.0** |
| Whole city, paused: mean fps | 57.3 | 51.7 | 45.8 | 56.3 |
| Whole city: triangles a frame | 1,085,000 | 341,000 | 678,000 | 254,000 |
| Plaza: triangles a frame | 1,081,000 | 128,000 | 679,000 | 128,000 |
| Worst frame with turns arriving, every view but the whole city | 23 to 60 ms | 18 to 36 ms | 66 to 151 ms | **25 to 37 ms** |
| Worst frame, whole city, turns arriving | 93 ms | 67 ms | 197 ms | **71 ms** |

Every other view holds 60 on both layers, as before. The paused whole city on 1600 moved between C1's own runs by a
quarter (57 and 43), so its 52 is within that spread.

**Measured, the redraw** (headless Chrome on the AMD chip, 1586 layer, screen cap kept, a turn every 4 s for 60 s;
`logs/refit/hitch_capped.mjs`, scratch): before, 22 frames over 50 ms in 12 redraws, the worst 117 ms; after, 5
over 50 ms in 8 redraws, the worst 100 ms (the first redraw, before the browser has warmed), none over 100. Each
redraw's steps are now 3 to 40 ms (ground 12 to 36 ms when tiles changed, the bay 32 to 39 ms in its first step
when it is made again). The boats sail the same as before after a redraw (the boat counters of the old and new
script agree over 40 s).

**The picture** (old and new script, same fixed shots on the same server, share of pixels off by more than 16 of
255): whole city 0.10%, plaza 0.02%, close 0.08%, harbour 0.09%, back 0.03%, street 0.10%; 1586 whole city 0.16%,
plaza 0.11%, harbour 0.13%, street 0.14%. Two runs of the old script differ from each other by 0.01% to 0.11%; what
differs is the scrolling price line, the flag and a few single pixels. The whole city has 11% of its pixels off by
more than 2, all on the water: its per-tile ripple is now read once a pixel instead of blended at the tile's edges;
the mean difference is nil and it looks the same. The contact sheet: 0.002%; night 0.10%; rain differs only in its
random streaks. `c2/01` to `04`: the whole city and the 1586 plaza, before and after.

**Tests:** `pytest -m "not slow"`: 669 passed, 1 skipped.

**Not done, and seen:** the whole city with turns arriving still has one frame of about 70 ms a turn (the city's
faces handed to the chip after a redraw, and the shadows drawn again). The paused whole city on 1600 does not gain.
C3 (the whole-city view) is the place for both. Not through studio QA.

## C3: the whole-city view (Daniel, 2026-12-18: "go on with C3")

**What was found:** after C2 the whole city was no longer slowed by its triangles but by its pixels: at half the
resolution it ran at 211 frames a second against 58 (frame cap off, AMD chip), and with the shadow switched off at
137. The shadow's map is 8192 texels square (a texel a twentieth of a tile, for the crisp shadows Daniel asked for on
2026-12-16), and each pixel reads five texels of it around its spot. From the whole city one pixel covers 0.18 to
0.31 tiles, four to six texels, so neighbouring pixels read texels far apart in a picture of 256 MB and the chip
waits on its memory. The same view with a 4096 map ran at 95, with 2048 at 108; the plaza, with 8192, at 150.

**What changed** (`static/vista3d/main.js`, `pickShadow`): up to two smaller maps are kept beside the 8192 one (4096
and 2048). Each frame the smallest is used whose texel is no wider than 1.3 pixels at the middle of the screen
(`light.shadows.far_pixels`, `far_levels` in `studio/voxels.json` if ever wanted; neither is set, the defaults are in
the code), with a margin so the eye on the edge does not swap them back and forth. A map is drawn again only when it
comes into use and the shadow has changed since it was last drawn. The whole city uses 2048; the plaza, the close
view, the street, the harbour, the back view and the follow view keep 8192 (measured: a pixel there covers 0.005 to
0.025 tiles). `?sfar=0` keeps the one map. `tools/qa/fps3d.mjs` now reports the map in use, not the largest.

**Measured, frame rates** (visible window on the laptop's panel, AMD chip, screen cap kept, `c1` set as in C1 and
C2; `c3/fps3d_c1_laptop_vsync_c3.json` and `..._1586_c3.json`, taken before the tool reported the map in use, so
their `shadow_map` reads 8192 throughout):

| Whole city, mean fps | C1 | C2 | C3 |
|---|---|---|---|
| 1600, turns arriving | 34.8 | 48.1 | **59.3** |
| 1600, paused | 57.3 | 51.7 | **59.8** |
| 1586, turns arriving | 40.3 | 54.0 | **59.7** |
| 1586, paused | 45.8 | 56.3 | **59.9** |

Every view now holds the screen's 60 on both layers. Frame cap off (headless, AMD chip): the whole city 105 frames a
second, 56 with `?sfar=0`. Jumping between the plaza and the whole city (keys `0` and `f`, four times each way) held
every frame at 17 ms; with one map the whole city's frames were 33 to 34 ms. The first draw of the whole city after a
redraw on 1586 takes 9 to 23 ms (36 to 50 in C2): its shadow is drawn on the smaller map.

**What is left:** one frame of 50 to 70 ms a turn in some views with turns arriving (the worst frame of each row:
1600 22 to 62 ms, 1586 23 to 71 ms). It is a step of the redraw and the first draw of the new town falling in one
frame, and it moves between runs with what else the laptop is doing (in C2 the same rows read 18 to 37 ms on 1600).
A second run on 1600 after the tests (`c3/fps3d_c1_laptop_vsync_c3b.json`, which reports the map in use: 2048 for the whole city, 8192 elsewhere) had every row at 59.8 or 59.9 and its worst frames at 17 to 36 ms (the whole city 29). Headless, capped, 60 s of the 1586 whole city with a turn every 4 s: three frames of 50 to 51 ms, none longer.

**The picture** (share of pixels off by more than 16 of 255, against C2's script): plaza 0.10%, close 0.10%, harbour
0.08%, back 0.10%, street 0.10% (the price line and the flag, as between two runs of one script); the whole city
0.84%, at sunset 0.38%, the plaza at sunset 0.10%. What changes in the whole city is the edge of each shadow, a
little softer. `c3/01`: a part of the whole city at three times its size, with the 8192, 4096 and 2048 maps, left to
right; `c3/02`: the whole city after.

**Tests:** `pytest -m "not slow"`: 669 passed, 1 skipped.

**Not sure, and not done:** the switch between maps while the eye zooms slowly (the shadow's edge softens a little at
the moment of the switch, at about 190 tiles from the eye for 8192 to 4096) was not looked at in a visible window.
The NVIDIA chip was not measured again (it held 60 already). Not through studio QA.
