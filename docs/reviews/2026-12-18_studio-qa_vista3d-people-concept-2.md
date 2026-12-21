# Studio QA: the people's concept picture, second request (Vista 3D, plan B1)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Reviewed: `art_raw/concept/people_concept_2.jpg` (SJinn task `c37431f3`, nano-banana-pro, 2752x1536). Checked against its one input, `art_raw/concept/city_concept_approved.jpg`, the request in `studio/voxels.json` → `concept_people`, the game's `people` data, Daniel's rulings of 2026-12-18 and the first note (`2026-12-18_studio-qa_vista3d-people-concept.md`). Worktree `c16-vista-3d`, branch `vista-3d-camera` at `195a27f`. Filed as returned; nothing here has been fixed.*

**Recommendation:** APPROVE WITH NOTES (Daniel decides). The picture is a usable target for the eight game kinds, the soldiers, the friar, the women and the children. It fails in two places:
- one of the two free men of colour, the boatman, is drawn like the enslaved men;
- skin tone is not spread across the kinds.

Neither has to reach the data if the notes in section 9 are followed. If the picture itself is to be shown to the audience, or the libertos must come from it, the back row's right end needs a small redo.

## What was reviewed

- The result, looked at whole, then in four crops at 1:1 and faces and props at 2x to 3x.
- The request's prompt: `concept_people.lines` joined, 19 figures in two named rows.
- The approved city concept, for the light, the paving and the blocks.
- To judge the far view, the result was shrunk by 25 and by 40, as asked. The figures here are about 380 to 520 px tall, twice those of the first picture. So it was also shrunk by 50 and 75, which gives figures about 8 and 5 px tall, the sizes the first note judged. This is a smaller copy of a close line-up in strong light, not the whole-city camera. **Treat it as a guide only.**
- Colours were sampled as the median of a box on each garment (section 5).

Every coordinate below is in pixels of the 2752x1536 result, as x range, y range.

Figure boxes, used throughout:

| Row | Figure | Box (x, y) |
|---|---|---|
| Back | soldier 1 | 150-430, 210-700 |
| Back | soldier 2 | 440-690, 210-690 |
| Back | friar | 730-920, 260-670 |
| Back | woman 1 | 960-1160, 240-650 |
| Back | woman 2 | 1200-1430, 230-640 |
| Back | boy | 1450-1570, 340-620 |
| Back | girl | 1590-1710, 340-610 |
| Back | water carrier | 1730-1930, 210-600 |
| Back | porter | 1970-2150, 130-590 |
| Back | boatman | 2170-2350, 190-590 |
| Back | vendor | 2400-2600, 190-580 |
| Front | landowner | 80-420, 730-1360 |
| Front | labourer | 460-720, 750-1340 |
| Front | craftsman | 800-1060, 756-1320 |
| Front | merchant | 1130-1380, 640-1310 |
| Front | trader | 1430-1720, 700-1290 |
| Front | smuggler | 1740-2030, 690-1280 |
| Front | governor | 2080-2360, 650-1280 |
| Front | townsman | 2390-2660, 690-1280 |

## 1. Checklist

Only section E and F3 apply in full; G1 and G2 apply in part.
- The picture is a line-up on plaza paving. The only buildings are three façades cut off at the top edge (0-2752, 0-60), so A, B, C and D do not apply.
- It has no interface, so F1 does not apply.
- It has no bubbles or name tags, so E4 and G3-G5 do not apply.

```
A1-A3, A5, A6  N/A  no buildings, only façades cut off at the top edge.
A4  PASS   (adapted to figures) every figure is lit from the same side, the sun low behind and to the
           right; every shadow falls the same way (toward the viewer, lower left), as the houses' shadows
           do in the approved city concept.
B, C, D     N/A

E1  CANNOT TELL  the only doors (e.g. 330-490, 0-60) are cut off at the top edge and far behind the rows.
           Their width (about 130 px) against a back-row figure's shoulders (about 200 px) hints that the
           figures are large for the doors. Perspective makes that unsure. The size has to be set when the
           figures are built, against the game's doors.
E2  PASS   every figure stands on the paving.
E3  PASS   no figure overlaps another. The merchant's hat (1200-1300, 640-720) comes close below woman 2's
           feet but does not touch her.
E4  N/A

F1  N/A
F2  PASS   no error text, magenta or placeholder box.
F3  PASS   nothing modern. The child's T-shirt, the curb-link chain and the top hats of the first picture
           are gone. See 4 for two points of reading.

G1, G2  PASS  no text or lettering anywhere.
G3-G5   N/A
```

