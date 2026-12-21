# Studio QA, re-check: Vista 3D landmarks, defences, ruins, works and harbour after the fixes

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make these shapes or the fixes. Branch `vista-3d-qa-landmarks` at `7b83a4c`. This re-checks the fix list of `2026-12-16_studio-qa_vista3d-landmarks.md` (section 7) against what is rendered now, after commit `1e1b6de`. The builder's own account (`docs/shots/vista3d/2026-12-16/README.md`, "The fixes for the studio QA's note") was read as claims to test. Filed as returned; nothing here has been fixed. Approval of art and of colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope as before: the shapes stay on the branch as the base and the view stays a labelled work-in-progress preview. The fix list was worked honestly and most of it landed: of 34 items, 26 are fixed, 4 partly, 4 not fixed, none worse. The builder's list of what was not done is accurate and I found little it leaves out. What remains is the bastion's point, the castle at city zoom, three ruins that are still stumps, and the two city matters nobody touched. Two things are new: the great cathedral's tower moved to the side its sprite does not have it, and the plain church door is half eaten by the wall's base course.

**First three fixes:** (1) `catedral_mayor`'s tower back to the right of the front, as its sprite has it; (2) the foot of the plain door on `catedral` and `iglesia_trinidad`; (3) the bastion's point and the castle's mound, which are the two defence items still open.

## What was reviewed

- The contact sheet rendered fresh from the running server, 31 pages (`python tools/voxel/voxel.py sheet`), and the five city views rendered fresh (`python tools/qa/shots3d.py ... plaza harbour all close street`), turn 48. All in a scratch folder outside the repository; not committed.
- Each piece on the fix list cut from its page and enlarged 3 to 12 times, set against its sprite opened from `static/buildings.json` → `image`.
- The fresh renders against the committed pictures: sheet pages 1, 5, 6, 9, 14, 16 and the plaza, harbour and whole-city views are the same pictures as `18_qa_fixes_sheet_p*.jpg` and `19_qa_fixes_city_*.jpg`, but for one walking person and a few pixels. The committed pictures can be trusted.
- `python tools/voxel/voxel.py check`: passed. `node --check static/vista3d/main.js`: passed. `tests/test_voxel_kit.py` and `tests/test_structure.py` in the Docker image: 7 passed.
- The code only where a picture could not settle a question: `buildBastion` and `buildGate` in `static/vista3d/main.js`.

Stills only, one camera. Page numbers are today's 31-page sheet. "Reads" means: a viewer who has not seen the label would name it.

## 1. The first note's fix list, item by item

