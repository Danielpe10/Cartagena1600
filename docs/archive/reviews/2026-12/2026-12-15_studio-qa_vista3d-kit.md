# Studio QA: Vista 3D, the first cut of the building kit (stage 2, steps 2.1 and 2.2)

*2026-12-15. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make the kit. Branch `vista-3d-stage2`. The fourth note of the day on this view, after `2026-12-15_studio-qa_vista3d-evening.md`; same item ids. Filed as returned; nothing here has been fixed. Approval of art and of colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope: the kit can stay on the branch as the base for the next steps, and the view stays a labelled work-in-progress preview. The contact sheet is **not** ready to go to the owner for approval of the kinds: most kinds cannot be told apart, and the balcony does not read as a balcony.

**First three fixes:** (1) the balcony, (2) the wing's roof, (3) the things that are not houses but are built as houses (`rollo`, `pozo_grande`, `empalizada`, `tinas`, `secadero`, `portales_*`, `mercado`, `obra_*`). Details in section 7.

## What was reviewed

- The contact sheet, ten pages: `logs/vista3d_shots/sheet/v3d_sheet1.png` to `v3d_sheet10.png`.
- The kit in the city: `logs/vista3d_shots/kit_qa/v3d_all.png`, `v3d_plaza.png`, `v3d_close.png`, `v3d_harbour.png`, `v3d_street.png` (turn 47).
- The same views before the kit: `logs/vista3d_shots/stage1_fixes/v3d_all.png` and `v3d_plaza.png` opened and compared; the other three before-pictures were not opened, the evening note describes them.
- The concept picture `logs/vista3d_shots/concept_stage0.jpg`, for buildings and light only.
- `studio/voxels.json` (`kit`, `kinds`) and `docs/view/VISTA_3D_PLAN.md` sections 9 and 12, as claims to test.

Stills only. I read the sheet at full size and in crops enlarged three to five times. Positions are pixel coordinates in each 1920x1080 picture. On the sheet every house is 60 to 150 px wide, so a door is 6 to 10 px. That is small for judging frames and brackets; where I say a feature fails to read, it fails at that size and enlarged.

## 1. Kind by kind on the sheet

### What reads

| Kind | Page, region | Reads as its name? |
|---|---|---|
| `casa_baja` | 7, (1300-1560, 420-610) | YES. A low white house, plain door. |
| `casona` | 7, (530-830, 250-490) | PARTLY. Long, coloured (blue, rose, beige), a dark band across the front. It is the largest ordinary house on the page. It reads as a great house by size and colour, not by its door: the "great" door cannot be told from a plain one. |
| `posada` | 10, (1230-1340, 355-475) | YES, the best piece on the sheet. Ochre, two rows of framed windows, a long balcony over the door. One only is shown. |
| `taller` | 10, (910-1240, 570-830) | PARTLY. Chimney, awning and side windows show. It reads as "a house with trade", not as a workshop. |
| `panaderia` | 9, (885-1150, 550-760) | PARTLY. Same as `taller`. Nothing says bread. |
| `bodega`, `bodega_grande` | 6, (530-650, 470-590) and (640-800, 570-710) | PARTLY. Beige, no windows, a larger framed door. Reads as a store-house once you know. |
| `granero` | 8, (1080-1380, 430-630) | PARTLY. As `bodega`: beige, windowless, a wide dark door. |
| `chamuscada_*` | 7, (395-565, 330-485), (555-800, 465-665), (1075-1355, 610-835) | PARTLY. Now plainly different from a sound house: grey walls, dark brown roof. See below for what still fails. |
| `chamuscada_bohio` | 1, (1315-1410, 425-510) | YES. A dark roof on a hut, beside sound huts. |

### What cannot be told apart

