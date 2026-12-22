# Studio QA: the ruins' burn marks read from the house colour (Vista 3D, plan B4)

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: branch `vista-3d-camera` at `71af7a7`. That commit changes `buildRuin` in `static/vista3d/main.js` and `props.ruin.burn` in `studio/voxels.json`, on Daniel's ruling "bring the burn marks back from the house colour". It answers observation 2 of `2026-12-19_studio-qa_vista3d-ruins-soot-maria-merge.md`. I did not open the builder's `logs/fix/ruin/pair_*.jpg`; every picture here is my own. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP.** Both rulings hold together:
- The marks are back. At game distance the charred tops show again, and the smoked upper band shows on the near walls.
- The ruins are still darker than before Daniel's first ruling. Each still takes its own house's hue.

Three things are for Daniel to see (observations 1–3). Observation 1 matters most: the plain wall is lighter than the version he approved after "darken toward soot", and the record does not say so.

## Checklist (the items this change can touch; the rest were not changed by it)
```
A4 PASS
A5 PASS   new/wide.jpg: ruins, burnt houses and sound houses keep one palette family. The ruins sit between sound and burnt in tone, with a dark line along their tops.
A6 PASS
B1 PASS   new/ruins.jpg, new/ruins_r.jpg, new/ruins_n.jpg: the ruins stand off the street and the block ground by day, in rain and at night.
F2 PASS   No page errors in any of the 31 loads (all three versions, and contact sheet pages 1–6).
```
Burnt houses (`trip_burnt.jpg`) are the same in all three versions, as they should be: `buildHouse` is not touched.

## What I see (each sheet is original | previous | new)
I took the same pictures with three versions of the code, on the 1586 layer (port 5000):
- **original:** the parent commit's code with `was` 0.35.
- **previous:** the parent commit's code with `was` 0.7.
- **new:** HEAD.

`logs/fix/ruin/main_prev.js` is byte-identical to `git show 71af7a7^:static/vista3d/main.js`. I checked.

- **Charred tops: back.**
  - `crop_blue.jpg`, `crop_rose.jpg`, `crop_ochre.jpg`, `crop_grey.jpg`: in "previous" the top courses are barely darker than the wall.
  - In "new" every broken top is a near-black band, and the stepped silhouette reads again.
  - `crop_wide.jpg`, at the wide framing: the tops read as a dark outline on every ruin.
  - The top is now pure soot (`charred` 1.0). It is the same warm brown-black on every ruin, so on the blue ruin it reads brown, not blue (`crop_close.jpg`). That is right for char.
- **Smoked upper part: shows on near and medium walls.**
  - `zoom_rose.jpg` and `crop_blue.jpg`: the upper part is a visible step darker than the lower.
  - At the wide framing it merges into the dark top.
- **Patches: still faint.**
  - On a pale wall a patch against the plain wall is 1.37:1. Originally it was 1.33:1; previously 1.14:1.
  - So they are back to their first strength. They were never strong: I cannot pick them out at game distance in any version.
- **Licks over windows: they read as part of the window, not as a separate mark.**
  - `zoom_window.jpg`, an enlarged window from `close.jpg`. In "original" the lick (an effective share of 0.87) is a grey band clearly lighter than the black hole under it.
  - In "previous" (0.94) and "new" (0.95) the lick is nearly the hole's colour. The hole is drawn in `P.soot`, which is 1.0.
  - Measured on screen: the lick area has L 0.015 above a hole of 0.005 in "original", and 0.009 above 0.005 in both "previous" and "new".
  - So from game distance the hole and its lick make one tall dark slot. It reads as a taller window, not as a fire mark above a window.
  - This change did not bring that step back. See observation 3.
- **Darker toward soot: yes, compared with the original, but lighter than "previous" on the plain wall.**
  - Measured on screen, on the sunlit pale-blue face (`close.jpg`): wall L 0.098 original, 0.055 previous, 0.077 new.
  - In the pictures the new walls sit between the other two. Darker tops and upper bands pull the whole ruin back toward "burnt". See observation 1.
- **The house's own colour: holds.**
  - Blue, rose, ochre, cream-grey and the bohíos' brown each stay plainly their own (`crop_wide.jpg`, `crop_bohio.jpg`).
  - The walls are less muddy than "previous": the lower wall now keeps 40% of its own colour, not 25%.
