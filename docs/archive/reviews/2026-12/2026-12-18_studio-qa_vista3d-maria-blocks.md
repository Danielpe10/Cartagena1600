# Studio QA: María Mulata in blocks (Vista 3D, plan B1)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Subject: worktree `c16-vista-maria`, branch `vista-3d-maria` at `e2b5f85`. The code is `makeSeller` in `static/vista3d/main.js` with the `holdL` / `holdR` / `stride` lines in `moveActor`, and her colours are in `studio/voxels.json` → `people.maria_mulata`. She was checked against three things: Daniel's approval with fixes (`concept_maria.approved_for`), her concept picture `art_raw/concept/maria_concept_1.jpg` with its QA note (`2026-12-18_studio-qa_vista3d-maria-concept.md`), and the approved line-up (`concept_people.approved_for`). Filed as returned. Nothing here has been fixed.*

**VERDICT: SHIP WITH FIXES (findings 1, 2 and 3).** She is plainly the same woman as her concept and belongs to the same family as the box people:
- a long white column with a raised arm;
- a flat basket with a warm red top;
- a clay jug at her side;
- the same height and head as everyone else.

Daniel's main fixes are in:
- no watermelon;
- no teeth;
- her own skin;
- a white dress;
- the jug at the hip.

Three things should change before she goes on a stream:
1. **Her hair reads as an eye patch from the front three-quarter and as dark goggles from behind.**
2. **She is mirrored.** The raised arm is her right and the jug is at her left hip, against the concept, the 2D sprites, the code's own comment and the commit message.
3. Her raised hand goes up through the basket's floor and comes out above the rim.

Nothing in her reads as a caricature or as demeaning (see Portrayal).

## Daniel's fixes, one by one

| # | Fix (`concept_maria.approved_for`) | Answer | Evidence |
|---|---|---|---|
| 1 | Papaya, not watermelon, with red flowers in the basket | **PASS** | Pictures `s08_above`, `s10_basket_close`, `z_s10_basket_x3`. The basket holds an orange slab (`fruit`, the cut papaya) and an olive-yellow slab (`fruit_skin`, the whole one), three red cubes (flowers) and a little green. Nothing reads as watermelon: there is no red flesh with a green rind. *Papaya* in particular cannot be read at any distance; it reads as "fruit", which is enough. |
| 2 | No teeth; a plain face like every box person | **PASS** | `s01_front`, `z_s12_game_eye_x5`. The head is a plain skin box, as every other person's is. See Observation 1 on the wording of `approved_for`. |
| 3 | The jug at her hip, against the dress | **PASS** | `s02_front_herleft`, `s11_jug_close`. The jug sits at hip height (0.35 to 0.50 of her height, the hip at 0.40) beside the skirt, and the forearm comes down in front of it. It is at her **left** hip, not her right: see finding 2. |
| 4 | A white dress (`#f4f0e6`) that stands off the plaza paving | **PASS** | The value in the data is exact. On screen it stands off the paving on both sides, as measured below. |
| 5 | Her own skin (`#a35837`), not the name hash | **PASS** | `makeSeller` takes `L.skin` for the head, arms and feet; the `hash(name)` skin is not used. |
| 6 | Hair pulled back in a bun | **FAIL** | The parts are there: side pieces, a back piece and a bun. On screen they read as something else, as finding 1 sets out. |
| 7 | Only her outline and a few colours (five or six) | **FAIL (minor)** | Her entry has 11 different colours (12 keys; `bead` is the dress colour). At game distance they merge into about six masses (white, skin, warm top, tan basket, jug, dark hair), so the effect is close to what was asked. The letter is not met. The outline differs in one place: the concept's raised arm bends at the elbow over the head, and this one is a single straight block. |

How the dress measures against the paving:

| Side | Dress | Paving | Difference | Pictures |
|---|---|---|---|---|
| Sunlit | `#d2c3a6`, luminance 196 | `#cab892`, luminance 185 | about 6%, a little cooler in hue | `s06_back` |
| Shaded, the side the stream camera sees at day 0.4 | `#66615a`, luminance 98 | `#c5b188`, luminance 178 | she reads as a grey figure clearly darker than the paving | `s01_front`, `s12_game_eye`, `s13_game_far`, `z_c01_city_x8` |

So she always separates from the paving. From the usual camera she separates as grey, not as white (Observation 2).

**The builder's own choice, a white cloth pad under the basket: PASS as a choice.**
- A rolled cloth pad (a *rodete*) is how head-loads were carried, so it is in period.
- On screen it is a thin pale band between head and basket (`z_t04_head_x3`, `z_s10_basket_x3`), and it does stop the "visor under a brim" reading from straight in front.
- It did not cure the cause. The hair is still a dark band set high on the head, and the visor reading has moved to the side and the back (finding 1).

## Findings

