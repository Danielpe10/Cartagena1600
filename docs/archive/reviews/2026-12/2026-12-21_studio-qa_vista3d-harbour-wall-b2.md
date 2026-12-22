# Studio QA: the city wall along its line and the pointed bastions (Vista 3D, plan B2, harbour and wall)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Branch `vista-3d-harbour` at `905068f` (worktree `c16-vista-3d`). Reviewed: `logs/b3/v6/` (bastion, reducto, wall_s, wide, gate, battery, harbour on the 1600 layer; y1586, piece1586 on the 1586 layer), the before pictures in `logs/b3/ref/` and `logs/b3/v4/`, and 19 pictures of my own in `logs/b3/qa/` (with six enlarged crops, `c_*.jpg`), all 1920x1080, `season=dry&rain=0`. Two of mine (`p1586_run`, `p1586_cim`) were taken against port 5003 with the map changed in my browser only (`logs/b3/qa/shots.mjs`, `MAPPATCH`), because the 1586 run has built nothing yet. Checked against the approved concept `logs/b2/harbour_view.jpg` and `concept_harbour.approved_for` in `studio/voxels.json`, and against the change (`git diff 905068f~1 905068f`). The geometry was also checked with numbers, by running main.js's own `wallRings`, `offsetPoly`, `bastionOnLine` and the gate cut test on the served map (`logs/b3/qa/geom.mjs`, `keeps.mjs`). Coordinates are pixels of the 1920x1080 pictures, given as x range, y range; map places are tile (column, row). `node --check static/vista3d/main.js`: passes. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP WITH FIXES.** Fix 1 to 3 before merging, then have the gates and the bastion gorges re-shot from inside the city. Fix 4 should go in the same pull request. Fix 5 and 6 (the 1586 layer while the wall is being built) can follow, but should be noted in the plan. Finding 7 is the harbour half of B2, which this commit leaves as it was.

The direction is right. From outside, the wall reads as the concept's rampart:
- a stepped outer face, a parapet on the outer edge and a walk behind it;
- the stone colour, not the salmon (`wall_s.jpg`, `b83_out.jpg`, `g163_out.jpg`);
- the pointed bastions in the same courses, with a sentry box on the point and two guns (`v6/bastion.jpg`, `b83_out.jpg`, `reducto.jpg`).

The stepped face points outward on every side of both rings. The 1586 start is clean.

What keeps it from SHIP is what a viewer sees from inside the city:
- every gate is walled up;
- every bastion has a slot open between the curtain and its gorge.

## Checklist

```
A1 FAIL  b45_top.jpg / b83_in.jpg / c_b45_gorge.jpg: the curtain's parapet tip pokes through the bastion's flank
         parapet, and the flank parapet stands across the walk (finding 3). g156_in.jpg 620-1300, 210-500: the
         bridgehead's ramps stick up through the wall's parapet (finding 1). The wall runs through the inner
         half of each gatehouse (finding 1).
A2 PASS  nothing hides a bastion or a gate from the default eye.
A3 PASS  the wall stands on its own tiles of the line; the gatehouses and bastions on the line.
A4 PASS  one sun; the wall's faces are lit like the bastions', the gates' and the houses'.
A5 PASS  one family: the wall and bastions are in the bastion stone with the gates' block size. No salmon.
A6 PASS  the wall goes a block under the ground; nothing floats.
B4 FAIL  b45_in.jpg, b338_in.jpg: a wedge-shaped slot is open between each curtain and the bastion's gorge,
         up to 1.16 tiles wide at the inner face. On obtuse corners it is a hairline (b83_in.jpg) (finding 2).
B5 PASS  not touched by the change.
C1 FAIL  all four gates are sealed: the wall runs on through each gatehouse, with no way in (finding 1). There
         is a bastion on every ring corner that has a bastion placement; the sections line up except at the gorges.
C2 PASS  ships are on water; the piers start at the quay and run on posts into the water (v6/harbour.jpg).
C3 PASS  the crane, the crates and the sheds stand on the quay.
D  N/A
E1 PASS  the figures on the quay are about door height.
E2 FAIL  by the walk grid, not seen in a picture: the ground under the wall at each gate is walkable (the 2D
         passage, 5 tiles at each), so walkers will pass through the solid 3D wall there (finding 1).
E3 PASS
F2 PASS  no magenta and no placeholders. No console errors in any of my 19 pictures.
F3 PASS  the ships fly the Cross of Burgundy: a red saltire drawn in steps on white (c_flag.jpg).
G  N/A   these pictures have no interface.
```

