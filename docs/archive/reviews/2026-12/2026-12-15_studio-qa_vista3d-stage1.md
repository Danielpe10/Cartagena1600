# Studio QA: Vista 3D stage 1 and the stage-0 concept picture

*2026-12-15. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Branch `vista-3d` at `facce20`, pull request #76. Filed as returned; nothing here has been fixed.*

**Verdict on stage 1:** SHIP WITH FIXES, as a labelled work-in-progress preview only. Not fit to stand in for the stream view.
**Recommendation on the concept picture:** APPROVE WITH NOTES (Daniel decides).

## What was reviewed

- Five fixed views from `tools/qa/shots3d.py` on the real map (`--map cartagena_real`), paused at turn 5, rendered headless in software: `v3d_all.png`, `v3d_plaza.png`, `v3d_close.png`, `v3d_harbour.png`, `v3d_street.png` (1920x1080, in the git-ignored `logs/vista3d_shots/`).
- One screenshot Daniel took of the live page on his laptop's graphics card (turn 6, 18 fps), called "owner 1.png" below.
- The concept picture recorded in `studio/voxels.json` → `concept` (task `bfce8590`), seen scaled down from 2752x1536.

Stills only: motion, walking, frame rate and anything that changes over time were not judged. The reviewer was told the stage-1 known limits (plain block buildings, landmarks as boxes, the wall as a low rim, small ships, stand-in people, placeholder colours); findings that match one are marked KNOWN. Positions are pixel coordinates in each image.

Measured by Daniel the same day on the laptop's graphics card: 17 to 27 frames a second, against the plan's target of 60.

## Checklist

```
A1 FAIL  v3d_plaza.png, lower left (about 120-520, 760-1080) and lower right (about 1500-1920, 760-1080):
         roofs whose steps run in different directions run into each other, and the houses in each
         group cannot be told apart. This is the "two roofs running into each other at different
         angles" case, not the allowed shared side wall.
         Also owner 1.png, left of the plaza (about 130-410, 205-440): a smaller red-roofed building
         stands hard against the front of the largest box, its roof against the big wall.
         Elsewhere the dense rows read as terraces and pass.
A2 PASS  (plan-map rule: back rows showing mostly as roofs is meant.)
A3 PASS  as far as these views show. Not checked house by house; v3d_all is too far out for that.
A4 PASS  one sun, shadows all fall the same way.
A5 PASS  (adapted: "pixel size / outline weight" is N/A in 3D; judged as one palette and one way of
         building. See the OBSERVATION on block size.)
A6 PASS  nothing floats or sinks. Each stall and crate sits on a darker ground square larger than
         itself (v3d_close, crate at 645-895, 765-1000), which reads as a base plate, not a gap.

B1 PASS  with a weak point: plaza paving and street paving are almost the same cream (owner 1.png,
         plaza about 400-900, 200-400 against the streets round it); the square is marked by the
         buildings, not by its floor.
B2 PASS  brown planks appear only on the quay and the two bridges.
B3 FAIL  v3d_plaza.png centre (about 835-1050, 490-620) and v3d_close.png (about 620-1260, 400-800):
         a rectangle of dark brown block ground in the middle of the cream plaza, with only the tree
         at its corner. It reads as a patch of the wrong surface.
B4 CANNOT TELL  from v3d_all the rim looks closed, but at that distance it cannot be told from the
         sand strip beside it. Close up, see C1.
B5 FAIL  v3d_all.png: the north-west shore of the upper walled island is one dead-straight line about
         700 px long (from about 340,440 to 1030,120), and the other walled sides are straight too.
         The rule says the coast is never a straight line. This follows the plan's wall line, so the
         owner may rule it intended; by the letter it fails. The field islands' coasts are uneven and
         pass. Bay and sea are one water with no seam. Whether the world ends in coast: CANNOT TELL
         (two islands are cut by the frame at right and bottom right).
B6 N/A   no square ground pieces load as the camera moves in this view. Adapted check: no missing
         piece, seam or colour step in any of the six shots.

C1 FAIL  v3d_harbour.png, centre to lower centre: the stone sections do not line up. One slab
         (470-735, 430-600), a separate small cube (630-715, 640-720), a second slab (555-845, 710-940)
         set off from the first, a third (740-1070, 860-1080) and a fourth lower left (70-385, 745-1040),
         with quay and water between them. If these are the wall, it is in broken, offset pieces; if
         they are moles, there is no wall at the harbour at all. I cannot tell which.
         v3d_all.png (about 655-685, 665-690): a small sand-coloured square sits in the water just off
         the southern corner bastion of the upper island, detached.
         Bastions are present at the corners in v3d_all. The wall as a low rim is KNOWN.
C2 PASS  every ship seen is on water; the piers in v3d_all (about 730-810, 560-630) start at the quay.
         Ships tiny (v3d_harbour 830-905, 685-780, about two people long): KNOWN.
         CANNOT TELL for the ship cut by the bottom edge of v3d_harbour (600-700, 1030-1080), which
         sits right against a stone slab.
C3 CANNOT TELL  no crane and no shipyard appear in any shot. The three crates on the quay
         (v3d_harbour, about 240-500, 660-830) stand clear of each other.

D1 CANNOT TELL  three large boxes stand on the square (v3d_plaza: 160-700, 0-380; 945-1340, 0-330;
         1340-1800, 170-540) and they are the largest things there, but nothing says which is the
         cathedral and which the governor's house: no tower, no cross, no portal, one person-sized
         door each. Plain boxes are KNOWN. "The main church is plainly the largest on its square"
         cannot be confirmed. "Nothing is built against it" fails: see A1 (owner 1.png) and
         v3d_plaza.png (705-890, 90-280), a low red-roofed building running into the right side of
         the upper-left box.
D2 FAIL  v3d_plaza.png, owner 1.png: no monument and no fountain. The centre is not open: about
         sixteen stalls fill the middle and right of the square, and an ordinary white house stands
         inside the square (v3d_plaza 740-940, 300-480).
D3 FAIL  v3d_plaza.png (885-1015, 365-470) and v3d_close.png (745-1125, 55-320): the tree's canopy slab
         is against the corner of that house and covers it. Whether the two cut into each other or
         only touch I cannot tell from these angles; either way they are not clear of each other.

E1 PASS  the Governor (v3d_plaza 1245,595) and the doors are both about 40 px high.
E2 PASS  everyone seen is on paving or quay.
E3 PASS  (true depth; no wrong ordering seen.) CANNOT TELL whether name tags show through buildings.
E4 FAIL  name tags cut by the screen edge: v3d_harbour.png left edge at y≈912 reads "enca";
         v3d_close.png right edge at y≈657 reads "El Go"; v3d_street.png right edge at y≈397 shows
         one letter. Tags are about 12 px high on a 1920 frame, small for a stream. In owner 1.png,
         the only real-card shot, no name tag can be seen at all at that zoom. No speech bubbles
         exist in any shot.

F1 PASS  top bar readable, covers nothing important. There is no ticker: the bottom strip is a
         controls hint (see OBSERVATION).
F2 FAIL  (KNOWN) the cathedral, palace and customs tower are flat-colour boxes, which is what this
         rule names. No error text, no magenta, no missing-image box.
F3 PASS  nothing modern seen. CANNOT TELL what the large pale box on the hill of the east island is
         (v3d_all about 1810-1900, 420-490) or whether it belongs in 1600.

G1 PASS  all Spanish.
G2 FAIL  all six: the top bar ends in "0 fps" / "18 fps", a developer readout. That "0" is
         meaningless in headless shots is KNOWN; the readout being on screen at all is the finding.
G3 N/A   no bubbles in this view.
G4 N/A   no floating money numbers.
G5 N/A   no speech.
```

