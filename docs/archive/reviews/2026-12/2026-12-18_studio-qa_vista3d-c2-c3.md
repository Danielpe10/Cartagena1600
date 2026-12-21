# Studio QA: Vista 3D, fewer triangles and the 1586 redraw (C2), the whole-city shadow maps (C3)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: branch `vista-3d-camera`, HEAD `fa70096`; the two commits under review are `6e7160f` (C2) and `4ad6a45` (C3), both in `static/vista3d/main.js`. The builder's account (`docs/shots/vista3d/2026-12-18/README.md`, sections C1 to C3, the folders `c2/` and `c3/`, and rows C2 and C3 of `docs/view/VISTA_PLAN.md`) was read as claims to test. Filed as returned; nothing here has been fixed.*

**Verdict:** SHIP WITH FIXES, both items.

- **C2, fewer triangles and the 1586 redraw: SHIP WITH FIXES.** The picture is the same. In the near views it matches the script from before C2 to within 0.01% of pixels. I found no missing face, hole, see-through face, seam, banding or wrong tint on the merged ground. The triangle counts hold to within 1%. The 1586 hitch is gone in the near views and much smaller in the whole city. One thing is left: in the first four or five turns of a fresh 1586 run, the smoke and crews are placed again in one frame after the spread-out redraw. That frame takes 20 to 127 ms, and the whole city still shows frames of 84 to 100 ms (finding 1). One switch is not described truly (finding 3).
- **C3, the whole-city shadow maps: SHIP WITH FIXES.** The speed claim holds: the whole city doubles its uncapped frame rate against one 8192 map, and jumping from the plaza to the whole city costs no frame. The near views keep 8192 and do not change. There are two costs to the look, and both need Daniel's eye in a visible window. (a) In the whole city, the shadows of small things on the 2048 map (stalls, benches and lanterns on the plaza, and the posts) all but vanish, and the hard edge Daniel asked for on 2026-12-16 is lost in the lower part of the picture (finding 2). (b) When the map changes during a zoom, 1 to 1.3% of the picture changes by more than 16 levels in one frame, and thin shadows lose about half their darkness at once (finding 4). The "fix" may be a ruling: one 4096 map for the whole city still runs at 75 frames a second uncapped (finding 2).

**First follow-ups:**
1. Put `setFx` inside the spread redraw (or spread it too), and split the bay's first step (finding 1).
2. Daniel looks at the whole city and at a slow zoom in a visible window. He rules between 2048 and 4096 as the smallest map, or a lower switch point (findings 2 and 4).
3. Correct the description of `?cull=0` in the README and the plan (finding 3).

## What was reviewed, and how

- **Servers of my own**, all started from this worktree at `fa70096`, with the offline brain on the real map: 5020 (1600 layer) and 5021 (1586 layer) for pictures, and four fresh 1586 servers (5022 to 5025) for the redraw runs. All are stopped now. Nothing was sent to 5000 or 5001.
- **Browser:** headless Chrome, 1920 by 1080, ANGLE on Direct3D 11. The page reports the chip as the **AMD Radeon 610M**, the laptop's own integrated chip, which the builder measured as well. No visible window and no NVIDIA chip. The machine was shared with another reviewer (about 50% CPU load while I measured), so single frame times are noisy. I repeated every speed figure I rely on and alternated the scripts.
- **The old scripts, in my browser only:** `main.js` as it stood before C2 (`6e7160f^`) and after C2 alone (`6e7160f`). Each was served into the page through the browser's request interception, so old and new drew the same server, map and turn.
- **Pictures:** about 230 pictures at 1920 by 1080. They cover fixed shots (`shot=`) of `all`, `plaza`, `close`, `harbour`, `back` and `street`. There are two mid distances (`at=119,293,200` and `280`, which use the 4096 map), and night (`day=0.92`), rain (`rain=1`), sunset (`day=0.72`, plaza and whole city) and two ships (`ship=2`). On 1586 there are also the ruins (`at=84,270,30` and `,120`). Each was taken five ways on each layer: the script before C2; C2 alone; HEAD; HEAD with `cull=0&rect=1&sfar=0`; and HEAD with `sfar=0`. Then live (not fixed) pictures: the follow camera on both layers (also at night in rain), the harbour at night with two ships, and the ruins close up in rain.
- **A first lesson:** with the crowd on, two loads of one script differ by 0.2 to 0.4% of pixels (people stand in other places). That is larger than anything C2 changes. So the comparison set was taken again with `crowd=0&notables=0&labels=0`, and the figures below come from that set.
- **Measures:**
  - Pixel difference: the share of scene pixels (no top bar, panel or ticker) off by more than 16 levels on any channel, plus a hunt for new sea-blue pixels on land, which is what a crack in the ground would show.
  - Triangles a frame (`renderer.info`, `perf=1`).
  - Frame rate uncapped: frame cap off, 10 s a row, paused, three alternating rounds.
  - The 1586 redraw with turns arriving: frame cap kept, a turn every 4 s, 60 s a row. A copy of the builder's `hitch_capped.mjs`, also reading `window.__boats` and `window.__sight`.
  - Shader programs and GPU memory across nine redraws.
  - The map switch during a slow zoom: 520 wheel steps out and back in, logging the map in use and the frame gaps.
  - The builder's `zoomjump.mjs`.
  - Map revisions polled from a fresh 1586 server, to see why the bay was rebuilt.
