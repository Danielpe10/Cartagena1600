# Studio QA: Vista 3D, the whole contact sheet under today's light (plan B6)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: all 31 pages of the 3D view's contact sheet and its index, `docs/shots/vista3d/2026-12-18/sheet/sheet_01.jpg` to `sheet_31.jpg` and `00_index.jpg`, rendered on 2026-12-18 from branch `vista-3d-camera` (`?shot=sheetN&season=dry&smap=4096`, the dry light, real graphics chip). 146 pieces, every building, ship and prop sprite id but the people. Each piece was judged against its 2D sprite, `static/buildings/<id>.png`. Filed as returned; nothing here has been fixed. Approval of looks and colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. The sheet is fit to go to Daniel as a true picture of where the kit stands, once the four first fixes are in. It is not a sheet of finished kinds: of 146 pieces, 55 read as their sprite, 63 partly, 28 not. He should be shown it with that count and the list of stand-ins in section 4, so he is not asked to approve what is still a placeholder. The landmarks, churches and houses of government (pages 8 to 17) are the strongest part and are ready for his look. The working trades, the poor housing and the burnt houses are the weakest.

**First fixes:** (1) the three small boats sink under the board, so only their rails and a mast show (page 28); (2) the pirate ship flies the red-yellow-red flag of Spain, where its sprite flies black (page 19); (3) both wells read as gallows (pages 1 and 24); (4) three labels lie on other pieces (pages 25, 29, 30), and the page line says "1 piezas" on nine pages.

## How I looked

- I opened the index and all 31 pages whole, then cut every group of pieces from its page and enlarged it 1.3 to 6 times. Crops and two small helper scripts are in `logs/qa_sheet/` (git-ignored).
- I set each page's pieces beside their sprites, opened from `static/buildings.json` → `image`, cut to their content and enlarged (`logs/qa_sheet/sNN.png`).
- To be sure which id stands where, I worked out each page's list from the sheet's own layout code (`sheetMap` in `static/vista3d/main.js`) and checked it against the labels. All 31 pages agree with the code, 146 pieces, none missing.
- The code only where a picture raised a question: the ships' flag (`boatModel`), and the height at which a placed boat stands (`y = -B`, one block under the street).
- "Reads" means: a viewer who has not seen the label would name it as the sprite. YES = it reads as its sprite. PARTLY = the right kind of thing, but a telling feature, the shape or the colour family is missing or wrong. NO = it reads as something else.
- Pixel regions are (x0-x1, y0-y1) in the 1920x1080 page.

## Checklist

```
A1 PASS   No two pieces cut into each other on any page. The three of a kind now stand apart, and the
          wings' roofs stop below the main eave (page 21, 23, 28). Occlusion only, e.g. page 31 (598-1000, 270-645).
A2 N/A    A3 N/A
A4 PASS   Every piece is lit from the same side on all 31 pages; shadows fall to the left.
A5 PASS   One block size and one palette throughout. Departures that are rulings or Daniel's to make:
          the burnt houses' ash palette (by design on the sheet); catedral_mayor, catedral_en_obra,
          catedral_reparo cool grey beside warm ochre churches (pages 8, 9, 10).
A6 FAIL   sheet_28.jpg: barca_pesca (930-1025, 428-530), canoa (810-900, 600-665), bote (1180-1245, 620-675).
          Each boat stands at water level, one block under the board, so its hull is under the board.
          What shows is a mast, a net, two thin dark rails and specks. The larger ships (pages 19, 20, 22)
          are cut at their waterline the same way; they still read as ships.
B1-B6 N/A C1 N/A
C2 N/A    No water on the sheet; ships and piers stand on the board by design (see A6 for what that does).
C3 PASS   Crane, cabria, crates, casks and anchor stand apart (pages 25, 26); the piers' crates sit on their decks (page 18).
D1 N/A    D2 N/A
D3 PASS   Fountains, stalls, lantern, cross and column stand clear of each other (pages 1, 24, 27).
E1-E4 N/A F1 N/A (no bar or ticker; the page line top left covers nothing)
F2 FAIL   sheet_28.jpg (760-808, 352-398): arbusto is still a bare green cube. The three boats of A6 are
          reduced to lines. No error text, no magenta, no missing image anywhere.
F3 FAIL   sheet_19.jpg (1440-1462, 508-528): barco_pirata flies red-yellow-red, the flag of Spain from 1785.
          Its sprite flies a black flag. A pirate under Spain's colours is wrong twice.
G1 PASS   The page line is in Spanish. OBSERVATION: "1 piezas" on pages 5, 7 to 13 and 16; it should be "1 pieza".
G2 PASS   Labels are sprite ids, by purpose on a developer sheet. No other raw data.
G3-G5 N/A
VERDICT: SHIP WITH FIXES — A6 (small boats), F3 (pirate flag), F2 (arbusto), the wells, the labels
```

The help line is gone from every page, as claimed. No label falls off a page.

## Kind by kind, page by page

