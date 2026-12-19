# Vista 3D, 2026-12-17: the palette measured again under the approved dry light

*What this folder is: the pictures and figures behind one change to the 3D view's colours (`docs/VISTA_3D_PLAN.md`,
row 2.6). Daniel, 2026-12-17, after a live run: "shadows approved, go to the palette re-measurement". The reason
for measuring again is studio QA's finding 2 (`docs/reviews/2026-12-16_studio-qa_vista3d-palette.md`): the palette
was fitted under the dry light as it was before the shadow work, and the light has since changed (sun 2.2 to 2.9,
sky 1.1 to 0.88, a warm `sky_light`).*

**Standing:** the four colours under "What was moved" were **approved by Daniel, 2026-12-17, in session** ("colours approved"). The street was moved after that on his ruling ("street one cream with the plaza"); he approved the street the same day ("street approved"). Not through studio QA.

| File | What it shows | How it was taken |
|---|---|---|
| `01_refit_before.jpg` | The plaza under the approved dry light, colours as merged in pull request #98 | `python tools/qa/shots3d.py http://127.0.0.1:5077 <dir> plaza` (software render, `season=dry`, shadow map 4096), real map, 1600 layer, offline brain, turn 0 |
| `02_refit_after.jpg` | The same view with the four colours below moved | the same, turn 1 |
| `03_refit_before_city.jpg`, `04_refit_after_city.jpg` | The whole city, before and after | the same, view `all` |

## What was measured

One run of each picture. "Concept" is studio QA's patch figure for the approved concept picture; I took my own
patches on `art_raw/vista3d/concept_v1_view.jpg` and got the same to within a few levels (plaza `#c8b384` and
`#c7b791`, leaf tops `#538937`, lit tile `#9c4924` and `#a44e24`). "Ours" is the median of a lit region or of a
13 by 13 patch on the plaza picture. Distance is the plain Lab distance (dE 1976): under about 3 is hard to see,
over 10 is plain.

| surface | concept | ours before | dE | ours after | dE |
|---|---|---|---|---|---|
| plaza, lit (region by the fountain) | `#c8b48c` | `#d0ae76` | 11.0 | `#c7b48c` | 0.4 |
| plaza, lit (region at the foot of the square) | `#c8b48c` | `#d0b079` | 9.9 | `#c8b58e` | 0.8 |
| tile roof, lit (patch, cabildo) | `#9c4b23` | `#a54a1e` | 5.8 | `#9b4a23` | 0.6 |
| tile roof, lit (patch, house at left) | `#9c4b23` | `#a44a1e` | 5.4 | `#994a22` | 1.1 |
| shadow on the plaza under the tree | `#69675b` | `#695a42` | 10.7 | `#645d50` | 4.4 |
| leaves, top face of the tree | `#528739` | `#598835` | 3.3 | not moved | |
| street (two patches) | `#c8b48c` | `#b08f60`, `#b59363` | 15.1, 14.2 | moved later, see below | |
| ochre wall in sun (cathedral's side) | `#ca9438` | `#a87a39` | 16.4 | not moved | |

So QA's finding 2 holds for the plaza (too yellow: saturation 44% against the concept's 30%) and, less, for the
tile. It does not hold for the leaves under the light as committed (QA measured them while the sun stood at 3.0;
it is 2.9): they are within dE 3.3 and were left.

## What was moved

In `studio/voxels.json`, recorded in `concept.palette_refit`. Each colour was multiplied by the ratio between the
concept's figure and ours, taken in linear light; the market and ground 15 take the plaza's ratio, as no clean
patch of either was found.

| colour | was | is |
|---|---|---|
| `roofs.tile`, and the church cap of the same colour | `#c9612f` | `#be6236` |
| ground 6 (plaza) | `#e9cf9f` | `#e0d5ba` |
| ground 7 (market) | `#dfbe88` | `#d6c3a0` |
| ground 15 | `#d6b98d` | `#cebea5` |

## What follows from it

