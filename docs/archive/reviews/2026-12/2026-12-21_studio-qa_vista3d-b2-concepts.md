# Studio QA: the three B2 concept pictures (Vista 3D, plan B2): landmarks, harbour and wall, poor quarter

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Reviewed: `art_raw/concept/landmarks_concept_1.jpg` (task `de03c98f`), `harbour_concept_1.jpg` (task `17548808`) and `poor_concept_1.jpg` (task `4cd919f9`), all nano-banana-pro, 2752x1536. Checked against their one input, `art_raw/concept/city_concept_approved.jpg`; against the requests `concept_landmarks`, `concept_harbour` and `concept_poor` in `studio/voxels.json` (their `lines`); against `scale`, `walls`, `roofs`, `stone` and `ships` in the same file; against today's 3D view of the same places (`logs/b2/ref/landmarks.jpg`, `harbour.jpg`, `wall2.jpg`, `poor.jpg`); and against the stage-1 note's concept section (`2026-12-15_studio-qa_vista3d-stage1.md`). Worktree `c16-vista-3d` at `5286eca`. Filed as returned; nothing here has been fixed.*

**Recommendations** (Daniel decides):
- **Landmarks: APPROVE WITH NOTES.** A good target for the four buildings' shapes. The flag is the modern Spanish flag and must not be copied. The town hall is barely in the picture, so it is not a target for that building.
- **Harbour and wall: APPROVE WITH NOTES.** A good target for the rampart, the bastion, the sheds, the piers and the cargo. Do not copy the salmon colour of the wall and the fort, which is nearly the roofs' colour, or the ruler-straight stepped shore.
- **Poor quarter: APPROVE WITH NOTES.** A good target for the huts, the yards and their things. The lime-green background houses, the T-shirt figure and the square hay bales must not be copied.

**If any of the three is to be shown to the audience** (a post, a title card), these need a redo first:
- landmarks: the flag;
- poor quarter: the green houses and the figure in the background.

The harbour can be shown as it is.

Coordinates are in pixels of the 2752x1536 pictures, as x range, y range. Working crops and the colour script are in `logs/qa_b2/`.

## What was reviewed, and how

- Each picture whole, then shown at half size beside the approved city concept, then in crops at 1:1.
- Colours: each picture clustered into 12 colours (`logs/qa_b2/palette.py`) and set beside the city concept's. Flat faces were sampled at points (`sample.py`), and only lit faces are quoted. Several points fell in shade and were discarded. **Treat the hex values as a guide to hue and to one thing's darkness against another's,** as in the people note.
- Scale: the pictures were set against the game's footprints (`static/buildings.json`: `catedral` 4x5 at scale 1.4, `palacio_gobernador` 6x4, `palacio` 5x3, `aduana` 3x4, `baluarte` 3x3, `muralla` 3x1, `bohio` 2x2, `rancho` 3x2) and against `scale` (a block is 0.25 tile; a person is 0.9 tile, about 3.6 blocks).

### What holds for all three

- **Light: PASS (A4).** All three have the city concept's warm, low sun from the left. Shadows fall to the right and slightly down (the cathedral's across the square; the galleon's on the water; the huts' on the lanes).
- **Camera.** The landmarks and the harbour are closer than the city concept, and the poor quarter closer still, as asked. Nothing here is a camera to copy.
- **Surface texture is new.** The city concept's walls are smooth and flat (stage-1 note: "smooth and untextured"). Here, stone, brick and thatch carry block-sized noise in colour: the cathedral's walls, the customs house's ashlar, the rampart, the fort, the cane and the thatch. That is a step away from the approved style and from what the 3D view draws (flat faces). **Do not copy it.** Each block's own colour would need its own faces, which would undo C2's savings.
- **People are tiny against the doors.** The cathedral's side door (450-530, 620-800) is about three times the height of the man beside it (150-180, 620-670). In the game a person is about a door's height. **Take proportions and the number of bays from these pictures, never the size of a building against its people.** The figures themselves are not a target; B1 settled the people.
- **The green slabs come back** (stage-1 note):
  - landmarks: by the palace (1680-1760, 220-260); a green cube on the square (690-750, 1456-1520);
  - harbour: among the houses, upper left (190-250, 90-130).
  
  Ignore them.