Note from the filer on G2: the readout shows only because the page was opened with `fps=1`; without that option it is not drawn.

## Observations

- owner 1.png, v3d_plaza.png: people are nearly invisible at the zoom where the city looks best. In the owner's shot they are specks of about 8-10 px. Named heads are all the same navy with a black hat, so the kinds cannot be told apart. Commoners are pale beige on beige paving and vanish (v3d_plaza 1770,465 and 840,985). The stand-in figures are KNOWN; that a viewer cannot find or tell apart the cast is the point.
- owner 1.png (about 905-965, 145-175): eight or so identical navy figures stand in one clump by the bridge end.
- All: this view has no voices, no thought feed, no prices. A stream viewer gets a city and a turn number, and nothing about what the houses are doing.
- All: the bottom strip ("arrastrar: girar · rueda: acercar ...") is operator help, not something for an audience.
- All: the top bar says "casas 64" over a picture of well over a thousand houses. A viewer will read it as wrong.
- owner 1.png: 18 fps on the real graphics card. Motion cannot be judged from a still, but that is low for a camera that moves.
- v3d_all.png: no landmark can be found from the air. Both walled islands are one field of identical red roofs on white, and the plaza is only visible because of the yellow stalls. The lower island has scattered yellow roofs; the upper has none.
- v3d_all.png: haze washes out the far third of the upper island (about 900-1150, 130-300) although it is only mid-distance.
- v3d_all.png: the dark green patches in the bay (for example 1255-1520, 250-380) are flat and flush with the water. They read as stains, not mangrove or islets.
- v3d_close.png, v3d_street.png, v3d_plaza.png: shadows are blurred blue-teal blotches (v3d_close 500-700, 690-900; v3d_street 0-200, 900-1080), and walls carry diagonal light-and-dark streaks (v3d_street stall bodies 680-1050, 560-950; v3d_plaza house wall 130-320, 280-400). In the owner's real-card shot the shadows are crisp and dark and the walls look clean at that distance, so this may be the software renderer only. It is not confirmed close up on a real card.
- v3d_plaza.png, v3d_street.png: the stalls do not read as market stalls. The large ones are closed brown boxes with a thatch cap, as big as the house beside them (stall 1010-1190, 500-700 against house 740-940, 300-480), with no opening, counter or goods. The small ones are a post with an oversized cap and read as mushrooms.
- All close shots: every small house carries the same dark "T" (a beam over the door). It reads as a sign or a letter T, not a balcony, and repeats on every house.
- v3d_close.png: trees are one flat green slab on a stick; bushes are bare green cubes (v3d_plaza 350-405, 790-840). In owner 1.png green slabs sit wedged between roofs inside the blocks (about 1095-1180, 435-475).
- v3d_harbour.png: the tower box (540-780, 150-420) has four small battlement cubes on one corner of one edge only.
- All: there is no common block size. Ground squares, roof steps, stall caps, the tree slab, the crates and the people are each cut to a different unit, so it reads as low-polygon boxes rather than something built of blocks.
- v3d_street.png: at street level the picture is brown boxes and flat sky. Nothing in it says Cartagena or 1600.

