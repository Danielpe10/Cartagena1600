# Studio QA recheck 2: the fire's mark over a ruin's window, with a gap of wall (Vista 3D)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). This rechecks `2026-12-21_studio-qa_vista3d-ruins-lick.md` on branch `vista-3d-camera` at `7f4caa8`. In that commit:*
- *`props.ruin.burn.lick` is back at 0.95.*
- *A new key, `lick_gap` 0.5, starts the mark half a block above the window hole: `l0 = y + (1.5 + gap) * B` in `buildRuin`.*
- *I checked the diff from `941a7ee`: nothing else changed in `static/` or `studio/voxels.json`.*

*I did not open the builder's `logs/fix/ruin/zoom_gap.jpg`; the pictures here are my own. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP.** The hole and the mark are now two things on every window, and the mark shows wherever it is drawn. The gap does not read as a stripe, and no mark is lost. One observation about how the mark reads (below).

## What I checked
I counted with a copy of the page's script that records every window and its mark (`logs/qa_ruins3/main_gapprobe.js`; the code itself was not edited), on the 1586 layer.

**1. Two things on all 60 windows? Yes.**
- All 60 windows get a mark; none is dropped.
- Every mark now has wall between it and its hole:
  - on 40 windows that wall is the smoked upper part (0.82);
  - on 20 it is the plain wall (0.6).
- On a pale wall, with the gap on the smoked part:

  | Pair | Contrast |
  |---|---|
  | the mark against the gap | 1.32:1 |
  | the hole against the gap | 1.46:1 |

  Without the gap, the mark against the hole was 1.10:1.
- On screen, measured in `gap/close.jpg` (the window right of centre, on the smoked part): the mark L 0.009 and the hole 0.005, with the wall between them at 0.017.
- In `g_window.jpg` and `g_close.jpg` each window is a black hole with a separate dark mark above it. At 0.95 without the gap they made one tall slot.

**2. Is the mark visible on the plain wall? Yes, but few marks are there.**
- 56 of the 60 marks lie on the smoked part and 4 on the plain wall.
- On the plain wall the mark stands at 2.11:1 against the wall on a pale wall (1.64 on a bohío).
- On the smoked part it stands at 1.32:1. That is the same as at 0.95 before, and it shows: the mark is L 0.009 beside the wall's 0.017.

**3. Is the gap a problem? No.**
- **Not a pale stripe.** On 40 windows the gap is the smoked wall's own dark tone, so it does not read as pale.
- On the 20 where it is plain wall, it is a thin lighter line, 1–2 pixels at the ruins framing (`g_ruins.jpg`, `g_rose.jpg`). It reads as the wall over the window, a lintel.
- **Mark height.** 34 marks are a full block tall and 26 half a block. The 26 are cut by `h - cap`.
- All 26 half-block marks run straight up into the charred top: a mark at 0.95 under a top at soot. There the char seems to come down toward the window. That reads as burning, not as a fault, and no mark is too short to see at the close framing.

**4. Night (`day=0.95`, `g_close_n.jpg`, `g_ruins_n.jpg`).**
- The hole and the mark stay two dark shapes, with wall between them. Nothing is lost and nothing glows.
- See the observation.

## Checklist (items this change can touch)
```
A5 PASS
F2 PASS   No page errors in 12 loads (5 with the gap, 5 without, 2 counting the windows).
```

## Observation
**OBSERVATION (how the mark reads).** `g_close.jpg`, `g_close_n.jpg`, `g_rose.jpg`: the mark is a dark rectangle a little wider than the hole, nearly as dark as it, with a band of wall between.
- Close up, and more so at night where hue is lost, a window can read as two openings stacked: a window with a smaller dark one above it, rather than a window with soot above it.
- At the game's usual distance (`g_ruins.jpg`, `g_wide.jpg`) it reads as a dark smudge over the window, which is what was asked.
- Not a fault against a rule. If Daniel finds the stacked look odd, the mark could taper toward its top or be cut unevenly, so it reads as a smear and not as an opening.

## How this was reviewed
- **Server:** only 5000 (1586), pages loaded with `auto=0`. Nothing was stopped, restarted or stepped, and ports 5001 and 5040 were not touched.
- **Pictures:** headless Chrome on DevTools ports 9588–9591, with the scripts in `logs/qa_ruins3/`.
  - "gap" is HEAD as served.
  - "no gap" is HEAD with `VOXPATCH='{"props.ruin.burn.lick_gap":0}'` in that browser only. That is the 0.95 look of before 941a7ee.
  - Queries: `shot=plaza&season=dry` at `137,313,9` (close), `140,312,22` (ruins) and `124,316,48` (wide); close and ruins also with `day=0.95`.
- **Files:** raw pictures in `logs/qa_ruins3/gap/` and `nogap/`; pairs in `logs/qa_ruins3/g_*.jpg`; on-screen colours from `sample3.py`, with the boxes drawn in `marked3.jpg`.
- I edited no code or data and committed nothing. I stopped only the Chrome processes my scripts started.

VERDICT: SHIP. One observation for Daniel: close up and at night a window and its mark can read as two openings stacked.
