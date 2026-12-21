# Studio QA: the people's concept picture (Vista 3D, plan B1)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Reviewed: `art_raw/concept/people_concept_1.jpg` (SJinn task `411a3efe`, nano-banana-pro, 2752x1536), against its two inputs and the request in `studio/voxels.json` → `concept_people`. Worktree `c16-vista-3d`, branch `vista-3d-camera` at `8455bd7`. Filed as returned; nothing here has been fixed.*

**Recommendation:** REDO (Daniel decides). About half of it is a usable target (see "What can be kept"); as a whole it should not become data.

## What was reviewed

- The result, `art_raw/concept/people_concept_1.jpg`, looked at whole, then in eight crops at 1.7x to 2x, then faces and props at 4x.
- Image 1, `docs/shots/vista3d/2026-12-18/b1/people_reference_close_1600.jpg` (1920x1080): today's box people at the close camera.
- Image 2, `art_raw/concept/city_concept_approved.jpg`: approved 2026-12-15 for buildings, light and ground tone only.
- The prompt (`concept_people.lines`) and the game's kinds and colours (`studio/voxels.json` → `people`).
- To judge the whole-city view, the result was scaled down by 25 and by 40 (a figure about 8 px, then about 5 px tall). That is a smaller copy of a close view, not the whole-city camera. Treat it as a guide only.

Every coordinate below is in pixels of the 2752x1536 result, as x range, y range.

## The main finding first

The model did not redraw the crowd. It kept Image 1's box people where they stood and added about seventeen new, detailed figures in the empty half of the square. The cluster right of the stalls, the figures along the bottom edge, and the two navy named heads with black hats are Image 1's stand-ins. They have the same positions and the same faceless boxes. Only the light changed. The prompt invited this: it said "Repaint Image 1 … the same size as in Image 1". So the picture shows two kinds of people side by side, and it gives no target for the commonest commoners.

Stand-ins carried over (about 22):
- right cluster 1966-2639, 417-844;
- right edge column 2350-2752, 940-1536;
- lower left 400-502, 860-1036;
- bottom 1319-1437, 1042-1239; 1517-1618, 1042-1229; 1426-1528, 1432-1536;
- navy heads 1159-1287, 1271-1536 and 1747-1880, 1319-1536;
- the two straw-hatted labourers by the fountain, 961-1052, 369-577 and 1095-1180, 363-550 (stand-in bodies with a straw hat, no face, no hands).

## 1. Checklist

Only section E and F3 apply in full. The picture has no buildings to judge (one cut-off façade at the top edge), no wall, no harbour, no interface and no text. The square, fountain, tree and stalls are Image 1's, which is the built game, not something this picture proposes.

```
A1-A3, A5, A6  N/A  no buildings in the picture.
A4  PASS   (adapted to figures) every figure is lit from the same side and throws its shadow the same way
           (to the left), as in Image 1.
B, C        N/A
D1-D3       N/A  the square, fountain, tree and stalls are Image 1's, unchanged, not the subject.

E1  CANNOT TELL  no door stands near any figure. Judged instead against the stalls and fountain, see 3.
E2  PASS   every figure stands on the paving.
E3  PASS   no building to stand in front of or behind. Figures running into each other: see OBSERVATIONS.
E4  N/A    no name tags or bubbles.

F1  N/A
F2  PASS   no error text, magenta or missing-image box.
F3  FAIL   people_concept_1.jpg, 678-769, 1106-1229: the child wears a plain white T-shirt and bright blue
           shorts, which reads as modern children's clothes.
F3  FAIL   668-790, 646-844: the governor wears a thick curb-link gold chain over an open black coat,
           with no ruff and no hat. It reads as a modern chain, not an office chain of 1600, and he is
           dressed less formally than the merchants beside him, who wear ruffs.
F3  FAIL   1576-1672, 502-716 and 1683-1784, 545-769: the merchants' hats are perfectly cylindrical, with
           a narrow flat brim and a band. They read as 19th-century top hats or "Pilgrim" hats. A tall-crowned
           hat was worn around 1600, but this drawing will be read as a top hat on stream.
           (The same flat-crowned "boater" straw hat on the labourers, e.g. 961-1052, 369-430, is
           inherited from Image 1 and has a milder version of the same problem.)

G1, G2  PASS   no text or lettering anywhere (the request's one negative line held).
G3-G5   N/A
```

