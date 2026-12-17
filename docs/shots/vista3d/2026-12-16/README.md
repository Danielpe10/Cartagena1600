# Vista 3D, 2026-12-16: ruins and works

*What this folder is: the pictures and figures behind one change to the 3D view (`docs/VISTA_3D_PLAN.md`, row 2.2c).
Daniel's note on the second contact sheet, the same morning: "ruins and constructions look about the same". Both
stood as a low grey block with a cube on it. The pictures of that are yesterday's:
`../2026-12-15/15_contact_sheet_second_06.jpg` and `_07.jpg`.*

| File | What it shows | How it was taken |
|---|---|---|
| `01_sheet_page1_wooden_works.jpg` | Contact sheet, page 1: `obra_bohio` and `obra_madera`, works in wood | `python tools/voxel/voxel.py sheet`, a hidden browser at 1920 by 1080 |
| `02_sheet_page2_ruins_and_works.jpg` | Page 2: every ruin beside every works. A ruin is grey or charred walls of uneven height with gaps, one corner still standing with soot on it, a burnt floor, a fallen beam and stones. A works is pale new walls of one height with an open doorway, a scaffold along one side, and stone and timber stacked in front | the same |
| `03_sheet_page3_rubble_stacks_scaffold.jpg` | Page 3: `escombros` and `solar` (bare earth and stones), `materiales_obra` and `piedras_obra` (a stone pile and a timber stack), `andamio` (poles and plank decks) | the same |
| `fps3d_quick_ruins_and_works.json` | Frame time at the plaza on the real map, hidden browser, frame cap off, 1920 by 1080: **12 ms (83 fps)** with the shadow drawn once; 650,276 triangles, 5 draw calls | `node tools/qa/fps3d.mjs http://127.0.0.1:5000 quick` |

## Later the same day: first cuts of the defences, the landmarks and the harbour

*Daniel on the sheet: "sheet 3 also looks like just boxes and 6 are all basically the same". Plan step 2.3. The
pictures of before are `../2026-12-15/15_contact_sheet_second_*.jpg` and files `01_` to `03_` above (page 3 there
still has the plain forts). No concept picture is approved for any of these: they go by the 2D sprite's size and by
what each kind of building is known for, and are there to be judged and changed.*

| File | What it shows | How it was taken |
|---|---|---|
| `04_first_cuts_sheet3_defences.jpg` | The castle (keep, flag, four sentry boxes, a gate), bastions and the battery (leaning walls, merlons, guns, one sentry box), the tower, two gates, two lengths of wall, the sentry box alone | `python tools/voxel/voxel.py sheet` |
| `05_first_cuts_sheet4_cathedrals.jpg` | The cathedral's states: without its tower, tower broken, tower with a scaffold, with a dome | the same |
| `06_first_cuts_sheet5_churches_convents.jpg` | Churches with one tower, two, or a bell gable; convents as four wings round a yard | the same |
| `07_first_cuts_sheet6_palaces_quays_cranes.jpg` | Palaces, the Cabildo (clock turret), customs and mint: two floors, arches or windows below, one long balcony; the hospital as a small cloister; quays on piles; the treadwheel crane and the cabria | the same |
| `08_first_cuts_sheet7_shipyard_small_things.jpg` | The shipyard (a hull in frame on the stocks), the open quay shed, cannon, cart, crates, barrels, anchor, the barricade of casks | the same |
| `09_first_cuts_city_plaza.jpg`, `10_first_cuts_city_harbour.jpg`, `11_first_cuts_city_all.jpg` | The same shapes in the city on the real map | `python tools/qa/shots3d.py` |
| `fps3d_quick_first_cuts.json` | Frame time at the plaza, same method: **13.3 ms (75 fps)**, 674,912 triangles (24,636 more than before the first cuts), 5 draw calls | `node tools/qa/fps3d.mjs http://127.0.0.1:5000 quick` |

What to hold against the first cuts: I looked at sheet pages 3 and 6 at full size, the rest small, and at the plaza
and harbour views. An arcade is painted on the wall, not hollow. Every palace is the same building at another size,
and so is every church of one kind. The small ship and boats, and a few plain brown boxes on the plaza, are untouched.
The two frame readings of the day were taken an hour apart, so only the triangle counts compare.

## The cathedral and the houses of government, second cut

*Daniel on the first cuts: "dont like cathedral, can you make sure it's closer to the 2d image ... also government
buildings look sloppy check references". The first cuts are `05_` and `07_` above. The references are the game's own
2D sprites in `static/buildings/`, set side by side here.*

