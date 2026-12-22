# Studio QA: Vista 3D, the follow camera (B5), the kit's leftovers (B4), light and weather (B7) with the Cross of Burgundy

*2026-12-18. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: three commits on `vista-3d-camera`, reviewed at HEAD `fa70096`: `30fbe77` (B5, the follow camera keeps the speaker in sight), `ff5ee37` (B4, shared sides; ruins, works and burnt houses take after their building), `4432a62` (B7, sunset, wet roofs, the dry-to-rainy ease; the Cross of Burgundy on the ships). The builder's account (`docs/shots/vista3d/2026-12-18/README.md`, the B5 material at the top and the sections "B4", "The Cross of Burgundy" and "B7"; pictures 01 to 07 and 09 to 11; `light_b7.json`, `sight_after_fix.json`) was read as claims to test. B6 was not redone. Filed as returned; nothing here has been fixed.*

*Standing of this note: none of the three is approved by Daniel. For all three this note is part of the gate. Approval of looks is Daniel's alone.*

**Verdict:** SHIP WITH FIXES, all three.
- **B5, the follow camera: SHIP WITH FIXES.** The line-of-sight swing works. Hidden time while settled fell to 0.6% on 1600 and 1.6% on 1586, and the longest hidden spell was 0.5 s. No swing put the eye in or near a wall. Right-drag is off while following and comes back after. One fault: every rise is kept, so the follow camera climbs a little with each swing and does not come back down. After about four minutes of play it looks steeply down on the town, where it should stand in the street (finding 1).
- **B4, the kit's leftovers: SHIP WITH FIXES.** The shared-side inset is a plain gain in the dense blocks, and the works read as houses going up in their street's colours. One fault: the burnt houses now read as sound houses (finding 3). The pale blue ruins look cleaner than the rest and need Daniel's eye (finding 4). The cathedral's north side is a street on the map, as the builder says.
- **B7, light and weather, and the flag: SHIP WITH FIXES.** The evening light is warm and the long shadows at 0.77 are good. The wet roofs are believable in full rain. Three faults:
  - (1) The six sunset steps are visible jumps. At 12 s a turn they come four times a second (finding 2).
  - (2) In live play the town is never wetter than the rain, so the drying after a squall is never seen (finding 5).
  - (3) The patache and the balandra fly no flag at all, so "every ship" does not hold (finding 6).

**First three follow-ups:** (1) the follow camera's height: bring it back to `camera.height` on each new speaker, or let a rise wear off (finding 1); (2) the sunset jumps: many more steps, or the sun moving every frame over the 1.3 s it takes (finding 2); (3) the burnt houses' look, and the flags on the patache and the balandra (findings 3 and 6).

## What was reviewed, and how

- **The builder's pictures:** 01 to 07 and 09 to 11, each at full size, and the two JSON files.
- **My own servers:** two from this worktree at HEAD, offline brain, real map, seed 1700: port 5010 (1600 layer) and port 5011 (1586 layer). I used them so that my live runs, which step turns, did not advance the shared servers on 5000 and 5001. Those two were not touched. Mine are stopped. They wrote two run records under `logs/runs/` (`20261218_225630_s1700_1586`, `20261218_225632_s1700_1600`; git ignores them).
- **My own probe:**
  - A hidden Chrome on the real graphics chip, 1920 by 1080, driven over its debugging port.
  - The page's script at HEAD was served to that browser only, with one line added at the end: a `window.__qa` object that exposes the camera, the controls, the light, the swing and the state, so I could read them every frame. Nothing on disk or on the servers was changed.
  - Scripts and all my pictures are in `logs/qa_b4b5b7/` (git-ignored).
- **B5 runs:**
  - Follow mode, live, 12 s a turn, 240 s on each layer (`f1600_b`, `f1586_b`).
  - Three's own ray test (`window.__seen`) was read every 0.25 s.
  - Every frame of every swing was recorded: the eye's place, its angle round the person, and its clearance from every box of the city.
  - Pictures were taken at the start of each swing, 0.4 s in and 1.3 s in.
  - A first pair of runs (`f1600_a`, `f1586_a`) had two browsers at once on one chip. Both lost the page's hooks after about 150 s, so I ran one browser at a time after that. `f1600_a` kept its eight swing pictures, and I used them.
  - Right-drag, shift+left-drag and left-drag with the mouse events of the browser itself, while following and after `c`, `0` and `f` (`pan.mjs`).
