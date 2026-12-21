# Studio QA recheck: Vista 3D C2 and C3, the fixes for the 2026-12-18 note

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), the same reviewer as `docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-c2-c3.md`. Subject: branch `vista-3d-camera` at `3748d08`, which answers findings 1 and 3 of that note. Findings 2 and 4 (the C3 shadow floor and the switch between maps) wait on Daniel and were not rechecked. Filed as returned; nothing here has been fixed.*

**Verdict: C2 stays SHIP WITH FIXES. C3 is unchanged** (SHIP WITH FIXES, pending Daniel's ruling on findings 2 and 4).
- **The smoke and crews: fixed.** They are now placed over several frames, and nothing in the picture broke.
- **The hitch: not gone.** In the first 15 turns of a fresh 1586 run, the whole city still holds frames of 100 to 234 ms. Each of them falls on one of the two redraws that make the bay again. The bay's step was not split; on this machine it takes 89 to 197 ms, where the builder measured up to 65.
- **New problems: none found.** I saw no smoke appearing late, no flicker, no plumes on the wrong houses and no crews missing. The fixed-picture path gives the same pixels as before.

**First follow-up:** split the bay's first step. Its `seaTree` / course work happens in the step after the third frame of the redraw. Every frame over 100 ms in my runs fell on it.

## How it was rechecked

- **Six fresh 1586 servers of my own** (ports 5020 to 5025), started from this worktree at `3748d08`, offline brain, the real map. All are stopped now. Nothing was sent to 5000, 5001 or 5040.
- **Browser:** headless Chrome, 1920 by 1080, on the laptop's AMD Radeon 610M, with the frame cap kept. The machine was not quiet: about 41% CPU load from other work while I measured, and frames fall on whole multiples of 16.7 ms (33, 50, 67 ms) more often than in my first review. So every comparison below has a baseline run at the same time.
- **Redraw runs:** five, each from turn 1, a turn every 4 s, 60 s a row. My probe (`logs/qa_c2c3/hitch2.mjs`) records:
  - every frame over 25 ms;
  - each redraw's steps (`window.__rebuild`);
  - the smoke counters (`window.__fx`), sampled every 50 ms to catch a flicker.

  | Run | Script | View |
  |---|---|---|
  | A | HEAD | whole city (`view=all`) |
  | B | `fa70096` (before the fix), served into my browser only | whole city, same conditions |
  | C | HEAD | the builder's view: `at=200,200,420&speed=6`, 90 s |
  | D | HEAD | whole city, a second run |
  | E | HEAD | plaza |

- **The smoke's placement:** a live page (spread over frames) against a fixed picture (`shot=`, placed at once) of the same ruins on the same server:
  - at turn 1;
  - at turn 3, the live page stepping two turns itself (each a redraw).
- **The fixed-picture path:** HEAD against `fa70096`, both as fixed pictures of the same view, at the ruins and from farther off.
- Raw figures in `logs/qa_c2c3/recheck_out.txt`; pictures in `logs/qa_c2c3/pics/rc_*.png` and `logs/qa_c2c3/c/rc_*.png` (git-ignored).

## Findings

**Finding 1 (C2): NOT FIXED as a whole. The smoke-and-crews half is FIXED; the bay half is not.**

*The smoke and crews: FIXED.*
- **Spreading works.** `fx` work per redraw was at most 31 to 39 ms in total, done at about 5 ms a frame. In the script before the fix it ran in one frame: 35 to 90 ms in run B.
- **The step is gone.** No long frame in any HEAD run lines up with the smoke's placement.

*The bay: NOT FIXED.*
- **When it happens:** every run rebuilt the bay twice in its first 15 turns (galleons placed at anchor, a battery on the shore, as in the first review).
- **How long the first bay step takes:**
  - 95 and 61 ms in A;
  - 98 and 83 ms in D;
  - 89 and 136 ms in E;
  - 197 and 177 ms in C, the builder's view.
- **The frames a viewer gets fall exactly on those steps:**
  - A: 117 ms at the first, 83 ms at the second;
  - D: 117 and 100 ms;
  - E (plaza): 100 and 167 ms;
  - C: 234 and 200 ms.
- **The near views too:** in my first review the plaza held at 34 ms on later turns. In the first turns of a fresh 1586 run it does not.
- **The builder's figure:** 66.8 ms worst, and a bay step up to 65 ms. It does not hold on this machine with this load. Even so, the bay step is the cause in every case.

**Worst frames, turns 1 to 15** (the first 6 s, which hold the page's own start, left out):

| Run | Frames over 50 ms | Frames over 100 ms | Worst | On a bay step |
|---|---|---|---|---|
| A, HEAD, whole city | 6 | 1 | 83 ms (117 ms in the first 6 s) | 117, 83 |
| D, HEAD, whole city | 12 | 2 | 100 ms (134 ms in the first 6 s) | 117, 100 |
| C, HEAD, builder's view | 11 | 4 | 234 ms | 234, 200 |
| E, HEAD, plaza | 6 | 2 | 167 ms (551 ms once at start) | 100, 167 |
| B, before the fix, whole city | 13 | 4 | 134 ms (1,135 ms once at start) | 117, 84 |

Against B under the same load, the fix removes roughly half of the frames over 50 ms in the whole city. The longest frames remain, and they are the bay's.

**Finding 3 (C2): FIXED.**
- `?cull=0` is now described as it is in all three places:
  - the code comment at `static/vista3d/main.js` line 1748;
  - the 2026-12-18 README (C2, "What changed");
  - the switch list in `docs/view/VISTA_PLAN.md`.
- One slip: in `docs/view/VISTA_PLAN.md`, row C2, a full stop is missing between "from 130 to 200" and "**Studio QA 2026-12-18**". The same row's "worst frame 67 ms" for a fresh run is the builder's figure; mine are in the table above.

**What the spread could have broken: no NEW PROBLEM found.**
- **No flicker or gap:**
  - The smouldering count, sampled every 50 ms across all five runs, went from 0 at load to its first value (98, or 69 by the time it was read), then fell once a turn as the fire died (69, 67, 0).
  - It never dropped to nothing and came back.
  - The old lists stay until the new ones are done, as the code says.
- **Plumes on the right houses after a redraw:** the live page and the fixed picture agree.
  - The counts match: 69 smouldering and 69 embers at turn 1; 67 and 67 at turn 3, after two redraws on the live page.
  - The plume and its ember stand on the same burnt house in both (`c/rc_t3.png`, lower right).
- **Crews:** the works' scaffolds and sites stand in the same places in both pictures. `window.__fx` does not count crews, so this is by eye only.
- **The fixed-picture path:** HEAD and `fa70096` give pixel-identical fixed pictures (0.000% of pixels off by more than 2), at the ruins (`at=84,270,30`) and from farther off (`at=110,280,120`).
- **OBSERVATION, from the code, not seen on screen:**
  - On a 1586 turn, `applyState` calls `reloadMap()` and then `spreadFx(s)`. So one run starts before the redraw and reads the old placements while the boxes are replaced under it.
  - If it finishes before the redraw does, its lists go in for the few frames until the redraw's own run replaces them.
  - Particles already in the air hide such a moment, and I did not see one. But every redraw turn does the work twice, and the first run's result can be a mix of the old town and the new.
  - Starting only the redraw's own run when the map has changed would avoid both.

**Findings 2 and 4 (C3):** not rechecked; they wait on Daniel's ruling.
