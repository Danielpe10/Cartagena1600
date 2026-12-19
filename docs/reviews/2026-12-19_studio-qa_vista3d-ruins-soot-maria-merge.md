# Studio QA: the ruins darkened toward soot, and María Mulata merged in (Vista 3D, plan B4 and B1)

*2026-12-19. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: branch `vista-3d-camera` at `12cdb11`. That commit raises `props.ruin.burn.was` from 0.35 to 0.7 in `studio/voxels.json`, on Daniel's ruling "darken the ruins toward soot" (finding 4 of `2026-12-18_studio-qa_vista3d-b4-b5-b7.md`). Also reviewed: the merge `78aaff2` of `vista-3d-maria`. I did not open the builder's `logs/fix/ruin/compare.jpg`. Filed as returned; nothing here has been fixed.*

**VERDICTS**
- **1. The ruins toward soot: SHIP.**
  - The pale blue ruin now reads burnt: a dark slate blue, no longer clean plaster.
  - Every ruin still takes its own house's hue: blue, rose, ochre and grey are each still plain.
  - The burn marks still show, but with about half their contrast. The stained patches are close to gone.
  - Ruins do not merge with the ground. Beside burnt houses they are now told apart by shape (no roof, a broken top), not by tone.
  - Two observations for Daniel, neither blocking: night, and the marks (below).
- **2. María Mulata merged in: SHIP.**
  - She renders the same as in the reviewed recheck, picture for picture.
  - The merge kept both probe lines, each once.
  - `window.__follow()` answers and follows.
  - No errors in the page.

## 1. The ruins (`props.ruin.burn.was` 0.35 → 0.7)

### Checklist (the items this change can touch; the rest were not changed by it)
```
A4 PASS
A5 PASS   after/wide.jpg: ruins, burnt houses and sound houses keep one palette family; the ruins sit between sound and burnt in tone.
A6 PASS
B1 PASS   after/ruins.jpg, after/wide.jpg: the ruins stand off the sand-coloured street and block ground clearly by day and in rain.
F2 PASS
```

### What I see
- **The pale blue ruin** (`pair_blue.jpg` and `pair_blue_close.jpg`, left 0.35, right 0.7).
  - Before: pale sky blue with dark caps, the "clean" ruin of finding 4.
  - After: a dark slate blue. It reads as a burnt shell, and it is still plainly the blue house's ruin.
  - The charred caps and window holes still read. The smoked upper band is faint.
  - The fire marks over the windows (the "licks") are not visible at this distance either before or after.
- **The rose, ochre and grey ruins** (`pair_brown.jpg`, `pair_grey.jpg`, `pair_bohios.jpg`). Each goes darker and browner and keeps its hue: rose to a dark brick, ochre to olive, pale grey to khaki-grey. B4's "a ruin takes its building's colour" holds.
- **Against burnt houses** (`pair_bohios_zoom.jpg`, 1586 layer, at=86,329: ruins at 82–91 × 328–333 with burnt houses at 80,328, 80,333, 86,333 and 89,332).
  - Ruin walls are now about as dark as the burnt houses' walls.
  - The two still read apart: the burnt houses have whole walls and a near-black roof, the ruins a broken top and no roof.
  - On a sunlit face, a burnt house can look lighter than the ruin in shade beside it (top left of the zoom). That is the light, not the data: a ruin's lower wall is 0.75 of the way to soot, a burnt house's 0.85.
- **Against the floor.** The ruin floor (`#5c5348`) is mostly hidden inside the walls. Outside, the ground is sand, and the ruins stand well off it.
- **Rain** (`pair_rain.jpg`). The ruins go darker and wetter with the town. All of them stay readable; none goes black.
- **Night** (`pair_night.jpg`, `pair_night_ll.jpg`, day=0.95). See observation 1.

### The marks' contrast, computed from the data
I ran `sooted()`'s lerp over every wall colour in `kit.palettes` and `walls`. A mark is the house's colour taken first `was` of the way to soot (`#3a332c`), then a further share of the way: grime 0.16, patch 0.38, smoked 0.48, charred 0.85. The figures below compare the broken top (charred) with the plain wall (grime), as a luminance ratio:

| Wall | was 0.35 | was 0.7 |
|---|---|---|
| pale blue `#9cc3d5` | 2.53 | 1.55 |
| white `#f1ead8` | 3.26 | 1.80 |
| ochre `#e6b85e` | 2.53 | 1.57 |
| rose `#dc9c82` | 2.25 | 1.47 |
| grey `#7d7265` | 1.56 | 1.22 |
| dark grey `#6f655a` | 1.43 | 1.18 |

