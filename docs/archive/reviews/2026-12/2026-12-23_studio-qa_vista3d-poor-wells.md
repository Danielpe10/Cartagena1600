# Studio QA: wells and hammocks in the bohío's side yard (Vista 3D, plan B2, poor housing)

*2026-12-23. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Branch `vista-3d-o` at `7725d44` (worktree `c16-vista-3d`).*

**What I reviewed**
- The change: `git show 7725d44`, which adds `hutWell` and `hammockAt` to `buildHut` and `props.hut.well_share`, `well` and `hammock` to `studio/voxels.json`.
- The approved concept `art_raw/concept/poor_concept_1.jpg`, with `concept_poor.approved_for`.
- The previous review, `2026-12-21_studio-qa_vista3d-poor-b2.md`.
- 26 pictures of my own and 8 enlarged crops (`c_*.jpg`) in `logs/poor_qa/`. All are 1920x1080, `season=dry&rain=0`, taken against the running 1586 start on port 5003, with bars and names hidden.
- Night is `day=0.95` and dusk is `day=0.8`.
- `allwells_d18.jpg` and `allham_d18.jpg` were shot with the look data patched in that browser only. `allwells` has `plant_share` 0 and `well_share` 1; `allham` has `plant_share` 0 and `well_share` 0.

**How I checked the geometry**
- I read the drawn boxes over all 30 well and hammock plots with the page's own `__boxesIn` (`logs/poor_qa/probe.mjs`). I did it twice: once with this commit's page script and once with its parent's (`boxes_new.json`, `boxes_old.json`).
- `logs/poor_qa/clash.cjs` lists every box the change adds that cuts into another.
- `logs/poor_qa/classify.cjs` works out from `buildHut`'s own bits which hut draws which prop.
- Coordinates are pixels of the 1920x1080 pictures (x range, y range). Map places are the plot's tile (column, row).
- No picture logged a console error.

Filed as returned. Nothing here has been fixed.

**VERDICT: SHIP WITH FIXES.** Fix 1 and 2 before merging. Fix 3 should go in the same pull request, but it can follow.

**What I counted**
- 91 inhabited hut plots have a side yard.
- 61 draw a plant, 12 a well and 18 a hammock.
- The two `choza_larga` have no side yard, so they draw none.
- Every 2x2 plot is deep enough for the hammock, so none is skipped.

**The well works**
- At street distance it reads as a well at once: a grey stone curb with water in it, two posts, a windlass and a small plank roof (`well147_d6.jpg` 1080-1260, 320-560; `well110_low.jpg` 800-1190, 60-420).
- It keeps to the concept's yard well.
- From the plaza distance it shrinks to a small frame with a fleck of blue (`c_plaza_well.jpg`). It still reads as a well there, though less clearly than the town's tile-roofed public wells in the street (`plaza_d34.jpg` 230-360, 400-670).
- At night it stays dark, which is right.

**The hammock does not work**
- It hangs below the picket tops, so from the street the fence hides it.
- From above it reads as a flat white mat or stretcher.
- One of its posts cuts into the back fence.

## Checklist

```
A1 PASS  nothing of a well or a hammock leaves its own plot or reaches a neighbour. Every added box lies
         inside the hut's side yard, between the hut's east wall and the side fence.
A2 PASS  for the change. OBSERVATION 3: the side yard is often hidden by the house next door.
A3 PASS  wells and hammocks stand on the swept yard. Their only overlap with it is the 0.015-tile yard plane.
A4 PASS  one sun.
A5 PASS  the same block, the same wood and stone colours as the town.
A6 FAIL  a hammock's back post cuts into a picket of the back fence on all 18 hammock huts (finding 2).
         Nothing floats: the well's posts stand on its curb and the hammock's posts on the ground.
         The well's roof clears the hut's eave by a hair (observation 1).
E1 PASS  the well's curb comes to a person's knee and its roof to their head (scale_well110.jpg).
         The hammock is 2.7 blocks long against the people's 2 to 3: a person would fit.
F2 PASS  no magenta, no placeholders.
F3 PASS  nothing out of period. A cotton hammock in a Cartagena yard is right for 1586.
Night PASS  the hammock's cloth reads pale grey in the moonlight and nothing new glows
         (night_ham90.jpg, night_d18.jpg). The well's water is the one strong colour (finding 3).
Look against the concept: well PASS; hammock FAIL (finding 1).
B, C, D, G  N/A
```

## Findings

