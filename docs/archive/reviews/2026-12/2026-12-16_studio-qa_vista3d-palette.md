# Studio QA: Vista 3D step 2.6, first cut of the concept picture's palette

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: commit `d1cb233` (branch `vista-3d-tiles`), which moved nine colours in `studio/voxels.json` toward the approved concept picture (`concept.palette_taken`). Reviewed on the server already running from the worktree, real map, 1600 layer, turn 87 to 89, through paused `shot=` pages only. The builder's account (`docs/shots/vista3d/2026-12-16/README.md`, "Step 2.6, first cut", and row 2.6 of `docs/view/VISTA_3D_PLAN.md`) was read as claims to test. Filed as returned; nothing here has been fixed.*

*Standing of this note: the coordinator told me during the review that Daniel has since approved the palette and step 2.4 in session (2026-12-16). So this is advice for follow-up, not a gate. Approval of colours is Daniel's alone.*

**Verdict:** SHIP WITH FIXES. Every one of the nine colours lands nearer the concept picture under the dry light it was fitted to; I measured that myself and the builder's roof and ground figures hold. Nothing became unreadable in the dry light, the rainy light, a squall, dusk or night. What is wrong: the builder's figure for the plot ground is not the plot (it is still much greyer than the picture); the street, which is most of the town, was fitted together with the plaza and is still far darker than the picture's; the plaza and the beach sand are now one colour from far away; and the dry light was changed in the worktree while I worked, which pushes the plaza and the leaves past the picture. The largest thing that still separates our view from the picture is not a colour in the list at all: it is the colour of our shade.

**First three follow-ups:** (1) fit the colours again once the new dry light is settled, the plaza and the leaves first (finding 2); (2) the street and the plot, each measured on its own (findings 3 and 4); (3) the cool green shade, which turns ochre walls olive (finding 9).

## What was reviewed, and how

- Pictures from `tools/qa/shots3d.py` (all, plaza, close, harbour, street, back; dry light) and from the same hidden Chrome called directly for the rainy light, a squall (`rain=0.9`), dusk (`day=0.85`), night (`day=0.95`) and night with rain. Software rendering, 1920x1080.
- Measured two ways, neither of them the builder's table. (a) Small flat patches picked by hand on a named surface (13 by 13 pixels, median, kept only where the spread was under about 5 levels). (b) Classes of pixels by hue, saturation and brightness over the whole picture, as the builder did, to check his figures. "Before" is the committed `34_palette_before.jpg` (same camera as my plaza picture); "after" is my own plaza picture. Distance is the plain Lab distance (dE 1976): under about 3 is hard to see, over 10 is plain.
- The concept is `logs/vista3d_shots/concept_stage0.jpg`, a JPEG made by an image model; its surfaces carry texture, so a concept figure is good to a few levels, not to one.
- **Which pictures are under which light.** The worktree's dry light and shadows were changed while I worked (`sun_power` 2.2 to 3.0, `sky_power` 1.1 to 0.82, sharper shadows; the two files were last saved at 21:00:13). Under the old light, which is the light the palette was fitted to: the six dry pictures (taken 20:23 to 20:25) and the nine pictures in other lights (written 20:54 to 21:00:04; all of them still show the old blurred shadows, which is my evidence that they loaded the old code; file times alone do not prove it for the four written at 21:00). Under the new light: three dry pictures (plaza, close, all) and the contact sheet pages, all marked as such below. Every figure in findings 1 and 3 to 9 is from the old light unless it says otherwise.
- I did not advance the server. The first whole-city picture shows turn 87 and the rest turn 89; that was not my doing.

My pictures are in a scratch folder on the review machine, not committed; they are named below by short name only.

## Findings, in order of weight

**1. PASS. Each moved colour is nearer the concept under the old dry light.** Concept, ours before, ours after, and the distance to the concept before and after:

| surface (how measured) | concept | before | after | dE before | dE after |
|---|---|---|---|---|---|
| tile roof, lit (class, brighter half) | `#a9572c` | `#8f4223` | `#a04d22` | 10.3 | 3.9 |
| plaza and street together (class, brighter half) | `#c5b184` | `#b4aa87` | `#c4b083` | 7.5 | 0.4 |
| plaza alone (patch) | `#c8b48c` | `#b2a680` | `#c2ad7a` | 6.7 | 6.6 |
| street alone (patch) | `#c8b48c` | `#96886b` | `#a48e66` | 17.7 | 14.1 |
| plot (patch) | `#987a4c` | `#7a694b` | `#8c785b` | 13.2 | 11.0 |
| leaves, top face (patch) | `#528739` | `#407d36` | `#558b3a` | 5.8 | 2.0 |
| leaves (class, brighter half) | `#588339` | `#3a6d2f` | `#4a7a32` | 10.8 | 4.3 |
| ochre wall, face toward the eye (patch) | `#ca9438` | `#a69054` | `#a58540` | 23.2 | 17.1 |
| rose wall, face toward the eye (patch) | `#c1805d` | `#a37e6e` | `#9f725a` | 18.0 | 13.4 |