- **Plaza against beach sand (QA's finding 5).** In the data the two were dE 4.7 apart and are 13.1 apart now: the
  plaza is a paler, greyer cream and the sand keeps its yellow. I did not find a clean sand patch in the city
  picture, so this is from the data, not a reading.
- **Plaza against street.** The street was not moved in this step, so it now reads warmer and darker beside the plaza than it
  did (rendered dE 12.1 before, 15.3 after). Whether street and plaza are one cream or two tones is Daniel's to
  rule on (QA's ruling 1); this change leans it further toward two.
- **The shade** on the plaza is nearer the concept's warm grey, because the ground under it is less yellow.

## The street, one cream with the plaza (Daniel's ruling, 2026-12-17)

Studio QA's ruling 1. Ground 1 and 14 (street) take the plaza's own colour, `#caad83` to `#e0d5ba`, so the two
render alike. `05_street_after.jpg` (plaza view; before is `02_refit_after.jpg`), `06_street_after_city.jpg`
(before is `04_refit_after_city.jpg`), `07_street_before_street.jpg` and `07_street_after_street.jpg` (view
`street`). Same tool, turn 0, one run.

| surface (patch, plaza view) | concept | before | dE | after | dE |
|---|---|---|---|---|---|
| street, right of the square | `#c8b48c` | `#b59363` | 14.2 | `#c8b58e` | 0.8 |
| street, lower left | `#c8b48c` | `#b08f60` | 15.1 | `#c6b28a` | 1.2 |

What to know:
- The square no longer reads apart from the streets by its ground: only its size and what stands on it mark it
  (QA's checklist D2 was the reason for two tones). This is what the ruling asks for and what the concept shows.
- The brown squares beside the cream are bare plots (ground 2, `#957956` rendered); they stand out more than they
  did. The plot's own colour still waits on Daniel (QA's ruling 2).
- The market (7) and ground 15 keep tones of their own, a little apart from the cream.

## The rainy light (Daniel, 2026-12-17: "go to the rainy light")

**Standing: approved by Daniel, 2026-12-17, in session** ("rainy light approved"), from these pictures. There is no concept picture for the rainy season, so nothing
here is measured against one. Not through studio QA. Branch `vista-3d-rainy-light`.

What was wrong with the placeholder (`08_rainy_before_plaza.jpg`, `10_rainy_before_city.jpg`): the light the sky
throws down took the sky's own blue-grey, which turned the cream ground olive (plaza `#7c7a69`); shadows were
as plain as on a dull dry day (shade 0.70 as bright as the ground beside it); and the whole city from afar looked
much like the dry season's, under a blue sky and on a bright sea.

What the proposal is, all in `light.seasons.rainy` of `studio/voxels.json`:

| | was | is |
|---|---|---|
| `sky`, `fog` | `#8b979d`, `#a9b3b7` | `#7f8b93`, `#9ea8ad` |
| `sun`, `sun_power` | `#d6d3ca`, 1.05 | `#dcd8d0`, 0.7 |
| `sky_light` (new here), `sky_power` | the sky's colour, 1.55 | `#c6c9cf`, 1.2 |
| `ambient` | `#76838a` | `#8b8a86` |
| `fog_near`, `fog_far` (new) | 260, 900 (fixed in the code) | 190, 800 |

- **An overcast sky**: a weak sun and a neutral grey light from above. The plaza is `#857f6e`, a warm grey, and a
  shadow is faint (`#6e6a5d`, 0.83 as bright as the ground beside it). One patch each, one run.
- **A nearer haze**: the town from afar stands in a grey veil (`11_rainy_after_city.jpg`). This needed code: a
  season may now give `fog_near` and `fog_far` (`static/vista3d/main.js`, `setSeason` and `easeLight`); the dry
  light gives neither and keeps 260 and 900. A first try at 150 and 680 washed the town out and was pulled back.
- `12_rainy_after_squall.jpg` (`rain=0.9`), `13_rainy_after_street.jpg`, `14_rainy_after_night.jpg` (`day=0.95`).
- **The dry light did not change**: the dry plaza taken after the code change differs from `05_street_after.jpg`
  in 0.25% of its pixels (by more than 6 levels), which is people who moved between turn 0 and turn 1.

Taken with the same browser call as `tools/qa/shots3d.py` and `season=rainy` added (that tool always asks for
the dry light). Real map, 1600 layer, offline brain, turn 1, software render, shadow map 4096.

Not done for the rainy light: the sea keeps its dry blue up close (its colour is not a matter of the season in
the data); wet ground is not shown; shadows keep their sharp edge, only fainter; the haze was not looked at from
the follow camera, in motion, or on a real graphics chip; the ease from dry to rainy was not watched.

## Darkened corners (Daniel, 2026-12-17: "go to the darkened corners")

**Standing: approved by Daniel, 2026-12-17, in session** ("corners approved"), at the strengths below. Not through studio QA. Branch `vista-3d-corners`.

The approved concept has a soft dark where a wall meets the ground; ours had none, so buildings and stalls looked
laid on the ground. Two parts, both in the page's own shading and neither a pass over the finished picture:

- **The ground beside a wall.** A small map of where things stand (every still box that stands on the ground and
  is at least a block high, and tree trunks), drawn once when the city is built, at 4 dots a tile, and blurred.
  The ground looks it up and is darker by its grey edge.
- **The foot of a wall.** An upright face is darker toward the ground and back to its own colour at
  `wall_height`.

The strengths and sizes are `light.corners` in `studio/voxels.json`: ground 0.3, reach 0.6 tiles, wall 0.25,
wall height 0.6 tiles. `?corners=0` shows the view without them. Code: `cornered` and `buildCornerMap` in
`static/vista3d/main.js`.

| File | What it shows |
|---|---|
| `15_corners_before_after_plaza_left.jpg`, `16_corners_before_after_plaza_right.jpg` | The two halves of the plaza view, without (left) and with (right) |
| `17_corners_before_after_close.jpg` | The left half of the close view, without and with |
| `18_corners_before_after_street.jpg` | The middle of the street view, without and with (turn 0 and turn 1) |
| `19_corners_city.jpg`, `20_corners_rainy.jpg`, `21_corners_night.jpg` | With corners: the whole city, the rainy light, the night |
| `fps3d_corners_run1.json`, `fps3d_corners_run2.json` | Frame time with and without, two runs |

Taken as the pictures above (software render, dry light unless named, real map, 1600 layer, offline brain).
Checked on the plaza view: 6.9% of the picture is darker by more than 9 levels and none of it is lighter; a map
of the difference shows only wall feet and the ground round what stands on it.

**What it costs**, `node tools/qa/fps3d.mjs http://127.0.0.1:5077 corners`, hidden browser on this machine's
integrated chip (AMD Radeon 610M), frame cap off, 1920 by 1080, two runs, mean frame time in ms:

| view | run 1 with | run 1 without | run 2 with | run 2 without |
|---|---|---|---|---|
| plaza | 14.3 | 12.9 | 15.6 | 13.7 |
| close | 11.3 | 10.0 | 14.0 | 12.3 |
| whole city | 35.4 | 34.4 | 35.6 | 32.3 |
| plaza again | 16.2 | 15.7 | 16.4 | 14.8 |

With corners was the slower of every pair, by 0.5 to 3.3 ms; at the plaza by about a tenth. These figures move
by a third between runs on this machine (the handoff's first trap), so the size of the cost is rough; that there
is one is not in doubt. The frame tool has a new set, `corners`, for this.

Not done for the corners: people and ships take no part (people have their patch under the feet); a tree's trunk
darkens the ground but not its own foot; corners where two walls meet each other, or under eaves and balconies,
are not darkened, only where a wall meets the ground; the map is not blurred in a browser without canvas filters
(Chrome and OBS have them); the map is drawn again on every redraw of the city and that time was not read; not
looked at in motion or on a real graphics chip beyond the frame readings.

## The sea's edge (Daniel, 2026-12-17: "go to the sea's edge")

**Standing: approved by Daniel, 2026-12-17, in session** ("sea's edge approved"), after he was given live links to watch it move. The concept picture is not approved for the sea, so nothing here
is measured against it. Not through studio QA. Branch `vista-3d-sea-edge`.

The water was one blue up to the land (`22_sea_before_harbour.jpg`, `24_sea_before_city.jpg`). Three things are
added, all in the water's own shading, from one small blurred map of where the land lies (drawn when the ground
is built, 2 dots a tile):

- **Shallows.** Near the shore the water takes a paler, greener blue (`shallow`, `#4fa3b5`), tile by tile, fading
  to the sea's own colour about four tiles out.
- **Foam.** Right against the shore a pale line, block by block, comes and goes between the shore and 0.6 tiles
  out, as a wave that runs along the shore (one about every seven seconds).
- **A swell.** Two trains of slow bands, lighter and darker by up to 4.5 parts in a hundred, travel over all the
  water, the plain sea beyond the map too.

Settings: `weather.sea` in `studio/voxels.json`. `?sea=0` shows the water without them. Code: `seaed` and
`buildSeaMap` in `static/vista3d/main.js`. A fixed shot holds the sea's time still, so pictures compare.

`23_sea_after_harbour.jpg`, `25_sea_after_city.jpg`, `26_sea_after_rainy.jpg`, `27_sea_after_night.jpg` (harbour
view). Same tool and settings as the pictures above. A first cut is not kept: its foam came out cream (it was
tinted twice), stood in separate squares (each tile kept its own time), and the swell ruled the whole sea in
stripes from afar; the foam's colour and rhythm were corrected and the swell made weaker, longer and of two trains.

**What it costs**, `node tools/qa/fps3d.mjs http://127.0.0.1:5077 sea`, same machine and settings as the corners'
readings, two runs, mean frame time in ms (`fps3d_sea_run1.json`, `fps3d_sea_run2.json`):

| view | run 1 with | run 1 without | run 2 with | run 2 without |
|---|---|---|---|---|
| harbour | 11.8 | 10.8 | 12.8 | 11.2 |
| whole city | 32.6 | 33.2 | 36.8 | 31.4 |
| plaza | 14.0 | 14.7 | 13.7 | 14.3 |
| harbour again | 12.4 | 10.1 | 11.4 | 11.5 |

At the harbour, where water fills the picture, with was slower in three pairs of four, by 1 to 2 ms. At the plaza
there is no cost to be seen. The whole city gave one pair each way, so nothing can be said from it.

Not done for the sea: the builder did not see it move (every picture here is one still moment); Daniel watched
it live before approving. The foam and swell do not follow the wind or the squalls. Ships
leave no wake. The shallows show under the jetties as well. The rainy season's sea is the same blue as the dry
one's, only under the rainy light. Without canvas filters in the browser there are no shallows (Chrome and OBS
have them).

## Studio QA's note on the day, and the one fix made for it

`docs/reviews/2026-12-17_studio-qa_vista3d-light-corners-sea.md`: ship with fixes; advice for follow-up, as Daniel
had approved each change. Filed as returned.

- **Fixed (its fault 1).** Where land reaches the map's edge, the plain sea beyond the map turned to foam: on the
  other map (`--map standard`) and on the contact sheet, not on the real map. The water now takes no shallows and
  no foam beyond the map (`seaed` in `static/vista3d/main.js`). Checked, one run each: on the standard map's whole
  view the sea with and without the sea's edge now differs only by the swell and the harbour's shallows (6.0% of
  the picture lighter by more than 9 levels, where QA found 73.4%); on sheet page 5, 8.5% where QA found 67.7%; on
  the real map the harbour and whole-city pictures differ from the ones approved in 0.02% and 0.17% of their pixels.
- **Not acted on, Daniel's to rule on:** the avenues (ground 15) were left a darker tone than the one cream of
  street and plaza; the sea stays a strong blue under the rainy light; foam never leaves the inside corners of
  the shore; the wooden bridge gets shallows and foam like a shore; the swell shows as a faint regular pattern on
  open sea from afar; the rainy haze halves the far town's contrast.
- QA did not reproduce the corners' "6.9% darker" above (it read 4.0%); the two readings are from different
  pictures and neither was taken twice.

## Streets as dirt roads (Daniel, 2026-12-17: "streets should be more like dirt roads")

**Standing: approved by Daniel, 2026-12-17, in session** ("dirt streets approved"), after he was given live links. Not through studio QA. Branch `vista-3d-dirt-streets`.

This overrules "street one cream with the plaza" of the same morning, and departs from the concept picture, whose
streets are the plaza's cream, on Daniel's word. Street, gate and avenue (ground 1, 14 and 15) are one
packed-earth tone, `#c2a074`; the plaza keeps the cream. It answers studio QA's fault 2 as well: the avenues are
no longer a tone of their own. The colour was chosen by eye, not measured against a picture: lighter and warmer
than a block's bare plot, darker and more saturated than the plaza. Recorded in `concept.dirt_streets`.

`28_dirt_before_after_plaza_left.jpg`, `29_dirt_before_after_plaza_right.jpg`, `30_dirt_before_after_city.jpg`
(each: before on the left, after on the right), `31_dirt_street.jpg`, `32_dirt_rainy.jpg`. Same tool and settings
as above, one run.

Rendered in the plaza view (13 by 13 patches): street `#a88455` and `#ad8858`, plaza `#c7b48c`, bare plot
`#957956`. Street against plaza: dE 19.4, plain; the square reads as a square by its ground again. Street
against plot: dE 8.9, which can be seen but is not strong; the two are both earth now, and the plot's own colour
still waits on Daniel.

Not done: the ground is the same flat tiles as before, only another colour (no ruts, stones or uneven edge); the
country road (ground 17, `#a8916b`) was not moved and is a little darker than the town's streets; the market
(7) keeps its own tone; the standard map and the contact sheet were not looked at with it.

## The screen (plan A1, `docs/VISTA_PLAN.md`)

Approved by Daniel, 2026-12-17. The 3D page now carries what the isometric page told the viewer: the top bar (year, week
or turn, the wall, population, contentment, the royal treasury, the alcabala, ships at sea, houses bankrupt, and
whether the game is live, paused or out of reach), the side panel (the city's voices as cards: who, mood, what
they say, their plan, whether their order was taken; and the week's deals), the price and news ticker along the
bottom, the gold bar that fills as the turn passes, and money numbers that rise over a house when it reaches the
market. The layout, type and colours are the isometric page's, not new ones. `?panel=0` leaves the picture alone
for OBS; the contact sheet has no screen either. The picture is now drawn in its own box (1560 by 996 of 1920 by
1080), so every view is framed a little narrower than before.

`33_screen_plaza.jpg` (fixed view, Daniel's running game, turn 146), `34_screen_off_plaza.jpg` (the same with
`panel=0`), `35_screen_harbour.jpg`: software renders, paused. `36_screen_live_turn41.jpg` and
`37_screen_live_money.jpg`: a hidden browser on the real graphics chip, a test server playing a turn every three
seconds, 41 turns.

Checked in that live run: turns arrive and every figure moves with them; 4 to 6 cards, never one cut off; 6
deals; 17 to 22 ticker items; up to 13 money numbers at once at that speed; no page errors. With the server
stopping a turn, the bar says "sin conexión con el servidor". The contact sheet and the follow view were looked
at after the change.

Two faults were found and mended on the way: money numbers threw an error on every arrival (found by the live
run, not by the still pictures), and the contact sheet came up blank.

Not done: no frame-time figures were taken for it; the old isometric page was not put beside it picture for
picture; money numbers can sit under a speech bubble; a long deal is cut with "…" before its price, as on the
isometric page; the ticker repeats the simulation's own news lines, and some of those carry a raw good id
(`cut_timber`), which is the server's text, not the page's; nothing was tried at 1366 by 768, where the top bar
may not fit; the help line still lies over the picture. Not through studio QA.

## Smoke and crews (plan A3, `docs/VISTA_PLAN.md`)

Committed at Daniel's word, 2026-12-17 ("much better commit and continue", said of the burnt ruins; the puffs'
look was not ruled on by itself). The rules are the isometric page's (`docs/FX_PLAN.md`, stage 2); the look is new, since
this view is made of blocks: a puff is a block that grows as it rises and shrinks away at the end.

- Smoke from the houses the server lists each turn as having made something over a fire, pale or dark as the
  server says: from the top of a building of that trade if one stands near the house, else of the nearest
  roofed building; never from a ruin, a shell or a works.
- On the 1586 layer the burnt town smoulders for its first four turns, less each turn, with an ember under the
  ash; a great building from several places.
- At a works the server lists as busy: dust at its foot on the two sides the eye sees, and now and then a
  hammer's blow, a flash and a few pale chips. By day only, and not in a squall.
- `?smoke=0` turns all of it off. `?at=column,row,distance` is new too: it puts the eye on any spot of the map,
  which is how these pictures were taken. Numbers and colours: `weather.smoke` in `studio/voxels.json`.

`38_smoke_before_after_chimneys.jpg` (Daniel's running game, turn 146, the bakery's pale plume and a dark one;
before on the left), `39_smoke_dark_chimney.jpg`, `40_smoke_night.jpg`. Software renders, paused;
the plumes are grown for sixteen seconds and then held.

`41_smoke_1586_cathedral_turn4.jpg` and `42_crews_1586_turn4.jpg` come from a test server started with `--start 1586`, at turn 4. They were taken **before the next section's work**, so the burnt town stands whole in them:
- the cathedral is roofed;
- smoke rises from sound roofs;
- the crews' dust is round a whole house.

They show the rules, not the 1586 town as committed (studio QA, `docs/reviews/2026-12-17_studio-qa_vista3d-a3-a4.md`, finding 3; corrected 2026-12-17). For the committed A3 on the 1586 layer, see:
- `78_burnt_roofs_before_after_1586.jpg`, right half: turn 1, ash and embers at the cathedral, and the bakery's plume;
- `80_a3_1586_turn4_smoulder_crews_live.jpg`: turn 4, live. The ruins smoulder with an ember each, and dust rises at the foot of a busy works (right).

Measured in `41`: ash over a roof reads `#7c6f68` to `#7e7671`, a mid grey. Frame time, `fps3d_smoke_run1.json`
(`node tools/qa/fps3d.mjs <server> smoke`, AMD Radeon 610M, one run): with and without smoke, plaza 10.0 and
9.8 ms, then 10.3 and 11.2; among the ruins 9.9 and 10.6; whole city 24.6 and 23.9. No cost that one run can
tell from the noise. A live run of 15 turns at a works, a turn every four seconds: no page errors.

Not done, and known:
- The houses drawn whole on the 1586 layer, found here, are mended in the next section.
- Crews at night and in a squall were checked in the code only: no works was busy when the night picture was
  taken.
- A kiln out in the fields with no roof near still makes no smoke, as on the isometric page.
- One frame-time run, not two. Nothing seen in motion by me beyond the error count; the pictures are stills.
- The numbers reach a running server only when it is started again; the page's own defaults are the same.
- Not through studio QA.

## Burnt, ruined and unfinished houses on the 1586 layer

Approved by Daniel, 2026-12-17 ("much better", after the ruins were rebuilt and burnt and the embers seated).
Daniel, 2026-12-17: "we need to fix this and show ruined and building houses on 3d".
Until now this view built a ruin, a works or a burnt house only where the sprite's own name said so; the 1586
layer says it another way (an ordinary house with a state: burnt, in ruins, going up), so the whole burnt town
stood sound. Now a building in one of those states is built as the burnt house, the ruin or the works of its own
family, on its own plot and at its own height. The families are the art pipeline's own tables
(`tools/art/ashes.py`), the ones the isometric page's pictures come from, read through a new read-only route,
`/api/spectate/stages`; nothing was added to the kit. A neglected house stays a whole house, as on the
isometric page. `?stages=0` builds every house whole again. A server already running must be started again to
have the route; without it the page builds as before.

`43_stages_before_after_houses.jpg`, `44_stages_before_after_cathedral.jpg` (before on the left; a test server
started with `--start 1586`, turn 3; the cathedral shot open, a church going up behind it, ash and embers),
`45_stages_works_and_crews.jpg` (despite its name, it shows the first ruin, the clumps of separate posts Daniel rejected below, and no crews; the flat black roof at its upper left is the fault mended in `78`), `46_stages_whole_town.jpg`. Software renders, paused.

**The ruin itself was rebuilt the same day.** Daniel, on the first live look: "houses under construction look
okey but ruins look way too weird just like stacks". A ruin's wall was pieces half a tile wide, each of a height
of its own, so it read as a clump of pillars. Now the wall is one broken line: its top rises and falls a block
at a time, higher at the corners, up to nearly the full height at one back corner and down from it in a slope;
one breach with its heap, the door, soot along the top, window holes where the wall is still high enough. A
patch of roof on the high corner and a fallen rafter were tried and taken out: they read as a hat on a post.
`43` and `44` show the new ruin; `47_ruin_first_try_and_now_close.jpg` has the roof-patch try on the left and
what stands now on the right. The pillar ruin Daniel saw is `45`. This is every ruin's shape,
so the ruin sprites of the contact sheet changed with it; one page of the sheet was opened and built, the rest
were not looked at.

**Then burnt, and the embers seated.** Daniel on the second look: "look too clean to be ruins", and "cathedral
has embers floating". The ruin's walls now go part of the way to soot (`props.ruin.burn` in
`studio/voxels.json`): grimed all over, stained in patches, smoked on the upper part, charred along the broken
top; the fire's mark runs up the wall over each window hole, and charred timbers lie on the floor.
`48_ruin_clean_and_burnt_close.jpg`: clean on the left, burnt on the right. The embers floated because a great
building's ash was set at fixed places over its plot, in the air where the roof is gone; each is now seated on
whatever block stands under it, or on the ground (`49_cathedral_embers_seated.jpg`). In that picture no ember
shows: those inside the nave are hidden by the walls from this side, which was not looked at from another.

