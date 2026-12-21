# Studio QA: an accent for each named head (3D view, branch `vista-3d-people`, commit 4d3fedd)

Reviewer: studio QA (`studio/crew/qc.md`), independent of the change. Date: 2026-12-21.
Asked: are heads of one kind told apart close up and at the stream view, do the eight colours read on the hats and bodies they sit on, does any accent clash with a kind's ruled colours or make one kind look like another, is any accent out of period or unfit for a stream, does it hold in dry light and in rain.

## What I looked at

- The builder's pictures, `logs/people/acc/01..05` (eight merchants in front, craftsmen, smugglers and labourers behind; rain).
- My own, all in `logs/qa_accents/` (scripts `_lineup.mjs`, `_tally.mjs`, `_names.mjs`, `_find.mjs`, `state.json` and `map.json` taken from the server on :5001):
  - `dry/`: a stress line-up at the Plaza Mayor in dry light (`rain=0`, `day=0.4`). The names were picked from the hash so the weak pairs show up: a landowner with a cream sash, a landowner with cream on both places, a merchant with a blue sash, one with a purple band, one with a purple sash, labourers with gold and orange bands on straw, a smuggler with a red band. Behind them, six craftsmen and two monopolists. Pictures: `00_stream` is the default plaza shot at distance 34, 1920x1080, and `00_stream_crop4x.png` is that shot enlarged; `01_front` is at 6.5, `03_back` at 5, `04_near` at 12 and `05_mid` at 22.
  - `rain/`: the same people in rain, with the craftsmen in front so their fronts show.
  - `shots/plaza_dry|plaza_rain|plaza_dusk.jpg`: the plaza shot as the stream has it.
- The code (`accentOf`, `band`, the sash in `makeFigure`), `people.accent` and every kind's ruled colours in `studio/voxels.json`.
- Who wears what among the 72 heads the live server has: 66 houses, 3 notables, 2 notables' followers and the governor (`node logs/qa_accents/_tally.mjs`).

## Checklist (people and screen; A to D are not affected by this change and were not judged)

- E1 PASS. Accents do not change a figure's size.
- E2 PASS.
- E3 PASS.
- E4 PASS. Name tags are unchanged.
- F2 PASS. No errors on any page load (`shots.mjs`: `ok` ×3).
- F3 PASS, with an observation. Coloured sashes (*fajas*) and hat bands are both in period. See O1 on the red sash.

## The questions asked

### Told apart close up: FAIL (fixes 1, 3)
Up close the idea works where the accent can be seen. In `acc/01_front` and `dry/01_front`, eight merchants show eight different accents. But the hash does not spread the colours, and the craftsmen's sash is hidden:

- **One colour in four is green.** The colour is `hash(name + '·accent') % 8`. With FNV-1a the low three bits depend only on the low bits of the name's own hash: the colour is a fixed permutation of `hash(name) % 8` (`_names.mjs`: `0->7 1->4 2->5 ...`). The result among the 66 houses is colour indices `9 7 8 3 9 7 4 19`: green `#6a9a2e` 19 times, purple 3.
  - Of the 23 merchants, **6 wear the same green sash** (Molino Cacao Pérez, Casa Aguirre, Obraje de Getsemaní, Carnicería El Cuchillo, Bodega Castillo, Empresa Tabacalera). The 23 merchants have 15 different accents.
  - **Both smugglers have the same green band** (Taller Moreau, Confitería Porras), and green on their olive hat is the weakest pair there is (RGB distance 57).
- **Craftsmen: the apron hides the sash.** A hatless look always takes the sash. The sash is 0.19 h deep, and the apron hangs at z 0.085 to 0.105 h, 0.25 h wide, so from the front only a stub 0.035 h wide shows at each side (`rain/01_front.jpg`, front row: green, purple, blue and teal stubs at the hips, nothing across the body). From behind it reads well (`acc/03_back`).
- **Craftsmen are fully alike in pairs.** Their only place is the sash, so 8 looks serve 19 heads (17 houses and the two stonecutters). **Five pairs are identical in accent, skin and hair:** Charcutería La Salchicha / Horno de Ladrillo; Ahumadero El Humo / Compañía de Algodón; Tabaquería Valverde / Maese Andrés, cantero; Herrería de Herrera / Gaspar, cantero; Casa de los Genoveses / Aljibe de los Portales.

