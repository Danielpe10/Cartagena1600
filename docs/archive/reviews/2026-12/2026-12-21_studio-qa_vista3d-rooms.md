# Studio QA: a house's rooms in blocks (Vista 3D, plan D, `/vista3d?room=<id>`, commit 08eee0a)

Reviewer: studio QA (`studio/crew/qc.md`), independent of the change. Date: 2026-12-21.
Asked: does each render read as its trade's room; does it follow the approved concepts' grammar (materials, open front walls, warm light, goods on platforms, the owners' awnings, the chest, the field outside the farm's door); does the HUD agree with what is shown; is anything broken (floating, clipping, missing people, scale against a person 0.9 tile tall).

**VERDICT: PASS WITH NOTES.** Six of the seven rooms read as their trades, and the concepts' grammar is followed throughout: the cutaway with two far walls, warm light from the left, goods on plank platforms, the owners' awnings in the bodega, one chest, empty stools for missing hands, a bench for this turn's make, and the cotton field outside the farm's door. The HUD agrees with the route on every figure. Two findings should be fixed before the room mode is shown on a stream:
- **1:** the furniture is built for people about twice as tall as the people standing at it (every room);
- **2:** the looms read as four-poster beds (`telar`).

The rest are minor, or observations. The confitería's generic table and the flour mill "by analogy" were not failed, as briefed.

## What I looked at

- The seven renders, `logs/d1/v2/{bodega,algodonal,telar,sastreria,trapiche,harina,confiteria}.jpg` (1920x1080, 1586 start, turn 3), each whole and then at 2-4x crops. The crops and the script are in `logs/qa_rooms_build/`. Coordinates below are pixels of the 1920x1080 render.
- The concepts, `art_raw/concept/rooms_concept_2.jpg` (approved), `rooms_concept_1.jpg` (rejected), `rooms_food_1.jpg` and `rooms_works_1.jpg`, against their notes in `studio/voxels.json` (`concept_rooms`, `concept_rooms_food`, `concept_rooms_works`, the `approved_for` of each) and the earlier note `2026-12-21_studio-qa_vista3d-rooms-concept.md`.
- The data `props.room` and `scale` in `studio/voxels.json`; the code from `ROOM_Q` to `bootRoom` in `static/vista3d/main.js`.
- The route `/api/spectate/house/<id>` on the live server (:5003) for ids 65, 1, 5, 9, 6, 15 and 13. It was still at turn 3, so the route and the renders are the same turn.

## The HUD against the route: PASS

| Render | id | HUD says | Route gives | |
|---|---|---|---|---|
| bodega | 65 | caudal 527 · entra 950, sale 147 · llena 350 de 400 · 11 estibadores, 4 escribientes | gold 527, income 950, costs 147, used 350, capacity 400, dock_workers 11, clerks 4 | agrees |
| algodonal | 1 | 2.166 · entra 0, sale 31 · 18 brazos de 90 (1 de 6 puestos) · hizo algodón 46 · en bodegas ajenas: algodón 236 | 2166, 0, 30.8, workers 18, room_for 90, made raw_cotton 45.9, stored 235.7 | agrees |
| telar | 5 | 1.357 · entra 14, sale 7 · 3 brazos de 25 (1 de 3 puestos) · hizo tela 2 | 1357, 13.8, 6.5, 3, 25, made cloth 2.0 | agrees |
| sastrería | 9 | 954 · entra 33, sale 8 · 3 brazos de 18 (1 de 2 puestos) | 954, 32.6, 7.5, 3, 18, made [] | agrees |
| trapiche | 6 | 1.405 · entra 7, sale 7 · 3 brazos de 6 (1 de 1 puestos) | 1405, 6.6, 6.5, 3, 6, made [] | agrees (finding 10 on the wording) |
| molino de harina | 15 | 1.464 · entra 14, sale 7 · 3 brazos de 9 (1 de 1 puestos) · hizo harina 4 | 1464, 14.2, 6.5, 3, 9, made flour 4.0 | agrees |
| confitería | 13 | 1.051 · entra 24, sale 8 · 3 brazos de 18 (1 de 2 puestos) | 1051, 24.4, 7.5, 3, 18, made [] | agrees |

What is drawn also agrees with the route:
- **People:** each room has one figure for each filled place, and a stool, or a hoe in the field, for each empty one.
  - telar: a weaver and two empty stools;
  - sastrería and confitería: one hand and one stool;
  - algodonal: one field hand and five hoes;
  - trapiche and molino de harina: one hand each;
  - bodega: two porters (11 dock workers, one for every six) and a clerk.
