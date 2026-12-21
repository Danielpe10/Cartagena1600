# Studio QA: the rooms concept picture (Vista 3D, plan D, inside a building)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Reviewed: `art_raw/concept/rooms_concept_1.jpg` (task `d8265ac5`, nano-banana-pro, 2400x1792), the request `concept_rooms` in `studio/voxels.json` (its `lines`). Checked against its one input, `art_raw/concept/city_concept_approved.jpg`; against the approved B2 concepts and their note (`2026-12-21_studio-qa_vista3d-b2-concepts.md`); against `scale`, `grain` and `people` in `studio/voxels.json`; against what the route gives (`_house_room` in `c1600/server/spectate.py`) and the chains the buildings work (`c1600/sim/resources.py`, `c1600/buildings/mill.py`, `workshop.py`); and against `docs/view/VISTA_PLAN.md` section 7, D, and gate 1. Worktree `c16-vista-3d` at `6be7128`. Filed as returned; nothing here has been fixed.*

**Recommendation** (Daniel decides): **APPROVE WITH NOTES**, as a target for the bodega, the farm's storeroom, the room as a doll's-house cutaway, the chest and the goods as lots. **Not** a target for the sugar mill's press and ox, for the clothes rack, or for any mill or workshop other than these two trades. Two things in the request itself need putting right before the rest is built:
- the top-right room is a **mill** in the game's terms, not a workshop (finding 1);
- the picture gives no way yet to show **empty places**, **what was made this turn**, or **whose lot is whose** (findings 7 to 9).

**If the picture is to be shown to the audience**, the clothes on coat hangers (finding 4) need a redo first.

Coordinates are in pixels of the 2400x1792 picture, as x range, y range. The four rooms: top left the bodega (0-1200, 0-896), top right the weaving room (1200-2400, 0-896), bottom left the sugar mill (0-1200, 896-1792), bottom right the farm's storeroom (1200-2400, 896-1792). Working crops and the colour scripts are in `logs/qa_rooms/`.

## What was reviewed, and how

