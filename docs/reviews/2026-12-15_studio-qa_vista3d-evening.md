# Studio QA: Vista 3D, the evening views (soft patch, ground as faces, people instanced)

*2026-12-15. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make the changes. Branch `vista-3d-stage1-fixes` at `101dcbd`. The third note of the day on this view, after `2026-12-15_studio-qa_vista3d-stage1.md` and `2026-12-15_studio-qa_vista3d-shadow-recheck.md`; same item ids. Filed as returned; nothing here has been fixed. Approval of art is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES, as a labelled work-in-progress preview only. Not fit to stand in for the stream view.
**On the three changes alone:** none of them costs the picture anything I can find. Two of the three do change it, against what the record says: the ground lost a hairline at every tile edge (better), and one person's face changed colour when people were instanced (cause not known).

## What was reviewed

- Every picture in `docs/shots/vista3d/2026-12-15/`: the five evening views (`08_`, turn 29), the five morning views (`02_`, turn 5), the pairs `04_`, `05_`, `06_`, `07_`, and the owner's two browser pictures `01_` and `09_`.
- The concept picture `logs/vista3d_shots/concept_stage0.jpg`, as the target for buildings and light only.
- The full-size originals in `logs/vista3d_shots/`: the morning set, `shadow_once/` (turn 26, ground as boxes, hard disc), `soft_disc/`, `ground_faces/` (turn 17, soft patch, ground as faces, people as separate meshes), `people_instanced/` and `stage1_fixes/` (the evening set). I compared these pixel by pixel and looked at enlarged crops.

Stills only. Motion, walking and anything that changes over time were not judged. Positions are pixel coordinates in each 1920x1080 picture unless a file is named with its own size.

One thing makes the comparisons stronger than the record claims: the named heads and the people in the plaza stand on exactly the same spots at turns 5, 17, 26 and 29 in the fixed views. So the pictures of different turns can be laid over each other, and almost everything outside the people is the same pixel.

## 1. The ground as faces: did anything visible change?

**Yes. The record's "the picture does not change" is not exact. The change is for the better.**

- **Hairlines at tile edges are gone.** With the ground as boxes, every tile had a thin darker line along its edges. With faces there is none. Seen enlarged in `logs/vista3d_shots/shadow_once/v3d_harbour.png` against `ground_faces/v3d_harbour.png`: the beach (900-1200, 60-260), the paving (100-400, 300-460), the quay planks (820-1120, 520-680), the open water (everywhere). In the harbour view about 1 pixel in 100 differs by more than 8 levels, all of it on tile edges. The same lines can be seen in the right half of `05_disc_hard_then_soft_enlarged.jpg` (left of the Governor), which was taken before the ground changed.
- **The whole-city view is smoother and a touch lighter.** In `v3d_all.png` the edges are a large share of the picture: about 1 pixel in 23 differs by more than 8 levels, up to 93. The old ground had a fine cross-hatch over paving, fields and sea; the new one does not (enlarged: coast 900-1200, 640-800; field island 60-360, 600-760; sea 600-900, 820-980). Sea, fields and town are each about 1 level lighter on average. At normal size the eye reads this as a slightly cleaner picture, not as a different one. `08_evening_all.jpg` against `02_morning_all.jpg` shows the same thing, softened by the JPEG.
- **Steps between heights: unchanged.** The quay's side over the water (830-1100, 540-650), the beach's side (930-1100, 30-700), the mole's side (1190-1900, 40-300), the bridge in the city view (1400-1610, 440-460), the rim and bastions (city view 560-860, 560-720): every side face that showed before still shows, same colour, same height.
- **Seams or gaps: none found.** No sky or sea colour shows through the ground in any of the five evening views, including the low street view.
- **Lighting and colour of the tiles:** each tile is the same colour to within 1 level. Not visible.
- **Shadows on the ground: unchanged.** Same place, same shape, same softness (harbour: slab shadow 735-800, 540-620; crate shadows 240-330, 760-830; tower shadow 780-840, 250-330; palm shadow 400-450, 85-115). Differences inside them are the shadow's own grain, a few levels.
- OBSERVATION: `06_harbour_ground_as_boxes.jpg` (turn 26) also has the hard disc, and `06_harbour_ground_as_faces.jpg` the soft patch. The pair shows two changes, not one.

**Could not judge:** sides of the ground that face away from the camera. All five fixed views and the owner's two look from much the same side. A missing face would only show from the sea side looking in, or from below the quay. No such picture exists.