The request itself, line by line:

```
"clearly separate figures … stands apart … whole outline shows"  FAIL  stand-ins overlap in the right
           cluster (1966-2639, 417-844) and the right edge column (2350-2752, 940-1536); see OBSERVATIONS.
"a friar in a brown habit"                       FAIL  no friar anywhere in the picture.
"children"                                       FAIL  one child only (678-769, 1106-1229), seen from behind.
"every figure built of cube blocks"              FAIL  see 3: clay jars and baskets are round.
"Every shape is a cube or a stack of cubes"      FAIL  the same.
"the same size as in Image 1"                    PASS  roughly: new figures are 190-240 px tall where the
           stand-ins near them are 170-200 px.
"in the colours and warm afternoon light of Image 2"  CANNOT TELL  the ground, fountain and stalls are
           almost unchanged from Image 1. Only the tree became a brighter, more saturated green.
"No text"                                        PASS
```

## 2. Figure by figure

The far columns are judged from the 1/25 and 1/40 copies. "Close" means at the stream's close camera, which this picture copies.

| Asked for | Present? Where | Told apart at close camera? | Reads from far off? |
|---|---|---|---|
| Landowner (hacendado) | Yes, 523-662, 283-507. White buttoned shirt, dark wine breeches, white stockings, wide black hat, beard | Yes, clearly | Partly: a white body with a black top. At 5 px he is close to any white-shirted commoner |
| Farm labourers (campesino) | Only as stand-ins: two by the fountain (961-1052, 369-577; 1095-1180, 363-550) and several in the right cluster. Off-white body, flat straw hat, no face | Only by the hat | No. Off-white on cream paving, they vanish at 1/25 |
| Craftsmen (artesano) | Yes, two at the green stall, 1763-1843, 385-555 and 1907-1998, 427-598. Brown leather apron over a white shirt | Yes | No. A brown dot, the same as the porters (see 5) |
| Merchants (mercader) | Yes, two, 1576-1672, 502-716 and 1683-1784, 545-769. Royal-blue doublet, white ruff, tall black hat, dark breeches | Yes. The two can be told apart only by one having a beard | Partly: a dark blue dot with a black top. It merges with the governor's black at 1/40 |
| Rich trader (monopolista) | Yes, 1453-1560, 577-785. Wine-red cloak, seen from behind only. The head is a plain tan cube with no hair, hat or face | Yes, by the cloak alone | Yes. The deep red is the most readable colour in the picture at both scales |
| Smuggler (contrabandista) | Yes, 951-1074, 737-951. Long green coat, olive slouch hat | Yes | Yes. Green is distinct at both scales |
| Governor (gobernador) | Yes, 668-790, 646-844. Black coat, gold chain, white cuffs, bare head | Yes, mainly because two soldiers stand beside him | Only as a group. At 5 px he is a black dot and the chain disappears. Alone, he cannot be told from a merchant |
| Two soldiers | Yes, 604-705, 566-833 and 785-887, 577-790. Comb morion, steel breastplate, red sleeves and hose, a staff | Yes | Partly: grey and red, they read as a grey pair |
| Townswomen | Yes, three. 192-331, 550-748: white coif, rose bodice, lilac skirt, basket. 310-443, 491-694: rust headscarf, sage skirt, dark bodice, basket. 769-919, 929-1164: white coif, green bodice, wine-rose skirt, basket, leading the child | Yes, by the long skirt and coif | Partly: the white coif shows. The third woman's red skirt and green bodice use the trader's and the smuggler's colours (see 6) |
| Friar | **Absent** | — | — |
| African water carriers and porters | Three. 1554-1650, 91-262: jar held at the chest, yellow loincloth, bare torso. 1709-1832, 134-326: bundle on the head, jar on the back, bare torso, white wrap. 43-251, 855-1042: two jars, white loincloth, bare torso | Yes, but only by being undressed and carrying jars (see 5) | No. A brown dot, the same brown as the craftsmen's aprons |
| Children | One, 678-769, 1106-1229, from behind; the head is a plain brown cube | Yes, by size | No |
| (the game's 8th kind, vecino) | Not asked for by name. The townswomen are the only candidates. A male vecino has no target | — | — |

Not settled at all: B1 asks for **named heads told apart**. The picture shows one figure per kind. Two of a kind (the two merchants) differ only by a beard, which is invisible past the close camera.

## 3. Blocks, scale, light and palette

- **Two styles in one picture.** The new figures are built from fine voxels, about an eighth of a head: ruffs, buttons, beards, a link chain, basket weave, the morion's comb. The carried-over stand-ins are about eight whole boxes each, with no face or hands. Even counting the new figures alone, building them in code means many more boxes than today's figures (see OBSERVATIONS).
- **Not all cubes.** The clay jars are lathe-round (1600-1650, 130-215; 43-120, 860-960; 175-250, 950-1040), and the baskets are rounded with woven texture (e.g. 30-140, 640-720). The trader's cloak falls in smooth folds. All of this goes against "every shape is a cube" and cannot be copied into block specs as drawn.
- **Proportions.** The new figures have a head about a quarter of their height, a chunky "toy" proportion, close to the stand-ins'. They are consistent with each other.
- **Scale.** Consistent with the stalls and fountain. A craftsman's waist is at the stall counter (1763-1843, 385-555). The labourers by the fountain reach about the basin rim plus a head. Nobody is a giant or a dwarf, except the child, which is intended.
- **Light.** The sun and shadow direction follow Image 1 (shadows to the left), not Image 2 (shadows to the lower right). The game is the authority, so that is right. But the shadows have soft, brush-smeared edges (right half, 2200-2700, 450-900; left, 380-700, 650-800). The approved light is warm and *crisp* (ruling of 2026-12-17). And the figures cast long shadows, while the game's people cast none (plan question 8). From far off the shadows are larger than the people.
- **Palette against the approved city.** The figures' colours sit well against the cream paving. The tree turned a brighter, more saturated green than both inputs. The paving, fountain and stalls stayed Image 1's.
- **Against the game's data (`people`), if colours are to be measured and copied:**
  - the governor is black in the picture (the request's "about" also says black), but navy `#1f2f5f` in the data;
  - the landowner's breeches are a dark wine, not the data's grey `#3b3b3b`;
  - the smuggler's hat is olive (about `#6b643f` sampled), not the data's brown `#5b3a22`;
  - the merchants' blue is brighter and more saturated than `#2f4f7f`.

  These are not errors in the picture. They are changes Daniel would be approving along with it, so they should be named.

## 4. Period (Cartagena de Indias, about 1600)

In period and fitting:
- the soldiers' comb morions, breastplates and red sleeves;
- the merchants' ruffs and doublets;
- the landowner's hat and breeches with stockings;
- the women's coifs, headscarves, bodices, long skirts and baskets;
- the smuggler's long coat and slouch hat;
- clay water jars.

Out of place:
- **The child's** T-shirt and short blue shorts (678-769, 1106-1229): modern.
- **The governor's** chunky curb-link chain over an open coat, with no ruff (668-790, 646-844). It reads as modern jewellery. A governor of 1600 would be the most formal man on the square: black doublet, a ruff, a hat, a chain of office worn over them.
- **The merchants' hats** drawn as top hats (see F3).
- **The labourers' straw boaters**, flat-topped and flat-brimmed: a late-19th-century shape. Inherited from Image 1.
- **The friar**, the one figure that says "Spanish colony" at a glance, is missing.

## 5. How people of different origins are shown

This is the finding I would put first for a stream.

- The three African figures are **the only people in the picture without clothes on their upper body**, in loincloths only. Everyone else, down to the labourers, is fully dressed.
- They are also **almost the only dark-skinned figures**. The prompt asked for skin tones "from fair to dark brown" across the square. The model put dark brown on the porters and kept everyone else fair to tan. The soldiers' faces are a middle brown under the helmet.
- So the picture ties dark skin to being half-naked and carrying loads. A stream audience could fairly read that as demeaning, whatever the history of enslaved water carriers in Cartagena. Colonial images of water carriers and porters also show them in shirts and drawers.
- Their faces are drawn with the same simple eyes-and-mouth as everyone else. I see **no exaggerated features** and nothing I would call a caricature in the faces themselves.
- Two consequences for the data:
  - (a) The game draws skin from `people.skin` by a hash of the name, across every kind. If this picture is copied as is, dark skin becomes a property of one kind of figure, which the data deliberately does not do.
  - (b) The porters' bare-skin brown (`#653d1d` sampled on the chest, 1575,176) is **the same colour** as the craftsmen's leather apron (`#653b1e`, 1794,496). From far off, a porter and a craftsman are the same brown dot.

## 6. OBSERVATIONS

- OBSERVATION: figures run into each other, against "stands apart so its whole outline shows":
  - in the right edge column (2350-2752, 940-1536), a navy figure's body is fused into the beige figures in front of and behind it;
  - in the right cluster (1966-2639, 417-844), five or six stand-ins are packed into one mass.

  Both are carried over from Image 1. Shown on stream as a target, they suggest the crowd is meant to clump.
- OBSERVATION: the rich trader (1453-1560, 577-785) and the child are seen only from behind. There is no face, hair or hat to build the trader's head from; his head is a bare tan cube that reads as bald.
- OBSERVATION: the third woman (769-919, 929-1164) wears a wine-rose skirt and a green bodice: the trader's colour and the smuggler's colour. At a few pixels she can be taken for either. Each kind's signature colour should belong to that kind alone.
- OBSERVATION: at the whole-city scale, only four things survive:
  - the trader's red;
  - the smuggler's green;
  - the governor's group (as a black-and-grey cluster);
  - the women's white coifs.

  Merchants merge into the governor's black. Labourers, craftsmen, porters and the stand-in commoners become beige and brown flecks indistinguishable from each other and from their shadows. "Readable from the whole-city view" (B1) is not shown by this picture for more than three kinds.
- OBSERVATION: the new figures carry details that will not survive being built in boxes at the game's scale: buttons, beards, chain links, ruffs, basket weave. If the redesign copies the silhouettes and the two or three main colours per kind, it is enough; anything finer is lost past the close camera.
- OBSERVATION: the new figures (square heads with pixel faces, block arms) are in the common "voxel toy" convention. I recognise no specific game's character, skin or name.
- OBSERVATION: the tree's bright saturated green (around 1150-1560, 125-460) is a change from both inputs that nobody asked for.

## 7. Recommendation

**REDO**, because as a whole the picture would put three things into data:
- half a crowd that was never redesigned;
- a depiction of the African figures that should not go on stream as it is;
- a governor, a child and two hat shapes that are out of period.

It also leaves out the friar, a second child, the campesino and vecino as real designs, and any answer to "named heads told apart".

**What can be kept** (as notes for the next request, or approved partly if Daniel prefers):
- the landowner;
- the two merchants, with lower-crowned hats;
- the rich trader's wine-red cloak (seen from the front next time);
- the smuggler;
- the two soldiers;
- the craftsmen's aprons;
- the three townswomen's dress, with skirt colours that do not borrow another kind's signature.

Their scale against the stalls is right and their colours sit well on the paving.

**What a second request should change:**
1. Do not give Image 1 as the picture to repaint. Give it for camera and scale only, and say that every figure is newly made; better, ask for a square with no figures from Image 1 at all. Or ask for a line-up: every kind standing in one row on the plaza paving, front three-quarter view, the same scale, the same light. That is what the data will be measured from.
2. Name the friar and two children, in period dress (a child in a long shirt or a small version of adult dress).
3. Dress the African water carriers and porters like the other working people (shirt and knee-length drawers, a headcloth), and spread skin tones across every kind, including merchants, craftsmen, labourers and soldiers, as the game does.
4. The governor in a black doublet with a white ruff, a black hat and a gold chain of office worn over the ruff, so he is the most formal figure on the square.
5. Merchants' hats: a tall but tapering crown and a wider brim (no cylinder and band). Labourers' hats: a wide-brimmed, rounded straw hat, not a flat boater.
6. Give each kind one signature colour no other kind wears: trader red, smuggler green, merchant blue, governor black. Keep women in other tones (ochre, lilac, sage, undyed).
7. Leather aprons a different brown from any skin tone.
8. Jars and baskets as stacks of cubes, like everything else. Shadows crisp, not soft.
9. A second, small view of the same figures from far off (the whole-city distance), to check that each kind still reads at a few pixels.

Before any of it is copied into data, the gap between this request and `people` (governor black or navy, breeches, hat colours) needs Daniel's word.