1. **The hair reads as an eye patch or sunglasses, not as hair pulled back.** Severity: high for a named figure.
   - **Pictures:**
     - `z_t04_head_x3.png`, right half of the head: a black rectangle over the upper side of her face.
     - `s02_front_herleft.png`, centre top, on the right of her head.
     - `s11_jug_close.png`, centre: the same patch at eye height.
     - `z_s12_game_eye_x5.png`: it still reads at the game's middle distance.
     - `night_rain_sheet.png`: it still reads at night.
     - `z_w21_head_x3.png` and `walk_sheet.png`, third row, seen from behind and above while she walks: the back piece and the two side pieces make a pair of dark goggles round the head, and the bun reads as a lens or a nose.
   - **Where it comes from, in `makeSeller`:**
     - The side piece covers only the top 45% of the head (0.87 to 0.96 of her height, on a head from 0.76 to 0.96) and only its rear two thirds.
     - The back piece stops at 0.86, so there is a band of bare skin under the hair at the nape.
     - The hair is therefore a floating dark band at eye level.
     - The box head has no face, so a viewer cannot tell front from back. Any dark band across it reads as eyewear.
   - **Why it matters:**
     - Sunglasses are out of period (checklist F3), and an eye patch reads as a pirate.
     - On a stream, either is the kind of thing a chat seizes on and laughs at.
     - The concept's back view (`maria_concept_1.jpg`, right figure) has the hair as one dark mass from the crown to the nape, with the bun on it.

2. **She is mirrored: the basket hand is her right and the jug is at her left hip.** Severity: medium.
   - **Pictures:** `s02_front_herleft.png` and `t04_q_herleft_eye.png`. The camera there is on her left side, in front of her, and the jug is on her left. In `s03_front_herright.png` the raised arm is on her right.
   - **The cause:**
     - A person faces local +z (`rotation.y = atan2(dx, dz)` in `moveActor`, and her hair is on her −z side).
     - So her left is +x.
     - `makeSeller` raises `shL`, which sits at −x (her right), and puts the jug at +0.27 (her left).
   - **Against the brief and her other drawings:**
     - The concept (front figure) has the raised left hand on the picture's right and the jug in her right hand.
     - Her 2D sprites, as the concept's QA note records, have the same sides.
     - The code's own comment, the commit message and `docs/view/VISTA_PLAN.md` all say "left hand ... jug at her right hip".
   - **Why it matters:** she is the one named figure people will compare with her 2D sprite, so the sides should match. Either the sides or the words are wrong, and the words agree with every reference.

3. **The raised hand passes up through the basket and out over its rim.** Severity: low to medium.
   - **Pictures:**
     - `z_s10_basket_x3.png`, upper left: the brown forearm block rises through the basket's corner, and its top shows above the rim beside the cut papaya.
     - `s08_above.png`, centre: the same from above.
   - **The arithmetic:**
     - The arm is 0.34 of her height, pivoting at 0.74 and turned by π about x and 0.18 about z, so its tip reaches about 1.07.
     - The basket's floor is at 0.99 and its rim at 1.04, and the hand's box overlaps the basket from x −0.15 to −0.10.
   - **On screen:** at the game's distances it reads as "a hand on the basket". Close up, it is an arm through a tray. In the concept the hand holds the basket's side from below.

4. **Eleven colours where five or six were approved.** Severity: low.
   - **The colours:** `people.maria_mulata` has skin, dress, hair, pad, coral, basket, fruit, fruit_skin, flowers, leaves and jug, plus bead.
   - **Two do nothing on screen:**
     - `leaves` shows as a sliver (`z_s10_basket_x3.png`, behind the papaya).
     - `bead` equals the dress colour, so the one bead on the white bodice shows only as a faint grey tick in shade (`z_s12_game_eye_x5.png`, under the necklace). It cannot read as "white beads".

## OBSERVATIONS

1. **The face is plain, as the brief to this review says. `approved_for` asks for more.** It reads "the line-up's face with a closed smile and no teeth showing". The 3D box people have no face at all, so a plain face matches the family. Note the difference in case a face is added to the box people later.
2. **From the stream camera she is grey, not white.** At day 0.4 the side of every figure that faces the default camera is in shade, so her white dress renders `#66615a` (`s01_front`, `s13_game_far`, `z_c01_city_x8`). That is the scene's light, not her data, and she still stands off the paving. But "a white dress" is seen as white only from the sun side or from above.
3. **Her face in shade is nearly black (`#421f0f`, luminance 37).** The townsman's face beside her, in the same light, is luminance 69 (`s01_front`). With no features, her face is a dark box at most distances. This is the light on her skin value, not a fault in it. It does make the dark hair patch of finding 1 the only mark on the face.
4. **The skirt while walking.** The legs are dress-coloured blocks inside the skirt. At full stride (0.28 rad with `stride: 0.4`) their lower ends and the bare feet swing out past the hem by about 0.03 of her height, front and back (`z_w00_hem_x4.png`). It reads as the hem flaring with the step, not as legs through cloth. No skin shows through the skirt. Acceptable.
5. **The arm and the jug overlap.** The arm and the jug are both carried while walking (`holdL` = π, `holdR` = 0), and neither swings (`walk_sheet.png`). Good.
   - The right forearm runs into the jug: the arm spans x 0.18 to 0.26 at the jug's top, and the jug spans 0.21 to 0.34. Their front faces are 0.0025 of her height apart.
   - On screen the arm reads as lying in front of the jug, and no flicker was seen in the stills.
   - **CANNOT TELL** whether it flickers in motion at a distance.
