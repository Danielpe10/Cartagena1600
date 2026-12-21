# Studio QA: Vista 3D step 2.4, the city faults the kit can answer

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: commit `69deb84` (branch `vista-3d-city-faults`, pull request #89), reviewed from an export of that commit served on the real map twice: the 1586 layer and the 1600 layer. The builder's account (`docs/shots/vista3d/2026-12-16/README.md`, "Step 2.4", and the 2.4 row of `docs/view/VISTA_3D_PLAN.md`) was read as claims to test. Filed as returned; nothing here has been fixed. Approval of looks and of colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope as before: a labelled work-in-progress preview. Three of the four faults are answered on both layers: the dark rectangle is gone (B3 as written), the stalls read as market stalls (D2), and the tree stands clear of the fountain (D3). A1 is partly answered: houses can now be told apart across the city and the arcade row no longer runs into the cathedral's corner, but houses still stand hard against the cathedral's long sides and roofs at right angles still meet at some corners. The step brought one new fault of its own: the ground rule that cured the plaza now bites pale (and in a few places green) notches out of the blocks round every tree and bush, on both layers. One committed picture does not show the commit.

**First three fixes:** (1) the ground rule limited so that a tree or bush inside a block does not repaint the block; (2) the houses against the cathedral's long sides; (3) `22_step24_street_after.jpg` replaced or relabelled.

## What was reviewed

- The five city views rendered fresh from each layer with the export's `tools/qa/shots3d.py` (turn 1, paused, software rendering, 1920x1080): `v3d_plaza`, `v3d_close`, `v3d_street`, `v3d_harbour`, `v3d_all`. Called "1586" and "1600" below.
- The whole-city view of each layer rendered again at 3840x2160 through the same page (`shot=all`), so streets across the city could be read; called "all, large" below. Its pixel regions are in that size.
- The contact sheet rendered fresh with the export's `tools/voxel/voxel.py sheet`, 31 pages. Pages 27, 28, 30 and 31 carry the new pieces; each was cut and enlarged 4 to 8 times and set against its sprite opened from the export's `static/buildings.json` → `image`.
- Before and after, side by side at the same camera: the fresh views against `22_step24_plaza_before.jpg` and `21_city_1586_*.jpg` (1586) and against `19_qa_fixes_city_*.jpg` (1600).
- The map each server serves (`/api/spectate/map`), to read the plots of the fountain, the tree and the stalls.
- `python tools/voxel/voxel.py check` in the export: passed (its usual note of six buildings on the catch-all house).
- The code only where a picture raised a question: the open-ground rule in `buildGround` (`static/vista3d/main.js` of the export).

Stills only. All scratch pictures are outside the repository and not committed. Pixel regions are x-range, y-range in the named picture.

## 1. The four faults

| Fault | As first written | Judgement | Evidence |
|---|---|---|---|
| **A1** fused roofs | Stage 1: roofs whose steps run in different directions run into each other and the houses cannot be told apart (plaza view, lower left and lower right) | **PARTLY** | *Gain.* 1600, all, large (760-1520, 760-1280) and (1800-2560, 860-1380), against the same regions of `19_qa_fixes_city_all.jpg`: block ground now shows between neighbours and roofs come in three shades that can be seen at this distance; the rows read as houses, not as one red mass. Plaza view, both layers, lower right (1480-1920, 740-1080): the ochre house and the white balcony house, fused before, now stand apart with a dark gap and two shades. *Still there.* Plaza view, both layers, lower left (130-520, 760-1080): three roofs still meet; the second covers the first's corner and the third runs into the second at about (330-430, 980-1050). Plaza view, 1600, upper right (1620-1840, 150-320): a narrow white house is wedged between two neighbours with ridges at right angles, roofs touching at the corners. Close up the three shades are slight: in these two groups I could tell two roofs apart by shade, not three. |
| **A1** a building against a landmark | Stage 1: a small red-roofed building hard against the largest box. Re-check 8a: the arcade row ends against the cathedral's side at the corner pier | **PARTLY** | *Fixed:* the arcade row. Plaza view, both layers (690-890, 100-250), enlarged 4 times beside the before picture: the row's first house is whole, and a strip of its white end wall and a sliver of ground show between it and the grey pier. The gap is thin (about 5 px in the plaza view) but it is there. *Not fixed:* plaza view, both layers (500-700, 0-120): a run of four or five house roofs stands directly against the cathedral's long north wall, roof against roof, as before. Plaza view (195-260, 80-160): a small cream house touches the pier of the cathedral's other long side. These are where the map puts the houses; the step's inset did not part them. |
| **B3** the dark rectangle | Stage 1: a rectangle of dark brown block ground in the middle of the cream plaza, with only the tree at its corner | **FIXED** as written; see section 4 for what the cure did elsewhere | Plaza view, both layers (835-1050, 490-620) and close view (620-1260, 400-800): cream paving, no patch. The lantern's dark square at (225-290, 465-495) is gone too. The sacks, bales and crates on the square no longer sit on a darker base plate (plaza view (880-925, 615-660), (915-955, 900-945), (1310-1365, 855-905)). One small thing is left: the two casks at the square's east edge (plaza view (1560-1620, 690-745)) stand on one tile a tone darker than the paving round them. |
| **D2** the plaza's centre | Stage 1: no monument or fountain; about sixteen closed thatched boxes as big as houses fill the middle and right; an ordinary house inside the square | **FIXED** for what this step claimed (the stalls); the layout is unchanged | Plaza, close and street views, both layers: every stall is an awning on four posts, open all round, with a counter and small coloured wares; one sees through and under them and the governor's house shows behind (street view). Sixteen stalls by count, where the map puts them (15 `puesto_*` plots on the square). The west third of the square is open; the 1600 layer has the fountain (plaza view (755-905, 330-480)); the 1586 layer has only the tree there. No ordinary house stands inside the square on either layer. Whether sixteen stalls leave the centre open enough is a matter of the map, which the builder says he did not touch. |
| **D3** the tree | Stage 1: the canopy slab against the corner of its neighbour and covering it. Later notes: the tree against the fountain | **FIXED** in plan; they still overlap to the eye from the plaza camera | 1600, close view: the trunk (905-965, 310-455) stands on open paving, well right of the basin's outer rim (which ends at about x=860 at that depth). The map gives the fountain tiles 113 to 116 and the tree 117 to 119 across: one tile between the plots. Street view, 1600: paving shows between the basin (ends about x=830) and the trunk (895). From the plaza camera the crown is drawn over the basin's near right corner (plaza view (900-960, 400-470)); that is the angle, not a collision, but at city zoom the two still read as one group. 1586: the tree stands alone, clear of everything. |

## 2. The new pieces against their sprites

Sheet pages 27 (stalls, `sacos`, `fardos`), 28 (`horca_heno`, `arbusto`), 30 (`ceiba`), 31 (`palma`).

- **The stalls read as stalls.** That is the gain, and it holds at city zoom and at street level. Departures from the sprites, for Daniel to rule on:
  - *The awning.* Every sprite has one sloping cloth in two-colour stripes. Every 3D awning is two flat slabs at two heights with a slot of daylight between them, in one plain colour. From above (plaza view) each stall reads as two table tops; the slope and the stripes, which are what say "awning" in the 2D picture, are both missing.
  - *The colour by kind.* On the sheet `puesto_tela` is green (sprite green and white: near), `puesto_pan` is orange-brown (sprite blue and white), `puesto_fruta` is orange-brown (sprite red and yellow), `puesto_portal` is brick red (sprite red and yellow), `puesto_maria` is green (sprite a plain cream cloth). `puesto_pan` and `puesto_fruta` have the same awning and differ only in the three cubes on the counter. In the city the same kind appears in several colours (tan, green, red, orange), so colour does not tell the kinds apart there either.
  - *The wares* are cubes in the right colours: cloth in cream, blue and red; fruit in orange, red and green; bread in tan. They read as goods, not as which goods.
  - *`puesto_maria`* is a long stall like the others; the sprite is a trestle table under a cloth with pots and a flower pot beside it. It does not read as a different, poorer stall.
  - Street view, both layers (745-900, 610-670): a tan block shows under the upper awning of the middle stall, apparently hanging. It is probably the sacks behind it seen through the stall; I could not settle it from one camera.
- **`sacos`:** three or four pale cream blocks with a dark spot on each end. The sprite is a heap of brown burlap sacks with tied necks. The cream is close to the paving and the dark ends read as pipe mouths. It is no longer a cube, but I would not name it as sacks without the label. In the city (plaza view (915-955, 900-945); close view (1730-1820, 595-670)) it is a pale smudge on pale paving.
- **`fardos`:** a stack of tan bales with dark rope lines. Reads as bales. The sprite's are white cotton; these are the colour of the sprite's sacks, so the two pieces have swapped colours against their sprites.
- **`horca_heno`:** a four-step square pyramid in yellow with a pole on top. The sprite is a rounded mound with a pitchfork leaning on it. It reads as a small stepped monument; the yellow is all that says hay.
- **`ceiba`:** a thick trunk with a foot, a crown in three tiers. It reads as a tree, and is far better than the slab. Against the sprite: the sprite's crown is much wider than it is tall and the trunk has spreading roots; this is a compact garden tree. It is the price of keeping the crown on its plot. At city zoom it reads as a small round tree.
- **`palma`:** a thin trunk in segments and four short fronds in a cross, a little drooped. Reads as a palm at every zoom, which the green slab did not. Against the sprite: the fronds are about a third as long, there are four where the sprite has eight or more, no coconuts, and the lean the builder names is too slight to see on the sheet. In the harbour view the nearest palm's crown is out of frame (camera, not a fault).
- **`arbusto`** (not claimed): still a bare green cube (sheet page 28; plaza view (350-405, 790-840)).

## 3. Anything broken that was right before

Looked for: houses floating, sinking or off their plots after the inset; doors or balconies cut; landmarks changed; ground changed under the harbour; anything missing.

- **Nothing floats, sinks or pokes through** in any of the ten city views or on sheet pages 19 to 31 at page size. A6 PASS, A4 PASS.
- **Landmarks unchanged** as far as the plaza and harbour views show: the cathedral, the arcade row, the governor's house, the long arcaded house, the gate, the shed, the crane, the casks, the piers.
- **The harbour's ground is unchanged** (1600 and 1586 harbour views against their before pictures). The brown cube on the quay is now a stack of bales.
- **Houses changed their looks, not only their size.** Between the before and after pictures at the same camera some houses have a different roof form or have lost or gained a balcony (plaza view lower left (130-520, 760-1080): two gable roofs became stepped hip roofs; upper right (1750-1860, 250-330): a balcony gone). Nothing is wrong with the new ones; the hash that picks a house's looks now gives other answers. Anyone comparing pictures across this commit will see houses "change".
- **The city reads less dense.** With the wider inset the terraces of the 1600 layer now read as rows of small detached houses with ground round each (all, large, 1600 (1500-2260, 300-820)). `studio/crew/qc.md` says of a plan map that dense blocks with shared walls are meant. This is the other side of the A1 gain and is Daniel's to weigh; I record it as a change to every street, as the builder does.
- **Trees at city zoom are much smaller.** The slabs were large green marks across the town; the new palms are thin and nearly vanish from the whole-city camera at 1920. A gain in truth, a loss in green.

## 4. New faults

- **B3, new: the blocks are bitten.** Both layers, all over the town. The rule that gives a small thing in the open "the ground of the tiles around it" also repaints the bare block ground beside it, up to 14 tiles, in the colour of the nearest street or field. Inside a block that makes ragged pale notches and holes in the brown ground round every tree and bush that stands in a yard. Before this step every block was a clean brown shape. Evidence:
  - 1586, all, large: (880-945, 895-935) and (930-975, 965-990) round bushes, (1135-1170, 1035-1060), (1395-1470, 1000-1040) by the plaza's south-east corner.
  - 1600, all, large: (865-940, 850-895) round a tree, (1130-1170, 1035-1060) round a bush, (1175-1205, 1060-1090) round a tree, (2025-2065, 1060-1090).
  - The same at 1920: 1586 whole-city view (430-490, 410-455) and (660-720, 490-530) against the same regions of `21_city_1586_all.jpg`, where the blocks are whole.
  - **Green in the blocks.** 1600, all, large (2440-2580, 1390-1490) and (2430-2460, 1490-1510), beside the green common of the lower island: where the nearest open tile is grass, the notch is painted grass, so green fingers reach into the block and one green square sits alone in brown ground. Some green strips were there before (they are the map's); the ragged spread from them is new (whole-city view, 1600 (1230-1290, 700-740) against `19_qa_fixes_city_all.jpg`).
  - This is "a stray patch of the wrong surface" by the rule's own words. It is milder than the plaza's rectangle was, because it is spread thin, but there are a great many of them (the 1600 map has 41 `ceiba` and 183 `palma` plots, and the bushes besides).
- **A committed picture does not show the commit.** `22_step24_street_after.jpg` still has the dark rectangle on the plaza (620-1320, 510-620); the fresh street view from `69deb84` has none. The README says only of the *close* picture that it was taken before the ground fix. The street picture was too, and its name says "after". The plaza, harbour and whole-city pictures match the fresh renders but for the turn number and people.
- **The three roof shades are faint close up.** `kit.roof_tones` is -0.05, 0, +0.04. From the whole-city camera they help. In the plaza view two neighbouring roofs can be told apart by shade in some pairs and not in others; where two neighbours draw the same shade nothing parts them but the gap.

## 5. The builder's account

True as tested: the stalls, the sacks and bales as shapes, the plaza's rectangle gone, the tree on its plot, the arcade row short of the cathedral, the house inset and roof shades, the voxel gate passing. The "to hold against it" list is fair and I add to it:

- "A small thing in the open takes the ground of the tiles around it, and so does the bare plot beside it": true, and the second half is the new fault of section 4. The account does not say what this does inside the blocks.
- "the palm has a leaning trunk and drooping fronds": the fronds droop a little; no lean shows.
- "Seen on the 1586 layer only": so the fountain was not seen by the builder. On the 1600 layer the tree is clear of it (section 1, D3).
- The street picture (section 4).
- The frame reading (17.2 ms, one reading) was not repeated here.

## 6. Verdict

```
A1 PARTLY (was FAIL)   houses told apart across the city; the arcade row clear of the cathedral.
                       Still: houses against the cathedral's long sides, plaza view (500-700, 0-120);
                       roofs meeting, plaza view (130-520, 760-1080) and 1600 (1620-1840, 150-320)
A2 PASS   A4 PASS   A6 PASS
A3 FAIL (carried)      the battery on its square of sand; untouched
B3 FIXED on the plaza; FAIL, new, in the blocks: notches of street and grass colour round trees and bushes
D1 PASS
D2 PASS for the stalls (was FAIL); how many stand on the square is the map's
D3 PASS (was FAIL)     both layers; overlap by eye only from the plaza camera on the 1600 layer
C1 CANNOT TELL (carried: no wall between bastions; the gate free on open ground)
E4 FAIL (carried)      harbour view left edge y≈912 "enca"; close view right edge y≈657 "El Go"
F2 PASS for sacks, bales, hay rick (were plain cubes); the bush is still a cube
VERDICT: SHIP WITH FIXES — the bitten blocks, the houses against the cathedral, the stale street picture
```

**Fixes, in the order I would take them**

1. The open-ground rule: keep it for the plaza and the open squares, and stop a tree or bush that stands inside a block from repainting block ground (or at least from painting it grass).
2. The houses against the cathedral's long sides and the cream house at its pier.
3. `22_step24_street_after.jpg`: a picture of the commit, or its true name.
4. The roofs that still meet at the plaza's south-west corner and north-east of it.
5. The awning: one sloping cloth, and stripes or a colour that goes with the kind, if Daniel wants the stalls to follow their sprites.
6. `sacos` darker and less like pipes; `fardos` paler; `horca_heno` rounder; `arbusto` a shape.
7. The ceiba's width and the palm's fronds, if the sprites are to be followed more closely.

**For Daniel to rule on** (looks, not faults): whether the detached look of the 1600 terraces is wanted; the plain two-slab awnings; the compact ceiba; the stall colours.

## What I did not check

- Motion, walking, frame time, the live page on a real graphics card. Stills in software rendering only.
- Any camera but the five fixed ones and the whole-city one at a larger size. No street was seen at street level except the plaza's. Streets across the city were read from above only.
- Whether the tree's crown is inside its plot by measure: read from the map's plots and two pictures, not from the mesh.
- The tan block under the middle stall's awning in the street view.
- Sheet pages 1 to 26 beyond a look at pages 19 to 26 at page size for anything broken; the landmarks, ruins and works were not checked again piece by piece.
- `puesto_maria` in the city (not found in the five views); `horca_heno` in the city (none in the views).
- Every one of the trees and bushes in the blocks: the notches were sampled, not counted.
- The standard 80 by 48 map; the layers between 1586 and 1600.
- The tests (`tests/test_voxel_kit.py`, `tests/test_structure.py`): not run here. The voxel gate was.
- The code beyond the one ground rule. `studio/voxels.json` was read only for `open_shapes`, `inset` and `roof_tones`.
- The colours as colours: placeholders, and the owner's alone.
