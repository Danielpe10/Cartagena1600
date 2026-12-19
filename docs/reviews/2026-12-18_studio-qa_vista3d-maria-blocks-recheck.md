# Studio QA recheck: María Mulata in blocks (Vista 3D, plan B1)

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`). This recheck covers findings 1-4 of `2026-12-18_studio-qa_vista3d-maria-blocks.md` against branch `vista-3d-maria` at `38a9a51`. The fix commit changes `makeSeller` in `static/vista3d/main.js` and `people.maria_mulata` in `studio/voxels.json`. Daniel ruled that the cloth pad stays, so it is not rechecked. Filed as returned; nothing here has been fixed.*

**VERDICT: SHIP.**
- Findings 1, 2 and 3 are fixed.
- Finding 4 is fixed in substance, though not to the letter, and does not block. Daniel decides.
- I found no new problem.

## Findings

| # | Finding (first note) | Now | Evidence |
|---|---|---|---|
| 1 | The hair read as an eye patch from the front three-quarter, and as goggles from behind and above | **FIXED** | One dark mass now covers the back half of the head, from the crown to the nape. It stops at 0.795 of her height, just above the necklace, and no skin band shows under it in the back view. The bun sits on it.<br>- `re_z_t05_x2.png` (front three-quarter, her right): a dark block over the whole rear half of the side of the head, from top to bottom. It reads as hair pulled back, not as a patch at eye level.<br>- `re_z_w21_x3.png` (walking, from above): the same.<br>- `re_walk_sheet.png`, third row (from behind and above): the back of the head is all hair. The goggles are gone.<br>- `re_z_w02_x3.png` (profile): the face is in front, the hair behind and the bun juts out; it reads as a bun.<br>- `re_z_t04_x2.png` (front three-quarter, her left): the raised arm covers that side. |
| 2 | Mirrored: the basket hand was her right and the jug at her left hip | **FIXED** | She faces +z, and the raised arm is now `shR` at +x, which is her left. The jug is at −x, her right hip.<br>- `re_still_sheet.png`, panels 1-2 (from the front): the raised arm is on the viewer's right and the jug on the viewer's left, as in the concept's front view.<br>- `re_still_sheet.png`, panel 3 (`s06_back`): the raised arm is on the viewer's left.<br>- The code comment and the commit now match the picture. |
| 3 | The raised hand went up through the basket's floor | **FIXED** | The basket is now 0.28 wide (x ±0.14). The upright arm (no tilt, x 0.148 to 0.233) clears it by about 0.008 of her height, so on screen the hand touches the basket's side. Its top, at 1.08, stands above the rim (1.04) beside the flowers, with no overlap.<br>- `re_z_w21_x3.png`, `re_still_sheet.png` panels 4-5 (`s08_above`, `s10_basket_close`): a hand steadying the basket from the side. |
| 4 | Eleven colours where five or six were approved | **NOT FIXED to the letter; acceptable** | The bead and the leaves, which did nothing on screen, are gone, and the pad now uses the dress colour. Nine colours remain: skin, dress, hair, coral, basket, fruit, fruit skin, flowers and jug.<br>- `re_z_s12_x5.png`: at game distance she reads as about six masses (white, skin, dark hair, warm top, tan basket, jug).<br>- Getting to six would mean merging the fruit with the flowers or dropping the jug colour. I do not recommend either. Daniel decides whether nine stands. |

## New problems

None found.
- **Hair against the pad and basket:** the top of the hair (0.965) is inside the pad and below the basket's floor (0.99). It shares no face with either, so nothing can flicker.
- **The left arm:** it hangs a little outward (−0.12) and still runs into the jug, as before (first note, Observation 5). On screen it reads as the forearm in front of the jug.
- **Walking:** the raised arm and the jug arm stay still, and the hem flares slightly at full stride. This is unchanged and acceptable (`re_walk_sheet.png`, first two rows).

## How this was reviewed

- **Code:** I read the diff from `e2b5f85` to `38a9a51` and recomputed the boxes of the hair, the basket, the raised arm and the jug.
- **Pictures:** I retook them with my probe from the first review (`logs/qa_maria/qa.mjs`) on the server at port 5030, at day 0.4. Raw pictures are in `logs/qa_maria/re/` and `logs/qa_maria/re_walk/`. Enlarged crops are `logs/qa_maria/re_z_*.png`, and the contact sheets are `re_still_sheet.png` and `re_walk_sheet.png`.
  - Standing: front, both front three-quarters, both sides, back, from above, the basket and jug close up, game middle distance and plaza distance.
  - Walking: side, front, from above and behind.
- I did not open the builder's pictures in `logs/maria/v6/`.
- I edited no file but this note, committed nothing, and stopped only the Chrome processes my probe started.