- **No lettering** in any of the three. No error marks, magenta or placeholder boxes (F2, G1, G2: PASS).
- **The background houses** in all three are the city concept's white box with a dark T-shaped door and bar, in identical rows. They add nothing new; the kit already does better.

## 1. Landmarks (`landmarks_concept_1.jpg`)

### Checklist (D, A and F3 apply; E judged for scale only)

```
A1 PASS   nothing cuts through anything. The scaffolded tower (1100-1470, 30-700) stands
          clear between the cathedral and the palace.
A2 FAIL   (as a target) the town hall (2410-2752, 440-1000) is cut off by the right edge, and the
          customs house in front of it hides its ground floor and arcade. About a third of it shows.
A3 PASS   the buildings stand on the square's paving and the blocks' earth.
A4 PASS   one sun, from the left.
A5 PASS   one family with the city concept: the same roof courses, the same white, the same balconies.
          The cathedral's coral and the customs house's grey-beige stone are new and fit.
A6 PASS
D1 PASS   the cathedral (140-1280, 80-920) is plainly the largest and faces the square through its door
          (960-1060, 620-830). The palace (1560-2620, 130-820) is second, with its arcade on the square.
D2 PASS   open centre, a fountain (1370-1620, 840-1030), stalls kept to the lower left (60-1260, 940-1440).
D3 PASS   nothing on the square overlaps.
E1 CANNOT TELL / see "What holds for all three": the figures are about a third of a door.
F3 FAIL   the flag on the palace (1890-1990, 300-410): red-yellow-red with the arms in the yellow band,
          the Spanish flag of 1785 and after (the arms are modern). Daniel ruled the Cross of Burgundy
          everywhere (2026-12-18, recorded under `ships` in voxels.json); the 3D view already flies it
          (logs/b2/ref/landmarks.jpg, by the palace). The flag is also the brightest, most saturated
          thing in the picture.
```

### The request, line by line

```
cathedral: long nave of pale coral-stone blocks, terracotta roof                PASS
plain stone front, one great arched door beneath a stepped gable                PASS  a grey-beige stone frame on the coral,
          the door arched in steps, a cross on the gable's peak, a small grilled window above
stump of a square bell tower still being built, with wooden scaffolding          PASS  (1100-1470, 30-700),
          two arched openings a side, open top
palace: two storeys, white, stone arcade, long dark balcony, hipped roof, flag  PASS  and a patio inside
          (1940-2280, 170-330), which was not asked and is right for the period. Flag: see F3
town hall with its own arcade and balcony, next to the palace                    PARTLY  present in rose, but cut off (A2)
customs house at the corner nearest the harbour, broad stone warehouse, great doors  PASS  (1750-2600, 760-1520),
          by the water (2480-2752, 1200-1536)
stone fountain, cream paving, palms, stalls under thatch and cloth, box figures  PASS
no text                                                                          PASS
```

### Palette against the city concept and the data

- **Roofs:** the same terracotta (lit about `#b26131` to `#b76634`; city about `#a6542a`). A shade more orange, because the picture is closer. Keep `roofs.tile` `#be6236`.
- **The palace's white:** lit `#cbbd9f`, the city's white in the same light. Data `#f1ead8`.
- **The paving:** cream checker, lit about `#d0bc8f` against the city's `#c7b386`. Slightly lighter and warmer.
- **The cathedral's coral:** a pale pink-orange (the tower's lit stone about `#cfa274`). It is not in `walls.PLAZA_MAYOR`, but a cathedral is its own building. It is told apart from the rose houses (`#dc9c82`) by its grey-beige trim. Acceptable as the cathedral's own colour; Daniel to confirm.
- **The customs house's stone:** grey-beige, close to `stone` `#bfae8a`. Fits.
- **The water** at the corner (lit `#428e9b`) is more turquoise than the city concept's (`#377b92`). Keep the game's water.

