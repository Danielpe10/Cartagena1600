# Studio QA: the city's animals in blocks (Vista 3D, plan E)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`). Branch `vista-3d-h` at `6ced96b` plus the uncommitted animals work: `makeDog` … `makeGuala`, `spawnAnimals` and `updateAnimals` in `static/vista3d/main.js` (lines 2609–2827), and the `animals` block in `studio/voxels.json`. I judged it against `logs/animals/qa/concept_animals.jpg` and the `approved_for` text of `concept_animals`. I looked at all 22 of the builder's pictures in `logs/animals/qa/`. I also took my own on the running server (port 5003), which serves this worktree's `main.js` byte for byte (same md5). My script is `logs/qa_animals/qa_shots.mjs`, my pictures are in `logs/qa_animals/shots/` and my enlarged crops are in `logs/qa_animals/`. Nothing was fixed.*

**VERDICT: SHIP WITH FIXES (1, 2)** (in the caller's terms: PASS WITH NOTES).
- **What works:** every kind has the concept's two or three main colours, and the sizes against the 0.9-tile person are right. Daniel's fixes are in: the lying dog is a mongrel in the street dog's colours, the pelican flies in the gull's pose, and there are two vultures, the grey-headed zopilote and the red-headed guala soaring. Birds and chickens do go in at night.
- **Fix 1 (must), the flying birds:** gulls and pelicans in flight read as toy aeroplanes and floating planks.
- **Fix 2 (must), no contact shadows:** no animal has a contact shadow, so on the stream everything looks pasted onto the ground, and the low pelicans look as if they lie on the water.
- **Fixes 3–6 (should):** shape and placement faults.
- **Fixes 7–11 (minor).**

## What I checked
- **Each kind against the concept, close up:** the builder's pictures. I enlarged the doubtful spots: the dogs on the quay, the lying dog in the plaza, the gull by the crate, the gull at the caravel's sail.
- **The stream distance:** `wide_harbour`, `wide_plaza`, `wide_matadero`, `wide_yard`.
- **Night:** my own pictures at `day=0.95` and `day=0.03`, with `window.__animals()` counting what is hidden.
- **The slaughterhouse roof:** my `roof_mid.jpg`, to settle a vulture that seemed to stand past the roof's edge.
- **Sizes:** from the builders' numbers against `makeFigure`. A person's legs are 0.40 h, so on a 0.9 person the hip is at 0.36 and the knee at about 0.18.
- **The code, for behaviour a still cannot show:** placement, walking, flight circles, hiding, the random draws, frame cost.
- **What is in the city:** 113 animals.

  | Kind | Count |
  |---|---|
  | dogs | 14 (4 lying) |
  | hens and roosters | 24 |
  | chicks | 12 |
  | pigs | 6 |
  | donkeys | 4 |
  | gulls | 15 (10 flying) |
  | pelicans | 7 (4 flying) |
  | zopilotes | 9 (5 on the roof) |
  | gualas | 3 |

## Each kind against the approved picture
| Kind | Result |
|---|---|
| Street dog | PASS. Lean and yellow, with a darker saddle, dark nose and dark ears (`dog.jpg`). The back is at 0.34 against a hip of 0.36. |
| Lying dog | PASS (fix: a mongrel in the street dog's colours, `coats[0]`). At stream distance it is a small yellow loaf with a dark saddle (`wide_plaza.jpg`, lower centre). It still reads as a dog, just. See fixes 5 and 10. |
| Rooster | PASS with a note: red, with a green tail and a red comb. See fix 9. |
| Hens, chicks | PASS. Brown hens with red combs and yellow beaks; yellow chicks. The hens' tops are at 0.15, their heads at 0.23, about the knee. |
| Donkey | PASS with notes. Grey, pale muzzle, long ears, dark mane, wooden pack saddle with pegs, two jars. The back is at 0.55–0.60, about the chest. See fixes 4 and 11. |
| Pig | PASS. Small, black, pink snout, to the knee (`pig.jpg`). |
| Pelican, standing | PASS. Brown body, pale head and neck, long bill and pouch (`pelican_still.jpg`). |
| Pelican, flying | The approved fix is done: wings spread, neck drawn in, no feet. The span of 1.6 is about two people (1.8). But see fix 1. |
| Gull, standing | PASS. White, grey back, black tail tip, yellow bill, orange legs. |
| Gull, flying | **FAIL**, fix 1. |
| Zopilote | Colours PASS: black, grey-black bare head, pale bill. The outline does not read as a hunched bird: fix 3. |
| Guala | PASS. Red head, dark wings raised in a shallow V, soaring high over the slaughterhouse (`close_guala_fly.jpg`). |

## Checklist (as it applies to animals)
- **A6 / E2 (nothing floats, sinks or stands where it should not): FAIL.**
  - Fix 3: the vulture's body hangs 0.05 above its legs.
  - Fix 5: dogs and gulls press into crates.
  - Fix 6: flying birds circle through ships' rigging.
  - Fix 10: small gaps under the lying dog and the standing pelican.
  - Nothing walks into a building: a walker steps only to a walkable 4-neighbour tile, with ±0.15 of jitter.
- **E1-like (scale against people): PASS.** The figures are in the table above.
- **E3 (in front of or behind): PASS.** I found no fault. The bird that seems to stand off the back of the slaughterhouse roof in `wide_matadero.jpg` is a ground vulture behind the building: my `roof_mid.jpg` shows it on the grass, and `__animals` gives 5 at y 1.75 and 4 at y 0.
- **F2: PASS.**
- **F3 (nothing modern): FAIL**, fix 1.
- **Night: PASS** (my pictures; the builder's `wide_night.jpg` does not show it, see the observations).
  - At `day=0.95`: all 24 hens, 12 chicks, 15 gulls, 7 pelicans, 9 zopilotes and 3 gualas are hidden.
  - Dogs and pigs stay out, which is as the data says.
  - Donkeys go in with their men: 2 of 4 at 0.95.
  - At `day=0.03` it is the same.

## Fixes
**1. (must) Flying gulls read as toy aeroplanes; flying pelicans read as planks.**
- **What the code builds** (`makeGull` line 2675, `makePelican` line 2681, `wingPair` line 2670):
  - each wing is one straight flat board of one chord, with a black tip;
  - the gull also has a separate flat tailplane (`0.08 × 0.02 × 0.06` at z −0.13);
  - while gliding (`beat` 0.05) the wings are dead level.
- **What it looks like from the stream camera, which always looks down:** a fuselage, straight wings and a tailplane: a cross.
  - `close_pelican_fly.jpg`, lower left: a white toy plane.
  - `wide_harbour.jpg`, right, at the bay: a gull.
  - `logs/qa_animals/h_shipgull.png`: a gull at the caravel.
  - The pelicans are uniform brown boards with a stick for a bill (`wide_harbour.jpg`, centre and lower right). Together with fix 2 they look like oars floating on the water.
- **The concept** gives the gull bent, tapering wings, and that is what reads as a bird.
- **Fix:**
  - build each wing in two pieces: an inner piece on the shoulder joint, raised about +0.25 rad, and an outer piece on its own joint at mid-span, angled about −0.3 rad, with its chord about 60% of the inner;
  - for the gull, keep the black only on the outer piece's tip;
  - drop the gull's tailplane, or make it a narrow wedge no wider than the body;
  - give the pelican the same crank, a darker trailing half and the pale head kept on the shoulders;
  - while gliding, keep the crank (a gull glides with bent wings), so a still frame never shows a flat cross.

**2. (must) No animal has a contact shadow.**
- **Why:** `beastMesh.castShadow = !SHADOW_ONCE` (line 2812). The stream runs with shadows "once" (`logs/animals/fps/fps3d_animals.json`: `"shadows": "once"`), so animals cast nothing. People have a blob each (`updateBlobs`).
- **What shows:**
  - `donkey.jpg`: the water carrier stands on his blob, while his donkey beside him has none and looks laid onto the grass;
  - `pig.jpg`, `hen.jpg`, `dog.jpg`, `zopilote.jpg`: the same;
  - over the water it is worse: the pelicans at 1.2–1.5 have no shadow below them, so nothing says they fly.
- **Fix:** put every ground animal into the blob pass, with a blob sized to its body (about 0.5 tile for the donkey, 0.35 for a dog or pig, 0.15 for a hen). Give each flying bird a faint, smaller blob on the surface below it. A flat dark part at y 0.005 in the animals' own instanced mesh would also do.

**3. (should) The zopilote floats on stilts and reads as an open black box.**
- **The legs do not meet the body** (`makeZopilote`, lines 2687–2690). `legsOf` hangs the legs from 0.10, so they run 0–0.10, but the body hangs from 0.30 with height 0.15, so it runs 0.15–0.30. That leaves a 0.05 gap, half a leg, between the legs and the body. From a low follow camera the body hangs in the air.
- **The wings make a trough.** The folded wings are two upright slabs at x ±0.07, rising to 0.31 above a back at 0.30. From above they make a U-shaped trough with a grey barrel in front: `zopilote.jpg` and `zopilote_still.jpg` look like a black sled, not the concept's hunched bird.
- **Fix:**
  - legs 0.15 tall, or the body hung from 0.25;
  - a back plate about 0.17 wide across the shoulders at the wings' top, to close the U;
  - the ruff and head raised a little on a short neck block, so the bare grey head sits just above and in front of the shoulders (the hunch), with the bill tip one block lower (the hook).

**4. (should) The donkey's nose is in his man's back, and he walks through him when the man turns.**
- **Too close:** `donkey.behind` is 0.75, but the donkey's head and muzzle reach 0.59 in front of his centre. His nose ends about 0.16 behind the man's centre, at the man's back and jar (`donkey.jpg`: the muzzle is at the man's head).
- **Through him:** the follow (lines 2789–2790) moves the donkey straight to a point behind the man's facing. When the man turns back, that point swings to the far side of him, and the donkey walks through him.
- **Fix:**
  - `behind` 1.0–1.05;
  - when the target lies on the far side of the man (dot of facing with man-to-donkey > 0), side-step: aim 0.45 to the man's left first, or wait until he has passed.

**5. (should) Animals do not keep clear of things standing on walkable ground.**
- **Why:** `nearWalk` (line 2704) and `stepBeast` (line 2766) check only `walk[]`. Crates, stalls, barrels and cargo stand on walkable tiles.
- **What shows:**
  - `dog_still.jpg` and my `shots/dog_lying_close.jpg`: a lying dog is jammed into the cargo stack beside a stall, its hindquarters at or in the crates;
  - the gull in `gull_still.jpg` stands pressed into a crate's corner (`logs/qa_animals/gullstill.png`). `perch` takes the lowest of six tries, which keeps it off a crate's top but not out of its side.
- **Fix:**
  - accept a spawn spot or a step target only if `standsAt` at its centre and at ±0.2 on both axes is the ground (or, on a pier, the deck height);
  - for perches, test the same five points against the deck height.

**6. (should) Flying birds circle over ships, at rigging and hull height.**
- **Why:** `overWater` (line 2740) checks only that each point of the circle is a water tile, and ships stand on water. Gulls fly at 2.5–6, the height of masts and sails; pelicans at 1.2–1.5 (±0.25), the height of a hull's castle.
  - `wide_harbour.jpg`, lower left: a gull is at the caravel's sail.
  - `wide_harbour.jpg`, centre top: a gull is at the galleon's masthead.
- **The echelon is not checked either.** The pelicans' circle is checked at radius `o[2]`, but the echelon puts the fourth pelican at `o[2] + 1.5` (line 2748). The outer birds' circles are never checked and can cross a pier's crates or the quay.
- **Fix:**
  - check `overWater` at `rad + (flying − 1) × aside`;
  - keep circles away from berths (no circle point within 2 tiles of a ship or a pier's end);
  - for ships that sail in later, lift any flying bird whose tile has a ship under it to the ship's top + 0.5 while it passes. A per-tile height grid, built once, keeps that cheap.

**7. (minor) Everything goes in, or comes out, in one frame.**
- **Why:** `hidden` switches on one threshold (`DAYP` 0.84, or `RAIN` > 0.5). At dusk about 60 animals vanish together; in a squall all 17 flying birds blink out at once. Squalls were made to build "so the streets empty one by one".
- **Fix:**
  - give each animal its own threshold from its salt, spread over about 0.04 of the day;
  - let flying birds climb for a second before they are hidden.

**8. (minor) The animals draw from the crowd's random numbers.**
- **Why:** `stepBeast` uses `rand()` (lines 2767–2768), the crowd's seeded draw ("the crowd is the same every load"). The comment at line 2702 says the animals have their own draw, `brand`.
- **Effect:** animals step on wall-clock timers, so the crowd's walks now depend on the frame rate and on `?animals=`.
- **Fix:** use `brand` in `stepBeast`.

**9. (minor) The rooster can read as a mallard.**
- **Why:** his tail is one straight green column (0.05 × 0.13) standing up from his back (line 2638). In `chick.jpg`, pecking with his red head down, the green column reads as a duck's green head on a red body.
- **Fix:** a sickle tail of two or three green blocks stepping back and down, tilted about −0.5 rad. That is the concept's arched tail.

**10. (minor) Small gaps.**
- **The lying dog:**
  - its body is drawn 0.03–0.17, so it hovers 0.03 over the ground with only its forelegs touching. The `- (lying ? 0.03 : 0)` on line 2625 cuts the height from the bottom;
  - its tail sticks straight out at 0.12–0.15;
  - fix: draw the body 0–0.14 and let the tail lie on the ground (`rotation.x` about +0.9).
- **The standing pelican:** legs 0–0.12, body 0.14–0.30, a 0.02 gap. Fix: legs 0.14.

**11. (minor) The donkey's jars and halter.**
- **The jars** are plain orange boxes (0.12 × 0.2 × 0.15) and read as saddlebags. Fix: a wider belly box and a narrower neck box with the dark mouth on top, as the concept's round jars.
- **The halter** (0.11 × 0.02 × 0.03 on a 0.10 head) does not show in `donkey.jpg`. Fix: a noseband 0.03 tall and one cheek strap.

## Observations
- **Four of the builder's pictures come from an older build.**
  - `wide_night`, `wide_matadero`, `wide_yard` and the `close_*_fly` pictures were taken at 17:29–17:30:16. `main.js` and `voxels.json` were last saved at 17:30:33.
  - `wide_night.jpg` is lit exactly as midday, and its two dogs on the quay are white and grey with brown saddles. Those coats are not in the current data (compare `logs/qa_animals/h_dogs.png` with `n_dogs.png`).
  - It shows neither night nor the current dogs. My `shots/night_harbour.jpg` replaces it: at night the quay keeps a few dogs and the birds are gone.
- **"Zopilote mostly on the ground".** The data puts 5 of the 9 on the roof and 4 on the ground. If Daniel meant "on the ground" literally rather than "not soaring", swap the numbers (`roof` 3, `ground` 6). This is a data change and needs his word.
- **Fewer chickens than asked.** 9 flocks of a rooster and 2–3 hens should give 27–36; the city has 24, so some flocks found no yard (`yardBy` returns null and the flock is skipped). The pigs are 6 of 7 for the same reason.
- **Chicks wander alone.** They roam up to 2 tiles from home on their own (`wide_yard.jpg`: one chick a tile and a half from the flock). Letting them follow a hen, as the donkey follows his man, would read better.
- **The guala.** Its span of 1.4 is about 1.5 times a real turkey vulture against the 0.9 person. Its silver trailing edge sits under the wing, where the stream camera never sees it. It reads as a dark board with a red dot. This is acceptable at 9–13 high; with fix 1's crank it would read better still.
- **Frame cost: no concern.**
  - The builder's measurement: 6.6 ms a frame with and without animals; drawing 4.48 against 4.26 ms; one more draw call.
  - About 113 animals and a few hundred parts get a fresh matrix each frame, which is cheap.
  - Hidden animals are scaled to zero rather than dropped, so colours never shift.
- **Builder's pictures to retake for Daniel.** `dog_still.jpg` is framed from inside a cargo stack, and the plain `*_fly.jpg` pictures are poorly framed.

## Re-check, 2026-12-21 (same evening)
*I read the changed code (`wingPair`, `makeGull`, `makeZopilote`, `cluttered`, `beastBlobs`, `stepBeast`, `updateAnimals`) and confirmed that the server on port 5003 serves this `main.js` byte for byte. I looked at the builder's 22 pictures in `logs/animals/qa2/`. The wide and `close_*` pictures there carry an earlier time than the last save, so I judged from my own pictures where it mattered: `logs/qa_animals/qa_shots2.mjs`, with pictures in `logs/qa_animals/shots2/` and the four lying dogs in `logs/qa_animals/lying_sheet.png`.*

**VERDICT: SHIP** (in the caller's terms: PASS WITH NOTES). All eleven fixes hold; four notes remain, none blocking.

| Fix | Result |
|---|---|
| 1. Wings | **PASS.** Arm and hand are two pieces, the hand narrower (0.78 of the chord), the crank held while gliding, black only at the outer tip, and the gull's tail a narrow wedge. At stream distance the gulls read as birds (`qa2/wide_harbour.jpg`, lower left and lower centre), and so do the pelicans (`qa2/close_pelican_fly.jpg`). Seen straight from above a gliding gull is still cross-shaped (`qa2/close_gull_fly.jpg`), but the crank and the tapered hand keep it from reading as a plane. |
| 2. Contact shadows | **PASS.** Every animal has a blob: the donkey, hens, chicks and vultures stand on theirs (`qa2/donkey.jpg`, `hen.jpg`, `zopilote.jpg`), and a pelican has a faint patch on the water under it, which shows it is flying (`qa2/close_pelican_fly.jpg`). The blobs cost one more instanced draw, with a matrix per animal per frame. |
| 3. Zopilote | **PASS.** Legs and body now meet: legs 0–0.15, body 0.15–0.30. The back plate closes the U, and the head stands on a short neck with the bill lower. At stream distance it is a black bird with a pale bill (`qa2/wide_matadero.jpg`). Note 1 below. |
| 4. Donkey | **PASS.** He walks 1.05 behind, with the halter's noseband and cheek strap showing (`qa2/donkey.jpg`). The push-out to 0.8 means he goes round his man, never through him. |
| 5. Clutter | **PASS.** Tiles with crates, stalls or cargo are closed to spawning and to every step. The dog that was jammed into the cargo stack now lies on the clear tile beside it (`lying_sheet.png`, top left). The pier gull stands clear of the crate (`qa2/gull_still.jpg`). |
| 6. Birds over ships | **PASS.** The pelicans' circle is checked out to the widest bird. Flying birds lift over every boat, and moored ships count: placed ships are pushed into `boats` (line 3760). |
| 7. Going in one by one | **PASS.** My own counts: at `day=0.86`, 13 of 32 hens, 7 of 14 chicks, 5 of 10 flying gulls and 2 of 4 flying pelicans are already in. At 0.95 and 0.03 all birds and chickens are in, while dogs and pigs stay out. `qa2/wide_dusk.jpg` shows a yard half emptied. |
| 8. Own random draw | **PASS.** `stepBeast` draws only from `brand`. |
| 9. Rooster | **PASS.** The sickle tail reads as a rooster's, not a duck's head (`qa2/hen.jpg`). |
| 10. Gaps | **PASS.** The lying dog's body runs 0–0.14 with its tail on the ground (`lying_sheet.png`, bottom row). |
| 11. Jars, halter | **PASS.** The jars have a neck, shoulder and belly and read as jars; the halter shows. |
| Observations | **PASS.** 3 zopilotes on the roof and 6 on the ground. All 9 flocks are placed (32 hens and roosters, 14 chicks) and all 7 pigs. Chicks keep within a tile. |

**Notes (no fix needed to ship):**
1. **Close up, the zopilote is a horizontal black brick on grey legs** (`qa2/zopilote.jpg`). The concept's black vulture stands more upright and hunched. Tilting the body and wings nose-up about 0.3 rad would bring it closer. At stream distance it reads well enough.
2. **People can walk through a lying dog.** The people's paths do not know about the dogs. In `lying_sheet.png` (top right) a merchant stands right at one. Either keep lying dogs off the busiest tiles, or let a lying dog get up and move when a walker comes within 0.3.
3. **The ship lift may jump.** A pelican flying at 1.3 that passes a moored galleon is lifted to the top of her masts plus 0.6, about 3–4 tiles, eased over 0.4 s. A still picture cannot show it; worth watching once in the live view to see whether it reads as a hop.
4. **The builder's wide and `close_*` pictures in `qa2` are timed before the last save.** My own pictures on the current build agree with them, but the set for Daniel should be retaken from the final build.

## Fixes made after this note

After the re-check, two of its notes were taken up:
- **Note 1:** the zopilote's body now tilts nose-up from the hips (`animals.zopilote.tilt`, 0.3 rad), so it stands hunched instead of flat.
- **Note 2:** a lying dog gets up and trots off when a townsman comes within 0.7 of a tile (`animals.dog.wake`).

Still to watch live, as the re-check says: a pelican lifted over a moored galleon.