Checked: a new test (`tests/test_ashes_view.py`) holds the route to the art tables and proves the kit can build
every family the route names; that file, the kit's and the structure's pass, 26 tests. A live run of 15 turns
among the ruins, a turn every four seconds: no page errors.

Not done: no frame-time figures (a ruin is fewer blocks than a house, a works more); a ruin or works still does
not take after its own building beyond its family, height and plot; the wall's own stages were not looked at;
where people may walk was not changed, so nobody walks into a ruin. Not through studio QA.

## Crowds that follow the city (plan A4, `docs/VISTA_PLAN.md`)

Approved by Daniel, 2026-12-17 ("approve commit"). The nameless crowd now follows the three figures the server sends each turn (market,
wharf, contentment), by the isometric page's rules (`docs/FX_PLAN.md`, stage 2). A share is out of doors: all by
day, fewer at dusk and a quarter at night, fewer again when the town is unhappy; the rest walk to their own door
and go in, and come out of it again. Of those out, some are drawn to the stalls when trade is high and some to
the piers when fleets come home, and mill there; the rest stroll near home rather than drifting across town.
Rain still sends people in by its own rule. Crowd ground is only walkable tiles round the stalls, piers, sheds,
cranes and ships at a pier, so nobody stands on water or a roof. The heads of house are not part of it: they
keep their errands, so the plaza at night still has a few named figures walking home. Numbers:
`weather.crowd` in `studio/voxels.json`. `?pull=market,wharf,content` forces the three figures, for pictures;
the page reports its counts in `document.body.dataset.crowd`.

