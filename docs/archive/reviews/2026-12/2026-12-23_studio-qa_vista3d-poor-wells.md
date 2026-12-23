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

## Re-check at `d030fbd`

*2026-12-23, the same reviewer.*

**What I reviewed**
- The fix commit (`git show d030fbd`: `hammockAt`, `hutWell`'s water, `props.hut.well` and `props.hut.hammock`).
- 12 fresh pictures and 7 crops of my own in `logs/poor_qa/re/`, shot from the same places and angles as the first round, against port 5003, `season=dry&rain=0`. `allham_d18.jpg` uses the same patch as before (`plant_share` 0, `well_share` 0).
- The drawn boxes over all 30 well and hammock plots, read again (`logs/poor_qa/boxes_d030fbd.json`) and checked with `clash.cjs` against the parent of `7725d44`.
- No picture logged a console error. The city still holds 28,040 boxes, so the fix adds none.

**VERDICT: SHIP WITH FIXES.** Findings 2 and 3 are fixed. Finding 1 is half fixed: the hammock now hangs over the fence between two posts, but its pieces float apart. Fix finding 4 before merging.

### The findings, one by one
1. **Hammock reading: PARTLY FIXED.**
   - The posts are now picket-thick and stand clear above the fence. The hammock hangs over the pickets, and from the street it shows as a cloth slung between two posts with a sag (`re/ham90_low.jpg` 600-1180, 100-360).
   - From the plaza distance it reads as something hung between two posts, no longer as a rolled paper (`re/c_plaza_ham.jpg`). In the patched view every hammock shows over its fence (`re/allham_d18.jpg` 1160-1240, 780-860, and 1110-1150, 280-310).
   - What is still wrong is finding 4.
2. **Back post in the fence: FIXED.**
   - On all 18 hammock huts the only box the hammock cuts is the 0.015-tile yard plane it stands on (`clash.cjs`).
   - The back post now clears the nearest picket by 0.025 tile (hut 117,181: post 118.45-118.575, 181.238-181.363 against picket 118.379-118.504, 181.088-181.213). In `re/ham_top.jpg` 1030-1110, 50-400 it stands on its own beside the back fence.
3. **Well water: FIXED.**
   - The mouth is dark and sits below the rim, so it reads as a shaft, not a basin (`re/c_well_close.jpg`).
   - At night it is the darkest part of the curb, no longer the one strong colour in the yard (`re/c_night_water.jpg`).
   - From the plaza it is still a well (`re/c_plaza_well.jpg`).

### New finding
4. **FAIL A6: the hammock's pieces float apart in mid-air, like a broken staircase.**
   - Where:
     - `re/c_ham_close.jpg` (from `re/ham117b_d4.jpg` 1050-1400, 300-580): the yellow end band hangs in the air by the back post, and below it are two separate white slabs. Nothing joins them.
     - `re/ham_side.jpg` 770-1150, 250-430 (bohío 117,181 from the east): two yellow tabs high at the posts and white slabs lower down, with gaps between them.
     - `re/ham90_low.jpg` 740-1080, 220-380: the blue tabs float apart from the white cloth.
     - `re/ham_top.jpg` 870-1080, 210-510: from above, three separate plates stacked at different heights.
     - At street distance (`re/c_ham_d6.jpg`) it can just be seen. From d18 on it cannot.
   - Cause: the sag grew from 0.45 to 1 block and the ends rose, but the cloth is still six flat slabs 0.1 block thick, each at its own height. The steps between them are now larger than the slabs are thick. Boxes of hut 117,181:
     - end band 0.510-0.535 tile, next segment 0.398-0.423: a 0.087-tile gap;
     - second segment's bottom 0.398, middle segment's top 0.359: a 0.039-tile gap;
     - in plan the segments meet end to end, so from the side and at a slant you look through the gaps.
   - Fix, either:
     - make each segment reach down to the next one toward the middle: its box runs from the lower neighbour's top minus 0.1 block up to its own top. The ends then become short hanging blocks, which reads like gathered cloth;
     - or use more segments (10 to 12), each at least as thick as the largest step.

     Either way the cords should meet the end band, as they do now.

### Observation (not blocking)
- **The front post and the side window:** the hammock's front post, now thick and 2.9 blocks high, stands in front of the hut's side window from the default eye (`re/ham90_d6.jpg` 1030-1080, 420-620; `re/ham90_low.jpg` 610-720, 135-600). It reads as a post before a window, not a clip.

## Second re-check at `65e7d9d`

*2026-12-23, the same reviewer. Finding 4 only, and anything new.*

**What I reviewed**
- The fix commit: `git show 65e7d9d`, `hammockAt` (8 segments, each hanging down to its neighbour toward the middle).
- 8 fresh pictures and 4 crops of my own in `logs/poor_qa/re2/`, from the same places and angles as before, against port 5003, `season=dry&rain=0`. `allham_d18.jpg` uses the same patch as before.
- The drawn boxes over all 18 hammock plots (`logs/poor_qa/boxes_65e7d9d.json`), checked with `clash.cjs` and with `logs/poor_qa/gaps.cjs`. `gaps.cjs` lists each hammock's cloth segments in order along it and measures the gap, in height and along it, between neighbours.
- No picture logged a console error.

**VERDICT: SHIP.** Finding 4 is fixed. Nothing new blocks.

### Finding 4: FIXED
- **Numbers:**
  - On all 18 hammocks, each of the 8 segments meets its neighbours end to end along the hammock, and overlaps their heights by 0.1 block (0.025 tile). The largest gap found is 0, in height and along.
  - Hut 117,181 runs from the ends at 0.436-0.551 tile down to the middle at 0.330-0.355 tile.
  - The cords (0.536-0.600) reach into the end bands (top 0.551).
  - The only box the hammock cuts is still the 0.015-tile yard plane it stands on.
- **Pictures:**
  - `re2/ham_side.jpg` 770-1160, 230-430: from the east it is one unbroken sling hung from the two posts by short cords. It dips to its lowest at the middle, with gathered coloured ends.
  - `re2/ham90_low.jpg` 720-1090, 200-390: the same from the street, over the fence.
  - `re2/c_ham_close.jpg` and `re2/c_ham_d6.jpg` (from `re2/ham117b_d4.jpg` and `re2/ham90_d6.jpg`): a continuous trough of cloth stepped in blocks, which is the kit's way of drawing a curve. The end bands read as cloth bunched at the cords.
  - `re2/ham_top.jpg` 860-1090, 160-530: from above, a hollow sling between the posts, no longer a mat or separate plates.
  - `re2/c_plaza_ham.jpg` (plaza distance) and `re2/c_allham.jpg` (from `re2/allham_d18.jpg` 1140-1290, 760-900): a small white sling between two posts. It reads as a hammock as far as anything that size can.
  - At night it reads pale grey-blue and unbroken (`re2/night_ham90.jpg` 1080-1210, 390-520).

### Observations (not blocking)
- **Box count:** the two extra segments add 36 boxes. The city now holds 28,076 boxes, so the change as a whole adds 336.
- **The end bands:** they are now short blocks about as tall as they are wide (0.115 tile by 0.11). From the default eye they read a little like small cubes at each end (`re2/c_ham_d6.jpg`, the blue ends). They read as gathered cloth, as intended. A band a shade nearer the cloth's colour, or only on the inner segment, would soften them, but this is taste.
- **Unchanged from the first re-check:** the front post still stands before the side window from the default eye.
