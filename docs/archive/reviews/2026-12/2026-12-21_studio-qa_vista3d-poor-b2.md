# Studio QA: the poor quarter's bohío (Vista 3D, plan B2, poor housing's second cut)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Branch `vista-3d-poor` at `182e8b7` (worktree `c16-vista-3d`). Reviewed: the change (`git show 182e8b7`: `buildHut` in `static/vista3d/main.js`, the split rule and `props.hut` in `studio/voxels.json`); the approved concept `logs/b2/poor_view.jpg` and `concept_poor.approved_for`; the before pictures `logs/b4/ref/` and the maker's `logs/b4/v1/`, `logs/b4/v2/`; and 20 pictures of my own in `logs/b4/qa/` (four enlarged crops, `c_*.jpg`), all 1920x1080, `season=dry&rain=0`, against the running 1586 start on port 5003 (Daniel's ruling of 2026-12-21: the only start that counts). My pictures use `logs/b4/qa/shots.mjs`, a copy of `logs/b2/refs.mjs` that lets `day=` through (the original puts `day=0.4` first, and the page reads the first). The geometry was checked with numbers: the drawn boxes over five hut plots read with the page's own `__boxesIn` (`logs/b4/qa/probe.mjs`, `boxes.json`), and the hash draws of all 61 inhabited huts worked out from `buildHut`'s own bits. Coordinates are pixels of the 1920x1080 pictures (x range, y range); map places are tile (column, row). `tests/view/test_voxel_kit.py` and `test_ashes_view.py`: 21 passed. No console errors in any picture. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP WITH FIXES.** Fix 1 to 4 before merging; they are small geometry changes in `buildHut`, and each shows on most huts at the default zoom. Fix 5 (night) should go in the same pull request. 6 and 7 can follow as a third cut, but should be noted in the plan.

The direction is right, and it is a big step from the box under a stepped lid (`ref/q1.jpg` against `qa/hut72.jpg`).
- At street zoom a bohío reads as a one-room hut under a tall straw roof, with a low dark door under a lintel, a window with an open shutter, a swept yard and a stake fence (`qa/hut72.jpg`, `qa/rancho.jpg`, `v2/q4.jpg`).
- Cane huts show their upright canes in light and dark strips (`qa/choza.jpg` left, `qa/row258.jpg` left). Daub huts are plain earth.
- From the wide view the quarter now reads as a quarter of huts, not of sheds (`qa/wide.jpg`, `qa/quarter.jpg`).
- It keeps to `approved_for`: no lime-green houses, no square bales, no fence finer than a block.

What keeps it from SHIP:
- the yard's things collide with the hut, with each other and with the fence;
- the fence does not close the yard;
- the hearth, the concept's chief prop, cannot be seen as a fire by day or by night.

## Checklist

```
A1 PASS  nothing of a hut reaches a neighbour's building. Between two huts side by side the side fence stands
         0.16 tile from the next hut's wall (105,258 / 107,258, boxes.json). Houses next to a hut stand in
         on the shared side, as B4 made them (89,198 with casa_balcon 91,198: 0.35 tile clear).
A2 PASS  for the change. OBSERVATION: bohio (59,235) is mostly behind the casona (61,234) from the default eye
         (row235.jpg 470-560, 20-200). The map put it there, and the old box was hidden the same way.
A3 PASS  all 61 inhabited hut plots stand on block ground, grass or field, none on a street or road tile (checked
         against the map's tiles). The yards stop at the plot line. The plantain leaf crosses it by 0.06 tile
         and touches nothing.
A4 PASS  one sun.
A5 PASS  one family with the town: the same block, the town's thatch colour, earth walls.
A6 FAIL  nothing floats, but things cut through each other inside the plot: the plants through the wall and
         roof (finding 1), the hen into the hearth and the lean-to through the front window (finding 2),
         the fence rails through each other at the corner (finding 3).
B1 PASS  the swept yard is a surface of its own on grass (hut72.jpg). On town earth it is nearly the ground's
         colour (henfire86.jpg), which is fine.
B3 PASS
E1 PASS  the hen is about a third of the door's height; the pots come to the knee.
F2 PASS  no magenta, no placeholders.
F3 PASS  nothing out of period.
Stages PASS  en_obra, chamuscada and en_ruinas bohíos still draw as the works, the burnt shell and the ruin of
         their own rules: obra240.jpg, stages289.jpg, stages339.jpg, ruinas.jpg. Every hut sprite maps to
         obra_/chamuscada_/ruina_bohio in /api/spectate/stages, and chamuscada_bohio keeps the old rule.
         The four descuidada huts draw as whole huts, as before, where they drew as the whole box
         (stages289.jpg 610-890, 430-920, bohio 62,289).
C, D, G  N/A
```

## Findings

