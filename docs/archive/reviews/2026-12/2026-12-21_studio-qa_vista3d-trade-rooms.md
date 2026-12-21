# Studio QA: the food and works rooms (Vista 3D, plan D, `/vista3d?room=<id>`, commit 756e9e2)

Reviewer: studio QA (`studio/crew/qc.md`), independent of the change. Date: 2026-12-21.

**What was asked.** For the thirteen new rooms, four questions:
- does each read as its trade?
- does it follow its concept (`rooms_food_1.jpg`, `rooms_works_1.jpg`) and avoid what the approval calls "Not"?
- is it in scale with the 0.9-tile person?
- is anything broken: floating, clipping, the HUD against the route, the people?

The rooms are the secadero, the molino de cacao, the confitería, the panadería, the tasajería, the chacinería, the saladero, the ahumadero, the aserradero, the ladrillar, the tejar, the calera and the fundición.

**VERDICT: PASS WITH NOTES.** All thirteen rooms read as their trades, and Daniel's rulings are carried out:
- the five kiln, salting and drying works are yards, with bare earth (sand at the saladero) and a low rail fence on the far edges;
- the secadero is a slatted, open-sided shed, and the aserradero an open shed;
- the flour mill keeps its walls.

Furniture follows the 0.42 / 0.24 scale throughout, and the HUD agrees with the route in all thirteen. The approvals' "Not"s are kept: no domed kiln, no fireplace kiln, no brand marks, no perforated bricks, and the saw upright through the log.

Two findings should be fixed before the room mode goes on a stream:
- **1:** the brick and tile yards' lean-to roof floats;
- **2:** a log in the aserradero's pile floats.

The rest are minor, or observations.

## What I looked at

- **The renders.** The thirteen renders in `logs/d1/v5/` (1920x1080, 1586 start, turn 3), each whole and then at 2-6x crops, and the contact sheet `_sheet.jpg`. The crops and the script are in `logs/qa_trade_rooms_build/`. Coordinates below are pixels of the 1920x1080 render.
- **The concepts and approvals.** `rooms_food_1.jpg` and `rooms_works_1.jpg`, against `concept_rooms_food` and `concept_rooms_works` in `studio/voxels.json` (their `approved_for`).
- **The data.** `props.room` in `studio/voxels.json`, including `scale`, `places`, `kinds`, `settings`, `trade` and `goods`.
- **The code.** In `static/vista3d/main.js`: from `stool()` to `roomHud()`, which covers `crew`, `kilnYard`, `foundry`, the new `ROOMS` entries from `'mill:tobacco'` to `'mill:iron'`, and the yard and shed branches of `buildRoom`.
- **The route.** `/api/spectate/house/<id>` on the live server (:5003) for the thirteen ids. It was still at turn 3, the same turn as the renders. Saved as `logs/d1/v5/_route_<id>.json`.

## The HUD against the route: PASS