The request itself, line by line:

```
"Image 1 ... built entirely of cube blocks"; "every figure built of cube blocks, chunky,
 head about a quarter of the height, square head, block arms and legs"     PASS
           Head (hair to chin) about a quarter of the figure's height under the hat. The figures are
           built of much finer voxels than the city's houses: about an eighth of a head (see 3).
"two rows ... each figure apart ... three-quarter view from slightly above, every figure whole and
 the same scale"                                                            PASS
           Two rows, all whole and apart. The view is nearer to frontal than three-quarter.
"Front row, left to right" (8 figures)                                     PASS  all present, in order.
"Back row, left to right" (11 figures)                                     PASS  all present, in order,
           except the details below.
"two free Black working men ... in shirts, breeches and hats"              FAIL  boatman, 2170-2350,
           190-590: bare-chested, bareheaded, in drawers with a blue sash. He is dressed like the two
           enslaved men beside him, not as asked. The vendor (2400-2600, 190-580) is as asked.
"Skin tones range from fair to dark brown across every kind of person"     FAIL  the four African men
           (1730-2600, 130-600) are one very dark brown. All fifteen others, front row and back
           (80-2660, 210-1360), are one light tan (see 5). There is no middle tone and no dark-skinned
           soldier, craftsman, labourer, woman or child.
"Jars, baskets, trays, oars and pikes are stacks of cubes"                  PASS
           The jar (1740-1800, 360-460) is stepped blocks; the bundle, tray and oar are blocks; the
           baskets (1050-1160, 440-520; 1290-1400, 440-520) have a woven texture but stepped outlines.
"pikes"                                                                     Not as asked, not a fault
           the soldiers hold short halberds or partisans (head at 140-190, 210-280 and 410-470,
           210-280), about one and a half times their height. A pike was about five metres.
"Crisp shadows"                                                             PASS  clean edges at the
           feet, softening with distance as a real shadow does; nothing smeared as in the first picture.
"No text"                                                                   PASS
```

## 2. Figure by figure

"Close" means at 1:1. "Far" is judged from the 1/50 and 1/75 copies (figures about 8 and 5 px), a guide only.

| # | Asked for | Present, matches? | Told apart at close range? | Reads from far off? |
|---|---|---|---|---|
| 1 | Landowner: white shirt, grey breeches, wide black hat | Yes, matches. Black beard and hair, black shoes, white stockings | Yes | Yes: a black top over a pale body |
| 2 | Labourer: undyed cotton, rounded wide-brimmed straw hat | Yes, matches. The hat is now rounded with a crown, not a boater. Bare shins, sandals. Shirt and breeches are the same undyed colour | Yes | Weakly: a straw top on a body the colour of the paving. He fades into the ground |
| 3 | Craftsman: tan leather apron over a pale shirt | Yes, matches. Ginger hair and beard, no hat | Yes | Partly: an orange-brown column, close to the townsman (8) |
| 4 | Merchant: dark blue doublet, white ruff, tall tapering black hat, wide brim | Yes. The hat tapers only a little and the brim is moderate (a capotain); purple band. Beard | Yes, by the hat | **No, against the governor.** Both are near-black navy columns. The merchant is a shade blacker, the governor a shade bluer (see 5) |
| 5 | Rich trader: wine-red cloak, dark hat | Yes, matches, seen from the front now. Plum hat, black beard, gold clasp | Yes | Yes. The red is the strongest colour at both sizes |
| 6 | Smuggler: long green coat, olive slouch hat | Yes, matches. Long fair hair, brown under-coat, buckled belt | Yes | Yes: green |
| 7 | Governor: navy doublet, white ruff, navy hat with plume, gold chain over the ruff | Yes, matches. The chain hangs from the ruff's lower edge over the doublet, with a square pendant; red paning at the shoulders; beard | Yes, by the plume and chain | Partly. The navy hat is the only thing that separates him from the merchant at 5 px; the chain is gone |
| 8 | Townsman: buff doublet, brown cap | Yes, matches. Brown breeches, gold buckle | Yes | Partly: an ochre-brown column, close to the craftsman and to woman 1's ochre bodice |
| 9-10 | Two soldiers: comb morion, breastplate, red sleeves, pikes | Yes. Morions, breastplates, red sleeves and breeches, sword, halberd-like polearm (see 1). The two are near twins | Yes, as soldiers; not from each other | Yes: a grey and red pair, the polearms show |
| 11 | Friar: grey-brown habit, rope belt | Yes, matches. Tonsure, sandals | Yes | Yes: a plain grey-brown column to the feet |
| 12 | Woman: ochre and lilac, basket | Yes, matches. Lilac headscarf, ochre bodice, lilac skirt and apron | Yes | Yes: lilac |
| 13 | Woman: sage and undyed linen, basket | Yes, matches. White coif, sage dress, white apron | Yes | Yes: sage with a white top |
| 14 | Boy, long shirt or small adult dress | Yes: white shirt, brown sleeveless jerkin, grey breeches | Yes, by size | Only as a small dark figure |
| 15 | Girl, long shirt or small adult dress | Yes: red hair, light blue dress, white apron | Yes, by size and hair | Only as a small figure |
| 16 | Enslaved African water carrier: coarse cotton drawers, clay jar on his shoulder | Yes. Knee-length mottled drawers, bare chest. The jar is held at his chest under one arm, not on the shoulder | Yes, by the jar | No: a dark brown column like 17 and 18 |
| 17 | Enslaved African porter: bundle on his head | Yes, matches. Short white wrap, bare chest, a corded bale held on his head | Yes, by the bundle | The pale bale shows; the body is the same dark column |
| 18 | Free Black boatman with an oar, in shirt, breeches and hat | **Present, does not match:** bare chest, no hat, drawers and a blue sash. Only the oar marks him | Only by the oar. Nothing in his dress says "free" | No: the same as 16 and 17 |
| 19 | Free Black street vendor with a tray, in shirt, breeches and hat | Yes, matches. Yellow open shirt, sea-green breeches, brown cap, tray of goods | Yes | Partly: the yellow shirt makes him lighter than 16-18 |

