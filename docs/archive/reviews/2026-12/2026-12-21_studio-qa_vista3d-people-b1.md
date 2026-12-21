# Studio QA: the people from the approved line-up (Vista 3D, plan B1)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). Branch `vista-3d-people` at `afb4812`: `makeFigure` in `static/vista3d/main.js` and the `people` looks in `studio/voxels.json`, judged against `art_raw/concept/people_concept_2.jpg` and section 9 of `2026-12-18_studio-qa_vista3d-people-concept-2.md`. I looked at the builder's pictures (`logs/people/v2`, `v2b`, `walk`) and took my own on the running 1600 server (port 5001, which serves this worktree's `main.js` byte for byte). My pictures and scripts are in `logs/qa_people/` (`qa_shots.mjs`, `qa_probe.mjs`, `qa_count.mjs`; pictures in `shots/`). Nothing was fixed.*

**VERDICT: SHIP WITH FIXES (1, 2, 3).** Most kinds read as their concept figures, close up and at the default stream view: the soldier, the friar, the two women, the children, the porter, the free vendor, and the dark group (smuggler, trader, governor, merchant). Three things must change before this ships:
- a colour bug in the skirted figures' legs;
- the water carrier's pose;
- the craftsman and the townsman, who can no longer be told apart from behind.

Fixes 4 and 5 are small.

## What I checked
- **Kinds against the concept, close up:** the front, three-quarter and back of every kind, plus side views while walking (`shots/1_*`, `2_*`, `3_*`, `5_side_*`, `4_walk_*`).
- **Stream distance:**
  - the default camera at 1920×1080 (`shots/7_default_view.png`, enlarged in `default_zoom.png`);
  - the builder's `05_game_distance` and my `6_buff_d45*` and `2_dark_d45`, enlarged pixel for pixel in `d45_zoom.png`.
- **Every part's colour:** for each look I made one figure and counted parts whose colour is not a string (`qa_probe.mjs`).
- **Who walks:** 60 townsfolk, by `people.crowd`:

  | Who | Count |
  |---|---|
  | vecino | 10 |
  | mujer_ocre | 7 |
  | mujer_salvia | 7 |
  | campesino | 7 |
  | artesano | 4 |
  | aguador | 4 |
  | cargador | 3 |
  | liberto | 3 |
  | the rest | 3 each |

  The 66 heads of house: 23 mercader, 19 artesano, 10 campesino, 9 hacendado, 5 monopolista, 2 contrabandista, 1 gobernador, 3 vecino and María Mulata.
- **Contrast:** WCAG luminance ratios between the data colours (below). The data colours are the lit side; in the pictures the shaded fronts are darker.

## Section 9 notes, one by one
| Note | Result |
|---|---|
| 1. Merchant `#2f4f7f` kept, governor's hat navy | PASS. Body 1.56:1 between them. At stream distance the governor is the deeper blue, with a white plume, ruff and gold chain; the merchant is mid blue under a tall black hat (`d45_zoom.png`, right). |
| 2. Craftsman and townsman separated by lightness | **FAIL**, see fix 3. |
| 3. Labourer's breeches `#8a7350` | PASS (3.1:1 against the paving). |
| 4. Skin by hash for every kind | PASS for the eight kinds. Every kind draws from all five tones; I saw a dark-skinned governor and merchant. The enslaved men are held to the two darkest tones (`skin_range [3,4]`) and the libertos to the three darkest (`[2,4]`). Daniel's ruling allows that; it is a choice, not a fault. |
| 5. Libertos from the vendor | PASS. Mustard shirt, sage breeches, cap and tray, as the concept's vendor. |
| 6, 7. Measure the lit side; outlines and 2–3 colours only | PASS. |
| 8. Daniel's approved changes (governor navy, trader's hat plum, merchant's breeches navy, townsman's cap) | PASS: all four are in the data. |

## Checklist (E and F)
- **E1 PASS.** People are about door height. The children are at 0.66 and 0.68.
- **E2 PASS.** Everyone stands on paving or street.
- **E3 PASS.** I saw no figure wrongly in front of or behind a building.
- **E4 PASS.** The name tags are readable.
- **F2 FAIL** (fix 1): parts with no colour of their own.
- **F3 PASS.** All dress is of the period.