`50_crowd_busy_quiet_gloomy_night.jpg`: the plaza on Daniel's running game with the figures forced, top left
market full, top right market quiet, bottom left the town gloomy, bottom right night.
`51_crowd_wharf_no_fleet_and_fleet_home.jpg`: the harbour with no fleet home, then with the wharf's pull full.
Software renders, paused.

Live, on a test server started with `--start 1586` (contentment 0.50, market pull 0.50), a turn every six
seconds, read from the page: 37 to 40 of 60 out by day, 16 to 18 at night; 5 to 9 at the stalls by day, none
at night; 2 at the piers, 10 on the turn a fleet came home. No page errors. The hidden browser ran 40 to 47
frames a second at the plaza, once 28 at a turn change.

Not done: no frame-time run against the old crowd (there is no switch back to it); the crowd is 60 here against
90 on the isometric page; people go in by vanishing at their door, not by a door opening; the night count was
read, the picture taken, but the heads of house walking at night were left as they are. Not through studio QA.

## The notables (plan A2, `docs/VISTA_PLAN.md`)

Approved by Daniel 2026-12-17 ("notables approved"). The four named people of the view (Doña Dhyna Luna with her pupils Isabelita and
Juanita, María Mulata, Maese Andrés and Gaspar the stonemasons) now live in the 3D page, from the map's own data
(`MAP.notables`, as on the isometric page): each keeps her day, stop after stop with a dwell at each, round and
round; the pupils keep close in town and wait at the school when she goes home; standing still, a notable now and
then says a line of the stop she is at, else one of her own. **A line takes notice of the hour:** one begins only
by day and only if at least half of it fits before dusk, and it is down by dusk. The isometric page had María
Mulata's "el sol aprieta" heard at night. Their colours are their stand-in's (vecino, artesano), as the isometric
page does when a sprite is missing: their own look waits on the people's art (B1). The follow camera goes to a
notable when she speaks, and never to a pupil when nobody does. `?notables=0`: without them.

`52_notables_stonemasons_live.jpg` and `53_notables_dhyna_luna_school_live.jpg`: a hidden browser on the real
graphics chip, a test server on the real map, a turn every twelve seconds.

Checked live, read from the page every 0.2 s: near the stonemasons and María Mulata, five minutes, 8 lines,
María Mulata's "el sol aprieta" among them at 0.15 of the day, and no notable line up in any of 403 night
samples; at the school, Doña Dhyna Luna arrived from her farm after about two and a half minutes, the pupils came
to her side, and she said a school line at 0.12 of the day. No page errors. A first five-minute run had a line
still up at the very edge of nightfall twice; the rule was tightened and run again.

Not done: at a turn every twelve seconds the day is short, so lines come mostly in the morning; nobody is kept
off the tile a notable stands on (the isometric page holds it); a notable's round does not follow the turn's day
(she keeps her own clock, as on the isometric page); not seen at another speed. Not through studio QA.

## The boats (plan A5, `docs/VISTA_PLAN.md`)