### Can it be built in blocks at our scale?

- **Cathedral: yes, with one change.**
  - The picture's nave is about 2.5 times as long as it is wide. The game's footprint is 4x5 tiles x 1.4 (about 22x28 blocks), so 1.25 to 1. Built in the footprint, the nave comes out short and wide.
  - Either keep the footprint and accept a stubbier nave, or ask whether the map can give the cathedral a longer plot. Do not stretch it over the street.
  - A stepped gable is what a sloping gable becomes in blocks anyway.
  - The arched doors are two or three steps of one block.
  - The tower's openings are one-block notches.
- **Scaffolding: only in part.** The picture's poles and braces are much finer than a block. In 0.25-tile blocks, a lattice round a tower about 1.5 tiles wide would become a cage of solid beams. Four corner poles and two or three plank rings carry the idea.
- **Palace: yes.**
  - 6 tiles is 24 blocks: six arches of three blocks with one-block piers.
  - Each arch is two steps.
  - The balcony is a dark band one block deep, with a row of gaps for the railing; the picture's balusters are finer than a block.
  - The windows' grilles become dark recesses.
  - The patio is an open well of about 8x4 blocks.
- **Customs house: yes.**
  - It is a long box with a gable to the square, a dark double door two blocks wide, and one-block pilasters down the side.
  - The ashlar joints and the door's iron rings are below a block. Ignore them.
- **The fountain is stacked blocks.** The 3D view already has one.

### Period