| Render | id | HUD says | Route gives | |
|---|---|---|---|---|
| secadero | 7 | 1.527 · entra 6, sale 0 · 0 brazos de 6 (0 de 1 puesto) | gold 1527, income 5.5, costs 0, workers 0, room_for 6 | agrees |
| cacao | 8 | 1.196 · 10, 7 · 3 de 6 (1 de 1) · hizo pasta de cacao 2 | 1196, 10.3, 6.5, 3, 6, made cacao_paste 2.0 | agrees |
| confitería | 13 | 1.051 · 24, 8 · 3 de 18 (1 de 2 puestos) | 1051, 24.4, 7.5, 3, 18, made [] | agrees |
| panadería | 16 | 857 · 97, 8 · 3 de 6 (1 de 1) · hizo pan 9 | 857, 96.5, 7.5, 3, 6, made bread 9.0 | agrees |
| tasajería | 18 | 673 · 5, 7 · 3 de 6 (1 de 1) | 673, 5.2, 6.5, 3, 6 | agrees |
| chacinería | 19 | 1.335 · 9, 0 · 0 de 9 (0 de 1) | 1335, 8.7, 0, 0, 9 | agrees |
| saladero | 21 | 1.543 · 5, 7 · 3 de 6 (1 de 1) | 1543, 4.8, 6.5, 3, 6 | agrees |
| ahumadero | 22 | 1.197 · 9, 0 · 0 de 9 (0 de 1) | 1197, 8.5, 0, 0, 9 | agrees |
| aserradero | 52 | 1.315 · 22, 7 · 3 de 16 (1 de 2 puestos) · hizo madera 3 | 1315, 22.2, 6.5, 3, 16, made cut_timber 3.0 | agrees |
| ladrillar | 54 | 1.417 · 12, 7 · 3 de 9 (1 de 1) · hizo ladrillo 2 | 1417, 11.9, 6.5, 3, 9, made fired_brick 2.0 | agrees |
| calera | 56 | 1.124 · 11, 7 · 3 de 23 (1 de 3 puestos) | 1124, 10.6, 6.5, 3, 23, made [] | agrees (finding 3 on what is drawn) |
| tejar | 57 | 1.094 · 10, 7 · 3 de 9 (1 de 1) · hizo teja 2 | 1094, 9.8, 6.5, 3, 9, made teja 2.0 | agrees |
| fundición | 46 | 2.038 · 350, 0 · 0 de 7 (0 de 1) | 2038, 350, 0, 0, 7, made [] | agrees |

The house's goods stand as lots by the near edge, one lot for each good in the route:
- cacao: beans 8, paste 3.9;
- panadería: flour 23.7, tools 6, bread 3.1;
- tasajería: tools 5.8, livestock 4 (one beast), cured meat 2.5;
- aserradero: logs 8, planks 3, tools 2.8;
- calera: no goods, and no lots.

This turn's make stands on its bench in the five works that made something.

## Each room

```
secadero     PASS   a slatted timber barn open on the near sides; three racks of leaves on two poles each, green at the
                    back to brown at the front; the cured leaf as rolls on a platform (not square bales); one empty
                    stool. Notes: 5, 11.
cacao        PASS   a stone metate on legs with paste and roller, a woman kneeling at it, three baskets of beans, a
                    brazier, round (cross-cut) cakes of paste on a board. Notes: 12, 15.
confitería   PASS   a brick stove with its fire mouth and pan, the work table with moulds of chocolate, shelves of jars
                    and tablets, sugar jars on a side table, one hand and one empty stool. Notes: 7, 14, 15.
panadería    PASS   the oven with its fire mouth and wood under it, the baker with the peel into the mouth, a kneading
                    trough, loaves on two sets of shelves, flour sacks. Notes: 4, 6, 15.
tasajería    PASS   a yard: two racks of thin red strips, a salt table with its heap, barrels of meat, a beast waiting.
                    Notes: 10.
chacinería   PASS   sausages and plain hams on a rail, a chopping block with two cleavers and an empty stool, a brick
                    hearth with a chimney up the wall, lard crocks, slabs on a table. Notes: 5, 9, 15.
saladero     PASS   a sand yard on the water (the water outside the slab, no fence on that side), two troughs with
                    split fish, a rack of split fish, barrels, baskets of fresh fish. Notes: 4, 8.
ahumadero    PASS   a soot-grey room with a flagged floor, a low brick pit with a fire, fish on two rods above it, blocky
                    smoke, baskets, an empty stool. Notes: 5, 8, 15.
aserradero   PASS   an open shed; a log on cross timbers over a dark pit, the top sawyer on the log, the saw upright
                    through it, stacks of logs and planks. Notes: 2, 3, 17.
ladrillar    PASS   a yard: moulds on a low table under a lean-to, 28 raw bricks drying in rows, a brick kiln open at
                    the top with its stoking mouth, fired bricks stacked. Notes: 1, 13, 16.
tejar        PASS   the same yard with flat ridged tiles drying and fired tiles stacked. Notes: 1, 13, 16.
calera       PASS   a yard: a squat round stone kiln, open and glowing at the top, a stoking mouth with a hand at it,
                    a heap of coral and a heap of white lime. Notes: 3.
fundición    PASS   (walled: not in the yard rulings) a stepped clay furnace with its mouth, the bellows to it, a stone
                    block with the crucible and small gold bars, an empty stool. Notes: 5, 15.
```