Approved by Daniel 2026-12-17 ("approved", on the second cut of the models). The isometric page's boats, ported to the 3D page and drawn in blocks (FX plan stage 2):
- **The bay's small boats:** two canoes, a fishing boat and a rowing boat. Each crosses the bay near the town from
  one patch of open water to another and waits between. At dusk and in a squall each goes back to a mooring of its
  own off the docks and lies there till morning or the rain's end, a lantern lit at its stern by night.
- **A ship when fleets come home:** on such a turn (the server's `crowd.fleets_home`, as on the isometric page) a
  galleon for a big fleet, a patache for a small one, sails in from beyond the map's south edge (Bocachica's side),
  bow first. She berths off the docks, or at a second berth further out in the bay if the first is taken; a
  minute later she sails out the way she came. At most two at once; none comes in while one is going out.
- **Wakes:** behind anything moving, a V that spreads and fades, laid by distance sailed.
- **Rain on the sea:** where the rain lands on water, a ring opens and fades, in place of the square it leaves on
  the ground.

**The models (second cut).** Daniel, on the first cut: "boats look too small compared to previous ones need lots
of work". The first moving boats had sizes of their own, about half those of the ships placed on the map, and were
plainer than the art. Now every ship and boat, placed or under way, is built by one model per kind (`boatModel`),
so the two always match. Each is sized from its own sprite as every building is: length and beam from
`ships.kinds`, masts as tall as the sprite. Each follows the approved art (`static/ships/*.png`):
- **Galleon:** a two-tier sterncastle with grey rails, windows, a stern gallery and a door to the waist; the wale,
  a red band forward and gunports; hatches; a forecastle; a rising bowsprit with its spritsail; three masts with
  tops, square sails bellied forward and a lateen mizzen; the flag of Spain.
- **Anchored galleon:** the same ship, her sails furled on their yards.
- **Patache:** an ochre band, a low sterncastle, a lateen aft, a square sail and a jib forward. The sloop
  (balandra) has one tall mast, a lateen and a jib.
- **Fishing boat:** open, with seats, a tall bare mast, the net in a heap and the fisherman at the bow.
- **Canoe:** an open dugout, pointed at both ends, with paddles over each side.
- **Rowing boat:** open, with three seats and the oars out over one side.

Under way the small boats carry a man. Moored, as in the art, the canoe and rowing boat are empty. The ships
already placed on the map use the same models, so they changed too: they were one hull, one mast and one sail.

Kept apart:
- A small boat keeps to open water three tiles off the land, two off a pier or a moored ship, four off a bridge.
- A ship keeps six tiles off the land and two off anything placed, on water that joins the open sea.
- The small boats' moorings and errands keep off the ships' course in and their berths.
- Before every step a boat tries her new place against the other hulls, with a margin, and waits if they would meet.
  A boat lying in a ship's way is asked to move off.
- A boat turns before she goes, so she always moves bow first.

Switches: `?boats=0` none; `?ship=1` (or 2) a ship comes in now, and in a fixed shot she is already at her berth.
Numbers in `weather.boats`, colours added to `ships`, the rings in `weather.rain` (`ring`, `ring_opacity`).

Pictures (a hidden browser on the real graphics chip, a test server on the real map, a turn every twelve seconds):
- `54_boats_galleon_sails_in_live.jpg`: a galleon coming in, with the fishing boat and a canoe out on the bay.
  `55_boats_off_harbour_day_live.jpg` is the same view with `boats=0`.
- `56_boats_dusk_going_home_live.jpg`: dusk, a boat going home with her lantern lit.
- `57_boats_moored_night_live.jpg`: night (`day=0.9`), all four at their moorings, lanterns lit.
  `58_boats_off_night_live.jpg` is the same view with `boats=0`.
- `59_boats_rain_rings_live.jpg`: a squall (`rain=0.8`), the boats moored, rings on the sea.
  `60_boats_off_rain_live.jpg` is the same view with `boats=0`.
- `61_boats_galleon_at_berth_shot.jpg` and `62_boats_off_harbour_shot.jpg`: the fixed harbour shot with `ship=2`, and
  with `boats=0` (software render). The placed ships in 62 are the new models too.
- `63_boats_close_small_boats_live.jpg`: close, the canoe with its paddler, the rowing boat and the fishing boat.
- All are of the second cut; the first cut's pictures were replaced.

**Checked live.** The page tries every hull four times a second against the land, the bridges, the placed things
and the other hulls, and every boat under way against her heading (`window.__boats`, body `data-boats`):
- **On the second cut's models:** two runs of two and a half minutes at 45 s a turn with two ships (1,159
  checks), and the picture runs. No hull on land, on a pier or a placed ship, or on another hull; no boat moving stern first; no page
  errors.
- **On the first cut's models:** the final run and the picture runs, 976 checks; before that, five runs of two
  minutes on the same hull rule, 2,610 checks. The same result.
- **On Daniel's server, read only:** `auto=0`, so no turn was asked for. The same bay, the same berths, a galleon
  and a patache coming in, nothing touching, no errors.
- **Earlier runs found five things, each fixed and run again:**
  - boats touching each other (a check by distance only; now hull on hull);
  - a ship's water shut in by the piers (now only water that joins the open sea);
  - a second ship held behind the first (her course now keeps off the first berth);
  - two ships starting at one spot;
  - wakes and lantern light on the water too bright.

Frame time (real chip): no measurable cost. With the second cut, `fps3d_boats_run3.json` and `run4`: at the
harbour 22.2 and 21.5 ms with boats against 21.2 and 22.7 without; whole city 46.2 and 43.8 against 49.7 and 47.4.
The machine was slower that hour for both rows alike. An A/B in one sitting of the new ship models against the
old one-mast ones, both with `boats=0`, through a switch made for it and then taken out (`fps3d_ship_models_ab.json`):
harbour 21.6 and 22.9 ms new against 22.7 and 21.7 old; city 48.4 against 49.0. The first cut
(`fps3d_boats_run1.json`, `fps3d_boats_run2.json`):
- Harbour with two ships: 16.9 ms against 16.8 ms without boats; on the second run 10.8 ms against 12.5 ms.
- Whole city: 38.9 ms against 39.4 ms; on the second run 31.2 ms both.
- Run 1 had one frame of 1.3 s in the whole-city row with boats. Run 2 had none (its worst frame was 40 ms).

Not done:
- **Nights are short at a turn every 12 seconds** (night is about a third of a turn), so the boats are mostly on
  their way home when day comes again. At 45 s a turn, 3 of 4 were at their moorings by the end of the night. The
  isometric page has the same rule.
- **The ship's way in is long:** from the map's edge to the docks takes about a minute (five turns at 12 s).
- **No salute:** the three guns as she comes in are left to A6, with the sound by place.
- **Oars and paddles do not move.**
- **No boat's shadow:** the city's shadow is drawn once.
- Not through studio QA.

## Sound by place and event (plan A6, `docs/VISTA_PLAN.md`)

