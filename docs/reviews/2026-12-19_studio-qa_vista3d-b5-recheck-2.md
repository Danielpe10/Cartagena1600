# Studio QA second recheck: Vista 3D, B5 (the follow eye's distance) and the drying

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), the same subagent that wrote `2026-12-19_studio-qa_vista3d-b4-b5-b7-recheck.md`. Subject: commit `57833b3` on `vista-3d-camera` (HEAD). It is checked against new problem A of that note (the follow eye losing distance) and observation B (the wet carried into dry turns). Filed as returned; nothing here has been fixed.*

**Verdict, B5 (the follow camera): SHIP.** Problem A is fixed:
- Over 9 minutes on two layers, the eye held 11 tiles in every settled sample.
- It never went below the street angle, and no swing frame entered a building.
- The settle and the hand's swings no longer fight each other.

Two observations follow; neither is a fault. Observation B, the drying, is also fixed: the wet in dry turns is about a third of what it was.

## What was done

- **Servers.** I ran two servers of my own from this worktree at `57833b3`, with the offline brain, the real map and seed 1700. Port 5010 ran the 1600 layer and port 5011 the 1586 layer. Both are now stopped. Their run records are `logs/runs/20261219_011629_s1700_1600` and `..._1586` (git-ignored). Ports 5000, 5001 and 5040 were not touched.
- **Probe.** As before: a hidden Chrome on the real graphics chip, 1920 by 1080, follow mode at 12 s a turn, one browser at a time. The browser alone is served the page's script at HEAD plus one line that exposes the camera and state. Each run took 4 samples a second of three's ray test and `window.__follow()` (distance, elevation), recorded every frame of every swing, and took pictures.
- **Runs.**
  - Follow: 300 s on 1600 (`logs/qa_recheck/r2/f1600`) and 240 s on 1586 (`r2/f1586`).
  - Light: 180 s of `__light()` on 1600, two samples a second, covering turns 30 to 45 (`r2/season`).
- **Code read.** The diff of `57833b3`. `pickFollowed` now sets `swing = null; hiddenFor = 0` when it starts a glide, and `swing = null` on the first cut. `weather.wet.dry_s` is 30 → 15.

## Findings

**A (B5, the follow eye loses distance and sinks): FIXED.**

| | 1600, 300 s | 1586, 240 s | 1600 at `3748d08` |
|---|---|---|---|
| Settled samples at 11 tiles | 750 of 750 | 721 of 721 | (went 11 → 8.02 → 3) |
| Settled under 10 tiles | 0 | 0 | (not sampled then) |
| At the lowest angle (7.2°) | 0 | 0 | 124 of 745 (17%) |
| Settled elevation 22°-32° | 582 (78%) | 708 (98%) | 459 |
| Settled elevation 45° or more | 79 (10.5%) | 0 | 71 |
| Mean / highest settled elevation | 30.9° / 66.3° | 26.5° / 36.3° | |
| Swing frames inside a building's box | 0 (29 swings) | 0 (7 swings) | 62 |
| Swing frames under 1 tile from one | 0 | 0 | 480 |
| Eye within 1.5 tiles of a building, settled | 0 | 0 | 73 |
| Speaker hidden, settled | 4.8% (36 of 750) | 1.8% (13 of 721) | 3.6% |
| Longest hidden run | 0.75 s | 0.25 s | 1 s |
| Swings / settles | 18 / 11 | 6 / 1 | 30 / 8 |
| Script errors | none | none | |

- **Pictures.** The contact sheets `r2/f1600/sheet_t.jpg` and `r2/f1586/sheet_t.jpg` show the eye settled at street distance, with the speaker in the middle. There is no hat or wall filling the frame, as there was at turn 21 before.
- **Quick re-swings** (a swing for the same person within 4 s of a settle): none on either layer. On `3748d08` there were two.
- **Settles cut short.** Four of the 11 settles on 1600 were cut short by the next glide, after 0.45 s to 1.76 s of their 2 s. That is the new `swing = null` at work. A cut-short settle does not move the eye; the glide starts from wherever it stands (code read; not measured frame by frame).

**Hidden share (not a fault).** The 1600 share of 4.8% is higher than both earlier runs on 1600 (0.6% at `fa70096`, 3.6% at `3748d08`). The samples show where it comes from:
- 24 of the 36 hidden samples are at the street angle (26.3°), mostly as a new speaker is reached. The swing clears them within the rule's `wait_s` of 0.3 s plus a 0.9-s swing; the longest run was 0.75 s, against 1 s at `3748d08`.
- The other 12 are at a raised angle, 9 of them in one episode near the end of the 1600 run (about 274-290 s): Taller Moreau, then Casa de Moneda.
  - Three rising swings in a row (+20°, +10°, +10°) did not clear Taller Moreau.
  - The glide to Casa de Moneda kept the raised angle, so the eye stood at 56°-66° for several seconds, partly hidden, until a settle brought it down 40°.
- That is the approved behaviour (rise when hidden, settle after 3 s clear), working on a hard case. The town's speakers differ from run to run, so the share is not a measure of this change.

**Observation C (1586, for the record).** `r2/f1586/t_05.jpg`, turn 7 at night, Confitería Porras:
- The eye stands at 11 tiles and 26°, as approved.
- But the half of the picture nearest the eye is filled by dark brown blocks (burnt houses, by their colour), and the speaker is barely seen over their ridge.
- Three's ray test counts him as seen, so no swing comes.
- The darker burnt houses (B4, finding 3) make such a picture read heavier at night than it did. No change is asked; it is noted for Daniel's eye.

**B (B7, the wet carried into the dry turns): FIXED.** Daylight samples in dry turns:

| | `3748d08` (dry_s 30), turns 57-65 | `57833b3` (dry_s 15), turns 30-45 |
|---|---|---|
| Mean wetness | 0.27 | 0.16 |
| Wet above what the turn's own rain makes | mean 0.23, over 0.2 in 52 of 84 samples | mean 0.09, over 0.2 in 21 of 91 |
| Wetness over 0.3 | 43 of 84 | 24 of 91 |
| Time to dry (below 0.05) after a squall, little rain after | 13.5-15.5 s | 2-9 s |

- At `roof` 0.3, the dry-turn roofs are now about 5% darker on average, against about 8% before. The worst dry turns before were 10-13%.
- Some wet in dry turns is not carried over. Dry turns have their own drizzle of 0.16 to 0.19, and with `full` 0.5 that soaks to 0.32-0.38 by itself (turns 34, 41, 42, 45). That comes from the weather data, not the drying.
- One squall of 0.55 in a rainy stretch still took 28.5 s to dry, as rain kept falling; that is correct.

## Housekeeping

- My servers on 5010 and 5011 are stopped; no Chrome or node processes of mine remain.
- Scratch files and pictures are in `logs/qa_recheck/r2/` and `logs/qa_recheck/follow3.mjs` / `season2.mjs` (git-ignored).
- No other file was edited, and nothing was committed.
