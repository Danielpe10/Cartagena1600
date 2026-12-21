# Studio QA recheck: Vista 3D, B4, B5 and B7, after the fixes

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), the same subagent that wrote `2026-12-18_studio-qa_vista3d-b4-b5-b7.md`. Subject: the fix commit `3748d08` on `vista-3d-camera`, checked against findings 1, 2, 3, 5, 6 and 7 of that note. The branch has since moved to `8c25688`, which adds only a review note, so these results still hold. Finding 4 (pale blue ruins) is waiting on Daniel. Findings 8 to 12 were not changed and are not judged again here, except where the fixes touch them. Filed as returned; nothing here has been fixed.*

**Verdict per item:**
- **B5, the follow camera: SHIP WITH FIXES (a new fault).** Finding 1, the climb, is fixed: the eye comes back down to the street. But the eye now also loses distance and drops toward the street (new problem A). On 1600 it ends at the 3-tile limit, often nearly level with the street. The cause is older than this commit, but the settle's 2-second swings make it frequent. Finding 7, the help line, is fixed.
- **B4, the kit's leftovers: SHIP.** The burnt houses now read as burnt, both close and at city distance. Finding 4 stays open for Daniel.
- **B7, light, weather and the flag: SHIP.** The sunset is smooth: the worst step now changes 3.4% of the picture, against 66% before. The evening costs no more than the day, even in the whole-city view. The town soaks and dries visibly. The patache and the balandra fly the Cross. One observation for Daniel: the wet now outlasts its turn and carries into the dry season's sunlight (observation B).

**First follow-up:** finding A. Stop a glide from running under a swing, either by cancelling the swing when a glide starts or by starting no glide during a swing. Then rerun the 5-minute follow run on both layers.

## What was done

- **Servers.** I ran two servers of my own from this worktree at `3748d08`, with the offline brain, the real map and seed 1700. Port 5010 ran the 1600 layer and port 5011 the 1586 layer. Both are now stopped. Their run records are in `logs/runs/20261219_003510_s1700_1600` and `..._1586` (git-ignored). Ports 5000, 5001 and 5040 were left alone.
- **Probe.** As before: a hidden Chrome on the real graphics chip, at 1920 by 1080. In that browser only, it is served the page's script at `3748d08` plus one line that exposes the camera and state (`window.__qa`).
- **Scratch files and pictures** are in `logs/qa_recheck/` (git-ignored).
- **Follow mode, live at 12 s a turn.**
  - Runs: 300 s on 1600 (`f1600`) and 240 s on 1586 (`f1586`).
  - Recorded: three's ray test and `window.__follow()` every 0.25 s, every frame of every swing, and pictures.
  - A further run on 1600 recorded the eye's distance, the glide and the swing on every frame (`dist/drec.json`).
- **Sunset.**
  - The plaza on either side of the middle step: `day=` 0.6875 and 0.6885, steps 14 and 15.
  - A control pair inside step 15: 0.6885 and 0.6915.
  - Live frame gaps through the evening on the plaza and in the whole-city view (`view=all`).
- **Wet.**
  - A dense block at `rain=` 0, 0.5 and 1.
  - 150 s live, with the rain and wetness of every frame.
  - A sampled run of `__light()` to see the season of each turn.
- **Burnt houses.** The 1586 layer at `at=112,320,22` and `at=124,316,48`. Each was shot as it is now, and again with `kit.scorched` swapped back to soot 0.45 and roof `#7a5544`, in the browser only.
- **Flags.** The patache and the balandra close up, the harbour at city distance, and `ship=2`.
- **Code read.** The diff of `3748d08`, and `pickFollowed`, `updateFollow`, `keepInSight` and `settle` in `static/vista3d/main.js`.

## Findings

**1 (B5, the eye climbs with every rise): FIXED.**
- Settled samples within 22° to 32° above the street, around the approved 26°:
  - 1600: 459 of 745, with 71 at 45° or more.
  - 1586: 550 of 699, with none at 45° or more.
- Before the fix, the 1600 eye passed 50° in about four minutes and stayed there.
- Settles: 8 on 1600 and 3 on 1586. Each one brought the eye back to about 27°.
- Settle fighting the swing: twice in 11 settles, a new swing for the same person came within 4 s (Casa Aguirre after 1.8 s, Casa Rondón after 3.2 s). This is rare enough to leave as an observation. Problem A does far more harm.

**A. NEW PROBLEM (B5): the follow eye loses distance and drops toward the street, until it sits 3 tiles from the person, nearly level.**
- **Distance.**
  - 1600: the swing radius went from 11 to 8.02 to 3 tiles, which is the `controls.minDistance` floor.
  - 1586: it went from 11 to 8.57 to 6.88 tiles in 240 s.
- **Elevation.** The settled eye sat at 7.2°, the `maxPolarAngle` limit, in 124 of 745 samples on 1600 (17%) and 52 of 699 on 1586 (7%).
- **Eye near buildings.**
  - Settled samples with the eye within 1.5 tiles of a building: 73 on 1600 and 8 on 1586, against 0 before.
  - Swing frames with the eye inside a building's box: 62 frames in 5 swings on 1600, against none before.
- **Speaker hidden** (share of settled time):

  | Layer | Now | Before | Longest |
  |---|---|---|---|
  | 1600 | 3.6% | 0.6% | 1 s |
  | 1586 | 2.4% | 1.6% | 0.5 s |
