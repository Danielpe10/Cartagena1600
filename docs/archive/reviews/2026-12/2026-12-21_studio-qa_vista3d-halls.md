# Studio QA: the Cabildo's chamber and the Governor's hall (Vista 3D, plan D, `/vista3d?hall=cabildo|gobernador`)

Reviewer: studio QA (`studio/crew/qc.md`), independent of the change. Date: 2026-12-21. Tree: c90fd4d plus uncommitted changes.

**Looked at.** `logs/halls/r3/cabildo.jpg` and `gobernador.jpg` (1586 start, turn 6), whole and in crops (`logs/halls/qa/`); `concept_halls.jpg` (top-left, top-middle) against `concept_halls.approved_for`; `props.room.halls`; `main.js` from `chair()` to the two `ROOMS` entries, `hallTake`, `hallHud`; `_hall` and `_hall_home`; the live route on :5003 at turn 6. Candidates, tasas, petitions, an empty treasury, no guard spending: **by reading only**.

**VERDICT: PASS WITH NOTES.** Both halls read at a glance as what they are:
- **Cabildo:** a long table under a dark cloth, the alcaldes at its ends, six regidores along it, the clerk with book and inkwell, a plain cross, the closed chest with three brass locks.
- **Governor's hall:** a dais with the governor in a high-backed chair under the canopy; a table with papers, book and seal; the Cross of Burgundy (ragged red saltire on white, the right way); two guards in morions with halberds; an iron-bound strongbox.
- **Held from the earlier rooms:** table 0.42, seats 0.24 (chair backs 0.85, the governor's 1.15), faceless people, two far walls, warm light from the left.
- **Seats and data:** every sitter is on his seat facing the table; eight chairs match `cabildo.OFFICES` (2 + 6), each house in its kind and accent. The HUD agrees with the route figure for figure.

Nothing visibly floats or sinks. Fix 1 before a stream; the rest are minor.

## Findings, worst first

1. **MAJOR: the canopy reads as a floating cream box.** `gobernador.jpg` 845-1030, 150-240 (`gob_dais.png`).
   - The tester and its 0.26 valances make a solid slab.
   - The back cloth (`canopy_dark` #cbbb98) is the whitewash's colour and vanishes.
   - The drapes (v 0-0.32) stand against the back wall behind the chair, unseen.
   - The concept has heavy drapes falling at the front corners to the dais.
   - **Fix:** a back cloth that stands off the wall (crimson or damask); drapes at the tester's front corners (v ≈ 0.9) down to the dais; a thinner tester with a fringed valance.

2. **MINOR: the governor and his petitioners do not face each other.**
   - The governor faces +v. The bench (`bench(5.42, 1.35, 5.75, 3.65)`) is at the +u rim, its sitters facing -u toward the dais's side and the flag.
   - With 0 petitions, the front half of the hall is bare floor.
   - **Fix:** the bench in front of the dais across his line of sight (along u at v ≈ 3.2, sitters facing π), as in the concept.

3. **MINOR: a petition paper with no petitions.**
   - `papers(..., Math.max(1, d.petitions || 0))` draws one paper while the HUD says "0 peticiones abiertas". The approval says a paper for each open petition.
   - **Fix:** drop the `Math.max(1, …)`.
   - **By reading:** at 4-6 papers the second row reaches the table's front edge and touches the book.

4. **MINOR: the voting jar reads as an orange box.** `cabildo.jpg` 1030-1060, 520-555.
   - `jar(3.9, 1.9, h, R.clay)` is a square block 0.18 wide in bright clay, the most saturated thing on the black cloth. It reads as a crate or lantern.
   - **Fix:** rounder and darker (the `disc()` profile), or smaller.

5. **MINOR: the clerk and the near row are hidden by their chair backs.**
   - Chair backs (0.92) stand higher than a seated head (0.78). The near regidores and the clerk show only hat crowns and arms (`cab_table.png`, `cab_clerk.png`).
   - The concept's clerk is a figure seen writing.
   - **Fix:** turn the clerk's place round: the chair on the wall side facing +u, the desk toward the room.

6. **MINOR: HUD wording (`hallHud`).**
   - "Casa Aguirre 2" needs "votos".
   - "(50%)" is unlabelled, and "escolta 0 (31%)" reads as a contradiction. Say "eficacia".
   - "guarnición 600" is `garrison_spend` in pesos but reads as 600 soldiers; "situado" also lacks a unit.
   - **By reading:** a tasa prints as "a 2.75", with an English point beside "3,5%" and no unit.

7. **MINOR: the arca's middle lock sits half under the middle iron band** (`cab_arca.png`). In `arca()`, lock a = 0 ±0.04 against band -0.02 to +0.03. **Fix:** put the locks between the bands.

8. **MINOR, by reading only:**
   - The halberd's back spike (z -0.054 to 0.018) stands about 0.03 off the shaft (z 0.047 to 0.074).
   - The board's limit of 5 tasas is hard-coded, unlike `papers_most` and `bench_most`.

## States checked by reading

| State | Drawn | |
|---|---|---|
| Candidates | Up to 4 on the wall bench, in their kinds | correct |
| Tasas | Up to 5 notices with wax seals | correct (8) |
| Motions | Up to 6 papers | correct |
| Petitions | min(n, 6) papers and min(n, 4) petitioners | correct, but see 3 |
| Treasury ≤ 0 | An empty open chest | correct |
| No guard spending | One guard (by the flag) | correct |
| No governor | An empty chair | correct |
| No council | Empty chairs; "sin cabildo elegido todavía" | correct |

## Observations

9. The strongbox uses the house chest's scale (full at 4,000), so 231 pesos reads as almost empty. That is as approved; noted for Daniel.
10. With no tasas, the empty board reads as a blank dark panel.
11. The `tile` floor is a flat colour; the concept's is tiled.
12. The pale seam at the far walls' corner remains (trade rooms, observation 15).
13. Georgia draws 0 like "o" ("o peticiones abiertas"), in every HUD of the view.
14. The councillors wear their hats at table; the concept's are bareheaded. This is consistent with the accent ruling.

VERDICT: PASS WITH NOTES. Fix 1 before a stream; 2-8 at the next pass; 9-14 for the record.

## Fixes made after this note
1. The canopy: its back cloth crimson (`props.room.halls.canopy_back`), the tester thinner, the drapes at its front corners falling to the dais and tied back with gold.
2. The petitioners' bench stands before the dais, its sitters facing the governor.
3. A paper on the governor's table for each open petition, none when there are none.
4. The vote jar is round and darker (`halls.jar`), beans at its mouth.
5. The clerk sits with his back to the wall, his front to the room. The near row of regidores keeps its high-backed chairs, as the concept has them.
6. The HUD: votes as "votos"; each budget line as "N pesos, rinde P%"; the situado, the garrison and a tasa's cap in pesos, the cap with a decimal comma; "ninguna moción" and "ninguna petición abierta" instead of a 0.
7. The town chest's bands stand between its three locks.
8. The halberd's back spike is on the shaft; the board's notices are counted by `halls.tasas_most`.
11. The floor is tiled light and dark (`kinds.hall.tiles`, `floors.tile_light`).

Observations 9, 10, 12 and 14 stand as they are.