| # | Item of the first note | Judgement | Evidence |
|---|---|---|---|
| 1 | The flag: a red saltire | FIXED | `castillo` (p5), `casa_gobierno` (p16), `palacio_gobernador` (p17), and in `v3d_plaza.png` (1185-1225, 70-115) and `v3d_street.png` top centre. Enlarged eight times it is a stepped red X on white. At sheet and city size it reads as red and white checks, not as a cross; that is the block size, and it no longer reads as St George's. |
| 2a | Labels of `bohio` and `ruina_tahona` on the page | FIXED | `ruina_tahona` p4, `bohio` p26, both labelled. No label falls off any of the 31 pages. |
| 2b | Room for the cathedrals | FIXED | Each of the seven large ones has a page to itself (p7 to p13); `castillo` and `casa_gobierno` too. None covers another. |
| 2c | Small things stood larger | PARTLY | The pages are no longer crowded, but the eye does not come near. On pages 1 to 4, 6, 18 and 24 to 26 the pieces fill the upper middle third and the rest is empty board. `canon` is about 45 px, `ancla` 50 px, `barriles` and `cajas` 50 px (p26). Twice the old size, as the builder says, and still too small to judge without enlarging. |
| 3a | Height: bastions | FIXED | `baluarte_alto` and `baluarte` (p6) stand about half as high as they are wide, where they were a third. In `v3d_all.png` the bastions now read as squat towers, not paving. |
| 3b | Height: the castle | PARTLY | p5. The curtain is higher and the corner blocks higher still; it reads as a fort on its own page. It is still far wider than tall next to the sprite. |
| 3c | The point on `castillo`, `baluarte`, `baluarte_alto` | NOT FIXED | p6. The code builds three squares stepped toward the near corner. What shows is a square with a notch at each side corner; the near corner, where the sentry box stands, is a plain right angle. No viewer would call it pointed. The castle's four corners are plain squares (p5). The builder says "reads as steps, not a leaning prow"; it reads as neither. |
| 3d | A real mound under the castle, so it reads at city zoom | NOT FIXED | p5: the "stepped mound" is an ochre rim one block high with two thin steps at two sides. `v3d_all.png` (1810-1900, 425-490): the castle is still a pale flat square on a pale patch, the colour of its ground. |
| 3e | Sentry box in stone under a stone cap | FIXED | `garita` (p25), and on `castillo` and `baluarte_alto`: a stone box, two slits, a stone cap with a finial. Square, not round, which is the block style. |
| 3f | Gates: a round-headed opening, towers of one height | FIXED | `puerta_alta` and `puerta` (p6), `v3d_harbour.png` (545-785, 175-420): a stone frame, an opening that narrows to its head in steps, two brown door leaves. The towers are one height in the code; the difference in the picture is the camera. The bell gable between them is a stub with one slit, much smaller than the sprite's. |
| 3g | The red fleck | FIXED | Gone from both gates. |
| 4a | `iglesia_san_francisco` its church and bell-gable front | FIXED | p14: a white church with a three-opening bell gable and a cross, its cloister beside it. No longer a second `convento`. The cloister's outer arcade, which the sprite has, is a plain wall. |
| 4b | `iglesia_compania` its house, or `iglesia_jesuitas` its buttress roofs | FIXED, both | p14: `iglesia_compania` has a pediment with a cross between the towers and a white two-storey house against its side. p15: `iglesia_jesuitas` has the pediment, pointed tile caps and three small tiled roofs along the side. The two can be told apart. |
| 4c | `escombros` a heap | FIXED | p25: a heap in grey steps with charred beams across it and tiles at its foot. It is lower and more regular than the sprite's (it reads a little as a stepped plinth), but it is a heap. `solar` is now a staked and roped plot; the two part cleanly. |
| 4d | `piedras_obra` stone only | FIXED | p25: cut stone on a sledge. `materiales_obra`: timber, a hooped barrel, tiles, stone. The two part cleanly. |
| 4e | `aduana` arches half the wall high | FIXED | p18: a high arcade along the long side. `casa_moneda` beside it has a studded door and barred windows on its long side. The two part. `casa_moneda` still shows two rows of windows on its end wall, where the sprite is one tall floor. |
| 4f | `tinglado` a hip roof and goods that show | FIXED | p2: a stepped hip roof on brown posts with crates and a barrel under it; also `v3d_harbour.png` (465-745, 445-650). `mercado` (p1) is a gable on white pillars with goods; `portales_a` (p1) and `portales_b` (p2) are rows of three houses in their own colours. The four are four pieces now. The arcade under the `portales` rows is pale and low and hard to see. |
| 5a | `catedral`'s tower to twice the nave | FIXED | p14: a merlon tower well above the ridge, a cross on it. No lower aisle (the builder says so). The black bar over the door is gone; see section 2 for what is there instead. |
| 5b | `catedral_en_obra`'s walls to mixed heights | FIXED | p9: walls from knee height to full height, tall columns in rows, a merlon tower stub, a scaffold. It reads as a great church going up, not a yard of headstones. The columns are thin white posts. |
| 5c | `catedral_obra` through the cathedral's builder | FIXED, with departures | p7: a cathedral with a tower stump, a carved portal, a window over it, a scaffold with decks along the side, the roof in frame. Departures: it is ochre plaster where the sprite is bare stone; the window is square; no pediment; and the rafters lie on what reads as a solid ochre deck, so one cannot see into the nave (enlarged: p7 (1000-1300, 330-560)). |
| 5d | `catedral_herida`'s breach to the side | FIXED | p11: the front, its portal and the roof over it stand; the side wall and the roof behind are torn open; a little rubble lies outside. The olive wall is gone. One column inside where the sprite has an arcade and fallen drums; the rubble is four small stones. |
| 5e | `catedral_reparo`'s crane | PARTLY | p10: the plaster panel round the portal is there, which the first note also asked for. No treadwheel crane and no stacked stone (the builder says so); the scaffold still runs along the long side, not at the front corner. |
| 6a | Wall colour from the building | FIXED | p3, p4, p25: white for `ruina_iglesia` and `ruina_casa_alta`, ochre for `ruina_casa_baja` and `ruina_bodega`, cream for `ruina_portales`, grey stone for the mills. p2, p24: the works likewise. |
| 6b | Rafters on works | FIXED | p2, p24: every `obra_*` has walls to height, a frame of beams over it, a scaffold, stone and tiles by. The frame is flat, a grid, where every sprite's is pitched. `obra_bohio` is a pole frame half thatched; `obra_madera` a pole frame; `obra_casa_alta` has part of its roof tiled, as the sprite. |
| 6c | `ruina_iglesia` its standing front | FIXED | p3: the white front stands whole with a bell gable, a cross and a door; the nave is open behind. |
| 6d | `boqueron_ruina` a damaged tower | FIXED | p3: a squat merlon tower on a brick-coloured foot with a gun on top. The soot is tall black bars on the walls, which read as much as window slits as soot; I could not see the breach from this camera. |
| 6e | `galera_quemada` a hull | FIXED | p3: a long dark hull in blocks on a strip of sand, a rail, a mast stump, a row of oars along one side. It reads as a burnt boat. |
| 6f | `ruina_trapiche`, `ruina_molino`, `ruina_tahona` their machine | FIXED | p3: charred posts and beams over three rollers, a copper-coloured pan. p4: `ruina_molino` has a wheel against its wall and a beam; `ruina_tahona` a pale millstone and its beam. |
| 7a | The crane's wheel | FIXED | p25, and `v3d_harbour.png` (630-740, 660-780): a timber frame, a wheel with spokes on it, a stepped jib, a rope and a load. The wheel is nearly square. The thatch-coloured cap is gone. |
| 7b | Barrels that are not cubes | FIXED | p26: two hooped casks on end and one on its side; `v3d_harbour.png` (245-310, 665-725). They part from `cajas`. |
| 7c | The anchor's arms | FIXED | p26: shank, wooden stock, two arms with flukes, a coil of rope. |
| 7d | Planks on the hull | PARTLY | p18: keel, ribs, a dark raking post at one end, something low along the sides. At any size it is still a rack of posts; the sprite's sign is the curve of the ribs, and nothing curves. Still about 90 px wide. |
| 8a | The arcade's roof clear of the cathedral's tower | NOT FIXED | `v3d_plaza.png` (640-890, 130-260). The tower now stands at the other end of the front, so the roof no longer meets the tower. It now ends against the cathedral's side wall at the corner pier (enlarged: the row's first house is cut off by the grey pier). Same fault, new neighbour. The builder lists it as untouched. |
| 8b | The battery's square of sand | NOT FIXED | `v3d_all.png` (650-695, 660-695): unchanged. Listed as untouched. |