- **Code read:** both diffs in full, plus three r187's shadow-map allocation (`WebGLShadowMap.render`), to check that the kept maps are reused and not reallocated (they are).
- **Not done:** a visible window, the NVIDIA chip, OBS, and the test suite (the builder reports `pytest -m "not slow"` at 669 passed, 1 skipped; not repeated here).
- My probes, pictures and crops are in `logs/qa_c2c3/` (git-ignored): `qa.mjs`, `zoom.mjs`, `hitch.mjs`, `diff.py`, `crop.py`, `specks.py`, `pics/`, `c/` (crops), `d/` (difference images), and `fps_*.txt` and `hitch_out*.txt` (raw figures).

## Findings, in order of weight

**1. FAULT (C2). The 1586 hitch is not gone in the first turns of a 1586 run: the smoke and crews are placed in one frame after the spread-out redraw.**
- **Where it comes from:** `reloadMap()` runs `setFx(state)` straight after `loadMap()` returns, in the same frame as the redraw's last step. On a fresh 1586 server (turns 1 to 15), `window.__rebuild.fx` read:
  - 28, 20, 54 and 60 ms in the first four redraws of a quiet run;
  - 86, 32, 127 and 66 ms in a disturbed run;
  - then 2 to 11 ms.
- **The redraw's own steps:** the README says 3 to 40 ms. Here they reached 70 ms in the quiet run, and 139 and 162 ms in the disturbed one; the 162 ms step was the bay being made again in its first step. After about turn 5, every step was 20 ms or less.
- **What a viewer gets (whole city, turns arriving, first 15 turns):**
  - Quiet run: 5 frames over 50 ms, worst 100 ms. Those frames line up with the `fx` steps.
  - Disturbed run: 11 frames over 100 ms, worst 217 ms after the first 6 s, and one frame of 1,402 ms at the first redraw that I cannot explain. It did not come back in the other two runs.
  - The same turns before C2: 15 to 17 frames over 50 ms, worst 200 and 234 ms.
- **Later in a run (turns 60 to 75):** HEAD's worst frame was 84 ms, against 167 ms before C2.
- **The near views:** the plaza, the harbour with two ships, and the follow camera all held their worst frame at 34 ms after the first redraw (50 ms once at the first redraw). Before C2 those views reached 100 to 134 ms. That claim holds.
- **Why it matters:** a 1586 stream starts at turn 0, so its first minute is exactly where this hitch is left. Steps to reproduce: a fresh `--start 1586` server, `view=all&speed=4&auto=1&probe=1`, and read `window.__rebuild.fx` per redraw (`logs/qa_c2c3/hitch_out2.txt`, row `head all_fresh`).

**2. LOOK, for Daniel (C3). On the 2048 map the whole city loses its small shadows, and the near part of the picture loses its hard edge.**
- **The small shadows:**
  - `c/allsunset_a.png` (4×, before and after C3, sunset): on the plaza, middle right, the stalls, benches and lantern posts cast clear grey marks on 8192. On 2048 they are almost gone.
  - `c/all_fore_2x.png` (2×, the lower right of the whole city): the shadows of the houses and of the fort by the shore turn from crisp shapes into soft smudges.