- **`casona` = `hacienda` = `meson`** (page 7 (530-830, 250-490); page 8 (530-825, 270-490) and (635-915, 500-745)). Same shape, same long balcony, same windows. `hacienda` is a country estate and stands here as a town house with a balcony. `meson` differs only by being white.
- **`casa_balcon` = a narrow `casona`** (page 7, (670-840, 205-345)). The house named for its balcony has the weakest balcony on the page: a short dark bar with a dark stripe through it.
- **`casa_alta` = `casa_esquina`** (page 7, (1065-1270, 285-440) and (865-1060, 325-475)). Nothing says "corner". Both are narrow ochre or white boxes with a dark cross on the front.
- **`casa_alta` is hardly tall.** Its walls are about a third higher than `casa_baja`'s on the same page. With its narrow plan it reads as a small house, not a tall one. `chamuscada_casa_alta` (395-565, 330-485) is no taller than `chamuscada_casa_baja` beside it and has a smaller plan.
- **`casa_tienda` = `confiteria`** (page 7, (1100-1335, 460-635) and (810-1065, 640-855)). The same low house with a slab in front. Only the slab's colour differs, and that goes by place, not by kind.
- **`botica` = `sastreria`** (page 6, (950-1065, 765-895); page 10, (1150-1420, 545-765)). The same taller house with a slab and a dark bar on it.
- **`taller` = `panaderia` = `ahumadero`** (page 10; page 9; page 6 (510-680, 285-430)). Chimney, awning, beige wall. No difference.
- **`taberna` = `escritorio` = `casa_baja`** (page 10, (655-880, 440-605); page 8, (1390-1480, 460-550); page 7). All three are low houses with one door. The arched frame is the only difference and it does not read (below). A tavern has no balcony here because the house is one storey, so the "long balcony" in its spec never shows.
- **The default house, sixteen kinds that look the same:** `cuartel`, `fundicion`, `destileria`, `matadero`, `mina`, `empalizada`, `mercado` (page 8); `molino`, `pesquera`, `obra_*` (page 9); `secadero`, `tinas`, `trapiche`, `saladero`, `portales_a`, `portales_b`, `rollo`, `pozo_grande` (page 10). See section 5.

### Which features fail to read

- **Doors: three of the four cannot be told apart.** "Plain", "arched" and "great" are all a dark upright rectangle. The arch is half a block and vanishes. The "great" door is one block wider and reads only on the windowless `granero` and `bodega`, where nothing competes with it. "Wide with an awning" reads, because of the awning, not the door: the door is hidden under the slab (page 9, (885-1150, 550-760)).
- **Door frames: read close, not on the sheet.** In `kit_qa/v3d_plaza.png` (1660-1790, 860-950) the pale frame is clear and good. On the sheet it is a one-pixel pale line.
- **Windows: read.** Framed dark squares, clear on `posada`, `taller`, `saladero` (page 10, (845-1110, 385-575)). Two things are wrong. On narrow houses the one window lands directly above the door (`casa_baja` page 7 (1320-1420, 470-560); `portales_*` page 10; `rollo`), which reads as a hatch over the door or a letter "i", not a window. On the sheet the `casa_baja` window has no visible frame while the scorched houses' windows do.
- **Balcony and brackets: FAIL. This is the kit's weakest part.** Details in section 2.
- **Awning: reads as a slab.** A flat coloured board sticking out of the wall at door-top height, with a dark gap under it (page 7, (1100-1335, 460-635); page 9, (885-1150, 550-760)). No posts, no slope. It reads as a table, a counter or a lean-to lid. In the green it reads as a billiard table. As "something for trade stands here" it works at a glance.
- **Wing: reads as a second, lower house stuck on**, not as part of one house. See section 2 for the collisions.
- **Chimney: reads close, as a small grey cube on the roof** (page 9, (935-945, 560-575) and two more; page 10, three on `taller`). It is one block and the same on every workshop. At the sheet's scale it is a speck; at city zoom it is gone.
- **Two-tone roof: reads close, weak on the sheet.** In `kit_qa/v3d_plaza.png` lower left (120-520, 760-1080) the alternate courses are plainly lighter and darker and it looks good. On the sheet the two tones are near each other and the steps' own shading does most of the work. The landmarks' roofs show it best (page 3).
- **Scorched houses:** the walls and roof colour read. The "fallen-in roof" does not. `chamuscada_casa_baja` and `chamuscada_bodega` (page 7, (555-800, 465-665) and (1075-1355, 610-835)) show a flat dark slab with a slightly lighter rim. That reads as a flat brown roof, or a tarred lid, not as a roof that fell in: no hole, no broken edge, no missing corner. `chamuscada_casa_alta` (395-565, 330-485) keeps a whole stepped roof, only brown. The window frames stay clean pale cream on a sooty wall, which no fire leaves.

## 2. Faults of construction