## Daniel's rulings

```
yards        PASS   saladero, tasajería, calera, ladrillar, tejar: setting 'yard', bare earth (sand for the saladero),
                    a two-rail fence 0.5 high on the two far edges, tufts by it (props.room.settings.yard).
sheds        PASS   aserradero: posts on the far edges, eaves, a roof strip, rafter stubs. secadero: the same with
                    slats on both far sides (kinds['mill:tobacco'].slats).
flour mill   PASS   'mill:grain' keeps wall plaster, floor earth (not re-rendered in this pass).
scale        PASS   every new table is table() at 0.42 (the moulds' table in the kiln yards 0.36); every stool 0.24; the
                    made-bench 0.3. The metate (0.33) is low enough for the kneeling woman.
```

## Checklist (A, E, F, G as they apply to a room)

```
A1 PASS   nothing cuts through anything; the baker's peel enters the oven's mouth, as meant.
A4 PASS   one warm light from the left in all thirteen; yards and sheds take the same shadows as the walled rooms.
A5 PASS   one family of colours; the soot room and the sand yard are told apart from the rest, as the concept asks.
A6 FAIL   the kiln yards' lean-to floats (finding 1); a log of the aserradero's pile floats (finding 2).
E1 PASS   people in scale with tables, stools, the oven's mouth and the kilns.
E2 PASS   every figure stands on the floor, the log (the top sawyer) or kneels on the floor.
E3 PASS
F2 PASS   no error text, no placeholder boxes.
F3 PASS   nothing modern.
G1 PASS   the HUD is in Spanish.
G2 PASS   no ids; figures rounded, with the Spanish thousands point.
```

## Findings

1. **MAJOR: the lean-to in the brick and tile yards floats, and slopes the wrong way.**
   - **Seen in:** `ladrillar` and `tejar`, 780-1190, 190-520; crops `kiln_leanto.png` and `kiln_post_gap.png`.
   - **What the code draws** (`kilnYard`):
     - three posts, 1.15 high, all on the front line (v 1.5-1.6);
     - four boards stepping from y 1.15 at v -0.1 (over the back fence) to y 1.39 at v 1.16-1.62 (over the posts).
   - **What is wrong:**
     - the lowest board over the posts starts at 1.39, so each post stops 0.24 short of the roof. The posts' lit tops show under the roof's edge in the default view.
     - nothing stands under the back half of the roof: there are no back posts, and in a yard there is no wall for it to lean on.
     - the roof is high at the open front and low at the back. That is the reverse of a lean-to, and of the comment ("rising to the back").
   - **The concept** (`rooms_works_1.jpg`, bottom middle) has the lean-to high against the wall and carried on posts at its low front edge.
   - **Fix:** reverse the slope, put the posts under the low edge at full height, and give the high edge posts (or a back wall) of its own.

2. **MAJOR: a log floats in the aserradero's pile.**
   - **Seen in:** `aserradero`, 870-1090, 215-430; crop `aserr_pile.png`.
   - **What the code draws** (`'mill:timber'`):
     - the lower stack of three logs takes v 0.25-0.55, up to y 0.9;
     - of the two logs on top (y 0.9-1.2), the second is at v 0.57-0.87, with nothing under it. It hangs 0.9 above the floor.
   - The overhang and its shadow on the stack's face show plainly behind the sawyer. Together the pile reads as a tall cabinet with a jutting top, not a pile of logs.
   - **Fix:** put the second log's own stack under it, or lay it beside the first on the lower stack.