- The picture whole; each room at 1:1; the details cropped (chest, clerk's desk, porters, loom, clothes rack, press, hearth, tools and fields).
- Colours sampled at points (`logs/qa_rooms/sample.py`, `sample2.py`). Many points fell in shade or on objects and were discarded; only lit faces are quoted. **Treat the hex values as a guide to hue,** as in the earlier notes.
- Scale against `scale` (a block is 0.25 tile; a person 0.9 tile, about 3.6 blocks).
- The route's fields one by one against what the picture shows (the table under finding 7).

## Checklist (A, E for scale, F and G apply; B to D do not, as these are rooms)

```
A1 PASS   nothing cuts through anything; the four rooms stand apart on a plain dark ground.
A3 PASS   every room stands on its own floor slab, two or three blocks thick.
A4 PASS   (one light across the four rooms) warm and low, from the front right: it lights the inner face of
          the left walls (lit about #d5c29d) and leaves the back corners in soft shade. That is the mirror of
          the city concept's sun from the left, which does not matter here: the open side of a cutaway is where
          the light comes in, and the build's light is set in data. See observation 1.
A5 PASS   one family with the city concept: lime-white plaster, terracotta, warm wood, cream earth floors,
          straw thatch. The plaster is the city's white in the same light (city lit about #cbbd9f).
          One exception: the bodega's stone (finding 5).
A6 PASS
E1 PASS   (people against the rooms) the figures are about a door's height and a loom's: a person is about
          1.3 of the mill's press and about two-thirds of the bodega's doorway. For once the scale is right.
E2 PASS   every figure stands on the floor.
F2 PASS   no error text, magenta or placeholder boxes.
F3 FAIL   coat hangers and modern shirts (finding 4); the shipping pallets (finding 3); square pressed
          cotton bales with flat straps (finding 3); the sugar press and the idle ox (finding 2).
G1 PASS   no lettering anywhere: the ledger's page, the chest and the jars are blank.
```

## The request, line by line

```
four rooms, two by two, cutaway, roof and two front walls off, seen from slightly above   PASS
bodega: thick coral-stone walls                                PARTLY  grey ashlar with salmon stones scattered
          through it as a patchwork (finding 5), not a coral stone
beamed ceiling                                                  PASS  four beams (205-750, 75-290), cut at the
          cutaway; and a lintel over a back doorway (760-900, 215-410)
cane and cotton stacked in separate lots for different owners, each on its own pallet     PARTLY  three lots
          (cotton 160-435, 435-640; cane 325-630, 345-565; cane 490-750, 290-510), each on a pallet;
          nothing says whose (finding 9); the pallets are modern (finding 3)
part of the floor still empty                                   PASS  the front right half
a clerk at a small desk with a ledger                           PASS  (810-1000, 420-605), ledger and inkwell
porters carrying sacks                                          PASS  two (520-800, 435-605), bundles on the head
weaver's workshop of whitewashed adobe                          PASS  in form; but in the game this is a mill
          (finding 1)
two wooden looms                                                PASS  treadle looms in frames (1375-1660, 315-670;
          1670-1875, 205-490)
baskets of spun thread                                          PASS  three baskets (1570-1780, 490-725)
finished bolts of cloth and folded clothing on shelves          PARTLY  folded cloth on a shelf and a table, yes;
          and garments on coat hangers on a rail (2040-2245, 230-575) (finding 4)
one loom worked and one bench empty                             FAIL  the front loom has no bench at all; the
          empty place does not read (finding 8)
sugar mill: a wooden roller press turned by an ox               FAIL  a box frame with two horizontal rollers,
          a screw on top and a cart wheel cranked by hand (330-610, 1296-1586); the ox stands beside it,
          not yoked to anything (620-830, 1426-1616) (finding 2)
copper cauldrons over a brick hearth                            PASS  two pans set in a brick furnace with two
          fire mouths (640-1000, 1216-1466); the pans read as clay rather than copper (observation 3)
clay jars of molasses along the wall                            PASS  seven jars (150-600, 1186-1456) and a shelf
          of small pots
workers feeding cane                                            PASS  two at the press, a bundle of cane under it
country estate storeroom under a palm-thatch roof               PASS  thatch on rafters (1265-2340, 916-1176),
          in the data's straw (roofs.thatch #c9a24f)
bales of harvested cotton piled high                            PASS  (1355-1840, 1226-1566); their form, see
          finding 3
farm tools on the wall                                          PASS  sickle, forks, hoes (1670-2250, 1106-1396)
an open doorway onto green fields in rows                       PASS  (1920-2100, 1146-1426), and the rows run on
          outside the right wall (2280-2400, 1126-1486)
in every room an iron-bound chest, one open and full of silver  PASS  four chests; three are open and full,
          the mill's shut. See finding 6 on where the cash goes
small box figures in plain cotton at work                       PASS  white shirts and breeches, a dark belt;
          the clerk, see observation 4
no text                                                         PASS
```

## Findings

1. **The weaving room is a mill, not a workshop, in the game's terms.** A `mill` turns a chain's raw good into its middle good, and a `workshop` the middle good into the finished one (`mill.py`: "Consumes chain.raw -> produces chain.intermediate"; `workshop.py`: "intermediate -> finished"). In the textiles chain raw cotton becomes **cloth in the mill** (the looms), and cloth becomes **clothing in the workshop** (a tailor's shop: cutting table, shears, garments). The picture puts both trades in one room: looms, and then folded garments on shelves. The same holds for the other chains:
   - mill: sugar cane to molasses (this picture's bottom left), tobacco leaf to cured leaf, cacao beans to paste, grain to flour, livestock to cured meat, fresh fish to salted, raw indigo to cake, quinine bark to dried bark;
   - workshop: molasses to rum (a still), cured leaf to cigars, paste to chocolate, flour to bread (an oven), cured meat to sausages, salted to smoked fish, cake to dye, dried bark to extract, cloth to clothing.

   So the picture is a target for **two mills** (cloth and molasses), **no workshop**, the bodega and the farm. A room is wanted for each kind and chain the route can give (`type` plus `chain`), or a shared room with the chain's own machine and goods. The rest have no target yet (gate 1).

2. **The sugar press and the ox are wrong, and are not to be copied.**
   - The press is a box frame with two horizontal rollers, a screw with a T-handle on top and a cart wheel cranked by hand (330-610, 1296-1586). It reads as a laundry mangle or a cider press.
   - The ox stands beside it facing away, yoked to nothing (620-830, 1426-1616). The request said "turned by an ox", and nothing in the picture turns.
   - An animal mill (trapiche) in the Spanish Caribbean about 1600:
     - its rollers stood upright: two, or the three-roller mill that spread from about 1610;
     - the rollers sat in a heavy timber frame, the cane fed between them by hand;
     - a long sweep (mayal) came off the top of the middle roller, and oxen or mules yoked to its end walked a circle round it.
   - The grinding and the boiling were often two buildings, the mill under an open shed for the walking circle. One room holding both is a fair compression for the game.
   - In blocks: upright rollers as round-ish columns of 2x2 blocks in a frame, a beam over the top, the ox at its end on a ring of trodden earth. That needs a circle about four tiles across, so the mill room is wider than the others or the circle runs out through the open side.

3. **Three goods' forms are modern.**
   - **Pallets** (160-435, 600-640 and under each lot): the slatted pallet on stringers is a 20th-century shape. In 1600 goods stood on dunnage: loose planks or timbers laid on the floor, or a plank platform (tarima). Keep a base under each lot, because it helps to tell lots apart (finding 9), but build it as two or three timbers under laid planks.
   - **Cotton bales** (bodega 160-435, 435-640; farm 1355-1840, 1226-1566): bare white fibre pressed into square blocks with flat bands is the 19th-century press bale. Cotton about 1600 went in sacks or in bales wrapped in sacking or hide and tied with rope (fardos). In blocks: a sacking-coloured box with a darker cord round it. That also tells a bale of cotton from a bale of cloth or a sack of flour, which bare white fibre cannot.
   - **The cauliflower surface** of the bales is finer than a block in any case (finding 10).

4. **The clothes rack is modern** (2040-2245, 230-575): shirts with collars and button fronts, on coat hangers (a late-19th-century thing) on a rail, in an open wardrobe. Also striped towels on a towel rail (1910-2060, 230-345), which read as a bathroom. Garments about 1600 were kept folded, on shelves or in chests. The folded cloth on the shelves and the table is right; the hanging garments are not to be copied, and must go before the picture is shown publicly.

5. **The bodega's stone is a patchwork of two colours.**
   - The walls are grey-beige ashlar (lit about `#ab9b7c`, close to `stone` `#bfae8a`) with salmon stones scattered through them (lit about `#c48d5f`) at random, in clumps at the corners.
   - The approved block grain (`grain`, Daniel 2026-12-21) moves each stone a shade lighter or darker within its own colour. It is not a second hue.
   - Salmon is also the colour the harbour note said never to copy (it is close to the roofs).
   - Build the bodega in `stone`, or in the cathedral's coral if Daniel wants coral, with the approved grain, and never the patchwork.

6. **The chest is right, but a house has one cash and the picture has four chests.** The route's `gold` is the house's, not a building's. Put the chest in one room, for example the first room shown or the bodega's counting desk, and fill it by `gold`:
   - empty and open when bankrupt;
   - a shallow layer when poor;
   - full;
   - full with stacks on the floor beside it, as the bodega's (475-750, 575-800), when rich.

   The picture's open chest and the stacks beside it give exactly that scale. The irregular lumps in the chest are truer to the silver cobs (macuquinas) of 1600 than the neat round stacks beside it; both read as silver.

7. **What the route gives, against what the picture can show:**

   | Route field | In the picture | Readable? |
   |---|---|---|
   | `gold` | the chest, open and full | yes, see finding 6 |
   | `goods` (the house's own) | cotton in the farm's store | yes, by kind (white bale, green cane, red jar, folded cloth) |
   | `stored` (in others' bodegas) | lots in the bodega | partly: whose they are does not show (finding 9) |
   | building `workers` / `room_for` | one to three figures a room | **no**: no empty places (finding 8) |
   | `made` this turn | nothing marks it | **no** (finding 8) |
   | `fields` | rows outside the farm's door | as a backdrop; the number of fields does not read |
   | bodega `capacity` / `used` | the empty half of the floor | partly: no bays, so how much room is left cannot be judged |
   | bodega `tenants` | lots on separate bases | **no owner shown** (finding 9) |
   | bodega `dock_workers`, `clerks` | the porters, the clerk | yes, a good match |
   | `material` | stone bodega, plaster mill and loom room, thatched farm | yes (the example finca is `thatch`: the bottom right) |
   | `condition` | not shown, not asked | no |

8. **Empty places and this turn's making are missing.**
   - The only empty place asked for, the loom's bench, is not there: the front loom has no seat (1375-1660, 315-670).
   - A house's buildings run to many hands (the example finca has 19), more than a room can stand as figures. Choose a rule. The picture suggests two:
     - **one place for each worker the building has room for** (a seat at a loom, a spot at the press, a hoe on the farm's rack), filled by a figure or left empty, at one place for every so many hands when the numbers are large;
     - the farm's hands out in the rows through the door, where field work is.
   - **What was made this turn**, the route's `made`, has no mark. Give it a fixed spot: at the machine's out-side (the cloth table by the looms, the jars nearest the hearth), or a fresh lot on top of the store.

9. **Whose lot is whose does not show** in the bodega. Three lots stand on three bases, and the two cane lots are identical; nothing says whether they are one house's or two.
   - The route gives each tenant's goods apart. Mark each lot with its house:
     - a cloth or a painted mark in the house's colour on the base;
     - or a small hanging board with the house's sign (no letters);
     - and an aisle between tenants, so one house's lots stand together.
   - **Fill against capacity** wants the floor divided into bays, with timber sills or a line on the floor. Full bays and empty bays then read as `used` against `capacity`. The picture's empty half shows the idea but gives no measure.

10. **What is finer than a block, and how to build it.** At 0.25 tile a block, a person is about 3.6 blocks tall. Most of a room's furniture (loom posts, table legs, shelf boards, tool handles, the clerk's chair) is about a tenth of a person thick, which is under half a block. Built in quarter-tile blocks, a loom would be a solid lump and a hoe as thick as a man's body.
    - The rooms need a finer block of their own, as the people already have (their belts, brims and aprons are below a block). For example, an eighth of a tile (a person 7 blocks) or a sixteenth (14 blocks).
    - Then the picture's grain can be followed nearly as drawn: its looms, tables and racks are already squared timbers.
    - Even at a finer block, do not copy:
      - the looms' warp threads, heddle cords and pulleys (draw the warp as one pale plane);
      - the cane as hundreds of single stalks with their node rings (a bundle is a green box with a striped end and a cord);
      - each coin as a cylinder (a stack is one box; the heap in the chest one lumpy top);
      - the cauliflower surface of the cotton;
      - the speckle inside each stone and in the floor;
      - the thatch's ragged straw fringe (overhanging courses, as the poor quarter);
      - the spoked wheel;
      - the chest's straps, hasp and studs (one darker band).
    - **Triangle budget:** one room is in view at a time, so the room's own furniture is cheap. The cost is in the goods. 234.6 units of cotton must not become hundreds of bales: show one bale for so many units, with a cap on each lot's height, drawn as instances or merged per lot.

## Period

- **In period, and good:**
  - a stone bodega with a beamed ceiling, a clerk with a ledger and porters (the clerk's spectacles are in period);
  - treadle looms in frames, brought by the Spanish to their workshops (obrajes);
  - baskets of thread;
  - pans set in a brick furnace with fire mouths, the train of pans (tren de pailas) of a sugar house;
  - clay jars (botijas);
  - an iron-bound chest of silver;
  - a thatched storeroom with sickle, hoes and forks, its door opening on the fields.
- **Not in period:** the press and idle ox (finding 2), pallets and pressed bales (finding 3), coat hangers and modern shirts (finding 4).
- **Cane in a harbour bodega** is odd for 1600, as cut cane spoils in a day or two and was milled where it grew. The game trades `sugar_cane` as a good, so the bodega may hold it. If a room shows it, molasses jars or cloth make a likelier bodega lot.
- **The farm's tools lack the machete,** the Caribbean field tool. An observation, not an error.

## OBSERVATIONS

1. The light comes from the front right in all four rooms, the mirror of the city concept's. For a room seen through its open side that is natural, and the build sets its own light. Keep it warm and low, as here.
2. The farm's roof is cut along a diagonal over the back walls (1265-2340, 916-1176), so its ridge runs along the walls' tops. That is a cutaway convention, not a roof form. In the build, a room is either roofless or shows its roof's cut edge; it does not copy this half-roof.
3. The sugar pans read as terracotta clay, the jars' colour (the pans at 700-1000, 1216-1330). Copper pans want a darker, browner copper, told apart from the clay jars.
4. The clerk (810-1000, 420-605) has brown hair and a short brown beard on a square head, close to Minecraft's default character, as the poor quarter's background figure was. The figures are not a target in any case: people come from B1, and faces stay plain (`people.about`).
5. The fields outside the farm are rows of green bushes with no white bolls; for a cotton farm (`chain: textiles`) a few white blocks on the plants would say cotton.
6. The bodega's beams stop in mid-air at the cutaway (205-750, 75-290). That is fine for a cutaway, but in the build each beam should end at the cut wall's line, not short of it.

## What the picture is a target for (approved_for)

1. The room as a doll's-house cutaway: two back walls standing, two front walls and the roof off, on a floor slab a few blocks thick, seen from slightly above.
2. The bodega: thick stone walls (in `stone` with the approved grain), a beamed ceiling, a back door, a clerk's desk with a ledger, porters; lots standing apart on their own bases with an empty part of the floor.
3. The farm's storeroom: white plaster under a thatch on rafters, tools on a wall rack, a door opening on field rows outside, the harvest heaped inside.
4. The textile **mill** (the game's raw cotton to cloth): two treadle looms, baskets of thread, folded cloth on shelves and a table.
5. The sugar **mill**'s boiling side: a brick furnace with fire mouths and two pans, clay jars along the wall, a shelf of pots, cane in bundles.
6. The chest: iron-bound, open, filled by the house's cash, with stacks beside it when it overflows.
7. Goods told apart by form and colour: bales, cane bundles, jars, folded cloth.
8. The palette: the city's lime-white, cream earth floors, warm wood, terracotta, straw.

## What it is not a target for

1. The sugar press and the ox (finding 2): build an upright-roller mill with a sweep and the ox yoked to it, from a new picture or from Daniel's word.
2. Any **workshop** (finding 1), and any mill but cloth and molasses: no target yet.
3. Pallets and pressed, strapped bales (finding 3).
4. The clothes on hangers and the towel rail (finding 4).
5. The two-colour patchwork of the bodega's stone (finding 5).
6. Four chests: one chest a house (finding 6).
7. Anything finer than the room's block (finding 10): warp threads, single cane stalks, coins one by one, the cotton's surface, speckle, straw fringe, spokes, straps.
8. The figures and their faces (observation 4).
9. The half-roof cut along the walls (observation 2).

## For a next request, if one is made

- Name the kinds as the game has them: "a mill turns the raw crop into the half-made good (looms for cloth, a cane press and boiling pans for molasses, a millstone for flour, a curing barn for tobacco); a workshop finishes it (a tailor's table, a still for rum, a bakery's oven, a cigar-roller's bench)".
- For the sugar mill: "a trapiche with two or three upright wooden rollers in a heavy frame; a long beam from the top of the middle roller to an ox yoked to its end, walking a circle of trodden earth".
- "Goods on plank platforms or timbers, not pallets; cotton in sacking-wrapped bales tied with rope; garments folded on shelves or in chests, no hangers".
- "Each owner's lots marked by a cloth of one colour; the floor divided into bays by timber sills, some empty".
- "Empty stools and empty places at the machines for missing workers".

## Second picture (`rooms_concept_2.jpg`)

*2026-12-21, recheck by the same reviewer. Reviewed: `art_raw/concept/rooms_concept_2.jpg` (task `f83a92be`, nano-banana-pro, 2400x1792). Its request is the second `concept_rooms` (six rooms, 3x2, written from this note's "next request"), and the first picture is now `concept_rooms.rejected`. Judged as the first: the city concept for style, the period, the house route and the block budget. Crops and colour scripts: `logs/qa_rooms/s2_*`, `s2z_*`, `sample3.py`. Filed as returned; nothing has been fixed.*

**Recommendation: APPROVE WITH NOTES.** This is a much better target than the first.
- It covers every kind the route gives: two mills, two workshops, the bodega and the farm.
- It shows whose lot is whose, empty places at two machines, and one money chest.
- **Do not copy:** the garments on coat hangers and the collared, shop-folded shirts in the tailor's room (finding 4 is not fixed); the trapiche's gallows and screws, and its sweep coming off the frame (S1); the cotton field inside the farm's room (S3).
- **If it is to be shown to the audience:** the tailor's rail needs a redo first.

Rooms, in pixels of the 2400x1792 picture:
- top row: bodega (40-830, 60-800), sugar mill (830-1600, 90-880), cloth mill (1580-2400, 100-880);
- bottom row: farm (0-820, 900-1792), tailor (800-1620, 920-1792), distillery (1580-2400, 920-1792).

### Checklist

```
A1 PASS   the six rooms stand apart; the sugar mill's open floor reaches the bodega's wall (830, 300-650) but
          nothing cuts through.
A4 PASS   warm, low light from the left, as the city concept: the bodega's awnings throw their shade to the
          right. Better than the first picture, which was lit from the right.
A5 PASS   one family: lime-white plaster (lit about #dac298), grey-beige stone (lit about #b4a18a to #c6b6a9,
          close to `stone` #bfae8a), warm wood, brick, straw thatch. Three rooms have plank floors where the
          city has earth; that is right for workshops.
E1 PASS   people are door and loom height; the ox is about a person's height at the shoulder.
F2 PASS
F3 FAIL   the tailor's garments on coat hangers, and shirts folded with collars (S4); the trapiche's iron
          screws (S1).
G1 PASS   no lettering. The marks on the tailor's folded shirts (1200-1380, 1060-1160) are collars, not
          letters.
```

### The first note's ten findings

| # | Finding | Now |
|---|---|---|
| 1 | The weaving room was a mill; there was no workshop | **Fixed.** Six rooms: bodega, sugar mill and cloth mill (mills), a tailor and a distillery (workshops), farm. Tobacco, cacao, flour, meat, fish, indigo and quina still have no target: a room for them takes the chain's own machine (gate 1) |
| 2 | Sugar press a mangle, ox idle | **Mostly fixed.** Three upright rollers (1065-1265, 320-620), an ox yoked by the horns at the end of a sweep (1280-1450, 560-760), and a circle of trodden earth. Not yet right: S1 |
| 3 | Pallets; pressed bales | **Mostly fixed.** The lots stand on planks laid across timbers (60-420, 600-720), dunnage and not pallets. The bales are tied with rope, and the blue owner's and one of the farm's (200-290, 1350-1430) are tan sacking. The red owner's are still bare white (90-400, 430-700); they read as cloth-wrapped, which passes |
| 4 | Coat hangers, modern shirts | **Not fixed.** See S4 |
| 5 | Two-colour stone | **Fixed.** One even grey-beige stone with grain |
| 6 | Four chests | **Fixed.** One money chest in the bodega (710-830, 405-585), open and half full, a few coins spilled. A second, wooden chest holds garments in the tailor's room (S5) |
| 7 | The route's fields could not all be read | **Better.** See the table below |
| 8 | No empty places; this turn's goods unmarked | **Partly.** Empty stools at the second loom (2070-2140, 500-600) and in the distillery (1830-1900, 1430-1510; 2170-2230, 1430-1510). The tailor's second bench, which was asked to be empty, is worked (S6). What was made this turn is still unmarked |
| 9 | Owners' lots; fill against capacity | **Mostly fixed.** Each owner's lots stand under a cloth awning of one colour, red (80-400, 340-700) and blue (350-730, 190-560), and low plank sills fence the two bays (250-470, 560-740; 515-735, 400-580). The third bay is not marked: S2 |
| 10 | Finer than a block | **Unchanged**, as expected: see S7 |

| Route field | In the second picture |
|---|---|
| `gold` | one chest, half full: readable |
| `goods` / `stored` | goods by kind (cane, bales, bolts, casks, jars, folded garments); a tenant's lots under its own colour |
| `workers` / `room_for` | a figure at each worked place and an empty stool at each missing one, in the cloth mill and the distillery; not in the tailor's |
| `made` | unmarked |
| `fields` | cotton rows with white bolls, worked by two hands: readable, but inside the room (S3) |
| `capacity` / `used` | two fenced bays and open floor: partly (S2) |
| `tenants` | red and blue awnings: readable |
| `dock_workers`, `clerks` | a porter with a sack and a clerk with a ledger: readable |
| `material` | stone bodega, plaster rooms, thatch on the farm: readable |

### New findings

S1. **The trapiche is close, but not to be copied as drawn.**
- The three rollers hang from iron screws (1090-1210, 300-360) under a tall gallows frame about three people high (830-1290, 90-650). That is the look of a screw press.
- In a mill of about 1600 the rollers stood on a heavy timber base, in a squat frame only a little taller than the rollers.
- The sweep comes out of the frame's crossbar at mid-height on the right (1240-1420, 520-640). The frame does not turn, so the ox would be pulling against a fixed post. The sweep must come off the top of the middle roller, and the ox walk round the rollers.
- Take: three upright rollers, the man feeding cane, the yoked ox, the circle of trodden earth, the pans in a brick furnace with fire mouths (1320-1590, 350-600), and the jars.
- Do not take: the gallows, the screws, the sweep's place.
- The mill has no walls and no roof. As an open shed that passes, but it is the one room without a building round it. A roof on four posts would say "shed".

S2. **The bodega has two bays and an open floor, not three bays.** The sills fence the red and blue owners' lots. The third space (500-830, 580-840) is open floor where the clerk's desk, the porter and the chest stand, with no sill or edge to mark it as a bay. So "one bay empty" does not read as storage room unused. In the build, give each bay the same sill on all open sides and keep the desk and chest out of the bays. Empty bays then read as unused capacity.

S3. **The cotton field is inside the farm's room** (280-780, 1300-1690). It is on the room's own floor, where the front walls were taken off, and the door in the back wall (520-660, 1090-1310) now leads away from it. No farm grew its crop inside its storeroom. Build the field outside the slab, beyond the door, as the first picture had it. Or, if Daniel wants it in view, as a strip along the slab's front edge with a low fence or a step down, so it reads as outside. The plants, bolls and hands are a good target.

S4. **The coat hangers are back** in the tailor's room (860-1130, 1105-1370), even though the request said "no coat hangers". Four garments hang from hooked hangers on a peg rail; one is a long coat that reads modern. The folded garments on the shelves (1160-1380, 1060-1380) are shop-folded shirts with the collar on top. Take the shelves and the stacks of folded cloth, without collars. In 1600 garments hung, if at all, from a peg by a loop, not on a hanger.

S5. **Two chests of one kind.** The tailor's open chest of garments (1355-1540, 1270-1490) has the same lid, hasp and banding as the bodega's money chest. If both are built, a viewer will look for the house's cash in the wrong room. Build the garment chest plain (no iron, a flat lid) or as a shelf, and keep the iron-bound chest for money only.

S6. **The tailor's room has no empty place.** Two tailors work at two tables (995-1080, 1240-1360; 1185-1265, 1385-1500), and the request's empty second bench is missing. The rule of an empty seat for each missing hand needs a seat at each table: take it from the cloth mill and the distillery.

S7. **Finer than a block** (finding 10 stands). Take the forms, not the fineness:
- the looms' warp threads;
- single cane stalks;
- coins one by one;
- the bales' fibre and rope texture (one darker band for the cord);
- the thatch's straw fringe;
- each cotton boll (one white block on a green stem);
- the still's ribbing and its rivets;
- barrel hoops (one darker band each);
- the screws.

  The distillery's pipes are a block wide, which is fine.

S8. **The distillery's pipes are confused** (1830-2165, 1060-1310). One copper pipe leaves the still's head, runs along the back wall and ends in mid-air over the casks. A second leaves the body and goes down into the cooling tub. A still of the period has one arm from the head into a worm that runs through the tub, and a spout at the tub's foot into a jar or cask. Build that.
- In period: the copper pot still (alambique) with its head, the brick fire, the cooling tub, casks on racks, molasses jars.
- Cane spirit (aguardiente de caña) was made in the Spanish Caribbean by the early 1600s. The word "rum" is English, of the 1650s, so the room's Spanish name should follow the chain's label, *Aguardiente*.

### OBSERVATIONS

- OBSERVATION: the porter (595-670, 545-695) carries a sack on his shoulder, and the clerk is an old man with a white beard. Both are better than the first picture's figures; the figures are still not a target (B1).
- OBSERVATION: the awnings make the bodega's lots look like market stalls. A cloth draped over the lot itself, in the owner's colour, says the same with less height and no posts. Either reads; the awning is easier to see from the city camera.
- OBSERVATION: the sugar mill's boiling pans now read as iron with dark rims (1390-1560, 380-470); copper or iron are both right.

### approved_for (second picture)

1. The six rooms as doll's-house cutaways, one for each kind the route gives: bodega, sugar mill, cloth mill, farm storeroom, tailor's workshop, distillery.
2. The bodega: even grey-beige stone with grain, a grey flagstone floor, bays fenced by low plank sills, each owner's lots under one colour (awning or draped cloth), lots on planks laid across timbers, a clerk with a ledger, a porter with a sack, and one iron-bound money chest filled by `gold`.
3. The sugar mill: three upright rollers, a worker feeding cane, an ox yoked at a sweep's end on a circle of trodden earth, pans over a brick furnace with fire mouths, jars of molasses. Not the gallows, the screws or the sweep's place (S1).
4. The cloth mill: two treadle looms, a weaver on a stool and an empty stool at the second loom, baskets of raw cotton and thread, bolts on plank benches.
5. The farm: a plaster storeroom under thatch, hoes and machetes on the wall, roped bales on timbers, a door to cotton rows with white bolls and field hands. The field goes outside the room (S3).
6. The tailor's workshop: a long cutting table with shears and cloth, shelves of folded cloth. Not the hangers or the collared shirts (S4), not the iron-bound chest (S5), and with an empty seat for a missing hand (S6).
7. The distillery: a copper pot still on a brick fire, a cooling tub, casks on racks, jars of molasses, an empty stool for a missing hand. The pipes as S8.
8. An empty stool or place for each missing worker, as the cloth mill and the distillery show.

**Not a target for:** the coat hangers and collared shirts; the trapiche's gallows, screws and the sweep's place; a field inside a room; a second iron-bound chest; the distillery's dangling pipe; anything finer than the room's block (S7); the figures and their faces. Still open for the build: a mark for what was made this turn, and a room for each chain not drawn here (tobacco, cacao, flour, meat, fish, indigo, quina), which gate 1 leaves to Daniel's word or a further picture.

## Third and fourth pictures: the food works and the other works

*2026-12-21, by the same reviewer. Reviewed:*
- *`art_raw/concept/rooms_food_1.jpg` (`concept_rooms_food`, task `ff87865e`): secadero, molino de cacao, confitería, molino de harina, panadería, tasajería;*
- *`art_raw/concept/rooms_works_1.jpg` (`concept_rooms_works`, task `5f6574ae`): chacinería, saladero, ahumadero, aserradero, ladrillar and tejar, calera with fundición.*

*Both are nano-banana-pro, 2400x1792. Judged against their requests' `lines`, the city concept, the approved second rooms picture (`concept_rooms.approved_for`) and the works' names in `PLACE_ES` (`c1600/sim/resources.py`). Crops are `logs/qa_rooms/s3_*`. Filed as returned; nothing has been fixed. Coordinates are in pixels of each 2400x1792 picture.*

Rooms, in reading order: top row left (75-780, 110-870), middle (845-1560, 120-870), right (1615-2330, 120-870); bottom row left (65-780, 910-1660), middle (845-1560, 910-1660), right (1615-2330, 910-1660). The works picture's panels fall within black frame lines at about the same places.

### What holds for both

- **One family with the approved rooms: PASS.** Both have:
  - the same doll's-house cutaway on a slab, the same cream plaster (the city's white) and chunky warm wood;
  - plank floors in the workshops;
  - the same warm, low light from the left, with shadows to the right, as `concept_rooms` and the city concept.

  The works picture keeps black frame lines between its panels, as the first rooms picture had; that is framing, not part of a room. Floors vary by trade, and that helps: sand by the sea for the saladero, a soot-grey floor and walls in the smokehouse, beaten earth in the saw pit, the brick yard and the lime kiln.
- **The request's rules:**
  - no money chests: PASS;
  - no pallets: PASS;
  - no coat hangers: PASS;
  - nothing growing indoors: PASS (the tobacco hangs cut).
- **Empty places:**
  - every room of the works picture has an empty stool;
  - in the food picture only the confitería, the bakery and the tasajería have one;
  - the secadero, the cacao mill and the flour mill have none;
  - four works rooms (chacinería, saladero, ahumadero, aserradero's upper floor) and two food rooms (confitería, tasajería) have no worker at all, so the room reads as "no hands" until the build puts figures in from `workers`. That is the build's job, not the picture's.
- **Scale: PASS.** Figures are door and table height. The millstones are about a person across; the bread oven and the brick kiln are a little taller than a person.
- **Block budget.** The cost is in the many small hanging things, as in the bodega: tobacco leaves, meat, fish, sausage links, rows of drying bricks and tiles. Each row should be one instanced shape, with the count capped and shown as "so much per item", never one box per leaf. The smoke puffs are a few boxes and can drift. Below a block, and not to copy: the moulds' sockets, the bacon's stripes, the fish's fins and eyes, the bread's scoring, the leaves' veins.

### Food works (`rooms_food_1.jpg`): APPROVE WITH NOTES

```
secadero (top left)          PASS with a note. A timber barn, bunches of leaf hanging from poles across the frame
                             in rows, green at the bottom to brown at the top (the cure), a worker tying leaves.
                             The cured leaf is in square, roped, straw-yellow bales (310-500, 560-820), which read as
                             hay bales: the poor quarter's note banned these. Tobacco about 1600 went as twisted
                             rolls or bundles (manojos) of brown leaf, packed in hide or sacking. No empty place.
molino de cacao (top middle) PASS. A woman kneeling at a stone metate on legs with its roller, a charcoal brazier,
                             baskets of beans (waiting), round dark cakes of paste on a board (made). True to the
                             period and to the trade; the best room of the six. No empty place.
confitería (top right)       NOTES. A copper pan on a brick stove with a fire mouth, jars of sugar, a work table.
                             But:
                             - the chocolate on the shelves (2086-2286, 303-503) is segmented snap bars, a
                               19th-century form; in 1600 chocolate was drunk, and the paste was sold in round
                               cakes or rough tablets, as the cacao room's;
                             - the moulds (1666-2046, 543-723) are white trays with sockets that read as plastic;
                             - one sugar jar carries a white label (2146-2186, 553-578), a mark to leave out.
                             No worker; an empty stool.
molino de harina (bottom left)  REDO. Two millstones stand on edge in a timber frame (277-567, 1241-1421), with no
                             bed stone, and a mule stands in front of them (247-427, 1391-1561), yoked to nothing,
                             with no sweep and no circle. Stones on edge rolling on a bed (edge-runners) crush olives,
                             ore or cane; flour was ground between two flat stones lying one on the other, the upper
                             (the runner) turning on the lower. In a mule mill (tahona) the mule walked a circle at
                             a sweep that turned the runner through a lantern gear, or directly. Take only the
                             sacks: grain (open, gold) waiting on the left, flour (white) made on the right. They
                             read apart, and well.
panadería (bottom middle)    PASS. A domed brick oven with its fire mouth and wood stacked beneath, a long kneading
                             trough with dough, a baker with a peel, round loaves on shelves (made), sacks of flour
                             (waiting), an empty stool by the trough. The baker's white cap and apron are in period.
tasajería (bottom right)     NOTES. A rack of hanging beef, a salting table with a heap of coarse salt, barrels.
                             But the meat (1720-2070, 1114-1364) is thick steaks with a rim of fat, the look of a
                             butcher's fresh cuts. Tasajo is beef cut into long thin sheets, salted and dried in the
                             air: draw thin, dark red strips folded over the poles. The barrels hold the made
                             tasajo. No worker; an empty stool.
```

**What to take** from the food picture:
- the tobacco barn and its hanging rows;
- the whole cacao room;
- the confitería's stove, pan, table and jars;
- the whole bakery;
- the flour mill's grain and flour sacks;
- the tasajería's rack, salt table and barrels.

**What to ignore:**
- the flour mill's stones and its idle mule;
- the snap bars, the white moulds and the label;
- the hay-bale tobacco;
- the steaks.

**approved_for (food):** the secadero (timber barn, leaves hanging in rows from green to brown, a worker tying; the cured leaf in roped bundles or rolls, not square bales); the molino de cacao (kneeling worker at a metate with roller, a brazier, baskets of beans, round cakes of paste); the confitería (a copper pan on a brick stove, jars of sugar, a work table, chocolate in round cakes or rough tablets in wooden moulds, no labels); the panadería (domed oven, kneading trough, baker with peel, loaves on shelves, flour sacks, an empty stool); the tasajería (a hanging rack of thin dried strips, a salt table, barrels); grain and flour sacks told apart in the flour mill. **Not** the flour mill's machine. That room has no target until a picture or Daniel's word gives flat stones turned by a mule at a sweep.

### Other works (`rooms_works_1.jpg`): APPROVE WITH NOTES

```
chacinería (top left)        NOTES. Sausages and hams hanging from a beam on S-hooks, a chopping block with cleavers,
                             a brick hearth with a smoking chimney, crocks of lard, slabs of bacon, an empty stool.
                             Two hams carry a red round mark with a white curl on their faces (about 300-440,
                             190-340): a brand or a logo. Leave it out: a ham is a plain brown leg with a pale
                             knuckle. The bacon is stacked as striped rashers like a shop's (about 190-380, 400-650);
                             draw it as whole slabs. The cured meat waiting (slabs) and the made sausages and hams
                             read apart.
saladero (top middle)        PASS. On sand by a strip of sea: two long troughs of brine with fish laid in salt,
                             split fish hanging on a rack against the wall, barrels of salted fish (made), baskets
                             of fresh fish (waiting), an empty stool. The fish in the troughs are whole rather than
                             split; a small point.
ahumadero (top right)        PASS. Fish on rods over a smouldering fire in a low brick pit, smoke in blocky puffs,
                             soot-grey walls and floor, baskets of smoked fish, an empty stool. Nothing shows the
                             salted fish waiting; a basket of pale fish by the pit would say it.
aserradero (bottom left)     NOTES. The saw pit is right in kind (a log over a pit, a sawyer above and one below,
                             planks stacked, logs waiting, an empty stool). But the saw (263-403, 1259-1439) runs
                             slant-wise beside the log, not through it, and the man below stands on a ledge in front
                             of the pit rather than in it. A pit saw cuts straight down through the log along its
                             length, the top sawyer standing on the log and the pit sawyer under it. Build it so.
ladrillar and tejar (bottom middle)  NOTES. A yard under a lean-to, moulds, rows of bricks and of curved roof tiles
                             drying, a domed kiln with its fire, stacks of fired brick, a worker, an empty stool.
                             - The bricks have three holes through them (1006-1216, 1452-1592), the extruded,
                               perforated brick of the 20th century. Bricks in 1600 were solid.
                             - The bricks drying are the same fired red as the stacks by the kiln, so goods
                               waiting and goods made do not read apart. Green bricks and tiles are the paler, duller
                               colour of raw clay, a grey-buff or ochre.
                             - The kiln is a dome with a fire mouth, the same shape as the bakery's oven. The tile
                               works of Spain and its colonies fired in an open-topped, square kiln (the "Moorish
                               kiln") with the fire below and the load stacked inside, visible from above.
                             The tiles' shape and the lean-to are right.
calera with fundición (bottom right)  NOTES. A heap of pink coral rock (waiting) and a heap of white lime (made)
                             beside a stone kiln; a clay furnace with bellows, a crucible of gold and small bars on a
                             stone. Coral burnt for lime is just right for Cartagena.
                             - The lime kiln (1750-2010, 1084-1484) is a tall tapering stone flue over an arched
                               mouth, which reads as a fireplace hood. A lime kiln is squat, round or square, open at
                               the top, with a draw-arch at its foot.
                             - The low wall that was to split the room in two is missing; the two works share one
                               floor.
                             - The gold bars (2150-2250, 1414-1514) are bright, smooth, tapered bank ingots. Gold in
                               1600 was cast in small rough bars; draw them duller, with no marks.
```

**What to take** from the works picture:
- the chacinería (beam of hanging sausages and hams, block and cleavers, hearth and chimney, lard crocks);
- the whole saladero and ahumadero;
- the saw pit's layout and its stacks of planks and logs;
- the brick yard's lean-to, moulds, tile rows, fired stacks;
- the coral and lime heaps;
- the smelter's clay furnace, bellows and crucible.

**What to ignore:**
- the hams' marks and the striped rashers;
- the saw's line;
- the perforated bricks and the domed brick kiln;
- the fireplace-hood lime kiln;
- the ingots' polish.

**approved_for (works):** the chacinería (hanging sausages and plain hams, chopping block with cleavers, a brick hearth with chimney, lard crocks, slabs of cured meat, an empty stool); the saladero (sand by the water, brine troughs, split fish on a rack, barrels and baskets); the ahumadero (fish on rods over a brick fire pit, blocky smoke, soot-grey room, baskets); the aserradero (a log over a pit with stacks of planks and logs, the saw cutting down through the log); the ladrillar and tejar (a lean-to yard, moulds, rows of raw solid bricks and curved tiles in clay colour, stacks of fired red ones, a kiln open at the top); the calera (a squat open lime kiln, coral rock and lime heaps) and the fundición (a clay furnace, bellows, crucible, small rough bars), apart from each other by a low wall. **Not** the brand marks, the perforated bricks, the domed kiln, the saw's line or the fireplace kiln.

### Not drawn yet

Of the works in `PLACE_ES` these two pictures and `concept_rooms` leave out the tabaquería, the ceca, the ferrería and herrería, the obraje de añil and tintorería, the secadero de quina and botica, and the aljibe. The coordinator's brief says only works standing at the 1586 start were asked for. If any of these can appear in a run, it has no target (gate 1).