Counts: FIXED 26, PARTLY 4 (2c, 3b, 5e, 7d), NOT FIXED 4 (3c, 3d, 8a, 8b), MADE WORSE 0.

The cabria, which the first note marked PARTLY without putting it on the list, is better: three legs that part, a load on a rope (p26).

## 2. New faults

- **`catedral_mayor`'s tower is on the wrong side of the front.** p8. The fix "the tower stands to the left of the front as the eye sees" was applied to every cathedral. That is right for `catedral_torre`, `catedral_sin_torre`, `catedral_herida`, `catedral_reparo`, `catedral` and `catedral_obra`, whose sprites have the tower on the left. The sprite of `catedral_mayor` has it on the right of the front. Before the fix the 3D tower stood at the far end of the front, by the first note's own description; now it stands on the left, forward of the near aisle, and from the sheet's camera it is the first thing seen and covers that aisle's end. The three doors still show. The first note worded this badly ("where the sprite sets it beside the near aisle"); looking at the sprite again, the tower is at the right end of the front. That mistake was the first note's, and the fix followed it.
- **The plain church door is eaten at its foot.** `catedral` (p14 (835-885, 310-370)) and `iglesia_trinidad` (p14 (1425-1480, 555-615)), enlarged twelve times. The black bar is gone and a thin wooden lintel is there, as asked. But the lower half of `catedral`'s door shows the wall's grey through brown speckles, and the foot of `iglesia_trinidad`'s door is speckled with the ochre of the base course. Two surfaces in one place. I cannot say whether this was there under the black bar before.
- **`catedral_obra`'s roof reads as a deck.** See 5c. The same may be true of `catedral_reparo` (p10), where a grey-blue surface shows between the rafters; I could not settle it from one camera.
- **Works are split in two.** `obra_iglesia`, `obra_portales` (p2) and `obra_casa_alta` (p24): a full-height slot cuts each into two blocks standing side by side, with the beams bridging the slot. It reads as two narrow buildings, not as one building with an open doorway.
- **`obra_iglesia`'s bell gable** (p2) is a short pillar with one slit at the side of the long wall. The sprite's is a wide gable with two bells over the front door. It does not read as a church going up.
- **`ruina_casa_alta`** (p25) is a cluster of thin white pillars of very different heights; it reads as standing stones. **`ruina_portales`** (p4) is the same in cream, and no arch can be read in it. **`ruina_casa_baja` and `ruina_bodega`** (p3) are still one piece: ochre stumps, no arch showing on the second. The builder admits the first and the last. These three were "all one grey ruin" before, so this is a gain that stops short, not a loss.
- **`boca_puente_obra`** (p6) has lost its merlons, as asked, but its top is now two flat slabs. It reads as a flat-roofed block between two scaffolds, not as an unfinished wall. No crane on it.
- **Labels still lie on pieces** on some pages: "piedras_obra" on `torreon`'s head (p25), "casa_balcon" among the houses (p29), "pesquera" on a roof (p31), "chamuscada_casa_alta" on a house (p30).
- **`ceiba`** (p29) is a flat green slab on the ground with no trunk, larger than a house. Not today's work and not on the first list; it stands out on its page.

