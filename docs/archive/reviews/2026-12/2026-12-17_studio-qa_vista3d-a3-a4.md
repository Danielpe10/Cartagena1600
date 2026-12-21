# Studio QA: Vista 3D, smoke and crews (plan A3, with the 1586 layer's burnt, ruined and unfinished houses) and crowds that follow the city (plan A4)

*2026-12-17. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: `9c6944e` (A3: smoke and crews; the 1586 layer's burnt, ruined and unfinished houses) and `ab00ca4` (A4: crowds that follow the city), reviewed as they stand at `a6b1c83` (the tip of `vista-3d-sound`). How: the two diffs read line by line; the builder's pictures 38 to 51 opened; my own server (offline brain) on the real map at 1586 and then at 1600; paused and live pages on the real graphics chip; a small live probe that samples the page's crowd count every half second; a few figures worked out from the map the server sent. The builder's account (`docs/shots/vista3d/2026-12-17/README.md`, sections "Smoke and crews", "Burnt, ruined and unfinished houses on the 1586 layer", "Crowds that follow the city") was read as claims to test. Filed as returned; nothing here has been fixed.*

*Standing of this note: Daniel approved both steps in session today, so this is advice for follow-up, not a gate. Approval of looks is Daniel's alone.*

**Verdict:** SHIP WITH FIXES. The smoke, the smouldering and the crews follow the server and the rules: plumes come only from standing roofs, the ruins smoulder for four turns and stop, and the crews work by day only and stop in a squall. The crowd follows its three figures. Two things are broken. (1) **The embers are never drawn.** The line that places them is inside a comment, so the glow under the ash that the README describes does not exist, by day or by night. (2) **At the stream's pace (12 seconds a turn) the night does not empty a busy market.** The crowd heads home at dusk, but most of the doors are 100 tiles or more away, so the market crowd is still walking about the plaza when morning sends it back to the stalls. The paused night pictures look right only because the page holds the night for many seconds.

**First three follow-ups:** (1) the embers (finding 1); (2) where the crowd lives and how it goes in at night (finding 2); (3) the record: three of the builder's A3 pictures show code from before the commit (finding 3).

## What was reviewed, and how

- The diffs of `static/vista3d/main.js`, `studio/voxels.json`, `c1600/server/spectate.py` (the new `/api/spectate/stages`) and `tests/test_ashes_view.py` for both commits, read line by line. `tests/test_ashes_view.py` passes, 19 tests, run by me.
- A server of my own (offline brain, port 5082) on the real map started at 1586. I stepped it to turn 2 myself and read the state: three houses on the smoke list (a bakery, a brick kiln, a tile kiln), five busy works, contentment 0.48, market pull 0.215. Then paused pages (`auto=0`) at turn 2: the ruins at the builder's probe spot (`at=84,270,30`), the cathedral, a busy works (`at=68,277,14`), the bakery's plume, each by day, at night (`day=0.95`) and in a squall (`rain=0.9`) where it mattered, and with `smoke=0` for comparison. Crowd pictures on the plaza with the figures forced (`pull=1,0,1` busy, `pull=0,0,1` quiet, `pull=0.5,0,0` gloomy, `pull=1,0,0`, the server's own, night), and at the harbour (`pull=0.5,0,1` against `pull=0.5,1,1`).
- **Live, on the 1586 layer** (`live1`, `speed=10`, 60 seconds, turns 2 to 8): the crowd count every half second and a picture every 2.5 seconds at the plaza, whose top left holds the burnt cathedral. This checks that the smouldering fades and stops, and it shows the night live.
- Then the same server restarted on the 1600 layer. I stepped it to turn 2 (six houses on the smoke list, among them a mint and a smithy with dark smoke) and took the bakery, the forge, the forge at night and the forge with `smoke=0`, and the "street" camera in glad, gloomy and night. **Live, on the 1600 layer** (`live2`, `speed=12` (the stream's pace), `pull=1,0,1`, 62 seconds, turns 2 to 7): the crowd count, and a picture every three seconds.
- Figures from the map: which burnt and ruined houses smoulder, by the page's own rule and hash (`smoulder.mjs`); which roof each plume goes to, by the page's own rule (`chimneyFor` redone in a few lines); how far each walkable tile is from the market stalls by walking (`nests.mjs`, a search over the page's own walk grid).
- No page errors in any run.
- All my pictures are in a scratch folder on the review machine (`logs/qa_2026-12-17_a3a4/`, ignored by git), not committed; they are named below by short name. The servers were mine and are stopped.

## Findings, in order of weight

**1. FAULT (A3). The embers are never drawn.**
- `static/vista3d/main.js`, `updateFx`, the line that places an ember: `vP.set(...); vS.set(...);   // lying on what it burns emberMesh.setMatrixAt(e++, m4.compose(vP, q0, vS));` (line 2119 at `a6b1c83`). The call that sets the ember and counts it is part of the comment. So `e` never leaves 0, and `emberMesh.count` is always 0. The fault came in with `9c6944e` and is still there at `a6b1c83`.
- Seen: at turn 2 by night at the cathedral (`cath_night`) the ash rises from the nave, and there is no orange anywhere. The same in the live night pictures at turns 3 and 4 (`live1`, upper right of the cathedral). By day (`cath`) there is none either.
- The builder's own pictures show it too. In `47` and the left half of `48` an orange ember shows on the ruin at the right edge. Those pictures were taken before the embers were "seated". In the right half of `48` and in `49` there is none. The README explains `49` ("those inside the nave are hidden by the walls from this side"). It is not that: no ember is drawn anywhere. The README's "with an ember under the ash" and the voxels.json numbers `ember`, `ember_size`, `ember_far` describe something the page does not draw.

**2. FAULT (A4). At the stream's pace the night does not empty a busy market.**
- Live, 1600 layer, `speed=12&pull=1,0,1` (`live2`). In the frames 11 seconds into turns 4 and 5, at night (`f010`, `f014`; the strip `_grid_night`), the plaza still has about as many figures round the stalls as at midday (`f008`, `f012`). The page's own count at night is 34 to 37 of 60 out. Its rule wants 18 (a quarter of everyone, the town glad). At midday it is 60.
- Live, 1586 layer, the server's own figures (`live1`, content 0.48): 16 to 18 out at night, where the rule wants 12. By day 35 to 39. Fewer at night, so the counts move the right way, but not as far as the rule says.
- **Why.** A crowd member's door (`a.nest`) is the walkable tile she was put on, picked at random from the whole map: Getsemaní, the field roads, the islands. On the 1600 layer, 59% of walkable tiles are 100 tiles or more from the stalls by walking, 28% are 200 or more, and 8% cannot reach them at all. On the 1586 layer, 70% are 100 or more. She walks 1.1 tiles a second. The light starts to fail at 0.66 of the turn, so the walk home starts then. Dusk and night together are about 4 seconds of a 12-second turn: 4 or 5 tiles of walking. The ones drawn to the stalls by day are still crossing the plaza when the morning comes, and the morning sends them back. A person counts as in only when she reaches her door.
- **Why the pictures look right.** The paused night pictures (`50`, lower right; my `crowd/night`) open the page by day, then hold `day=0.95` for 8 to 12 seconds, so the crowd has time to walk off the plaza. Live, the night never lasts that long. Even paused, my night street picture had 21 of 60 still out after 35 seconds, where the rule wants 18: three never arrive.
- The README's live figures ("5 to 9 at the stalls by day, none at night") are read from `dataset.crowd`. That counts those drawn to the stalls (`a.spot`), not those standing there.
- The isometric page, whose rule this follows (`docs/view/FX_PLAN.md`, stage 2), says "Going in is a few steps to the nearest door and a fade". This page walks each person to her own door, which may be anywhere on the map.

**3. FAULT in the record (A3). Three of the builder's pictures show code from before the commit.**
- `41_smoke_1586_cathedral_turn4.jpg` and `42_crews_1586_turn4.jpg` show the 1586 town standing whole: the cathedral roofed, smoke rising off whole roofs, crews' dust round a whole house (`42`, centre right). The README says so in one line ("found here, are mended in the next section"). But these two are the only A3 pictures said to show the 1586 layer at turn 4.
- `45_stages_works_and_crews.jpg` shows the pillar ruins that Daniel rejected ("just like stacks"): clumps of tall separate posts, across the whole picture. The README says "The pillar ruin Daniel saw is not kept as a picture". `45` is that picture. Nor does `45` show any crews: I found no dust or flash in it.
- So the record has no picture of the committed A3 on the 1586 layer at turn 2 to 4 except `43`, `44`, `48` (right) and `49`. My `ruins`, `cath`, `cath_night`, `works`, `works_night`, `works_squall`, `bakery` and the `live1` frames stand in for them.

**4. OBSERVATION. At night the smoke looks lit from inside.**
- The puffs are drawn unlit and darkened by night alone, with no night tint (`fxMesh.material.color.setScalar(1 - 0.6 * NIGHT)`). In `40_smoke_night.jpg` the pale plume reads `#747577` to `#7a7b7f` over ground at `#202430`. After the lit windows it is the brightest thing in the street, a grey with none of the night's blue. The ash at the cathedral at night (`cath_night`) is `#3f403b` to `#4a4645` over ground at `#232635`: quieter, but grey on blue too.

**5. OBSERVATION. The dark smoke hardly shows.**
- 1600 layer, turn 2: the mint and the smithy, strengths 0.87 and 0.82, nearly full (`forge`, upper centre and right edge, against `forge_off`). Each is a thin, see-through grey thread; 0.9% of the picture changes when smoke is switched off. At night they are nearly gone (`forge_night`). The builder's `39_smoke_dark_chimney.jpg`: the plume is a few faint blocks at the top centre, easy to miss. On a stream frame only the pale plumes will be seen.

**6. OBSERVATION. The ruins at the builder's probe spot do not smoulder.**
- By the page's rule only 45% of the small burnt or ruined houses smoulder (picked by a hash), plus the two great ones. Of the seven ruins within reach of `at=84,270`, one smoulders (a house at 80,282, at the edge). My `ruins` and `ruins_night` at turn 2 show no ash there at all. This is the spot of the builder's close-ups (`47`, `48`). It is also the spot of the "ruins" rows of the frame-time run (`fps3d_smoke_run1.json`), so those rows timed almost no smouldering. On the whole layer 68 places smoulder at turn 2. The cathedral and the streets north of the plaza show it well (`cath`, `41`).

**7. OBSERVATION (A5 below). Some burnt houses have a roof of flat black.**
- `cath`, upper left (my `_burnt_crop`): two burnt houses whose roof is a slab of near-black, `#040000` to `#190800` on the side in sun, with no tone in it. It reads as a hole or a missing piece more than as charred tiles. The others of the same stage have a dark brown roof and read as scorched (same crop, centre). Also in `44` (right half, upper left) and `45` (upper left). The scorched house is an older piece of the kit, but since A3 the 1586 layer shows about 70 of them.

**8. OBSERVATION. A plume may rise from a building that has nothing to do with the fire.**
- By the rule (a building of the trade within reach, or else the nearest roofed one), on the 1586 layer at turn 2 the bakery's plume rises from a thatched hut eight tiles from its home (`bakery`, centre). The houses round its home are works, and those may not smoke. On the 1600 layer at turn 2 (worked out, not all looked at) the bakery's smoke goes to a botica, and the mint's to a shop (`casa_tienda`). No building of their trade stands within reach. The brick and tile kilns out in the fields make no smoke at all; the README says so.

**9. OBSERVATION. The crowd comes out and goes in on open ground.**
- "Her door" is a random walkable tile: a street, a field road, a beach. At dawn a person appears on it, and at night she vanishes on it, at once (`updatePeople` scales her to nothing). The README says that people vanish rather than go through a door. It does not say that the door is open ground.

**10. OBSERVATION. The wharf's pull is weak in the harbour view.**
- `wharf0` against `wharf1` (`pull=0.5,0,1` against `pull=0.5,1,1`): the page's count at the piers goes from 2 to 12, but in the harbour camera I count only three or four more figures on the quay. The rest are at other piers or sheds out of the picture. The builder's `51` shows about the same.

**11. OBSERVATION. Dust on the near sides only.**
- The crews' dust is put on the house's +x and +z sides, "the two sides the eye sees". The eye can be turned by dragging, and then the dust is on the far side. Read in the code, not seen.

**12. OBSERVATION, not these commits. A wall piece on foundations stands at full height.**
- 1586 layer, turn 8 (`cimientos`, centre): the one wall piece whose stage is `cimientos` (a `muralla_alta`) stands whole, with its merlons, in the middle of the cask trench, while the top bar says "muralla 0/24 lienzos". The isometric page draws it at 22% of its height. The README says the wall's own stages were not looked at.

## What held

- **Crews.** Dust and hammer flashes at the busy works by day (`works`, centre left, at the foot of the white works; another at the top right). None at night (`works_night`) and none in a squall (`works_squall`; the pale squares there are rain splashes). Only the five works the server listed are busy; I checked each against a works on the map.
- **No smoke from a works or a ruin's roof.** A plume goes only to a standing building (`chimneyFor` skips every stage but neglect), and the ash only to burnt or ruined houses. At turn 2 the bakery's home stands among works, and its plume went past them to the nearest standing roof.
- **The smouldering dies down and stops.** Live (`live1`): ash at the cathedral at turns 2 to 4, thinner each turn. A few last puffs 3 seconds into turn 5. None from turn 6. The cathedral, a great building, smokes from several places (`cath`).
- **The crowd follows its figures.** On the plaza, paused (`crowd/_grid_plaza`): busy, 24 drawn to the stalls, and the stalls are crowded; quiet, none, and the plaza is empty but for the Governor; gloomy, 29 of 60 out against 60. Live with the market full (`live2`), the stalls stay crowded every midday. The page's counts for the server's own figures (38 of 60 by day at content 0.48) match the rule as I worked it out from each person's rank.
- **Nobody on water or roofs.** The crowd's ground is the page's walk grid, which leaves out water and every building's plot. In none of my pictures does anyone stand on water, a roof or a wall. The wharf crowd stands on the quay.
- The new route `/api/spectate/stages` is read-only, and the page builds as before without it. The 1586 layer's burnt, ruined and unfinished houses now show (`43`, `44`, `cath`, `ruins`), at their own plots and heights.

## The checklist (`studio/crew/qc.md`)

Judged on the pictures named above, 1586 and 1600 layers, turns 2 to 8.

```
A1 PASS
A2 PASS
A3 PASS
A4 PASS
A5 FAIL  cath (my picture), upper left: two burnt houses with a roof of flat near-black (#040000 to #190800 in sun), out of the family's palette; also 44 right half and 45, upper left. Finding 7.
A6 PASS
B1 PASS
B2 PASS
B3 PASS
B4 PASS  (the 1586 layer has no wall yet; the 1600 wall not looked at closely)
B5 PASS
B6 PASS
C1 CANNOT TELL  not looked at for these commits; cimientos shows a wall piece standing full height on foundations (finding 12)
C2 PASS
C3 PASS
D1 PASS
D2 PASS  on a busy turn the crowd round the stalls does not block the view in (crowd/busy)
D3 PASS
E1 PASS
E2 PASS
E3 CANNOT TELL
E4 PASS
F1 PASS
F2 PASS  (the black roofs are under A5)
F3 PASS
G1 PASS
G2 PASS
G3 PASS
G4 PASS
G5 N/A  (offline brain; not judged)
```

## Each step's "done when" (`docs/view/VISTA_PLAN.md` §7)

**A3, smoke and crews.**
- Seen on the 1586 layer from turn 2: **PASS** for the smoke, the smouldering and the crews (`cath`, `works`, `bakery`, `live1`). **FAIL** for the embers, which are never drawn (finding 1).
- None from a building being rebuilt: **PASS** (code and `bakery`).
- None at night for the crews: **PASS** (`works_night`; also none in a squall, `works_squall`).

**A4, crowds that follow the city.**
- Market fuller on a busy turn: **PASS** (`crowd/busy` against `crowd/quiet`; `live2` at midday).
- Thinner streets when gloomy: **PASS** by the count (29 of 60 out against 60) and on the plaza (`crowd/gloomy`). In the town's streets themselves, **CANNOT TELL**: the crowd of 60 is spread over the whole map, and the streets in my pictures hold too few people either way to judge.
- Visibly fewer at night: **PASS** in paused pictures held at night. **FAIL** live at the stream's pace on a busy turn: the market crowd is still on the plaza at night (finding 2).
- Nobody on water or roofs: **PASS**.

## Observations a stream viewer would notice

- Each turn is a day, so at 12 seconds a turn about twenty people walk off at dusk and pop out again at dawn, every 12 seconds. On a busy turn they walk off and turn back on the same plaza (finding 2).
- The hidden browser ran 12 to 32 frames a second at the plaza in my live runs, against the builder's 40 to 47. The machine was shared with other runs, so I do not judge frame time here.

**VERDICT: SHIP WITH FIXES.** Fix: the embers (finding 1), and the crowd's night at the stream's pace (finding 2). Correct the record (finding 3). Findings 4 to 12 are for Daniel's eye or later.