- **Why the near part is worst:** the rule is worked out at the middle of the screen, so the lower part of the picture, which is nearer the eye, gets more than 1.3 pixels a texel.
- **Size of the change:** 1.0% of pixels change by more than 16 levels (the builder says 0.84%); at sunset, 0.6%.
- **What it is not:** no shadow acne and no peter-panning at either smaller map. Roofs and walls are clean at 4×, and shadows stay attached to their bases (`c/all_b.png`, the fort).
- **What it breaks:** this is the trade C3 makes, and it runs against the crisp shadows Daniel asked for on 2026-12-16. The rule is his call.
- **The option, measured** (uncapped, whole city, 1600):
  - one 4096 map (`smap=4096&sfar=0`): 75 to 76 frames a second;
  - HEAD's 2048 map: 84 to 97;
  - one 8192 map: 52 to 56.

  So a 4096 floor (`far_levels: 2` in `studio/voxels.json`) would still hold the screen's 60 with room to spare in a headless browser. It has not been tried in a visible window.

**3. DOCUMENT (C2). `?cull=0` does not draw "every face, as before".**
- **What it does:** it turns off the per-direction, per-chunk culling, but the faces dropped as hidden stay dropped. Measured on 1600: 917,132 triangles a frame with `cull=0&rect=1`, against 1,074,756 for the script before C2.
- **Why it matters:** the switch does not bring back the old way, and a comparison through it does not test the hidden-face removal. I tested that removal against the old script instead (finding 5).
- **To change:** the wording in the README (C2, "What changed") and in the plan's row C2.

**4. LOOK, for Daniel (C3). The change of map during a zoom is a one-frame step in the shadows.**
- **The switch points**, logged from a slow wheel zoom from the plaza out to the whole city and back (eye distance worked out from the pixel size):
  - out: 8192 to 4096 at 0.110 tiles a pixel (eye about 190 tiles from the target); 4096 to 2048 at 0.219 (about 375);
  - back: 2048 to 4096 at 0.164; 4096 to 8192 at 0.083.

  The hysteresis works: no swapping back and forth was seen.
- **Size of the step** (the same eye on both maps, so only the map differs):
  - at the first switch, 6.9% of pixels change by more than 2 levels and 1.3% by more than 16;
  - at the second, 6.2% and 0.9%.
- **What it looks like:** `c/pop176.png` (3×, 8192 left, 4096 right). The shadows of the crane's legs, a column and the palm trunks lose about half their darkness. The warehouse's shadow edge softens.
- **Cost of the switch frames:** 17 to 50 ms, no hitch.
- **Not seen:** whether a viewer notices it during a zoom. Nobody has watched it in a visible window: the builder did not, and I could not.

