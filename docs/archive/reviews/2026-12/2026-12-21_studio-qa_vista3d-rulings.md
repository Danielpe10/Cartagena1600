# Studio QA: Daniel's rulings of 2026-12-21 in the 3D view (wounded cathedral, B3 colours, night shadow)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). Branch `vista-3d-rulings` at `9584cba`, one commit on `main`. I did not make these changes.*

*Scope:*
- *I read the whole diff (`static/vista3d/main.js`, `studio/voxels.json`, `docs/view/VISTA_PLAN.md`).*
- *I took my own pictures with headless Chrome against the running servers: 5000 for the 1586 layer, 5001 for 1600.*
- *I used a copy of the page's script with one extra probe line that exposes `sun` and `NIGHT`, in this browser only (`logs/qa_rulings/main_qa.js`). The code itself was not edited.*
- *Every picture is in `logs/qa_rulings/` (`cath/`, `b3/`, `night/`, `same/`).*
- *I looked at the builder's three pairs, but I judged from my own pictures.*
- *Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP WITH FIXES: the night shadow (item 3).**
- At 0.25 the moon's shadow on the ground is gone in practice, not faint. Daniel should choose "gone" or "faint". If he wants faint, the value is about 0.5.
- The cathedral, the trees and the stalls pass, each with observations below.

## The four rulings, one by one

### 1. The wounded cathedral of 1586: PASS
- **It reads as burnt with its ruins.**
  - `cath/head_far.jpg` against `cath/off_far.jpg` (the same view with `burnt` set to 0):
    - The cathedral now has the browned walls and near-black roof of the burnt houses round it.
    - Before, it stood clean ochre and orange among them.
  - The tiles at 0.75 read as burnt roof.
  - The charred tops of the broken wall's steps show plainly as black caps in `cath/head_close.jpg`.
- **It still reads as the cathedral.** The size, the stepped gable, the stump of the tower and the three-tier portal all read.
  - The portal at 0.65 is a light grey-brown (sampled `#7a6c51`, against `#b7a484` before).
  - It is still the lightest thing on the front, so the carved face stays legible.
  - Under rain (`cath/pair_rain_night.jpg`, left) it reads the same.
  - At night it is a dark mass and the portal just shows, which is right for night.
- **Is anything left clean?**
  - Nothing on this building. Every hex colour of `props.cathedral` except `dark`, `inside` and `door` is darkened, and the stub tower takes the darkened `P`.
  - The rubble is the ruins' own grey, as it is on the ruins.
  - One latent gap, not visible today: a tower of kind `cap` draws its tiles from `VOX.roofs.tile`, not `P.tile` (main.js, `cathedralTower`). A broken cathedral with a capped tower would keep a clean orange cap. No rule combines the two today (`catedral_herida` is `stub`).
- **Has anything gone flat black? See OBSERVATION 1 (the inside of the hole).** Nothing else has.
- From behind (`cath/head_north.jpg`) the roof looks whole, because the far slope is still up. That was so before, and only the colour changed.

### 2. B3, the colour rulings: PASS
- **The wall pairs (ochre and rose, white and blue): both kept.** Nothing changed, as the brief says.
  - Confirmed: `same/` shows the plaza pixel-identical to main with the rulings patched off.
- **The trees stand out.** Contrast of `#2f5e2a` (computed), with the old `#55893c` in brackets:

  | Against | New | Old |
  |---|---|---|
  | garden (16) | 1.99:1 | 1.09 |
  | grass (9) | 2.32:1 | 1.27 |
  | earth block (2) | 2.38:1 | 1.30 |
  | street (1) | 3.11:1 | 1.70 |
  | plaza (6) | 5.22:1 | 2.86 |

  - On screen:
    - `b3/pair_garden.jpg` and `b3/pair_garden_far.jpg`: the palm and the bush beside the big garden square at 300,245 now stand off it, where before they melted into it.
    - `b3/pair_huerta1.jpg`: the convent's two trees stand off its green beds.
    - `b3/plaza_tree.jpg`: the plaza tree is a clear dark crown.
  - The plan's figures (1.09 → about 2; 2.3 on grass) are right.
- **Palms are not too dark in the dry season.** In `b3/pair_palms.jpg` they read as a natural deep green. See OBSERVATION 2 for rain.
- **The stalls, thatch and cloth.**
  - Up close the thatch reads: `b3/fringe_three.jpg`, from the front, the side and the back.
    - The awning is thicker.
    - A ragged straw fringe hangs at the street edge.
    - There is no z-fighting, no piece floats, and the fringe stands clear of the front posts.
    - The two strips meet with a 0.05-block seam, which does not show.
  - It matches the city's thatched roofs (the hut in `b3/pair_palms.jpg` has the same colour and the same ragged eave).
  - From the plaza view it is weaker; see OBSERVATIONs 3 and 4.

### 3. The night shadow: FAIL against the brief's "faint but not gone"
- **The ease is smooth, with no jump: PASS.** Probed `sun.shadow.intensity` with `day=`:

  | `day` | Shadow intensity |
  |---|---|
  | 0.40, 0.60, 0.66, 0.72, 0.78, 0.80 | 1.000 |
  | 0.82 | 0.850 |
  | 0.85 | 0.625 |
  | 0.88 | 0.400 |
  | 0.90 and 0.95 | 0.250 |
  | dawn 0.02 | 0.4375 |
  | dawn 0.05 | 0.719 |
  | dawn 0.08 | 1.000 |

  - It is exactly `1 − 0.75·NIGHT`, linear over the same span as the rest of the night (`fall` 0.8 to `full` 0.9; `dawn` 0.08).
  - It joins with no break at the turn's end (NIGHT = 1 on both sides).
  - The sunset's shadow redraws end at 0.78, before the fade starts.