- **Goods:** the house's goods stand as lots, and this turn's make stands on its bench:
  - harina: grain as two sacks, flour as one, and the 4 flour made on the bench;
  - trapiche: cane as bundles and molasses as a jar;
  - sastrería: cloth, tools and clothing.
- **The two houses agree with each other:** the cotton that the farm (id 1) has "en bodegas ajenas" stands in the bodega (id 65) under its own purple cloth, with Cañaveral de Ríos's cane under blue and the bodega's own linen and wine under red.

## Each room

```
bodega       PASS   a stone bodega: bays fenced by timber sills, each owner's lots under its colour, porters, clerk's
                    desk with ledger and ink, the chest. Notes: 1, 4, 5, 6, 7, 8.
algodonal    PASS   the storeroom under thatch with tools on the wall, roped bales, the chest; the cotton field with white
                    bolls OUTSIDE the slab, beyond the door (the fix asked of concept 2 is made). Notes: 1, 5, 6, 8, 9, 11.
telar        FAIL   on "reads as its trade": three looms that read as beds (finding 2). The rest (a weaver on a stool, two
                    empty stools, cotton waiting, cloth made on the bench) is right. Notes: 1, 5, 8.
sastrería    PASS   the long cutting table with cloth and shears, shelves of folded cloth, no hangers, a seated tailor and
                    an empty stool. Notes: 1, 8, 12.
trapiche     PASS   three upright iron-banded rollers on a bed under a low cap (no gallows, no screws), the sweep off the
                    middle roller's head, the ox on a circle of trodden earth, three pans over a brick furnace with fire
                    mouths, a hand feeding cane; an open shed. Notes: 3, 10.
molino de    PASS   (by analogy) a flat runner on a bed stone on a plinth, the shaft and sweep, a mule on the trodden
harina              circle, grain and flour sacks told apart, flour on the bench. Notes: 3, 10, 17.
confitería   n/a    the generic work table, as briefed (not built yet). One hand, one stool, two lots. Notes: 1, 13.
```

## Checklist (A, E, F, G as they apply to a room; B to D do not)

```
A1 PASS   nothing cuts through anything; lots, awnings, looms and shelves stand clear of the walls.
A4 PASS   one light in all seven: warm (sky #f3e4c6), low from the left as the concepts; the left wall's inner face
          in shade, the right lit, shadows falling right.
A5 PASS   one family of colours. But the bodega's stone barely differs from the plaster rooms (finding 7).
A6 FAIL   the farm's tools hang a block in front of their wall (finding 8); the sweep's drop stops short of the
          beast's back (finding 3). Neither shows much from the default camera.
B6 FAIL   a pale seam in the far corner of every walled room (finding 8).
E1 FAIL   tables, stools, the clerk's desk and the farm's door are far too tall for the people (finding 1).
E2 PASS   every figure stands on the floor or in the field; the seated ones sit on stools.
E3 PASS
F2 PASS   no error text, no placeholder boxes.
F3 PASS   nothing modern: planks across timbers, no pallets, no hangers, shears, roped bales.
G1 PASS   the HUD is in Spanish.
G2 PASS   no ids or raw numbers; figures are rounded and use the Spanish thousands point.
```

## Findings

1. **MAJOR: the furniture is about 1.7 times too tall for the people.**
   - **Seen in:**
     - confitería (840-1100, 300-490): the standing hand's head is level with the table top;
     - bodega (900-1070, 580-750): the clerk's desk is at his shoulder;
     - sastrería (790-1110, 310-540): the seated tailor's head is at the height of the cutting table;
     - the made-benches in telar, harina and algodonal;
     - the farm's door (1060-1170, 425-650).
   - **The numbers.** A person is 0.9 tile, with the hip at 0.36 (`makePerson`: legs 0.40 h). The furniture:
     - `table()` is 0.72 high by default, 0.8 of a person;
     - `stool()` has its seat at 0.42, above the sitter's hip;
     - the made-bench is 0.5;
     - the chest is 0.42 to its rim;
     - the farm's door is 1.8 to 1.9, 2.1 people.
   - **Against the concepts.** In `rooms_concept_2.jpg` a table comes to a standing figure's waist, about 0.45 of the person, so about 0.4 tile here. A stool is knee-high, about 0.25 tile, and a door about 1.3 to 1.5 people.
   - **Effect:** at stream distance the hands look like children at adult furniture.