3. **MINOR: missing hands are not all drawn (calera, aserradero).**
   - **calera.** The HUD says "1 de 3 puestos". The room shows one hand and one stool (1070-1120, 580-630): one empty place is missing. The cause: `crew()` draws `list.slice(0, n)`, and the calera's list has only two places for its three.
   - **aserradero.** The HUD says "1 de 2 puestos". There is no empty place anywhere: the pitman is missing, but no stool or mark shows it. The cause: the stool loop starts at `Math.max(2, filled)`, which is 2 = n, so it never runs.
   - **Elsewhere.** Every new list holds two or three places, and `places.max` is 6. Any larger works of these kinds will lose its empty places in the same way. The earlier note's rule was a stool for each empty place.

4. **MINOR: the troughs have no rim, so they read as benches.**
   - **saladero** (830-1160, 320-545; crop `sal_trough.png`):
     - the brine (y 0.38-0.44) is inside the solid wooden box (y 0.15-0.45), so it is never seen;
     - the troughs read as two long brown tables with white tiles on top.
   - **panadería** (1020-1230, 525-690):
     - the dough (0.35-0.46) sits flush on top of a solid box;
     - the trough reads as a bench with a cream cushion.
   - **Fix:** hollow each one: four walls rising above the fill, the brine or the dough a little below their top.

5. **MINOR: fires burn in works with no hands, and the razed works are drawn whole.**
   - **Which works.** By the route, four of the thirteen are `condition: razed` with 0 workers and nothing made: secadero (7), chacinería (19), ahumadero (22) and fundición (46).
   - **What is drawn:**
     - in `ahumadero`, the pit fire burns (920-1150, 405-530) and the smoke rises;
     - in `chacinería`, the hearth fire burns (1205-1270, 510-580);
     - in `fundición`, the furnace mouth is lit and the crucible molten (950-995, 380-415);
     - in `secadero`, the barn is full of leaf on all three racks, though the house holds no `tobacco_leaf`.
   - **What is missing.** The HUD does not say the works is razed.
   - **Why it matters.** At the 1586 start, after Drake's fire, this will be common. A room of a burnt, idle works shown lit and working disagrees with the route. The earlier note's observation 14 raised the same point, and here it is seen.
   - **Fix:** at the least, the fire should be out when no hand works. "arrasada" in the HUD would agree with the route.

6. **MINOR: the panadería's oven is a ziggurat, not a dome.**
   - **Seen in:** `panadería`, 915-1165, 310-525; crop `pan_oven.png`.
   - Four square tiers, each 0.15-0.3 smaller than the last, read as a stepped pyramid.
   - The approval asks for a domed oven. The concept's is rounded brick, wider than it is tall.
   - The `disc()` used for the calera and the furnace (a cross of boxes that reads round), stacked smaller, would give a dome in blocks.

7. **MINOR: the confitería's pan and moulds (`confitería`, 845-1280, 355-565; crop `conf_table.png`).**
   - **The pan.** The copper shows as a thin rim around the dark chocolate, the same orange-brown as the brick under it. It reads as a stove with a dark hotplate, not a copper pan.
   - **The moulds** (`trade.mould` `#d8c8a8`) are near-white grids. They read as white trays or window frames. The approval says "rough tablets in wooden moulds".
   - **Fix:** a darker wood for the moulds, and a raised copper rim that stands above the stove top.

8. **MINOR: the fish do not read as fish.**
   - **ahumadero** (900-1190, 270-450): each smoked fish is a flat tan box 0.12 wide and 0.55 long, the same colour as the rack. The two rods read as rows of hanging planks or leather straps. In the concept the fish are grey-blue fish shapes with tails.
   - **saladero** rack (1230-1450, 335-580): the split fish are white cards in a grid, and the rack reads as a window or a grille. The dark spine is too thin to see.
   - A tail (a wider box at the foot) and a head end of another shade would say fish.

9. **MINOR: the chacinería's sausages and block (`chacinería`, 795-1150, 185-450; crop `chac_block.png`).**
   - **The sausages** are stacked boxes alternating two oranges, and read as columns of bricks hanging from the rail.
   - **The chopping block** is a solid box 1.0 x 0.6 x 0.44 and reads as a crate. In the concept the block is a thick-topped block table on legs.
   - The hams (two stacked boxes) pass.