- **Daytime is untouched: PASS.**
  - Intensity is exactly 1 at every daytime value above.
  - The plaza picture is pixel-identical to main's code at `day` 0.4 (`same/diff_plaza.png`, largest difference 0).
- **Night (`day=0.95`): the shadow is gone, not faint.**
  - `night/triple_c095.jpg` and `night/triple_street095.jpg` show three settings side by side: 0.25, then 0.5, then 1.0.
    - At 0.25 the stalls, the crane and the posts stand on the paving with no shadow that I can see.
    - At 0.5 a faint shadow is still there, and the night is still calm.
  - The arithmetic agrees:
    - The moon stands low (the sunset's direction) at power 0.5, against a sky of 0.55.
    - The moon's direct light is about a quarter of the ground's light.
    - At 0.25 a shadow takes away about 6% of the ground's light, which is near the edge of seeing on dark blue.
    - Measured on the pictures, shadowed paving against lit paving nearby: about 1.15:1 at 1.0 and about 1.0:1 at 0.25.
  - **Do things still sit on the ground?** Mostly yes, but not because of this shadow.
    - The people keep their blob shadows, and the buildings keep their darkened corners.
    - The stalls and props have neither, so at night they now stand with nothing under them. It does not read as floating, because their legs touch the ground.
  - **Fix:** Daniel to choose. If "faint" is wanted, `weather.night.shadow` about 0.5. If he wants the moon's shadow gone, 0.25 does that, and this item passes.

### 4. Anything else changed by accident? PASS
- I compared main's code (`git show main:static/vista3d/main.js`) with HEAD, both with every ruling patched off and the old leaf colour:
  - the 1600 plaza at day: identical;
  - the 1600 plaza at night: largest difference 17, scattered pixels, which is lamp flicker;
  - the 1586 cathedral at day: 485 pixels differ, all on the broken wall's steps (`same/cath_diff_crop.jpg`).
- That cathedral difference is expected. Each step is now two boxes, the wall and a cap. With `edge` 0 the cap is plaster too, but:
  - the alternate steps' -0.02 tone no longer reaches their top half block;
  - the split changes one edge line and a few shadow texels.
- The code diff touches nothing outside the four places the commit names.

## Checklist (`qc.md`), for the pictures of this review
- A1 PASS
- A2 PASS
- A3 PASS
- A4 PASS
- A5 PASS. The cathedral now belongs to the family of burnt buildings round it, and the stalls stay one family in two materials.
- A6 PASS. Nothing floats; the thatch fringe hangs from the awning (`b3/fringe_three.jpg`).
- B1 PASS. The trees are told from the garden ground now.
- B2 to B6: not touched by this change. PASS on the pictures taken.
- C1 to C3: N/A (not in these views).
- D1 PASS. On the 1586 layer the cathedral is still plainly the largest building on its square.
- D2 PASS
- D3 PASS
- E1 PASS
- E2 PASS
- E3 PASS
- E4 PASS
- F1 PASS
- F2 PASS. No placeholder, magenta or error text.
- F3 PASS
- G1 to G5: not touched by this change. G1 and G2 PASS on the pictures taken. G5 CANNOT TELL: this review is not a nine-picture set.

## Observations
- **OBSERVATION 1** (`cath/head_given.jpg`, `cath/head_far.jpg`, centre: the hole).
  - The inside faces of the cut walls are full soot (`edge` 1.0) and lie in shadow, so from the plaza view the inside of the hole is one flat near-black plane (sampled about `#1a1613`).
  - It still reads as an open, burnt hole, because the floor (`inside`, kept) and the two portal posts show in it.
  - If Daniel finds it a black pit, `edge` about 0.85 would give it some depth. That would also lighten the step caps, which share `edge`.
- **OBSERVATION 2** (`b3/garden_rain.jpg`, centre: the palm).
  - Under the rainy light the shaded faces of the palm fronds and the bush go close to black.
  - Also, against the dark green ground code 10 (`#3f6b3a`, 6,352 tiles) the new leaves stand out less than before: 1.23:1, against 1.49:1.
  - No placed tree stands within two tiles of code 10 today (counted on both layers' maps), so it does not show yet.
- **OBSERVATION 3** (`b3/pair_plaza_crop.jpg`, left half: the three small golden stalls).
  - From the plaza view the fringe cannot be seen. The thatch (`#c9a24f`) is told from the sand cloth (`#c9b27a`) only by being more golden, so at that distance it reads as golden cloth more than as straw.
  - It is clear only up close.
- **OBSERVATION 4** (`thatch_share` 0.35).
  - By the hash, 4 of the 16 stalls are thatch on both layers (25%):
    - three small 1×1 stalls on the plaza (fruta 125,293; tela 122,298; fruta 119,301);
    - María's stall, `puesto_maria` at 146,256.
  - No large 2×2 stall is thatched.
  - María's stall was rust cloth (`#b8794a`) and is now thatch. Her figure was approved in B1, but nothing I found approved the stall's cloth. Daniel may want to know her stall changed.
- **OBSERVATION 5** (`studio/voxels.json`, `props.cathedral.about`).
  - The text says the walls go "'walls' of the way to soot (a ruin's plain wall, props.ruin.burn.was)". The code comment says "as a ruin's plain wall is".
  - The ruin's plain wall is 0.6 and the cathedral's is 0.65: close, but not the same figure. Wording only.

VERDICT: SHIP WITH FIXES: night shadow (Daniel's choice: leave it gone at 0.25, or make it faint at about 0.5).