## 2. People as one instanced mesh: did anything visible change?

**One difference found. Everything else is the same pixel.**

Compared: `ground_faces/` (separate meshes) against `people_instanced/` and `stage1_fixes/` (instanced), same camera.

- **Named heads: identical.** El Armador Criollo (877,545), El Contrabandista (420,650), the third head (345,235), La Compañía Sevillana (160,1030) and the Governor (plaza 1245,595; close 1840-1920, 670-820) differ by 2 or 3 pixels at most. Same navy coat, black hat, face, limbs, size, place on the ground. `07_people_separate_then_instanced.jpg` is fair.
- **Scale, sinking, floating:** none. Feet meet the ground on paving, on the raised quay and by a wall, as before.
- **Missing people:** none in the close views. On the grass square in the city view (1180-1420, 650-820) I count the same specks, about twenty, before and after.
- **FAULT or intended, I cannot tell: one face changed colour.** The commoner in the straw hat in the plaza (`v3d_plaza.png` 835-850, 972-982). With separate meshes his face is very dark brown, about RGB 53,34,18, in three separate pictures (turns 5, 17 and 26). Instanced, at turn 29, it is mid brown, about RGB 104,75,47. Hat, shirt, legs and pose are the same pixel. The other bare-headed commoner in that view (1770,465) and the Governor's face did not change. Either skin tone is now given out differently, or it is not fixed per person from one load to the next. The record's "no difference" was checked on named heads only.
- **Could not compare:** the walking commoner at the top of the harbour view (475,95) is in a different step in every picture, so limb positions under instancing cannot be compared for a person who walks. He looks right in each.
- OBSERVATION, owner's browser, `09_owner_browser_1355_turn28_60fps.jpg` (1347x627): the straw-hat figure at about (835,495) leans, with the hat forward of the body, and a thin figure at about (1288,155) leans like a post. Both may be mid-step. CANNOT TELL from one small still. Worth a look in motion.

## 3. The soft patch under people

**It now sits with the city's shadows. The fault of the second note is fixed.**

- **Colour and darkness match.** Patch core under the plaza commoner: about RGB 86,93,88 to 98,103,93. Core of a stall's shadow in the same picture (1000,470): about 78,96,89. Same blue-grey, the patch a little lighter. Side by side in `08_evening_close.jpg`: the Governor's patch (1780-1900, 740-860) against the stall shadows round it.
- **Edge:** fades out; no rim. `05_disc_hard_then_soft_enlarged.jpg` is fair.
- **Too faint?** No on cream paving. On the brown quay it is weak but there (`08_evening_harbour.jpg` 877,565 and 420,680).
- **Too wide?** A little. It is about 55 px across at plaza distance against the hard disc's 30, so near three body widths (`08_evening_plaza.jpg` 810-870, 985-1015). It reads as a soft blot, which is what every other shadow here is, so it fits. Narrower would tie it closer to the feet.
- **Visible at plaza distance?** Yes: under the commoner (840,1000) and, fainter, the one by the wall (1770,480). The Governor's is mostly hidden by the stall in front of him, correctly. In the owner's browser it shows faintly (`09_`, person at about 498,470).
- **At city zoom:** not visible. It does nothing for finding people.
- OBSERVATION: the patch is round and centred on the feet. The city's shadows all fall to one side. It reads as contact shade, not as a cast shadow. That is acceptable here because no building has a crisp shadow either.

**Could not judge:** a person standing inside a building's shadow (does the dark double?); a crowd with patches overlapping; patches on bridges or steps; patches in motion.

## 4. The checklist on the five evening views: the earlier fix list

