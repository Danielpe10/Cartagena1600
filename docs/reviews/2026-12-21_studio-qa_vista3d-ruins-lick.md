# Studio QA recheck: the fire's mark over a ruin's window, 0.95 → 0.85 (Vista 3D)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). This rechecks observation 3 of `2026-12-19_studio-qa_vista3d-ruins-marks.md` on branch `vista-3d-camera` at `941a7ee`. That commit changes `props.ruin.burn.lick` from 0.95 to 0.85, and the code's default to match; I checked that nothing else in `static/` or `studio/voxels.json` changed. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP WITH FIXES: the fire mark.**
- The window and its mark no longer merge into one tall slot. That part is fixed.
- But on two-thirds of the windows the mark now vanishes into the darkened upper part of the wall, the band the data calls `smoked`.
- So the ruins have lost most of their fire marks.
- This is my own error. My note of 2026-12-19 suggested "about 0.85" and checked it against the plain wall and the hole only. It did not check the smoked band, which is where most marks fall.

## What I checked
**1. Do the hole and the mark read as two things at game distance? Yes.**
- `l_ruins.jpg`, `l_close.jpg`: at 0.95 every window is a tall dark slot. At 0.85 each is a short black hole, a window.
- The hole against the mark on a pale wall: 1.10:1 at 0.95, **1.37:1** at 0.85.
- Measured on screen (`close.jpg`, the window right of centre): mark L 0.009 at 0.95 and 0.016 at 0.85, over a hole of 0.005.

**2. Does the mark still read as a burn mark? Only where it lies on the plain wall. Mostly it does not show at all.**
- **Where the marks fall.** I counted with a copy of the page's script that records each mark's place (`logs/qa_ruins3/main_lickprobe.js`; the code itself was not edited). The 1586 layer has 60 marks:
  - 40 lie wholly on the smoked upper part (0.82 of the way to soot);
  - 16 straddle it and the plain wall;
  - 4 lie wholly on the plain wall (0.6).
  - The first window's mark starts 3.5 blocks up. The smoked part starts at 45–65% of the wall below the top, so on most walls the mark is already inside it.
- **On the smoked part, 0.85 against 0.82 is 1.06:1 on a pale wall** (1.05–1.10 across the walls; it was 1.32 at 0.95).
  - On screen it is the wall's own colour. Mark `#1f2223` (L 0.016) beside smoked wall `#202425` (0.017) at the same height. At 0.95 the mark was 0.009, plainly darker.
  - `l_window.jpg`: over the right-hand window the mark has gone.
- **On the plain wall, 0.85 reads as a burn mark:** a darker smear above the window, 1.69:1 against the wall. It is darker than the wall, not a lighter patch. The builder's `logs/fix/ruin/zoom_lick.jpg` shows this case: its lower window. Its upper window's mark is gone, as in my pictures.
- **No single share fixes both.** On a pale wall, between the smoked part (0.82) and the hole (soot, 1.0):

  | Mark | against the smoked part | the hole against the mark |
  |---|---|---|
  | 0.85 | 1.06 | 1.37 |
  | 0.90 | 1.19 | 1.22 |
  | 0.95 | 1.32 | 1.10 |

  At best both steps are about 1.2:1, too little to read at game distance.

**3. Night (`day=0.95`, `l_close_n.jpg`, `l_ruins_n.jpg`).**
- The same as by day. At 0.95 the windows were tall black slots. At 0.85 they are short holes, and the marks above them do not show, except the few on the plain wall.
- Nothing is lost or wrong otherwise.

Rain (`l_ruins_r.jpg`) shows the same.

## Checklist (items this change can touch)
```
A5 PASS
F2 PASS   No page errors in 13 loads (6 at 0.85, 6 at 0.95, 1 counting the marks).
```
OBSERVATION (not a rule; this is what was asked):
- `l_window.jpg`, `l_ruins.jpg`: on most ruin windows the fire's mark no longer shows. The ruins read a little cleaner than at 0.95, against Daniel's "too clean to be ruins" (2026-12-17).

## Fix needed
The colour alone cannot separate a mark on the smoked part from both its neighbours. Some ways, for the builder and Daniel to choose:
- **(a)** Draw the mark only where it lands on the plain wall: 4 whole and 16 partial marks of the 60 now.
- **(b)** Separate the mark from the hole by its shape: a band of wall between them, or a narrower flame-shaped mark. It can then stay near soot (0.95) and still not read as a taller window.
- **(c)** Give the mark its own share by the part of the wall under it: 0.85 on the plain wall, near soot on the smoked part with (b)'s gap.

## How this was reviewed
- **Server:** only 5000 (1586), pages loaded with `auto=0`. Port 5001 was not needed. Nothing was stopped, restarted or stepped, and port 5040 was not touched.
- **Pictures:** headless Chrome on DevTools ports 9585–9587, with the scripts in `logs/qa_ruins3/`.
  - "0.85" is HEAD as served.
  - "0.95" is HEAD with `VOXPATCH='{"props.ruin.burn.lick":0.95}'` in that browser only.
  - Queries: `shot=plaza&season=dry` at `137,313,9` (close) and `140,312,22` (ruins), plus `124,316,48` (wide), each also with `day=0.95`; ruins also with `season=rainy&rain=1`.
- **Files:** raw pictures in `logs/qa_ruins3/lick85/` and `lick95/`; pairs in `logs/qa_ruins3/l_*.jpg`. The share table is from `contrast.py`'s functions. The on-screen colours are from `sample2.py`, with the boxes drawn in `marked2.jpg`.
- I edited no code or data and committed nothing. I stopped only the Chrome processes my scripts started.

VERDICT: SHIP WITH FIXES: the fire's mark (it no longer merges with the window, but on 40 of 60 windows it vanishes into the smoked upper wall).