### At the stream view: FAIL against the B1 row's words, PASS in the follow view (fix 5)
- **Plaza shot, distance 34** (`dry/00_stream.jpg`): a figure is about 25 to 30 px tall and a sash is 1 to 2 px. The accents cannot be read at 1:1. Enlarged four times (`00_stream_crop4x.png`), only the craftsmen's sashes show from behind. The hat bands do not show at all: from the high camera the crown and the brim cover them. Heads are told apart there by their name tags alone.
- **Distance 22** (`dry/05_mid`, `acc/04_mid`): gone, except a cream band on a black hat.
- **Distance 12** (`dry/04_near`, `rain/04_near`), about the follow camera (`camera.distance` 11): sashes read; bands read only on the low side of the hat.
- **Distance 5 to 6.5:** everything reads except the pairs under the next heading.

The B1 row in `VISTA_PLAN.md` asks for named heads "told apart, readable from the whole-city view". The accents give that in the follow view and closer, not at the plaza shot or beyond.

### Do the colours read on the hats and bodies: FAIL for four pairs (fix 2)
Contrast ratio, with RGB distance in brackets, and checked against the pictures:

| Accent | Sits on | Ratio (dist.) | Seen |
|---|---|---|---|
| cream `#f2eee2` sash | landowner's shirt `#f4f0e6` | 1.02 (5) | **invisible** (`dry/01_front`, Casa Bravo: the sash hides his dark belt, so he looks *less* marked than before) |
| cream `#f2eee2` sash | labourer's shirt `#e8dcc0` | 1.17 (40) | near invisible (live: Granja Alcántara) |
| gold `#e0b030` band | straw hat `#c9a24f` | 1.19 (41) | near invisible (`dry/01_front`, Los Acosta; live: Granja de Trigo, Cantera de Tierrabomba) |
| orange `#d9822b` band | straw hat | 1.22 (51) | weak |
| green / red / purple / blue band | smuggler's olive slouch `#6b643f` | 1.12 to 1.78 | readable only close up, by hue |
| purple `#7b3f8c` band | black hats, the monopolist's plum `#4a2635` | 1.8 to 2.3 | reads as the merchant's own ruled band `#3e2a4a` (1.79 against it): a merchant with a purple band looks like one with no accent |

Every other pair reads in the pictures. Cream, gold, orange and green on black hats are the strongest. Red, teal and blue on the merchant's navy read, but blue on navy (1.68) only just.

### Clash with a kind's colours, or one kind like another: PASS, with observations
No accent turns one kind into another: kind still reads by dress and hat (`dry/01_front`, `rain/04_near`). The near clashes are side effects of colour, not of kind: cream on the landowner and labourer, and purple against the merchant's band (above). See O1 and O2.

### In period, fit for a stream: PASS, with observations O1 and O3

### Dry and rain: PASS
Rain darkens every colour about equally. The same pairs read and the same pairs fail (`dry/01_front` against `rain/01_front`, `dry/04_near` against `rain/04_near`). The cream band on a black hat is the most legible accent in both.

## Fixes (numbered, key and value)