### Page 1: town fixtures

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `fuente_mayor` | (815-925, 265-350) | PARTLY | Reads as a fountain. One square basin and a plain pillar; the sprite's stepped octagonal rim and the column of bowls are not there. |
| `pozo_grande` | (975-1090, 345-445) | NO | A square pool with a dark frame of two posts and a beam over it. It reads as a gallows over a cistern. The sprite is a round stone well with a windlass, bucket and trough. |
| `empalizada` | (1160-1318, 448-540) | PARTLY | A wall of dark upright planks. No points, no lean, no brushwood, no earth bank. |
| `tinas` | (680-735, 368-412) | NO | Two small brown boxes with water in them, smaller than the plot. The sprite is three stone vats in steps and a tiled wooden shed. |
| `secadero` | (780-905, 420-545) | PARTLY | Thatch on posts reads as an open shed. The plank walls and the hanging leaves, the sprite's sign of a drying barn, are missing. |
| `mercado` | (893-1102, 522-710) | YES | Tile roof on white pillars, goods under it. |
| `portales_a` | (1095-1300, 668-862) | PARTLY | Three houses in a row, the middle one yellow, balconies on the long side. The ground-floor arcade is pale and low and cannot be read. |

### Page 2: arcades, shed, works

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `portales_b` | (757-908, 245-362) | PARTLY | As `portales_a`. The first house is pale blue; the sprite's is ochre. Arcade not readable. `portales_a` and `portales_b` look the same. |
| `tinglado` | (968-1118, 335-440) | PARTLY | Posts and a low stepped roof. From this camera the roof reads as a long table top. The goods under it hardly show. |
| `obra_madera` | (1150-1280, 448-540) | YES | A timber frame going up. The frame is flat on top where the sprite's rafters are pitched (true of every works). |
| `obra_casa_baja` | (1325-1472, 540-650) | YES | Ochre walls, beams, scaffold. Flat frame, as above. |
| `obra_bodega` | (598-695, 375-462) | PARTLY | Ochre walls and poles. The sprite's two arches do not show. |
| `obra_iglesia` | (700-875, 458-612) | PARTLY | White walls under beams, one building now. The front's stepped gable has no bell openings and does not say "church". |
| `obra_portales` | (930-1098, 590-748) | PARTLY | Two arched doors on the end wall. The sprite's arcade of four arches along the side is not there. |

### Page 3: ruins

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `boqueron_ruina` | (785-892, 255-362) | PARTLY | A sound squat tower with merlons, a gun on top and a brick foot. The soot bars read as window slits; no breach shows. It reads as a whole tower, not a ruin. |
| `galera_quemada` | (968-1085, 375-462) | YES | Dark hull on sand, oars, mast stump. |
| `ruina_trapiche` | (1170-1272, 475-570) | PARTLY | Rollers under a black frame of two posts and a beam that reads as a gallows. The copper pan is an orange box; no brick oven. |
| `ruina_madera` | (632-728, 342-440) | YES | Dark burnt wall stumps with a standing gable piece. |
| `ruina_casa_baja` | (782-882, 452-545) | PARTLY | Low ochre stumps. No door or window frame stands, no rubble outside. |
| `ruina_bodega` | (928-1045, 572-670) | PARTLY | Ochre stumps with one opening at the end. The sprite's two arches and casks are not there. Close to `ruina_casa_baja`. |
| `ruina_iglesia` | (1078-1282, 670-845) | YES | White front with bell gable, cross and door; open nave behind. The broken wall tops are even steps and read a little like battlements. |

### Page 4: ruins

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `ruina_portales` | (690-882, 292-445) | PARTLY | Three arched openings now show on the end. Cool grey where the sprite is cream; the broken tops read as battlements, so it reads as a ruined fort. |
| `ruina_molino` | (958-1105, 455-578) | PARTLY | Grey stumps, a beam, a dark square slab for the wheel. The slab reads as a door, not a wheel; no brick course. |
| `ruina_tahona` | (1200-1358, 612-755) | PARTLY | Grey stumps, a pale disc and a beam. The millstone hardly shows; the sprite's frame and hook are missing. Close to `ruina_molino`. |

### Page 5: the castle

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `castillo` | (560-1450, 110-850) | PARTLY | Reads as a fort: high curtain, merlons, guns, sentry boxes, flag, a mound in three ochre steps. Still square: the corner bastions are square blocks, not points, so it is not the sprite's star fort. No ramp shows; the gate is a plain dark slot (800-845, 520-590). The flag reads as red and white checks (1005-1045, 258-305). |

