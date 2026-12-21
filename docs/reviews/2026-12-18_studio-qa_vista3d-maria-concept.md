# Studio QA: María Mulata's concept picture (Vista 3D, plan B1)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Reviewed: `art_raw/concept/maria_concept_1.jpg` (SJinn task `5ccaab37`, nano-banana-pro, 2752x1536). Checked against the request (`studio/voxels.json` → `concept_maria`), the approved line-up `art_raw/concept/people_concept_2.jpg` and its QA note (`2026-12-18_studio-qa_vista3d-people-concept-2.md`), her 2D sprites `static/characters/maria_mulata.png` and `maria_mulata_back.png` (enlarged 10x), and her 2D design text in `tools/art/assets.json`. Worktree `c16-vista-3d`, branch `vista-3d-camera` at `3185602`. Filed as returned; nothing here has been fixed.*

**Recommendation:** APPROVE WITH NOTES (Daniel decides). She is the same person as the 2D sprite, she is built in blocks throughout, and her proportions match the line-up. The white dress, the dark head and the red-topped basket carry her at a distance. The problems are:
- the jug is carried by its handle at mid-thigh, not held at the hip;
- her face uses a different, bigger convention from the line-up's (see section 3);
- one reading needs Daniel's decision before she goes on stream. A Black woman with a wide toothy grin, wide white eyes and watermelon slices matches a well-known racist caricature, above all for an English-speaking audience. Nothing in the drawing is exaggerated, but the combination is there (section 5).

None of these has to reach the data if the notes in section 9 are followed.

## What was reviewed

- The result, looked at whole, then in crops at 1:1 and the face, the back of the head and both jugs at 2x.
- The request's prompt: `concept_maria.lines`, joined.
  - **Only the front sprite was sent** (`style_urls` holds `maria_mulata.png` alone).
  - The back view is the model's own work, from the words "from behind walking away". It is judged here against `maria_mulata_back.png` all the same.
- The line-up: the two townswomen (960-1430, 230-650 in that picture) and the vendor, cropped at 2x, for the face convention, the voxel size and the proportions.
- To judge the far view, the result was shrunk by 25 and by 40, as asked, which makes her about 41 and 25 px tall. It was also shrunk by 100 (about 10 px), nearer the game's size. **This is a smaller copy of a close-up, not the city camera. Treat it as a guide only.**
- Colours: the median of a box on each part, and the brightest quarter of the same box as the "lit" value (section 7).

Every coordinate below is in pixels of the 2752x1536 result, as x range, y range.

| Figure | Box (x, y) |
|---|---|
| Front view | 690-1240, 95-1415 |
| Back view | 1540-2060, 70-1380 |

## 1. Checklist

What applies to a concept picture of one character on paving: A4 (adapted to figures), E1-E3, F2, F3, G1 and G2.

What does not apply:
- **A (except A4), B, C, D:** there are no buildings. The only one is a door frame cut off at the top edge (2445-2610, 0-45).
- **E4, F1, G3-G5:** there is no interface, bubble or name tag.

```
A4  PASS   (adapted to figures) both views lit from the same side, the sun to the right and a little
           behind; both shadows fall to the left and toward the viewer (front 0-750, 900-1250;
           back 700-1600, 1000-1330), the same way as the line-up's.
E1  CANNOT TELL  the only door (2445-2610, 0-45) is cut off and far behind her.
E2  PASS   both views stand on the paving.
E3  PASS   the two views stand apart and do not overlap.
F2  PASS   no error text, magenta or placeholder box.
F3  PASS   nothing modern; see 5.
G1, G2  PASS  no text or lettering anywhere.
```

The request, line by line:

```
"in exactly the style ... of Image 1"                      PASS with a difference: the face, see 3.
"scale, proportions"                                        PASS (proportions); scale CANNOT TELL exactly, see 3.
"warm light of Image 1"                                     PASS: warm, low sun, the same shadow side.
                                                            Her front is lit; the line-up's fronts are in
                                                            shade (see 3).
"the same cream paving"                                     PASS: lit #e1cd98, the line-up's is #dbc38a.
"shown twice side by side: from the front in a three-quarter view, and from behind walking away"
                                                            PASS. The front view is nearer to frontal than
                                                            three-quarter, as in the line-up. The back view
                                                            walks, with the right foot lifted (1780-1930,
                                                            1250-1380).
"warm brown skin, a bright smile, dark hair pulled back"    PASS / PASS / PARTLY: see 2.
"long modest plain white dress with short sleeves"          PASS
"necklace of red coral and white beads"                     PASS
"flat basket on her head piled with watermelon slices and red flowers, steadied with one hand"
                                                            PASS
"a round terracotta water jug held at her hip with the other"
                                                            FAIL: front 700-870, 1020-1300, the jug hangs
                                                            by its handle from her hand at mid-thigh, like
                                                            a bag; back 1940-2080, 850-1160, the same, at
                                                            knee height. Neither view holds it at the hip.
"The basket, the fruit, the flowers and the jug are stacks of cubes too"
                                                            PASS, with one stray: a single tilted cube, off
                                                            the grid, at the back-view jug's neck
                                                            (1950-1980, 935-965).
"Crisp shadows"                                             PASS
"No text or lettering anywhere"                             PASS
```

## 2. Against the request and her 2D design

| Item | Asked (request and `assets.json`) | In the picture | Matches? In blocks? |
|---|---|---|---|
| Skin | warm brown | A warm, fairly orange mid-brown, lit `#9d5b25`. The 2D sprite's is `#a35837` | **Yes.** Blocks |
| Smile | a bright smile | An open grin: a white band of teeth over a pink lower block (977-1060, 545-590) | **Present, and larger than the line-up's faces**, which have a small closed pink mouth block. See 3 and 5 |
| Hair | dark, pulled back | Front (820-1120, 360-560): short and black, framing the face in blocks to the ears; it reads as cropped, not pulled back. Back (1700-1950, 330-605): a black mass to the nape with a bun and a pale clasp across it (1827-1925, 457-490) | **Partly.** The back view shows the pulled-back hair and the bun of the 2D back sprite. The front reads as short hair |
| White dress and sleeves | long, modest, plain, white, short sleeves | Ankle-length, plain, with vertical pleat ridges and a stepped hem (748-1185, 609-1335). Puffed short sleeves to above the elbow. The neckline is round | **Yes.** Slabs and steps, as the line-up's dresses are. Under the warm sun it samples cream (`#e7d8b9`), not white (see 7) |
| Necklace | red coral and white beads | Front (880-1090, 610-780): a loop of coral-red and white cubes with one amber cube at the bottom (1000-1010, 755-770). Back (1710-1830, 552-600): the same beads, seen at the side of her neck | **Yes, in front.** The 2D back sprite shows the **clasp at the nape**. Here the hair covers the nape and no clasp shows |
| Basket on her head | flat basket, watermelon slices, red flowers, one hand steadying it | Front: a flat, rectangular woven basket (710-1190, 208-368), two watermelon slices with rind, a white band and black seeds (740-1010, 95-265), and red five-petal flowers with yellow centres and leaves (940-1180, 130-240). Her raised left hand is under the rim (1153-1239, 331-502). Back: the same basket (1586-2050, 182-342), two slices (1805-2020, 70-240), flowers (1613-1762, 117-203), and the hand raised on the same side (1543-1666, 320-534) | **Yes.** All in cubes. The 2D basket is round, deeper and browner; this one is rectangular and pale tan. The hand is her left in both views, as in both 2D sprites |
| Jug at her hip | round, terracotta, at her hip, held with the other hand | Round terracotta jug with a neck and a handle, in the right hand in both views, as in the 2D sprites. **It hangs by its handle at mid-thigh** (front 700-870, 1020-1300; back 1940-2080, 850-1160) | **Colour and hand yes, place no.** The 2D sprite holds it against the hip and thigh, cradled. In the back view the hand and the jug merge into one orange mass of small cubes; the fingers cannot be told from the jug's neck |
| Feet | (2D: bare) | Brown blocks (front 900-1060, 1320-1410; back 1634-1933, 1239-1378), `#8b5024` in shade, a shade darker than her skin | **Probably bare feet; I cannot tell** them from plain brown shoes |
| Not asked | | Gold earrings, one cube each (front 860-885, 525-550; back 1702-1725, 475-495) | Harmless and in period |
| Back view, as in `maria_mulata_back` | hair pulled back, long white dress, the necklace's clasp at the neck, basket of watermelon and red flowers, jug at the hip, face not visible | Hair back with a bun: yes. Dress: yes. Clasp: **no**, hidden by the hair. Basket: yes, slices here where the 2D back sprite shows a whole green melon; the request asked for slices. Jug: at the knee, not the hip. Face: not visible, only the ear, the earring and the edge of the cheek | **Mostly** |