- **A1 FAIL, new: the short balcony reads as a cross.** `casa_alta`, `casa_esquina`, `casa_balcon` on page 7, and in the city `kit_qa/v3d_plaza.png` (1790-1900, 25-80) and (1800-1920, 930-1010), `v3d_harbour.png` (0-70, 225-310). The house door below and the balcony's door above line up into one dark upright stripe. The balcony slab crosses it. The result is a dark cross, or a "T", on the front of every two-storey house. The evening note listed "the dark T on every house" as carried over. The kit has not cured it; on ochre and blue walls it shows more.
- **FAIL: the long balcony reads as a beam with pegs.** `casona`, `hacienda`, `meson` (page 7 (530-830, 250-490); page 8). A dark plank runs across the front at about door-head height, with short dark stubs under it and dark slots over it. No railing can be seen: the rail colour is nearly the slab's. The brackets read as legs hanging down, or as a fence. The house door runs up into the plank. The floor of the balcony sits too low to say "upper storey".
- **FAIL: balcony on top of awning.** `sastreria` (page 10, (1150-1420, 545-765)) and `botica` (page 6, (950-1065, 765-895)). These two-storey shops get both. The dark balcony bar sits on, or just above, the awning slab. It reads as a bench on a table. One of the two must give way.
- **A1 FAIL: the wing's roof runs into the main roof.** `casa_esquina`, third house (page 7, (975-1060, 395-475)): a strip of lower roof pokes out at the front left corner, under and into the main roof; the wing itself can hardly be seen. `casa_baja`, third house (page 7, (1450-1560, 495-605)): two roofs at two heights merge into one stepped mass. `taberna`, first and second (page 10, (655-820, 440-560)): a second roof behind the first, offset, its courses cutting into the main roof's.
- **A1 FAIL on the sheet: houses of one kind stand into each other.** `casona` (page 7, (530-830, 250-490)): the blue house's lower wing runs into the rose house's roof. `hacienda` (page 8, (530-825, 270-490)): the three touch and the roofs overlap. `ahumadero` (page 6, (510-680, 285-430)): three houses piled so that I cannot count walls. I cannot tell whether this is the sheet standing them too close or the wing leaving its plot. Either way the sheet does not show these kinds cleanly.
- **A6 PASS.** Nothing floats and nothing sinks on any page. The awnings hang from the wall with no support, which is a reading problem, not a gap.
- **Doors and windows on their walls: PASS.** I found none off a wall, over an edge or cut by a corner.
- **Chimneys: PASS.** Each sits on the roof, clear of the edge.
- **OBSERVATION, page 6, `aserradero` (895-1005, 555-645):** a single flat red slab for a roof, no courses, no steps, unlike every other tiled house. It looks unfinished beside them.
- **OBSERVATION, landmarks' doors (pages 2 to 5):** each cathedral, church and palace now has a framed house door about a tenth of its wall height (page 3, every piece). The frame makes the door more visible and so makes the wrong scale more visible. Known: landmarks wait for step 2.3.

## 3. The city views

**Does the kit cure the sameness? At street and plaza distance, partly. At city zoom, no.**

- `kit_qa/v3d_plaza.png` against `stage1_fixes/v3d_plaza.png`: the houses round the plaza's edges were all white; now blue (680-750, 30-85), rose (1180-1380, 20-80) and (1830-1920, 640-730), ochre (750-850, 60-130), (1530-1640, 90-140) and (1670-1800, 870-960). Door frames and two-tone roofs show. This is a clear gain and the first time the view has the concept's house colours.
- `kit_qa/v3d_all.png` against `stage1_fixes/v3d_all.png`: at first look the same picture. Enlarged, a scatter of pale blue and rose flecks shows in the walled town (400-1150, 150-620). The roofs are nine tenths of what the camera sees from there and they are all one red, so the town is still one red-brown carpet. Wall colour cannot cure sameness at this zoom. Roof tone by house, plot size and height could.
- `v3d_street.png` and `v3d_close.png`: stalls fill both. The kit shows only as a pair of framed windows (770-820, 270-300) and one framed door (1045-1110, 285-385) in the street view. Both read well at that size. These two views cannot judge the kit. A street view down a row of houses is missing.
- `v3d_harbour.png`: one house (0-150, 60-320), white with the cross-shaped balcony. No other change.

**Is the colour mix believable?**

