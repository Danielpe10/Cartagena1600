# Studio QA, third recheck: Vista 3D C2, the bay made on the side and the boats kept

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), the same reviewer as `docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-c2-c3.md`, `docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-c2-c3-recheck.md` and `docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-c2-recheck-2.md`. Subject: branch `vista-3d-camera` at `18c9d06`. That commit changes only `bayMaker` in `static/vista3d/main.js`:*
- *its last part (harbour, course in, berths, moorings) builds a new bay on the side, cut by time, while the boats sail the old one;*
- *after that, every boat and ship still on open water is kept.*

*C3's findings 2 and 4 still wait on Daniel and are not part of this note. Filed as returned; nothing here has been fixed.*

**Verdict on C2: SHIP.**
- **Boats across a bay rebuild: FIXED.** In 14 bay rebuilds on the new script, every boat and ship was kept. The ships under way kept sailing in, and nothing touched land or another hull. On the previous script, the same rebuilds threw away every boat and lost the ships.
- **The bay's last part: FIXED.** It now runs in pieces of 0 to 20 ms. On the previous script, the same part took up to 27 ms in one step today, and 33 to 77 ms in the last recheck.
- **No new problem** from this change.
- **Two long frames are left. Neither comes from the bay, and neither is new.**
  - The turn-1 redraw holds one frame of 83 to 100 ms in nearly every run, on both scripts. So the builder's "none over 50 in turns 1 to 15" did not hold here at turn 1, and it held from turn 2 on.
  - One whole-city run had an 84 ms frame on a turn-4 redraw that left the bay alone.

  They are for a later pass, not a reason to hold C2.

## How it was rechecked

- **Servers:** fresh 1586 servers of my own, started from this worktree at `18c9d06`, with the offline brain and the real map.
  - First set: ports 5020 to 5024. Second set: the same ports, started fresh. Third set: 5020 and 5021.
  - Every page started at turn 1, on a server no other page had advanced.
  - All are stopped now. Nothing was sent to 5000, 5001 or 5040.
- **Browser:** headless Chrome, 1920 by 1080, on the laptop's AMD Radeon 610M, with the frame cap kept.
- **Machine load:** 17 to 57% from other work, and lighter than in the last recheck. The baseline runs on `57833b3` show that today: its frames were short too.
- **The baseline script:** the previous commit, `57833b3`, served into my own browser only.
- **The runs:** each about 15 turns.

  | Run | Script | View |
  |---|---|---|
  | A, D | HEAD with counters | whole city (`view=all`), a turn every 4 s, 60 s |
  | H | HEAD with counters and part timing | whole city, as above |
  | L | HEAD unchanged | whole city, as above, with script errors recorded |
  | C | HEAD with counters | harbour with two ships (`view=harbour&ship=2`), a turn every 4 s, 60 s |
  | F | HEAD with counters and part timing | harbour with two ships, as above |
  | K | HEAD unchanged | harbour with two ships, as above, with script errors recorded |
  | B | HEAD with counters | the builder's harbour view (`at=180,300,45&speed=6`), 90 s |
  | J | HEAD with counters and part timing | the builder's harbour view, as above |
  | E, G | `57833b3` with counters (G also with part timing) | harbour with two ships |
  | I | `57833b3` with counters and part timing | whole city |

- **What the probe records:** every frame over 25 ms, the browser's long tasks, and each redraw's steps (`window.__rebuild`).
- **The counters,** in copies of the script served into my browser only:
  - a log of each smoke run as it starts;
  - every boat's position, sampled every 50 ms and tracked by a tag on the boat itself, not by her place in the list. This shows whether a boat after a rebuild is the same boat;
  - the boats just before and just after the new bay is put in;
  - in the part-timing copies, the time of each part of `bayMaker`.
- **Probes:** `logs/qa_c2c3/hitch4.mjs` to `hitch6.mjs`. The summary script is `logs/qa_c2c3/recheck3_sum.py`.
- **Raw figures:** `logs/qa_c2c3/recheck3_out.txt`, `recheck3b_out.txt` and `recheck3c_out.txt` (all git-ignored).

## Figures

**Frame times.** The first 6 s are the page's own start, and the turn-1 redraw falls in them.

