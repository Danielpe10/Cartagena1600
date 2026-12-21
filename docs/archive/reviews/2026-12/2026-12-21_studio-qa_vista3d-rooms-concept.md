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