- **The share of colour is about right near the plaza**: most houses still white or cream, one in four or five coloured.
- **Wrong in places: colour does not follow wealth.** In `v3d_all.png` the second island (850-1560, 400-950) has blue, rose and ochre flecks as often as the walled town. That island is the poorer quarter. The palette goes by kind of house and a hash of place, so a `casa_alta` in a poor street is as likely blue as one on the plaza. A viewer cannot read rich from poor by colour.
- **Wrong at the plaza: the colour stands behind it, not on it.** The plaza's own fronts are four olive-grey landmark boxes (`v3d_plaza.png` (160-700, 0-390), (945-1340, 0-330), (1335-1800, 170-550), (20-320, 155-420)). The coloured houses peep over their roofs. In the concept the coloured great houses stand on the square.
- **The pale blue is the strongest colour and the least sure for 1600** (section 6).
- **`trade` and `work` palettes cannot be seen as palettes.** Cream, beige and grey-beige differ by a few levels. In the city they all read as "off-white".

**Anything worse than before the kit?**

- The cross on two-storey fronts is more visible on coloured walls (above).
- More fused roofs: wings add a second roof on a share of houses in rows that already ran together (`v3d_plaza.png` (1340-1540, 150-260), (1400-1820, 380-560)).
- Framed doors on the landmark boxes draw the eye to a house door on a cathedral.
- The window above the door on white town houses (`v3d_plaza.png` (1810-1850, 95-170)).

**Earlier open items**

| Item | Status | Evidence |
|---|---|---|
| A1 | STILL OPEN, a little worse | `kit_qa/v3d_plaza.png` lower left (120-520, 760-1080) and lower right (1500-1920, 760-1080): the same fused roofs. Upper left: the low ochre building still runs into the big box (705-890, 90-280). New cases from wings, above. |
| B3 | STILL OPEN | `v3d_plaza.png` (835-1050, 490-620); `v3d_close.png` (620-1260, 400-800): the dark brown rectangle in the cream plaza, unchanged. |
| C1 | STILL OPEN | `v3d_harbour.png`: the same offset stone slabs (470-735, 430-600), (630-715, 640-720), (555-845, 710-940), (740-1070, 860-1080), (70-385, 745-1040). `v3d_all.png` (655-685, 665-690): the detached sand square. |
| D2 | PARTLY | As before. Fountain stands; sixteen or so stalls fill the centre. |
| D3 | STILL OPEN | `v3d_plaza.png` (885-1015, 365-470); `v3d_close.png` canopy (745-1125, 55-320) over the basin: tree and fountain not clear of each other. |
| E4 | STILL OPEN | `v3d_harbour.png` left edge y≈912 "enca"; `v3d_close.png` right edge y≈657 "El Go"; `v3d_street.png` right edge y≈397 one letter. |
| People at city zoom | STILL OPEN | `v3d_all.png`: specks on the grass square (1180-1420, 650-820) only. |

The kit was not meant to answer these (plan step 2.4, not started). None is fixed by accident.

## 4. Against the concept picture (buildings and light only)

**Matches now**
- Wall colours beyond white on some houses: ochre, pale blue, rose, beige. Present for the first time.
- Roof courses in two tones. Reads at plaza distance.
- A pale frame round doors and windows. The concept's larger houses have it.

**Still missing**
- **The balcony.** The concept's balconies are boxes: a floor on brackets, a railing of posts with gaps, dark window or door openings behind, set clearly at the upper floor (concept, the beige, blue and rose houses, centre and centre right). The kit's is a flat bar. This was the first thing the earlier QA listed and it is not yet met.
- **Two-storey great houses that are clearly bigger.** The concept's coloured houses are three to four times the plan of a white house and plainly taller. The kit's `casona` is one and a half times a `casa_baja`.
- **Tall dark doors.** The concept's great doors are about half the wall's height on the big houses. The kit's "great" door cannot be told from a plain one.
- **The eave.** The concept's roofs overhang the wall with a visible shadow line under them. The kit's overhang is there but thin; no shadow line shows under it on the sheet.
- **Roof tone from house to house.** The concept's roofs vary between orange and deep red from one house to the next. The kit varies within a roof only.
- **Colour where the concept puts it:** on the large houses fronting the square. In the view those fronts are grey landmark boxes.
- **Light.** Unchanged by the kit and still the largest gap: the concept's shadows are long, crisp and warm; the view's are short, blurred and blue-teal (`v3d_plaza.png` (430-700, 240-330), (0-60, 560-700)).