**The stepped face points outward everywhere: PASS.**
- In `wallRings`, each normal takes its sign from the ring's winding. I checked it against every side of both rings (`geom.mjs`): ring 0's north side faces north, its east side east; ring 1's west side faces west.
- The pictures agree: `wall_s.jpg`, `b83_out.jpg`, `b45_out.jpg`, `g163_out.jpg`, `v6/wide.jpg`. Both rings face the harbour channel with their steps.

**The 1586 start: PASS.**
- `y1586.jpg`: no wall at turn 0, because `wall_runs` is `[[],[]]`.
- `piece1586.jpg`: the layer's own rampart piece and the stake line are unchanged.
- A built run ends in a clean stepped section (`p1586_run.jpg` 690-840, 55-160).

**Bastions at corners of different angles.**
- All 13 bastions give a convex pentagon whose faces step evenly (`geom.mjs` checks the plan and the top course), from the sharpest corners, (45,70) 81°, (338,279) 87°, (175,326) 101°, to the obtuse 127-175° ones.
- The near-straight corners give a shallow, blunt point, which reads well: (89,76) 161°, (83,345) 175°.
- No bastion stands on a reentrant corner. The three reentrant corners all have no bastion and are simply mitred: (155,266) 207°, (162,288) 199°, (243,148) 189°.
- What changes with the angle is the gorge slot (finding 2).

**The wall against the castle and the battery: N/A.**
- Neither touches the line.
- The castle stands at (327..341, 57..71).
- The battery stands on its own sand spit at (179..183, 331..334), off the corner bastion (`v6/battery.jpg`).

## Findings

1. **FAIL C1, E2, A1: the wall runs straight through all four gates.** Fix before merging.
   - Where:
     - `qa/g163_in.jpg`: puerta_alta (163,284) from inside. The wall's sheer inner face runs unbroken across the picture in front of the gatehouse.
     - `qa/g247_in.jpg` (247,149) and `qa/g186_in.jpg` (186,262): the gatehouse stands inside, against a continuous wall.
     - `qa/g156_in.jpg`: the bridgehead `boca_puente_obra` (156,262). The bridge to Getsemaní ends against the wall, and the bridgehead's ramps stick up through the parapet.
     - `v6/gate.jpg`: the same seen from outside.
   - Cause:
     - `wallLineGeometry` cuts a keep's footprint out of a side by testing the line against the rectangle.
     - Every gatehouse's footprint has one edge exactly on the line: `puerta_alta` c=162 against the line x=162, c=185 against x=185, r=148 against z=148; `boca_puente_obra` c=155 against x=155.
     - The sides there run along an axis, and the axis branch treats `o <= mn` as outside. So `lo = 1, hi = 0`, and nothing is cut (`logs/b3/qa/keeps.mjs`: NOT CUT for all four).
     - The ground under the wall at these four places is walkable in the grid (`computeWalk`), so people will walk through the stone.
   - Fix:
     - Cut the line at `MAP.gates` the way the 2D `drawWalls` finds them: the gate's projection `t` on the side, at a distance under 4 tiles. Cut a span of the gatehouse's width along the side (about ±1.5 tiles), and show the section at both ends as the passage's jambs.
     - Or widen the footprint test by the wall's half thickness and use strict inequalities.
     - The gatehouses sit half off the line: their edge is on it. Check that the jambs on the inner side do not show bare. Either centre the 3D gatehouse on the line, or let the section ends show as the passage walls.
     - Re-shoot the four gates from inside, and watch a walker go through one.

2. **FAIL B4: a slot is open between each curtain and its bastion's gorge.** Fix before merging.
   - Where:
     - `qa/b45_in.jpg` (crop `qa/c_b45_gorge.jpg`): the bastion at (45,70) from inside the city. Both curtains end in a slanting cut, and the ground shows between them and the gorge (left 720-900, 420-840; right 1110-1150, 480-850).
     - `qa/b338_in.jpg`: the same at (338,279) (crop `c_b338_gorge.jpg`).
     - `qa/b83_in.jpg`: thin light slits at the joints (660-690, 400-560 and 1095-1115, 580-730).
   - Size, from `geom.mjs`: the gap at the curtain's inner face is
     - 1.16 tiles at (45,70) and 1.03 at (338,279);
     - 0.80 at (175,326), 0.76 at (213,143), 0.73 to 0.76 at (50,337);
     - 0.4 to 0.5 at the 127-129° corners;
     - 0.01 to 0.15 at the obtuse ones, which show as hairlines.
   - Cause:
     - `at(u, t, y)` interpolates the two corner mitres along the side. A cut inside the side is therefore skewed: its inner end stands about `t·tan(turn/2)·(1-u)` from the flank plane, away from the bastion.
     - Its outer end is pushed the same distance into the bastion, where it is hidden.
     - At a `flush` end no section is drawn, so the slot is open.
   - Fix: square the end of a span cut inside a side.
     - Use the side's own normal `norm[i]` for the points at `u0 > 0` and `u1 < 1`.
     - Keep the mitres only at `u = 0` and `u = 1`, where a span reaches a corner.
     - The curtain then meets the flank plane at `G1` and `G2` exactly, as `bl.base[0]` and `bl.base[4]` do.