- **B4:**
  - Fixed pictures (`shot=plaza&at=...`) of the plaza, three of the densest terrace blocks on 1600 (found from the map: the patches with the most shared sides), a burnt street, a street of ruins, a street of works, and a wide view on 1586.
  - Each 1600 picture was taken twice: with `kit.shared_inset` as it is (0.3), and swapped to 0.18 in the browser only, which puts every house back.
  - The 1586 pictures were also taken with the page's script from before B4 (`ff5ee37^`), for the same game state.
  - The burnt houses were found by projecting each staged plot onto the picture (`b4/r_burnt_labelled.jpg`).
  - The narrowest house after the inset was computed for every building on both maps.
- **B7:**
  - The plaza at `day=` 0.40 and either side of three sunset steps (0.6567/0.6607, 0.698/0.702, 0.7461/0.7501), with a control pair inside one step (0.705/0.715).
  - The light was read from `window.__light()` for each picture.
  - A live run of 150 s at 12 s a turn on 1600, recording every frame's hour, sun step, rain and wetness (`b7/lightlive.json`).
  - Wet: the close plaza and a dense block, in the rainy light at `rain=0`, `0.5` and `1`.
- **The Cross:** close pictures of the placed galleon at anchor (175, 294), the patache and the balandra (178, 302 and 180, 310) and the galleon at (287, 327); the harbour at city distance.
- **Code read:** the diffs of `static/vista3d/main.js` and `studio/voxels.json` in the three commits; `pickFollowed` and `updateFollow`; `boatModel`; `rainAt` and `updateWeather`; `nightAt`.

## The checklist asked for

| Question | Answer |
|---|---|
| The follow camera keeps a speaker in sight when a building is between | **PASS.** Settled samples hidden: 4 of 705 on 1600 (0.6%), 12 of 739 on 1586 (1.6%); longest hidden 0.25 s and 0.5 s; no "crowded" eye in a settled sample. The builder gives 0.2% and 1.3%; the order is the same. In every swing picture the person is in view 1.3 s after the start, but see finding 8 |
| It swings smoothly and not into walls | **PASS.** 8 swings recorded frame by frame: 0.9 s each, smoothstep. Least clearance from any box during a swing: 1.74 tiles; no frame with the eye inside a box. The largest step between two frames (9.7°) came on a frame that took 81 ms: a dropped frame, not a jump in the path |
| Right-drag stays off while following, and comes back after | **PASS.** While following, a right-drag of 400 by 250 px and a shift+left-drag left the target exactly where it was (`enablePan` false). Left-drag still turns the view (45° to −59°), and no swing starts during it. After `c`, `0` or `f`, `enablePan` is true and a right-drag moves the target. But the help line still offers "clic derecho: mover" while following (finding 7) |
| Houses on shared sides stand clear without gaps that read as wrong | **PASS.** In the dense blocks the near roof no longer runs into the far one at another angle; a strip of wall shows between them. No house is thinned below 0.64 tiles on either map (14 houses at 0.64 on 1600, 17 on 1586; none at 0.4) |
| Ruins, works and burnt houses read as their building | **Works PASS. Ruins PASS, with a question for Daniel (finding 4). Burnt houses FAIL** (finding 3) |
| Sunset shadows long and in step with the sun | **PASS.** Shadow and shading come from the same light at the same moment; at 0.77 the shadows reach across the square from the west |
| No popping between the 6 steps | **FAIL** (finding 2) |
| Wet roofs believable, and drying | **Believable: PASS** in a fixed picture at full rain. **Drying: FAIL** in live play (finding 5) |
| The Cross of Burgundy on every ship, red saltire on white, readable | **FAIL** for "every ship" (finding 6). Readable at the follow camera's distance; at the harbour's city distance it is a pink speck (finding 9) |

## Findings, in order of weight