1. **Spread the colour and the place; no two heads of a kind alike while looks last.** In `accentOf` (`static/vista3d/main.js`), take the colour and the place from mixed bits rather than `k % 8` and `(k >>> 8) % 3`. For example, mix `k` first (`k ^= k >>> 16; k = Math.imul(k, 0x85ebca6b); k ^= k >>> 13; k = Math.imul(k, 0xc2b2ae35); k ^= k >>> 16`). Better still, deal the looks per kind: a head takes the first (colour, place) not yet worn by a head of its kind, starting from its hash, so the 23 merchants get 23 of the 24 looks and the 9 landowners 9. Record it as `people.accent.deal: "per kind"`.
2. **Skip a colour that does not show where it sits.** In `accentOf`, if the sash's colour is within RGB distance 60 of `L.body`, or the band's within 60 of `H.col`, take the next palette colour. Record it as `people.accent.min_distance: 60`. This removes cream on the landowner and labourer, gold and orange on straw, and green on the olive slouch. Also lighten the purple: `people.accent.palette[3]`: `#7b3f8c` → `#9b5bb0` (3.55:1 on `#1f1f1f`, 2.79 on the plum hat, 2.76 against the merchant's own band).
3. **Craftsmen: the sash over the apron.** When the look has an `apron`, draw the sash deeper than the apron's front (depth 0.19 h → 0.22 h; `people.accent.sash_depth_apron: 0.22`), so it reads as the apron's tie across the body from the front. Or give hatless kinds a second place, such as a coloured cap, so they have more than 8 looks for 19 heads.
4. **Smugglers:** covered by fixes 1 and 2. With two heads, they must not share a look.
5. **Write down where the accents work.** In the B1 row of `docs/view/VISTA_PLAN.md`, record that the accents tell heads apart in the follow view (distance about 11) and closer. At the plaza shot (34) and in the whole-city view they do not show, and the name tags do that work. Or, if Daniel wants them at 34, the sash's height would have to go from 0.065 h to about 0.09 h. That is his choice, not a fix to make unasked.

## Observations

- **O1** The red sash (`#c23b22`) was the Spanish soldier's field sign around 1600 (*banda roja*), and the soldier's sleeves are `#a3262a` (RGB distance 38). A merchant with a red waist sash can read as an officer to a viewer who knows that. A red hat band does not. Optional: `people.accent.sash_not: ["#c23b22"]`.
- **O2** Gold `#e0b030` is 29 RGB from the governor's chain and the monopolist's clasp (`#c9a23a`). Purple and gold on labourers and craftsmen sit above their station (sumptuary rules). Optional: a quieter palette for the poorer kinds.
- **O3** The two pupils who follow Doña Dhyna Luna (Isabelita, Juanita) are made with `house = true` in `spawnNotables`, so they wear accents (a red and a cream sash). They are neither heads nor notables, which goes against `people.accent.about`.
- **O4** A merchant whose accent is the sash keeps his ruled purple band. That is correct, but it means "band" and "sash only" merchants differ at the hat only by band height (0.045 h against 0.025 h). Fix 2's lighter purple also settles this.

VERDICT: SHIP WITH FIXES (fixes 1, 2, 3; 4 follows from them; 5 is a record, and the size change in 5 is Daniel's choice)

## Re-check, 2026-12-21 (commit 8012ebb)

What changed:
- The hash is mixed before the colour and the place are chosen.
- A colour within `min_distance` 60 (RGB) of what it sits on is passed over for the next. For a sash that is the shirt and the belt; for a band, the hat and the kind's own band.
- Purple is now `#9b5bb0`, and the red became rose `#b5466e` (O1).
- Over an apron the sash is 0.22 h deep (`sash_depth_apron`).
- The B1 row now says the accents serve the follow view.
- Looks are not dealt per kind, because heads arrive over time and a deal would depend on their order. I accept that reason.

How I checked:
- `node logs/qa_accents/_tally2.mjs` runs the served `accentOf`, lifted from `main.js`, over the live server's heads (`state2.json`). The served script carries the new hash mix.
- Pictures: `logs/qa_accents/recheck_dry/` and `recheck_rain/`. Six craftsmen and two labourers stand in front; landowners, merchants and smugglers stand behind. All are live names, and they include the remaining weak cases.

Results:
- **Spread: PASS.** Colour counts over the 72 heads are 6 to 13, against 3 to 19 before. Per kind:
  - landowners 9/9 distinct, labourers 10/10, monopolists 5/5, smugglers 2/2 (no longer one green band);
  - merchants 23 heads, 14 looks, at most 4 alike;
  - craftsmen 19 heads (17 houses and the two stonecutters), 7 looks, at most 4 alike.
  - Pairs identical in accent, skin and hair: 2, against 5 before. They are Charcutería La Salchicha and Horno de Ladrillo (craftsmen, green sash), and Fábrica Cienfuegos and La Compañía Sevillana (merchants, blue on both places). Without a deal per kind some coincidence is the price; that is acceptable.
- **Colours on what they sit on: PASS, one remainder.**
  - No sash or band-only accent is now within 60 RGB of what it sits on.
  - Cream on the landowner is gone; the two landowners wear green and gold sashes that read (`recheck_dry/01_front`).
  - The lighter purple and the rose read on black hats and on the olive slouch (`recheck_rain/04_near`).
  - **Remainder (R1):** a "both" accent is checked only against the shirt and belt, not the hat. Two live labourers still carry an almost invisible band on straw: Chacra Narváez, gold, 41; Granja de Trigo, orange, 51 (`recheck_dry/01_front`, two left figures). Their sash reads, so they are still told apart. In effect they wear a sash only. Fix (optional): for `both`, check `under` against the shirt, belt, hat and band together.
- **Craftsmen: PASS.** Across the apron the sash now reads from the front as a full band (`recheck_dry/01_front`: rose, blue, gold, cream, green, orange). No flicker or z-fighting was seen against the apron.
- **Rose for red: PASS.** Rose (cochineal) suits the period and the port, and is 77 RGB from the soldier's sleeves.
- **Rain: PASS.** Same readings as in dry light at distance 12 (`recheck_rain/04_near`).
- **Distance: as recorded.** Readable at the follow distance and closer; at the plaza shot, by name tag.
- O3 (the pupils wear accents) is unchanged. It is an observation, not a blocker.

RE-CHECK VERDICT: SHIP. R1 is optional.