**Not yet approved: Daniel has to listen.** Branch `vista-3d-sound`. The isometric page's sound rules (FX plan
stage 3), brought to the 3D page:
- **Left and right by place.** The harbour, the market (the stalls' middle) and the ship that salutes are each
  given to the ambience as a nearness (0 to 1) and a side of the picture (−1 to 1). A place behind the eye keeps its
  side the right way round.
- **The salute.** A ship sailing in (A5) asks for three guns when she is `weather.boats.salute.ask_s` (15) seconds
  of sailing from her berth. The ambience fires them in its next clear quiet. No short sound starts while a salute
  waits, never over a song, at most one salute every two and a half minutes. The sound comes from her side of the
  picture. Each gun throws a flash and a burst of powder smoke from her side that faces the eye. If she turns to go
  out before it is fired, the ask is withdrawn. With no sound (`amb=0`), or sound still waiting for a click, she
  fires seen only.
- **The sound map** (`?sounds=1`, key `n`): each short sound named at its place while it plays, at the picture's
  edge when its place is off the picture (rooster and donkey at the foot); the harbour, the market and the saluting
  ship ringed; a corner panel with each place's nearness and side. In English, as the isometric page's.

`64_sound_salute_smoke_live.jpg`, `65_sound_map_salute_from_the_edge_live.jpg`: taken before the crash of
2026-12-17, the first cut. `72_sound_soak_salute_coming_in_live.jpg`: a salute in the second soak, the galleon
still coming in at the foot of the picture, heard from the middle. Live, hidden browser on the real graphics chip,
a test server on the real map (offline brain), a turn every twelve seconds.

**What studio QA found, and what was done** (`docs/reviews/2026-12-17_studio-qa_vista3d-a5-a7.md`):
- Finding 1: asked at 16 tiles, the guns mostly went off after she had berthed (3 of 6 timed). Now asked by
  seconds of sailing, with the short sounds held back while the salute waits, and withdrawn if she goes out first.
  Timed after the change (`salute_timing_after_fix.json`, `logs/refit/salute_timing.mjs`): 4 of 4 with the effects
  on and 2 of 2 under `fx=0&boats=1`, the first gun 8 to 21 s before she berthed.
- Finding 3 (with `smoke=0`): the gun smoke was tied to the chimneys' switch. It is the salute's now.
- Finding 4: a name near the lower left corner was written over the corner panel. It is lifted above it.
- Observation 8: with sound waiting for a click she fired nothing at all. She fires seen only now.
- Left to Daniel: the salute as she comes in or at her berth; which of two ships salutes; a Spanish sound map;
  how fast a place behind the eye swings to full left or right.

**The hour's soak** (gate 8): `tools/qa/sound3d.mjs`, new. It opens the harbour with a ship coming in and the sound
map on, in the machine's own Chrome, headless and muted (the sound is made and scheduled, not sent to the
speakers). It clicks once and puts the tab behind another for the second third to the half of the run. Every five
seconds it reads both audio clocks against the wall clock, the salute counters, each short sound with its place
and side, the songs' windows, memory, frame rate and page errors.

| | Soak 1 (`sound3d_soak1_summary.json`) | Soak 2 (`sound3d_soak2_summary.json`) |
|---|---|---|
| Code | `vista-3d-sound` before QA (`3862215`) | after QA's fixes (`7a2880b`) |
| Minutes, of them behind another tab | 60, 10 | 60, 10 |
| Salutes asked, fired, guns | 11, 11, 33 | 12, 12, 36 |
| Least time between salutes | 212 s | 162 s |
| Short sounds (gull, creak, cry, donkey, rooster) | 143 | 149 |
| Two sounds at once; a sound over a song (of 32 and 29 songs); a sound inside a salute | none | none |
| Ambience's clock behind the wall clock | 0.15 s | 0.08 s |
| Music's clock behind the wall clock | 3.4 s | 1.0 s |
| Page memory, first third against last | 121 / 122 MB | 120 / 122 MB |
| Page errors | none | none |

The music's 3.4 s in soak 1 came as two jumps of about 1.4 s, each at a song change (minutes 34.7 and 50.5), while
three QA reviewers were rendering in software on the same machine (the page fell to 4.6 frames a second at the
first). In soak 2, on a quieter machine, it was a steady 1.0 s over the hour with no jump. Both are far from the 8
minutes of 2026-12-07.