- **Swings on 1600:** 30 swings and 8 settles in 300 s. Before, there were 4 swings in 240 s.
- **Picture** (`f1600/sheet_t.jpg`): from turn 8 the eye is over the speaker's shoulder. By turn 21 a hat fills the frame.
- **The sequence, frame by frame** (`dist/drec.json`):
  - A settle swing started at 44.32 s.
  - At 45.00 s, while that swing was still running, a glide to the Bodega del Puerto began.
  - The swing ended at 46.32 s.
  - The glide then lowered the eye, and its resting distance went from 11 to 8.9.
- **Why it happens.**
  - The glide raises the eye over the roofs with `camera.position.y += lift − glide.lift; glide.lift = lift`. It keeps its own count of the height it has added.
  - `pickFollowed` starts a glide without stopping a running swing.
  - While a swing runs, `keepInSight` sets the eye's place outright on every frame. The glide's added height is thrown away, but `glide.lift` keeps counting it.
  - When the swing ends, the glide takes away height it never added. The eye ends lower and closer, and the next swing keeps the shorter radius.
- **Why it is frequent now.** The settle's swings last 2 s (`settle_swing_s`), so they overlap glides far more often. The fault existed before this commit: on 2026-12-18 one 1586 swing had a radius of 9.17. It now shows within the first minute.
- **What it breaks:** the approved follow camera (11 tiles, 26°); checklist items A2 and E3 in the follow view; and B5's "done when" (the speaker in view, the eye not in a wall).

**2 (B7, sunset jumps): FIXED.**
- **The middle step** (14 to 15, `day` 0.6875 to 0.6885): 3.4% of pixels change by more than 10 levels and 2.4% by more than 25. Before, the worst step changed 66% and 14%.
- **The control pair** inside one step: 0.1% and 0%.
- **Step size:** the largest sun step is now 2.46°, against 9.5° to 12° before.
- **Live:** about 30 steps per evening, about 45 ms apart, so the sun appears to move continuously.
- **Cost** (`b7/lightlive_plaza.json`, `lightlive_all.json`):

  | View | Evening | Day |
  |---|---|---|
  | Plaza | median 17 ms, 99% within 18 ms, slowest 34 ms, 1 frame over 33 ms | slowest 24 ms |
  | Whole city (`view=all`) | 99% within 18 ms, slowest 32 ms, no frame over 33 ms | slowest 29 ms |

  No cost problem.
- **Not measured: a before-and-after cost.** My comparison run at 6 steps did not pick up the swapped setting, so I discarded it.

**3 (B4, burnt houses read as sound): FIXED.**
- **Close** (`b4/pair_burnt.jpg`, old soot on the left, new on the right): the burnt houses are now dark, sooted, chocolate-brown blocks under dark roofs. They are plainly not sound houses.
- **City distance** (`b4/pair_wide.jpg`, right): they stand out in their streets.
- **Too black?** No. They are dark brown, not black.
- **For Daniel:** they are evenly dark, and their windows are nearly lost. There are no char patches or marks over the openings. Whether that reads as fire damage or only as dark houses is a matter of taste.

**5 (B7, wet never outlasts the rain): FIXED.**
- **Fixed shots:** `rain=0.5` now soaks fully. The mean light of the roofs is 57.6 dry, 47.5 at `rain=0.5` and 47.9 at `rain=1`.
- **Live, 150 s:**
  - The rain stopped with the town at a wetness of 0.48, 0.53 and 0.58.
  - Drying then took about 21 s to 118 s, with further rain falling meanwhile. The drying is visible.
- See observation B.

**6 (the Cross on the patache and the balandra): FIXED.**
- **Close:** `flag/pair_close.jpg` (the patache, left) and `flag/f_balandra2.jpg` (the balandra in the centre, the patache at upper right) both show the red saltire on white at the masthead.
- **At harbour distance** (`flag/crop_city.jpg`): both the patache's and the galleon's flags are specks. This is finding 9, unchanged.

**7 (B5, help line): FIXED.** It now reads "clic derecho: mover (no al seguir)", visible in the pictures.

## Observation for Daniel

**B (B7): the wet now outlasts its turn and runs into the dry season's sunlight.**
- In the sampled run, turns 57, 61 and 65 were dry turns. Their average daylight wetness was 0.41, 0.33 and 0.43, partly carried over from the rainy turn before. Those turns also had light rain of 0.04 to 0.18.
- As a result, the roofs stay about 10% to 13% darker under the bright dry-season sun.
- On the plaza run, the town was hardly ever dry: wetness was over 0.05 in 88% of frames and over 0.3 in 66%.
- The cause is `dry_s` = 30, which is about two and a half turns at 12 s a turn.
- Whether this reads as "after the rain" or as roofs that are always dark is Daniel's call.

## The findings of 2026-12-18, where they stand

| Finding | Now |
|---|---|
| 1, eye climbs (B5) | FIXED, but NEW PROBLEM A |
| 2, sunset jumps (B7) | FIXED |
| 3, burnt houses read as sound (B4) | FIXED |
| 4, pale blue ruins (B4) | Open, for Daniel (not changed) |
| 5, wet never outlasts the rain (B7) | FIXED (observation B for Daniel) |
| 6, patache and balandra without a flag | FIXED |
| 7, help line (B5) | FIXED |
| 8 to 12 | Not judged again. Finding 9 (flags at city distance) still holds for the new flags |