1. **FAIL A6: the plant in the side yard grows through the hut.**
   - Where:
     - `qa/c_leaf.jpg` (from `qa/henfire60.jpg` 1200-1650, 200-520), bohio (60,216): the plantain's cross-leaf runs through the side wall over the window, and out over the fence.
     - `qa/hut72.jpg` 1130-1260, 300-390: the papaya's crown sits in the gable and the thatch.
     - `qa/row258.jpg` 1150-1200, 360-390 and `qa/row235.jpg` 1010-1040, 395-415: a green leaf sticks out between two roofs.
     - `qa/row235.jpg` 1700-1780, 730-790: the plantain leaf crosses the fence onto the grass.
   - Cause:
     - The side yard is 1.6 blocks wide, and 1.1 blocks inside its fence (u 1.5 to 1.775 on a 2x2).
     - The papaya's leaves reach 1.2 blocks each way and the plantain's 1.5 blocks, from the middle of that strip.
     - So every plant pierces the wall. Boxes: plantain leaf x 61.31-62.06 against the wall at 61.55, y 0.625-0.69, under the eave. Papaya leaf x 87.39-87.69 against the roof at 87.55, y 1.0-1.075, inside the roof's second course.
     - The plantain's lower leaf also crosses the side window (window y 0.31-0.56, leaf y 0.55-0.61).
     - It happens on 41 of the 61 huts, whichever plant they have.
   - Fix: give the plant room, or keep it off the wall. Either:
     - make `side_yard` 3 and cut the leaves on the wall side to what is free (`u1 - pu`);
     - or stand the plant in the front yard's far corner, clear of the hearth and the hen.

     Keep it off the window's height span.

2. **FAIL A6: the hearth sits over the front window and behind the fence, and the hen stands in it.**
   - Where:
     - `qa/c_henfire.jpg` (from `qa/henfire86.jpg`), bohio (86,240): the dark square under the lean-to is the house's front window, not a fire. The white hen stands in the grey hearth stones.
     - `qa/c_hearth.jpg` (from `qa/fire91.jpg`), bohio (91,175), seen low from the front: the stones and the ember are hidden behind the front stakes. All that shows is a straw slab on two posts in front of a window.
     - `qa/henfire60.jpg` 980-1050, 540-600: the hen is in the hearth again.
   - Cause:
     - A 2x2 hut is 5.75 blocks long, so the front gets a second window at `u1 - 2B`.
     - The hearth's lean-to is also placed at `fu = u1 - 2B`. Its slab (y 0.50-0.575) cuts through the window's top (window y 0.31-0.56; boxes at 87.05-87.30, z 241.30).
     - The stones (0.4 block) and the ember (0.6 block high) stand behind stakes 1.25 to 1.75 blocks high, so from the default eye the fire never shows.
     - The hen is always at `ud + 3.4B, W - 1.6B`. That is inside the stone ring (hen body x 87.21-87.36, z 241.55-241.65; stones to z 241.60, y to 0.10). It happens on 6 of the 61 huts: (60,216), (85,218), (86,240), (59,328), (125,338), (140,334).
   - Fix:
     - Do not put the second front window where the hearth goes (or move the hearth to the other end of the front).
     - Raise the fire so it shows over the stakes: a stone ring 1 block high, the ember on top, and a pot over it. Or lower the stakes in front of the hearth.
     - Place the hen clear of the hearth's footprint when there is one.
     - The concept's fire is a lit orange core under a lean-to; it should be the first thing one sees in the yard.

3. **FAIL A6: the fence's two rails cross in the air at its front corner, with no post, on every hut.**
   - Where:
     - `qa/c_corner.jpg` (from `qa/hut72.jpg` 820-1100, 580-800): a dark "+" at the corner nearest the camera.
     - The same "+" at `qa/henfire86.jpg` 1090-1160, 680-740, `qa/fire91.jpg` 1290-1370, 580-640 and `qa/nightclose.jpg` 1160-1210, 850-900.
   - Cause:
     - The front stakes stop at u = L - 0.75B and the side stakes at v = L - 0.75B, so no stake stands at the corner.
     - The front rail runs to u = L and the side rail to v = W, so each pokes past the other (front rail to x 87.95 against the side rail at 87.85-87.91).
     - The front rail also starts at `gap[1]` = 0.625, half a block before the first stake after the gate. A stub sticks into the gateway (`qa/henfire86.jpg` 750-800, 460-490).
   - Fix:
     - Put a corner stake at (L - 0.5B, W - 0.5B).
     - End both rails at it.
     - Start the front rail at the first stake after the gate.

