# Vista 3D, 2026-12-18: the follow camera keeps the speaker in sight (plan B5)

*What this folder is: the pictures and figures behind plan item B5 of `docs/VISTA_PLAN.md`, the follow camera.
Branch `vista-3d-camera`, on top of `vista-3d-qa-fixes`. Not through studio QA.*

## What was wrong

The studio QA note on step 2.5 (`docs/reviews/2026-12-16_studio-qa_vista3d-step25.md`, finding 2): the follow camera
took no account of what stood between it and the person. On the 1600 layer the followed speaker was behind a roof or
a tree in 11% of the samples, with the bubble pointing at the roof; on the 1586 layer under 1%. The same note found
that right-drag while following moved the view, which then sprang back to the person.

## What changed

- **A line-of-sight test.** The line from the eye to the followed person's head, and to the chest, is tested against
  the city's own boxes (trees and ships at rest included), kept in a grid of tiles and walked tile by tile.
- **The swing.** When both lines are cut for 0.3 s, the eye swings round the person at the same distance. It takes
  the smallest turn (25° to 180° either way) or rise (up to 45°) that clears the line, over 0.9 s. A degree of rise
  costs one and a half of turn, so the street view is kept where it can be. After a swing, or a search that finds
  nothing, it waits 1.5 s before it looks again.
- **Room round the eye.** An eye closer than 1.5 tiles to a building counts as hidden, and a swing never ends there.
  Without this, an eye at arm's length from a great roof passed the test while the roof filled the picture
  (Herrería de Herrera, in a first run).
- **Not while the hand turns the view, and not during a glide.** The hand's drag stops a swing at once.
- **Right-drag does nothing while following.** Pan is off while the camera follows, and back on when it stops.
- **The followed person's tag gives way to their own bubble.** With the head at the very top of the picture, the
  bubble comes down over it and covered the errand tag (1 sample in 200). The tag is now placed after the bubble.

The numbers are in `studio/voxels.json`, `camera.sight` (`wait_s`, `swing_s`, `rest_s`, `turns`, `rises`, `room`).
`?sight=0` gives the camera as it was, to compare.

## How it was measured

A probe (`logs/refit/sight.mjs`, scratch, git-ignored) opens the follow view with `probe=1` and asks the page every
0.25 s whether the followed person is hidden. That answer comes from three.js's own `Raycaster` on the drawn city and
moving meshes, not from the grid the camera uses, so the camera is not marking its own work. "Settled" leaves out the
samples taken during a glide or a swing. Test servers on the real map, offline brain, 12 s a turn, in a hidden Chrome
on the real graphics chip; two browsers at a time.

| Run | Settled samples | Hidden | Longest hidden | Roof in the eye's face | Swings |
|---|---|---|---|---|---|
| 1600, before (`sight=0`), 4 runs | 318 to 488 | 7.4% to 11.9% | 1.5 to 1.75 s | 9 of 488 in one run | — |
| 1600, after, 180 s | 527 | 1 (0.2%) | 0.25 s | 0 | 1 |
| 1586, before, 3 runs | 354 to 380 | 1.4% to 4.2% | 0.75 to 2 s | 0 | — |
| 1586, after, 180 s | 551 | 7 (1.3%) | 0.25 s | 0 | 5 |

QA measured 11% (99 of 917) on 1600 and under 1% on 1586; the before runs agree. How many hidden moments a run has
depends on who speaks and where they walk, so the swing count varies between runs.

**The two tests agree.** In the before runs of the last version, the samples both tests called hidden were 44, three's
test alone 0, the grid alone 1. A first version walked the line in 0.35-tile steps and left out everything under 0.3
high; three's test then saw 10 hidden samples in 68 that the grid did not. Both were mended.

**Cost.** In the follow view, one browser, 40 s: 60 frames a second with the test and without, the update step 1.06
against 1.14 ms (noise). Building the grid adds 9 ms to a redraw of the 1600 map (54,489 boxes) and 6 ms on 1586.

**Labels after the change**, 75 s each (`logs/refit/features.mjs`): plaza at 12 s a turn, follow at 12 s, and follow
at 3 s on 1586: 375 samples each, no overlaps of any kind, nothing over an edge, no page errors.

All quick tests pass (`pytest -m "not slow"`), and `voxel.py check` passes.

## Files

| File | What it shows |
|---|---|
| `01_hidden_speakers_before_1586.jpg` | Before (`sight=0`), 1586 layer: Herrería de Herrera behind a gate tower, Minas del Chocó behind a roof, each bubble pointing at stone |
| `02_swings_start_and_after.jpg` | After: each row is a swing as it starts (left) and 1.3 s later (right). Casa Aguirre behind a house; Pesquera del Caribe behind a stall, then a roof; Obraje de Getsemaní behind a roof; Casa de Moneda behind a house (1600). Each is in view after |
| `sight_after_fix.json` | The figures above |

## Not done, and seen

- Right-drag was not tried with a mouse: pan is switched off through the orbit control's own setting.
- A fixed picture (`shot=`) is left alone: the swing would make two pictures of one view differ.
- Some pairs in the runs caught the start of a glide to the next speaker in their second picture; they are not in
  `02`, since they show the glide and not the swing.
- One picture in about 50, taken with three browsers on one graphics chip, came out broken: blocks of pale blue and
  garbage over half the frame. Nothing like it was seen in any other picture. It looks like a fault of the capture,
  but that was not proven.
- Smoke is not tested: a plume can stand between the eye and the person.
- Not through studio QA. Daniel has not looked.