## Fixes
**1. (must) Skirted figures' legs have no colour.**
- **Where:** `mujer_ocre`, `mujer_salvia`, `fraile` and `nina` set no `legs`. In `makeFigure` the four leg boxes take `L.legs` and `L.hose || L.legs` (lines 1901–1902), so their colour is `undefined`. The probe counts 4 such parts on each of these looks and 0 on every other look.
- **What happens:** `pCol.set(undefined)` changes nothing, so each such box takes the colour of the part coloured before it, the last part of the previous person in the list. The colour changes whenever somebody joins.
- **Where it shows:** the legs swing out past the skirt or habit while walking.
  - `4_walk_front.png`: a tan leg sticks out of the friar's grey habit.
  - `side_sheet.png`: dark legs show at the hems of the women and the girl.
- **Fix:**
  - in `studio/voxels.json`, give each look `"legs"` equal to its skirt colour: `fraile` `#7a6e60`, `mujer_ocre` `#a98bb8`, `mujer_salvia` `#9fae88`, `nina` `#8fa6c2`. A leg that swings out then reads as the hem;
  - in code, line 1901, fall back to `L.legs || L.skirt || L.body`, so no look can leave a part without a colour.

**2. (must) The water carrier reads as a man with his fist raised, not as a water carrier.**
- **What it does:** the `jar` branch (line 1958) puts a small jar (0.15×0.2 h) beside the head, half inside it (x 0.055–0.205 h against the head's ±0.1 h). It also raises the left arm straight up (`holdR = Math.PI`).
- **What shows** (`3_carry_front.png`, `3_carry_34.png`, `3_carry_back.png`; v2 `03_back.jpg`):
  - the jar is a thin orange strip, hidden by the arm from the front and from behind;
  - what shows is a straight arm raised above the head;
  - on a bare-chested enslaved man, on a stream, that reads as a raised-fist salute. It is out of period and open to a political reading the game does not intend.
- **It is not the concept's pose either:** in `people_concept_2.jpg` the water carrier holds the jar against his hip.
- **Fix:** carry the jar at the hip, like the basket:
  ```js
  shR.add(at(part(0.16*h, 0.2*h, 0.15*h, jar, -0.12*h), 0.05, 0.07))
  ```
  - set `U.holdR = -0.25` (forearm slightly forward round the jar);
  - drop the `shR.position.x = 0.23*h` change;
  - drop the jar mouth on the shoulder, or move it onto the jar's top.
- The porter's raised arm (`bundle`) is fine: the bale on his head explains it, and it is the concept's pose.

**3. (must) Craftsman and townsman are one figure from behind.**
- **What changed:** in the old box data the craftsman's whole shirt was tan-orange `#9c6b3f`. Now his body is cream `#d8c9a4` and the tan-orange is only the apron, which is drawn on the front alone.
- **The townsman's body** `#c9b48f` against the craftsman's is 1.23:1; the craftsman is in fact the lighter one.
- **From behind** (`6_buff_back.png`; `d45_zoom.png`, middle): both are buff bodies with a brown head top. The townsman's cap `#7a5230` against the craftsman's hair `#6b4423` (one of his three hair colours) is 1.24:1.
- **Who it affects:** 23 of the city's figures are craftsmen or townsmen (19 heads of house and 4 townsfolk are craftsmen; 3 heads and 10 townsfolk are townsmen), and half the time they walk away from the camera. Note 2 asked for the reverse.
- **Fix (one of the two):**
  - (a) `people.vecino.body` → `#b08a50`, the golden tan of the concept's townsman doublet. That gives 1.94:1 against the craftsman, 1.88:1 against the liberto and 2.34:1 against the labourer. It changes a data colour, so it needs Daniel's word;
  - (b) give the craftsman a back that shows his trade: an apron tie round the waist and back in the apron colour, or `sleeves`/`vest` in a leather `#7a5a3a`.

**4. (minor) The pike floats.**
- The shaft is 1.95 h, hung at 1.28 h from a shoulder at 0.74 h, so its foot is 0.07 h above the ground (`3_carry_front.png`, second figure).
- **Fix:** make the shaft 2.02 h, or hang it at 1.21 h, so the butt rests on the ground as in the concept.

**5. (minor) The tray barely shows.**
- The tray is at legH + 0.2 h, 0.3 h wide; the hands end lower (legH + 0.13 h), farther out (z 0.27 h) and outside its width (x ±0.2 h).
- From the front it reads as a belt pouch (`1_buff_front.png`). It is dark brown `#7a5a3a` against his own shadow, and at stream distance it is gone.
- **Fix:** make the tray 0.42 h wide at legH + 0.16 h, z 0.21, so it rests on the hands, and lighten it to `#a8824e`.

## Observations
- **The heads of house are still mostly alike.** 23 merchant heads and 19 craftsman heads look the same apart from skin and hair. The B1 row in `VISTA_PLAN.md` asks for "named heads told apart". This commit does not attempt that, and the row should not be marked done on it.
- **A name and a dress that disagree.** The cast house **"El Contrabandista"** is `kind: mercader` (archetype Aggressive Speculator). Its bubble "EL CONTRABANDISTA" points at a man in the merchant's blue and tall black hat (`logs/people/walk/harbour.jpg`, `shots/3_carry_side.png`). This comes from the game data, not this commit, but a viewer will see it.
- **The aproned woman's apron hardly shows.** On `mujer_ocre` the lilac apron `#b99ac6` against the skirt `#a98bb8` is 1.20:1. The concept's apron is clearly lighter; `#cdb8dc` would show it.
- **The builder's line-up pictures hide two figures.** A palm and a lamp post stand in front of the townsman and the liberto in every frame of `logs/people/v2` and `v2b`. My `1_buff_front.png` and `3_carry_*` show them clear.
- **Merchant against governor.** Merchant and governor are told apart at the default view by hat and plume (`default_zoom.png`, first figure). Their breeches (`#1f2a44` against `#1f2f5f`, 1.11:1) are the same at any distance, which is acceptable.
- **No other faults close up:** nothing floats, the hats sit, and the cloak and the long coat move well while walking.

## Re-check, 2026-12-21: commit `e843194`
*I read the diff and confirmed that the server on port 5001 serves this `main.js` byte for byte. I glanced at the builder's `logs/people/v3` and `v3b`, but judged from my own pictures, retaken with the same scripts into `logs/qa_people/shots2/`; the summary sheet is `logs/qa_people/recheck_sheet.png`.*

**VERDICT: SHIP.** All five fixes hold. Two observations remain.

| Fix | Result |
|---|---|
| 1. Legs under skirts | **PASS.** The probe now counts 0 parts without a colour on every one of the 17 looks (it was 4 each on `fraile`, `mujer_ocre`, `mujer_salvia` and `nina`). In `shots2/4_walk_front.png` the friar's swinging leg is habit grey, and the women's legs are their skirt colours. The fallback `L.legs \|\| L.skirt \|\| L.body` is on line 1901 only. The shin line still reads `L.hose \|\| L.legs`; the data now covers it, so this is not a fault today. |
| 2. Water carrier | **PASS.** The jar (0.16 h) hangs at the hip beside the thigh, and no arm is raised (`shots2/3_carry_front.png`, `3_carry_34.png`). He reads as a man carrying a jar, as in the concept. The hand sits inside the jar's top, which reads as holding it by the neck. |
| 3. Craftsman and townsman | **PASS.** From behind, the craftsman's tan-orange back against the townsman's buff is 2.27:1, and the two are plainly different figures close up and at stream distance (`recheck_sheet.png`, top left and bottom left). The townsman's cap against the craftsman's body (1.49:1) does not matter: they are different parts, and what tells the two men apart is torso against torso, plus cap against bare head. From the front the apron `#7e5530` shows as a darker panel on the body (1.42:1) between cream sleeves (3.97:1). |
| 4. Pike | **PASS.** The butt meets the ground level with the feet (`shots2/3_carry_front.png`). |
| 5. Tray | **PASS.** The tray is wide and light, with three wares, and rests on the hands. It reads as a tray from the front and the three-quarter view, no longer as a pouch. |

**Observations (no fix needed to ship):**
- **A ginger craftsman's head merges with his back.** The craftsman's hair `#a0602c` (one of his three hair colours, by hash) against his new body `#9c6b3f` is 1.09:1. From behind, his head and back are one colour (`recheck_sheet.png`, top left, rightmost figure). He still reads as a figure. `hair_range [2,3]` would avoid it.
- **Still open from the first review:** the 23 merchant heads still look alike, and the house "El Contrabandista" walks in merchant dress.
