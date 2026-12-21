# Studio QA: Vista 3D re-check after the fountain, the lanterns and the shadow drawn once

*2026-12-15. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make the change. Branch `vista-3d` at `e03cf51`. A re-check of `2026-12-15_studio-qa_vista3d-stage1.md`; same item ids. Filed as returned; nothing here has been fixed. Approval of art is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES, as a labelled work-in-progress preview only. Not fit to stand in for the stream view.
**On the shadow change alone:** nothing is lost in the city's shadows, and the discs ground people better than the old cast shadow did. One fault of look (disc and city shadow do not match), listed below.

## What was reviewed

- New look: five fixed views in `logs/vista3d_shots/shadow_once/` (real map, turn 26, software rendering).
- Earlier look: the same five views in `logs/vista3d_shots/` (turn 5), the ones the earlier note reviewed.
- The same-moment pairs taken with the measuring harness, not kept in the repository (turn 16, said to be rendered on the graphics chip): plaza and close, old shadow against new; whole city and street, new only.
- The concept picture `logs/vista3d_shots/concept_stage0.jpg`, as the target for buildings and light only.

Stills only. Motion, walking and frame rate were not judged. Positions are pixel coordinates in each 1920x1080 picture. For the two pairs I also compared the pictures pixel by pixel and looked at enlarged crops.

## The earlier fix list

| Item | Status | Evidence |
|---|---|---|
| A1 | STILL OPEN | New `v3d_plaza.png`, lower left (120-520, 760-1080) and lower right (1500-1920, 760-1080): the same fused roofs. The low building still runs into the big box at (705-890, 90-280). |
| B3 | STILL OPEN | New `v3d_plaza.png` (835-1050, 490-620) and `v3d_close.png` (620-1260, 400-800): the dark brown rectangle is unchanged. |
| C1 | STILL OPEN | New `v3d_harbour.png`: the same offset stone slabs (470-735, 430-600; 630-715, 640-720; 555-845, 710-940; 740-1070, 860-1080; 70-385, 745-1040). New `v3d_all.png` (655-685, 665-690): the detached sand square is still in the water. |
| D2 | PARTLY | The house inside the square is gone and a fountain stands in its place (`v3d_plaza.png` 760-900, 330-480). The centre is still not open: the same sixteen or so stalls fill it, and the fountain sits up and left of them, not in the middle. |
| D3 | STILL OPEN | The tree's canopy slab now overhangs the fountain instead of the house: `v3d_plaza.png` (885-1015, 365-470) against the basin's right corner; `v3d_close.png` canopy (745-1125, 55-320) over the basin (440-860, 150-400). The two are not clear of each other. |
| E4 | STILL OPEN | Same cuts: new `v3d_harbour.png` left edge y≈912 "enca"; `v3d_close.png` right edge y≈657 "El Go"; `v3d_street.png` right edge y≈397 one letter. No speech bubble in any picture. |
| G2 | PARTLY | The same-moment pairs were opened without the option and their top bar ends at "pausa": no readout. The five fixed views still show "0 fps", so the review pictures do not show what a viewer sees. |
| People seen and told apart at city zoom | STILL OPEN | Whole-city picture of the pairs and new `v3d_all.png`: people are specks of 2 to 4 px. They can be found only on the grass square (about 1180-1420, 650-820), where about twenty show against the green. On paving they cannot be found. The three named heads in `v3d_harbour.png` (345,235; 420,650; 877,545) are still the same navy coat and black hat. The discs do not show at this zoom. |

Not re-run in full: A2-A6, B1, B2, B4-B6, C2, C3, D1, E1-E3, F1-F3, G1, G3-G5. Nothing in the new pictures changes the earlier answer for any of them. B5 still waits for Daniel's ruling.

## The shadow change

**The city's shadows: nothing lost.** In both pairs every pixel is the same in old and new, except in small patches around people (plaza: about 600-900, 780-1040; 1200-1300, 540-640; 1680-1800, 420-580. Close: 1740-1920, 620-860 and 1800-1920, 150-300). No shadow is missing, moved, harder, softer or banded. No shadow of a thing that is not there.

**The pairs are not quite the same moment.** In the plaza pair the new picture has one more person (672,840) and one person stands elsewhere (old 1770,465; new 1715,520). In the close pair the new picture has one more person at the top right edge (1900,230). This does not touch the finding above; it means the two were not frozen identically.

**The discs.**
- They read as people standing on the ground. No disc floats, and none lies above or below its ground: on paving (plaza pair, new, 672,855 and 840,1000), on the raised quay planks (`v3d_harbour.png` 420,680 and 877,565), beside a wall (plaza pair, new, 1712,540).
- Size: about one and a half body widths. At plaza distance about 30 by 18 px; in the close view about 90 by 45 px (1830-1900, 790-830). Right size.
- Darkness: clear on cream paving, weak but visible on the brown quay.
- The Governor's disc passes under a stall roof and is hidden by it correctly (plaza pair, new, 1255,615).
- No disc pokes through a wall or a step in these pictures. No person stands on water or a roof, so that case is CANNOT TELL. Ships have no disc, which is right.
- Not visible at city zoom.
- At street level one disc is in frame (street picture of the pairs, right edge, about 1880,590). It is not too much.