The builder's roof and ground rows are reproduced to within two levels a channel. The leaves, which he did not measure after, are right on the top face and still about 10% dark over the whole crown. The ochre and rose walls, moved by eye, went the right way in hue and saturation (ochre saturation 49% to 61%, concept 72%; rose 32% to 43%, concept 51%) and did not move in brightness (ochre 65% to 64%, concept 79%): what is left there is light on the wall, not paint (finding 9). The market ground (7) and ground 15 I could not find a clean patch of and did not measure.

All the old values are gone from the data: 18 values were changed for the nine colours (the ochre stands in seven places, the tile also caps the church), and a search of `static/`, `studio/`, `c1600/` and `tools/` finds the old ones only in the record itself.

**2. FAULT, plain fix (measure again). The colours were fitted to a light that has since been changed.** Under the new dry light the flat faces overshoot the picture and the walls come nearer:

| surface (patch) | concept | old light | new light | dE old | dE new |
|---|---|---|---|---|---|
| plaza | `#c8b48c` | `#c2ad7a` | `#d7ba7e` | 6.6 | 11.5 |
| leaves, top face | `#528739` | `#558b3a` | `#5e953d` | 2.0 | 6.8 |
| tile roof | `#9c4b23` | `#95471f` | `#a54d20` | 2.2 | 4.9 |
| plot | `#987a4c` | `#8c785b` | `#9b825f` | 11.0 | 7.6 |
| ochre wall | `#ca9438` | `#a58540` | `#b58e42` | 17.1 | 11.3 |
| rose wall | `#c1805d` | `#9f725a` | `#af795d` | 13.4 | 7.5 |

The plaza is now brighter than the picture's (84% against 78%) and a good deal yellower (saturation 41% against 29%); `newlight_plaza.png`. The method is sound but its result belongs to one light: `concept.palette_taken.how` should name the light it was fitted under, and the fit should be run again when the light is settled. Not a matter of taste; a re-measurement.

**3. FAULT. The street was fitted with the plaza, and the street alone is still far from the picture.** The builder's "plaza and street, lit" is one class of pale ground; in the plaza view the plaza tile is most of it, so the match (dE 0.4) is the plaza's. Taken alone the street (ground 1 and 14, which is most of the town's ground) renders `#a48e66` against the picture's `#c8b48c`: 64% bright against 78%, dE 14.1. In the picture one cream runs through streets and square alike (it is 29% of the picture); in ours the cream is the plaza's only. **For Daniel:** one tone for street and plaza as the picture has it, or two as now. Two helps the square read as a square (checklist D2), so this is a choice, not a slip.

**4. FAULT, plain fix to the record; the colour is Daniel's. The plot figure in the README is not the plot.** The README gives the plot as `#8b703e` before and `#9c7740` after against `#a08152`. Patches on bare plot ground give `#7a694b` before and `#8c785b` after (these agree with the data's colour times the light on flat ground, to two levels). The concept's plot, three patches: `#987a4c`. So the plot did get lighter, but it is grey where the picture is brown: saturation 35% against 50%, and it did not rise (38% before). The hue sort most likely took in wood and shaded ochre. By the builder's own ratio method the data colour that would land on the picture under the old light is about `#b28e5e` (now `#a48c70`).

**5. FAULT (new with this change). The plaza and the beach sand are one colour from far away.** The sand (ground 8, `#e6d6a2`) was not moved and the plaza was moved onto it: in the data the two were dE 10.3 apart and are 4.7 apart now. In the whole-city view the plaza renders `#c6ba97` and the sand rim `#c4be98`, dE 3.0. Where the open square east of the Plaza Mayor meets the shore the two run together with no edge (`v3d_all.png`, centre left; the committed `24_step24_qa_all_1600.jpg` shows the plaza greyer than the sand before). Checklist B1. The street against the sand is still clear (dE 11.5). **For Daniel:** which of the two gives way.