| Item | Status | Evidence |
|---|---|---|
| A1 | STILL OPEN | `08_evening_plaza.jpg` lower left (120-520, 760-1080) and lower right (1500-1920, 760-1080): the same fused roofs. The low building still runs into the big box at (705-890, 90-280). |
| B3 | STILL OPEN | `08_evening_plaza.jpg` (835-1050, 490-620) and `08_evening_close.jpg` (620-1260, 400-800): the dark brown rectangle in the cream plaza, unchanged. |
| C1 | STILL OPEN | `08_evening_harbour.jpg`: the same offset stone slabs (470-735, 430-600; 630-715, 640-720; 555-845, 710-940; 740-1070, 860-1080; 70-385, 745-1040). `08_evening_all.jpg` (655-685, 665-690): the detached sand square with its block is still in the water. |
| D2 | PARTLY | As in the second note. The fountain stands (760-900, 330-480). The centre is still filled by sixteen or so stalls; the fountain is up and left of them. |
| D3 | STILL OPEN | `08_evening_plaza.jpg` (885-1015, 365-470) and `08_evening_close.jpg`, canopy (745-1125, 55-320) over the basin (440-860, 150-400): tree and fountain are not clear of each other. |
| E4 | STILL OPEN | Same cuts: `08_evening_harbour.jpg` left edge y≈912 "enca"; `08_evening_close.jpg` right edge y≈657 "El Go"; `08_evening_street.jpg` right edge y≈397 one letter. Tags are still about 12 px high. |
| G2 | PARTLY | As in the second note. All five evening views show "0 fps"; `09_` shows "60 fps". The pair `04_` has no readout. The review pictures still do not show what a viewer sees. |
| People seen and told apart at city zoom | STILL OPEN | `08_evening_all.jpg`: people are specks of 2 to 4 px, found only on the grass square (1180-1420, 650-820). The named heads in `08_evening_harbour.jpg` are still the same navy coat and black hat. The soft patch does not show at this zoom. |

The rest of the checklist, on the evening views:

```
A2 PASS   A3 PASS (as far as shown)   A4 PASS   A5 PASS   A6 PASS
B1 PASS (weak point as before: plaza and street paving nearly one cream)
B2 PASS   B4 CANNOT TELL (as before)   B5 FAIL (as before; waits for Daniel's ruling)
B6 PASS  adapted: no missing piece, no seam, no colour step; the tile hairlines are gone (section 1)
C2 PASS   C3 CANNOT TELL (no crane or shipyard in any view)
D1 CANNOT TELL (plain boxes: KNOWN)
E1 PASS   E2 PASS   E3 PASS
F1 PASS   F2 FAIL (KNOWN: landmarks as flat boxes)   F3 PASS
G1 PASS   G4 N/A   G5 N/A (one spoken line seen)
G3 FAIL  09_owner_browser_1355_turn28_60fps.jpg (1347x627), about 725-970, 228-266: the one speech
         bubble has no pointer and is not a caption at the foot of the picture. It floats over the
         stalls, up and left of the Governor (845,290), who has no name tag showing. A viewer cannot
         tell who speaks. Seen in the owner's picture only; no bubble in any fixed view.
```

## 5. Anything new that is wrong

- **G3**, above: the first bubble seen in this view breaks the bubble rule.
- **The straw-hat commoner's face colour** changed with instancing (section 2). Small, but it is a change the record says is not there.
- **The record overstates two claims.** "The picture does not change" for the ground (it does, for the better) and "no difference" for the people (true for the named heads, not for one commoner).
- OBSERVATION, `09_` (1347x627), top right about (1285-1325, 30-48): two dark grey slabs lie on the ground beside a house. I cannot tell what they are.
- OBSERVATION, carried from the second note and still true: the view's shadows are short, blurred and blue-teal; the concept picture's are long, crisp and warm dark. In the owner's browser (`09_`) they are firmer blots than in the software pictures, but still blue and short. This is the largest gap to the approved light. The soft patch was matched to the view's shadows, so if the shadows move toward the concept, the patch must move with them.
- OBSERVATION, still true: the named heads stand on the same spots at turns 5, 17, 26 and 29 in the fixed views, while the harbour commoner walks. In the owner's `09_` the Governor is at the same stall too.
- Carried over unchanged: "casas 64" over a city of far more houses; the controls hint at the bottom; no thought feed or prices; stalls as closed boxes and mushrooms; the dark "T" on every house; the walls' diagonal streaks (`08_evening_street.jpg`, stall bodies 0-640, 340-900 and 680-1050, 560-950).

## 6. Verdict

```
VERDICT: SHIP WITH FIXES — A1, B3, C1, D2, D3, E4, G2, people at city zoom (all carried over),
         plus G3 (the bubble with no pointer) and a look at the commoner's face colour.
```

Scope: a labelled work-in-progress preview, no more. It is not fit to stand in for the stream view. The three changes of the afternoon can stay: the soft patch fixes the fault it was made for, the ground as faces is a cleaner picture, and instancing leaves the named heads untouched. I recommend the record's two claims be corrected to what the pictures show.

**What I could not judge:** frame rate; motion; ground faces seen from the sea side or from below; people in full shade and in crowds; limb positions of walking people under instancing; why one face changed colour; whether the leaning figures in `09_` are a fault; lanterns close up or in a row; anything about people smaller than about 10 px; the standard map, another browser or another machine.