Not done: nothing heard (that is Daniel's half of the gate); a visible browser and OBS; the standard map.

## One switch for every effect, `fx=0` (plan A7, `docs/VISTA_PLAN.md`)

**Not yet approved.** Branch `vista-3d-fx`. As the isometric page's `fx=0`: the bare city under its light. Off:
the darkened corners, the sea's edge, clouds, rain (unless `rain=` is given), wind in the trees and ships, smoke and
crews, boats and the salute, the crowd that follows the city (everyone out, near home), and the short sounds'
places (heard as before places, Daniel's ruling of 2026-12-14). Kept: the light, day and night, shadows, the
waves, people, notables, the screen, the music and the sound bed. One effect comes back by its own switch set to 1
(`fx=0&boats=1` brings the boats and the salute, seen and placed). The crowd that follows the city and the short
sounds' places have no switch of their own and come back only with the rest.

`67_fx_harbour_live.jpg` / `68_fx0_harbour_live.jpg`, `69_fx0_boats1_harbour_live.jpg`, `70_fx_plaza_live.jpg` /
`71_fx0_plaza_live.jpg`: paused, live, real graphics chip. **They are not true pairs**: a soak on the same server
was playing turns, so they are turns 48 to 52 (QA finding 7). QA's own pair at one turn: 20% of the pixels
differ, the cloud light, the sea's edge, the corners and the boats gone. `73_fx0_boats1_salute_off_picture_live.jpg`:
`fx=0&boats=1` at the first gun; the ship just off the picture at the lower left, the name at the edge above the
corner panel, heard left.

QA's findings 3, 5 and 6 were fixed in the merge of `vista-3d-sound` into `vista-3d-fx` (`e010883`): the salute
back seen and placed with `boats=1`; under `fx=0` the sound map rings no place and names the short sounds at the
foot; the comment says which two effects have no switch. **Left to Daniel:** at night `fx=0` keeps the lit
windows, lanterns and torches; the isometric page's `fx=0` puts back the flat night (finding 2).

Not done: true pairs at one turn; smoke and crews seen switched off on the 1586 layer; frame time (`fx=0` only
takes work away).

## Studio QA of A1 to A7, and the fixes (branch `vista-3d-qa-fixes`)

Three fresh reviewers, on commit `a6b1c83` in a worktree of their own, each with its own server and pictures:
`docs/reviews/2026-12-17_studio-qa_vista3d-a1-a2.md`, `...-a3-a4.md`, `...-a5-a7.md`. All three: SHIP WITH FIXES.
A1 to A5 were approved by Daniel before, so for them the notes are advice. Fixed (`12ba0cd`):
- **A3, the embers were never drawn**: their draw call had slipped into a comment. On the 1586 layer at turn 3,
  68 are now drawn, one for each smouldering ruin (`window.__fx`). `74_embers_1586_night_live.jpg`: the plaza at
  night, turn 3; they are small. The README's account above ("the walls hide them") was wrong.
- **A2, below 6.5 s a turn nobody spoke**: a line wanted half of a 9 s bubble before dusk. Now half the line, but
  never more than 55% of the daylight, and a forced hour never reaches dusk. 5 lines in 150 s at 6 s a turn, 3 at
  3 s (both 0 before); at 12 s a turn as before (4 in 150 s).
- **A1, raw names on screen**: "CORONA" in the deals (the ledger's outside accounts were not mapped), raw good ids
  in the ticker and in the cards' refused orders ("cut_timber", "(molasses)"), "@", and an import's "spread 36%".

Not fixed, from the notes: labels over each other and off the picture (bubbles, name tags, money numbers; A1); the
night does not empty a busy market at the stream's pace, as homes lie far across the map (A4); pictures 41, 42
and 45 above show the town before the commit and the rejected ruin (A3); burnt roofs of flat near-black (A3); the
top bar cut at 1366 by 768. And for Daniel: what A1 still lacks from the isometric page (mood marks, faded bankrupt
houses, the errand in a tag, off-picture lines at the foot) and whether `panel=0` should also hide the top bar,
ticker and money numbers.

## The labels kept apart, and the night crowd going in (studio QA follow-up, Daniel: "go ahead with the label and night crowd fixes")

**Labels (A1; QA A1-A2, findings 2 and 7).** One layout for every bubble, name tag and money number, each frame:
- **Order.** The followed person's bubble goes first, then the other bubbles, oldest first, so a line already up keeps its place. Then the tags, nearest first, then the money numbers, oldest first.
- **Inside the picture.** Everything is kept whole inside the picture, top and foot as well as the sides. A bubble's pointer still points at its speaker when the box has to move sideways.
- **A bubble that would land on another** is lifted above it by at most 110 px, and its pointer is drawn longer.
- **A bubble with no room waits its turn, with its time held.** This is the isometric page's queue. It gives up after 12 s; the card still carries the line.
- **A tag with no room is not drawn.** The bubble carries the speaker's name.
- **A money number** waits until its place is clear, then rises over its own house's bubble if one is up, and over any label that comes up in its way.
- **The top bar.** The city's figures no longer shrink; the status line gives way with "…". Below 1700 px the bar is set smaller, and below 1450 px the city's name goes.

The numbers are in `studio/voxels.json`: `camera.label_lift`, `label_wait` and `coin_wait`.

Measured on my own server (1600 layer, offline brain), every 0.2 s (`labels_crowd_after_fix.json`):

| Run | Samples | Bubble over bubble | Over an edge | Anything else overlapping | Top bar over |
|---|---|---|---|---|---|
| The plaza, 3 s a turn, up to 6 bubbles at once | 450 | 0 (QA: 72 of 784) | 0 (QA: 209 of 784) | 0 | 0 |
| Follow camera, 12 s a turn | 750 | 0 (QA: 19 of 1,354) | 0 | 0 | 0 (QA: 1,061 of 1,354) |
| 1366 by 768, follow camera | 200 | 0 | 0 | 0 | 0 |

The layout costs 0.15 ms a frame (`perf=1`), and the page held 60 fps.

Pictures:
- `75_labels_apart_plaza_3s_live.jpg`: six bubbles at once. Almacén del Barrio's is lifted over Empresa Tabacalera's, with a long pointer down to its speaker. The money numbers are clear of them.
- `76_labels_1366_follow_live.jpg`: at 1366 by 768 every figure fits, and the status ends "siguiendo a Maese And…". The tag at the right edge ("Ingenio Balboa") is whole.

**The night crowd (A4; QA A3-A4, finding 2).** At dusk a person used to walk to her own door, a random tile anywhere on the map. Now she goes in as on the isometric page, a few steps to the nearest door and a fade:
- **A door** is a street tile beside a house, shop, church or hall that is standing, not a ruin, burnt house or site.
- **The search** looks for a door within 6 steps. She hurries there at 1.5 times her pace.
- **The deadline:** she is in after 2.5 s, or after a tenth of the turn if that is shorter, wherever she is by then. At 12 s a turn the night lasts only about 3 s, so the deadline there is 1.2 s.
- **The fade:** she fades out over 0.5 s. In the morning she fades in at the same door.
- **Her stroll** still keeps near her first door, so the town does not drain towards the middle.
- **The page's count** (`data-crowd`) now also says how many stand at the stalls now ("stalls N"). The "5 to 9 at the stalls" in the A4 section above counted those drawn to the stalls, wherever they stood, as QA said.

Measured live at the stream's pace (`speed=12&pull=1,0,1`, the plaza, 96 s, 8 turns). The rule wants 18 of 60 out at night: the ranks under the night's share of 0.25, with contentment forced to 1.

| Hour of the turn | Out, mean (min to max) | Standing at the stalls, mean |
|---|---|---|
| Day | 60 (58 to 60) | 18.1 |
| Dusk, 0.66 to 0.84 | 50.7 (33 to 60) | 16.9 |
| Early night, 0.84 to 0.92 | 27.8 (20 to 36) | 10.3 |
| Late night, after 0.92 | 19.0 (18 to 22) | 8.2 |

QA measured 34 to 37 out at night on the same settings. `77_crowd_noon_vs_night_12s_live.jpg` puts midday and late night (turn 0.94) side by side: the stalls go from a crowd to a few strollers and the heads of house.

The 1586 layer, live with the server's own figures (`speed=12`, 96 s, turns 2 to 9, contentment 0.46): 35.9 out by day where the rule wants 36, and 11.5 (10 to 13) late at night where it wants 12. QA measured 16 to 18 at night. Its ruins give fewer doors; with no door near, she goes in where she stands.

Not done here: findings 4, 8 and 9 of the A1-A2 note (the help line over the picture among them) are still open; 5 and 6 are mended two sections below. Pictures 41, 42 and 45 and the burnt roofs are mended in the next section. Not through studio QA.

## Burnt roofs, and the record's pictures (studio QA follow-up, Daniel: "fix the README picture labels and the burnt roofs")

**The burnt roofs (QA A3-A4, finding 7).** Some burnt houses on the 1586 layer had a roof of flat near-black, `#000002` to `#180d07` in sun. The cause was the shading every roof gets:
- Each roof takes a shade of its own, and its courses alternate in two tones. Both are a shift of lightness, and three.js makes that shift in linear light.
- The charred roof colour `#7a5544` is so dark in linear light (lightness about 0.13) that the darkest combination of shifts took it down to black: −0.05 for the roof's shade, −0.03 for the house, −0.045 for an odd course.
- That is why only some burnt houses went black: those whose hash drew the darkest shades.
- Found by experiment in the browser alone: the roof turned magenta, then grey, then a lighter brown, each through a patched copy of the look data.

Now a charred roof takes 35% of that shading: `kit.scorched.tone` in `studio/voxels.json`. Sound roofs and everything else are unchanged.
- **At the cathedral:** the black spots read `#533420` to `#5a3b29`, beside `#65422e` for a burnt roof that was right before. `78` shows it, before on the left.
- **Town-wide, at the same distance:** 5,508 pixels that were near-black are now brown, about a dozen roofs. `79` has the old picture on the left and the new one on the right, the mended roofs in magenta.

**The pictures (QA A3-A4, finding 3).** The labels of `41`, `42` and `45` in the sections above are corrected, and the files kept under their names, which the QA note uses. `80` is new: the committed A3 on the 1586 layer, live at turn 4.

Not done: the contact sheet's burnt houses were not opened again; they are built by the same code. Not through studio QA.

## The notables' hours, and the follow camera's flash (studio QA follow-up, Daniel: "fix the follow-mode flash and the notables' hour rule")

**The hour rule (QA A1-A2, finding 5).** The rule knew day from night and nothing more. At 12 s a turn a line could start only between 0.08 and 0.405 of the day, so "Buenas tardes, señor Gobernador" could be said only in the morning. The rounds keep a clock of their own, minutes long, so a stop's place in the round cannot say the hour. The lines now say it themselves:
- **Tagging.** In `studio/maps/cartagena_real.world.json` a line is a plain string, as before, or `{"say": ..., "hour": ...}`. Nine lines whose words name their hour are tagged:
  - the "Buenos días" lines and the morning's chores: `mañana`;
  - "el sol aprieta" and "qué calor": `mediodía`;
  - "Buenas tardes", "qué bonita se pone la tarde" and "mañana traigo más": `tarde`.

  The file's own description says so.
- **The windows** are in `studio/voxels.json`, `notables.hours`, as shares of the turn's day: mañana 0.08 to 0.5, mediodía 0.25 to 0.66, tarde 0.45 to dusk (0.78).
- **The rule.** A tagged line may start only inside its window, and is down by the window's end. As before, half the line, but never more than 55% of its window, must fit. For an untagged line the window is the whole daylight, so for those lines the rule is the old one.
- **Retries.** A notable standing still looks for a line that fits every 0.25 s (`notables.retry_s`; it was 2.5 s). At the stream's pace a window to start one in is a second or two long.
- **The isometric page** reads both forms (one line in `static/spectate.html`) and says every line at any hour, as before.

**The flash (QA A1-A2, finding 6).** When the follow camera arrived at someone who had spoken in the last 30 s, it gave their line a fresh 9 seconds. It did so after the night check, so a notable's line showed for one frame after dusk. Now:
- A notable's line is kept up only while it is still up, by day, and never past its hour's end. A notable whose line is down no longer calls the eye.
- The new label queue's held time obeys the same limit.
- The notables are moved before the frame's hour is set. So the labels also take a notable's line down at dusk, or at its hour's end, by this frame's hour; a line could otherwise stay one frame late.

Measured every frame (`notables_hours_after_fix.json`; real map, 1600 layer). In some runs the probe's browser alone was patched:
- "every 8 s": a line every 8 s instead of every 55 to 115;
- "all lines tagged": every line given an hour in turn, so that each line said tests a window.

| Run | Lines said (by hour) | Started outside its hour | Frames on screen | At night | Outside its hour |
|---|---|---|---|---|---|
| Follow camera, 12 s a turn, natural lines, 300 s | 12 (1 tarde) | 0 | 13 | 0 | 0 |
| The same before the dusk-frame fix | 10 (1 of each hour) | 0 | 766 | 3, at 0.7805 to 0.781 | 0 |
| All lines tagged, every 8 s, 12 s a turn | 15 (9, 3, 3) | 0 | 146 | 0 | 0 |
| The same at 6 s a turn | 19 (9, 7, 3) | 0 | 80 | 0 | 0 |
| The same at 3 s a turn, two runs | 22 and 24 | 0 | 47 and 0 | 0 | 0 |
| All lines tagged, every 8 s, follow camera, 12 s a turn | 11 (7, 2, 2) | 0 | 6,008 | 0 | 0 |
| The same at 3 s a turn | 23 (12, 7, 4) | 0 | 1,529 | 0 | 0 |

Lines said are counted mañana, mediodía, tarde in that order.

QA's flash was rare: one frame in 12,288. What closes it is the change to the rule. The runs show it did not come back.

Tarde lines are the rarest. Their window to start in is the shortest, because they must be down by dusk. Under the old rule they could not be said in the afternoon at all.

The isometric page, with every line due every 8 s for 120 s, showed the tagged lines as text ("¡Buenos días, Medialuna!", "el sol aprieta"), with no page errors. All 669 quick tests pass, and `voxel.py check` passes.

Not done: no picture, since the change is in time and not in looks. The line every 8 s and the all-lines-tagged runs are tests, not the game's numbers. Lines are tagged only where their words name an hour: "Más mortero, que se nos seca la cal" and the like are said at any hour of daylight. Not through studio QA.

## What the isometric page told and the 3D page did not; the help line; one stock line (studio QA follow-up, Daniel, 2026-12-18: "add all four", the help line to fade, "just fix the grammar slip")

The A1-A2 note's findings 4, 8 and 9 (`docs/reviews/2026-12-17_studio-qa_vista3d-a1-a2.md`).

Finding 4, all four now on the 3D page:
- **The mood mark.** A speaker's mood shows over the head for 14 s, as on the isometric page: the same marks and colours (★ ♪ … ? ! ✝), bobbing a little. It sits under the bubble, whose pointer now ends on the mark. A notable's line shows ♪ while the line is up. The numbers are in `studio/voxels.json`, `camera.mood_s` and `camera.moods`.
- **Bankrupt houses' people.** Each of their colours is taken 55% of the way to a pale grey (`people.bankrupt`). They read as faded, like pale statues; the crowd keeps its skin colours, so the two are not mixed up. The isometric page draws them at 55% opacity. The 3D people are one mesh with one material, so a wash of colour was used in place of a see-through body.
- **The errand.** The followed person's tag says what they are about ("Destilería Pedraza — negocia en el mercado (603 PoE)"). It stands under the feet, as on the isometric page, so it shows while they speak.
- **Lines from out of the picture.** A line whose speaker is out of view, or too far from the follow camera to be shown, becomes a caption at the picture's foot. One shows at a time, oldest first. The others' time is held, as a bubble waiting for room, for up to `camera.label_wait`. In follow mode this shows the turn's other lines, which before were seen only when their speakers stood near the eye (step 2.5 QA, finding 1c).

Finding 8: the help line now goes after 10 s (`camera.help_s`). `h` brings it back, and the line says so. While it shows, the caption sits above it.

Finding 9: the offline brain's "se cansan de tanto {good}" read "tanto hoja de tabaco"; it is now "se cansan de ver {good} sin vender", right for every good. The repeated sentences were left as they are, since streams run with a model.

| File | What it shows |
|---|---|
| `81_mood_errand_caption_follow_12s_live.jpg` | Follow camera: Destilería Pedraza's bubble over the ★ mark, the errand under the feet, another house's line as the caption at the foot |
| `82_mood_caption_plaza_12s_live.jpg` | The plaza: the Governor's bubble over his … mark, a line from out of view as the caption |
| `83_bankrupt_washed_out_half_marked_live.jpg` | Every other house marked bankrupt in the probe's browser only: the washed-out heads beside the coloured ones (Minas de Hierro Andes, Bosque de Quina Andina) |

Measured on my own server (real map, 1600 layer, offline brain), every 0.2 s for 75 s (`isometric_four_after_fix.json`):

| Run | Samples | Overlaps of any kind | Over an edge | With a mood mark | With a caption | With the errand tag | Help gone after |
|---|---|---|---|---|---|---|---|
| Plaza, 12 s a turn | 375 | 0 | 0 | 321 | 375 | — | 10.1 s |
| Follow, 12 s a turn | 375 | 0 | 0 | 341 | 375 | 318 | 10.1 s |
| Follow, 3 s a turn | 375 | 0 | 0 | 343 | 375 | 262 | 6.4 s |

The first follow run had 3 samples of overlap: the followed person's own mark and tag were allowed over other labels. At a glide's start the three piled into the picture's top-left corner. Now only their bubble has that right. "Help gone after" counts from the probe's first sample, not from the page's own start; why the 3 s run read 6.4 s was not looked into. The layout costs 0.21 ms a frame (0.15 before), at 60 fps, measured alone. The pictures in this section are cut from those runs; picture 83 was taken by `logs/refit/bk.mjs` (scratch), which marks every other house bankrupt in its own browser.

All 669 quick tests pass, and `voxel.py check` passes.

Not done: the caption shows nearly all the time on the plaza view, since most speakers are out of it. That is the isometric page's rule; whether it is too much is for Daniel to see. Bankrupt people were seen only with the state patched: no house went bankrupt in the runs. Not through studio QA.

## Not done

- Plot, ochre and rose walls, white and blue walls: each waits on a ruling of Daniel's (the QA note,
  "For Daniel to rule on", 2 and 5). The landmarks' own roof shades were not moved.
- The market ground and ground 15 were not measured in a render, before or after.
- Dusk and the contact sheet were not looked at with the new colours; the rainy light and one night picture were, in the section above.
- Every picture is a software render; nothing was looked at on a real graphics chip or in motion.
- Not through studio QA. `python tools/voxel/voxel.py check` passes; the 7 view tests pass (`tests/test_voxel_kit.py`, `tests/test_structure.py`).
