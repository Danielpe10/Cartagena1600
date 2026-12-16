# Vista 3D, 2026-12-15: the record of one day's work

*What this folder is: the pictures and figures behind stage 1 of `docs/VISTA_3D_PLAN.md` as it went from 18 frames a
second to 60 in Daniel's browser. Kept so a later reader can see what was built, in what order, and what each change
did. All on the real map (`--map cartagena_real`), brain offline, Daniel's laptop: an integrated AMD Radeon Vega 8,
screen 1366 by 768.*

## The pictures, in the order of the day

| File | What it shows | How it was taken |
|---|---|---|
| `01_owner_browser_0822_turn6_18fps.jpg` | Stage 1 as Daniel saw it in the morning: **18 fps** in the top bar (he reported 17 to 27). The plaza's fountain is still drawn as a house | Daniel's own screenshot of his browser, cropped to the view |
| `02_morning_all.jpg`, `_plaza`, `_close`, `_harbour`, `_street` | The five fixed views the studio's QA first reviewed (`docs/reviews/2026-12-15_studio-qa_vista3d-stage1.md`) | `tools/qa/shots3d.py`, software rendering (the "0 fps" in the bar means nothing there) |
| `03_fountain_and_lanterns_plaza.jpg`, `_close` | After the fountain and the lanterns got their own shapes | The same tool |
| `04_shadow_every_frame_close.jpg`, `04_shadow_once_close.jpg` | The same moment and camera with the city's shadow drawn every frame, then once. The city's shadows are the same; the one person stands on a disc | The measuring harness, on the graphics chip |
| `05_disc_hard_then_soft_enlarged.jpg` | The Governor's feet, enlarged: left, the first disc (hard-edged, warm grey), which the QA's re-check faulted; right, the disc that fades at its edge in the shadows' colour | Crops of two screenshots, enlarged four times |
| `06_harbour_ground_as_boxes.jpg`, `06_harbour_ground_as_faces.jpg` | Before and after the ground became one mesh of visible faces. The QA's evening note found it changes slightly, for the better: a thin dark hairline at every tile edge is gone, and the whole-city view is a touch lighter. The two pictures also differ in the patch under people (hard, then soft) and in the turn | `tools/qa/shots3d.py` |
| `07_people_separate_then_instanced.jpg` | Three people at the quay: left, one mesh a box; right, all people one instanced mesh. No difference in these three. The QA's evening note found one elsewhere: a straw-hatted commoner's face is lighter after (plaza view, lower centre); the cause is not known | Crops of two screenshots |
| `08_evening_all.jpg`, `_plaza`, `_close`, `_harbour`, `_street` | The five fixed views at the end of the day, with every change in | `tools/qa/shots3d.py` |
| `09_owner_browser_1355_turn28_60fps.jpg` | The same view in Daniel's browser in the afternoon: **60 fps** in the top bar, at turn 28, with a spoken line showing | Daniel's own screenshot |

Stage 2 began the same evening (branch `vista-3d-stage2`):

| File | What it shows | How it was taken |
|---|---|---|
| `10_kit_first_cut_plaza.jpg`, `_all`, `_street` | The first cut of the building kit: wall colours by kind of house, framed doors, windows, balconies on brackets, lower wings, roof courses in two tones. Compare with `08_evening_*`. Colours are placeholders, not approved | `tools/qa/shots3d.py` |
| `11_kit_first_cut_houses_enlarged.jpg` | The houses at the top right of the plaza view, enlarged three times | A crop |
| `12_contact_sheet_01.jpg` to `_10.jpg` | The first contact sheet: every kind of building, prop and ship under its sprite id, an ordinary house three times. It shows plainly what is still a bare box (landmarks, walls, wells, crosses, carts, cannon) | `python tools/voxel/voxel.py sheet` |
| `13_owner_browser_sheet_scorched_look_sound.jpg`, `13_owner_browser_sheet_page.jpg` | The sheet in Daniel's browser. His one note: the scorched houses (`chamuscada_*`) look like three small sound houses | Daniel's own screenshots, the second cropped to the view |
| `14_contact_sheet_07_scorched_fixed.jpg` | The same page after: a scorched house has sooty walls, a charred roof with its upper courses fallen in, and the burnt inside showing. Compare with `12_contact_sheet_07.jpg` | `tools/qa/shots3d.py ... sheet7` |
| `15_contact_sheet_second_01.jpg` to `_10.jpg` | The second sheet, after the studio QA's note on the kit (`docs/reviews/2026-12-15_studio-qa_vista3d-kit.md`): the balcony as a box with posts and a rail, its doors to either side of the house door; a wing's roof stopping at the house wall; the pillory, wells, crosses, palisades, vats and open sheds with shapes of their own; buildings under construction unroofed. Compare page for page with `12_` | `python tools/voxel/voxel.py sheet` |
| `16_kit_second_cut_plaza.jpg`, `_close`, `_street` | The same fixes in the city | `tools/qa/shots3d.py` |
| `fps3d_quick_kit_second_cut.json` | Frame time with the second cut in | `tools/qa/fps3d.mjs ... quick` |
| `fps3d_quick_kit_first_cut.json` | Frame time with the kit in: the plaza stays where it was | `tools/qa/fps3d.mjs ... quick` |

## The figures

Frame time in milliseconds, from `tools/qa/fps3d.mjs` (a hidden Chrome on the graphics chip, frame cap off, paused,
1920 by 1080). A hidden browser with no cap is faster than a visible one, and the same row moved by up to a third
between runs, so read each column against its neighbours, not alone. Each column is one run.

| View | Morning code, shadow every frame | Shadow drawn once | Ground as faces | People instanced (evening) |
|---|---|---|---|---|
| Plaza | 37.8 | 23.6 | 13.7 | 13.0 |
| Whole city | 48.3 | 40.2 | 22.1 | 18.6 |
| Close | 38.1 | 26.2 | not measured | 12.0 |
| Street | 52.5 | 42.3 | not measured | 14.1 |
| Plaza, crowd of 300 | 42.2 | 25.3 | 13.2 | 14.2 |
| Plaza at 1366 by 768 | 28.5 | 18.0 | not measured | 9.7 |

| | Morning | Evening |
|---|---|---|
| Triangles drawn, plaza view | 4.47 million (the city twice: once for the shadow) | 0.52 million |
| Draw calls, plaza view | 927 | 5 |
| Draw calls, whole city in view | 1,795 | 5 |
| Slowest 5% of frames, plaza | 273 ms | 16 ms |
| Daniel's own browser | 17 to 27 fps | 60 fps |

The first two columns are from the run recorded in the plan's section 13. The last column is in
`fps3d_compare_evening.json`; `fps3d_causes_evening.json` is the one-cost-off-at-a-time run of the same evening.
The morning's own result files were overwritten by later runs and are not kept: those figures survive only in the plan.

## What changed, in order

1. The fountain and the lanterns got their own shapes (the fountain had been drawn as a house).
2. The city's shadow is drawn once, not every frame; each person stands on a dark patch.
3. The patch fades at its edge and takes the shadows' colour (the QA's re-check).
4. The ground is one mesh of the faces that can be seen, not a box a tile.
5. All the people are one instanced mesh.

## What this record does not show

- No picture or figure from the standard map, from Edge, or from another machine.
- The studio's QA reviewed the evening views afterwards: `docs/reviews/2026-12-15_studio-qa_vista3d-evening.md` (ship with fixes, as a preview only; all three changes can stay). It could not judge motion, so walking limbs under instancing are unchecked by QA.
- The open faults of stage 1 are still there in the evening views: see the plan's section 12.