6. **Rain and night.**
   - In rain (`rain/`, `rain=1`) the townsfolk go in and she stays out, as a notable (`house` is true). Her white dress reads well on the wet paving.
   - At night (`night/`, `day=0.92`) the dress reads pale blue and the basket's warm top carries.
7. **Scale and family look: PASS** (`lineup/l01_lineup_front.png`, `l03_lineup_game.png`, every kind beside her).
   - The top of her head is at the same height as everyone's (0.96 of the person's height); the basket's top is at 1.11, against 1.07 for the tallest hats.
   - The head, shoulders and block size are the same as the rest.
   - Her skin sits within the range of the other dark-skinned heads in the line-up.
8. **The name tag says "María Mulata".** This is outside this subject: the name was approved with her 2D design. *Mulata* is a period *casta* term and is natural in a Cartagena of 1600. For an English-speaking stream audience it is the one word on screen about her that is not neutral. Recorded so that Daniel sees it once, not as a finding.
9. **The neighbours are in her way.** In the builder's probe and mine, she stands one tile from two pinned neighbours, and side views are blocked unless they are moved (`s04` and `s05` were retaken as `t01` and `t02`). This affects only the probe.

## Portrayal

**Nothing reads as a caricature or as demeaning.** The combination the concept's QA flagged is gone: a toothy grin, eye whites and watermelon. She has:
- no features;
- no watermelon;
- a modest long white dress;
- an upright working stance with a load on her head;
- the same blocks and proportions as every other figure.

The only readings that could make her a joke are the eye patch and the goggles of finding 1. They are not demeaning, but a chat would mock them, and they undercut the only named woman in the view.

## How this was reviewed

- **The code:** I read the diff of `e2b5f85` (`makeSeller`, the `moveActor` change, `people.maria_mulata`, `docs/view/VISTA_PLAN.md`). I worked out each part's box by hand: boxes hang from their top (`part()`), and the person's height is 0.9.
- **The brief:** I read `concept_maria.approved_for`, `concept_people.approved_for`, the concept's QA note and the concept picture itself, and looked at the builder's five pictures in `logs/maria/v5/`.
- **The pictures:** I took my own on the running server, port 5030, the 1600 layer, with a copy of the builder's probe changed for each set (`logs/qa_maria/qa.mjs`, headless Chrome, 1920x1080).
  - **`day/`:** standing still at day 0.4. Front, both front three-quarters, both sides, back, back three-quarter, from above, low, the basket and jug close up, game middle distance and plaza distance. She is pinned on her plaza tile between a townsman and a merchant; for the side views the neighbours were moved in front of and behind her.
  - **`walk/`:** walking a planned route with the eye riding beside, in front, above and behind. The contact sheet is `walk_sheet.png`.
  - **`night/`:** day 0.92.
  - **`rain/`:** rain=1.
  - **`city/`:** the eye at 60 and 100 from her.
  - **`crowd/`:** crowd=160. The plaza was empty of others, so this set added little.
  - **`lineup/`:** one figure of every kind pinned in a row beside her.
- **Measurements:** enlarged crops (`z_*.png`, nearest-neighbour) and median colour samples of the dress, paving, face and jug, using the project's Python with Pillow.
- I edited no file but this note, committed nothing, and stopped only the Chrome processes my probe started.

## First follow-ups

1. **The hair (finding 1).** Make it read as hair from every side:
   - one dark mass over the back of the head from the crown to the nape, with no skin band under it;
   - the sides only behind the ear line;
   - a thin dark hairline along the top front edge under the pad, so the front shows hair rather than bare skin up to the cloth;
   - the bun on the back of the mass, low enough to show under the basket.

   Then look again from the front three-quarter, the side and behind-above, the three angles where it fails now.
2. **The sides (finding 2).** Swap them so the raised arm is her left (+x) and the jug at her right hip (−x). Or, if Daniel prefers this side, correct the code comment, the commit text and `VISTA_PLAN.md`. Her 2D sprites argue for swapping.
3. **The hand (finding 3).** Bring the hand to the basket's side from outside the rim: a shorter arm, a smaller turn about z, or the basket moved over. Nothing should pass through the basket's floor.
4. **The colours (finding 4).** Drop `bead`, or colour it so it shows. Fold `leaves` and `fruit_skin` together, or drop them, to come nearer the five or six colours that were approved.
5. Once these are done, a second studio QA pass on the same angles, with the pictures kept in `logs/qa_maria/` for comparison.
