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
and eight pairs or groups that cannot be told apart. Nothing else in the note is fixed yet.