## 3. Against the approved line-up

**Style: the same family, but not the same face.**
- The same kind of build: square block head, block arms, a long skirt in slabs, the same cream checker paving and the same warm sun.
- **She is built of finer blocks.** Her face is about 11 blocks across; the townswomen's are about 8 (woman 1's face is about 82 px wide, with eye blocks about 10 px). That is about 1.4 times finer. It will not matter at game size, but the detail it allows is what makes the face different.
- **The face convention is different.** In the line-up every face has:
  - two-block eyes (a white and a dark block);
  - thin brows;
  - a nose block;
  - a small closed pink mouth block;
  - no expression, the same on every figure, the vendor's included.

  Hers has:
  - three-block eyes, a dark centre between two whites, so the whites show on both sides (937-992, 487-515 and 1037-1090, 472-500);
  - thick black brows (935-995, 470-488 and 1035-1090, 452-470);
  - an open grin with a band of white teeth (977-1060, 545-590).

  She is the only figure in the set with an expression and visible teeth. The request asked for a bright smile, so it does what it was told. It is still the most visible style break, and see 5.

**Proportions: the same.**
- Hair top to soles, she is about 4.4 heads (head about 235 of 1045 px). The townswomen are about 4 to 4.5 heads, depending on whether the headscarf is counted.
- Her shoulders, sleeves included, are about 0.41 of her height; woman 1's are about 0.41.
- Her arm, shoulder to hand, is about a third of her height, as theirs is.
- She would stand beside them as the same build.

**Scale: about the same, as far as can be measured.**
- The two pictures share nothing to measure by except the paving tiles. By those she is about 3.6 tiles tall and the townswomen about 4, read off a tilted floor in two perspectives.
- That is within the error. She is not visibly larger or smaller.
- The size has to be set in code against the line-up's women, not taken from this picture.

**Light: the same sun, a little more from the side.**
- Shadows fall the same way.
- Her front is in sunlight (lit face `#9b5b25`). The line-up's fronts are in shade, and every colour there was sampled darker than the cloth.
- Placed in the line-up as drawn, she would look lit more brightly than her neighbours. In the game the light is the code's, so this does not carry over.

**Would she stand beside them without looking like another game?** Yes, by body, dress, blocks and colours. Only the face is in a different, more expressive convention. Drawn in code with the line-up's face, she fits.

## 4. The same person as her 2D sprites?

**Yes.** These carry over:
- warm brown skin and dark hair;
- the long plain white dress with short sleeves;
- the coral-and-white necklace;
- a flat basket on her head with watermelon and red flowers, steadied with her left hand;
- a terracotta jug in her right;
- a smile;
- the same arm and jug sides in both views as in both sprites;
- the bun at the back.

Differences, none of which changes who she is:
- the basket is a pale rectangular box, not a round brown one;
- the jug hangs by its handle instead of resting at the hip;
- from the front the hair reads short;
- the 2D face is turned three-quarter with a softer smile; this one is frontal with a wide grin.

## 5. Period and how she is shown