2. **MAJOR: the looms read as four-poster beds (`telar`, 820-1340, 210-610).**
   - Each loom is a square box of four 1.25-high posts with an open top frame. A flat white sheet (the warp, y 0.98 to 1.02) is laid across the whole top. A second cross-bar and the breast beam sit under it. From the camera that is a canopy bed or a bunk bed with a mattress.
   - The warp is also above the seated weaver's head: he sits at 0.42 and his head is at about 0.96.
   - In the concept (`rooms_concept_2.jpg`, top right):
     - the warp runs from a back beam down to the breast beam at the weaver's lap;
     - the heddle frame and the beater stand upright in the middle;
     - the cloth rolls up at the front.
   - The finished cloth on the breast beam, the treadles and the stools are right.
   - Fix by lowering the warp to slope from the back beam to the breast beam at about 0.45, and adding the upright heddle frame. The flat sheet across the top must go.

3. **MINOR: the beast at the sweep (`trapiche` 1015-1160, 440-610; `harina` 1025-1145, 465-600).**
   - The sweep's drop post comes down onto the middle of the beast's back, not to a yoke at its neck or horns as in the concept. From the camera it reads as a pole stuck into the animal.
   - By the code it also stops short of the back:
     - the trapiche's drop ends at 1.0 and the ox's back is at 0.92;
     - the flour mill's drop ends at 0.85 and the mule's back is at 0.76.
   - The beast itself reads as a brown table on legs. Its head is a small box at the far end, mostly hidden behind the body from the default camera.
   - The mule carries the same white horn bar as the ox (`beast()`: "horns or ears").
   - Move the drop to the head end and give it a crosswise yoke there. Make the head larger and lift it. Give the mule ears, not a bar.

4. **MINOR: the bodega's fill does not read as "llena 350 de 400" (`bodega`, 720-1400, 230-720).**
   - `bays` is 3, raised to 4 because the house's own goods take the first bay. Each tenant's lot is capped at one bay's share (100) and at `max_pieces` 18.
   - So San Marcos's 235.7 cotton and Ríos's 114.3 cane are drawn the same size: 18 pieces each, about two bays' worth against one.
   - Each tenant lot stands in the back half of its bay. The front half of every bay, and the whole fourth bay, are empty.
   - The floor therefore reads about half full when it is 87.5% full. The concept's rule ("bays... one empty") is followed in form, but the measure is lost.
   - Let a lot run on into the next bay by its share of `capacity`, or fill a bay's front half before the next bay.

5. **MINOR: the cotton bales read as white books standing on edge.**
   - **Seen in:**
     - algodonal: the storeroom lot (550-700, 385-515) and the made-bench (840-920, 570-635);
     - telar: the left lot (595-660, 440-510);
     - bodega: the purple lot (1070-1200, 340-500).
   - The `bale` form is a white block (`raw_cotton` `#f1ede2`) cut into three slabs by two tan rope bands running the full height.
   - Concept 2 and the first rooms note ask for sacking-wrapped bales tied with rope: a sacking-coloured box with a darker cord. Even white, the bale wants one cord around it (or a cross), not two full-height bands.

6. **MINOR: the silver in the chest reads as paper or linen.**
   - **Seen in:** every render; in the algodonal (760-840, 490-610) it reads as cotton.
   - `silver` is `#ece6d6`, a warm cream. Under the warm light it is the colour of the ledger page and of the cotton.
   - The fill does follow `caudal`: 527 gives a thin layer, 2,166 about half. The colour is what is wrong.
   - Concept 2's coins are grey-white with darker gaps. A cooler grey (and the darker lumps more of a step apart) would say silver.

7. **MINOR: the bodega is not stone to the eye (`bodega`, walls and floor).**
   - `walls.stone` `#b8b1a4` and `floors.flag` `#a19c93` are drawn as flat boxes with 0.02 jitter. The lit right wall samples `#95856b`, against `#bba57e` for the telar's plaster.
   - The bodega is greyer and darker, but it reads as a plastered room, not the concept's coursed grey stone with a flagged floor.
   - The approved grain (stones a shade apart, and the joints) is missing in all rooms. Only in the bodega does it carry the material.

8. **MINOR: a seam, and tools that hang in the air.**
   - **The seam.** Every room with closed walls has a pale vertical line at the inner corner, where the two far walls meet. It runs from the top down about half the wall:
     - bodega (905, 95-200);
     - telar and sastrería (903, 85-200);
     - confitería (903, 85-200);
     - algodonal (835, 150-300; crop `a_tools.png`).

     Light leaks between the two boxes there. It breaks B6 (no straight seam where pieces meet).
   - **The farm's tools.** They are drawn at u 0.25-0.32, with the wall's inner face at u 0 and their foot 0.5 above the floor (`farm()`). They hang a whole block in front of the wall, touching nothing. It does not show from the default camera because that wall is in shade, but it will when the camera is turned.

