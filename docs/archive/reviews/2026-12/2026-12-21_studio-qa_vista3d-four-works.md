# Studio QA: the four works of `concept_halls` (Vista 3D, plan D, `/vista3d?work=workshop:<chain>`)

Reviewer: studio QA (`studio/crew/qc.md`), independent of the change. Date: 2026-12-21. Tree: 71aad92 plus uncommitted changes.

**Looked at.**
- **Renders.** `logs/works/r1/` and `r2/`, plus my own fresh shots in `logs/works/qa/`, which are identical to them. I looked at each whole and in crops (`logs/works/qa/*.png`).
- **The target.** `concept_halls.jpg`, top right and bottom row, against `approved_for`.
- **The data and code.** `props.room.works`; in `main.js`, `twist` to `vat`, the four `ROOMS` entries, `crew` and `buildRoom`.
- **The route.** `_sample_room`, and the live `/api/spectate/sample/workshop/<chain>`.
- **Not seen.** A razed works, which I checked by reading only.

**VERDICT: PASS WITH NOTES.** All four read as their trades:
- **Tabaquería:** rollers at a long table, dark tied twists, crates of rolls.
- **Herrería:** a brick hearth with its hood and chimney, the smith at the anvil, a quench tub, tongs on the wall.
- **Botica:** blue and white albarelos, a mortar and a brass balance, a brazier with a pot.
- **Tintorería:** blue cloths on poles, three vats, a copper on a fire.

**Held in all four:**
- table 0.42, stools 0.24, bench 0.3;
- faceless people, two far walls, light from the left;
- the chest kept.

**The data shows as the route says:**
- 2 of 3 places filled, with one empty stool;
- the lots by `per`: tabaco 3 rolls, cigarros 2 crates; hierro 4 bars, the rack 6 tools for 12 held; quina 3 sacks, extracto 3 jars; añil 4 cakes, tinte 2 jars;
- the make on the bench.

**Razed (by reading):** `buildRoom` swaps `R.fire` for char, and the hearth, the hot iron, the brazier and the dye fire are guarded too; the walls soot.

**The HUD:** "Muestra (no es de la partida)", with no turn, "2 de 3 puestos", and the way back.

Fix 1 to 3 before a stream.

## Findings, worst first

1. **MAJOR: the dyer's vats show no indigo.** `tintoreria.jpg` 820-1080, 400-625; crop `tin_vats.png`.
   - **What `vat()` draws:** a solid `disc` of wood from 0 to `hh`, then the indigo from `hh-0.04` to `hh-0.01`, inside the wood, where it is never seen.
   - **How it reads:** brown barrels or stumps. The concept's first read, blue in wooden vats, is lost, and the wet cloth stands on a lid. This is the troughs' old fault (trade rooms, finding 4).
   - **Fix:** hollow it as `trough()` is: staves as a ring of thin boxes, the dye 0.05 below their top.

2. **MAJOR: the smith's rack reads as a railing** (Daniel's fix). `herreria.jpg` 1270-1440, 385-580; crop `her_rack.png`.
   - **What `rack()` draws:**
     - the hoes hang handle down with their iron at y 0.08-0.2, so they read as mallets or brooms standing on the floor;
     - the machetes are pale slivers 0.05 wide, half hidden behind the handles;
     - with the two posts and the bar, the whole reads as a balustrade.
   - **Fix:** follow the concept, pegs on the wall:
     - hoes blade up over the bar, the blade broad (about 0.18 x 0.12) and facing the camera;
     - machetes 0.08 wide with a dark grip;
     - the two kinds alternated, with gaps between them.