**Contradicts**
- The concept has no awnings, no chimneys and no wings. The kit adds all three. They are not wrong for that, but they are outside what the owner approved and they are the three weakest-reading parts.
- The concept's ordinary white houses carry a dark wooden lintel-and-door mark, small and low. The kit's cross-shaped balcony mark is larger and stranger.
- The concept's poor houses are not shown (not approved), so the scorched houses and huts have no target at all.

## 5. Still a bare box or a generic stand-in

**Landmarks (pages 2 to 5): a stone box with a tiled roof and one house door.**
`catedral`, `catedral_obra`, `catedral_en_obra`, `catedral_herida`, `catedral_reparo`, `catedral_mayor`, `catedral_sin_torre`, `catedral_torre` (no tower on any; the eight differ only in size; "obra", "herida", "sin torre" and "torre" look alike); `iglesia_compania`, `iglesia_jesuitas`, `iglesia_san_francisco`, `iglesia_santo_domingo`, `iglesia_trinidad`; `convento`, `convento_huerta` (no garden); `hospital`, `hospital_lazaro`; `palacio`, `palacio_gobernador`, `palacio_inquisicion`; `cabildo`, `cabildo_mayor`; `casa_gobierno`; `casa_moneda`; `aduana`, `aduana_real`.

**Defences (pages 1 and 2): flat stone boxes, no parapet, no slope, no gate opening.**
`muralla`, `muralla_alta`, `baluarte`, `baluarte_alto`, `castillo`, `bateria`, `garita`, `torreon`, `puerta`, `puerta_alta` (no opening), `boca_puente_obra`; `trinchera_pipas` (page 6, a grey bar); `empalizada` (page 8, built as a house); `cuartel` (page 8, a house); `canon` (page 7, a brown cube).

**Harbour (pages 5 and 6): brown boxes.**
`muelle`, `muelle_grande`, `tinglado`, `astillero` (boxes with a flat lid); `grua`, `cabria` (upright blocks, no arm); `ancla`, `barriles`, `cajas`, `fardos`, `sacos` (cubes). Ships: `galeon`, `galeon_anclado`, `patache`, `balandra`, `barco_pirata`, `barca_pesca`, `bote`, `canoa` are one shape at different sizes, a plank with one mast and one sail; a galleon cannot be told from a sloop except by length, and `galeon` is smaller than `tinglado`. `galera_quemada` is a grey slab.

**Props (pages 1, 5, 6, 7, 8, 10).**
`cruz`, `pozo`, `carreta`, `cerca`, `horca_heno`, `materiales_obra`, `sacos`: plain cubes. `arbusto`: a green cube. `ceiba`: a green slab on a stub. `palma`: a square green lid on a pole. `puesto_*` (five): a box with a thatch cap, closed on all sides. `piedras_obra`, `andamio`, `escombros`, `solar`, `boqueron_ruina`, and every `ruina_*` (nine): one grey slab with a cube on it, all the same.
Done and reading: `fuente`, `fuente_mayor`, `farol`.

**Built as an ordinary house but not a house (pages 8 to 10).**
- `rollo` (page 10, (625-730, 215-335)): the pillory stands as three small tower-houses with tiled roofs, a door and a window. A stone post is meant.
- `pozo_grande` (page 10, (1500-1650, 490-650)): the great well is a two-storey house with five windows.
- `tinas`, `secadero` (page 10), `horca_heno`, `mina`, `empalizada` (page 8): vats, a drying rack, a hay fork, a mine and a palisade as houses or cubes.
- `portales_a`, `portales_b` (page 10, (730-1185, 160-440)): arcades as long closed houses with a door on the short end. No arcade.
- `mercado` (page 8, (320-615, 330-565)): three long houses. No market.
- `obra_*` (page 9, all six): buildings under construction stand as finished, roofed, lived-in houses. Section 12 of the plan says "ruins and works stand roofless". On this sheet they do not. `obra_bohio` (page 1) is a finished hut too.
- Works with no mark of their trade: `fundicion`, `destileria`, `matadero`, `saladero`, `trapiche`, `molino`, `pesquera`, `aserradero`. A foundry and a distillery have no chimney though a bakery has one.