## 3. Anything broken that was right before

Looked at again, each against its sprite: `catedral_torre`, `catedral_sin_torre`, `iglesia_santo_domingo`, `iglesia_trinidad`, `convento`, `convento_huerta`, `hospital`, `hospital_lazaro`, `casa_gobierno`, `cabildo_mayor`, `cabildo`, `palacio`, `palacio_gobernador`, `aduana_real`, `palacio_inquisicion`, `torreon`, `bateria`, `muralla`, `muralla_alta`, `muelle`, `muelle_grande`, `andamio`, `carreta`, `cajas`, `canon`.

- **Broken: `catedral_mayor`** (section 2). It was on the "ready" list with one question; it now has a second.
- **Touched: `iglesia_trinidad`**, by the door fault (section 2). Otherwise as it was.
- **Changed and still right:** `catedral_sin_torre` in the city. The stump now stands to the left of the front, on the plaza's corner, as the sprite has it (`v3d_plaza.png` (335-520, 120-380)). D1 still passes: the cathedral and `casa_gobierno` face the square and are the largest things on it.
- **Unchanged, as far as I can see:** all the others. The striped floors on `baluarte_alto` and in the castle's yard are gone, which is a gain. The departures the first note recorded on these pieces stand: `catedral_torre` one stage of bells, `catedral_mayor` cool grey with a stepped cap, `convento` one floor, `muralla_alta`'s walk a thin brown line, `canon` without wheels, `iglesia_trinidad`'s tower at the front right, `iglesia_santo_domingo`'s round window a grey square.
- **A6 PASS, A4 PASS.** Nothing floats, sinks or pokes through on any of the 31 pages.

## 4. The city views

- **D1 PASS.** As above.
- **A1 FAIL (carried).** Item 8a.
- **A3 / B5 / C1 FAIL (carried).** Item 8b.
- **The castle at city zoom:** item 3d.
- **Gain:** the bastions read as towers at city zoom; the gate at the harbour reads as a gate with doors (`v3d_harbour.png`); the crane, the shed with its goods and the barrels read on the quay.
- **Carried, unchanged, and listed by the builder as untouched:** no wall between the bastions; the gate at the harbour free on open ground; B3 (the dark rectangle in the plaza); D2 and D3 (thatched boxes filling the square, tree against the fountain); E4 (`v3d_harbour.png` left edge y≈912 "enca"; `v3d_close.png` right edge y≈657 "El Go"); plain brown cubes at `v3d_plaza.png` (905-970, 880-950) and (1210-1260, 540-580) and `v3d_harbour.png` (365-435, 700-765); `palacio_inquisicion` end-on to the square.

## 5. The builder's account

The "Done" list is true as far as I tested it, with these overstatements:

- "comes to a point toward the eye in three steps": no point shows (3c).
- "the castle stands on a stepped mound": an ochre rim (3d).
- "`obra_iglesia` a bell gable": a pillar with a slit.
- "arches on `ruina_bodega` and `ruina_portales`": neither can be read. The "Not done" list owns the first, not the second.
- "the eye goes as near as the page's pieces allow": half of most boards is empty (2c).
- "`casa_moneda` is one tall floor": two rows of windows still show on its end wall.

The "Not done, or done weakly" list is accurate and complete but for: the bastions' point on the castle; `ruina_portales`; `obra_iglesia`; the door's foot; `catedral_mayor`'s tower.

## 6. Verdict