**1. FAULT (B5). The follow camera climbs with every rise and never comes back down.**
- **What I measured.** The eye's height at the start and end of each swing on 1600 (`f1600_b/swing_frames.json`):

  | Swing | Turn | Rise | Eye height, start to end |
  |---|---|---|---|
  | 1 | 0° | 10° | 5.48 to 7.12 |
  | 2 | 25° | 10° | 7.12 to 8.56 |
  | 3 | 0° | 10° | 8.56 to 9.75 |
  | 4 | 75° | 0° | stays at 9.76 |

  The eye stands 11 tiles from the person, so that is a climb from 26° above the street to about 56°, in about four minutes of play (turns 27 to 48 at 12 s a turn). On 1586 it went 5.48 to 7.12 in the same time.
- **The pictures.** `f1600_b/creep_t01_t06_t11_t15.jpg`:
  - upper left (turn 27): the street view as approved;
  - the other three (turns 35, 42 and 48): looking steeply down on the paving and the fields.
- **Why, from the code.**
  - `pickFollowed` sets the street height (`camera.height`) only on the first cut. Each later speaker is reached by a glide, which keeps the eye's direction as it was.
  - `keepInSight` sorts its tries by cost, a turn's degrees against 1.5 times a rise's. So a 10° rise (cost 15) is tried before the smallest turn (25°). Five of my eight recorded swings were rises.
  - Rises add up, and nothing takes them back. The limit is a polar angle of 0.2 rad (about 11° from straight down), which about five more rises reach.
  - Only pressing `c` twice brings the street view back.
- **What it breaks.** The builder's own claim that "the street view is kept where it can be", and the approved follow camera (plan step 2.5: "the eye goes down to the street").
- **For the builder:**
  - ease the height back to `camera.height` after a swing, or at each new speaker;
  - or prefer turns to rises;
  - or both.

**2. FAULT (B7). Each of the six sunset steps is a jump of the whole picture's light and shadow, and at the stream's pace they come four times a second.**
- **What I measured.** Pairs of fixed pictures 0.004 of a day apart, either side of a step, against a control pair inside one step:

  | Pair (`day=`) | Pixels changed by more than 10 levels | By more than 25 |
  |---|---|---|
  | 0.6567 / 0.6607 (step 1 to 2) | 36% | 12% |
  | 0.698 / 0.702 (step 3 to 4) | 66% | 14% |
  | 0.7461 / 0.7501 (step 5 to 6) | 45% | 12% |
  | 0.705 / 0.715 (inside step 4, the control) | 0% | 0% |

- **The picture.** `b7/pair_0.698_0.702.jpg`:
  - at 0.698 (left) the stalls' shadows lie behind them, short;
  - at 0.702 (right) they reach long to the right;
  - the cathedral's front goes from lit to shaded, all in one frame.
- **Live, at 12 s a turn.** From `b7/lightlive.json`, the six steps fall between 0.632 and 0.752 of the day, 0.23 to 0.34 s apart, every turn: a flicker of shadows across the whole town once every 12 s.
- **Why.**
  - The sun turns 9.5° to 12.1° at each step, computed from `light.sun_dir` and `light.sunset.dir` as the code mixes them.
  - `placeSun` sets the light's direction only at a step, so the shading of every wall jumps with the shadow.
  - Only the colour and the strength ease smoothly.
- **The builder's evidence.** Picture 09 shows single moments (0.40, 0.66, 0.72, 0.77), which cannot show a jump between them.
- **For the builder:** many more steps, or the sun and its shadow redrawn every frame over the 1.3 s the evening takes at 12 s a turn. The cost should be measured: the builder's figures are for 6 redraws an evening.

**3. FAULT (B4). The burnt houses of 1586 now read as sound houses.**
- **The pictures.**
  - `b4/pair_r_burnt.jpg` (before B4 on the left, after on the right, same game, same view).
  - `b4/r_burnt_labelled.jpg`, which names each staged plot.
  - The burnt `casona` (centre) was grey walls under a charred roof. Now it is a warm ochre house with a flat brown roof.
  - The burnt `casa_esquina` behind it went from grey to rose-brown, and the burnt `casa_alta` on the right from grey to ochre-brown.
  - At the stream's distance, all three look like sound houses whose roofs happen to be brown.