**Period (Cartagena about 1600): nothing out of place.**
- A long plain cotton dress, short sleeves for the climate, coral and glass-white beads, gold earrings, a woven basket, a clay jug, bare feet.
- All of these suit a free woman of African descent selling in a Caribbean port.
- Watermelon was carried to the Americas in the 16th century and is plausible there by 1600.
- She is not in the modern tourist "palenquera" costume (bright striped or flag-coloured dresses), which would have been the anachronism to watch for.
- F3 PASS.

**How she is shown: respectfully, with one combination to decide.**
- She is fully and modestly dressed, standing upright, working at her own trade, and drawn with the same blocks as everyone else. Nothing is exaggerated: the mouth is about a third of the face's width, and the eyes are not bulging.
- **But the picture combines three things:**
  - a wide, open, white-toothed grin;
  - wide eyes with white showing on both sides of the pupil;
  - watermelon.

  On a Black woman, these together are the elements of a familiar racist caricature, the US minstrel and "watermelon" imagery. An English-speaking stream audience is the one most likely to read it that way, and a clip or a screenshot of her would travel without the Cartagena context that makes a fruit seller natural.
- Each element is innocent alone, and the 2D design asked for two of them. None of the line-up's figures smiles, and the light figures have no white teeth. **So the only toothy grin in the cast is hers.**
- **At game size** (the 1/40 and 1/100 copies) the face is gone; what remains of the grin is a light spot on the dark face at 1/40. The watermelon reads only as a red top with a little green, which could as well be flowers. So the risk is in close-ups, in this picture if it is shown, and in any portrait made from it, more than in the city view.

## 6. From far off (a guide only)

- **1/25 (about 41 px tall):** everything reads:
  - the white dress;
  - the dark head and the grin;
  - the basket, with red and green on top;
  - the necklace as a red line;
  - the jug as a terracotta lump at her side.

  The back view reads as the same woman walking away.
- **1/40 (about 25 px):**
  - **The basket's red top and the white dress still read; so do the dark head and the jug.**
  - The necklace is gone.
  - The face is a dark square with a light spot (the teeth).
  - The jug and her forearm merge into one orange-brown patch.
- **1/100 (about 10 px):**
  - What carries is a dark head under a red-and-green top, over a pale column.
  - **The dress hardly separates from the paving.** Lit dress `#e7d8b9` against lit paving `#e1cd98` is a luminance of about 217 against 205, about 6% apart. Her silhouette survives only because of her dark arms and the shadow.
  - In the game she will stand on the cream plaza (`ground 6 (plaza)`), so a white that is truly white, and cooler than the paving, matters.

## 7. Her main colours, sampled on the sunlit side

"Lit" is the median of the brightest quarter of the box; "median" is the whole box. Light from the right, so the lit samples are the faces turned right and up.

| Part | Box (x, y) | Median | Lit | Note |
|---|---|---|---|---|
| Skin (forehead, cheek, raised forearm) | 970-1030, 430-460; 1060-1090, 530-560; 1140-1180, 395-445 | `#9b5b25` | `#9d5b25` | The 2D sprite's is `#a35837`. Lies between `people.skin` `#b07a4f` and `#8a5a36`, more orange than either |
| Hair (front) | 930-980, 385-420 | `#271c10` | `#2b1f12` | The back view's hair in shade is `#0d0c07` |
| Dress (skirt, front) | 960-1120, 1030-1280 | `#e7d8b7` | `#e7d8b9` | **White cloth warmed by the sun.** The 2D sprite's is `#e6e5e5`. For data, a white such as the landowner's shirt `#f4f0e6`, which renders as this under the approved light, is nearer the intent than the cream as sampled |
| Dress (bodice) | 900-1080, 700-800 | `#e3d1af` | `#e5d6b5` | |
| Coral beads | 880-1090, 610-780 (red pixels) | `#de5d31` | `#e3663b` | |
| White beads | same box (white pixels) | `#e4dac1` | `#efe0c3` | Too small to matter in code |
| Basket | 800-1100, 270-330 | `#d3b265` | `#d6b66c` | Paler than the 2D basket's brown, and close to the paving |
| Watermelon flesh | 860-960, 190-235 | `#db4b36` | `#dc5039` | |
| Red flowers | 940-1060, 120-200 | `#cf3a28` | `#d74e33` | The same hue as the melon; together they make one red top |
| Rind and leaves (green) | 740-1180, 100-250 (green pixels) | `#415422` | `#75892e` | |
| Jug | 730-860, 1140-1280 | `#ca7f47` | `#cd824b` | The 2D sprite's is `#d27243` |
| Feet | 920-980, 1360-1410 | `#8b5024` | (in shade) | |
| Paving, for reference | 300-500, 500-700 | `#e1cd98` | `#e2ce99` | |

