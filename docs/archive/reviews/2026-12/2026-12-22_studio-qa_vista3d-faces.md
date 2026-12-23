# Studio QA: faces on the block people (Vista 3D)

*2026-12-22. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Subject: worktree `c16-vista-3d`, branch `vista-3d-faces` at `694c108`. The code is `addFace()` in `static/vista3d/main.js`, called from `makeFigure`, `makeSeller` (María) and the plain box path of `makePerson`; the data is `studio/voxels.json` → `people.face`. Checked against Daniel's request ("but people dont have faces yet", "yes start the faces"), the approved line-up `art_raw/concept/people_concept_2.jpg`, María's approved concept (`maria_concept_1.jpg`: "a closed smile and no teeth showing"), and my own earlier note on María (`2026-12-18_studio-qa_vista3d-maria-blocks.md`), which warned about features that read as goggles. Filed as returned. Nothing here has been fixed.*

**VERDICT: AMBER, which is SHIP WITH FIXES (findings 1 and 2; finding 3 before merge).** The faces do what was asked. Every figure now has two eyes, brows, a nose that stands out and a mouth. The men's beards vary by kind and by name, as in the line-up concept. María and the bread-women have a closed smile with no teeth. The "sunglasses" band of the first try is gone. Seen from behind, the head stays plain. At the stream's default plaza distance the faces are specks and add no noise. In the close view, the follow camera and the rooms they read well. Two things are wrong on screen:
1. **A named woman has a beard.** Doña Dhyna Luna, a notable whose line the follow camera picks up, wears a black moustache and a goatee.
2. **On the darkest skin the mouth disappears.** That takes the closed smile away from half of the bread-women.

A third point cannot be judged yet: the faces add about 40 % more boxes to the people mesh, and their frame cost has not been measured.

## Findings

### 1. Doña Dhyna Luna wears a moustache and a goatee (must fix)
- **Pictures:** `logs/faces/qa/q_dhyna_row.jpg` (leftmost figure) and `z_dhyna_x3.jpg` (her face, three times larger). A black moustache split by the nose and a black goatee hang below her chin.
- **Cause:** a notable with no look of her own stands in as `vecino` (`spawnNotables`, `kindOf = n => P[n.sprite] ? n.sprite : (n.stand_in || 'vecino')`). `people.face.beards.vecino` is `[null, "moustache", "full", "goatee"]`, so three names in four get a beard. Her name's hash picks `goatee`.
- **Rule broken:** the data's own rule, in `people.face.about`: "a kind not listed is clean-shaven (women, children, the friar)". The beard is chosen by the stand-in kind, not by who the person is.
- **The same risk applies to her two girls,** Isabelita and Juanita, who are also `vecino`. Their hashes happen to give `null` today. Renaming either one, or adding another woman or child notable with no look of her own, can give a girl a moustache. As of today, all five notables resolve to: Dhyna `goatee`, Isabelita `null`, Juanita `null`, Maese Andrés `null`, Gaspar `moustache`.
- **Where a viewer sees it:** she is a speaking notable, and the follow camera goes to whoever speaks, so a stream will show her up close.

### 2. On the darkest skin the mouth, and with it the closed smile, cannot be seen (should fix)
- **Pictures:** `z_front_women_x2.jpg`, second figure (the bread-woman, `casabera`): her mouth and smile corners are almost invisible. Compare María (third), whose smile reads clearly. Also `z_women_heads.jpg` and `z_monopolista_x4.jpg`.
- **Measured contrast** of `face.mouth` `#5e2a22` against each skin:

| Skin | Mouth contrast |
|---|---|
| `#f1c9a0` | 7.4 : 1 |
| `#d9a77a` | 5.3 : 1 |
| `#b07a4f` | 3.1 : 1 |
| `#8a5a36` | 2.0 : 1 |
| `#5e3b22` | **1.16 : 1**, the same colour to the eye |
| María `#a35837` | 2.2 : 1 |

- **Who is affected:** the kinds with `skin_range [3,4]` (`aguador`, `cargador`, `tambor`, `pescador`, `casabera`) draw this skin for half their names, and `liberto` (`[2,4]`) for a third. `casabera` is one of the four `smile` kinds, so for half of the bread-women the feature Daniel approved for María (the closed smile) does not show.
- **Beards have the same problem in brown hair.** A beard is drawn in the hair colour. On `#5e3b22` the hair colours give 1.85, 1.62, 1.22, 1.17 and 1.98 : 1, so for most hair colours the beard is a blur. The eyes (`#1b120c`, 1.87 : 1 on that skin) are still visible because they are small and square.

