# Studio QA: Vista 3D, the palette measured again, the rainy light, darkened corners and the sea's edge

*2026-12-17. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: four commits on top of `76d7aa5`, branch `vista-3d-sea-edge`, HEAD `6fa8c71`: `a6fee41` (palette measured again, street one cream with the plaza), `d4659ef` (rainy light), `bbac8bd` (darkened corners), `6fa8c71` (the sea's edge). Reviewed on servers of my own started from the worktree (offline brain): the real map on the 1600 layer, the real map started at 1586, and the other map (`--map standard`). The builder's account (`docs/shots/vista3d/2026-12-17/README.md`) was read as claims to test. Filed as returned; nothing here has been fixed.*

*Standing of this note: Daniel approved each of the four in session today. So this is advice for follow-up, not a gate. Approval of looks is Daniel's alone.*

**Verdict:** SHIP WITH FIXES. On the real map, which is the map the stream shows, all four changes are sound. The colours land on the concept picture. The dry light is untouched by the code change: I proved that against the old code, not against a picture. The corners fall only where a wall or a thing meets the ground. The sea's edge sits on water only, with no seam, in dry light, rainy light and at night. One thing is broken, and it is not on the real map: on any map whose land reaches the map's edge, the plain sea beyond the map turns the colour of foam all the way to the horizon. That is the whole sea on the other map, and the whole background of the contact sheet.

**First three follow-ups:** (1) the sea beyond the map where land touches the map's edge (finding 1); (2) the avenues, ground 15, which were left a darker tan when street and plaza became one cream (finding 2); (3) the sea under the rainy light, which stays a strong blue while everything else goes grey (finding 6), with the foam that never leaves the inside corners of the shore (finding 5).

## What was reviewed, and how

- Pictures through the same hidden Chrome call as `tools/qa/shots3d.py`, software rendering, 1920 by 1080, shadow map 4096, paused `shot=` pages. Views: all, plaza, close, harbour, street, back in the dry light; plaza, all, harbour, street, close, back in the rainy light; a squall (`rain=0.9`) on plaza, all and harbour; night (`day=0.95`) on plaza, all, harbour, close; night with rain; dusk at the harbour. Each switch alone and both together (`corners=0`, `sea=0`) on plaza, close, harbour and all. Contact sheet pages 1, 3, 4, 5, 6, 19, 25. The real map at 1586: all, plaza, harbour, back, street, rainy all. The other map: all, plaza, harbour.
- **The old code, run beside the new.** I exported commit `76d7aa5` into my scratch folder, put today's `studio/voxels.json` into it, and ran it as a second server. So "before" in the regression test is the old `main.js` with today's colours, at the same camera, not a picture from another day.
- Differences between two pictures: the share of pixels that differ by more than 6 levels in any channel, split into darker and lighter, and a map of where.
- Colours: 13 by 13 patches, median, picked by hand, kept where the spread was small; and classes of pixels by hue, saturation and brightness for the tile roofs and leaves. My own patches on `art_raw/vista3d/concept_v1_view.jpg`. Distance is the plain Lab distance (dE 1976): under about 3 is hard to see, over 10 is plain.
- Motion of the sea: six stills of an unpaused harbour page (`view=harbour&auto=0`) stopped at different moments, and a small model of the shader's foam test run over the real map's own tiles. Both are described in finding 5. I did not watch it move.
- The diff of `static/vista3d/main.js` was read line by line.
- `tools/voxel/voxel.py check` passes and the 7 view tests pass, run by me.
- All servers were mine (ports 5078 and 5079) and are stopped. All pictures show turn 0 or turn 1.
- How closely each picture was looked at: the dry and rainy plaza, whole city and harbour, the night harbour, whole city and close, the dry close and back, the rainy street, the squall at the harbour and whole city, the 1586 plaza, whole city and harbour, the other map's whole city and harbour, and sheet pages 3, 5 and 25 at full size; the rest at a third of their size, three to a strip, which shows a gross fault and not a fine one.

My pictures are in a scratch folder on the review machine (`logs/qa_2026-12-17/`, ignored by git), not committed; they are named below by short name only.

## Findings, in order of weight

**1. FAULT (new with the sea's edge). Where land reaches the map's edge, the sea beyond the map is foam to the horizon.**
- The other map, whole city (`std_all.png` against `std_all_off.png`): the sea all round the town is `#b3c1b0`, a pale grey-green. With `sea=0` it is `#296b80`. 73.4% of the picture is lighter. One strip of true blue runs from the harbour mouth out to the top left corner of the picture: it is the only stretch of the map's edge that is water.
- The other map, harbour (`std_harbour.png`, upper left, behind the wall): the sea is `#b4c3b1`.
- The contact sheet, every page I took (`sheet05.png` against `sheet05bothoff.png`): the sea round the sheet is `#96b5b4` where it was `#226583`. 67.7% of the picture is lighter. The pieces themselves are not touched.
- Cause, from the code (`seaed`): the plain sea beyond the map looks up the same small map of where the land lies. Outside the map that lookup repeats the map's edge. On the other map all four edges are land (80 of 80 tiles top and bottom, 48 of 48 left and right), so the lookup says "against the shore" everywhere, and the sea takes the shallows' colour and then the foam at its full strength.
- The real map is not affected: none of its edge tiles is land (I counted). The stream is safe as long as it runs on the real map.
- Not a matter of taste. It wants the plain sea beyond the map to read as deep water, or the map of the land to have a border of water.

**2. FAULT, the colour is Daniel's. The avenues were left out of "one cream".**
- Ground 15 is the wide avenues (2,748 tiles on the real map; three tiles wide, one crosses just above the Plaza Mayor and one runs down from it). It was moved by the plaza's ratio, not onto the plaza's colour.
- Rendered, dry light, plaza view (`dry_plaza.png`): plaza `#c9b68f`, ordinary street `#c9b690`, avenue `#b49e7b` to `#b9a380` (upper right beside the cabildo; top centre; left centre). Avenue against street: dE 6.9, and 6% darker.
- Before today the avenue was the lighter of the two in the data (`#d6b98d` against `#caad83`, dE 4.4). Now it is the darker (`#cebea5` against `#e0d5ba`, dE 8.1). So the widest streets are now the dimmest paving in town. In the concept one cream runs through all of it.
- The README says "the market (7) and ground 15 keep tones of their own, a little apart from the cream". It does not say that ground 15 is streets. **For Daniel:** avenues one cream with the rest, or a tone of their own.

**3. PASS. The dry light is unchanged by the code.** Old code against new code with `corners=0&sea=0&season=dry`, today's colours in both: plaza 0.24% of pixels differ, close 0.09%, whole city 0.09%, harbour 0.61%. The map of the difference shows only the top bar's text, people and name tags (the old page stood at turn 0, with no people yet). No ground, wall, roof, shadow, water or haze pixel differs. This also answers the builder's claim of 0.25%. I did not compare with `2026-12-16/38_shadows_after.jpg`: this test is stronger.

**4. PASS. The moved colours land on the concept under the dry light.** My patches, plaza view:

| surface | concept (mine) | ours | dE |
|---|---|---|---|
| plaza, lit (four patches) | `#c8b384`, `#c8b78d` | `#c6b28a` to `#cbb994` | 1.0 to 1.7 |
| street, lit (right of the square) | as the plaza | `#c9b690` | 1.4 |
| street against plaza, rendered | | `#c9b690`, `#c9b68f` | 0.5 |
| tile roof, lit (class, brighter half) | `#a7552b` | `#a04d25` | 3.1 |
| leaves (class, brighter half) | `#578339` | `#507b2f` | 3.3 |
| shadow on the plaza | `#69675b` (the earlier note's figure) | `#655e51` | 4.0 |
| bare plot | `#9c7848`, `#9a7a4a` | `#957956` | 6.2 |
| ochre wall in sun | `#ca9438` (the earlier note's figure) | `#a87a39` | 16.4 |

- The earlier note's finding 2 (fitted to the wrong light) is answered for the plaza and the tile. Its finding 3 (street far from the concept) is answered: 14.1 then, 1.4 now. Its finding 5 (plaza and sand one colour) is answered: rendered at the harbour, cream `#c9b690` against sand `#cdb579`, dE 11.9 (`dry_harbour.png`, top centre); the two read apart. Its finding 4 (the plot) and finding 9 (the shade, the light on walls) are not touched by today's work and stand. The ochre wall is where it was.
- **Does the square still read as a square (D2)?** PASS, with less margin. The ground no longer marks it. It reads by its size, the fountain, the tree, the stalls and the big buildings round it (`dry_plaza.png`, `dry_back.png`). From the whole city it is an open pale patch with stalls (`dry_all.png`, left of centre). This is what the ruling asked for.
- **Bare plots against the street.** Plot `#957956` on street `#c9b690`: dE 22.7 rendered (the data went from 14.5 apart to 26.6). The plots are now the strongest ground contrast in town: plain brown squares on cream (`dry_plaza.png`, left edge and lower left). OBSERVATION; the plot's colour already waits on Daniel.
- **Plaza against market.** In the data 8.2 apart. CANNOT TELL in a render: I did not find the market ground (76 tiles) in my pictures.

**5. OBSERVATION. The foam: what the stills and the model say about its motion.**
- Six stills of an unpaused harbour page (`m/t26000.png` to `m/t33500.png`): the foam line is different in each. It comes and goes along the sand shore tile by tile, in whole blocks, with no smooth edge. That is as described. The swell moves too: 2% to 11% of the picture differs between stills. I cannot give the real time between stills, so speed is not judged.
- **Foam that never leaves.** In the same six stills three of my four foam patches were foam every time: by the jetty (lower left), and two notches of the sand shore (upper centre). A model of the shader's own test over the real map says why: the blurred map reads higher in an inside corner than on a straight shore, and above the top of the foam's swing the foam is always on. By the model, water worth 495 tiles is foam always and water worth 1,369 tiles is foam some of the time; 91 whole tiles are foam always. So about a quarter of all the foam on the map never goes away, and it sits in the inside corners of the stepped shore and in narrow water.
- How it looks (`dry_harbour.png`, between the quay and the crane, and under the jetty at the lower left): a flat pale slab `#bec7b6`, a tile wide and three long, with hard square edges. In a still it reads as a sheet of ice or a pale floor more than as surf. At night the same slab catches the jetty lamp and shows as a pale hard-edged patch on dark water (`night_harbour.png`, lower centre).
- The README says the foam comes and goes "between the shore and 0.6 tiles out". On a straight shore, yes. In a corner it reaches about 1.1 to 1.6 tiles and stays.
- **For Daniel**, who watched it live: whether the standing foam in the corners is wanted.

**6. OBSERVATION. Under the rainy light the sea is the strongest colour in the picture.**
- Harbour, deep water: dry `#266578`, rainy `#16455e`. Darker, and more saturated (77% against 68%), while the ground beside it goes to `#897f5f` (31%). Whole city, near sea: dry `#2c6c80`, rainy `#26536b`.
- So in the rainy season and in a squall a grey town stands in a vivid blue sea under a grey sky (`rainy_all.png`, `rainy_harbour.png`, `squall_harbour.png`). The builder says so himself ("the sea keeps its dry blue"). It is the first thing I would expect a viewer to feel as wrong in the rainy season. **For Daniel.**

**7. PASS, with one thing for Daniel. The rainy light.**
- Plaza `#857e6c` to `#888375`, shadow `#6f6b5e`: 0.83 as bright as the ground beside it. The builder's figures (`#857f6e`, `#6e6a5d`, 0.83) are reproduced. Plot `#635443`, tile roof `#5e2d16`, ochre wall `#6f542b`.
- Nothing unreadable, muddy or garish in the plaza, street, close, harbour or back views, or in the squall (`rainy_plaza.png`, `rainy_street.png`, `rainy_back.png`, `squall_plaza.png`). The roofs are the strongest colour on land and do not glare. Rain streaks and splashes read.
- **The haze from afar** (`rainy_all.png`, `squall_all.png`). The town still reads: streets, blocks, wall, the two towns and the islands are all told apart. But it is washed: over the far half of the old town the spread of brightness falls from 97 levels in the dry light to 43, and the mean saturation from 21% to 10%. Over the near town, from 119 to 60. At 1586, where the far town is fields, 26 (`l86_rainy_all.png`). The haze lies evenly over the whole town at this distance; it does not hide one end more than the other. **For Daniel:** this is the look he approved; the figures are here so it can be pulled back if the stream's whole-city shots look flat.
- Night with rain: the town reads by its lamps (`nightrain_all.png`).
- The haze eases, it does not jump: `fogNear` and `fogFar` go through the same ease as the colours. A squall in the dry season brings the nearer haze with it, since a squall takes the rainy light. Read in the code, not watched.

**8. PASS. Darkened corners.**
- Where it falls. Plaza: 5.2% of the picture is darker by more than 6 levels (4.0% by more than 9), none lighter. Close: 6.0%. Harbour: 0.9%. Whole city: 1.0%. At 1586, plaza: 4.9%. The maps of the difference show only the feet of walls, and the ground round houses, stalls' counters, crates, sacks, the fountain's base, the lamp post and the tree's trunk (`d_corn_plaza.png`, `d_corn_harbour.png`, `d_corn_all.png`).
- Looked for and not found: dark blotches on open ground; any darkening of water (the harbour's water is untouched by the corners, also beside the quay and under the jetty); darkening on roofs or on the fort's top; dark squares under stalls (only the counter's foot); halos round things that do not touch the ground; a hard edge or a tile seam.
- The fort at the harbour, the castle, the ruins, the tower, the scaffold and the crane on the contact sheet (`sheet03.png`, `sheet05.png`, `sheet25.png`): each has a soft dark at its foot and nothing else. Night (`night_close.png`, `night_plaza.png`): the corners are there and quiet.
- The builder's "6.9% darker by more than 9 levels" I did not reproduce: I get 4.0% on the same view. "None of it lighter" I did reproduce. The difference does not change the judgment.
- From the code, not seen in a picture: a building that stands on raised ground (ground 13, the hill, 1,294 tiles) gets no dark on the ground beside it and only part of the dark on its wall, because both parts are tied to the height of flat ground. Small.

**9. PASS on the real map. The sea's edge.**
- Shallows: a paler, greener band `#397f8a` against deep `#266578`, fading out over about four tiles, round the towns, the small islands and along the wall (`dry_harbour.png`, `dry_all.png`). From afar it reads as a soft teal rim round the land.
- Foam: on water only. None on land, none on the sides of the quay or the ground's edge (`d_sea_harbour.png`: every lighter pixel is water).
- No seam where the map meets the plain sea beyond it, in dry, rainy or night (`dry_all.png`, `rainy_all.png`, `night_all.png`).
- Night: foam `#144076` on deep `#04204e`, dim and blue, not glowing (`night_harbour.png`); but see the slab by the lamp in finding 5. Dusk: fine (`dusk_harbour.png`).
- **The wooden bridge** (`dry_harbour.png`, upper right): the bridge is ground, so it counts as shore. Shallows and a foam line run along both its sides, as if it were a causeway of earth. The jetties are boxes over water and get shallows under them but no foam line. OBSERVATION, for Daniel.
- **From afar, a plaid** (`dry_all.png`, the far sea at the top left): the two trains of swell cross into a regular quilt of lighter and darker patches. Before, the far sea was flat (spread about the row's mean 0.4 levels); now it is 1.4, plus or minus 2 levels. It is faint, and it is regular, so it reads as a woven cloth more than as water. Not stripes, not a moiré in these stills. OBSERVATION, for Daniel; whether it shimmers in motion I cannot say.

**10. The code (`git diff 76d7aa5 6fa8c71 -- static/vista3d/main.js`).**
- FAULT: the lookup beyond the map's edge (finding 1).
- PASS: no leak on a redraw that I can find. The corner map and the sea map each dispose of the texture they replace. The list of corner materials keeps one entry a part. A redraw of the same map keeps the ground's mesh and material, and the new city material takes the old one's place before the strengths are set. The sea map is drawn again only when the ground is built anew, which is when the land can have changed.
- PASS: the fallbacks. A season with no `fog_near` or `fog_far` gets 260 and 900, the old fixed values. Missing `light.corners` or `weather.sea` fall back to the values in the data today.
- PASS: the 1586 layer. Same land, fewer buildings; corners and sea behave as on the 1600 layer (`l86_plaza.png`, `l86_harbour.png`, `l86_all.png`).
- OBSERVATION: the corner map is drawn again on every redraw of the city (1,540 by 1,800 dots and a blur on the real map). The builder says the time was not read. Still not read.
- OBSERVATION: the foam and the shallows both lean on the browser's canvas blur. Without it the corner map has a hard edge and the sea has no shallows. Chrome and OBS have it.

**11. The record.**

| claim in the README | result |
|---|---|
| plaza after `#c7b48c`, `#c8b58e`; street after `#c8b58e`, `#c6b28a` | reproduced (`#c6b28a` to `#cbb994`; `#c9b690`) |
| plaza before `#d0ae76`; street before `#b59363` | reproduced on `01_refit_before.jpg` (`#d0ad73`, `#b79565`) |
| plot `#957956` rendered | reproduced exactly |
| ochre wall `#a87a39` | reproduced exactly |
| shadow on the plaza `#645d50` | reproduced (`#655e51`) |
| tile roof within dE 0.6 to 1.1 of the concept | not the same method: by class I get dE 3.1. Both are small |
| plaza against sand, data, 4.7 to 13.1 | reproduced (13.1); and now a reading: 11.9 rendered |
| rainy plaza `#857f6e`, shadow `#6e6a5d`, 0.83 | reproduced |
| rainy placeholder: plaza `#7c7a69`, shade 0.70 | plaza reproduced on `08_rainy_before_plaza.jpg` (`#7c7966`); shade I get 0.74 |
| the dry light did not change (0.25%) | reproduced, and against the old code (finding 3) |
| corners: 6.9% darker by more than 9 levels, none lighter | not reproduced (4.0%); "none lighter" reproduced |
| corners and sea only where they should be | reproduced on the real map; not on the other map or the sheet (finding 1) |
| foam "between the shore and 0.6 tiles out" | true on a straight shore only (finding 5) |
| `voxel.py check` passes, 7 tests pass | reproduced |
| frame times | not checked; not asked |

Plain fixes to the record: say that ground 15 is the avenues (finding 2); say that the sea's edge was not looked at on the other map or the contact sheet, and what it does there (finding 1).

## The checklist (`studio/crew/qc.md`), where it carries over to the 3D view

- A (buildings), C (wall and harbour), D1, D3, E (people), F1, F3, G: not changed by this work. Nothing in my pictures breaks them. E4 and G are not judged here (fixed shots, no bubbles).
- B1 PASS on the real map: streets, plots, plaza, sand, fields and water are told apart; the avenue is a sixth tone (finding 2).
- B5 PASS on the real map: bay and open sea are one water with no seam. FAIL on the other map and the contact sheet (finding 1).
- B6 PASS: no missing piece, no straight seam or colour step in the ground or the water, in any light.
- D2 PASS (finding 4).
- F2 PASS on the real map. On the other map the pale sea reads as a flat placeholder (finding 1).
- 2D-only items (pixel size, outline weight, plank strips, sprite order): N/A.

## What was not checked

- Motion, watched. Finding 5 is from stills and a model. The speed of the foam and swell, the ease from the dry light to the rainy one, and any shimmer of the far sea are not reviewed.
- A real graphics chip. Every picture is a software render, with a 4096 shadow map where the live view has 8192.
- Frame time.
- The follow camera in the rainy haze.
- Ruins and scorched houses standing in the town. The 1586 layer at its first turn has none; I saw them on the contact sheet only.
- Contact sheet pages other than 1, 3, 4, 5, 6, 19 and 25.
- The market ground (7) in a render.
- Corners at night against the same view without them (I have the night with corners only).
- A browser without canvas blur.
- Housekeeping, said plainly: my scratch folder holds a copy of the repository at `76d7aa5` (for the old-code test), my pictures and the browser profiles. It is under `logs/`, which git ignores. I left it; nothing tracked was touched, and `git status` is clean but for this note.

## For Daniel to rule on

1. The avenues (ground 15): one cream with street and plaza, or a tone of their own (finding 2).
2. The sea under the rainy light: the dry blue as now, or a greyer sea for the rainy season (finding 6).
3. The standing foam in the inside corners of the shore and by the jetties (finding 5).
4. Shallows and a foam line along the wooden bridge (finding 9).
5. The faint plaid of the swell on the far sea (finding 9).
6. How far the rainy haze flattens the whole-city view (finding 7).
7. The bare plots, now plain brown on cream; their colour was already waiting on him (finding 4).
