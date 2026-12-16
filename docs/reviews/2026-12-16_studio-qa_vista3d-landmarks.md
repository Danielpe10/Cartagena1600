# Studio QA: Vista 3D, ruins, works, defences, landmarks and harbour (stage 2, steps 2.2c and 2.3)

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make these shapes. Branch `vista-3d-qa-landmarks` (equal to `main`). Reviewed: the block shapes built on 2026-12-16 for ruins and works, defences, the cathedral's states, churches, convents and hospitals, houses of government, harbour pieces and small things, each against its own 2D sprite. Same item ids as `2026-12-15_studio-qa_vista3d-kit.md`. Filed as returned; nothing here has been fixed. Approval of art and of colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope: the shapes stay on the branch as the base, and the view stays a labelled work-in-progress preview. The builder's claim is half true. About twenty-five pieces now follow their sprite and can go to the owner. The claim fails for the defences as a group (too low, square, wrong sentry box), for every ruin and every works (one shape each, not the sprite's), and for eight pairs or groups that still cannot be told apart. One new fault is a period fault: the flag.

**First three fixes:** (1) the flag is an upright red cross on white, which is England's, where the sprites fly the Cross of Burgundy; (2) the contact sheet hides two labels and crowds the cathedrals, so the owner cannot be shown it as it is; (3) the defences: height, the bastion's point, the sentry box, the gates. Full ordered list in section 7.

## What was reviewed

- The contact sheet, ten pages, 146 pieces: `logs/vista3d_shots/qa_sheet/v3d_sheet1.png` to `v3d_sheet10.png`.
- The city on the real map, turn 48: `logs/vista3d_shots/qa_city/v3d_all.png`, `v3d_plaza.png`, `v3d_close.png`, `v3d_harbour.png`, `v3d_street.png`.
- Each piece's sprite, opened from `static/buildings.json` → `image`, set beside a crop of the 3D piece enlarged three to seven times (68 pieces, in `logs/vista3d_shots/qa_tmp/`, not committed).
- `studio/voxels.json` (`kinds.rules`, `props`), the builders' names and comments in `static/vista3d/main.js`, and `docs/shots/vista3d/2026-12-16/README.md`, as claims to test.

Stills only, one camera. Positions are pixel coordinates in each 1920x1080 picture. "Reads" means: a viewer who has not seen the label would name it.

## 1. Piece by piece

"Sheet" is the page and region. "City" is whether I found it in a city view and whether it reads there.

### The cathedral's states (page 4)

| Sprite id | Sheet | Reads? | Against its sprite | City |
|---|---|---|---|---|
| `catedral_torre` | (785-1250, 505-875) | YES. The best large piece. | Ochre plaster, grey piers, pale portal in tiers, tower beside the front: all there. The tower has one stage of bells and a stepped cap; the sprite has two stages, a dome and a lantern. | Not in these views. |
| `catedral_sin_torre` | (545-965, 350-665) | YES | As above with a stump. The stump's top is a flat dark square with two lit windows; the sprite's stump ends in an open bell arch. | `v3d_plaza.png` (180-700, 40-390): reads, faces the square, largest thing on it. |
| `catedral_mayor` | (685-1015, 105-365) | YES, as a great church | High nave, two aisles, three doors, steps, a window over the door: there. Colour is a cool grey-green; the sprite is warm tan stone. The tower's top is a stepped pyramid; the sprite has a balustrade and a small dome. The tower stands at the far end of the front, where the sprite sets it beside the near aisle. | Not in these views. |
| `catedral_herida` | (365-745, 230-505) | PARTLY. Reads as a church with its front half unroofed. | The breach is in the wrong place. The sprite keeps the front gable and the roof over it and has a hole torn in the side wall and the roof behind, with rubble spilling out. The 3D piece takes the roof off the whole front half, lowers the front gable to a stepped stub, and has no rubble outside. The inside face of the far wall is olive green (500-560, 300-400), a colour nothing else has. One column stands inside; the sprite has an arcade and fallen drums. | Not in these views. |
| `catedral_reparo` | (1260-1705, 425-760) | PARTLY. Reads as a large stone hall with a roof in frame. | Rafters and a scaffold are there. Missing: the treadwheel crane and the stacked stone at the front corner, which are the sprite's sign of "repair". The scaffold stands along the long side; the sprite has it at the front corner. All bare grey; the sprite keeps an ochre plaster panel round the portal. | Not in these views. |
| `catedral_en_obra` | (935-1315, 325-530) | NO. Reads as a walled yard with rows of headstones. | Walls are one or two blocks high and the columns are short pegs. The sprite's walls stand from knee height to full height, with a merlon tower stub, a portal arch, scaffolds and a wheel. The stub and a short scaffold are there (1205-1290, 380-520); nothing rises. | Not in these views. |
| `catedral` | (1235-1470, 715-920) | PARTLY. Reads as a chapel. | The sprite is a small stone church whose bell tower is twice the height of the nave, with a lower aisle. The 3D tower stops below the roof ridge (1245-1300, 770-860) and carries a cross as tall as itself. No aisle. Across the door lies a black bar wider than the door (1305-1345, 850-870), which reads as a shelf or a gash. | Not in these views. |
| `catedral_obra` (page 2) | (630-975, 115-375) | NO. Reads as an empty walled tank. | Built by `buildWorks`, not by the cathedral's builder: four plain pale walls of one height, a gap, poles along the back. The sprite has a tower stub in scaffold, a front with a pediment, a round window and a door, half the roof in frame, and an arcade in the side wall. It is the largest piece on page 2 and the furthest from its sprite. | Not in these views. |

On an east-west plot the tower is on the far side, as the day's record says. In `v3d_plaza.png` the stump stands to the right of the front and the arcade's roof ends against it (section 5).

### Churches (page 5)

| Sprite id | Sheet | Reads? | Against its sprite |
|---|---|---|---|
| `iglesia_santo_domingo` | (740-920, 100-295) | YES | Ochre, grey piers, pale portal, tile-capped tower at the far end. A close match. The nave is shorter than the sprite's and the round window is a grey square. |
| `iglesia_trinidad` | (900-1055, 205-350) | YES | White on an ochre base, cross on the front, tile-capped tower. The tower stands at the front right; the sprite has it at the left, set back. The door carries the same black bar as `catedral`'s (990-1010, 310-325). |
| `iglesia_compania` | (1240-1475, 375-585) | YES, as a two-tower church | Pink stone, two capped towers, buttresses. Missing: the pediment between the towers, and the white two-storey house with a wooden gallery joined to its side, which is how the sprite differs from the Jesuits'. The record admits the house. |
| `iglesia_jesuitas` | (1460-1735, 480-720) | YES, as the same church | Missing: the row of small tiled roofs over the side buttresses and the pointed spires. Without them it is `iglesia_compania` a little larger. |
| `iglesia_san_francisco` | (1025-1255, 315-465) | NO, as a church. Reads as a cloister. | The rule sends it to `buildConvent`. There is no church: no nave, no front. The sprite is a church with a tall three-bell gable front, and a cloister joined to it. The record says "chapel front not built"; what is missing is the whole church. |

In the city a pink two-tower church reads at full zoom (`v3d_all.png` (575-605, 570-600)) and a white church with one tower on the second island (1268-1294, 612-634). Good.

### Convents and hospitals (page 5)

| Sprite id | Sheet | Reads? | Against its sprite |
|---|---|---|---|
| `convento` | (660-915, 315-505) | YES, as a cloister | One floor where the sprite has two tiers of arches (admitted). The sprite's well in the yard is a cross here. |
| `convento_huerta` | (525-735, 235-390) | YES. The closest match of the day. | Long house, gallery, bell gable, walled beds, trees, well: all there. |
| `hospital` | (1085-1315, 530-730) | YES | Two floors over an arcade, hip roof, bell-cote. The arcade's pillars read as legs under the wall, as on every arcaded piece. |
| `hospital_lazaro` | (910-1095, 440-585) | YES | Long low house, porch on posts, bell gable, fenced yard, well. A close match. |

### Houses of government (pages 5 and 6)

| Sprite id | Sheet | Reads? | Against its sprite |
|---|---|---|---|
| `casa_gobierno` | p5 (665-1000, 540-845) | YES | Arcade, closed balconies, hip roof, flag. The sprite's two balconies have their own tile roofs and stand apart; here they are one dark band in two lengths. The flag is wrong (section 2). In `v3d_plaza.png` (945-1340, 50-330) and `v3d_street.png` (820-1250, 60-380) it reads well and faces the square. |
| `cabildo_mayor` | p6 (680-905, 125-305) | YES | Arches on both floors, stone bell gable. A close match. In `v3d_plaza.png` (1335-1790, 190-550): reads, faces the square. |
| `cabildo` | p6 (865-1020, 215-345) | YES | Bell turret, railed loggia. Differs from `cabildo_mayor` by the turret and by size; enough. |
| `palacio` | p6 (540-700, 240-380) | YES | Gable roof, wooden gallery over an arcade. A close match. |
| `palacio_gobernador` | p6 (1005-1215, 275-430) | YES | Hip roof, gallery, arcade, flag. The dormer is a notch two pixels high (1045-1085, 325-340). The flag is wrong. |
| `aduana_real` | p6 (1210-1465, 375-565) | YES, as a palace | It is `palacio_gobernador` without flag and dormer. The two sprites are that close too, so this follows them. |
| `palacio_inquisicion` | p6 (1475-1715, 500-705) | YES | Plain block, stone portal, a balcony to each window, pale arms panel. A close match. |
| `casa_moneda` | p6 (685-800, 335-450) | PARTLY | Reads as a grey two-storey house. The sprite is one tall storey of ashlar with a studded door and three barred windows. Here: two rows of windows, plain grey wall. |
| `aduana` | p6 (770-930, 405-545) | PARTLY | The sprite's four great arches take half the wall's height. Here they are pale blobs at the foot of the wall (800-900, 500-535). Without them it is `casa_moneda`. |

Every hip roof (hospital, `casa_gobierno`, `palacio_gobernador`, `aduana_real`, `palacio_inquisicion`) is four or five flat rings and reads as a stepped pyramid from above. OBSERVATION; it is the block style, and it is consistent.

### Defences (pages 3 and 5)

| Sprite id | Sheet | Reads? | Against its sprite |
|---|---|---|---|
| `castillo` | p3 (540-885, 175-430) | PARTLY. Reads as a large walled yard with corner blocks. | The sprite is a tall star fort on an earth mound: pointed bastions, walls about as high as a bastion is wide, a ramp, stone-domed sentry boxes. Here: a low square with square corner blocks (admitted), a flat ochre band for the mound (560-870, 330-420), walls about a quarter as high as the yard is wide, sentry boxes white with red tile caps. A small ramp is there (625-650, 350-375). The flag is wrong. |
| `bateria` | p3 (885-1015, 345-445) | YES | Grey ring, guns, guardhouse under tile. The merlons are as tall as the wall; the sprite's wall is low with shallow openings. Its grey sets it apart from every other defence, as in the sprite. |
| `baluarte_alto` | p3 (1010-1190, 420-560) | PARTLY | Reads as a low square gun platform. The sprite is tall (height about 0.6 of width), battered, with its angle pointed at the viewer and a stone-domed sentry box on the angle. Here: height about 0.3 of width, square (admitted), two plain steps for the batter, sentry box white with a red cap. Half the floor is striped in two tones (1045-1165, 440-520) and reads as a flight of steps or a tiled slope. |
| `baluarte` | p3 (1205-1355, 510-645) | PARTLY | The same platform, smaller, no sentry box. The sprite's flanks and point are not built. |
| `puerta_alta` | p3 (400-565, 290-440) | PARTLY | Reads as a blockhouse with a square black hole. The sprite has two equal towers, a round arch with a wooden door, and a bell gable between. Here the towers are unequal (`v3d_harbour.png` (545-785, 175-420): the right one a third taller), the opening is square and black, and the "arms" are a red fleck six pixels wide on the roof (455-465, 345-360) that nobody will read as arms. |
| `puerta` | p3 (535-650, 415-520) | PARTLY | Same square black opening, same red fleck. Reads as a bunker. The sprite's round arch is the whole character of the piece. |
| `boca_puente_obra` | p3 (1395-1585, 605-755) | PARTLY | `puerta` with a timber frame at each side. Reads as a gate under scaffold. The sprite's crane on top and unfinished wall-head are missing; the walls are complete and crowned. |
| `muralla_alta` | p3 (675-825, 490-630) | YES | Merlons, a wooden walk. The walk is a brown line one pixel wide; the sprite's is as wide as the merlons. |
| `muralla` | p3 (860-970, 635-740) | YES | Two rows of merlons, as the sprite. |
| `torreon` | p5 (605-715, 450-600) | YES | A close match. A stepped foot where the sprite's is battered. |
| `garita` | p5 (555-610, 440-505) | NO | Reads as a small shrine or dovecote: a white square box under a red tile cap. The sprite is a round stone box under a stone dome with a finial, between two stubs of wall. The same white-and-red box sits on `castillo` and `baluarte_alto`. |
| `trinchera_pipas` | p6 (1005-1145, 790-900) | PARTLY | Enlarged seven times: ten square tubs with earth in them and a post before each. At sheet size it reads as a row of stools or a bench. The sprite's casks are round, hooped, twice as tall, with slanted sharpened stakes and an earth bank. |
| `empalizada` | p1 (685-780, 220-305) | YES, as a plank fence | The sprite is a row of leaning sharpened stakes with brushwood. Here a tight upright board wall. |

No wall stands between the bastions in any city view (section 5).

### Harbour (pages 5 and 6)

| Sprite id | Sheet | Reads? | Against its sprite |
|---|---|---|---|
| `muelle` | p6 (930-1030, 520-600) | YES | Deck on piles. A crate is added. |
| `muelle_grande` | p6 (1060-1215, 590-705) | YES | Deck, piles, bollards. In `v3d_harbour.png` (565-1060, 770-1080) the piers run from the quay into the water and read well. |
| `tinglado` | p5 (385-530, 340-460) | PARTLY | A roof on posts. The roof is two flat slabs; the sprite's is a hip roof. The goods the record says are beneath cannot be seen on the sheet or in `v3d_harbour.png` (460-745, 430-640) and (70-405, 755-1080). It is the same piece as `mercado` and `portales_*` (section 3). |
| `astillero` | p6 (380-480, 360-435) | PARTLY | Enlarged: a keel with upright ribs and props. At sheet size: a rack or a bed frame. The builder's comment says "the lower planks on"; no planking shows. No curve at stem or stern. The piece is 90 px wide for a plot of 2 by 3. |
| `grua` | p6 (1285-1365, 690-775) | PARTLY | Reads as a hoist: post, arm, rope, load. The treadwheel, which is the sprite's whole silhouette, shows as a brown slab against the post. The frame under it is missing (admitted). The post has an ochre cap the colour of thatch (1305-1330, 700-715; in `v3d_harbour.png` (650-690, 645-670)). |
| `cabria` | p6 (1430-1495, 760-860) | PARTLY | Reads as planks leaning together. The three legs do not part from this camera; the comment in the code says two legs, the sprite has three. |
| `canon` | p6 (515-555, 435-470) | YES when enlarged; a speck on the sheet | Barrel, carriage, shot. No wheels. |
| `carreta` | p6 (593-645, 487-533) | YES | Bed, load, shafts, wheel slabs. |
| `cajas` | p6 (685-727, 555-595) | YES | Stacked boxes. In `v3d_close.png` (695-830, 795-955) they read well. |
| `barriles` | p6 (782-827, 625-667) | NO | Three brown cubes with a darker band. Reads as darker crates. |
| `ancla` | p6 (888-935, 710-750) | NO | A dark T lying flat with a brown bar at one end. Reads as a hammer. No curved arms, no rope. |

### Ruins (pages 2 and 3)

All twelve are one shape from `buildRuin`: wall stumps of uneven height round a dark floor, one tall corner with a dark top, a beam, a few stones. Two colours: grey for masonry, brown for wood.

| Sprite id | Sheet | Against its sprite |
|---|---|---|
| `ruina_casa_alta` | p2 (338-445, 360-448) | Sprite: two storeys, white plaster, soot, window holes, charred beams. Here grey, no taller than `ruina_casa_baja`. |
| `ruina_casa_baja` | p2 (430-555, 440-532) | Sprite: ochre plaster, a door and window still framed. Here grey stumps. |
| `ruina_bodega` | p2 (1235-1380, 790-925) | Sprite: ochre, two arches standing. Here grey stumps. |
| `ruina_iglesia` | p2 (490-705, 500-670) | Sprite: the white bell gable and front stand whole; the nave is open. Here a larger grey ruin (admitted). |
| `ruina_portales` | p2 (820-1025, 735-925) | Sprite: two tiers of arches, cream. Here grey stumps. |
| `ruina_molino` | p2 (695-835, 630-755) | Sprite: a water wheel and a millstone. Neither is here. |
| `ruina_tahona` | p2 (1035-1190, 910-1060) | Sprite: a millstone and its beam on a paved floor. Neither is here. |
| `ruina_trapiche` | p3 (790-890, 175-250) | Sprite: a charred timber shed over a roller press and a copper pan. No masonry walls at all. Here grey masonry stumps. |
| `boqueron_ruina` | p2 (1045-1215, 660-810) | Sprite: a squat stone fort tower, whole, with a gun on top, soot and one breach. Here an ordinary house ruin. Wrong kind of thing. |
| `galera_quemada` | p2 (625-775, 380-490) | Sprite: a burnt galley's hull on the sand, with oars. Here a brown house ruin. Wrong kind of thing. |
| `ruina_bohio` | p2 (785-885, 485-575) | Sprite: charred posts, a low earth sill, ash. Here brown wall stumps taller than the sprite's. Near enough. |
| `ruina_madera` | p2 (905-1035, 530-675) | Sprite: charred plank walls and posts. Near enough. |

Do they read as ruins? YES, all twelve, and none can be mistaken for a works. That answers the owner's morning note. Do they follow their sprites? Two of twelve do.

### Works (pages 1 and 2)

All eight are one shape from `buildWorks`: pale walls of one height, a doorway, poles along the back, a pale slab and a timber stack in front.

| Sprite id | Sheet | Against its sprite |
|---|---|---|
| `obra_casa_alta` | p2 (1120-1210, 335-412) | Sprite: two storeys up, half the roof tiled, the rest in rafters, a scaffold with decks and a ladder. Here walls four blocks high (admitted). |
| `obra_casa_baja` | p2 (1230-1340, 395-492) | Sprite: ochre walls to full height, rafters on. Here pale low walls. |
| `obra_bodega` | p2 (990-1095, 275-355) | Sprite: ochre, two arches, roof beams laid. Here pale low walls. |
| `obra_iglesia` | p2 (1350-1540, 450-608) | Sprite: white church, bell gable built, roof in rafters. Here a plain walled box. |
| `obra_portales` | p2 (490-625, 280-405) | Sprite: the arcade built, upper floor up, rafters on. Here a plain walled box. |
| `obra_bohio` | p1 (465-555, 315-398) | Sprite: a pole frame, half thatched, cane walls. Here tan solid walls with poles. |
| `obra_madera` | p1 (530-645, 375-472) | Sprite: a timber frame with rafters and plank walls half up. Here tan solid walls with poles. |
| `catedral_obra` | p2 | See the cathedral table. |

Do they read as works? PARTLY: as "low new walls with poles", by colour and the timber stack. The thing every sprite shows, a roof in bare rafters, is on none of them, though the cathedral's builder already draws rafters for `catedral_reparo`. The "scaffold along one side" is a row of bare poles with no deck; the piece `andamio` has decks.

### Rubble, stacks, scaffold (page 3)

| Sprite id | Sheet | Reads? |
|---|---|---|
| `andamio` | (1355-1465, 420-545) | YES. Poles and three decks. No ladder, no hoist. |
| `escombros` | (900-985, 250-300) | NO. A flat dark square with a few lumps. The sprite is a heap of stone, tile and charred beams as high as it is wide. |
| `solar` | (1005-1090, 305-355) | NO. The same flat dark square. |
| `materiales_obra` | (1120-1185, 355-405) | PARTLY. A pale stone stack and a timber stack. The sprite adds barrels and a pile of tiles. |
| `piedras_obra` | (1240-1310, 405-460) | PARTLY. The same two stacks the other way round. The sprite is stone blocks on a sledge, no timber. |

## 2. Faults of construction

- **F3 FAIL, new: the flag.** `palacio_gobernador` (sheet 6, (1105-1130, 285-305)), `casa_gobierno` (sheet 5, (865-885, 628-655); `v3d_plaza.png` (1185-1225, 70-110); `v3d_street.png` (1280-1325, 0-20)) and `castillo` (sheet 3, (705-725, 245-270)). A white flag with an upright red cross. That is the cross of St George, the flag of the English who burnt this town in 1586. All three sprites fly the Cross of Burgundy: a ragged red saltire on white. In `v3d_street.png` it is the first thing against the sky.
- **The black bar across church doors.** `catedral` (sheet 4, (1305-1345, 850-870)) and `iglesia_trinidad` (sheet 5, (990-1010, 310-325)): a black slab wider than the door, standing out from the wall above it. Reads as a shelf. It is on the two churches whose rule says `plain`.
- **The gates' opening.** A flat black rectangle (sheet 3, (445-465, 370-400) and (565-585, 470-495); `v3d_harbour.png` (680-725, 315-395)). The builder's comment says "an arched way through it". I cannot tell from one camera whether it goes through. It is not arched.
- **`baluarte_alto`'s striped floor** (sheet 3, (1045-1165, 440-520)): half the gun platform in two-tone stripes. `castillo`'s yard has the same band (640-790, 285-310).
- **`catedral_herida`'s olive inner wall** (sheet 4, (500-560, 300-400)).
- **A6 PASS.** Nothing built today floats or sinks on any page. **Nothing pokes through** on the sheet. In the city one roof meets one tower (section 5).

## 3. What still cannot be told apart

- **`escombros` = `solar`.** One flat dark square.
- **`materiales_obra` = `piedras_obra`.** The same two stacks. The same two stacks also stand in front of every `obra_*`.
- **`iglesia_compania` = `iglesia_jesuitas`.** Size only.
- **`iglesia_san_francisco` = `convento`.** Both are four wings, a green yard and a small bell gable at a corner. One of the two is meant to be a church.
- **The nine masonry ruins**: `ruina_casa_alta`, `ruina_casa_baja`, `ruina_bodega`, `ruina_iglesia`, `ruina_portales`, `ruina_molino`, `ruina_tahona`, `ruina_trapiche`, `boqueron_ruina`. Size only. **The three wooden ones**: `ruina_bohio`, `ruina_madera`, `galera_quemada`. Size only.
- **The six pale works**: `obra_casa_alta`, `obra_casa_baja`, `obra_bodega`, `obra_iglesia`, `obra_portales`, `catedral_obra`. Size only. **`obra_bohio` = `obra_madera`.**
- **`tinglado` = `mercado` = `portales_a` = `portales_b`** (page 5 (385-530, 340-460); page 1 (980-1445, 420-760)). A tile roof on posts, four times. An arcade, a market hall and a quay shed are one piece.
- **`aduana` ≈ `casa_moneda`.** Grey gabled blocks with small windows.
- **`baluarte` ≈ `baluarte_alto`.** The sentry box is the only difference; that is fair to the sprites, less so once the tall one is as tall as its sprite.
- **`puerta` ≈ `boca_puente_obra`** without its two timber frames.
- **`cajas` ≈ `barriles`.** Colour only.
- **`aduana_real` ≈ `palacio_gobernador`.** The sprites' doing; noted, not a fault of the build.

Told apart well: the cathedral with tower, without, wounded and under repair; one-tower church from two-tower church; cloister from church from palace; `cabildo` from `cabildo_mayor`; battery from bastion; ruin from works; crane from cabria; quay from shed.

## 4. Faults in the contact sheet itself

- **Page 6, a piece with no label**: a thatched hut at (1200-1335, 920-1050). Its label falls below the page. By elimination it is `bohio`, the one building id that appears on no page. The record places this on "sheet 5"; it is page 6 today.
- **Page 2, `ruina_tahona`** (1035-1190, 910-1060): label off the bottom, as the record says. Still so.
- **Page 4 is crowded.** Seven cathedrals stand close enough that `catedral_sin_torre`'s stump covers the broken end of `catedral_herida` (560-640, 410-520), `catedral_torre`'s tower covers the corner of `catedral_sin_torre` (795-900, 540-640), and the label "catedral_mayor" lies on `catedral_herida`'s roof (733-818, 333-348).
- **Labels lying on another piece**: "iglesia_santo_domingo" between two pieces on page 5 (703-828, 288-302), "convento" on `torreon`'s head (698-746, 488-502), "cabildo_mayor" on `palacio`'s roof on page 6 (681-761, 301-315), "ruina_trapiche" on `castillo`'s far corner on page 3 (782-862, 246-260).
- **Small things are too small to judge.** `canon` is 30 px, `ancla` 40 px, `cajas` and `barriles` 40 px, on a page whose lower right half is empty board. Page 10 holds two pieces on an empty board.
- **One camera.** Every piece is seen from one side. The far faces, and whether a gate goes through, cannot be judged from the sheet.
- **The sheet's order mixes kinds**: `tinglado`, `garita` and `torreon` stand among the churches on page 5; `ruina_trapiche` and the rubble among the defences on page 3; `casa_gobierno` is on page 5 and the other houses of government on page 6.

## 5. The city views

- **D1 PASS, new.** `v3d_plaza.png`: the cathedral (180-700, 40-390) and `casa_gobierno` (945-1340, 50-330) face the square and are the largest things on it; `cabildo_mayor` (1335-1790, 190-550) faces it too. The square's fronts are ochre and white where the kit note found "four olive-grey boxes". This is the day's clear gain.
- **A1 FAIL.** `v3d_plaza.png` (695-890, 85-250): the arcade's tile roof ends against the side of the cathedral's tower stump, and a house roof behind meets the tower's back (690-730, 70-120). The kit note had this spot as "the low ochre building runs into the big box". Still open, in a new form.
- **OBSERVATION.** `v3d_plaza.png` (30-310, 190-410): `palacio_inquisicion` turns its portal and balconies to the side street and an end wall with four windows to the square. It stands a few pixels from the cathedral's piers (300-330, 250-330). Whether it should front the square is the map's matter.
- **The castle is lost at city zoom.** `v3d_all.png` (1810-1900, 425-490): a pale flat square the colour of the ground round it, on a star-shaped pale patch. The square shape does not fill the star the map draws. Four red dots (the sentry boxes' caps) are all that marks it. A fort should be the strongest shape on that island.
- **The bastions stand alone.** `v3d_all.png`: pale squares at (335-360, 430-455), (375-400, 500-520), (455-480, 598-620), (665-695, 640-665), (840-865, 610-635), (875-900, 670-695), (1395-1425, 930-960), (1570-1600, 625-650). No length of wall joins any two, on either island. `muralla` and `muralla_alta` appear in no city view. C1 and B4 cannot be judged; if the 1600 map has no wall yet, the bastions read as paved platforms on a beach.
- **B5 / C1 FAIL (carried, now with a building on it).** `v3d_all.png` (650-700, 655-700): the battery stands on a square of sand its own size, set in the water off the harbour point. The kit note had this as "the detached sand square".
- **The gate at the harbour** (`v3d_harbour.png` (545-785, 175-420)) stands free on open ground with no wall either side, its opening toward the quay. Two more stand at the bridge ends (`v3d_all.png` (820-840, 480-500), (900-925, 530-555)); those read as bridgeheads.
- **Scale against houses.** Cathedral, palaces and churches are plainly larger than houses and read at full zoom. The crane (`v3d_harbour.png` (640-735, 640-775)) is about twice a person's height; fair. The sheds are long and low; fair.
- **Nothing built today stands on water or on a street** in these five views, the battery's sand square aside.
- **Carried from the kit note, unchanged:** B3 (the dark rectangle in the plaza, `v3d_plaza.png` (835-1050, 490-620)); D3 (tree and fountain, (760-1015, 330-500)); D2 PARTLY (sixteen closed thatched boxes fill the square; `v3d_close.png` and `v3d_street.png` are again all stalls); E4 (`v3d_harbour.png` left edge y≈912 "enca"; `v3d_close.png` right edge y≈657 "El Go"; `v3d_street.png` right edge y≈397); people at city zoom. Plain brown cubes remain at `v3d_plaza.png` (905-970, 880-950) and (1210-1260, 540-580) and `v3d_harbour.png` (365-435, 700-765).

## 6. The day's record and the kit note

**Is the record's list of departures honest?** Honest in tone, not complete. It says plainly that the builder looked at reduced size and took no frame reading. What it lists is true. What it leaves out:

- the flag;
- the sentry box white under red tile, on three pieces;
- `castillo` and both bastions far lower than their sprites (it admits "square, not pointed", not the height);
- `catedral_en_obra` flat, `catedral`'s tower below the ridge, `catedral_obra` a plain box;
- `catedral_herida`'s breach in a different place from the sprite's;
- `catedral_reparo` without its crane; `catedral_mayor` grey with a pyramid for a dome;
- `iglesia_san_francisco` has no church at all ("chapel front not built" understates it);
- `iglesia_jesuitas` cannot be told from `iglesia_compania`;
- `boqueron_ruina`, `galera_quemada` and `ruina_trapiche` are not house ruins in their sprites;
- no works has rafters;
- `escombros` = `solar`, `materiales_obra` = `piedras_obra`;
- the treadwheel, the barrels and the anchor do not read; the shed's goods cannot be seen.

**Stale lines in it:** the closing list still says "`trinchera_pipas` and `boca_puente_obra` are still plain blocks"; both were built later the same day. "The tall gate has a tower either side" is true only loosely: one tower is a third taller. `studio/voxels.json` → `props.bastion.about` still calls the castle "the castle ('keep')" though the keep was removed. These are the librarian's to list.

**The kit note's open items**

| Item | Status | Evidence |
|---|---|---|
| Fix 3, not-houses built as houses | ANSWERED | Page 1: `rollo` is a column, `pozo_grande` a well, `empalizada` a fence, `tinas` vats, `secadero`, `mercado` and `portales_*` roofs on posts. Page 2: every `obra_*` roofless. New: the three sheds are one piece. |
| Section 5, landmarks a stone box with a house door | ANSWERED for all but `catedral_obra`, `catedral_en_obra`, `iglesia_san_francisco` | Tables above. |
| Section 5, defences flat boxes, no parapet, no opening | PARTLY | Parapets, guns and openings are there. Slope and height are not. |
| Section 5, harbour brown boxes | PARTLY | Quays answered. Crane, cabria, shipyard, anchor, barrels partly. Ships, `fardos`, `sacos`, `horca_heno` untouched (pages 7 to 9). `galera_quemada` went from a grey slab to a house ruin; still not a ship. |
| Section 5, ruins one grey slab | PARTLY | They read as ruins. They are still one shape. |
| Landmarks' doors a tenth of the wall | ANSWERED | Portals are in scale. |
| D1 CANNOT TELL | PASS | Section 5. |
| Colour stands behind the plaza, not on it | ANSWERED | Section 5. |
| A1, the building into the big box at the plaza's upper left | STILL OPEN | Section 5. |
| B3, C1 (sand square), D2, D3, E4, people at city zoom | STILL OPEN | Section 5. Not this work's to answer. |
| Fix 1 (balcony), fix 2 (wing), `puesto_*` closed boxes, kinds of house alike | NOT RE-EXAMINED | Pages 7 to 10 seen at page size only. The balconies now show as railed boxes at that size; wings' second roofs still show on `casa_baja` (page 7) and `taberna` (page 9). |
| Worse than on 2026-12-15 | NONE of the old items. | New faults are the flag, the red-capped sentry boxes and the castle's loss at city zoom. |

## 7. Verdict

```
A1 FAIL   v3d_plaza.png (695-890, 85-250): arcade roof against the cathedral's tower
A2 PASS   A4 PASS   A6 PASS
A3 FAIL   the battery on its own square of sand in the water (also B5, C1 carried)
A5 FAIL   sentry boxes white and red among tan stone; catedral_mayor cool grey beside ochre churches
B3 FAIL (carried)   D2 PARTLY (carried)   D3 FAIL (carried)   E4 FAIL (carried)
C1 CANNOT TELL   no wall between bastions in any city view
C2 PASS   C3 PASS
D1 PASS (was CANNOT TELL)
F2 FAIL (KNOWN: plain cubes for fardos, sacos, horca_heno and two on the plaza)
F3 FAIL   the flag: St George's cross for the Cross of Burgundy
G1 PASS
VERDICT: SHIP WITH FIXES — F3 (flag), the sheet's faults, the defences, the pairs of section 3
```

**Fixes, in the order I would take them**

1. **The flag.** A red saltire on white on `castillo`, `casa_gobierno`, `palacio_gobernador`. Small, and the only fault a viewer of the stream could call an error of history.
2. **The sheet.** Bring `bohio`'s and `ruina_tahona`'s labels onto the page; give page 4 room so no cathedral covers another; use the empty half of each page to stand small things larger. Until then the owner is shown pieces he cannot see.
3. **The defences.** Give `castillo`, `baluarte` and `baluarte_alto` their sprite's height and a point; a real mound under the castle so it reads at city zoom; the sentry box in stone under a stone cap; the gates a round-headed opening and towers of one height; drop the red fleck or make it a panel on the front.
4. **The pairs.** `iglesia_san_francisco` its church and bell-gable front; `iglesia_compania` its house or `iglesia_jesuitas` its buttress roofs; `escombros` a heap; `piedras_obra` stone only; `aduana` arches half the wall high; `tinglado` a hip roof and goods that show, so it parts from the arcades and the market.
5. **Three cathedrals.** `catedral`'s tower to twice the nave; `catedral_en_obra`'s walls to mixed heights; `catedral_obra` through the cathedral's builder, not `buildWorks`. Then `catedral_herida`'s breach to the side and `catedral_reparo`'s crane.
6. **Ruins and works by what they were.** Wall colour from the building (white, ochre, cream); rafters on works; `ruina_iglesia` its standing front; `boqueron_ruina` a damaged tower; `galera_quemada` a hull; `ruina_trapiche`, `ruina_molino`, `ruina_tahona` their machine.
7. **Harbour small things.** The crane's wheel; barrels that are not cubes; the anchor's arms; planks on the hull.
8. **The city.** The arcade's roof clear of the cathedral's tower; the battery's square of sand.

**Ready for the owner to look at for approval**

`catedral_torre`, `catedral_sin_torre`, `catedral_mayor` (with the question of grey against tan put to him), `iglesia_santo_domingo`, `iglesia_trinidad`, `convento_huerta`, `hospital`, `hospital_lazaro`, `casa_gobierno` and `palacio_gobernador` (once the flag is right), `cabildo_mayor`, `cabildo`, `palacio`, `aduana_real`, `palacio_inquisicion`, `torreon`, `bateria`, `muralla`, `muralla_alta`, `muelle`, `muelle_grande`, `andamio`, `carreta`, `cajas`, `canon`.

**Ready, each with one departure he should rule on:** `catedral_herida` (where the breach is), `catedral_reparo` (no crane), `convento` (one floor), `iglesia_compania` (no house).

**Not ready**

`catedral`, `catedral_en_obra`, `catedral_obra`; `iglesia_san_francisco`, `iglesia_jesuitas`; `aduana`, `casa_moneda`; `castillo`, `baluarte`, `baluarte_alto`, `garita`, `puerta`, `puerta_alta`, `boca_puente_obra`, `trinchera_pipas`; `tinglado`, `astillero`, `grua`, `cabria`, `barriles`, `ancla`; every `ruina_*`, `boqueron_ruina`, `galera_quemada`; every `obra_*`; `escombros`, `solar`, `materiales_obra`, `piedras_obra`.

**What I did not look at**

- Pages 7 to 10 (houses, huts, stalls, ships, trees) beyond a look at page size: not built today, and not judged here.
- `fuente`, `fuente_mayor`, `farol`, `rollo`, `pozo`, `pozo_grande`, `cruz`, `cerca`, `tinas`, `secadero`, `mercado`, `portales_*` against their sprites; seen at page size only.
- The far side of any piece, and whether a gate's opening goes through: one camera.
- The builders' code line by line. I read rules, names and comments, not geometry.
- The colours as colours: placeholders, and the owner's alone.
- Motion, frame time, the owner's browser. No frame reading exists after the second cuts and I took none.
- The 1586 layer in the city, where ruins and works would stand: no ruin or works appears in any of the five city views, so none was judged at city size.
- These pieces in the city: every cathedral state but `catedral_sin_torre`, `catedral_mayor`, the convents and hospitals up close, `palacio`, `palacio_gobernador`, `aduana`, `aduana_real`, `casa_moneda`, `torreon`, `garita`, `muralla*`, `astillero`, `cabria`, `canon`, `ancla`, `trinchera_pipas`. I found them in no view or only as specks.
- The north end of the first island and the two country islands in `v3d_all.png`, beyond the castle.
- The standard 80 by 48 map.
- Whether each landmark's plot and facing on the map are right: I report what faces where, not what should.