### 3. The cost is not measured (before merge)
- **What I counted:** the faces add about 7.6 boxes per person. The 25-figure line-up goes from 481 parts with `?faces=0` to 671 with faces, which is +39 %. The stream page I loaded had 136 people and 3,502 parts.
- **Why it matters:** each part is an `Object3D` whose matrix is recomputed and copied into the instanced mesh every frame (`updatePeople`). The draw call count stays the same, as the commit says, but the CPU work per frame grows by the same share.
- **What I did not do:** I ran no frame-time measurement, because the soak test was running on 5006. The commit adds the `faces` set to `tools/qa/fps3d.mjs`, and it should be run after the soak and before merge.

### 4. The commit says all sizes are data, but many are in the code (minor)
The commit message says "All sizes and colours in studio/voxels.json", and the `about` says the same. In fact `people.face` holds only the eyes, brows, nose and mouth. These are numbers inside `addFace`:
- the beard shapes: full beard `0.19 × 0.075` at `0.13`, side pieces `0.012 × 0.1 × 0.1` at `±0.104`, moustache `0.09 × 0.022` at `0.135`, goatee `0.05 × 0.055` at `0.165`, beard depth `B = 0.016`;
- the smile corners: `0.014` square, `0.01` up and `0.004` out;
- the head's front `0.095` and a feature's depth `T = 0.012`.

Either the claim or the code should change.