3. **FAIL A1: parapet tips poke through the bastion, and the flank parapet closes the walk.** Fix before merging.
   - Where:
     - `qa/b45_top.jpg`: two pale teeth (745-775, 690-720 and 1195-1225, 630-665); also `c_b45_gorge.jpg` (420-445, 150-200 of the crop).
     - `v6/bastion.jpg` (crop `qa/c_v6bastion_join.jpg`): a seam and a step in the far parapet, and a light sliver at the near flank.
     - A block-high parapet stands across each curtain's walk where it meets the bastion: `qa/b83_in.jpg` (660-840, 220-410 and 1075-1200, 430-560) and `qa/b45_out.jpg` (740-1030, 190-280).
   - Cause:
     - (a) Same skew as finding 2: the curtain's parapet runs 0.14 to 0.43 tiles into the bastion, past the flank parapet, which is one block (0.25) thick.
     - (b) The bastion's parapet is laid along the whole of both flanks (sides 0 and 3), from the gorge corner. Its stretch across the curtain closes the walk. In the concept the walk runs on onto the bastion's platform.
   - Fix:
     - (a) is fixed by fix 2.
     - (b) Start each flank parapet at the curtain's outer face: from `G1 + n1·half` out to the shoulder, and from `G2 + n2·half` likewise.
     - Leave the part across the curtain open, so the walk runs onto the platform.

4. **The grain breaks up on slanting faces, and seen along its length the stepped face reads as scales, not courses.** Should go in this pull request.
   - Where:
     - `qa/grain_w.jpg` (side (89,76)-(137,100), close up): stones of uneven length and thin slivers, such as 270-300, 260-310.
     - `qa/grain_e.jpg` (side (317,179)-(338,279)): the joints step sideways course by course.
     - `qa/reflex155.jpg` (crop `qa/c_reflex_face.jpg`): at stream distance the east face reads as a smeared, scaly slope.
     - Also `v6/bastion.jpg` (the upper-right curtain, 1150-1450, 0-400) and `qa/b89_out.jpg` (left curtain).
     - Head-on the face reads well: `wall_s.jpg`, the bastions' faces.
   - Cause:
     - The shader's stone is `floor(x / 2B)` by `floor(z / 2B)` in world axes. On a face at an angle both change along the face, so the stones come out of uneven length.
     - The narrow step tops (half a block deep) are grained too, in 2-block squares offset per course. At a grazing angle they merge with the step faces.
   - Fix:
     - For vertical faces (|n.y| < 0.5), take the stone's horizontal coordinate along the face: `dot(p.xz, normalize(vec2(-n.z, n.x)))`. Stones are then 2 blocks long on any face.
     - In `wallLineGeometry`, do not grain the step tops and parapet caps (pass 0 for `cap`). Each course then shows as one clean ledge line.

5. **The 1586 layer: a bastion under works is drawn finished.** Can follow; note it in the plan.
   - Where: `qa/p1586_cim.jpg`. I changed the map in my browser to `wall_runs [[0.60, 0.62]]` and added a `baluarte_alto` at (83,345) with `stage: "cimientos"`. That is how `c1600/map/ashes_view.py` stages wall art on a stretch under works.
   - What you see: the bastion stands at full height, with parapet, guns and sentry box, with no wall either side.
   - Cause:
     - `wallLineGeometry`, and the line branch of `buildBastion`, read `p.sprite` and never `p.stage`.
     - `/api/spectate/stages` has no `cimientos` family.
     - It was the same for the old box bastion, but it now stands in the wall's own courses on a line that is otherwise empty.
   - Fix:
     - At `cimientos`, draw only the bastion's first one or two courses (`k < 2`), with no parapet, guns or sentry box.
     - At `a_medio_alzar`, draw half the courses.