### Page 6: defences

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `bateria` | (885-1012, 243-338) | YES | Grey ring, guns, white guardhouse under tile. |
| `baluarte_alto` | (1095-1240, 318-490) | PARTLY | Now about as tall as it is wide, with a stepped batter and the stone sentry box. It reads as a square tower. No point. |
| `baluarte` | (1380-1508, 455-615) | PARTLY | The same square tower, smaller, no sentry box. |
| `boca_puente_obra` | (648-810, 320-462) | PARTLY | A block with a dark door between two timber scaffolds. Its top is stepped slabs that read as a stair or a vault. No crane, no unfinished wall head. |
| `puerta_alta` | (870-1052, 410-612) | PARTLY | A gatehouse with a framed opening and wooden doors. Only one tower reads (the left); the sprite has a tower each side and a bell gable between. |
| `puerta` | (1145-1310, 628-785) | YES | Merlons and a round-headed dark gateway. |
| `muralla_alta` | (470-628, 398-575) | YES | Tall wall, merlons. |
| `muralla` | (718-838, 602-740) | YES | Low wall, merlons. |

### Pages 7 to 13: the cathedral's states (one to a page)

| Page | Sprite id | Reads? | What is missing or wrong |
|---|---|---|---|
| 7 | `catedral_obra` | PARTLY | Ochre church, hollow tower stump, portal, scaffold along the side, rafters now open to a dark nave (the deck is gone). Ochre plaster where the sprite is bare stone; every wall is at full height, where the sprite's side wall is half built with open arches. With rafters and scaffold on finished walls it reads like `catedral_reparo` (page 10). |
| 8 | `catedral_mayor` | YES | High nave, aisles, three doors, steps, tower at the right of the front as its sprite. Cool grey for warm tan stone (Daniel's). Stepped pyramid for the sprite's balustrade and dome. The belfry openings are flat yellow squares (1300-1460, 195-270) that read as lit windows in daylight. |
| 9 | `catedral_en_obra` | PARTLY | Walls of mixed height, thin white columns, merlon stub, scaffold. Cool grey for warm stone; the arched portal and the treadwheel are not there. It reads as much as a ruined temple as a church going up. |
| 10 | `catedral_reparo` | PARTLY | Rafters, scaffold, ochre panel round the portal. Still no treadwheel crane, no stacked stone; scaffold on the long side, not the front corner. Cool grey. |
| 11 | `catedral_herida` | YES | Front and its roof stand; side wall and roof behind torn open; rubble outside. The breach's edges are straight. |
| 12 | `catedral_sin_torre` | YES | Ochre, grey piers, carved portal, stump with yellow-filled bell openings (635-760, 345-410). |
| 13 | `catedral_torre` | YES | As page 12 with a white tower, one stage and a stepped cap. Yellow belfry squares again (630-760, 305-370). |

On pages 7, 11, 12 and 13 the portal front is the face in shade, so the camera sees the cathedral's best face dull olive. That is the light, not the build; a viewer will notice it.

### Page 14: churches

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `catedral` | (800-990, 198-372) | YES | Grey stone church, merlon tower above the ridge, cross. The door is whole now. No lower aisle. |
| `iglesia_santo_domingo` | (1010-1232, 252-520) | YES | Ochre, grey piers, pale portal, tile-capped tower. |
| `iglesia_trinidad` | (1310-1490, 462-640) | YES | White on an ochre base, cross, tile-capped tower. The tower stands at the front and hides much of the front from this camera. |
| `iglesia_san_francisco` | (520-745, 382-560) | YES | Bell gable of three openings, cloister with a green yard. The cloister is plain walls where the sprite has arches. |
| `iglesia_compania` | (800-1095, 535-760) | PARTLY | The pink church with two towers and a pediment reads. The white house against it (810-895, 662-745) shows three dark crosses on its wall: each balcony and the door under it make a cross. Beside a church they read as grave crosses. The sprite has a wooden gallery there. |

### Page 15: churches, convents, hospitals

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `iglesia_jesuitas` | (778-972, 185-390) | YES | Two capped towers, pediment, small roofs along the side. |
| `convento_huerta` | (950-1178, 345-525) | YES | Long house, gallery, bell gable, beds, trees, well. |
| `convento` | (1185-1480, 468-700) | YES | Cloister, green yard, bell gable. One floor where the sprite has two. |
| `hospital_lazaro` | (575-735, 375-500) | YES | Long low house, porch on posts, bell gable, fence. |
| `hospital` | (730-950, 475-665) | YES | White, two floors, hip roof, bell-cote. The arcade is on the shaded side and reads only as pale stubs under the wall. |

### Page 16

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `casa_gobierno` | (670-1410, 155-740) | YES | Arcade, two separate balconies under their own tiles (now as the sprite), hip roof, flag. The arcade side is in shade and its pillars read pale and thin. The flag reads as checks (1125-1175, 228-285). |

### Page 17: houses of government

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `cabildo_mayor` | (735-1002, 180-400) | YES | Arches on both floors, bell gable. |
| `cabildo` | (1008-1192, 312-475) | YES | Turret, loggia. |
| `aduana_real` | (487-757, 362-585) | YES | Gallery over arcade, hip roof. As close to `palacio_gobernador` as the sprites are. |
| `palacio_gobernador` | (1243-1522, 418-630) | YES | Hip roof, gallery, arcade, flag. The dormer is a notch whose shadow makes a dark cross on the roof (1320-1370, 480-520). |
| `palacio_inquisicion` | (810-1082, 568-820) | YES | Plain block, stone portal, balconies, arms panel. |

### Page 18: palace, mint, customs, harbour

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `palacio` | (785-940, 245-385) | YES | Gable, gallery over arcade. |
| `casa_moneda` | (983-1087, 358-470) | YES | Stone, studded door, barred windows. Two rows of windows on the end wall, where the sprite is one tall floor. |
| `aduana` | (1123-1282, 450-595) | YES | Grey stone, high arcade on the long side. |
| `muelle` | (1355-1442, 602-668) | YES | Deck on piles. |
| `muelle_grande` | (603-728, 388-470) | YES | Deck, piles, a box. |
| `astillero` | (765-862, 500-575) | PARTLY | A keel and upright posts on a slip. Nothing curves; it reads as a rack, not a hull in frame. |
| `trinchera_pipas` | (965-1085, 608-692) | PARTLY | A row of round tubs; at page size a row of mushrooms or stools. Stakes upright, no earth bank. |

### Page 19: houses, stores, two ships, burnt store

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `rancho` | (862-950, 248-320) | NO | A windowless box under a flat thatch-coloured lid: a crate or a chest. The sprite is an adobe house under tile with a fenced pen. |
| `aserradero` | (1010-1105, 333-405) | NO | A low white house with one flat red slab for a roof. The sprite is an open timber shed with stacked planks and a beehive kiln. |
| `balandra` | (1195-1290, 390-490) | YES | Hull, one mast, two sails. Sails grey and stepped where the sprite's are white and triangular. |
| `barco_pirata` | (1365-1515, 508-615) | PARTLY | Black sails, castles, bowsprit: a dark ship. The flag is Spain's red-yellow-red (F3). |
| `bodega` | (695-795, 283-393) | NO | A white two-storey house with two rows of windows. The sprite is a wooden plank store with wide doors. |
| `bodega_grande` | (828-968, 385-500) | PARTLY | Long low house with a wide door: reads as a store. White where the sprite is ochre; no arches; no goods outside. |
| `casa_baja` | (1018-1280, 500-695) | YES | Small houses, door, windows. |
| `casona` | (505-850, 372-660) | PARTLY | Two floors, coloured walls. The long balcony is still a dark beam with pegs (520-590, 440-500). No framed portal. Yellow and rose where the sprite is white (Daniel's ruling on colour). |
| `chamuscada_bodega` | (900-1190, 655-905) | NO | Grey walls under a flat brown roof, tall paired windows. No hole in the roof, no soot, no arch. It reads as a sound grey house, even as a modern flat-roofed block. |

### Page 20: trades, galleons, burnt house

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `chamuscada_casa_baja` | (845-1045, 228-385) | NO | As `chamuscada_bodega`: grey walls, brown roof, no hole. The two burnt kinds look the same. |
| `cuartel` | (1115-1240, 365-475) | NO | An ordinary white house. The sprite is long grey stone with a row of small windows. |
| `destileria` | (695-945, 310-500) | NO | Ordinary white two-storey houses. No arched door, no still, no casks. |
| `fundicion` | (998-1105, 488-612) | NO | An ordinary white house with no chimney. The sprite's tall brick stack and coal heap are its whole sign. |
| `galeon` | (1195-1345, 615-750) | YES | Castles, white sails, red band, flag as its sprite. |
| `galeon_anclado` | (520-625, 410-510) | YES | Bare masts, furled yards. |
| `granero` | (675-970, 520-765) | NO | White houses under tile with a wide door. The sprite is a wooden barn under thatch. |

### Page 21

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `hacienda` | (960-1415, 245-530) | NO | Town houses of two floors with the beam balcony and a wing. The sprite is a one-storey country house with a porch on posts and a rail. |
| `matadero` | (755-1225, 355-690) | NO | Ordinary houses. The sprite is an open shed on stone pillars with hanging meat, a pen and a trough. |
| `meson` | (535-890, 455-775) | PARTLY | Two floors with a balcony; beam balcony as `casona`; no arched door. |

### Page 22

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `mina` | (860-958, 230-318) | NO | A white house with a door. The sprite is a rock mound with a timbered adit and an ore cart. |
| `molino` | (1005-1255, 280-475) | NO | White two-storey houses. No water wheel, no stone. |
| `panaderia` | (670-910, 305-490) | PARTLY | White house, small grey chimney cube, a coloured slab for an awning. The sprite's brick oven and bread are not there. |
| `patache` | (1005-1110, 500-585) | YES | A small two-masted ship. Sails pale where the sprite's are tan. |
| `posada` | (1210-1350, 580-745) | PARTLY | Ochre, two floors. A dark balcony beam across the front with the door running up into it (a T). The sprite has no balcony: it is half-timbered with an arched door. |
| `saladero` | (495-775, 410-650) | PARTLY | The white house matches; the casks of salt and the fish rack, its sign, are not there. |

### Page 23

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `taberna` | (770-1000, 270-435) | NO | Plain low cottages. The sprite's arched double doors and casks are not there. |
| `taller` | (1070-1435, 410-665) | PARTLY | Awning slab, chimney cube, wing. No open front, no anvil. The wing reads as a second house stuck on. |
| `trapiche` | (600-880, 350-585) | NO | Ordinary houses. The sprite is an open shed with rollers and a copper pan. |

### Page 24: small things

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `fuente` | (893-960, 228-305) | PARTLY | A small basin on top of a pillar, like a font. The sprite has the large basin at the ground and the column in its middle: this is upside down. |
| `farol` | (1090-1117, 322-390) | YES | Post and lamp. |
| `rollo` | (1265-1342, 368-515) | YES | Column on steps. No cross on top. |
| `pozo` | (760-815, 275-378) | NO | A small stone trough under a tall dark frame of two posts and a beam: a gallows. The sprite is a round well under a small tile roof with a windlass. |
| `cruz` | (942-978, 378-480) | PARTLY | A cross on a small base. Dark wood where the sprite is a pale stone cross on a stepped plinth; it reads as a grave cross. |
| `cerca` | (1135-1195, 538-606) | NO | Three thick upright posts side by side, a stub of palisade. The sprite is a rail fence: posts and two rails. |
| `obra_bohio` | (560-690, 375-510) | PARTLY | Pole frame and a yellow block for the thatch. Reads as a frame with a box on it. |
| `obra_casa_alta` | (760-910, 505-668) | YES | White walls, part of the roof tiled, frame, scaffold. One building now. |
| `ruina_bohio` | (1015-1192, 688-878) | PARTLY | Solid dark walls, a tall gable piece. The sprite is charred posts on a low sill. Too solid; close to `ruina_madera`. |

### Page 25: small things

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `ruina_casa_alta` | (900-1020, 210-335) | PARTLY | A broken white-grey block, no longer pillars. Its even broken tops read as battlements, so it reads as a ruined tower. No rows of window holes. |
| `escombros` | (1098-1225, 365-448) | PARTLY | A stepped grey heap with dark beams. The beams stick out like gun barrels: at page size it reads as a small battery. |
| `solar` | (1335-1478, 485-582) | PARTLY | A grey square with a rope on four corner posts. It reads as a boxing ring. The sprite is bare earth with rubble and charred beams. |
| `piedras_obra` | (775-850, 345-405) | YES | Cut stone on a sledge. |
| `materiales_obra` | (935-1022, 470-522) | YES | Timber, cask, tiles, stone. |
| `andamio` | (1130-1285, 475-690) | YES | Poles and decks. The decks are thin and nearly invisible; no ladder, no hoist. |
| `garita` | (575-635, 398-490) | YES | Stone box, slits, finial, wall stubs. |
| `torreon` | (675-832, 405-660) | YES | Tall merlon tower. |
| `grua` | (960-1062, 680-790) | YES | Frame, wheel, jib, rope, load. |

### Page 26: small things and huts

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `cabria` | (975-1020, 208-318) | YES | Three legs, a load. |
| `canon` | (1137-1170, 365-392) | PARTLY | A dark barrel on a dark block, about 30 px. No wheels, no shot. |
| `carreta` | (1300-1360, 440-485) | YES | Bed, wheel, shafts. |
| `cajas` | (868-903, 338-375) | YES | Stacked boxes. |
| `barriles` | (1015-1062, 420-460) | YES | Casks. |
| `ancla` | (1195-1232, 508-565) | YES | Shank, stock, arms, rope. |
| `bohio` | (690-815, 352-485) | PARTLY | A box under a flat thatch-coloured lid in steps. No door or window on either face seen, no slope to the roof. |
| `bohio_largo` | (875-975, 487-585) | PARTLY | The same, long. |
| `chamuscada_bohio` | (1055-1205, 583-735) | NO | A doorless box under a flat brown lid. The sprite is a thatched hut half burnt, its rafters bare. |
| `choza` | (543-607, 468-543) | NO | A small square box under a flat lid. The sprite is round under a cone of thatch. |

### Page 27: huts, stalls, sacks, bales

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `choza_larga` | (893-993, 230-322) | PARTLY | As `bohio_largo`: box and flat thatch lid, no door, no plank walls. |
| `choza_monte` | (1070-1215, 292-440) | PARTLY | The same, and larger than the other huts, where its sprite is the smallest and roughest. |
| `puesto_fruta` | (1355-1435, 435-532) | PARTLY | Reads as a stall. Orange-brown where the sprite is red and yellow stripes. |
| `puesto_maria` | (745-850, 312-420) | PARTLY | A long green stall like the others. The sprite is a trestle under a cream cloth, with pots, melons and flowers. |
| `puesto_pan` | (958-1037, 435-535) | PARTLY | Orange-brown where the sprite is blue and white. |
| `puesto_portal` | (1138-1316, 548-728) | YES | Large red awning, wares. |
| `puesto_tela` | (530-608, 412-510) | YES | Green awning, cloth. |
| `sacos` | (722-770, 598-632) | NO | Pale grey-cream blocks with dark ends, like a toy building or pipes. The sprite is brown burlap sacks. |
| `fardos` | (937-980, 745-787) | PARTLY | Bales with rope lines, tan where the sprite's are white. |

### Page 28

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `horca_heno` | (932-990, 240-306) | PARTLY | A stepped yellow pyramid with a pole: a small monument. The sprite is a rounded rick with a fork. |
| `ahumadero` | (1055-1480, 280-582) | PARTLY | White houses with a chimney and awning. The sprite is stone with sausages on a rack. |
| `arbusto` | (760-808, 352-398) | NO | A bare green cube. The sprite is a round bush with red flowers. |
| `barca_pesca` | (930-1025, 428-530) | NO | Hull under the board; a mast, a net and two rails show (A6). |
| `bote` | (1180-1245, 620-675) | NO | Two dark lines and a pin (A6). |
| `canoa` | (810-900, 600-665) | NO | Two dark lines and specks (A6). |
| `botica` | (512-680, 350-530) | PARTLY | Yellow two-storey house with an awning (the balcony on top of it is gone). The sprite is white with an open shop front of jars and a tub. |

### Page 29: two-storey houses

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `casa_alta` | (1000-1355, 228-500) | PARTLY | The balcony is now a railed box. But the door below runs up into it, so every front carries a dark T, like a figure in the wall (enlarged: (1005-1048, 303-374)). Blue and cream where the sprite is white with a gallery the width of the house. |
| `casa_balcon` | (825-1190, 325-630) | PARTLY | Two of three have the same railed box and T; the first has no balcony at all. The sprite's balcony has its own tile roof, and its walls are ochre with shutters. |
| `casa_esquina` | (615-995, 440-775) | PARTLY | Same box and T; the blue one has none. No shutters, no roofed corner balcony. |

The three kinds on this page cannot be told apart.

### Page 30

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `casa_tienda` | (885-1232, 208-445) | PARTLY | Small house with a coloured awning slab. No shop window or counter. |
| `ceiba` | (1360-1480, 420-547) | PARTLY | A tree with a trunk and a crown in tiers; compact where the sprite's crown is far wider than tall. |
| `chamuscada_casa_alta` | (725-1070, 265-555) | NO | Grey two-storey houses under a whole stepped brown roof. No hole, no soot, no balcony. A sound grey house. |
| `confiteria` | (505-872, 383-685) | PARTLY | Same as `casa_tienda`. No green shutters, no counter of sweets. |
| `escritorio` | (965-1137, 690-878) | PARTLY | One storey with blue walls. The sprite has two storeys, white walls and blue shutters. |

### Page 31

| Sprite id | Region | Reads? | What is missing or wrong |
|---|---|---|---|
| `palma` | (862-915, 188-320) | PARTLY | Reads as a palm. Four short fronds where the sprite has eight long ones and coconuts. |
| `pesquera` | (1005-1448, 340-645) | NO | White houses under tile. The sprite is a plank hut under thatch with a fish rack and a net. |
| `sastreria` | (598-1000, 270-645) | PARTLY | Two-storey houses with an awning (no balcony now). No open front with bolts of cloth. |

### The count

146 pieces: **YES 55, PARTLY 63, NO 28.**

By page group: the finished cathedrals, churches, convents, hospitals and government houses (pages 8, 11 to 17) are 19 YES of 20. The defences and harbour pieces mostly read. The trades on pages 19 to 23 and 28, the huts on pages 26 and 27, and the burnt houses on 19, 20, 26 and 30 carry most of the NO.

## Earlier findings on the sheet

**From `2026-12-15_studio-qa_vista3d-kit.md`**

| Finding | Now | Evidence |
|---|---|---|
| The short balcony reads as a cross or T | CHANGED, still a fault | The balcony is a railed box now, but door and balcony still line up into a T (page 29; page 22 `posada`). On `iglesia_compania`'s house the three read as crosses (page 14 (810-895, 662-745)). |
| The long balcony reads as a beam with pegs | STILL | Page 19 `casona` (520-590, 440-500); page 21 `hacienda`, `meson`. |
| Balcony on top of awning (`sastreria`, `botica`) | FIXED | Page 28 `botica`, page 31 `sastreria`: awning only. |
| The wing's roof runs into the main roof | CHANGED | Wing roofs now stop below the main eave (page 21, 23, 28). They still read as a second house stuck on. |
| Houses of one kind stand into each other | FIXED | Every three of a kind stand apart. |
| `aserradero`'s one flat slab roof | STILL | Page 19 (1010-1105, 333-405). |
| `casona` = `hacienda` = `meson` | STILL | Pages 19, 21. |
| `casa_alta` = `casa_esquina` (and `casa_balcon`) | STILL | Page 29. |
| `casa_tienda` = `confiteria` | STILL | Page 30. |
| `botica` = `sastreria` | STILL | Pages 28, 31. |
| `taller` = `panaderia` = `ahumadero` | STILL | Pages 22, 23, 28. |
| `taberna` = `escritorio` = `casa_baja` | STILL | Pages 19, 23, 30. |
| Sixteen kinds on the default house | PARTLY FIXED | `empalizada`, `mercado`, `secadero`, `tinas`, `portales_*`, `rollo`, `pozo_grande` and the works have their own shapes now. Still the default house: `cuartel`, `fundicion`, `destileria`, `matadero`, `mina`, `molino`, `pesquera`, `saladero`, `trapiche`, and `granero`, `bodega`, `taberna`. |
| The awning reads as a slab | STILL | Pages 22, 23, 28, 30, 31. |
| The chimney is a speck | STILL | Page 22 (685-775, 300-330). |
| Burnt houses: the fallen-in roof does not read | STILL | Roofs are flat brown (pages 19, 20) or whole and stepped (page 30). No hole on any. |
| `casa_alta` hardly tall | STILL | Page 29: no taller than `casa_esquina`. |
| Doors (plain, arched, great) alike | NOT RE-JUDGED | Too small on this sheet to settle. |

**From `2026-12-16_studio-qa_vista3d-landmarks.md` and its re-check**

| Finding | Now | Evidence |
|---|---|---|
| `catedral_mayor`'s tower on the wrong side | FIXED | Page 8: right of the front, as its sprite. |
| The plain church door eaten at its foot | FIXED | Page 14 `catedral` (835-885, 310-370), `iglesia_trinidad`. |
| `catedral_obra`'s roof reads as a deck | FIXED | Page 7: dark nave between the rafters. |
| Works split in two | FIXED | Pages 2 and 24: one building each. |
| `obra_iglesia`'s bell gable | STILL | Page 2 (700-875, 458-612): a stepped gable with no openings. |
| The bastion's point | STILL | Page 6 and page 5's corners: square. The bastions are now taller, and read as square towers. |
| The castle's mound | CHANGED | Page 5: three ochre steps round the base. Reads as a plinth; whether it shows at city zoom is not judged here. |
| `catedral_reparo`'s crane and stone | STILL | Page 10. |
| `astillero` without a curve | STILL | Page 18. |
| `boca_puente_obra`'s top | STILL | Page 6: stepped slabs. |
| `ruina_casa_alta` a cluster of pillars | CHANGED | Page 25: a broken block now; reads as a ruined tower. |
| `ruina_portales` without an arch | CHANGED | Page 4: arches show on the end. Grey for cream. |
| `ruina_casa_baja` = `ruina_bodega` | CHANGED | Page 3: one opening on `ruina_bodega` now. Still close. |
| `boqueron_ruina`'s soot reads as slits | STILL | Page 3. |
| Small things too small (2c) | STILL | Pages 24 to 28: `canon` about 30 px, `cajas` 35 px, `sacos` 45 px, on boards half empty. |
| Labels on other pieces | PARTLY FIXED | Fixed: "pesquera" (page 31). Still: "piedras_obra" on `torreon`'s head (page 25 (752-825, 430-445)); "casa_alta" on a `casa_balcon` roof (page 29 (1110-1165, 472-486)). Moved: "casa_tienda" now lies on a `chamuscada_casa_alta` roof (page 30 (995-1060, 410-425)). |
| The flag reads as checks | STILL | Pages 5, 16, 17. Not St George's. |
| `catedral_mayor` cool grey | STILL | Daniel's. |
| `canon` without wheels; `trinchera_pipas`; `casa_moneda`'s end wall; `convento` one floor; `iglesia_trinidad`'s tower at the front | STILL | Pages 26, 18, 15, 14. |
| `ceiba` a flat slab | FIXED (since step 2.4) | Page 30. |

**From `2026-12-16_studio-qa_vista3d-step24.md`, section 2**

| Finding | Now |
|---|---|
| Stall awnings two flat slabs in one plain colour, no stripes | STILL (page 27). Thatch or cloth is Daniel's (B3). |
| Stall colours do not follow the kind (`puesto_pan`, `puesto_fruta`, `puesto_maria`) | STILL |
| `puesto_maria` not a different, poorer stall | STILL |
| `sacos` pale, reads as pipes | STILL (page 27 (722-770, 598-632)) |
| `fardos` tan, the sprite's white | STILL |
| `horca_heno` a stepped pyramid | STILL |
| `ceiba` compact | STILL |
| `palma` short fronds, no lean | STILL |
| `arbusto` a bare cube | STILL |

## Observations

- OBSERVATION, gallows. Three pieces carry a frame of two dark posts and a beam: `pozo` (page 24 (760-815, 275-378)), `pozo_grande` (page 1 (975-1090, 345-445)) and `ruina_trapiche` (page 3 (1170-1272, 475-570)). The two wells have nothing else above the water. A viewer will read gallows over a trough, not a well.
- OBSERVATION, the flag at sea. The galleon flies red-yellow-red because its approved sprite does. That flag dates from 1785. The castle and the governor's houses fly the Cross of Burgundy, after the earlier note. So the land and the sea fly two different flags of Spain, one of them out of period. This is the sprite's matter, for Daniel to rule on; the 3D follows it.
- OBSERVATION, burnt houses look modern. Grey walls, flat brown roofs and tall paired windows (pages 19, 20) look like a twentieth-century block more than a burnt colonial house. On the 1586 layer they take their house's wall colour, which will help; the missing hole in the roof will not.
- OBSERVATION, crosses and Ts on house fronts. Door and balcony line up on every two-storey house with a balcony (pages 21, 22, 29) and on `iglesia_compania`'s house.
- OBSERVATION, lit belfries in daylight. The bell openings of `catedral_mayor`, `catedral_sin_torre`, `catedral_torre` and `iglesia_santo_domingo` are flat yellow squares (pages 8, 12, 13, 14). In the dry light they read as lit windows.
- OBSERVATION, the cathedrals' fronts in shade (pages 7, 11, 12, 13). The light falls on the long side; the portal is the dull face.
- OBSERVATION, `catedral_obra` and `catedral_reparo` look alike: rafters, scaffold, hollow tower on finished walls. Only the wall colour parts them.
- OBSERVATION, odd readings of small things: `solar` a boxing ring; `escombros` a gun platform; `fuente` a font upside down; `cerca` three posts; `rancho` a chest.
- OBSERVATION, the trades. Twelve working kinds are plain houses (section "Earlier findings"). In the city a viewer cannot find the mill, the foundry, the mine or the slaughterhouse.
- OBSERVATION, the huts. All five huts and the burnt hut are doorless boxes under a flat lid. The poor quarter is plan B2's work, but the sheet shows how far off it is.
- OBSERVATION, the sheet itself. The boards are half empty on most pages (pages 4, 24 to 28), so small things stay small. The labels that lie on other pieces would send Daniel to the wrong house on pages 29 and 30.

## The worst ten, to work first

1. **`bote`, `canoa`, `barca_pesca`** (page 28): sunk under the board; only lines show. On the sheet only (in the city they sit on water), but Daniel cannot judge them as they are. Stand them on a strip of water or raise them on the sheet.
2. **`barco_pirata`** (page 19): Spain's flag on a pirate. Its sprite's black flag.
3. **`pozo`, `pozo_grande`** (pages 24, 1): gallows. A roof, a windlass, a round wall.
4. **`chamuscada_casa_baja`, `chamuscada_bodega`, `chamuscada_casa_alta`, `chamuscada_bohio`** (pages 20, 19, 30, 26): a sound house in grey. A hole in the roof and charred rafters, the sprites' whole sign. They are how the 1586 layer shows the fire.
5. **`mina`** (page 22): a house for a mine. A mound and an adit.
6. **The huts: `bohio`, `bohio_largo`, `choza`, `choza_larga`, `choza_monte`, `rancho`** (pages 26, 27, 19): boxes under a flat lid, no door; `choza` square for round, `rancho` thatch for tile. A sloped roof and a door would carry most of it.
7. **The balcony T: `casa_alta`, `casa_balcon`, `casa_esquina`, `posada`, `iglesia_compania`'s house** (pages 29, 22, 14): the door runs up into the balcony. The kit note found it on two-storey houses across the city.
8. **The trades on the default house: `molino`, `fundicion`, `matadero`, `trapiche`, `destileria`, `pesquera`, `taberna`, `granero`, `bodega`, `cuartel`, `aserradero`** (pages 19 to 23, 31): one mark each, as the earlier note asked (a wheel, a stack, an open shed, a thatch).
9. **`arbusto`** (page 28): a bare green cube; the step 2.4 note found bushes in yards all over the town.
10. **`hacienda`** (page 21): a town house with a beam, for a country house with a porch.

**Ready for Daniel's look as they are** (55): the YES rows above. Among them the strongest are pages 8, 11 to 17: every church, convent, hospital and house of government, `catedral_mayor`, `catedral_herida`, `catedral_sin_torre`, `catedral_torre`. Ready with one question each for him: `castillo` (square, not a star), `catedral_obra` (plaster for stone), `catedral_reparo` (no crane), `catedral_mayor` (grey), the stalls (B3).

## What I did not check

- Any face of a piece but the one the sheet's camera sees.
- The pieces in the city, on either layer, and the burnt houses with their house's wall colour on the 1586 layer.
- The rainy light, night, motion. The dry light only, from the pictures given.
- Heights by measure: by eye on one camera.
- The colours as colours: Daniel's alone (B3: ochre and rose, white and blue, leaves on garden ground, thatch or cloth on the stalls).
- Door kinds (plain, arched, great): too small on the sheet to settle.
- The code beyond the sheet's layout, the ships' flag and the boats' height.