## 8. OBSERVATIONS

- OBSERVATION: only the front sprite was sent. The back view (1540-2060, 70-1380) was invented from the words alone. It still matches the 2D back sprite well, except for the missing clasp at the nape and the jug's height.
- OBSERVATION: her thick black brows and short-looking front hair, on a boxy body with no headscarf, make the front view read less clearly as a woman than the line-up's women, whose coifs and scarves do that work. The dress, necklace and earrings carry it at close range; at a distance the dress and basket do.
- OBSERVATION: the basket's pale tan (`#d6b66c`) is close to the paving. Against the sky or a dark wall it will read; on the plaza it will read only through its red and green load.
- OBSERVATION: the jug and her forearm are near in colour under the sun (`#cd824b` against `#9d5b25`, both orange), and at 1/40 they merge. A darker or redder terracotta, or the jug held against the white dress as in 2D, keeps them apart.
- OBSERVATION: the long shadows (0-750, 900-1250) are the picture's. The game's people cast none until the people are redone (the line-up's note says the same).
- OBSERVATION: the watermelon slices are each about as long as her head is wide, a whole half-melon's worth on one basket. That is fine at concept size, but in code two or three red blocks with a green edge are enough.
- OBSERVATION: a broad band of building shade lies across the top right (2200-2752, 0-400). It is the scene's, not hers.

## 9. Recommendation

**APPROVE WITH NOTES** for her outline, her dress, the basket on her head with the raised hand, and her main colours. The notes:

1. **The face, in code.** Use the line-up's face convention, not this one:
   - two-block eyes, thin brows;
   - a smile as a closed curve of a darker pink or brown block, not a band of white teeth.

   This is the style match (3) and most of the concern in 5.
2. **The watermelon: Daniel's decision.** For the city view it reads only as a red-and-green top and carries little risk. For any close-up, portrait or posting of this picture, the grin, the eye whites and the watermelon together are the reading most likely to be taken badly on an English-language stream (5). The safer options:
   - another period fruit of the coast (pineapple, papaya, guava, mamey or sapodilla), with the red flowers kept for colour;
   - or keep the watermelon and drop the grin (note 1).
3. **The jug at the hip,** as in the 2D sprite and the request, held against the white dress, not hanging by its handle at the thigh. That also keeps it clear of her forearm (8).
4. **White, not cream, in data.** The dress is white cloth seen in warm sun. Use a white such as `#f4f0e6`, not the sampled `#e7d8b9`, so she stays apart from the plaza's paving at a distance (6).
5. **Skin:** about `#9d5b25` as seen, or the 2D sprite's `#a35837`. She is a named figure, so fix her tone in her own entry rather than letting the name hash pick from `people.skin`; the nearest there are `#b07a4f` and `#8a5a36`.
6. **Hair** pulled back, with the bun at the back (as in the back view and the 2D back sprite), not cropped short in front.
7. **What to copy:** the silhouette (a long white column, a raised arm, a flat basket with a red top, the jug at one side) and four or five colours (skin, white, coral, basket, red top, terracotta). The necklace's beads, the seeds, the basket weave and the earrings will not survive at game size; the necklace is at most one red row.

**If the picture itself will be shown to the audience** (a post, a stream card, a portrait), **REDO** with:
- the line-up's face and a closed smile;
- the jug at her hip;
- and, at Daniel's word, a fruit other than watermelon.