| Run | Script, view | Frames over 50 ms | Worst | Worst after 6 s | Worst on a bay redraw |
|---|---|---|---|---|---|
| A | HEAD, whole city | 1 | 83 ms (turn 1) | 33 ms | none over 33 ms |
| D | HEAD, whole city | 1 | 84 ms (turn 1) | 34 ms | none over 33 ms |
| H | HEAD, whole city | 4 | 100 ms (turn 1) | 84 ms (turn 4, no bay) | 34 ms |
| L | HEAD unchanged, whole city | 0 | 50 ms | 50 ms (turn 4, no bay) | none over 33 ms |
| C | HEAD, harbour, two ships | 2 | 100 ms (turn 1) | 33 ms | none over 33 ms |
| F | HEAD, harbour, two ships | 1 | 84 ms (turn 1) | 33 ms | none over 33 ms |
| K | HEAD unchanged, harbour, two ships | 1 | 84 ms (turn 1) | 33 ms | none over 33 ms |
| B | HEAD, builder's view | 1 | 100 ms (turn 1) | 33 ms | none over 33 ms |
| J | HEAD, builder's view | 1 | 83 ms (turn 1) | 33 ms | none over 33 ms |
| E | `57833b3`, harbour, two ships | 1 | 84 ms (turn 1) | none over 25 ms | 34 ms |
| G | `57833b3`, harbour, two ships | 1 | 84 ms (turn 1) | 34 ms | none over 33 ms |
| I | `57833b3`, whole city | 2 | 84 ms (turn 1) | 34 ms | none over 33 ms |

**Frames on bay redraws.** Each run rebuilt the bay at turns 2 and 5. On those redraws HEAD held no frame over 34 ms in any run, and `57833b3` held none over 34 ms either. On a machine this quiet, frame times alone cannot tell the two scripts apart. The part timings can.

**The bay's parts** (ms per part, from the copies with part timing):

| Run | Script | Bay build | Parts |
|---|---|---|---|
| F | HEAD | at load | 8, 8, 2, 14, 13, 6 |
| F | HEAD | turn 2 | 8, 8, 8, 8, 2, 8, 8, 10, 3 |
| F | HEAD | turn 5 | 8, 8, 8, 8, 0, 17, 13, 11, 4 |
| H | HEAD | at load | 8, 8, 2, 20, 13, 7 |
| H | HEAD | turn 2 | 9, 9, 8, 8, 2, 9, 11, 10, 1 |
| H | HEAD | turn 5 | 8, 10, 8, 8, 4, 17, 9, 11, 11, 1 |
| J | HEAD | at load | 8, 9, 2, 14, 12, 6 |
| J | HEAD | turn 2 | 10, 8, 8, 8, 0, 14, 10, 9, 5 |
| J | HEAD | turn 5 | 10, 10, 9, 8, 3, 13, 10, 9, 0 |
| G | `57833b3` | at load | 8, 8, 2, 17, **20** |
| G | `57833b3` | turn 2 | 10, 8, 3, 6, 13 |
| G | `57833b3` | turn 5 | 9, 9, 7, 14, **24** |
| I | `57833b3` | at load | 8, 9, 4, 22, **22** |
| I | `57833b3` | turn 2 | 8, 8, 8, 8, 8, 3, 14, **27** |
| I | `57833b3` | turn 5 | 8, 8, 8, 3, 15, **22** |

- On `57833b3` the last part, shown in bold, is one uncut step of 13 to 27 ms today. In the last recheck, on a busier machine, it was 33 to 77 ms.
- On HEAD that work is spread over four or five more parts, the longest 20 ms.
- The builder reported bay steps of at most 27 ms. This agrees.

**Boats and ships at each bay rebuild,** taken just before and just after the new bay is put in. Ship paths are in waypoints left.

| Run | Rebuild | Boats before | After | Same boats kept | Largest move in that 50 ms | Ships under way |
|---|---|---|---|---|---|---|
| A | turn 2 | 4 | 4 | 4 | 0.07 tile | none |
| A | turn 5 | 5 | 5 | 5 | 0.16 tile | galleon, 8 left, kept |
| B | turn 2 | 4 | 4 | 4 | 0.07 tile | none |
| B | turn 5 | 5 | 5 | 5 | 0.20 tile | galleon, 8 left, kept |
| C | turn 2 | 6 | 6 | 6 | 0.16 tile | galleon 8 left, patache 5 left, both kept |
| C | turn 5 | 6 | 6 | 6 | 0.16 tile | galleon 7 left, patache 4 left, both kept |
| D | turn 2 | 4 | 4 | 4 | 0.07 tile | none |
| D | turn 5 | 5 | 5 | 5 | 0.16 tile | galleon, 8 left, kept |
| F | turn 2 | 6 | 6 | 6 | 0.16 tile | galleon 8 left, patache 5 left, both kept |
| F | turn 5 | 6 | 6 | 6 | 0.20 tile | galleon 7 left, patache 4 left, both kept |
| H | turn 2 | 4 | 4 | 4 | 0.09 tile | none |
| H | turn 5 | 5 | 5 | 5 | 0.20 tile | galleon, 8 left, kept |
| J | turn 2 | 4 | 4 | 4 | 0.07 tile | none |
| J | turn 5 | 5 | 5 | 5 | 0.16 tile | galleon, 8 left, kept |
| E (`57833b3`) | turn 2 | 6 | 4 | 0 | | both ships lost |
| E (`57833b3`) | turn 5 | 5 | 4 | 0 | | galleon lost |
| G (`57833b3`) | turn 2 | 6 | 4 | 0 | | both ships lost |
| G (`57833b3`) | turn 5 | 5 | 4 | 0 | | galleon lost |
| I (`57833b3`) | turn 2 | 4 | 4 | 0 | | none |
| I (`57833b3`) | turn 5 | 5 | 4 | 0 | | galleon lost |