**The old cast shadow was worse, not better.** In the old pictures a person's shadow was a blurred blue-grey smudge beside the head and shoulders, not joined to the feet (plaza pair, old, 850-870, 950-990; close pair, old, a wedge from the Governor's chest at 1740-1850, 720-760). It read as a halo. The disc is tied to the feet.

**A missing cast shadow that looks wrong: none found.** No building in any picture has a crisp shadow. All are soft blots, so a person without a cast shadow never stands next to a sharp one.

**FAULT, new (look): the disc and the city's shadow are two different things.** The disc is a flat, hard-edged, warm grey-brown ellipse. Every other shadow is very soft and blue-teal. Side by side in the close pair, new: the disc at 1830-1900, 790-830 against the stall's shadow just below it (1800-1900, 830-900). `studio/voxels.json` calls it "a soft dark disc"; in the pictures its edge is hard. It reads as a small mat, like the darker squares under the crates, more than as a shadow.

**Could not judge:** a person standing wholly inside a building's shadow (does the disc double the dark?); a crowd of discs overlapping; discs in motion; discs on bridges, steps or slopes.

## Fountain and lanterns

**Fountain.** Reads as a fountain at plaza and close distance: a square stone basin with water, a pillar, an upper bowl with water, a block on top (`v3d_plaza.png` 760-900, 330-480; `v3d_close.png` 440-860, 0-400). Scale is plausible: the basin is about four people wide and the pillar a little over two people high, lower than the big stalls and far lower than the boxes round the square. At city zoom it is one blue speck beside the tree. At street distance: CANNOT TELL; only a sliver of blue shows behind a stall (`v3d_street.png` about 665-680, 225-235).
- OBSERVATION: the water is the same flat blue as the sea, and the tree crowds it (D3).

**Lanterns.** One lantern is in frame in all the pictures (`v3d_plaza.png` 230-270, 425-490): a dark post, a pale yellow block, a dark cap. Enlarged it reads as a lantern; at normal size it is a dark stick about 60 px high, one and a half people tall. Scale is right.
- OBSERVATION: it stands on a dark brown ground square, not on paving, like the stalls and crates.
- OBSERVATION: its shadow is a blue smudge that starts well away from its foot (about 280-320, 455-470), so it looks detached. The post is too thin for the soft shadow.
- CANNOT TELL at close and street distance, or as a row along a street: no lantern is in those frames. One lantern cannot show whether "the lanterns" work.

## Anything else new

- OBSERVATION, on the earlier note's open question: the earlier note said the blurred blue-teal shadows and the diagonal streaks on walls might be the software renderer only. The pairs said to be taken on the graphics chip show the same blur, the same teal and the same streaks (street picture of the pairs, stall walls 0-640, 340-900 and 680-1050, 560-950; close pair, tree shadow 840-1150, 270-400). So this is the view's own look, not the renderer. I cannot check from a picture which renderer drew it. Against the concept picture, which is approved for light: its shadows are long, crisp and warm dark. The view's are short, blurred and teal. This is the largest gap to the approved look.
- OBSERVATION: the people in the fixed views stand in exactly the same places at turn 5 and turn 26 (Governor at 1245,595 in both `v3d_plaza.png`; the three heads in both `v3d_harbour.png`). The Governor is at the same spot at turn 16 too. Either the fixed views are taken before anyone walks, or the named heads do not move between turns. I cannot tell which from stills.
- OBSERVATION: `docs/view/VISTA_3D_PLAN.md` section 12 restates two of the earlier findings wrongly. A1 was fused roofs and a building against a landmark's front, not "buildings against the wall". D3 was the tree and the house not clear of each other, not "tree canopies as flat slabs".
- Carried over unchanged: "casas 64" over a city of far more houses; the controls hint at the bottom; no voices, feed or prices; stalls as closed boxes and mushrooms; the dark "T" on every house; landmarks as plain boxes (KNOWN).

## Verdict

```
VERDICT: SHIP WITH FIXES — A1, B3, C1, D2, D3, E4, people at city zoom (all carried over),
         plus the disc's edge and colour against the city's shadow.
```

Scope: a labelled work-in-progress preview, no more. The shadow drawn once costs nothing that can be seen in these pictures and I recommend keeping it. The fountain is right as a shape. The lanterns are not settled: one was seen, at one distance.

What I could not judge: frame rate; motion; discs at city zoom (not visible) and under crowds; people in full shade; lanterns close up or in a row; the fountain at street level; anything about people smaller than about 10 px; which renderer drew the pairs.