## 6. Period and style

- **OBSERVATION, colour.** Lime white and earth ochres are safe for 1600. Pale blue and rose walls are the picture of Cartagena that later centuries and modern repainting made. For a town a generation old and fourteen years after the fire, they are doubtful, the blue most of all. The owner approved a concept that has them, so this is his call; I flag it so the choice is made knowingly. Kept to a few great houses it would pass; spread through the poor quarter it does not.
- **OBSERVATION, chimneys.** A stack on a bakery or smokehouse is fair. House chimneys are not a feature of this coast. The kit keeps them to workshops, which is right. A foundry without one is the odd case.
- **OBSERVATION, tile everywhere.** Every ordinary house on the sheet has a clay-tile roof. Around 1600 much of the town was still board and thatch. The map does place huts, so this may be the map's matter, not the kit's. CANNOT TELL from the sheet.
- **Balconies, awnings, framed openings:** in period.
- **F3 PASS.** Nothing modern on any page.
- **Lifted from an existing game:** nothing I can name. The look is generic block-building; no shape, palette or figure copies a known game's. The house with a stepped tile roof is the concept's own.
- **Style rule (boxes only, nothing finer than a block pretending to be detail):** the brackets and the balcony's upper door are below a block at sheet scale and read as noise, which is the rule's point. The arch of the "arched" door is the same case.

## 7. Verdict

```
A1 FAIL   the cross-shaped short balcony; balcony on awning; wing roofs into main roofs;
          kinds standing into each other on the sheet; the earlier fused roofs in the city
A2 PASS   A3 PASS   A4 PASS   A6 PASS
A5 FAIL   aserradero's flat one-slab roof; landmarks and defences are a different family (KNOWN)
B3 FAIL (carried)   C1 FAIL (carried)   D2 PARTLY (carried)   D3 FAIL (carried)
D1 CANNOT TELL (plain boxes: KNOWN)
E4 FAIL (carried)   F2 FAIL (KNOWN: flat boxes)   F3 PASS
G1 PASS on the sheet's top bar ("hoja de contacto N de 10 · N piezas"); labels are sprite ids, which is the sheet's purpose
VERDICT: SHIP WITH FIXES — A1 (balcony, awning-with-balcony, wing), A5, and the stand-ins of section 5
```

**Scope.** The kit stays as the base. Wall palettes, door frames, framed windows and two-tone roofs are a real gain at plaza distance and cost nothing I can find. The view remains a labelled preview. The sheet should not go to the owner for approval of kinds until the first three fixes are in, because he would be asked to approve names he cannot see.

**The three fixes I would put first**

1. **The balcony.** Make it a box, not a bar: floor clearly at the upper storey, a railing that can be seen against the floor, the upper opening not in line with the house door, brackets a full block or none. Never on the same wall as an awning. It is the concept's signature and the kit's worst-reading part, and it is on every two-storey house in the city.
2. **The wing.** Its roof must stop below the main eave and inside the plot, or the wing should go. Today it adds fused roofs to a view whose oldest open fault is fused roofs. On the sheet, stand the three of a kind far enough apart to be seen.
3. **Not-houses built as houses.** `rollo`, `pozo_grande`, `empalizada`, `tinas`, `secadero`, `portales_*`, `mercado`, and every `obra_*` should fall to a plain marked box until they have specs, not to a furnished house. A pillory with a front door is worse than a bare post.

After those: tie colour to the size or standing of the house and its quarter; give `casona` a plan and a door that say "great house"; one mark per trade so `panaderia`, `taller`, `taberna`, `botica` differ; a scorched roof with a visible hole; roof tone from house to house for the city zoom.

**What I could not judge**

- The colours as colours: placeholders, and the owner's alone to approve.
- Whether houses collide on the sheet because of the sheet's spacing or the wing's reach.
- The back and far side of every piece: the sheet has one camera. Balconies and doors are put on the face the camera sees; I cannot say what the other faces carry.
- The kit down a street of houses: the street and close views show stalls.
- Which kinds stand in the poor quarter, and so whether its colour comes from `grand` houses placed there or from the palette.
- The standard 80 by 48 map; the 1586 layer in the city (no scorched house appears in any city view); motion; the owner's browser, where shadows are firmer than in these software pictures.
- Door arches, brackets and rails at true size: below 3 px on the sheet.