**6. OBSERVATION. Things that were not moved and now sit differently beside things that were.** By the data, with what I could see of each:
- The landmarks' own paving against the plaza: the civic paving (`#d1c4a0`) was dE 1.9 from the old plaza and is 9.5 from the new; the cathedral's (`#c9bfa6`) went from 6.0 to 15.2. CANNOT TELL how it shows: I did not find those aprons in my pictures.
- The walls are a narrower family: the moved ochre is nearer the second ochre (`#d9a35f`, dE 15.1 to 12.2) and the cathedral's plaster (`#d9a85c`, 12.6 to 8.2); the moved rose is nearer the second ochre (27.7 to 21.3) and the churches' pink (7.4 to 5.7). In the plaza picture the cathedral and the ochre house beside it read as one wall colour. Houses are still told apart; the street has a little less variety than it had.
- The trees against the gardens: the leaves are dE 3.2 from field ground 16 (10.5 before) and 8.4 from ground 9 (15.7 before). From high up a tree in a garden shows as its trunk and shadow (`v3d_all.png`, the island of gardens). I have no picture from the same camera before the change, so I cannot say how much was lost.
- Went the right way: the red stall awning is further from the tile roofs (dE 10.3 to 19.0), and the landmarks' roofs moved with the houses' (cabildo roof `#7c381d` to `#8b421c`), so no landmark has an old roof beside new ones.
- The other house colours in the kit (`#ead9b0`, `#e6d3b8`, `#dcc7a0`, `#d9a35f`, the yellow of the row houses `#ead98a`) were neither moved nor named as kept.

**7. PASS. Readability on the brighter plaza.** People: the named heads (dark coats, black hats) stand out more than before; the Governor's coat is `#131f40` on `#c2ad7a`. The nameless townsfolk's shirt (`#c9b48f`) is now further from the plaza (dE 7.7 to 11.4) and as near the street as it was (6.2 to 5.0): on a street they are read by trousers, hair and the dark patch under the feet, as before. The palest skin is nearer the plaza than it was (11.6 to 6.5); at this size a face is two pixels. Stalls, crates and sacks all read (`v3d_plaza.png`, `v3d_street.png`, `v3d_back.png`); the pale sack pile at the foot of the square is the faintest thing on it, as it was. Roofs against plot ground: `#95471f` on `#8c785b`, no confusion. Roof tones: one tile colour for every roof before and after; houses are told apart by their walls and the roof's shading, unchanged. Ochre walls against the ground: equal in brightness to the street (`#a58540`, `#a48e66`) and apart in saturation (61% against 37%); they read, with less margin than a white wall.

**8. PASS. Rainy light, squall, dusk and night.** Nothing garish, muddy or unreadable. Rainy: plaza `#887a59`, street `#73644a`, plot `#615442` keep three steps; the roofs (`#673014`, saturation 81%) are the strongest colour in the picture and do not glare (`rainy_plaza.png`, `rainy_all.png`). Squall: streaks and splashes read on the plaza (`squall_plaza.png`, `squall_close.png`). Dusk: `dusk_plaza.png`. Night: plaza `#373f4d`, roofs `#281510`, the stalls and people still read and the lamps carry the picture (`night_plaza.png`, `night_close.png`, `night_rain_plaza.png`, `night_all.png`). In the whole-city view the town reads apart from fields and sea in all three lights. These are the lights as they were before the change of 21:00.

**9. What most separates our view from the concept and was not moved: the shade.** This is the light, which the picture is approved for, not the paint.
- **Shadow on the plaza.** Concept `#69675b` on `#c8b48c`: a warm grey (hue 51), 0.56 as bright as the lit ground. Ours, old light: `#566355` on `#c2ab76`: a green grey (hue 115), 0.54 as bright. Same depth, wrong colour. Ours, new light: `#4b564a`, 0.44 as bright: now deeper than the picture's and still green.
- **Walls in shade** (`v3d_back.png`, the town from behind): a white wall is `#4f5a53` (the concept's shaded white is `#7d7669`, a warm grey twice as bright); an ochre wall is `#54532d`, olive, hue 58 (the concept's shaded ochre is `#5d4019`, brown, hue 34); a blue wall is `#38586d` (concept `#545257`). The blue-grey ambient light (`#8fa6b8`) is what turns ochre green.
- **Walls in light.** The concept's white wall in sun is `#c8b181`, a warm cream as bright as its plaza. Ours facing the eye in the plaza view is `#91948a` (cabildo, customs house): grey, 58% bright, no warmth. The brightest white we show anywhere is `#cac7b2` (saturation 11% against the picture's 35%) on 0.13% of the picture. The concept's blue wall in sun is `#8b988b`, nearly grey; ours is `#5b7884`, bluer and darker. So the picture's sun is warmer than ours and strikes the fronts; ours lights roofs and ground and leaves most fronts to the ambient.
- **Thatch.** Concept, lit: `#b59244` to `#bb9848`. Ours could not be measured: no thatched roof stands in the plaza view, and our stalls have cloth awnings where the picture has thatch. By the data colour and the light on a roof slope ours would be about `#957734`, a fifth darker; that is an estimate, not a reading.
- **Sea** (the picture is not approved for it): concept `#3a7d94`, ours `#28708e`.