- **Why.** `kit.scorched.soot` = 0.45 takes an ochre or rose wall less than half way to soot, and an ochre wall that far reads as a darker ochre, not as fire.
- **What it breaks.**
  - The purpose of the burnt stage, and Daniel's ruling of 2026-12-15 recorded in `kit.scorched.about` ("they looked like three small sound houses").
  - Checklist F3 by analogy: a viewer cannot tell the 1586 fire from an ordinary street.
- **For the builder:** a larger soot share for burnt houses, or soot in patches and smoke marks over the openings, as the ruins have. Before and after pictures for Daniel.

**4. FOR DANIEL (B4). The pale blue ruins read cleaner than the others.**
- **The pictures.** `b4/r_ruins.jpg`, centre left: the broken walls of a pale blue house, plainly blue, with grime only near the top. `b4/pair_r_ruins.jpg`: before B4 they were grey.
- **How the others read.** The ochre and khaki ruins of the same street read burnt.
- **Why.** `props.ruin.burn.was` = 0.35 is not enough on the palest colours.
- **For Daniel.** He turned down "too clean to be ruins" on 2026-12-17. Whether this passes is his call.

**5. FAULT (B7). In live play the town is never wetter than the rain, so no drying is ever seen.**
- **What I measured.** Six squalls in 150 s on 1600, from `b7/lightlive.json`:
  - Wetness never exceeded the rain's strength by more than 0.031.
  - Peak wetness was 0.04 to 0.47, against peak rain of 0.20 to 0.67.
  - When the rain fell below 0.05, the wetness was 0.05 or less every time.
  - When the rain passed 0.5, the wetness was only 0.19 to 0.29.
- **So, in play:**
  - The roofs darken by at most about 14% (0.47 times `weather.wet.roof` 0.3).
  - They are wettest after the rain is already past its peak.
  - They are dry the moment the rain stops.
- **Why.** `WET` eases toward the rain over `wet_s` (2 s), which is slower than a squall builds. It then falls as `max(RAIN, WET − dt/dry_s)`, so it can only fall to the rain, never stay above it.
- **What it breaks.** The claim "it wets in about 2 s as a squall builds and dries at an eighth a second after it". In a fixed picture with `rain=1` the look is right: `b7/pair_wet_roofs.jpg` shows roofs a deeper, wet red, with a mean light of 57.6 dry against 48.3 wet.
- **For the builder:** wet faster than the squall builds, and let the wetness outlast the rain. Then watch it live, not with `rain=` forced: forced rain sets `WET` equal to `RAIN` and hides both behaviours.

**6. FAULT (the Cross). The patache and the balandra fly no flag at all.**
- **The picture.** `flag/f_patache_balandra.jpg`, upper right: the patache at her pier, with both masts bare.
- **The code.** `boatModel` draws a flag only in its galleon branch (`galeon`, `galeon_anclado`, `barco_pirata`). The patache and balandra branch has none.
- **What it leaves out.** On the 1600 map that is four placed ships: patache at (178, 302) and (224, 360), balandra at (180, 310) and (24, 220). It also leaves out the patache that sails in (`ship=2`).
- **What it breaks.** The README's "every ship of the 3D view (placed or sailing in) now flies the red saltire", and Daniel's "need cross burgundy everywhere". It is not a regression: those two never flew one in 3D.

**7. MINOR (B5). The help line still says "clic derecho: mover" while following**, where right-drag now does nothing (`static/vista3d.html`, `#help`; read in `pan.mjs`, every step). A viewer who reads it and tries will think the page is broken.

**8. OBSERVATION (B5). A swing clears the line for the moment, not for the walk.**
- **The pictures.** `f1600_a/strips_3_7.jpg`, rows 1 and 2. Madereros del Río is behind a roof at the start of a swing and still behind a roof 1.3 s later, at dusk. A second swing then finds him.
- **How long.** About 2 to 3 s hidden in all, with the bubble pointing at the roof.
- **Why.** He was walking, and the swing chose the view for where he stood.
- **How rare.** In my two full runs this kind of thing stayed under the 0.5 s longest hidden spell, so it is rare.