## Observations (a viewer would notice; no rule covers them)
- **OBSERVATION `z_monopolista_x4.jpg`, `z_gobernador_x4.jpg`:** the nose stands in front of the moustache and splits it into two blocks about the size of an eye. Seen from a little above (the stream's angle), a face with dark hair can read as four dark squares in a 2 × 2 grid, a second pair of eyes under the first. It is clearest on the monopolist.
- **OBSERVATION `z_gobernador_x4.jpg`, `z_mercader_x4.jpg`:** on figures with a ruff (governor, merchants), the ruff's top (`top + 0.035h`) covers the lower half of the mouth and all of the goatee. The governor's data allows only `goatee`, so his pointed beard never shows and he reads as wearing a moustache only. The approved line-up gives the governor a clear pointed beard (lower row, seventh figure).
- **OBSERVATION `z_dhyna_x3.jpg`:** on a figure without a ruff, the goatee hangs 0.02 of a person's height below the chin, standing out from the shirt. At game distance it reads as a dark tongue more than a beard.
- **OBSERVATION `z_gobernador_x4.jpg`:** dark skin with the lightest hair colour (`#a0602c`) makes the brows and moustache lighter than the face, like highlights. The skin and hair pairing is older than this change, but the faces make it visible.
- **OBSERVATION `z_close_men_heads.jpg`, `z_34_men_x2.jpg`:** the two merchants in the line-up have the same face except the moustache colour. That is intended (same kind, same look); I note it only because the line-up puts them side by side.
- **For whoever reuses the line-up script:** `a.g.visible = false` does not hide the town's people. The instanced people mesh ignores `visible`, which is why the town's own governor turns up behind the stall in `q_34_mid.jpg`. This is a scratch-script matter, not a fault in the build: the build never hides people that way.

## Checks that pass

| Check | Answer | Evidence |
|---|---|---|
| Every kind has eyes, brows, nose, mouth | PASS | `q_front_men`, `q_front_work`, `q_front_women`, the `b_close_*` pictures |
| Brows no longer merge with the eyes ("sunglasses", my note of 2026-12-18) | PASS | `z_mercader_x4.jpg`: a clear skin gap between brow and eye. At street distance (`z_street_heads.jpg`) only the eyes register, and no band forms |
| María: closed smile, no teeth | PASS | `z_front_women_x2.jpg` (third figure), `b_close_women.jpg` |
| Beards by kind, two men of one kind differ | PASS | `z_close_men_heads.jpg`, `q_34_mid.jpg` (full, moustache and clean-shaven among the commoners) |
| Women, children and the friar clean-shaven **when drawn as their own kind** | PASS | `q_front_women`, `q_front_work`. Fails for a woman standing in as `vecino`: finding 1 |
| Seen from behind, no face shows through | PASS | `q_back_men.jpg` |
| From the side, the nose and the beard's side pieces stand out and nothing pokes through the hat | PASS | `z_side_x2.jpg`, `q_34_men.jpg` |
| From above, brimmed hats cover the face, the morion does not | PASS (expected) | `q_above_men.jpg`, `q_above_women.jpg` |
| Children: features scale with the child | PASS | `z_front_women_x2.jpg` (the two on the right) |
| Night | PASS | `q_night_men.jpg`, `q_night_women.jpg`. Faces read, and the dark-skin mouth is lost as by day |
| Stream default plaza view | PASS | `q_stream_plaza.jpg`, `z_plaza_x3.jpg`: faces are a speck, nothing flickers or reads as noise in a still |
| `view=close` and the follow camera | PASS | `q_stream_close.jpg`, `z_close_x3.jpg`; `q_stream_follow2.jpg`, `z_follow_x3.jpg` (Maese Andrés: eyes, nose, mouth readable) |
| Rooms (`hall=cabildo`, `hall=gobernador`, `room=Trapiche Hernández`, `room=Hacienda San Marcos`) | PASS | `q_room_cabildo.jpg`, `z_cabildo_x3.jpg`, `q_room_trapiche.jpg`. Seated councillors show faces, and nothing pokes through a hat |
| `?faces=0` gives plain heads | PASS | `q_front_men_nofaces.jpg` |
| Page errors | PASS | none on any page I loaded |

**The `qc.md` checklist.** This change touches only people's heads.
- A1–A6, B1–B6, C1–C3 and D1–D3: not affected; I saw no change in any picture.
- E1 PASS: the person scale is unchanged.
- E2 PASS.
- E3 PASS: the faces are in the same instanced mesh and sort with their heads.
- E4 PASS.
- F1 PASS.
- F2 PASS: no placeholder boxes or magenta.
- F3 PASS: no modern-looking feature.
- G1–G5: not affected; the change adds no text.

## What I did not check
- **Frame time:** not measured, because of the soak on 5006. See finding 3.
- **Motion:** I looked only at stills. Small thin boxes on a moving, turning head can shimmer at middle distance (about 6 to 16 units), and a still cannot show that. Someone should watch the plaza at `view=close` for a minute.
- **Bankrupt houses:** the faces should wash out with the rest of the person (`updatePeople` lerps every part), but I did not see one on screen.
- **The 1600 layer:** not checked; only the 1586 start (turn 77) on port 5003.
- **Tonsure:** the friar's tonsure from above was hidden behind a stall in my pictures, so I have not seen it.
- **Workshops in rooms** (`?work=`): not opened.
- **Other notables:** I counted the five notables on this map. Others may come with other maps or later data.

Pictures: `logs/faces/qa/` (scripts `qa.mjs` and `dhyna.mjs`, run as `QAJS=0 node <script> 5003`; `crop.py` makes the `z_*` enlargements), plus the maker's `logs/faces/b_*.jpg`. The server on 5006 was not touched.

## Re-check of `00bd5e9` (same day)

**VERDICT: GREEN (SHIP) for how the faces look. Merge still waits on finding 3**, the frame time, to be measured with the `faces` set of `fps3d.mjs` once the soak on 5006 has finished. Findings 1, 2 and 4 are fixed, and the fixes broke nothing that I could find. Two small new observations follow; neither blocks.

I read `git show 00bd5e9`, looked at the maker's pictures in `logs/faces/fix/`, and took my own with `logs/faces/qa/recheck.mjs` (the `r_*` pictures and their `zr_*` enlargements). For finding 2 I worked out the new colours for every skin and hair pair from the data.

| Finding | Re-check | Evidence |
|---|---|---|
| 1. Doña Dhyna Luna's beard | **Fixed.** `spawnNotables` passes `n.sprite` / `f.sprite` as the face's kind. Dhyna and the two pupils now have looks of their own, which are not in any `beards` list, so all three are clean-shaven. Her name can no longer pick up a stand-in's beard, and the masons keep theirs through `cantero`. | `logs/faces/fix/z_dhyna.jpg`, `qa/zr_dhyna_front_x2.jpg`, `fix/z_masons.jpg` |
| 2. Mouth unseen on the darkest skin | **Fixed.** On `#5e3b22` the mouth becomes `#371a15` (1.61 : 1, from 1.16), and the bread-woman's smile now shows. Every other skin keeps the original mouth colour. Brows and beards step darker only when they would fall under 1.6 : 1. | `fix/z_women.jpg` (second figure), `fix/z_work.jpg` |
| 3. Frame cost | **Open**, as agreed: not measured during the soak. | none |
| 4. Numbers in the code | **Fixed.** The beard shapes, the sideburn, the depths, `over_ruff` and `smile_corner` are now in `people.face`. A few small offsets stay in `addFace`: the head's front `0.095` (half the head's depth, which is itself drawn in code), the spectacles standing `0.006` proud, and the smile corners' `0.7` and `0.003` placing. None of them is a size a designer would tune. | the diff |
| Obs. moustache split into "a second pair of eyes" | **Fixed.** The nose is shortened to 0.034, and the moustache sits whole under it. | `fix/z_men_a.jpg`, `fix/z_men_b.jpg` (the monopolist) |
| Obs. the ruff hides the governor's beard | **Fixed.** The mouth ends where the ruff starts, and the pointed beard stands in front of the ruff. It reads as a beard from the front, at three-quarter and from above. | `qa/zr_ruffs_34_x2.jpg`, `qa/zr_ruffs_above_x3.jpg` |
| Obs. goatee like a tongue | **Fixed.** It is wider and shorter (0.06 × 0.04) and now ends only 0.008 below the chin. | `qa/zr_beards_front_x2.jpg` (last figure) |