4. **FAIL (look against the concept, `approved_for`: "fenced yards"): the yard is fenced on two sides only.**
   - Where:
     - `qa/west258.jpg` 1030-1090, 590-700: from the west, the front yard of (107,258) is open along its whole left side, past one corner stake.
     - `qa/hut72.jpg` 620-700, 440-560: one stake stands at the front-left corner, and nothing runs back from it to the house.
     - `qa/back235.jpg`: from the north no hut has a fence at all, and the side yards are open at the back.
   - Cause: `buildHut` lays stakes along v = W (front) and u = L (side) only.
     - The front yard's u = 0 side is open from the hut wall to the corner: 0.53 tile, two blocks.
     - The side yard's back end is open: 0.28 tile.
     - The camera can be swung round, so a stream will show these from other sides.
   - Fix: close both:
     - a short run of stakes from (0, v1) to (0, W) on the front yard's left;
     - and from (u1, 0) to (L, 0) at the side yard's back.

     That is five or six more stakes a hut. In the concept every yard is closed, with one gap at the door.

5. **FAIL (night): the hearths do not glow; the poor quarter is black at night.**
   - Where:
     - `qa/night.jpg` (day=0.95): the casas have lit windows and pools of lamplight; the huts have none.
     - `qa/nightfire.jpg`: bohio (91,175) has a hearth, and it is invisible.
   - Cause: the ember is an ordinary coloured box (`P.ember`). It is lit by the sun like the stakes, so it goes dark with them. Only `lamp(...)` boxes glow.
   - Fix:
     - Make the ember a `lamp(...)` box (salted by the hut's hash, as the house windows are), so the 28 huts with a hearth show a small fire after dusk.
     - Optionally, a dim lamp in the doorway of the huts with someone home (`lit_share`). The 4 descuidada huts count as home (`buildPlacements`); the stage huts do not.
     - Check that the glow is not hidden by the stakes (finding 2).

6. **FAIL (variety): every hut is the same hut turned the same way.**
   - Where: `qa/wide.jpg`, `qa/quarter.jpg`, `qa/row235.jpg`, `v2/q3.jpg`.
     - Every bohío shows the door at the left of the south face, the window on the east face, the yard in front and to the east, and the same roof.
     - Only the small props differ (pot, plant, hen, hearth).
     - Down a street (`row235.jpg` 860-1260, 210-640) the huts read as one stamp repeated.
   - Cause:
     - The layout is fixed in `lay(p, 0.05)`, which never flips.
     - The thatch takes only `jit` (±0.03). `buildHouse` gives each roof a tone from `kit.roof_tones`; `buildHut` does not.
     - The walls are always 3 blocks.
   - Fix, all by the hut's hash:
     - mirror along u, so the door and the side yard sit at either end;
     - take a roof tone from `kit.roof_tones`;
     - let some huts have walls 4 blocks high, or a ridge one block lower.

     The concept's huts differ in size and in which way they face.

7. **FAIL (look against the concept): the gable ends read as stepped walls, not thatch.**
   - Where: `qa/hut72.jpg` 1090-1250, 180-500, `qa/choza.jpg` 640-790, 230-440 and `qa/rancho.jpg` 1220-1330, 360-520: a staircase of earth-coloured wall under the roof's end.
   - The concept's roofs are thatch on all four sides: hipped or half-hipped, with an overhang at the ends (`logs/b2/poor_view.jpg`, the centre and right huts). The Caribbean bohío's roof is four-sided.
   - Fix: `roofOn(..., { hip: true })` (the option exists), or a half-hip that takes the top two courses as hip. The ends then overhang by `e` like the eaves.

## Observations

- The rancho (289,64), 3x2, is a bohío 9.75 blocks long. It has the same door, windows and yard (`qa/rancho.jpg`). It reads well, but nothing marks it as a rancho.
- The choza_larga (352,338), 1x2, is a bare hut with no yard or fence (`qa/choza.jpg` right), because its plot is one tile wide. Its door is on the east face and its window on the south. That is fine. The other 1-wide sprites, `bohio_largo` and the 1x1 `choza`, are not on today's map; they would draw the same way.
- The plantain reads as a green post with a flat cross on it (`qa/fire91.jpg` 1280-1500, 120-390). The concept's are bushy fans.
- Every hut's door faces south whatever side its street is on, as the houses' doors do. For example, bohio (96,252) has its street on the west. This is the view's convention, not this change's.
- The concept's wells and hammocks are not in this cut. `approved_for` names wells, and the quarter has the town's tile-roofed wells (`qa/wide.jpg` 1760-1900, 450-580).
- Cost: 161k triangles against 158.5k without the huts (`logs/b4/fps/`), and the same frame times.

## Recheck at `66f44e5`

*2026-12-21, the same reviewer.*
- **Reviewed:** the fix commit (`git diff 182e8b7 66f44e5`), the maker's `logs/b4/v3/` and `v4/`, and 15 pictures of my own in `logs/b4/qa2/`. They were shot from the same places and angles as the first round, against port 5003, `season=dry&rain=0`.
- **Boxes:** the drawn boxes were read again over six hut plots (`logs/b4/qa2/boxes_66f44e5.json`): (86,240), (60,216), (105,258)+(107,258), the rancho (289,64), (91,175) and (72,169). `logs/b4/qa2/clash.cjs` lists every pair of boxes that cut into each other.
- **Checks:** `node --check` passes, `test_voxel_kit.py` and `test_ashes_view.py` give 21 passed, and no picture logged a console error.

**VERDICT: SHIP.** All seven findings are fixed. I found nothing new that blocks.

### The findings, one by one
1. **Plants: FIXED.**
   - No leaf, stalk or fruit cuts into a wall, a roof, a window or the fence in any of the six plots. The only overlaps are the plant's own leaves crossing each other.
   - Pictures: `qa2/hut72.jpg` 1080-1190, 300-560 and `qa2/henfire86.jpg` 1290-1460, 80-470: the papaya stands clear of the gable. In `qa2/rancho.jpg` it stands in front of the side window, 0.19 tile off.
2. **Hearth: FIXED.**
   - The stove stands in the yard's far corner. Its ember and pot show over the pickets from the default eye, and from low in front (`qa2/fire91.jpg` 1150-1260, 380-500; `qa2/henfire86.jpg` 1050-1170, 500-570).
   - A 2x2 hut no longer has a second front window. The lean-to touches no window and nothing else.
   - The hen stands at the front, clear of pots, stove and fence (`qa2/hut72.jpg` 840-860, 575-600).
3. **Corner and rails: FIXED.**
   - Each corner has one post, and the rails run post to post.
   - The rail breaks only at the gate: between the corner post at u 0.16 and the next post at u 0.77, the door's opening.
   - No "+" and no stub (`qa2/hut72.jpg`, `qa2/fire91.jpg`).
4. **Fence all round: FIXED.**
   - The front yard's west side is closed (`qa2/west258.jpg` 990-1070, 580-670).
   - So is the side yard's back (`qa2/back235.jpg` 660-790, 560-640 and 960-1090, 560-640).
5. **Night: FIXED.**
   - The fire glows between the pickets (`qa2/nightfire.jpg` 1050-1150, 530-570).
   - A hut with a hearth now has a pool of light like the houses' (`qa2/night.jpg` 590-780, 300-390 and 1240-1420, 160-220).
6. **Variety: FIXED.**
   - Hipped and gabled roofs alternate down a street, with walls of two heights (`qa2/row235.jpg`, `qa2/wide.jpg`, `qa2/quarter.jpg`).
   - The roof tones are only faintly different, but with the two roof forms the street no longer reads as one stamp.
7. **Roof ends: FIXED.** Half the huts are hipped, with thatch on all four sides and the eave overhanging the ends (`v4/q4.jpg`, `qa2/choza.jpg` left).

### Observations (none blocking)
- **Corner posts in the walls:** on every hut, the fence's two posts at the house corners are sunk 0.1 tile into the corner of the wall. The posts are (86.09-86.21, 241.18-241.30) and (87.18-87.30, 240.09-240.21) against the hut's (86.11-87.24, 240.11-241.24). It reads as a post set against the house, which is natural. Moving each post half a block out would make it exact.
- **Stepped-pyramid roofs:** the 3-block side yard made the 2x2 hut square, 4.5 by 4.5 blocks. A hipped roof on it is a stepped pyramid with a one-block cap (`v4/q4.jpg`, `qa2/row235.jpg` 880-1040, 220-400). It reads as thatch from the street, but from close it reads as a tiered cake. The concept's hipped huts are oblong and keep a short ridge. A hut one block longer than deep would give one.
- **Half-block walls:** walls of 3.5 blocks put the eave on a half block. `scale.block_note` says every height is rounded to whole blocks. Nothing shows wrong, but 3 and 4 would keep to the rule.
- **Hearth light:** the hearth's light pool is as large as a house door's, and spills about half a tile past the fence onto the street or grass (`qa2/nightfire.jpg` 520-1670, 520-860). A pool half the size would suit a cooking fire.
- **Fences between neighbours:** where two huts stand side by side, their fences run back to back 0.2 tile apart. The result is a double line of pickets (`qa2/row258.jpg` 1080-1170, 490-600; `qa2/row235.jpg` 940-1060, 420-540). It is acceptable, but a shared fence would read cleaner.
- **Small plants:** the plants now keep clear by being small: a papaya crown reaches half a block across the hut's length, and the plantain is a stubby green cross (`qa2/fire91.jpg` 1210-1310, 80-230). This still holds from the first round's observation.
- **Unchanged parts:** the stage huts (en_obra, chamuscada, en_ruinas) do not pass through `buildHut`, and this commit does not change them (`qa2/stages289.jpg`, `qa2/obra240.jpg`). The rancho and the choza_larga take the new roofs and nothing else.