**5. PASS (C2). The picture is unchanged.**
- **Before C2 against HEAD**, share of pixels off by more than 16 levels:
  - 1600 layer: plaza 0.006%, close 0.002%, back 0.004%, street 0.003%, harbour 0.008%, night 0.002%, plaza at sunset 0.007%;
  - 1586 layer: plaza 0.014% (an ember's flicker), close 0.002%, street 0.004%, the ruins 0.13% (embers and smoke only; `c/ruins_a.png`).
- **The whole city:** before C2 against C2 alone, 0.10% (both layers within 0.1 to 0.12%). The rest of HEAD's difference there is C3's shadows (finding 2).
- **On the merged ground:**
  - No new sea-blue pixel on land in any view; the few that move sit on the shoreline and are balanced by as many lost (`c/speck1.png`).
  - No seam, banding or step where the 16 by 16 faces meet, at 4× to 8×. In the difference images the old one-tile edges show only as faint lines under 16 levels.
  - The fields seen from the follow camera read tile by tile as before (`pics/live_f1586.png`).
- **The buildings:** no face is missing or seen through in the close, street, back or follow views. That includes the 1586 ruins close up in rain (`pics/live_r1586_rain_low.png`) and a low follow camera at night in rain (`pics/live_f1600_nightrain.png`).
- **The hidden faces still cast shadow:** sunset shadows match to 0.007%.

**6. PASS (C2 and C3). The speed claims hold in direction and roughly in size.**
- **Triangles** (1600, with the crowd):
  - whole city 338,722 (builder 341,000), plaza 127,598 (builder 128,000);
  - before C2, 1,074,756 in every view (builder 1,081,000 to 1,085,000).
- **Triangles on 1586, turn 1:** whole city 175,368, plaza 143,074, against 669,000 to 676,000 before C2. The builder's 254,000 and 128,000 were taken at a later turn.
- **Faces:**
  - ground 179,356 → 8,782 on 1600 and 179,164 → 8,239 on 1586 (builder: 179,000 → 8,800);
  - buildings: 78,812 of 330,810 faces dropped as hidden, 23.8% (builder: a quarter).
- **Frame rate**, uncapped, headless, AMD chip, whole city on 1600, three alternating rounds:

  | Script | Frames a second |
  |---|---|
  | Before C2 | 34 to 37 |
  | C2 alone | 51 to 53 |
  | HEAD | 81 to 97 |
  | HEAD with `sfar=0` | 52 to 56 |

  The builder had 105 for HEAD and 56 with `sfar=0`. On 1586: before C2 31 to 36, C2 45 to 51, HEAD 79 to 81.
- **Jumping between the plaza and the whole city** (keys `0` and `f`, four times each way): every frame 17 ms, apart from 33 ms once at the first draw of the 2048 map. With `sfar=0`, the whole city's frames were 33 to 67 ms. The builder's claim holds.
- **Redraws:** shader programs (15), geometries (17) and textures (7) stayed the same across nine redraws. The materials really are kept, and nothing leaks.

**7. PASS (C2). Boats, the follow camera, weather and night.**
- **Boats:** in every 60 s row with turns arriving (whole city, plaza, harbour with `ship=2`, follow), the boats' own check counted no hull on land, on a placed thing or on another hull, and none moving stern first. Both scripts read the same.
- **Follow camera:** 2,811 line-of-sight checks, 31 hidden, 0 fails (before C2: 2,653, 48 and 0).
- **Night, rain and sunset:** the pictures match the script before C2. Rain differs only in its random streaks.

**8. OBSERVATION (C2). When the bay is rebuilt, the boats still go back to their moorings.**
- **How often:** on a fresh 1586 server the bay was made again twice in 15 turns.
- **Why:** the map revisions show real changes near the water each time (galleons placed at anchor; a battery on the shore), not a change of a house's sprite alone. So `bayKey` is doing its job.
- **Weight:** much better than before C2, when the bay was rebuilt at every turn. But the boats under way at that moment jump back to their moorings.

**9. OBSERVATION (C3). Three shadow maps are kept once the eye has been at all three distances.**
- **Memory:** 8192² + 4096² + 2048² depth textures, about 340 MB of graphics memory, held for the rest of the session. That is harmless on this laptop, where the integrated chip shares the RAM.
- **When it matters:** it should be known if the stream ever runs on a card with little memory of its own.

## Checklist (`studio/crew/qc.md`), the items these changes touch

- **B1** PASS: streets, blocks, fields, plaza and water stay distinct.
- **B3** PASS: no stray strip of the wrong surface on the merged ground.
- **B6** PASS: no missing piece, seam, line or colour step where the ground's merged faces meet, in any view or layer.
- **A6** PASS: no building floats or sinks.
- **C2** PASS: ships on water, piers from the quay.
- **E2** PASS: people on walkable ground in the follow pictures.
- **F2** PASS: no error text or placeholder.
- Everything else on the list is outside these two changes and was not judged.

## The builder's figures beside mine

| What | Builder | Mine |
|---|---|---|
| Triangles a frame, whole city, 1600 (before → after) | 1,085,000 → 341,000 | 1,074,756 → 338,722 |
| Triangles a frame, plaza, 1600 | 1,081,000 → 128,000 | 1,074,756 → 127,598 |
| Ground faces | 179,000 → 8,800 | 179,356 → 8,782 |
| Building faces dropped as hidden | a quarter | 23.8% |
| Picture, C2, near views (> 16 levels) | 0.02 to 0.10% (crowd on) | 0.002 to 0.014% (crowd off; crowd on, the noise alone is 0.2 to 0.4%) |
| Picture, C2, whole city | 0.10% | 0.10% |
| Picture, C3, whole city | 0.84% | 1.02% (sunset 0.60%) |
| Whole city uncapped, HEAD / `sfar=0` | 105 / 56 | 81 to 97 / 52 to 56 |
| 1586, worst frame with turns arriving, near views | 25 to 37 ms | 34 ms (50 ms once at the first redraw); before C2, 100 to 134 ms |
| 1586, worst frame with turns arriving, whole city | 71 ms (C2), 57 ms (C3), "three frames of 50 to 51, none longer" (headless) | 84 and 100 ms in two quiet runs; 217 ms in a disturbed one; before C2, 167 to 234 ms |
| Redraw steps | 3 to 40 ms | 70 ms at most when quiet in the first turns (139 and 162 ms disturbed), 20 ms or less after; plus `setFx` 20 to 127 ms in one frame (finding 1) |
| Jump from plaza to whole city | 17 ms | 17 ms (33 ms once) |
| Map switch, 8192 to 4096 | about 190 tiles from the eye | about 190 (0.110 tiles a pixel) |