**What you asked me to look at.**
- **The faces of a girl and a woman.** All three have a plain face with no beard, and Dhyna has her glad face (`zr_dhyna_front_x2.jpg`). The pupils now have a child's scale and an apron instead of a grown vecino's body.
- **Spectacles at stream distance and from above.** At the default plaza distance (`r_dhyna_plaza.jpg`) they are a pale speck, like the rest of the face. In `view=close` (`zr_dhyna_close_x4.jpg`) and from above (`zr_dhyna_above_x3.jpg`) they read as light frames round the eyes. They do not merge with the brows into a band. The frame colour `#cfc6b0` keeps them apart from the dark brows, which is the opposite of the "sunglasses" fault.
- **Ruffed men from above.** The beard tip shows as a dark block on the front of the ruff (`zr_ruffs_above_x3.jpg`). The ruff still reads as a ruff, and nothing pokes through the hat.
- **The red-hair beard on brown skin.** See the first observation below.

**New observations (minor, no change needed to ship).**
- **OBSERVATION `zr_beards_front_x2.jpg`, first figure (`Q hacendado 49`: skin `#8a5a36`, hair `#a0602c`, full beard):** the commit says "a red beard stays reddish", but on this skin the stepping takes the beard halfway to `dark_hair`, which gives `#5d3a1e`, a plain dark brown. The red lock of hair beside it under the hat stays red. Two other cases:
  - On the darkest skin, red hair is already lighter than the face at 1.98 : 1, so it is left as it is. The governor's light brows and beard from my first note remain on that pairing (`fix/z_men_a.jpg`, left).
  - On `#b07a4f` the beard does stay reddish (`#7f4d25`).

  Stepping toward a dark red-brown for red hair, rather than toward near-black, would keep the claim. This pairing is rare and does not need to block.
- **OBSERVATION `zr_beards_front_x2.jpg`, third and fourth figures:** over a ruff, a thin white strip of the ruff's top shows between the mouth (which ends at 0.165) and the pointed beard (which starts at 0.168). Head-on, the beard can look like a dark tie on the collar more than a beard on the chin. At three-quarter it reads as a beard. Starting the beard at 0.165 would close the gap.
- **OBSERVATION `zr_dhyna_front_x2.jpg`:** Dhyna and the two girls wear the same short boxy crop of hair as the men. That comes from the figure's hair, not the face. The approved line-up gives girls long hair (`people_concept_2.jpg`, top row, the red-haired girl), and Dhyna reads as a woman only from her skirt and smile. It is outside this change, but a viewer following her will notice it.

**Not re-checked:**
- motion shimmer (I looked only at stills);
- the rooms, the night and the friar's tonsure (`addFace` changed only in ways the pictures above cover);
- frame time.

No page I loaded showed an error. The server on 5006 was not touched.