B1 also asks for **named heads told apart**. The picture shows one figure per kind (the two soldiers are near twins), so it does not answer that. The request did not ask it to.

## 3. Blocks, consistency, proportions

- **Blocks throughout: yes.** Every figure, garment and prop is voxels; nothing is smooth or lathe-round, unlike the first picture.
- **Consistent with each other: yes.** One scale, one voxel size, one face convention (two-block eyes, a nose block, a pink mouth block), one light.
- **Consistent with the approved city: mostly.**
  - The paving is the same cream checker (lit `#dbc38a` here against `#c7b68c` on the city's plaza, slightly warmer).
  - The light is the same warm, low afternoon sun, with shadows the same way.
  - The figures are built much finer than the city's houses and its tiny people. That is expected in a close line-up, but it means the detail (beards, ruffs, buttons, the chain, the basket weave) is decoration that will not survive at the game's size.
- **The figures are lit from behind.** Their fronts, which face the viewer, are in shade. Every colour sampled on a front is darker than the colour the eye reads in the garment. See 5 for how to measure.
- **Proportions usable for code: yes.**
  - About four parts: a head a quarter of the height, a torso, short legs, square block arms.
  - Six silhouettes differ from the plain box body:
    - the cloak (trader) and the long coat (smuggler) widen the body;
    - the habit (friar) and the skirts (women) go to the feet;
    - the morion's comb and the polearm (soldiers);
    - the wide brims (landowner, labourer, smuggler) against the tall hat (merchant) and the plumed hat (governor).
  - These carry at small size better than colour does and should be copied.
  - The children are about 0.6 of an adult's height.

## 4. Period (Cartagena de Indias, about 1600)

In period and fitting:
- the comb morions, breastplates and red sleeves and breeches; halberds, as a town guard would carry;
- the ruffs and doublets of the merchant and the governor; the governor's chain of office and plumed hat;
- the landowner's wide hat, breeches and stockings;
- the craftsman's apron; the labourer's straw hat and sandals;
- the friar's habit, cord and tonsure;
- the women's coifs, headscarves, bodices, aprons, long skirts and baskets;
- the children's small adult dress, a sleeveless jerkin on the boy;
- clay jars, a corded bale, a boat oar, a vendor's tray.

Points of reading, not errors:
- **The merchant's hat** (1170-1300, 640-800) is a capotain: tall, a slight taper, a purple band, a moderate brim. That hat was worn around 1600. It still sits close to the "Pilgrim hat" picture a stream audience knows; a wider brim and a stronger taper would move it away.
- **The smuggler's** square gold belt buckle (1860-1920, 1040-1080) and the townsman's (2540-2580, 1030-1070) are plain enough to pass.

Nothing modern, nothing anachronistic enough to fail F3.

## 5. Colours against `people` and Daniel's rulings

The samples are medians of a box on each garment's front. Because the fronts are in shade, they are darker than the garment's own colour. Compare hue and how dark one kind is against another, not the hex values one to one. "Lit" is the brightest quarter of the same box, given where that part catches the sun.

| Kind | Data `people` [shirt, trousers, hat] | Seen in the picture | Against the data and the rulings |
|---|---|---|---|
| hacendado | `#f4f0e6`, `#3b3b3b`, `#2b2b2b` | shirt `#959186` (white in shade), breeches `#595244` (lit `#7b7057`), hat `#14110e` | Matches. Breeches grey as ruled, a little lighter and warmer than the data |
| campesino | `#e8dcc0`, `#8a7350`, `#c9a24f` | shirt `#9e906d`, breeches `#9c8c68`, hat lit `#d8bb69` | Shirt and hat match. The breeches are the shirt's undyed colour, not the data's darker brown. Keep the data's, or he vanishes into the paving |
| artesano | `#9c6b3f`, `#4a3b2a`, none | apron `#70431a`, sleeves `#8a7851`, ginger hair `#ca8539`, no hat | Matches in hue; the apron is the main colour |
| mercader | `#2f4f7f`, `#3b3b3b`, `#1f1f1f` | doublet `#0e1926`, breeches `#101a27` (navy, not grey), hat `#090b0a` | **Much darker than the data, and as dark as the governor.** The data's `#2f4f7f` is clearly lighter than the governor's `#1f2f5f`; keep it so |
| monopolista | `#7a1f2b`, `#2b2b2b`, `#1f1f1f` | cloak `#391113` (wine in shade), tunic `#1e120b`, hat plum `#3f282a` (lit `#634d45`) | Matches; the hat is plum, not black |
| contrabandista | `#4a5a3a`, `#2b2b2b`, `#6b643f` | coat `#29381d`, under-coat brown `#392919`, hat `#3c4423` (lit `#9a8c46`) | Matches; olive hat as ruled. The coat is a purer green than the data's grey-green |
| gobernador | `#1f2f5f`, `#1f1f1f`, `#1f1f1f` | doublet `#080b16`, breeches `#0f0e1a`, hat navy `#2c2c39` (reads royal navy, white plume), gold chain `#947922` | Navy as ruled. **The data's trousers and hat are black; the picture's are navy.** The navy hat and the plume are what tells him from the merchant, so the data's hat would have to change to keep that |
| vecino | `#c9b48f`, `#6b5a3f`, none | doublet `#725728` (lit `#836532`), breeches `#55390f`, cap `#865523` | Hue matches. **The picture gives him a brown cap; the data has no hat.** His ochre sits close to the craftsman's apron and woman 1's bodice (`#7d5216`) |

Skin, against `people.skin` (`#f1c9a0` … `#5e3b22`, drawn by a hash of the name across every kind):
- **Fifteen figures share one light tan.** In shade: landowner `#8e623d`, labourer `#996c42`, soldier `#936640`, friar `#9f7246`, smuggler `#937349`.
- **The four African men share one very dark brown.** In shade: `#2a180b` to `#2f190c`. In the same light they are about 0.3 of the light figures' brightness. The data's darkest tone is about 0.4 of its lightest, so this brown is darker than anything in the data.
- The picture has two tones where the data has five. It should not be the source for skin; the data's hash should stay.

The first note's points 6 and 7, by colour:
- Signature colours: trader red, smuggler green, friar grey-brown, women lilac and sage are each one kind's own.
- Merchant and governor collide (see above).
- The craftsman, the townsman and woman 1 share an ochre-brown family.
- The apron (`#70431a`) is now a different brown from every skin tone: met.

## 6. How people of different origins are shown

Daniel ruled that the enslaved men may look enslaved. The water carrier and the porter are bare-chested in drawers and a wrap; that is not raised here. What remains:

- **The libertos do not read as two free men.**
  - The vendor does: shirt, breeches, cap, a trade.
  - The boatman (2170-2350, 190-590) is dressed exactly like the enslaved men: bare chest, no hat, drawers.
  - So three of the four Black men are bare-chested, and nothing but one yellow shirt tells free from enslaved.
  - A viewer will read the group as four enslaved men, one of them clothed.
- **Dark skin appears only on those four.** Every other figure, soldiers and craftsmen included, is the same light tan. In Cartagena about 1600 a large share of the town was of African or mixed descent, in many trades. The picture's town is white except for its labourers in bondage. The request asked for the opposite ("across every kind"). On stream this is the reading that could be taken badly, more than the enslaved men's dress.
- **The four stand together at the far right end of the back row**, as the prompt ordered, apart from everyone else. That is the prompt's doing, but in a picture shown publicly it reads as set apart.
- **Faces.** The four have the same face convention as everyone else: block eyes, a nose block, a small pink mouth block. I see no exaggerated features and nothing I would call a caricature. The light mouth block stands out more on dark skin, but it is the same block everyone has.
- **At far range** the four become dark columns whose faces disappear first; the light figures' faces last longer. That is contrast, not design, but it adds to their reading as one group.

## 7. What the first note asked of a second request

| # | Asked | Met? |
|---|---|---|
| 1 | No figures carried over; a line-up of every kind, same scale and light | **Met.** Every figure is new; two rows on the paving |
| 2 | The friar and two children in period dress | **Met** |
| 3 | African carriers and porters dressed like the other workers; skin tones spread across every kind | First half **superseded** by Daniel's ruling (they may look enslaved). Its replacement, libertos in shirts, breeches and hats: **half met** (the vendor yes, the boatman no). Skin across every kind: **not met** |
| 4 | Governor the most formal: ruff, hat, chain of office over it (now navy by ruling) | **Met** |
| 5 | Merchant's hat tapering with a wider brim; labourer's straw hat rounded | Labourer **met**. Merchant **partly**: a capotain, a slight taper, a moderate brim |
| 6 | One signature colour per kind | **Partly.** Trader, smuggler, friar and the women are each their own. Merchant and governor are both near-black navy. Craftsman, townsman and woman 1 share ochre-brown |
| 7 | Aprons a different brown from any skin | **Met** |
| 8 | Jars and baskets as cubes; crisp shadows | **Met** (baskets carry a woven texture on stepped outlines) |
| 9 | A far view | Done by shrinking, by design (`concept_people.about`); see 2 |

## 8. OBSERVATIONS

- OBSERVATION: the figures throw long shadows, longer than they are tall, while the game's people cast none (plan question 8: a dark patch until the people are redone). The shadows are not part of what is copied.
- OBSERVATION: the two soldiers are twins. Two of a kind will need something else (beard, sleeve colour, a plume) if named heads are to be told apart.
- OBSERVATION: the labourer is undyed from hat to sandals and sits on cream paving. At 8 px he is the faintest figure in the front row. In the game he will be the commonest figure, on the same ground.
- OBSERVATION: the girl's light blue dress (1610-1700, 430-600) is the only light blue. It is harmless, but it sits in the merchant and governor's family at a distance.
- OBSERVATION: the first note's tree and stand-ins are gone. The figures are in the common "voxel toy" convention, and I recognise no specific game's character.
- OBSERVATION: the governor's red shoulder paning (around 2105-2120, 920-950 and 2340-2355, 920-950) is the only red on him. At a distance it is lost, which is fine.

## 9. Recommendation

**APPROVE WITH NOTES** for the eight game kinds' silhouettes and main colours, the soldiers, friar, women, children and the vendor. The notes:

1. **Merchant against governor.** Keep the merchant at the data's lighter blue `#2f4f7f` (or lighter), not the picture's near-black. Give the governor the picture's navy hat (data now `#1f1f1f`) so he keeps a mark of his own at a distance.
2. **Brown and ochre cluster.** Separate the craftsman (tan-orange apron) and the townsman (buff, data `#c9b48f`) by lightness. Decide whether the townsman gets the picture's brown cap (data: none).
3. **Labourer.** Keep the data's darker breeches `#8a7350`, so he does not vanish on the paving.
4. **Skin.** Take skin from `people.skin` by the name's hash for every kind, as now, not from the picture. The picture has only two tones and ties the dark one to the African figures.
5. **Libertos.** Do not take the boatman as the model for a free man. Build libertos from the vendor (shirt, breeches, cap), or give the boatman a shirt and a hat in code.
6. **How to measure.** Measure colours on the lit side (hat tops, shoulders) or lift the shaded fronts; the fronts here are in shade.
7. **What to copy.** Copy silhouettes and two or three colours only. Beards, ruffs, buttons, chain links and basket weave will not survive at game size.
8. **The changes Daniel approves along with the picture,** relative to `people` as it stands:
   - the governor's hat and breeches navy, not black;
   - the trader's hat plum, not black;
   - the merchant's breeches navy, not grey;
   - the townsman's cap.

   Each needs his word before it goes into data.

**If the picture itself will be shown to the audience** (a post, a stream title card), or if the libertos must come from the art, **REDO the back row's right end only**. That means:
- the boatman in shirt, breeches and hat;
- skin tones spread across the other kinds as well, a dark-skinned soldier, craftsman, labourer or woman among them;
- the free and enslaved men not standing as one group at the end of the row.