10. **MINOR: the tasajería's hand stands with arms up in the open (`tasajería`, 870-935, 410-530; crop `tas_beast.png`).**
    - The 'carry' pose (both arms straight up) is used as "hanging strips". The hand stands 0.75 in front of the nearer rack, so the hands reach nothing.
    - From the camera, he raises his hands in the middle of the yard.
    - The same pose is set for the secadero's worker "tying" (not drawn this turn).
    - Stand him at the rack, or under the rail, with one arm up.

## Observations

11. OBSERVATION, `secadero` (740-1400, 150-650): the front rack's lower leaves are brown and close-set, and from the default camera they read as a picket fence. The barn as a whole reads well: the slats, the racks, and green to brown.
12. OBSERVATION, `cacao`:
    - the three baskets (1115-1285, 420-540) are square tan boxes, and read as crates;
    - the brazier (1205-1310, 545-630) is a small iron table with an orange top.

    Both pass. A rim of wicker above the beans, and coals in lumps, would sharpen them.
13. OBSERVATION, `ladrillar` and `tejar`:
    - the kiln (1100-1370, 390-640) is filled to 0.78 with one flat orange slab, so it reads as a tank of something molten rather than fire in a stack of ware;
    - the tejar's tiles (flat with a ridge) read as small planks.

    Both are acceptable in blocks.
14. OBSERVATION, `confitería`: the cacao paste lot and the chocolate lot (590-790, 455-595) are still two near-identical dark brown cakes. The earlier note's observation 13 is carried over.
15. OBSERVATION: the pale vertical seam at the inner corner of the far walls (about x 903, y 85-300) is still in every walled room: cacao, confitería, panadería, chacinería, ahumadero, fundición. This is the earlier note's finding 8, listed there as not done.
16. OBSERVATION: the ladrillar and the tejar are the same yard to the block; only the drying pieces and the fired stacks differ. That is fine; noted in case a viewer sees both.
17. OBSERVATION, `aserradero`: the log over the pit and the pile are square beams. The log being sawn has a plank-coloured end, so it passes; the pile, with finding 2, reads as furniture.
18. OBSERVATION: both new concepts say "No money chests", yet every room has the house's chest at the near edge. That follows the approved first rooms (`concept_rooms`: "one chest"). It is noted for Daniel, since the two approvals differ on it.

VERDICT: PASS WITH NOTES. Fix 1 and 2 before the room mode goes on a stream; 3 to 10 at the next pass over the rooms; 11 to 18 are for the record.

## Fixes made after this note (same day, by the builder)

- 1 (lean-to): it now stands on posts: tall ones against the back fence carrying a plate, low ones in front carrying another. The boards fall from the back to the front. The kiln's top shows stacked ware with the fire between, not a molten sheet (observation 16).
- 2 (log pile): two logs on the ground and one in the saddle between them, with their cut ends showing.
- 3: every place is marked. The places list grows beside its last place when the works has more places than the list, and the aserradero puts a stool for each sawyer missing.
- 4: the troughs have a floor and four sides, with the brine or the dough showing inside.
- 5: a razed works has sooted walls, its fires and the crucible are cold, it has no smoke, and the HUD says "(arrasada)" ("(dañada)" for a damaged one), from the route's condition. Recorded in `props.room.razed`.
- 6: the oven is a round dome of rings, with a deep mouth.
- 7: the moulds are wood, and the pan is round and copper-coloured.
- 8: a hung fish is a tail fanned at the rod, a tapering body and a head; a split one shows its spine. Fish lying in the troughs have tails.
- 9: the sausages are tied links, and the chopping block is a stump on three legs.
- 10: the tasajería's hands work at the rack.
- Baskets are round (observation 13).
- Not done: the seam in the corner, the brazier, the ladrillar and tejar sharing a yard, and the chest. The chest is in the first rooms concept and "No money chests" is in the second and third; that is left for Daniel.
- Renders after the fixes: `logs/d1/v6/` (not committed).