- **In period, and good:**
  - a cathedral still being built, with its tower unfinished (Cartagena's was built from 1577 and damaged by Drake in 1586);
  - an arcaded, balconied palace round a patio;
  - a stone customs house by the water;
  - thatched and cloth-covered stalls.
- **The flag** is the only modern thing (F3).
- **The tiered fountain is a point of reading, not an error.** Cartagena about 1600 had no running water: it lived on cisterns, wells and water carriers, and the game has water carriers. The request asked for the fountain and the 3D view already has one, so this is Daniel's call: a basin fountain stays, or a well-head or cistern mouth would be truer.
- **The stepped gable** also reads a little Flemish. In blocks it is unavoidable, and it was asked for.

### OBSERVATIONS

- OBSERVATION: behind the cathedral, a cluster of thatched huts (580-1120, 40-200) stands a street from the square. As a hint of the town's mix, that is right. The 3D view has stalls there, so nothing to change.
- OBSERVATION: palms on the square's lower left (0-1150, 1000-1536) stand on sand-coloured earth, not on the paving. That is the plaza's edge, and it is fine.
- OBSERVATION: the 3D view today (`logs/b2/ref/landmarks.jpg`) has the plaza's layout right: cathedral with tower, palace with arcade and balcony, the cabildo's arcaded house, fountain, stalls. What the picture adds is detail of form; the layout is already there.

### What to take from it

1. The cathedral: a pale coral body with a grey-beige stone frame round the front, a stepped gable with a cross, an arched door in steps, high narrow windows along the nave.
2. The unfinished square tower beside the front, open at the top, with two arched openings a side, and a light scaffold of corner poles and plank rings.
3. The palace round a patio: hipped roof, a full-length dark balcony on posts over a stone arcade of stepped arches.
4. The customs house: a long grey-beige stone box, its gable to the square, great dark double doors, pilasters down the side, crates by the door.
5. The cream checker of the paving, a shade lighter than the city's.
6. The thatched stalls with plank walls and one cloth awning in red: the stall rulings of B3 match.

### What to ignore

1. The flag. Fly the Cross of Burgundy (`ships.flag` and `ships.flag_cross`), as the 3D view does.
2. The town hall: too little of it shows. It needs its own look, or is built from the palace's arcade-and-balcony in rose, by ruling.
3. Size against people. Take proportions and bays, and fit them to the game's footprints.
4. Colour noise on stone and thatch; ashlar joints; balusters; window grilles; door rings; scaffold braces.
5. The green slab and cube; the identical background houses.
6. The water's turquoise.

## 2. Harbour and wall (`harbour_concept_1.jpg`)

### Checklist (A, B5, C and F3 apply)

```
A1 PASS   nothing interpenetrates. Ship 2 (1490-1880, 310-710) lies along the quay's edge; its bowsprit
          passes over the quay but does not cut into it.
A3 PASS   sheds, fort, crane and cargo on the quay; piers on water.
A4 PASS   sun from the left; the ships' and the bastion's shadows fall right onto the water.
A5 FAIL   (palette) the rampart, the bastion and the fort are one saturated salmon-terracotta
          (rampart face lit about #cb7950, fort lit about #dd8654). Against the roofs
          (sheds about #b46a3b lit) that is the same hue family, so wall, fort and roofs read as
          one material: brick and tile, not coral stone. The game's stone is #bfae8a, and
          today's fort and bastion are beige (logs/b2/ref/harbour.jpg, wall2.jpg).
A6 PASS
B5 FAIL   the shore below the rampart (0-2140, 1080-1400) is one straight diagonal cut into equal
          steps, a sawtooth: a straight line drawn in blocks. The request asked for an irregular shore
          and the checklist forbids a straight one. The upper right (2050-2752, 0-200) is better.
C1 N/A    as a whole (one stretch is shown, as asked). The stretch and its bastion line up and are
          continuous; the rampart turns inland at the left edge (0-400, 760-1100).
C2 PASS   both ships are on water. The piers start at the quay and run into the water:
          the long one (1870-2290, 260-430), the middle one (1740-1990, 370-500),
          the short one (1410-1600, 700-820).
C3 PASS   the crane (1090-1250, 530-760) and the cargo (880-1400, 680-940) are on the quay, apart.
F3 PASS   nothing modern. See Period.
```

### The request, line by line

```
the edge of the town of tile-roofed houses                                  PASS  (0-1000, 0-780)
a beaten-earth quay                                                         FAIL  the quay is cream checker paving,
          the plaza's, raised on a sheer edge; not earth. Today's view draws a dark brown dock
long open warehouses under tile roofs on wooden posts                       PASS  three (800-1970, 0-560)
wooden piers on posts into turquoise water                                  PASS
a small square stone fort with battlements beside the quay                  PASS  (540-910, 520-830), crenellated,
          one door, slit windows; but in salmon (A5)
the first stretch of the city wall: low, thick, coral stone, sloping outer face,
  walkway on top                                                            PASS  the outer face in five stepped courses,
          a broad walkway with a low parapet
an angled bastion with a pointed corner, a small round sentry box on its point,
  a few cannon                                                              PASS  (1660-2140, 890-1430): two domed
          sentry boxes (one on the point, one at the flank), four cannon on carriages
a wooden crane, crates, barrels and sacks                                   PASS
two-masted ships and a galleon, furled square sails, at anchor and at the piers  PARTLY  one galleon (2210-2590,
          40-560) and one smaller ship with three masts and a lateen mizzen (ship 2); both have their
          sails set, not furled; neither flies the Cross of Burgundy (the galleon a plain pale pennant)
small rowing boats                                                          PASS  three
irregular shore with sand and pale shallows                                 PARTLY  sand and shallows yes; irregular no (B5)
box figures of dockworkers                                                  PASS
no text                                                                     PASS
```

### Against today's view

- Today the 1600 layer's wall is a single tower on the beach and no rampart at all (`wall2.jpg`). The fort is a beige square keep with two crenellated towers (`harbour.jpg`).
- The picture gives the missing piece: a long, low, battered rampart with a walkway, ending in a pointed bastion with garitas and guns.
- The sheds on posts and the piers already look much like the picture's.
- What is new in sheds and piers is mainly cargo under the sheds and stacked on the quay.

### Can it be built in blocks at our scale?

- **Rampart: yes, directly.** Five courses each set back one block give the sloping face. At 0.25 tile a block, that is a wall about 1.25 tiles high, under a person and a half. It reads as low and thick, as asked. The walkway's parapet is one block.
- **Bastion:** a pointed plan in one-block steps.
- **Garitas:** 2x2 blocks with a stepped cap of two or three blocks. The picture's round dome is a stepped cone, which is what blocks give.
- **Cannon:** a one-block barrel on a one-block carriage.
- **Fort: yes.** It is a box with one-block merlons on every other block of the parapet.
- **Sheds and piers: yes,** posts one block square. The plank lines are below a block.
- **Crane: in part.** Its timbers are about one block; the rope and hook are below it. A post, a jib and a block at the end are enough.
- **Ships:** the game already has models (`ships.kinds`). The rigging lines, ratlines and deck clutter are far below a block. Ignore them.

### Period

- **In period:**
  - a battered rampart with a pointed bastion and garitas (garitas are Cartagena's emblem, though most surviving ones are later);
  - guns on carriages;
  - a galleon with a high stern;
  - a smaller three-masted ship with a lateen mizzen, right for about 1600;
  - a jib crane, barrels, sacks, crates, rowing boats.
- **The square crenellated fort reads medieval.** For a small coastal work of the 1590s it is acceptable, and the game's own fort already looks like this.
- **The ships' colours are not set.** The galleon's pennant is plain pale. The game flies the Cross of Burgundy, by ruling; keep that.

### OBSERVATIONS

- OBSERVATION: the water is a lighter turquoise (lit `#38929a` to `#3e9b9c`) than the city concept's (`#377b92`) and the game's (`ground["0"]` `#2f7fa8`). Keep the game's.
- OBSERVATION: the quay is raised on a vertical edge above the water, like a masonry quay. That shows the quay's edge well from the city camera and is worth keeping as a form, in the dock's own colour.
- OBSERVATION: the rampart stands between the quay and the open shore. Its left end turns inland and leaves the frame (0-400, 760-1100). It does not say how the wall meets the town; the map's 1600 layer will.

### What to take from it

1. The rampart's section: five stepped courses on the outside, a broad walkway, a one-block parapet on both edges.
2. The bastion: a pointed plan, guns on its platform, a garita on the point and one at the flank, each a small box with a stepped cap and a door slot.
3. Cannon as a dark barrel on a wooden carriage, set at the parapet.
4. The fort as a crenellated box with one dark door and slit windows (in stone colour, not salmon).
5. Open sheds: a long tile roof on a row of posts, cargo stacked beneath.
6. Cargo groups on the quay: crates in pyramids, barrels on end in rows, pale sacks in a heap.
7. The quay's raised edge with a sheer face to the water.
8. The jib crane as post, jib and hanging block.

### What to ignore

1. **The salmon colour of the wall and the fort.** Build them in `stone` (`#bfae8a`) or another stone colour Daniel picks, well apart from `roofs.tile`. If coral is wanted, use the cathedral's paler, pinker coral, never the roofs' hue.
2. The sawtooth shore. The coast stays uneven (B5).
3. The quay's cream paving. Keep the game's dock ground, or earth by the ruling for streets.
4. The ships' rigging, the set sails, the plain pennant. The game's ships, flying Burgundy, stand.
5. Colour noise on the stone; plank lines; ropes.
6. The turquoise water; the green slabs; the identical houses.

## 3. Poor quarter (`poor_concept_1.jpg`)

### Checklist (A, B, E for scale, F3 apply)

```
A1 PASS   the huts and yards do not cut into one another; fences meet at corners.
A3 PASS   every hut stands on earth; lanes between are bare earth (lit about #7f6d52 in light shade).
A4 PASS   sun from the left, as the others.
A5 FAIL   (palette) five background houses have lime-green walls (lit about #ccc864, shaded about
          #6e7530):
            1080-1540, 0-290;  1540-1800, 0-160;  1900-2380, 40-440;  2570-2752, 140-560;  600-800, 0-60.
          No green is in `walls` (INTERIOR: white, ochre, buff, pale blue, rose). The request asked for
          "lime-washed houses with tile roofs": the model read "lime" as the colour. These houses take up
          most of the top third and are the first thing the eye meets.
A6 PASS
B1 PASS   lanes, yards and the houses' plots are told apart (earth against packed yard).
E2 PASS   every figure on the ground.
F3 FAIL   (period, two points)
          1. The figure in the background street (1770-1810, 110-200) wears a white short-sleeved
             T-shirt and blue trousers. It reads modern, and with its square head and brown hair it is
             close to Minecraft's default character.
          2. The stacked square bales of straw (140-330, 920-1070 and beside the right-hand hut,
             2280-2370, 890-980) are machine-baled hay, a 19th-20th century shape.
```

### The request, line by line

```
small one-room houses of wattle-and-daub in earth and straw colours        PASS  the left hut (100-820, 430-1070)
          and the back centre hut (1320-1820, 170-580): earth daub, lit about #c19a56
some walls of upright cane                                                 PASS  the centre hut (940-1540, 300-840) and
          the right hut (2100-2710, 360-920)
steep palm-thatch roofs of layered straw-coloured blocks                   PASS  courses of blocks, steep gables;
          lit about #d0ab46 to #dbbb5a against roofs.thatch #c9a24f: the same straw, a shade brighter.
          (Palm thatch on the coast was often greyer and browner, but this matches the data.)
low doorways and small shuttered windows, no balconies                     PASS
yards fenced with wooden stakes                                            PASS
a cooking fire under a lean-to                                             PASS  two (860-1060, 900-1060;
          1810-2060, 1000-1160), clay stoves under plank roofs
a well                                                                     PASS  two, grey stone with wooden frames
          (1460-1670, 770-1040; 1520-1740, 1260-1530)
plantain and papaya plants                                                 PASS  but the papayas (1090-1660,
          1010-1536; 0-300, 80-280) are cut halves stuck on the trunk, which read as sunflowers
chickens, hammocks, clay pots                                              PASS
beaten-earth lanes                                                         PASS
behind them, the lime-washed houses with tile roofs of the richer streets  FAIL  green (A5); the white ones
          (600-1120, 60-440; 1800-2100, 0-100) are as asked
a few box figures in plain cotton at work                                  PASS  three in white by the fires and
          huts, one woman in brown and white (300-360, 380-480); the background figure, see F3
no text                                                                    PASS
```

### Against today's view

- Today's poor quarter (`logs/b2/ref/poor.jpg`) is the town's house with a flat, sand-yellow stepped roof in place of tiles. The houses are the same boxes as their neighbours, with the same windows and doors.
- The picture shows what is missing:
  - walls of earth and of cane;
  - steep, shaggy straw roofs;
  - huts smaller and lower than the town's houses, standing apart in fenced yards with their life outside (fire, well, pots, hammock, plants).

### Can it be built in blocks at our scale?

- **Huts: yes.**
  - A `bohio` is 2x2 tiles, 8x8 blocks. The picture's huts are about two people high to the ridge, which fits `min_height` and a person of 3.6 blocks.
  - The thatch is courses of blocks, each overhanging the one below: copy the overhang, not the block-by-block jagged texture.
  - Cane walls can be every other block column a shade lighter or darker. That is a colour per column, not new geometry.
- **Fences: with care.**
  - Stakes in the picture are about a quarter of a block wide. One-block stakes with one-block gaps would read as a stockade, and a quarter of fenced yards would add many boxes.
  - A low rail with posts every two or three blocks carries the idea at the city camera.
  - Judge the count against C2's triangle budget.
- **Small things:**
  - The fire under a lean-to, the well (a 3x3 block ring with two posts and a little roof) and clay pots (one block) are buildable.
  - Hammocks, chickens and the papaya fruit are below a block. Skip them, or make one dark block for a hammock.

### Period and how the quarter's people are shown

- In period: wattle-and-daub and cane huts with straw roofs; fenced solares with a kitchen fire outside; wells (Cartagena drew brackish well water); hammocks (taken from the native people, common in the Caribbean); plantains (here from the early 16th century) and papaya; chickens; clay pots.
- The T-shirt figure and the hay bales: see F3.
- The four people working at the huts are all dark-skinned and dressed in white cotton. A poor quarter of free and enslaved Africans and their descendants is right for Cartagena in 1600, and the game has a `BARRIO_ESCLAVO` zone. The faces are the same block convention as everyone's, with nothing exaggerated. As in the people note, the figures are not a source; skin comes from `people.skin` by hash.

### OBSERVATIONS

- OBSERVATION: the papaya fruit is drawn as a cut half with its seeds showing, which at a distance reads as a sunflower. If papayas are built, a cluster of two or three orange or green blocks under the crown reads truer.
- OBSERVATION: the wells' cold grey stone (lit about `#595852` in part-shade) is the only grey in the quarter. The game's `stone` `#bfae8a` would sit better.
- OBSERVATION: the picture is closer than any game camera. At the city camera the yards' clutter will be a few pixels. The huts' shape, size and roof colour, and the spacing in yards, are what will carry.

### What to take from it

1. The hut: a low one-room box, smaller and lower than the town's house, with a steep straw gable in overhanging courses and deep eaves.
2. Two wall kinds: earth daub (warm tan) and upright cane (striped straw-brown), told apart.
3. Low dark doorways and one small window with a plank shutter, no balcony.
4. Huts standing apart in fenced yards, with bare earth lanes between, not in terraces.
5. Yard things in a few blocks each: a fire under a plank lean-to, a well-head with two posts and a little roof, clay pots by the door, a plantain.
6. The thatch colour of the data (`roofs.thatch` `#c9a24f`), which the picture confirms.

### What to ignore

1. The lime-green houses. The richer streets behind stay in `walls.INTERIOR`, white first.
2. The T-shirt figure and every figure: people come from B1.
3. The square bales of straw.
4. Fence stakes at the picture's fineness; chickens; hammocks' cloth; the papaya halves.
5. The jagged texture inside the thatch and the cane, beyond one stripe per column.
6. The wells' grey.

## 4. What the stage-1 note asked these pictures to settle

| Asked (2026-12-15) | Settled? |
|---|---|
| A plaza view with the cathedral and palace | **Yes**, with the flag fixed in the build; the town hall only in part |
| A harbour and wall view | **Yes** for rampart, bastion, fort, sheds, piers and cargo; not the colour, not the shore |
| The poorer wattle houses with palm thatch | **Yes** for the huts and yards; the background houses no |
| No ceiba | Still none in any picture |
| The ordinary house's sameness | Not addressed: the same white T-door box fills every background |

## 5. Recommendation

**Landmarks: APPROVE WITH NOTES.** Notes:
1. The palace flies the Cross of Burgundy, never the picture's flag.
2. Fit the cathedral's form to its game footprint; take its bays and front, not its length.
3. The scaffold is a few poles and rings.
4. The town hall is not taken from this picture.
5. The fountain against the cisterns is Daniel's call.

**Harbour and wall: APPROVE WITH NOTES.** Notes:
1. Wall, bastion and fort in stone colour, clearly apart from the roofs; never the picture's salmon.
2. Shore uneven, not the sawtooth.
3. Quay in the game's dock colour, keeping the raised edge.
4. Ships stay the game's, with their flags.

**Poor quarter: APPROVE WITH NOTES.** Notes:
1. The green houses and the T-shirt figure are not copied.
2. No square bales.
3. Fences light, judged against the triangle budget.
4. Thatch in the data's colour.

**For a next request, if a picture is to be shown publicly:**
- **Landmarks:** name the flag outright ("a white flag with a red ragged saltire, the Cross of Burgundy; no other flag"), and frame the town hall whole beside the palace.
- **Poor quarter:** write "white lime-washed walls" (not "lime-washed"), "people in 1600 dress: long loose shirts, breeches or skirts, head cloths", and "straw in loose sheaves".
- **Harbour, if ever redone:** "grey-beige coral stone, the colour of sand, not brick" and "a ragged, curving shoreline".