A patch (0.38) against plain grime (0.16) now differs by about 0.07 of the way to soot. It does not show on screen at game distance.

### Observations
- **OBSERVATION 1 (night).** `pair_night_ll.jpg`, lower left, on the 1586 layer at day=0.95.
  - The pale grey ruin's walls now sit almost at the street's own night tone.
  - The building is still read by its dark broken top and its shadow, not by its walls. Before the change it showed as a faint pale outline.
  - Nothing is black or lost, and the blue and rose ruins still read at night. But a viewer of a night stream sees the burnt quarter as one dark mass.
  - Not a fault against a rule. Daniel may want to see it.
- **OBSERVATION 2 (the marks).** The burn marks now carry about half their contrast (table above). On the grey and stone walls the charred top is barely a step (1.2:1).
  - "Burnt" now comes mostly from the whole wall's colour, not from the marks Daniel asked for on 2026-12-17 ("too clean to be ruins").
  - If he wants both, the mark shares (`grime`, `patch`, `smoked`) could be read from the house's own colour rather than from the already-darkened one. Then the marks keep their step whatever `was` is. That is a suggestion, not a fault.
- **OBSERVATION 3 (wording).** The data's `about` and VISTA_PLAN say a ruin stays "short of a burnt house's 0.85".
  - That holds for the lower wall: 0.70, then grime → 0.75.
  - The smoked upper part comes to 0.84, as dark as a burnt house, and the charred top to 0.955, darker than one.
  - The sentence is true of the wall's base colour only.

## 2. María Mulata merged in (`78aaff2`)

```
E1 PASS   maria/s12_game_eye.png: about door height beside the townsman and the merchant, as reviewed.
E2 PASS
F2 PASS
```
- **The code.**
  - `git diff 7d19f42 12cdb11` (her branch tip to HEAD) does not touch `makeSeller` or `people.maria_mulata`. Her nine colours are as merged.
  - The conflict's resolution (`git show 78aaff2 --cc`) keeps `window.__follow` from this branch and `window.__people` from hers, one line each.
  - There are no conflict markers left. `node --check static/vista3d/main.js` passes.
- **The pictures.** I took her recheck's probe (`c16-vista-maria/logs/qa_maria/qa.mjs`, copied to `logs/qa_ruins2/maria.mjs`) and ran it on the 1600 server (5001, `auto=0`, day=0.4).
  - `maria_pairs.jpg` sets the recheck's pictures (left) beside mine (right): front, back, basket close and game eye.
  - The figure is the same box for box: white dress, her skin, hair mass and bun behind, coral, the cloth pad, papaya and flowers, the jug at her right hip, and her left hand at the basket's side.
  - Only the bubbles' text differs.
  - All 13 still pictures are in `logs/qa_ruins2/maria/`.
- **The follow camera's probe** (`logs/qa_ruins2/follow.mjs`, 1600 server, `probe=1&auto=0`).
  - `typeof window.__follow` is `function` and `window.__people.actors` holds 133 people. María is among them at (203.5, 258.5), with 19 parts.
  - After `c`, `__follow()` reports a person followed ("Ingenio Balboa") at 26.3 degrees and distance 11.
  - Over 18 s it made 1,084 sight checks with none hidden and no failures.
  - The page raised no exceptions.

## How this was reviewed
- **Servers.** Only the shared servers, by loading pages with `auto=0`: 5000 (1586) and 5001 (1600). Neither was stopped, restarted or stepped. Port 5040 was not touched.
- **Pictures.** Headless Chrome over DevTools on ports 9561–9566, with scripts copied into `logs/qa_ruins2/`.
  - The "before" pictures use `VOXPATCH='{"props.ruin.burn.was":0.35}'` in that browser only.
  - Queries: `shot=plaza&season=dry&at=140,312,22` (ruins), `at=112,320,22` (burnt), `at=124,316,48` (wide), `at=137,313,9` (the blue ruin close), `at=86,329,20` (ruins beside burnt houses), each also with `day=0.95` and `season=rainy&rain=1` where named.
  - The same spot on 1600 has no ruins at this turn (the town has rebuilt), so the earlier QA's `r_ruins.jpg` framing cannot be matched on 1600. It is matched in kind on 1586.
- **Files.** Raw pictures are in `logs/qa_ruins2/before/` and `after/`. The pairs and the crop and sheet scripts are in `logs/qa_ruins2/`.
- I edited no code or data, committed nothing, and stopped only the Chrome processes my scripts started (none left running).

VERDICT 1 (ruins toward soot): SHIP. Observations 1–3 are for Daniel.
VERDICT 2 (María merged in): SHIP.