**10. PASS, in part. Contact sheet, pages 1 to 20 of 31, under the new light.** The builder had not rendered it again; I rendered pages 1 to 20 (`sheet_01.png` to `sheet_20.png`) and stopped there for time, so pages 21 to 31 are not seen. All of these are after the change of light, so they show the pieces' colours together, not the palette as it was fitted. No piece is lost against the ground and none clashes with the new roofs:
- The scorched houses (`chamuscada_bodega`, `chamuscada_casa_baja`, pages 19 and 20) are plainly dark beside the tiled houses on the same page; by the data their walls and charred roof are as far from the new plot ground as from the old or further (dE 10.3 to 21.8, against 10.9 to 16.3).
- The ruins and rubble (pages 3 and 4) read; the two low ochre ruins (`ruina_casa_baja`, `ruina_bodega`) are the weakest against the tan ground and still read.
- The works (pages 1 and 2), the defences (5 and 6), the cathedral in its states (7 to 13), churches, convents and hospitals (14 and 15), the governor's house, cabildo, customs house and palaces (16 to 18) all carry the new tile and sit together. The wall's stone is further from the street than it was (dE 2.5 before, 7.8 now), which helps the wall.
- The same pages show finding 9 at its plainest: the cathedral's ochre front in shade is `#4d492b`, an olive khaki, beside its sunlit ochre side (`sheet_11.png`, `sheet_12.png`).

**11. Record, plain fixes.** `concept.palette_taken.status` and row 2.6 of the plan still say "not approved" and "not through QA"; if Daniel has approved the palette, both want his words and the date. The README's table wants the plot row corrected (finding 4), the street split from the plaza (finding 3) and the leaves' "after" filled in (`#4a7a32` over the crown, `#558b3a` on top, old light).

## Answers to the questions asked

1. **Nearer the concept in the dry light?** Yes, all nine (finding 1), under the light they were fitted to; not all under the new light (finding 2).
2. **Anything broken?** One new fault (plaza against sand, finding 5); nothing unreadable (finding 7); landmarks do not sit oddly, their roofs moved with the rest (finding 6). Scorched houses and ruins: on the contact sheet only (finding 10).
3. **Rainy, squall, night?** Clean (finding 8).
4. **Whole city?** The town reads apart from fields, sand and sea in dry, rainy and night; the one loss is the plaza against the beach (finding 5).
5. **What else separates us from the concept?** The colour of the shade and the light on walls (finding 9), then the street and the plot (findings 3 and 4).

## What was not checked

- The 1586 layer in the city (ruins, scorched and neglected houses among standing ones): the server was on the 1600 layer and was not to be restarted.
- The market ground (7), ground 15, and thatch, in a render.
- The rainy light at the harbour and in the street, and cloud shadows: those three pictures did not come out and were not taken again.
- Rainy light, dusk and night under the new dry light and the sharper shadows.
- Motion: every picture is a paused shot.
- A real graphics chip: all pictures are software-rendered.
- No picture from before the change with the whole-city camera of today, so findings 5 and 6 lean on the data and on an older picture from another camera.
- Housekeeping, said plainly: by my mistake `tools/qa/shots3d.py` was started once with `--help`, which it does not know, and it wrote two pictures and its browser profiles into a new folder named `--help` at the root of the worktree. I stopped it and, being told to delete nothing, left the folder. It is untracked and must not be committed.

## For Daniel to rule on

1. Street and plaza: one cream as in the picture, or two tones as now (finding 3).
2. The plot ground: as brown as the picture's (about `#b28e5e` in the data under the old light) or the greyer one it has (finding 4).
3. Plaza against beach sand: which gives way (finding 5).
4. The shade: a warm grey as in the picture, or the green-blue grey we have; and whether the sun should warm and strike the house fronts as the picture's does (finding 9). The shadow work now in hand makes shadows deeper than the picture's (0.44 against 0.56).
5. Ochre and rose: taken further, or left until the light on walls is settled (findings 1 and 2). White and blue walls were kept; under the picture's light they are much warmer than ours (finding 9).
6. The leaves against the gardens' ground (finding 6).
7. Thatch and the stalls' awnings, cloth or thatch: the picture has thatch, and it is approved for buildings, light and ground only (finding 9).