| File | What it shows | How it was taken |
|---|---|---|
| `12_reference_cathedral_2d.jpg` | The 2D cathedral: the great stone church, with its tower, without it, wounded, under repair, being built | the sprites, pasted side by side |
| `12_second_cut_cathedral.jpg` | The same seven in blocks: ochre plaster between grey stone piers on a red base course, a pale carved portal in three tiers, a tile gable, the tower beside the front (finished under a dome, one stage of bells, a stump); the wounded one open to the sky with columns inside; the one under repair in bare stone with its roof in frame and a scaffold; the great church with a high nave, two aisles, a rose window, three doors and steps; the one being built as walls, columns and a portal arch | `python tools/qa/shots3d.py sheet4` |
| `13_reference_government_2d.jpg` | The 2D houses of government | the sprites, pasted side by side |
| `13_second_cut_government.jpg` | In blocks, each by its sprite: a hollow arcade on pillars; closed wooden balconies under tile and a flag (casa de gobierno); arches on both floors with a stone bell gable (cabildo mayor) or a bell turret (cabildo); a wooden gallery over the arcade under a hip roof (governor's palace, with dormer and flag; royal customs; palace); a plain block with a stone portal and a balcony to each window (Inquisition); stone with barred windows (mint); stone over arches (customs) | `python tools/qa/shots3d.py sheet5` |
| `14_second_cut_city_plaza.jpg` | The plaza on the real map with the cathedral, the casa de gobierno and the cabildo mayor in their second cut. Compare `09_` | `python tools/qa/shots3d.py plaza` |

What to hold against the second cuts: no frame reading was taken after them. On an east-west plot the cathedral's
tower stands on the far side of the front, where the 2D picture has it on the near side. Carving is three plain tiers;
arches are square-headed with a haunch; the arms are a plain stone panel. The other churches, the convents and the
defences are still first cuts and were not checked against their sprites. One piece falls off the bottom of sheet 5.

## The remaining first cuts, checked against their sprites

*Daniel: "check the remaining first cuts". Each was set beside its 2D sprite and changed where it did not follow it.*

| File | What it shows | How it was taken |
|---|---|---|
| `15_reference_defences_2d.jpg`, `15_reference_churches_convents_hospitals_2d.jpg`, `15_reference_harbour_2d.jpg` | The 2D sprites | pasted side by side |
| `15_checked_sheet3_defences.jpg` | The castle is now a mound, a square of curtain wall and a bastion at each corner, the flag in the yard, a ramp to the gate (it had a keep, which the sprite has not). The battery is a low grey ring with cut corners and a guardhouse under tile. The tall gate has a tower either side; the bridgehead being built has scaffolds; the tall wall has a wooden walk; only the tall bastion keeps a sentry box | `python tools/qa/shots3d.py sheet3` |
| `15_checked_sheet4_cathedral.jpg` | The small cathedral in bare stone with a merlon tower and a great cross, as its sprite | `sheet4` |
| `15_checked_sheet5_churches_convents_hospitals.jpg` | Santo Domingo ochre with piers, a round window and a tile-capped tower at the far end; the Trinidad white on an ochre base with a plain door, a cross and a tile-capped tower; the Jesuits' and the Company's in pink stone between two towers; San Francisco as a cloister with a garden; the convent's huerta as a long house with a gallery beside a walled kitchen garden; the hospital as a two-floor house over an arcade; the lazaret as a long low house with a porch, a bell and a fenced yard | `sheet5` |
| `15_checked_sheet6_government_harbour.jpg` | The quay shed under tile with goods beneath; the cabria on three legs; the cannon with its shot; the barricade with earth and stakes | `sheet6` |
| `16_checked_city_plaza.jpg`, `16_checked_city_harbour.jpg`, `16_checked_city_all.jpg` | The city on the real map after the check | `python tools/qa/shots3d.py plaza harbour all` |

What to hold against the check: I looked at the four sheet pages together at reduced size, not each building enlarged.
Known departures left in: the castle's bastions are square, not pointed; the bastions do not push a point out; San
Francisco's chapel front and the Company's attached house are not built; the convent has one floor of cloister, not
two; the crane has no timber frame under its wheel; the cathedral's tower on an east-west plot is still on the far
side. No frame reading was taken.

## What to hold against these

- The frame figure is one reading. Yesterday's last reading was 17.5 ms with almost the same triangle count (650,240),
  so the difference is the machine, not this change: the 1600 city has few ruins or works in it.
- Colours are placeholders, as everywhere in the kit. Approval is Daniel's.
- A ruin does not yet take after the building it was: `ruina_iglesia` is a larger ruin, not a church's ruin.
  A works does not either, and small works are small (`obra_casa_alta` is four blocks high).
- On page 2 the last ruin's label (`ruina_tahona`) falls off the bottom of the picture.
- `trinchera_pipas` and `boca_puente_obra` were plain blocks when the ruins were done; both were given shapes later the same day (above).
- Not yet through the studio's QA.

## The studio QA's note on the day's shapes

`docs/reviews/2026-12-16_studio-qa_vista3d-landmarks.md`: ship with fixes. About twenty-five pieces follow their
sprite; the defences fail as a group (too low, square, the sentry box white under red tile), and so do the ruins and
works (one shape each, whatever the building was). It found what the lists above leave out: the flag was an upright
red cross, where the sprites fly the Cross of Burgundy (fixed the same hour: `17_flag_saltire_plaza.jpg`); the three
weak cathedrals (`catedral`, `catedral_en_obra`, `catedral_obra`); `iglesia_san_francisco` built with no church;
and eight pairs or groups that cannot be told apart. The fixes are in the next section.

## The fixes for the studio QA's note (branch `vista-3d-qa-landmarks`)

Pictures: `18_qa_fixes_sheet_overview_1.jpg` to `_4.jpg` (the whole sheet, nine pages a picture, pages 1-9, 10-18,
19-27, 23-31), `18_qa_fixes_sheet_p01.jpg` to `p16.jpg` (pages 1 to 16 at full size), `19_qa_fixes_city_plaza.jpg`,
`_harbour.jpg`, `_all.jpg`. Frame reading: `fps3d_quick_qa_fixes.json`.

Done, in the note's order:

- **The sheet.** Pages are 32 by 26 tiles and the eye goes as near as the page's pieces allow; a piece nine tiles
  or more a side has a page to itself; things two tiles a side or less go last on pages of their own; nothing is
  laid near a page's foot, so no label falls off. 31 pages (was 10).
- **Defences.** A bastion is taller (0.85 of the sprite's height, to 16 blocks) and comes to a point toward the eye
  in three steps; the castle stands on a stepped mound; the sentry box is stone under a stone cap; gates have a
  stepped arch with two door leaves and no red fleck; `puerta_alta` has a bell gable between equal towers;
  `boca_puente_obra` has an unfinished wall head; floors are lifted off the cordon, so no stripes.
- **Pairs.** `iglesia_san_francisco` is a white church with a three-bell gable beside its cloister;
  `iglesia_compania` has a pediment and a white house with balconies against it; `iglesia_jesuitas` a pediment,
  spires and tiled side chapels; `escombros` is a heap with charred beams, `solar` a staked plot; `piedras_obra`
  is stone on a sledge, `materiales_obra` stone, timber, a barrel and tiles; `casa_moneda` is one tall floor of
  stone with barred windows and a studded door, `aduana` a high arcade; `tinglado` has a hip roof on posts,
  `mercado` white pillars, `portales_a` and `_b` are rows of three houses in their own colours over an arcade;
  barrels are round with one lying, so they no longer look like `cajas`.
- **Cathedrals.** The tower stands to the left of the front as the eye sees it on east-west plots too (the city's
  cathedral is one); `catedral`'s tower is about twice the nave; the plain door has a thin wooden lintel;
  `catedral_en_obra`'s walls and columns stand to the nave's height; `catedral_obra` is built as a cathedral
  (tower stump, round window, roof in frame, scaffold); `catedral_herida` keeps its front and roof and is
  breached in the side wall, rubble outside; `catedral_reparo` has plaster round the portal and stone at the corner.
- **Ruins and works by what they were.** Walls in the building's colour; `ruina_iglesia` keeps its front and bell
  gable; arches on `ruina_bodega` and `ruina_portales`; wheel and millstone on `ruina_molino`, millstone and beam
  on `ruina_tahona`; `boqueron_ruina` is a squat tower with a gun, soot and a breach; `galera_quemada` a burnt
  hull with oars; `ruina_trapiche` charred posts over rollers and a copper pan. Works have walls to height,
  rafters, a scaffold, stone and tiles by; `obra_iglesia` a bell gable; `obra_bohio` and `obra_madera` are pole
  frames, the first half thatched.
- **Harbour.** The crane has a frame, a treadwheel and a jib with a load; the cabria's legs part; the anchor has
  a stock, arms, flukes and rope; the shipyard hull has two strakes on and a raking stem.

Measured: 9.3 ms a frame (108 fps), 683,480 triangles, plaza, shadow drawn once, 1920x1080, hidden Chrome, one
reading. The gate (`tools/voxel/voxel.py check`) passes; `tests/test_voxel_kit.py` and `tests/test_structure.py`: 7 passed.

Not done, or done weakly:

- `catedral` has no lower aisle; `catedral_torre`'s tower has no second stage; `catedral_mayor` is still cool grey;
  `catedral_reparo` has no treadwheel crane.
- The arches on `ruina_bodega` hardly show; `ruina_casa_alta` is a thin stump; the bastion's point reads as steps,
  not a leaning prow; the wall walk is as thin as before; `trinchera_pipas` and the cannon's wheels are untouched.
- Cannon, anchor, crates and barrels are about twice their old size on the sheet and still small.
- The city matters (arcade roof against the cathedral's tower, the battery's sand square, no wall between
  bastions, plain brown cubes in the plaza, people at city zoom) are untouched.
- Far sides were not looked at. Only the plaza, harbour and whole-city views were looked at in the city.
- Not re-checked by the studio's QA. Colours remain placeholders; approval is Daniel's.

## The studio QA's re-check, and the fixes for it (branch `vista-3d-qa-recheck`)

`docs/reviews/2026-12-16_studio-qa_vista3d-landmarks-recheck.md`: ship with fixes again. Of the first list's 34
items it judged 26 fixed, 4 partly, 4 not fixed, none worse; it found one piece broken that had passed
(`catedral_mayor`, its tower put on the wrong side) and several new faults.

Pictures after the fixes: `20_recheck_fixes_sheet_p02.jpg` to `p10.jpg` and `p25.jpg` (sheet pages), and
`21_city_1586_plaza.jpg`, `_harbour.jpg`, `_all.jpg` (the city on the 1586 layer, the first pictures of that layer
in this record). Frame reading: `fps3d_quick_recheck_fixes.json`.

Changed:

- `catedral_mayor`'s tower is on the right of the front (rule option `right`); the others stay on the left.
- The plain church door stands clear of the base course, so it is no longer speckled at its foot.
- Works are no longer split by a slot: the doorway is a dark door on the front, the inside is dark under the
  rafters; `obra_iglesia`'s bell gable is a stepped wall with two openings. `catedral_obra` and `catedral_reparo`
  show a dark inside under their rafters, not a deck.
- The bastion is an arrowhead on a grid of eight: shoulders, a narrow gorge behind, the corner toward the eye,
  leaning in two steps. The castle stands on a mound of four steps wider than its walls.
- Tall ruins keep more wall; a ruin's arcade stands before the wall, so `ruina_bodega` and `ruina_portales` show arches.
- `boca_puente_obra`'s wall head is plainly uneven; the shipyard hull has four strakes; `casa_moneda`'s end wall
  has one row of windows.
- A sheet page's board is only as large as its pieces.

Measured on the 1586 layer, which is a different and smaller city than the earlier readings: 16.8 ms a frame
(59.7 fps, which looks like the screen's cap and not the view's limit), 482,972 triangles, plaza, shadow once.
One reading; not comparable with the 1600 readings above. Gate passes; 7 tests passed.

Not done, or still weak:

- With square blocks the bastion's point toward the eye is a square corner; it does not read as a sharp prow.
  The castle's corner bastions are still plain squares.
- `boca_puente_obra` has no crane; `catedral_reparo` has no crane; `astillero` is still mostly ribs.
- `ruina_casa_alta` is still a small stump.
- Labels lying on pieces on the last pages were not looked at again.
- The city matters (the arcade row against the cathedral, the battery's sand square, no wall between bastions,
  plain brown cubes in the plaza) are untouched.
- Only sheet pages 2 to 10 and 25 and three city views were looked at after these fixes. Not re-checked by QA.

## Step 2.4: the city faults the kit can answer (branch `vista-3d-city-faults`)

Pictures, all on the 1586 layer: `22_step24_plaza_before.jpg` (the plaza as merged in #88) and
`22_step24_plaza_after.jpg`; `22_step24_street_after.jpg`, `_harbour_after.jpg`, `_all_after.jpg`;
`22_step24_close_after_before_ground_fix.jpg` (stalls and the tree close, taken before the ground fix, so the dark
patch still shows in it). Frame reading: `fps3d_quick_step24.json`.

- **The plaza's centre (D2).** A stall is an awning of cloth on four posts, open all round, with a counter and
  wares by its kind (`puesto_fruta`, `_pan`, `_tela`, `_portal`); it was a closed thatched box. Sacks, bales and
  the hay rick have shapes; they were plain brown cubes.
- **The dark rectangle (B3).** A small thing in the open (a stall, a tree, a heap of sacks) takes the ground of
  the tiles around it, and so does the bare plot beside it, up to 14 tiles; it stood on a building's plot colour.
  The list of such shapes is data (`ground.open_shapes`).
- **The tree (D3).** The ceiba has a thick trunk and a crown in tiers kept inside its own plot (it was a slab 1.8
  tiles wide on a 2 by 1.5 plot); the palm has a leaning trunk and drooping fronds.
- **Fused roofs (A1).** A house stands 0.18 of a tile in from its plot (was 0.14; huts 0.08), eaves are shorter,
  and each roof takes one of three shades by its place's hash (`kit.inset`, `kit.roof_tones`). The portales stop
  0.3 of a tile short of what stands at either end, so the row no longer runs into the cathedral.

### After studio QA of step 2.4 (`docs/reviews/2026-12-16_studio-qa_vista3d-step24.md`: ship with fixes)

Fixed here, one fault of the list:

- **Blocks bitten all over town (new, from the ground rule above).** The rule repainted block ground beside
  every tree and bush. Now a small thing takes open ground only where more than half the tiles round it are
  open (street, dock, plaza, market: `ground.open_tiles`), and a patch of bare plot becomes open ground only
  when it is an island of up to 16 tiles with open tiles all round (`ground.open_island`). A tree in a
  block's yard keeps the block's ground.
- `22_step24_street_after.jpg` and `22_step24_plaza_after.jpg` were taken again after this fix (the street
  picture QA saw was from before the first ground fix). `24_step24_qa_all_1600.jpg` is the 1600 layer after it.

Not done from QA's list: houses still stand against the cathedral's long sides; roofs still meet at the
plaza's lower left and on the 1600 layer; the roof shades are faint; the new small pieces do not yet match
their sprites (awning as one sloping striped cloth, colour by kind, `puesto_maria` as a trestle table, sacks,
bales, hay rick, ceiba, palm, bush). Looked at after the fix: plaza and street on the 1586 layer, plaza and
whole city on the 1600 layer; no frame reading was taken after it and QA has not re-checked it.

Measured: 17.2 ms a frame (58 fps), 507,344 triangles, plaza, shadow once, 1586 layer; the reading before this
step on the same layer was 16.8 ms at 482,972. One reading each. Gate passes; 7 tests passed.

To hold against it:

- The 1586 layer has no fountain on the plaza, so the tree against the fountain (D3 as the QA wrote it) was not
  seen; the 1600 layer was not rendered after this step.
- Roofs of neighbours with ridges at right angles are now told apart by a gap and a shade; they still stand
  close, and whether the QA passes A1 is not known.
- Stalls stand where the map puts them: about sixteen on the square. The centre is open to the eye, not empty.
- Houses are a little smaller on their plots everywhere in the city; that is a change to every street.
- C1, E4, people at city zoom, the battery's sand square and the missing wall between bastions are untouched.
- Not through QA. Colours are placeholders; approval is Daniel's.

## Step 2.5: the follow camera, bubbles, day light by season (branch `vista-3d-follow`, on top of step 2.4)

Pictures, 1586 layer: `23_step25_follow_view.jpg` (`/vista3d?shot=follow`), `23_step25_plaza_season1.jpg` and
`23_step25_plaza_season4.jpg` (`?season=1` and `?season=4`). Frame reading: `fps3d_quick_step25.json`.

- **The follow camera.** Key `c`, or `?follow=1` for a stream: the eye goes down to the street and keeps with one
  head of house: whoever spoke last, once the one it is with has had eight seconds; with nobody speaking, one who
  is out on an errand. It cuts when the next one is more than 30 tiles away and glides otherwise. Turning and
  zooming by hand still work while it follows. `f` and `0` leave it. The top line says who is followed. Distances
  and times are data (`camera` in `studio/voxels.json`).
- **Bubbles.** A bubble carries the speaker's name, has a pointer down to the speaker (the QA's G3), and the one
  followed has a larger bubble. In the follow view only the followed one's line and those near the eye show.
- **Day light by season.** The state's season (1 dry to 4 wettest) picks sky, haze, sun and their strengths from
  `light.seasons`; the light eases over a second or two. The sun does not move, so the shadow is not redrawn.
  `?season=N` shows a season without waiting for it.
- `tools/qa/shots3d.py` knows the view `follow`.

Measured: 16.1 ms a frame (62 fps), 507,344 triangles, plaza, shadow once, 1586 layer, follow off. One reading.
Gate passes; 7 tests passed.

To hold against it:

- Seen in still pictures only. Nobody has watched the camera move, cut or ease, or pressed the keys, in a browser.
- In the still of the follow view every line spoken so far is kept up, so bubbles crowd at the back; in a run a
  line stays nine seconds. Bubbles are not kept from overlapping each other.
- In the 1586 city most heads of house stand at their farms, so the follow view shows fields more than streets.
- No rain is drawn, and there is no dawn, dusk or night: the season changes the day's light and nothing else.
- The four seasons' colours are first guesses. Not through QA. Approval of the light is Daniel's.


### After studio QA of step 2.5 (`docs/reviews/2026-12-16_studio-qa_vista3d-step25.md`: ship with fixes)

QA drove the view with keys and timed frames, which the builder had not. Fixed here:

- **Who is followed.** Never one of the nameless crowd: with nobody speaking it is a head of house out walking,
  else any head of house. A line just said takes the eye at once from one who said nothing, and the line stays
  up for its whole time from when the eye arrives (it could arrive with under two seconds left).
- **Old lines at page load.** Only the latest turn's lines get a bubble; a page just opened showed every house
  that had ever spoken (`25_step25_qa_follow_on_load.jpg`: one bubble, on the one followed).
- **Bubbles at the picture's edge** are kept whole inside it.
- **The glide** gathers speed over `camera.ease_in_s` (1.2 s) and no longer starts at full speed.
- **`tools/qa/shots3d.py`** asks for season 2's light, so two runs compare whatever the server's turn.
- Capital `C` works; the help says `c` again leaves the follow.

Corrections to the account above: the light takes about three seconds to settle, not "a second or two"; the
season changes every turn, so a year of light passes in four turns; QA's readings were 8.8 ms (1586) and
13.0 ms (1600) a frame, one each, against the 16.1 ms recorded here.

Checked after the fix, 80 s on the 1586 layer at 6 s a turn with the offline brain: nine people followed, each
the one who had just spoken, none of the crowd; the eye never inside a building. All eight changes were cuts,
so the new glide was not seen in that run. The line from the eye to the head was cut by a building or tree in
43 of 659 samples.

Not done: the speaker can still be hidden behind a building or tree (no line-of-sight check); only one of a
turn's four lines is followed; bubbles are not kept apart from each other and show for speakers who cannot be
seen; tags and plain bubbles are small for a stream; right-drag springs back while following. For Daniel to
rule on: the four season lights, whether the light should change every turn, one voice a turn or all four,
glide or cut, follow distance and height, bubble size. Not re-checked by QA.

### After Daniel's rulings on step 2.5 (2026-12-16)

- **Two lights, not four: dry and rainy** ("this is the Caribbean"), and very different from each other.
  `26_step25_dry_and_rainy.jpg`: the plaza in each. Dry is the light approved with the buildings; rainy is a
  grey sky with a weak sun and is a placeholder until Daniel approves it. The calendar's seasons 1 and 2 show
  dry, 3 and 4 rainy (`light.rainy_from`), so the light changes every second turn. `?season=dry|rainy` shows one.
  The four-season pictures `23_` above are of the lights this replaces.
- **Glide, not cut**, however far. The eye rises over the city on a long move and comes down at the next one
  (`camera.glide_*`); the stay and the line's time count from when it arrives. Only the first one is a cut.
- **One voice a turn** stays as built. Bubble and tag size are left alone: they are for developers.

Checked, 60 s on the 1586 layer at 6 s a turn, offline brain, positions read about ten times a second: six
people followed; moves of up to about 200 tiles took at most 6 s with the eye up to 56 tiles high; fastest
55 tiles a second, at that height; the eye never inside a building. An earlier try with a rise of only 10
tiles and 4 s was a rush along the street (83 tiles a second) and was dropped. Judged from timed frames and
positions, not by a person watching. Not re-checked by QA. The frame time was not read again.

## Rain and waves in the 3D view (branch `vista-3d-weather`)

Daniel asked for the 2D stream view's effects (`docs/FX_PLAN.md`) to be looked over and brought here where
they can be: rain and waves. Brought over:

- **Rain.** The same squalls as `/spectate` (the state's weather) and the same wind, so both views rain at
  the same moment. A squall brings the rainy light, slanted streaks round what the eye looks at, and people
  who walk faster. `27_weather_plaza_rain.jpg`, `27_weather_harbour_rain.jpg` (`?rain=0.9`).
- **Waves.** Glints on the water that grow, drift downwind and die, gathered round what the eye looks at.
  `27_weather_harbour_glints.jpg`.
- The numbers are data (`studio/voxels.json`, `weather`), placeholders until Daniel approves the look.
  `?rain=0..1` holds a strength; a fixed shot has no rain unless asked, so pictures stay comparable.

Not brought over from the 2D view: night and lit windows, cloud shadows, trees leaning with the wind, ships
riding the swell, drops ringing the sea and splashes, townsfolk going indoors and building crews stopping in
a squall, boats coming home, and all sound. The sea's surface itself does not move.

Measured: 11.1 ms a frame (90 fps), 522,188 triangles, plaza, shadow once, no rain falling, one reading
(`fps3d_quick_weather.json`); no reading was taken with rain falling. Seen in still pictures only: nobody
has watched the rain fall or the glints move. Gate passes; 7 tests passed. Not reviewed by QA.

## Night, lit windows and sound in the 3D view (branch `vista-3d-night`)

More of the 2D view's effects (`docs/FX_PLAN.md`, stages 3 and 4), after rain and waves:

- **Night.** Over the last part of the turn's day the light goes to a blue moonlight and lifts at the next
  dawn, at the same moments as `/spectate`. `28_dusk_plaza.jpg`, `28_night_plaza.jpg`, `28_night_street.jpg`,
  `28_night_city.jpg` (`?day=0.85` and `?day=0.95`, which hold a moment of the day).
- **Lights.** A window glows in about six houses in ten (none in a ruin, a burnt house or a site), the
  lanterns glow, and each throws a warm square on the ground before it.
- **Sound.** The 2D view's wind, rain hiss and sea (`static/ambience.js`), fed the same wind and rain; no
  music. It waits for a click, as there; key `m` mutes; `?amb=0` turns it off.
- Numbers are data (`studio/voxels.json`, `weather.night`), placeholders until Daniel approves the look.

Not done: only plain houses and lanterns have lights (no light at the inns, the cabildo, the portales, the
gates, the piers or on boats); lights do not go out late in the night; the city's shadow is still the day
sun's. Still not brought over: cloud shadows, trees leaning, ships riding the swell, rings and splashes,
townsfolk going in and crews stopping in a squall, boats coming home, sounds tied to places and events.

Seen in still pictures only. The sound was not heard: the test browser has no ears; a 20 s run with it
loaded, in rain and following, logged no error. No frame reading at night. Gate passes; 7 tests passed.
Not reviewed by QA.

## Ships, trees, splashes and the squall's empty streets (branch `vista-3d-life`)

A third batch of the 2D view's effects (`docs/FX_PLAN.md`, stages 1 and 4):

- **Ships ride the swell** and **trees lean with the wind**, the crown more than the trunk. Their boxes are
  taken out of the still city into a small mesh of their own, so only they are moved each frame.
  `29_life_tree_in_wind.jpg`.
- **Splashes** where the rain lands, on the ground and on the sea. `29_life_plaza_rain_splashes.jpg`,
  `29_life_harbour_rain.jpg`.
- **In a squall most of the townsfolk go in** (seven in ten at a full one, the 2D view's share); heads of
  house keep to their errands.
- Numbers are data (`studio/voxels.json`, `weather.movers` and `weather.rain`), placeholders until Daniel
  approves the look. A fixed shot holds ships and trees still so pictures compare (`?wind=1` moves them).

Measured: 9.9 ms a frame (101 fps), 522,188 triangles, plaza, shadow once, one reading
(`fps3d_quick_life.json`). Three live frames of the harbour 0.45 s and 1.35 s apart differed in 22,473 and
13,423 pixels, so things do move; what the motion looks like was not watched. The shadows of ships and
trees stay where they were drawn. Townsfolk vanish and come back where they stand; they do not walk to a
door. Gate passes; 7 tests passed. Not reviewed by QA.

Still not brought over from the 2D view: cloud shadows, building crews stopping and boats coming home in a
squall (this view has neither crews nor boats yet), sounds tied to places and events, lights at inns, gates
and piers.

## Cloud shadows, more lights, and the sound of places (branch `vista-3d-clouds`)

A fourth batch of the 2D view's effects (`docs/FX_PLAN.md`, stages 1, 3 and 4):

- **Cloud shadows.** A few soft clouds cross with the wind and darken ground, buildings, trees, people and
  sea together; few, so most of the town is in sun (Daniel, 2026-12-07, of the 2D view: "clouds are too
  much"). None under a squall, fainter at night. `30_clouds_city.jpg`, `30_clouds_plaza.jpg` (`?clouds=1`;
  a fixed shot has none unless asked, and a live page has them unless `?clouds=0`).
- **More lights at night.** A lantern by the door of the inns, taverns and public buildings, a torch at the
  piers, the sentry boxes and each gate once the wall stands. `30_night_plaza_door_lantern.jpg`,
  `30_night_harbour_pier_torch.jpg`.
- **The sound of places.** The sea and the market are louder as what the eye looks at nears the harbour or
  the market, fainter from high up, and come from the side they lie on (the 2D view's rule).
- Numbers are data (`studio/voxels.json`, `weather.clouds`, `weather.night`), placeholders until Daniel
  approves the look.

Measured: 10.8 ms a frame (93 fps), 524,708 triangles, plaza, shadow once, one reading, taken without clouds
(`fps3d_quick_clouds.json`); no reading with clouds on. Seen in still pictures only: the clouds were not
watched moving, and the sound was not heard. A live page logged no error. The door lantern sits at the middle
of a building's south face whatever its door; a pier's torch throws its square on the water under the pier.
Gate passes; 7 tests passed. Not reviewed by QA.

Still not brought over from the 2D view: building crews stopping and boats coming home in a squall (this
view has neither), the gun salute and the other sounds tied to events, lights that go out late in the night.

### The sound did not start on a click (Daniel, 2026-12-16: "I'm hearing no sounds yet")

Found by test: in the 3D page a mouse press left the sound waiting; only a key press woke it. The sound
module listened for the press on the window after the page's own handlers, and the camera's handler took it.
It now listens for any of the browser's signs of a person (press, release, click, touch, key) before the
page's handlers, and the 3D view's top line says "♪ clic para oír" while the sound waits and "♪ en silencio"
when muted, as the 2D view does. Tested in a hidden browser: waiting before a click, on after it, in the 3D
page; the 2D page still goes from waiting to on. The sound itself was still not heard by anyone: the test
reads the audio engine's state, not the speakers.

### After studio QA of the four weather batches (`docs/reviews/2026-12-16_studio-qa_vista3d-weather.md`: ship with fixes)

QA drove the view and read values out of the page. It confirmed that rain and night fall at the same moments
as the 2D view (no difference at 27 moments of the day), that heavy rain costs about 1 ms a frame, and found
no regression. Fixed here:

- **Inns, taverns and warehouses had no door lantern** (they are drawn as plain houses, and the lantern was
  only given to buildings with a shape of their own). They have one now.
- **Lit houses were 27%, not six in ten**: a house with someone home and no window on the street (a narrow
  or balconied front) showed nothing. It now shows a lantern by its door. `31_qa_night_plaza_more_lights.jpg`,
  `31_qa_night_city.jpg`.
- **From high up the rain was a leaning column over part of the town.** It now covers the picture at any
  height and is never taller than 40 tiles. `31_qa_rain_whole_city.jpg`.
- **A squall started in a third of a second.** It builds and dies over about 2.5 s in the view, so the
  streets empty one by one.
- **Splashes glowed white at night**: dimmed, and the streaks with them.
- **Cloud shadows showed through the haze on the far sea**: they are laid under the haze now.
- **Trees broke up in a gust**: the lean is a third of what it was.
- **A pause at night flashed to midday**: a pause keeps its hour.
- **Sound, faint**: the level is 1.0 here (0.6 in the 2D view, which has music over it), and the market is
  where the stalls stand, so the plaza hears it.
- **Two fixed shots of the water differed**: glints keep the same places on every load and a fixed shot has
  a fixed wind. Two harbour shots differed in 328 pixels before the wind was fixed (37,623 before); not
  compared again after it.

Correction: the frame reading recorded above as "taken without clouds" had clouds on at low strength.

Not done: the 1586 layer still freezes for about half a second on a turn that redraws the map (not known
whether this work caused it); townsfolk still vanish where they stand; light pools are hard-edged squares;
the cloud picture repeats every 320 tiles. For Daniel to rule on: the night lasting about 3.4 s of a 12 s
turn, how many windows light, splash size and glint count, how dark the clouds are, the rainy light barely
changing sea and fields from afar, the sound's level. Nobody has yet listened to the sound or watched a
visible window. These fixes were not re-checked by QA, and no frame reading was taken after them.

### The freeze when the map is redrawn (Daniel, 2026-12-16: "very material, review")

Measured in a live page on the 1586 layer by redrawing the map on demand and timing each part and the
longest gap between two frames. Before: the redraw took about 650 ms, of which the ground was 500 to 620 ms
and the buildings under 100; the longest gap was 730 to 920 ms. The ground is one mesh of 173,250 tiles and
was rebuilt slowly: each tile's code was worked out again several times, each tile's colour was parsed and
shaded anew, and the mesh was gathered in growing lists.

Changed: the tile codes are worked out once a map; a colour and its shade are worked out once, not once a
tile; the mesh is written straight into buffers of the right size; and the work is spread over three frames
(tiles and paths, then the ground, then the buildings). After: the ground takes 140 to 360 ms and the longest
gap is 210 to 470 ms, the lower figures once the page has run a while (eight redraws in a row, three times).
The freeze is about a third to a half of what it was; it is not gone. What is left is the ground mesh itself
and drawing the city's shadow again.

Whether the weather work caused the freeze: no. The ground build was the cost, and it dates from step 2.1.
The picture after the change was looked at (plaza, harbour, whole city) and is as before. Readings are from
a hidden browser on a machine that was busy; they moved by a factor of two between runs.

### After Daniel watched a live run (2026-12-16): changed tiles only, trees, the backs of houses, music

Daniel, watching the 1586 layer: "rebuild only the tiles that changed"; "I do not yet see trees moving";
"houses have bare backs ie no windows or nothing look weird"; "no spanish music"; the sounds of animals,
waves and wind are good and the lighting "seems ok".

- **Changed tiles only.** A redraw of the same map now works out each tile's height and colour, compares
  them with the last build, and writes only the tiles whose colour changed into the mesh that is there. If
  any tile's height changed the mesh is built anew, as before (`?fullground=1` forces that). Measured as
  above, eight redraws in a row: the ground step takes 26 to 44 ms (it was 140 to 360) and the longest gap
  between two frames is 45 to 97 ms (it was 210 to 470), with one reading of 190. Checked in the page:
  with every tile marked as changed, and then one tile in 97, the colours written are byte for byte those
  of a full build (2,149,968 bytes, none differ). The redraws timed had no changed tile, because the map
  had not changed between them; a redraw with changed tiles was not timed in a live run.
- **Trees.** They leaned with the wind but swung by a quarter of a small lean, which nobody could see. They
  now swing about the lean: `weather.movers.sway` and `sway_wind`. Not seen moving by anyone but in the
  code's own figures: a ceiba's crown moves about a tenth of a tile each way in a light wind.
- **The backs of houses.** An ordinary house had its door, windows and balcony on the street front only.
  The back and the two ends now have framed windows, on both floors of a two-storey house; none on a wall
  its wing stands against. Where someone is home about half of them are lit at night, and their light falls
  outside that wall. `32_backs_day.jpg`, `33_backs_night.jpg` (new fixed view `back`: the plaza from behind).
  The city's boxes go from 11,627 to 21,423 on this map.
- **Music.** The 3D page now plays the town's music as the 2D page does (`static/music.js`, with its rests;
  `?music=0` for none; `m` mutes all sound). The music's own wake on a click had the fault the ambience had
  and has the same repair. Read from Daniel's words as "there is no music here"; if he meant he wants none,
  `MUSIC` is one line. Nobody has listened to it in the 3D page yet.

Frame time with the added windows (`fps3d_quick_backs.json`, one reading, plaza, shadow drawn once):
11.2 ms, against 10.8 before.

### Step 2.6, first cut: the concept picture's palette into the data (not approved)

The approved concept picture and our plaza view in the dry light were compared by material: pixels sorted
by hue, saturation and brightness, and the median of the brighter half of each kind taken.

| | concept | ours before | ours after |
|---|---|---|---|
| tile roof, lit | `#a8552b` | `#8f4122` | `#a04d22` |
| plaza and street, lit | `#c6b185` | `#b5ab8a` | `#c4b183` |
| a block's plot | `#a08152` | `#8b703e` | `#9c7740` |
| leaves, lit | `#578339` | `#386e2d` | not measured after |

Nine colours in `studio/voxels.json` were moved by the ratio between the two, so that under our own light
they land near the picture's: the tile roof, the street, plaza, market and plot ground, the leaves, the ochre
and the rose wall. The list, old and new, is in `concept.palette_taken`. White and blue walls, thatch, sea,
wood, stone, landmarks, the wall, the harbour and people were not moved. `34_palette_before.jpg`,
`35_palette_after.jpg`, `36_palette_after_city.jpg`.

Not done: the contact sheet was not rendered again; studio QA has not seen this; the rainy light and the
night were not looked at with the new colours; the ochre and rose walls were moved by eye from two rough
samples, not by a measured ratio. The colours are approved only on Daniel's word.

### Warm crisp shadows (Daniel, 2026-12-16: "start on warm crisp shadows"); the palette and step 2.4 approved

Daniel approved the palette and step 2.4 in session the same day. Studio QA's note on the palette, which came
after: `docs/reviews/2026-12-16_studio-qa_vista3d-palette.md` (ship with fixes; advice for follow-up). Its
largest finding is that the shade, not the palette, is what most separates the view from the concept: our
shadow on the plaza was a green grey, the concept's a warm grey.

What was wrong, as found:
- **The shadows could not be seen.** The sun stood behind the eye, so each shadow fell behind the thing that
  cast it. `light.sun_dir` now puts the sun behind the town and to the right: shadows fall toward the eye and
  to its left, as in the concept. The street fronts, with their doors and balconies, are now on the shaded
  side, as the concept's are.
- **They were a blur.** The shadow's picture was 4096 texels across the whole map and its sea, softened. It is
  now 8192 (`light.shadows.map`; the machine's limit caps it), spent on the built town alone (`fit`, `pad`),
  with a sharp edge (`radius`).
- **They were green-grey.** The light the sky throws down took the sky's own blue. It has a colour of its own
  now, `sky_light`, a warm grey in the dry season. The patch under a person's feet is a warm brown to match.
- The dry light is a stronger sun and a weaker sky: `sun_power` 2.2 to 2.9, `sky_power` 1.1 to 0.88.

Measured on the plaza picture (one patch of shadow under the tree, one of lit ground beside it):

| | shadow | lit ground | shadow as a share of lit (r, g, b) |
|---|---|---|---|
| concept (QA's figures) | `#69675b` | `#c8b48c` | about 0.56 |
| ours, sun moved, sky still blue | `#4a5549` | `#cfb889` | 0.36, 0.46, 0.53 |
| ours, as committed | `#695b44` | `#d2b482` | 0.50, 0.51, 0.52 |

`37_shadows_before.jpg`, `38_shadows_after.jpg`; `39_shadows_views.jpg` is the whole city, close, the street,
from behind, a squall and the night with the new light. Frame time, one reading on an integrated chip while
the machine was busy with other renders (`fps3d_quick_shadows.json`): 13.0 ms with the shadow drawn once,
12.3 ms with no shadows.

Not done, and what to know:
- Nobody has seen the 8192 shadow on a real graphics chip: every picture here is drawn in software, and the
  shot tool now asks for 4096 (`smap=4096`) because 8192 was too slow to draw that way, so a shot's edges are a
  little softer than the live view's. `?smap=4096` and `?sfit=0` give the old size and spread, `?soft=1` the
  old blur, `?sun=x,y,z` another sun.
- The lit plaza is a little brighter and yellower than the concept's (`#d2b482` against `#c8b48c`); QA's other
  palette findings (the street darker than the concept's, the plot greyer, plaza against beach sand, leaves
  against garden ground, white walls cooler) are not acted on.
- The rainy light keeps the sky's own colour for its shade; the night was looked at in one picture.
- The contact sheet was not rendered again with the new light. Not through QA.
- The changed dry light is approved only on Daniel's word; he asked for it and has not seen it.