```
A1 FAIL   v3d_plaza.png (640-890, 130-260): the arcade's row against the cathedral's side (carried, moved)
A2 PASS   A4 PASS   A6 PASS
A3 FAIL   the battery on its own square of sand (carried)
A5 PASS for the sentry boxes (was FAIL); catedral_mayor's grey stands, the owner's to rule on
B3 FAIL (carried)   D2 PARTLY (carried)   D3 FAIL (carried)   E4 FAIL (carried)
C1 CANNOT TELL   no wall between bastions in any city view
C2 PASS   C3 PASS   D1 PASS
F2 FAIL (KNOWN: plain cubes for fardos, sacos, horca_heno and on the plaza)
F3 PASS (was FAIL: the flag)
G1 PASS
VERDICT: SHIP WITH FIXES — catedral_mayor's tower, the plain door's foot, the bastion's point, the castle's mound
```

**Fixes, in the order I would take them**

1. `catedral_mayor`'s tower to the right of the front, as its sprite.
2. The foot of the plain door on `catedral` and `iglesia_trinidad`.
3. The bastion's point, on `baluarte`, `baluarte_alto` and the castle's corners; a mound under the castle that shows from the whole-city camera.
4. `ruina_casa_alta`, `ruina_portales`, `ruina_bodega`: walls with holes in them, not pillars; one arch each on the last two.
5. Works as one building; `obra_iglesia`'s gable over its front; `catedral_obra`'s roof open to the nave.
6. `catedral_reparo`'s crane and stone; `boca_puente_obra`'s wall head; `astillero`'s hull.
7. The sheet's eye nearer the pieces; the four labels that lie on pieces.
8. The city: the row against the cathedral; the battery's sand; the rest of the carried list.

**Moved to "ready for the owner to look at" by these fixes**

`iglesia_san_francisco`, `iglesia_compania`, `iglesia_jesuitas`, `catedral`, `catedral_en_obra`, `catedral_herida`, `aduana`, `tinglado`, `garita`, `puerta`, `puerta_alta`, `baluarte` and `baluarte_alto` (with the point put to him as a question), `ruina_iglesia`, `boqueron_ruina`, `galera_quemada`, `ruina_trapiche`, `ruina_molino`, `ruina_tahona`, `obra_bohio`, `obra_madera`, `obra_casa_baja`, `obra_bodega`, `escombros`, `solar`, `materiales_obra`, `piedras_obra`, `grua`, `cabria`, `barriles`, `ancla`, and `casa_gobierno`, `palacio_gobernador` now the flag is right.

**Ready, each with one departure he should rule on:** `catedral_obra` (plaster for stone, the roof), `catedral_reparo` (no crane), `casa_moneda` (two rows of windows on the end), `castillo` (square corners, no mound).

**Not ready:** `catedral_mayor` (the tower); `ruina_casa_alta`, `ruina_portales`, `ruina_bodega`, `ruina_casa_baja` (the last two as a pair); `obra_iglesia`, `obra_portales`, `obra_casa_alta` (the split); `boca_puente_obra`; `astillero`; `trinchera_pipas` (untouched; the casks now read as casks, the stakes stand upright and no earth shows).

## What I did not check

- The far side of any piece: one camera. So: `boqueron_ruina`'s breach, the back of every cathedral, whether `catedral_reparo`'s roof is open.
- Whether a gate's way goes through. The doors are shut in the picture; the code paints the opening on both faces.
- Pages 19 to 23 and 27 to 31 (houses, huts, stalls, ships, trees) beyond a look at page size for anything broken. `ceiba` and the labels are what I saw there.
- `fuente`, `fuente_mayor`, `farol`, `rollo`, `pozo`, `pozo_grande`, `cruz`, `cerca`, `tinas`, `secadero`, `empalizada` against their sprites.
- Heights by measure. "Half as high as wide" and the like are by eye on one camera.
- The builders' code line by line. I read two builders to settle two questions.
- The frame time. The builder's reading (9.3 ms, one reading) was not repeated.
- Ruins and works in the city: none stands in the five views, so none was judged at city size. The 1586 layer was not opened.
- In the city: every cathedral but `catedral_sin_torre`; the churches, convents and hospitals up close; `aduana`, `casa_moneda`, `astillero`, `cabria`, `canon`, `ancla`, `trinchera_pipas`, `garita`, `torreon`, `muralla*`. Not found in the five views, or only as specks.
- The standard 80 by 48 map. Motion. The owner's browser.
- The colours as colours: placeholders, and the owner's alone.