## Findings

**Boats and ships across a bay rebuild: FIXED.** This was the open finding of the second recheck.
- **The same boats are kept.** In all 14 bay rebuilds on HEAD (runs A to D, F, H, J), every boat and ship before the rebuild was the same boat after it, by the tag on the boat itself. None was made again, and none was lost.
- **No jump.** The largest move of any hull across the moment the new bay went in was 0.2 tile in 50 ms: her own sailing. Between rebuilds, no hull moved more than a tile in 50 ms either.
- **Ships under way keep sailing in.**
  - The galleon and the patache brought in with `ship=2` kept their courses through both rebuilds: 8 and 5 waypoints left before the first rebuild and after it, 7 and 4 before the second and after it.
  - The galleons that sailed in later did the same.
  - Each run ended with two ships and four small boats.
- **Nothing on land or on another hull.** In every run, the boats' own check (240 to 361 checks a run) found no hull on land, on a placed thing or on another hull, and none sailing stern first.
- **On `57833b3`** (runs E, G, I), each rebuild threw away every boat, made four small boats new, and lost any ship.
- **Counts:** they never fell. Small boats stayed at 4, and ships rose 0, 1, 2 in the whole-city and builder's runs. That is the builder's figure.

**The bay's last part held in one step: FIXED.**
- On HEAD every part of the bay's build is 0 to 20 ms, in 9 builds.
- On `57833b3` today the uncut last part is 13 to 27 ms.
- No frame over 34 ms fell on a bay redraw in any HEAD run.

**Smoke, one run per map turn: still FIXED.** In every run, each map turn started exactly one smoke run, and it was the redraw's. A turn started a run of its own only at turn 0 and turn 6, the turns that did not change the map.

**NEW PROBLEM: none found.**
- **Script errors:** none. Runs K and L used the unchanged script and recorded every exception and every console error and warning: there were none.
- **The redraw guard:** a turn that arrives while the bay is being built cannot start a second redraw, because `reloading` holds it off. That is unchanged.
- **Wakes:** wakes are no longer cleared at a rebuild. By the code they fade on their own; I did not check this in pictures.

**Not exercised by these runs (code read only):**
- In all 30 bay builds recorded (10 runs, the build at load included), the berths, the entry and the moorings came out the same. So three branches never ran:
  - a ship dropped because her berth went;
  - a small boat stopped because her water went;
  - a new small boat made for a missing kind.
- **On reading, one case is open.** A kept ship keeps her old path, which is checked against the new water, but her route becomes the new berth's. If a berth ever moved, she would finish at the old spot. She would then leave from there towards the new route's second-last point, on a first leg nobody checked. This cannot happen on the 1586 layer's first 15 turns. Worth one test when a map does move a berth.

**Long frames left, not from the bay and not new (OBSERVATION):**
1. **The turn-1 redraw.** It holds one frame of 83 to 100 ms in 11 of 12 runs, on HEAD and on `57833b3` alike.
   - The redraw's own steps there are at most 42 ms of script, so the frame is not the steps' work. It may be the first upload or the first shaders of the burnt town. That is not established.
   - The builder's "none over 50 ms in turns 1 to 15" therefore does not hold at turn 1 here. It does hold from turn 2 on, except as below.
2. **A turn-4 redraw in the whole city that leaves the bay alone.**
   - Run H: one 84 ms frame, with a 92 ms long task. The redraw's last step took 54 ms; that step reads the bay's key and marks the placed things. The same step took 1 to 19 ms on every other redraw.
   - Run L: 50 ms on the same turn.
   - `57833b3` shows the same turn at 34 ms. The code that runs there is unchanged by this commit. A single spike, perhaps garbage collection: not established.