9. **MINOR: the farm's door and thatch (`algodonal`).**
   - **The door** (1060-1170, 425-650) is a freestanding frame on the slab's open edge, with no wall around it, because the near walls are cut away. The field outside the slab is right. A short stub of wall either side of the door, or the door moved into the far wall with the field beyond that wall, would make it a door.
   - **The thatch** (440-1320, 80-350) is a flat yellow band with a darker step along the wall tops. It reads as a painted cornice, not palm thatch with a fringe as in the concept.

10. **MINOR (text): "1 de 1 puestos"** (`trapiche`, `harina`, HUD line 3). One place should be singular: "1 de 1 puesto" (`roomHud`).

## Observations

11. OBSERVATION, `algodonal` (1080-1300, 760-960): the five hoes left standing for the five missing hands read as stakes in the field's front row. Their iron is at the foot, mostly in the soil. A hoe needs its blade at the top, or to lie at the row's end, before it reads as "a hand is missing".
12. OBSERVATION, `sastrería` (1165-1420, 320-610): the shelves always hold twelve stacks of folded clothing, whatever the house has (ropa 1.0 here). The room looks well stocked when it is not, and the house's own clothing lot, one stack on a platform (700-780, 520-595), is lost beside them.
13. OBSERVATION, `confitería` (the generic room, not judged against the concept): the cacao paste lot and the chocolate lot are two near-identical dark brown cakes (`#4a2c1c` against `#5a3622`), so what waits and what was made do not read apart.
14. OBSERVATION: the route's `material` and `condition` are not shown.
    - telar, sastrería, confitería and harina are `stone` in the route; they are drawn in plaster, or as the open shed.
    - sastrería, harina and confitería are `damaged`.

    No concept asked for either. Noted for when the city view and the room view should agree on a building.
15. OBSERVATION, `bodega`: each awning stands on two posts at its front edge, and its back edge hangs free above the lot. That passes as a stall canopy, but in the concept the cloth runs back to the wall.
16. OBSERVATION, `bodega`:
    - the clerk stands at the desk; in the concept he sits;
    - the left porter's bale covers his whole head (650-720, 355-480).

    Both are fine, but a seated clerk would be the concept's.
17. OBSERVATION:
    - `harina`: the plinth (0.4 high) under the cross-shaped bed and runner reads as a stepped stone block rather than two millstones;
    - `trapiche`, `harina`: the trodden circle is forty overlapping squares with a saw-tooth edge.

    Both are acceptable in blocks.

VERDICT: PASS WITH NOTES. Fix 1 and 2 before the room mode goes on a stream; 3 to 10 at the next pass over the rooms; 11 to 17 are for the record.

## Fixes made after this note (same day, by the builder)

- 1 (scale): furniture now sized to the 0.9-tile person, from `props.room.scale`: tables 0.42, seats 0.24, the made-bench 0.3, the farm door 1.15. The chest is smaller; the hands sit with their shins sloping to the floor; the trapiche, the flour mill and the pans are lowered.
- 2 (looms): rebuilt as floor looms. The back posts are tall and the front ones stop at the lap. The warp runs in threads from the back beam through an upright, open heddle frame and a hanging beater, and the cloth reaches the breast beam at the weaver's lap.
- 3 (beasts): the ox and the mule have a barrel body, a neck, a lowered head with a muzzle, and a tail. The ox has a hump and horns; the mule has long ears. The sweep's drop ends on a yoke across the neck.
- 4 (bodega fill): a tenant takes as many bays as its goods fill, and its lots fill their bays' depth, so "350 de 400" reads near full. The awnings now cover only the front of each lot, so the goods behind them show.
- 5 (bales): sacking colour with one cord and the cotton at the mouth.
- 6 (silver): grey metal, with lighter coins on top.
- 8 (tools): the tools hang on pegs against the wall.
- 9 (door): the door stands in a low cut wall along the near side.
- 10: "1 de 1 puesto".
- 12: the sastrería's shelves show the clothing the house holds, and that good is not also drawn as a lot.
- Also: the clerk sits at the desk. The far places in the sastrería and at the plain work table face the table.
- Not done: 7 (coursed stone), the corner seam, the thatch's slope, 11 (the hoes), 13 and 14, and the trodden circle's edge.
- Renders after the fixes: `logs/d1/v3/` (not committed).