**9. OBSERVATION (the Cross). The saltire reads close and is lost at the harbour's distance.**
- **Close.** At the follow camera's distance the flag is a stepped red cross on white and reads as Burgundy: `flag/f_galeon.jpg` (top centre) and `flag/f_anclado.jpg` (centre).
- **At city distance.** At 34 tiles (`flag/crop_city_harbour.jpg`, upper right) it is a pinkish speck of about 15 px. A viewer of the city view will not see the cross.
- **The red.** `#b3262b` in the shade reads close to maroon.

**10. OBSERVATION (B4). The shared-side gain is small at the plaza camera and real in the dense blocks.**
- **How much changes.** Pixels changed by the inset:
  - 0.8% on the plaza view (`b4/pair_plaza.jpg`), as the builder says;
  - 7% to 10.5% in the three densest blocks (`b4/pair_d1n.jpg`, `pair_d1f.jpg`, `pair_d2n.jpg`, `pair_d3n.jpg`).
- **What it fixes.** `b4/crop_d1n.jpg` (left, before): two roofs run into each other at different angles, centre. That is checklist A1's own example of a fail. After (right), each roof stands clear.
- **The cathedral's north side.** I confirm from the map that the four houses' plots end at row 289 and the cathedral's starts at 290: one empty row of tiles, a street on the map, as the builder says.

**11. OBSERVATION (B5). Frame rate in follow mode on 1600.**
- My hidden Chrome, alone on the chip, read 47 fps at the end of the 1600 follow run, and 60 on 1586.
- One swing frame took 81 ms.
- The builder measured 60 fps. I did not look into it further.

**12. OBSERVATION (not this work, seen in every picture).** Bright flat green cubes stand in streets and on the plaza's edge, for example `b4/r_wide.jpg` lower left and centre, and the builder's 03 and 09, lower left. A viewer can read them as placeholders (checklist F2). They predate these commits.

## The builder's claims, as tested

| Claim | Judged |
|---|---|
| B5: hidden 0.2% on 1600 and 1.3% on 1586 after; longest 0.25 s | **Holds in kind**: 0.6% and 1.6%, longest 0.25 s and 0.5 s |
| B5: "a degree of rise costs one and a half of turn, so the street view is kept where it can be" | **Does not hold**: a 10° rise is the cheapest try, and rises add up (finding 1) |
| B5: room round the eye; never ends a swing by a building | **Holds**: least clearance 1.74 tiles in any swing frame |
| B5: right-drag does nothing while following | **Holds** (and shift+left-drag too) |
| B4: no plot one tile wide between two neighbours; nothing thin | **Holds**: narrowest 0.64 tiles on both maps |
| B4: roofs that met now stand apart | **Holds** in the dense blocks; small at the plaza |
| B4: a burnt street is the same street | **Holds for the colours, and the burnt houses then read as sound** (finding 3) |
| B4: the cathedral's neighbours stand across a 1.3-tile street on the map | **Holds** |
| B7: shadow drawn again in 6 steps; cost 99% of frames at 17.1 ms | Cost not re-measured. **The 6 steps are visible** (finding 2) |
| B7: the season's light changes at a turn's start, in the dark | **Holds**: the sun's step goes back to 0 at day 0.000, with the night full |
| B7: wets in about 2 s, dries at an eighth a second after | **Does not hold in play** (finding 5) |
| Cross: every ship flies the red saltire on white | **Does not hold** for the patache and the balandra (finding 6) |

## The checklist (`studio/crew/qc.md`), where it carries over

- **A1:** PASS in the dense blocks after B4, where it failed before (finding 10). **A2:** the cathedral's north row is the map's, not the kit's.
- **A4:** PASS by day. At each sunset step every building's lit side changes at once (finding 2).
- **E3 and G3:** the bubble pointing at a roof is now rare in follow mode (finding 8).
- **E4 and G4:** no labels overlapping and nothing over an edge, in the follow pictures I opened.
- **F3:** the burnt houses no longer read as the fire's (finding 3).
- **G1:** "clic derecho: mover" is Spanish, but wrong while following (finding 7).
- No error text or missing images in any picture; the page logged no errors in any of my runs.