6. **The 1586 layer: once its stretch is built, the layer's rampart piece stands in front of the new wall.** Likely; confirm with a real built stretch.
   - Where: `qa/p1586_run.jpg`, with `wall_runs [[0.55, 0.62], [0.05, 0.10]]` set in my browser. The crenellated `muralla_alta` at (77..82, 349) stands about 4.5 tiles outside the new stepped wall (960-1420, 750-1080, against 700-1900, 60-1080). Two walls of different section stand side by side.
   - Cause:
     - `WALL_KEEP` keeps a `rampart` only to cut the line under it, and this piece is not on the line (`keeps.mjs`: more than 4 tiles off).
     - It shows at turn 0 with nothing built, so it does not follow the stretches.
   - Fix: once a run is drawn within about 6 tiles of a rampart placement, hide that placement, since it stands for that stretch in the 1586 picture. Or ask Daniel whether the piece goes once its stretch stands.

7. **The harbour is not yet brought to the concept.** The other half of B2; this commit does not touch it.
   - Pictures: `v6/harbour.jpg` and `v6/wide.jpg`, against `logs/b2/harbour_view.jpg`.
   - The sheds:
     - The concept has long open warehouses under gabled tile roofs on posts, in a row along the quay, with crates under them.
     - Ours are three short sheds (`tinglado`, 5x2 tiles) under flat two-tier slabs. They read as market stalls or tables: `harbour.jpg` 360-770, 620-960; 770-1110, 320-560; 1000-1280, 100-240.
   - The cargo:
     - The concept has dense piles of crates, barrels and sacks by the crane and the sheds.
     - Ours is five crates, three barrels and two sacks on the whole map, in single small stacks.
   - What passes:
     - the piers (on posts, from the quay into the water);
     - the crane;
     - the flags (Cross of Burgundy);
     - the quay, which is earth as approved, not cream. Its brown is darker than the town's earth and reads close to planking.
   - Fix:
     - Next cut: a longer `tinglado` under a gable in tile courses on posts, set along the quay, with cargo piles of three to six pieces by the sheds and crane.
     - Until then, say in the pull request and on the plan's B2 row (`docs/view/VISTA_PLAN.md`) that this is the wall half of B2.

## Observations

- OBSERVATION (code): the line-of-sight grid and the darkened-corner map do not see the wall.
  - `buildSight` and `buildCornerMap` read `boxes`, and the wall is its own mesh. The bastions on the line left `boxes` too.
  - So the follow camera does not know that a figure behind the wall (1.75 tiles high) is hidden.
  - The ground at the wall's foot does not get the darkening that every house's foot gets.
  - Fix: push coarse, undrawn boxes along each run, a tile at a time and `nc·B` high, into what those two read.
- OBSERVATION `qa/b45_top.jpg`, `qa/b89_out.jpg`: the guns point along the nearer map axis, not out through their face. On a face at about 45° they aim at the parapet's corner. This is fine at stream distance.
- OBSERVATION `qa/b45_out.jpg`, `qa/b89_out.jpg`: `garitaAt` puts the sentry box's slits on +x and +z only. On the bastions that point north or west, the side toward the sea is blank. The concept's sentry box looks out.
- OBSERVATION, for Daniel:
  - `concept_harbour.about` says the map's 1600 layer "has bastions and short stretches". The 1600 layer draws the full rings, as the 2D view does.
  - The 1586 layer's own record (`studio/maps/cartagena_real.ashes.json`, `wall`) dates the stone works from 1609.
  - Not this change's doing, but the picture of 1600 now shows a finished stone wall.

## Recheck

*2026-12-21, same reviewer, at `4b01d1d` ("the wall's studio QA fixes; the quay sheds under a gable"). Read: the diff `905068f..4b01d1d` (`static/vista3d/main.js`, `studio/voxels.json`). I re-shot my own views into `logs/b3/qa/r1/`, with the same eye positions as the first round, against port 5001. I added three views of the gates from outside (`g247_out`, `g186_out`, `g156_out`) and one of a shed close up (`shed`). The coordinator's `logs/b3/v7/` was not needed to decide anything. `node --check static/vista3d/main.js`: passes. No console errors in any of the 19 pictures.*

**VERDICT: SHIP WITH FIXES (R1).** Findings 1 to 4 are fixed. R1 is a small change to the gate cut; the gorges need no further re-check. Findings 5 and 6 are deferred by the coordinator and are to be named in the pull request. Finding 7 is fixed in part, and the rest is left for Daniel.

Each finding:

