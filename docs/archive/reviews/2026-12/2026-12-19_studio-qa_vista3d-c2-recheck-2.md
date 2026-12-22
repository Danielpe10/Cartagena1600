# Studio QA, second recheck: Vista 3D C2, the bay cut by time and one smoke run a map turn

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), the same reviewer as `docs/archive/reviews/2026-12/2026-12-18_studio-qa_vista3d-c2-c3.md` and `docs/archive/reviews/2026-12/2026-12-19_studio-qa_vista3d-c2-c3-recheck.md`. Subject: branch `vista-3d-camera` at `57833b3`. That commit cuts `bayMaker`'s first two parts by time (`weather.boats.frame_ms`, 8 ms), and it stops a turn that changes the map from starting a smoke run of its own. C3's findings 2 and 4 still wait on Daniel and are not part of this note. Filed as returned; nothing here has been fixed.*

**Verdict on C2: SHIP WITH FIXES.**
- **The 1586 hitch: FIXED.** The bay's long first step is gone, and so is the doubled smoke run. With turns arriving, the worst frame on a redraw that rebuilds the bay is now 50 to 84 ms; in the last recheck it was 100 to 234 ms.
- **One fault is left, and it predates this fix.** When the bay is rebuilt, every boat is made again. The two ships in the harbour vanish, and the small boats are put down afresh. It is no longer a question of speed, but a viewer sees it.
- **No new problem** from the cut.

**First follow-ups:**
1. Carry the boats and the ships across a bay rebuild instead of making them again.
2. Cut the bay's last part too: the harbour, the course in, the berths and the moorings, after the last cut. It still takes 33 to 77 ms in one step.

## How it was rechecked

- **Five fresh 1586 servers of my own** (ports 5020 to 5024), started from this worktree at `57833b3`, offline brain, the real map. All are stopped now. Nothing was sent to 5000, 5001 or 5040.
- **Browser:** headless Chrome, 1920 by 1080, on the laptop's AMD Radeon 610M, with the frame cap kept.
- **Machine load:** 28 to 41% from other work. It rose during the last two runs (E and D below), and the baseline run E shows it. Single frames are noisy, and frames fall on whole multiples of 16.7 ms.
- **The runs:** each from turn 1, about 15 turns, with my probe `logs/qa_c2c3/hitch3.mjs`.

  | Run | Script | View |
  |---|---|---|
  | A | HEAD | whole city (`view=all`), a turn every 4 s, 60 s |
  | B | HEAD | the builder's view (`at=200,200,420&speed=6`), 90 s |
  | C | HEAD | plaza, a turn every 4 s, 60 s |
  | E | `3748d08` (the last recheck), served into my browser only | whole city, a baseline for the load |
  | D | HEAD with two counters added (served into my browser only) | harbour with two ships (`view=harbour&ship=2`), a turn every 4 s, 60 s |

- **What the probe records:** every frame over 25 ms, and each redraw's steps (`window.__rebuild`).
- **The two counters in run D,** in a copy of HEAD's script and nowhere else:
  - a log of each smoke run as it starts, and whether a redraw or a turn started it;
  - the boats' positions. My probe sampled them every 50 ms, logging any hull that moved more than a tile in that time and any change in the number of boats.
- Raw figures in `logs/qa_c2c3/recheck2_out.txt` (git-ignored); the summary script is `logs/qa_c2c3/recheck2_sum.py`.

## Figures

**Frame times** (the first 6 s hold the page's own start):

| Run | Frames over 50 ms | Frames over 100 ms | Worst after 6 s | Worst on a bay redraw |
|---|---|---|---|---|
| A, HEAD, whole city | 6 | 1 | 117 ms (ground step of 98 ms, on a redraw without the bay) | 50 and 84 ms |
| B, HEAD, builder's view | 11 | 0 | 84 ms | 84 and 83 ms |
| C, HEAD, plaza | 7 | 0 | 84 ms (100 ms at the first redraw, during the page's start) | none over 33 ms, and 67 ms |
| E, `3748d08`, whole city, same machine | 37 | 7 | 117 ms (918 ms at start) | 317 ms (a bay step of 237 ms) |
| D, HEAD with counters, harbour | 27 | 4 | 184 ms | 184 and 67 ms (the load was high, as run E shows) |

**The bay's rebuild in steps:**
- Each bay rebuild now runs over 12 to 20 frames. The cut parts take 8 to 10 ms each, as built.
- The last part is not cut. Before the last cut and after it, it took:
  - 33 and 44 ms, then 35 and 62 ms (run A);
  - 33 and 63 ms, then 35 and 77 ms (run B);
  - 25 and 43 to 44 ms (run C);
  - 177 and 91 ms in run D, under load.
- That last part is now the longest step on a bay redraw, and the 83 to 84 ms frames in A and B fall on it.
- **The builder's figures:** 50.1 ms worst, and bay steps of at most 25 ms. The steps did not hold on this machine. The size of the gain did hold: in the last recheck, the bay's first step alone was 89 to 197 ms.

## Findings

**Finding 1 (C2), the bay half: FIXED.**
- The bay's first step, which held frames of 100 to 234 ms in the last recheck, is now cut into 8 to 10 ms pieces.
- On bay redraws, the worst frames are 50 to 84 ms in runs A, B and C.
- The longest frames left come from several steps, not from one cause:
  - the bay's uncut last part (up to 77 ms);
  - the ground (98 ms once, in run A, on a redraw without the bay);
  - the faces (35 to 67 ms).
- These figures sit near the machine's noise today.

**The observation from the last recheck (a turn's own smoke run): FIXED.**
- In run D, 13 map turns each started exactly one smoke run, and it was the redraw's.
- A run of the turn's own started only on turn 0 (the page's start) and turn 6 (a turn that did not change the map), as it should.
- No turn started two.

**Boats after a bay rebuild: NOT FIXED.** This predates this commit. It is the first note's observation 8, now measured.
- **What is right:** in every run, the boats' own check found no hull on land, on a placed thing or on another hull, and none moving stern first. Between rebuilds, no hull moved more than a tile in 50 ms.
- **What is wrong:** at each bay rebuild, `bayMaker`'s last part empties `boats` and makes the small boats again.
  - By day it puts them at a fresh spot near the harbour; at night or in a squall, at their moorings.
  - The ships are not made again at all.
- **In run D:**
  - the number of boats fell from 6 to 4 at the end of the first bay rebuild (10.2 s), and from 5 to 4 at the end of the second (22.4 s);
  - the two galleons brought in with `ship=2` vanished from the harbour at the first rebuild;
  - ships came back only when later ones sailed in (the count rose again at 20.2, 24.3 and 28.8 s).
- **Not new:** the script at `3748d08` does the same, and before C2 it happened at every 1586 turn. C2's bay key made it rarer: twice in the first 15 turns of each run here.
- **Why it matters:** a viewer watching the harbour sees a ship vanish, and the boats jump.

**NEW PROBLEM: none found.**
- **Two redraws at once:** the cut bay reads the map across several frames while the boats sail the old bay. No second redraw started inside one, because `reloading` holds it off.
- **Smoke:** in every run, the smouldering count (sampled every 50 ms) went from 0 at the page's start to 69, then 67, then 0 as the fire died out. It never dropped to nothing and came back.
- **Not checked this time:** script errors; this probe does not record them.