## Verdict

**SHIP WITH FIXES**: A1, B3, C1, D2, D3, E4, G2, plus people who can be seen and told apart at city zoom.

Scope: fit to show as a labelled work-in-progress preview. It is not fit to stand in for the stream view. It has no voices, the cast cannot be found, and no institution can be identified (D1, F2: KNOWN). B5 needs Daniel's ruling on whether the plan's straight wall line is exempt.

## The concept picture

Seen scaled down, so fine detail (lettering on crates, people's dress) should be checked again at full size.

**Camera and layout.**
- The high oblique angle is kept, and so is the core of the plaza: the stall cluster (four large, about a dozen small), the small white house with the flat green tree left of the stalls, the crates, and the grid of terraces.
- It is pulled back much further than v3d_plaza.png.
- It does not match the owner's screenshot: water is top left here and top right there.
- The three large boxes that enclose the square in stage 1 are gone. In their place are one mid-sized beige two-storey house with balconies, a blue house, a rose house and two ochre ones.
- The plaza is smaller and now opens east into a second paved space that stage 1 does not have. So the layout is kept in the stalls and streets, and not in the institutions.

**Made of blocks?** Mostly. Roofs are stepped courses, palms are block-built, people are boxy. These are finer than any block in the scene: balcony balusters and brackets, the timber-and-wattle pattern on the stall walls, plank lines on crates, palm fronds. The lighting (soft long shadows, darkening in corners) is a rendered look well beyond what stage 1 draws.

**Out of period.** Nothing modern seen. Two notes:
- The dark horizontal bar on every small house, inherited from stage 1's beam, now reads as a long slit window, which looks modern on rows of identical white houses.
- There are bright green lawn-like slabs between houses with no reason to be there.

**Lettering.** None seen at this size.

**Lifted from an existing game.** Nothing recognisable. Surfaces are smooth and untextured, with no pixel-texture blocks, no known skins, no names. The people are too small to judge their proportions, so this point is not settled for them.

**What it shows that stage 1 lacks (build list).**
1. Wall colours beyond white: ochre, pale blue, rose and beige on the larger houses.
2. Two-storey houses with dark wooden balconies on brackets, with railings, and tall dark doors.
3. Roof tiles in two tones, course by course, with a visible eave overhang.
4. Block palms with a trunk and a crown of fronds, set in a grove.
5. Stalls with thatch that has texture and with framed, patterned walls.
6. Crates with planks.
7. Warm low sun from the left, long crisp shadows, darker contact where things meet the ground.
8. Warmer sand paving, with block ground clearly darker than streets.
9. Townspeople in several colours (red, blue, white, ochre) instead of all navy.

**What it does not settle.**
- No cathedral, governor's palace or customs house; there is no church in the picture at all. It gives no target for any landmark.
- No wall, bastion, quay, pier, ship or bridge. Water is one corner.
- The poorer wattle houses with palm thatch that were asked for are absent; only stalls are thatched.
- No ceiba: only palms and the flat-topped trees.
- People's dress cannot be read; they are a few pixels each.
- The ordinary house, which is nine-tenths of the picture, is unchanged from stage 1: the same white box, red roof and dark bar, in identical rows. The picture does not answer the sameness seen in v3d_all.
- Stage-1 defects carried over: no monument and no open centre in the plaza, stalls as large as houses, roofs fused at the left edge, green slabs wedged in blocks.
- Street-level and whole-city looks, name tags and bubbles.
- Whether this lighting can run in the browser, given 18 fps today.

**Recommendation: APPROVE WITH NOTES.**

It is a sound target for four things: house colours, the balcony-and-door house, roofs, and light and ground tone. It breaks none of the three hard rules as far as can be seen at this size.

It is not a target for landmarks, the wall and harbour, poor housing, or people, and it should not be read as approving the plaza without a church. Before those are built, each needs its own picture: one plaza view with the cathedral and palace, one harbour and wall view, one close view where dress can be read.

If Daniel wants a single picture to govern the whole view, the answer is REDO, because this one left out about half of what was asked for.