- **1, the gates: FIXED.** All four gates are open: the wall is cut and the section shows as jambs either side.
  - From inside, the back of the gatehouse and its arch show through the cut: `r1/g163_in.jpg`, `r1/g156_in.jpg`.
  - From outside: `r1/g247_out.jpg`, `r1/g186_out.jpg` (a walker on the road coming in), `r1/g156_out.jpg` (the bridgehead stands in the gap, and the ramps no longer pierce the parapet).
  - Outside `r1/g163_out.jpg` and inside `r1/g247_in.jpg` and `r1/g186_in.jpg`, the gatehouse stands across the opening, as intended.
  - What remains is R1.
- **2, the gorge slots: FIXED.** The curtains meet the gorge square and close, and the walks run onto the bastion's platform: `r1/b45_in.jpg`, `r1/b338_in.jpg`. The hairline slits at the obtuse corners are gone (`r1/b83_in.jpg`).
- **3, the parapets: FIXED.** No teeth show (`r1/b45_top.jpg`). The flank parapets start at the curtain's parapet, and the walk is open (`r1/b45_out.jpg`, `r1/b83_in.jpg`).
- **4, the grain: FIXED.**
  - On the slanting side the stones are now two blocks long, in an even running bond with no slivers (`r1/grain_w.jpg`).
  - Seen along its length, the east face reads as fine coursed streaks rather than scales (`r1/c_reflex_compare.jpg`: before on the left, after on the right).
  - The step tops and caps are plain.
- **The sentry box: FIXED** (an observation in the first round). It now has slits on all four sides, so the bastions pointing north and west look out to sea (`r1/b45_out.jpg`).
- **5 and 6, the 1586 layer while the wall is being built: DEFERRED.** This change does not touch them. Re-test them with `logs/b3/qa/shots.mjs` and `MAPPATCH` when they are taken up.
- **7, the harbour: IN PART.**
  - The sheds now stand under a stepped gable instead of four slopes (`r1/shed.jpg`, `r1/harbour.jpg`). The roof reads as one block family with the town's roofs.
  - They are still short, and the cargo is still sparse. That is the map's data, left for Daniel as stated.

### New findings

R1. **The gate cut is narrower than the walkable passage, and centred half a tile off.** A small fix for this pull request.
   - Where: the bridgehead (156,262) and puerta_alta (163,284). `logs/b3/qa/walkcut.mjs` applies `computeWalk`'s rule and the new cut. It finds four walkable cells at each of these gates whose centres still lie under the standing jambs: (154,260), (155,260), (154,264), (155,264) and (161,282), (162,282), (161,286), (162,286).
   - What happens: a walker on the outer rows of the passage goes through the end of the wall.
   - Cause:
     - The cut is `MAP.gates` point + 0.5, ±1.5 tiles: 3 tiles wide, centred on 262.5 and 284.5.
     - The passage there is the gatehouse's footprint plus the walkable tile beyond it: 5 rows, from 260 to 264 and from 282 to 286.
     - The gates at (247,149) and (186,262) have no such cells.
   - Fix: cut across the gatehouse's footprint along the side (its extent ± half a tile), not around the gate point. Or set `gate_half` to 2.5 and centre the cut on the footprint's centre. Then re-run `walkcut.mjs`: it should list no cell at a gate.

R2. **The two new numbers are not in the data.** A minor fix, in the same pull request.
   - `wallLineGeometry` reads `S.W.gate_half` (default 1.5), but `props.bastion.line` in `studio/voxels.json` does not have it.
   - The 2.5-tile reach that decides whether a gate is "on" a side is a literal in the code.
   - The line's `about` does not mention gates.
   - Fix: add both numbers to `props.bastion.line`, and a sentence on gates to its `about`.

- OBSERVATION: the walk grid along the diagonal sides lets walkers brush the wall's foot.
  - The 2D wall tiles step diagonally along the slanting sides, but the 3D wall follows the line.
  - `walkcut.mjs` finds 121 more walkable cells whose centres lie within a tile of the line, mostly along the sides (175,326)-(129,352) and (129,352)-(83,345).
  - These run along the wall's foot, not through it, so a walker there brushes the lowest steps. This comes from the ground grid, not from this change.

## R1 and R2 done
- R1: `gate_half` is now 2.5 tiles, so the wall is open across all five walkable rows at each gate. QA's walk check, rerun at 2.5, finds no walkable cell at a gate under standing wall. The 113 cells it still lists lie along the diagonal sides (the observation above, from the ground grid).
- R2: `gate_half` and `gate_reach` are in `props.bastion.line`, and the line's `about` now has a sentence on gates.