- **Night** (`crop_ruins_n.jpg`, `crop_bohio_n.jpg`, `day=0.95`).
  - The black tops draw each ruin's outline against the night street.
  - The walls are a little lighter than "previous", so the pale grey ruin on the left is easier to see than in the last review (that review's observation 1).
  - Nothing goes black or is lost. The burnt quarter still reads as a dark mass, as before.
- **Rain** (`crop_ruins_r.jpg`, `season=rainy&rain=1`). All ruins stay readable, and none goes black. The tops read as dark outlines, as in the dry pictures.

## The marks' contrast, computed from the data
`logs/qa_ruins3/contrast.py` follows the code exactly:
- It applies `sooted()`'s lerp toward `#3a332c` and rounds to 8 bits as `getHexString` does.
- It computes WCAG relative luminance.
- It gives each part's ratio against the plain wall.

| Wall | Top : plain (orig / prev / new) | Smoked : plain (orig / prev / new) | Patch : plain (orig / prev / new) |
|---|---|---|---|
| pale blue `#9cc3d5` | 2.53 / 1.55 / **2.33** | 1.52 / 1.23 / **1.59** | 1.33 / 1.14 / **1.38** |
| white `#f1ead8` | 3.26 / 1.80 / **3.01** | 1.67 / 1.30 / **1.81** | 1.41 / 1.20 / **1.48** |
| ochre `#e6b85e` | 2.53 / 1.57 / **2.34** | 1.51 / 1.24 / **1.59** | 1.33 / 1.16 / **1.37** |
| rose `#dc9c82` | 2.25 / 1.46 / **2.08** | 1.44 / 1.20 / **1.50** | 1.28 / 1.13 / **1.32** |
| stone `#bfae8a` | 2.32 / 1.49 / **2.14** | 1.45 / 1.21 / **1.52** | 1.29 / 1.14 / **1.32** |
| bohío `#a68a5f` | 1.88 / 1.33 / **1.75** | 1.34 / 1.14 / **1.36** | 1.23 / 1.10 / **1.23** |
| grey `#7d7265` | 1.56 / 1.22 / **1.48** | 1.23 / 1.10 / **1.25** | 1.15 / 1.07 / **1.16** |
| dark grey `#6f655a` | 1.43 / 1.18 / **1.36** | 1.19 / 1.08 / **1.19** | 1.13 / 1.06 / **1.12** |

- **The builder's 2.3:1 on a pale wall is right:** 2.33 on pale blue, 2.34 on ochre. The white wall reaches 3.0.
- **The top recovers about 85% of its original step on every wall.** The smoked band and the patches are slightly *stronger* than originally, because the plain wall is darker and they are set further toward soot.
- **Grey and stone walls.** Stone goes from 1.49 to 2.14 and is fine. The two greys (`#7d7265`, `#6f655a`) only go from 1.2 to about 1.4. They cannot get much more, because they start near soot.
  - Neither grey is used by any ruin in the live maps: they are the `scorched` palette, which only burnt houses use.
  - The 1586 ruins take `grand`, `work` and `trade` walls, and the bohíos `#a68a5f`. The weakest ruin in the game is the bohío, at 1.75:1.

**The effective shares of the way to soot,** from the house's own colour:

| | plain | patch | smoked | top | lick |
|---|---|---|---|---|---|
| original | 0.454 | 0.597 | 0.662 | 0.903 | 0.87 |
| previous | 0.748 | 0.814 | 0.844 | 0.955 | 0.94 |
| new | 0.60 | 0.75 | 0.82 | 1.00 | 0.95 |

Area-weighted over a ruin wall 4 blocks high, my estimate:
- Lower part 55% of the wall below the cap, one patch in four, smoked above, half-block cap.
- Mean share: 0.61 original, 0.82 previous, **0.76 new**. The new ruin keeps about three-quarters of the darkening as a whole, but only half of it on the plain wall.

## Buildings with no house colour (`rule.body` fallback)
**They changed, and the commit does not say so.**
- **The code, before:** `col = was ? sooted(was, burn.was) : rule.body`. The fallback colour was *not* pre-darkened, so its plain wall was 0.16 of the way to soot.
- **The code, now:** the fallback takes the same shares as every ruin, so its plain wall is at 0.6.
- **Where the fallback is reached.**
  - In the live maps: nowhere. All 40 `en_ruinas` placements on the 1586 layer get a `was` from `/api/spectate/stages`, and all of their house kinds have a colour. The 1600 layer has no ruins at this turn.
  - It is reached on the contact sheet (`sheet=N`, the one `tools/voxel/voxel.py` uses), which stands the `ruina_*` kinds directly with no `was`.
- **`pair_sheet3.jpg`** (contact sheet page 3 of 31, previous left, new right): `ruina_iglesia`, `ruina_casa_baja`, `ruina_bodega` and `ruina_madera` go from near-clean to dark. `ruina_iglesia` goes from pale grey to dark grey.
  - That makes the sheet agree with the game, which is arguably a fix.
  - But it is a visible change that neither the commit message, the `about`, nor the plan row mentions.
- Page 4 holds `ruina_portales`, `ruina_molino` and `ruina_tahona`, and is affected the same way. I took no "previous" picture of page 4.

## The data note's history (`props.ruin.about`)
| Claim | Check |
|---|---|
| B4 took the walls first 0.35 of the way to soot, the marks as shares of that darkened colour | True (parent commit's code). |
| 'was' went to 0.7 | True (`12cdb11`). |
| the charred top against a pale wall 1.6:1, was 2.5:1 | True: 1.55 and 2.53 on pale blue. |
| the plain wall 0.6 (darker than the 0.45 before the ruling) | True: 0.454. **But it leaves out that it is lighter than the 0.75 Daniel approved after "darken toward soot"** (observation 1). |
| the top at soot | True (`charred` 1.0 = `#3a332c`). |
| on a pale wall about 2.3:1 | True: 2.33. |

The new plan row (`docs/view/VISTA_PLAN.md`, line 59) gives the same figures and has the same omission. The row above it, line 58, keeps its own record: "a ruin's walls go 0.7 ... lower wall about 0.75". It still points at `props.ruin.burn.was`, a key that now means something else: the plain wall's share from the house colour, 0.6. A reader of line 58 alone would take 0.7 as current. A "(superseded below)" would prevent that.

The brief for this review said "before the darkening ... the top 0.85". It was 0.90: 0.35 + 0.65 × 0.85. 0.85 was the raw share. This figure is not in the committed text.

## Observations
- **OBSERVATION 1 (the trade the change makes).** Daniel ruled "darken the ruins toward soot", approved a plain wall at 0.75, then ruled "bring the burn marks back".
  - The change answers the second ruling by lightening the plain wall from 0.75 to 0.6.
  - That is half-way back to the original 0.45 on the largest surface of each ruin. On screen, the sunlit pale-blue wall goes from L 0.055 to 0.077; the original was 0.098.
  - The ruin as a whole stays mostly dark (area mean 0.76 against 0.82), because the tops are now full soot and the smoked band is darker.
  - This trade is forced: soot is the floor, so a plain wall at 0.75 leaves a pale wall's top no more than about 1.7:1. The builder chose the middle.
  - Daniel should see it said plainly. The `about` and the plan row say only "darker than the 0.45 before the ruling".
- **OBSERVATION 2 (contact sheet).** Ruins with no house colour (the contact sheet's `ruina_*` kinds) are now darkened as much as the game's ruins, where before they stood near-clean. See the section above and `pair_sheet3.jpg`. This is undocumented. Anyone comparing a new contact sheet with an old one will see it.
- **OBSERVATION 3 (licks).** The fire mark over a window (`lick` 0.95) is all but the colour of the window hole (`P.soot`, 1.0), as it already was at 0.94.
  - From game distance the hole and the lick read as one tall dark slot.
  - In the original (0.87) the lick was a lighter grey band above a black hole, and read as a mark.
  - If Daniel wants the licks to read as licks, `lick` should sit clearly below 1.0. About 0.85 would keep it well off both the 0.6 wall and the hole.
- **OBSERVATION 4 (patches).** At 0.75 against 0.6 the stained patches are as strong as they ever were (1.37:1 on a pale wall). They still do not show at game distance in any version. Not a regression.

## How this was reviewed
- **Servers.** Only the shared ones, by loading pages with `auto=0`: 5000 (1586) and 5001 (1600, map data only). Neither was stopped, restarted or stepped. Port 5040 was not touched.
- **Pictures.** Headless Chrome over DevTools on ports 9580–9584. The scripts are `logs/fix/lib.mjs` and `shots.mjs`, copied into `logs/qa_ruins3/` with their own profile folder and `auto=0` added to every query.
  - **"new":** `QAMAIN=static/vista3d/main.js`.
  - **"previous":** `main_prev.js` with `VOXPATCH` `{grime 0.16, patch 0.38, smoked 0.48, charred 0.85, was 0.7}`.
  - **"original":** the same with `was` 0.35.
  - **Queries:** `shot=plaza&season=dry` at `140,312,22` (ruins), `112,320,22` (burnt), `124,316,48` (wide), `137,313,9` (close) and `86,329,20` (bohíos). Ruins, wide and bohíos also with `day=0.95`; ruins and bohíos also with `season=rainy&rain=1`. Contact sheet pages 1–6.
- **Files.** All in `logs/qa_ruins3/`.
  - Raw pictures: `orig/`, `prev/`, `new/`, `sheet_new/`, `sheet_prev/`.
  - Sheets: `trip_*.jpg`, `crop_*.jpg`, `zoom_*.jpg`, `pair_sheet3.jpg`.
  - Scripts: `contrast.py` (the table), `sample.py` (on-screen luminance), `trip.py`, `zoom.py`, `mark.py`.
  - The maps and stages I read: `map1586.json`, `map1600.json`, `stages.json`.
- **Worktree.** It has uncommitted changes from someone else's work: `spectate.py`, `docs/view/VISTA_PLAN.md`, the ontology files and a test. None of them is in `static/` or `studio/voxels.json`, so the pictures show HEAD's look. I read the plan row at HEAD (`git show 71af7a7`).
- I edited no code or data and committed nothing. I stopped only the Chrome processes my scripts started; none is left running.

VERDICT: SHIP. Observation 1 (the plain wall lightened from 0.75 to 0.6, unsaid in the record) and observation 2 (the contact sheet's ruins darkened, undocumented) are for Daniel. Observation 3 (licks merge with the window holes) is a suggestion.