1. **FAIL (look against the concept): the hammock does not read as a hammock. It hangs below the fence and lies flat like a mat.**
   - Where:
     - `ham_top.jpg` 830-1110, 270-610 (bohío 117,181 from above): a flat white slab with two flat yellow plates at its ends. It reads as a stretcher or a sleeping mat on the ground, not a hammock. No sag shows from above.
     - `ham_side.jpg` 760-1230, 350-490 (the same hut from the east, at the fence): the cloth sits below the picket tops. All that shows is a white strip between the pickets with a yellow tab at each end.
     - `ham90_low.jpg` 770-1120, 380-440 (bohío 90,192, low from the south-east): a white and blue sliver behind the pickets. From a person's height it cannot be told for anything.
     - `ham90_d6.jpg` 1060-1230, 430-560 and `c_ham_close.jpg` (from `ham117b_d4.jpg`) at street distance: a small white bed with coloured ends, laid between pickets.
     - `c_plaza_ham.jpg` (from `plaza_d34.jpg` 880-1050, 540-690) from the plaza distance: a white fleck that reads as a rolled paper. `mid_d18.jpg` 1170-1230, 810-860 is the same.
   - Cause, in numbers from `boxes_new.json` (hut 125,131 and 96,191):
     - The cloth hangs 0.20 to 0.34 tile above the ground. The pickets stand 0.39 to 0.49 tile (1.75 blocks ±0.2), so the whole hammock is below the fence line.
     - The posts are 0.075 tile square and 0.5 tile high. The pickets are 0.125 tile square and up to 0.49 high. So the posts are thinner than the pickets and no taller, and they vanish among them (`ham_top.jpg` 800-880, 540-760, the near post).
     - The six segments are flat slabs stepped by 0.03 to 0.05 tile. The sag shows only from the side, and the fence hides that side.
     - The end bands are as wide as the cloth (0.2 tile). They read as handles or plates, not gathered ends.
   - The concept (`poor_concept_1.jpg`, lower left and centre right): the hammock is slung from the tops of two thick posts. Its ends gather into the cords and its belly dips low, so the curve reads against the yard over the fence.
   - Fix:
     - Posts at least as thick as a picket (half a block) and 2.75 to 3 blocks high.
     - Tie the ends at about 2.25 to 2.5 blocks, so they show above the fence, and keep a sag of about a block.
     - Narrow the first and last segments towards the cord, about half the cloth's width, so the ends read as gathered.
     - The coloured band can stay, as a stripe on the cloth.
     - It all lives in `props.hut.hammock` (`posts`, `ends`, `sag`), plus a width for the end segments.

2. **FAIL A6: on every hammock hut, the hammock's back post stands inside a picket of the back fence.**
   - Where:
     - `ham_top.jpg` 1025-1120, 140-300: two posts fused at the back fence, one standing in the other.
     - `ham_side.jpg` 1210-1300, 220-580: the cluster of posts at the back corner.
   - Cause:
     - On a 2x2 plot the back post spans v 0.1375 to 0.2125 tile (`va = v0 + 0.3B`) at u 1.425 to 1.5.
     - The back fence's picket at u 1.392 spans 1.3296 to 1.4546 by v 0.0375 to 0.1625.
     - So they overlap by 0.029 x 0.025 tile through the picket's full height. Boxes of hut 125,131: post 126.475-126.55, 131.188-131.263 against picket 126.379-126.504, 131.088-131.213.
     - All 18 hammock huts are 2x2, so it happens on all 18 (`clash.cjs`).
   - Fix: start the hammock half a block further in (`va = v0 + 0.5B`, which clears the fence's 0.1625). Or move `pu` off the picket's u. With finding 1's thicker post, check the clearance again.

3. **FAIL (look against the concept), small: the well is full to the brim with bright blue water, so it reads as a basin.**
   - Where:
     - `c_well_close.jpg` (from `well147_d6.jpg` 1020-1300, 300-560): a flat sky-blue square filling the curb.
     - `well106_d6.jpg` 1130-1210, 460-520: the same.
     - At night, `c_night_water.jpg` (from `night_well110.jpg`): the water is the one strong colour in the yard. It is not a light, but it is the first thing the eye finds.
   - Cause: the water's top is 0.85 of a block in a curb one block high (0.212 against 0.25 tile), in `#3f8fb8`.
   - The concept's wells (centre and lower centre) show a dark mouth: the water is down a shaft.
   - Fix: drop the water to about a third of a block and give it a deep, darker blue. Or set a dark inner lining a quarter block below the rim, with the water under it.

## Observations

1. **The well's roof and the hut's eave:**
   - On hipped huts with walls 3 blocks high (105,175, 129,217 and 219,287), the top of the well roof's lower slab (0.738 tile) passes 0.012 tile under the eave's lowest course (0.75 tile).
   - The two overlap by 0.006 tile in plan.
   - They do not cut, but from the default eye the well roof seems to be tucked into the eave (`well106_d6.jpg` 1080-1260, 320-400).
   - A well a quarter block further from the wall would show a gap.
2. **Window and shutter:**
   - The well stands in front of the hut's side window. The window's open shutter comes within 0.008 tile of the curb in plan and 0.06 tile above it.
   - From the default eye, the well's post and roof cross the window. This makes a tangle of shutter, post and plank (`scale_well110.jpg` 1075-1260, 200-560).
   - It reads, but a well moved toward the back fence would leave the window clear.
3. **Hidden side yards:**
   - The side yard is always on the east. 7 of the 12 well huts and 7 of the 18 hammock huts have a house standing just east of it.
   - From the default eye that house hides the prop. Examples are bohío 96,191 (`ham97_d6.jpg` 1050-1250, 420-600) and 118,169 (`scale_ham118.jpg` 1100-1250, 420-560).
   - The map put them there, and it was so for the plants too. But it is worth knowing, because the change lives entirely in that yard.
4. **Cost:**
   - The change adds 300 boxes, not 129. The city holds 27,740 boxes at the parent and 28,040 at `7725d44` (`probe.mjs`, read with each commit's page script): 12 wells and 18 hammocks of 10 boxes each.
   - The 28,040 in the brief is right, so the 129 is a miscount. It is about 1 % more boxes, which does not matter for the frame, but the figure in the PR should be corrected.
5. **People's scale (not this change):** the town's people stand taller than the bohío's door, with their heads at the eave (`scale_well110.jpg` 800-990, 300-740). Against them the well is small; against the door and the hut it is right.
6. **Well and hearth together:** on bohío 147,203, the well and the hearth's lean-to stand in one yard (`well147_d6.jpg`). It is busy but clear, and nothing touches.
7. **The hammock at night:** it reads pale and soft in the moonlight (`night_ham90.jpg` 1060-1230, 430-560). If finding 1 raises it over the fence, it will be one of the few things in the poor quarter that read after dark.