3. **MAJOR: the bellows reads as a small table** (Daniel's fix). Crop `her_forge.png`, upper left.
   - **What is drawn:**
     - a flat board on four legs, the leather set back and in shadow, so it reads as a drawer, and the hand at it as a man at a desk;
     - the lever (u 0.52-0.58) stands 0.02 clear of the board, attached to nothing.
   - **Fix:**
     - a wedge, its boards stepping narrower to the nozzle, the top board rising to the back;
     - the leather wider than the boards, lighter, in two or three folds;
     - the lever tied to the back end, by a rope to a post or a beam.

4. **MINOR: the anvil's face is at 0.64, the smith's chest.** The stump is 0.34 and the anvil 0.30.
   - **Fix:** a stump of about 0.18, which brings the face to about 0.46. Keep the larger plan and the horn: that is the "bigger" Daniel asked for.

5. **MINOR: the loose leaf has bright green cards.** Crop `tab_table.png`.
   - The colour is `trade.leaf_green` #5f8a3a, which reads as paper. Daniel asked for greenish-brown.
   - **Fix:** use `leaf_cured` and `leaf_brown` only; taper the leaves and overlap a few.

6. **MINOR: the dyer's pole starts at his face.**
   - Its first segment is at y 0.82, v 2.12. His 'work' hands are at about y 0.5, v 2.27, and hold nothing.
   - The eight small boxes read as a stepped beam.
   - **Fix:** start the pole at the hands, in fewer, longer segments that overlap.

7. **MINOR: the cigars are drawn three ways, and only two of them follow the data.**
   - **The three:**
     - two open crates of 64 twists, fixed;
     - the cigars lot, two closed plain crates;
     - a closed crate on the bench.
   - **Why it matters:** the open crates stay full with no cigars held, and in a razed works. The secadero's racks had the same fault (trade rooms, finding 5).
   - **Fix:** do as `rack()` does (`r.shelved`): the open crates are the lot, filled by qty / `per`, and the make on the bench is drawn as twists.

8. **MINOR: the botica's bark and herbs read as books or tags.** Crop `bot_counter.png`.
   - They are uniform flat slabs, 0.1 x 0.37.
   - **Fix:** tie them narrow at the cord, wider and ragged below; give the bark pieces of different lengths.

## Observations

9. **Botica:**
   - the copper pot, flat orange, reads as a jelly mould;
   - the albarelos have no waist, and read as boxes with a blue band.
10. **Tintorería:**
    - the fire mouth, `R.fire` on brick, hardly shows;
    - the cloths hang flat against the wall like blue shutters. The concept drapes them over the pole.
11. **Tabaquería:**
    - the cured-tobacco lot (form `roll`) reads as dark planks;
    - a twist lies at the empty place too (`slice(0, places(r)[0])`). Use `filled` if that place should show a missing hand.
12. **Every room:** the pale seam in the far corner remains (rooms note, finding 8).

VERDICT: PASS WITH NOTES. Fix 1 to 3 before a stream; 4 to 8 at the next pass; 9 to 12 are for the record.

## Fixes made after this note
1. The vats are hollow: a floor, sixteen staves, two hoops, the indigo a hand below the rim (`vat`).
2. The smith's tools hang on pegs from a board on the wall: hoes blade-up, their broad blades to the room; machetes with broad blades and dark grips (`rack`, `works.grip`).
3. The bellows is a wedge, wide at the back and narrowing to its pipe, two boards with folds of leather between (`works.leather_light`, `leather_fold`); the lever is tied to the top board.
4. The anvil stands on a low stump, its face at the smith's waist (0.45).
5. The loose leaf is greenish-brown (`works.leaf_olive`), no bright green.
6. The dyer's pole starts at his hands (0.5) and runs in finer steps up over the vat.
7. The crates hold the rolls the house has, one for every `works.rolls_each` cigars, up to `rolls_most`. The cigars are not drawn as a lot as well. A roll lies on the table only before a hand at work.
8. The herbs hang as leafy bundles widening from their stems, the bark as curled strips of three lengths.

From the observations: the botica's pot is round-bellied, the jars are waisted with the band at the waist, and the dyer's fire shows in a dark mouth. The flat cloths and the corner seam stand as they are.
