# Studio QA: the landmarks' second cut and the block grain (Vista 3D, plan B2)

*2026-12-21. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that had not seen the work being made. Branch `vista-3d-landmarks` at `b508524` (worktree `c16-vista-3d`). Reviewed: `logs/b2/v5/cathedral.jpg`, `cathedral_flat.jpg`, `cathedral_compare.jpg`, `palace.jpg`, `aduana.jpg`, `plaza.jpg`; `logs/b2/v4/compare.jpg`; the earlier view in `logs/b2/now/plaza.jpg`. Checked against the approved concept (`art_raw/concept/landmarks_concept_1.jpg`, its crops `logs/b2/c_cathedral.jpg`, `c_palace.jpg`, `c_aduana.jpg`), against `concept_landmarks.approved_for` in `studio/voxels.json`, and against the change (`git diff origin/main...HEAD -- static/vista3d/main.js studio/voxels.json`). Working crops are in `logs/b2/qa/`. Coordinates are pixels of the 1920x1080 renders, as x range, y range. Filed as returned; nothing here has been fixed.*

Open points noted and not re-decided: the cathedral's coral (`#ecb98f`) against the 2026-12-16 ochre ruling waits for Daniel. The town hall has no concept of its own. The tower is unfinished in 1600 by history.

**VERDICT: SHIP WITH FIXES.** Fix 1 to 4 and 6 to 8 before merging. Finding 5 (the shape of the grain) can be fixed now or left for Daniel to judge live. Finding 9 is a record to correct in the same pull request.

The direction is right. All three landmarks now read as the concept's buildings at game distance:
- the cathedral: a coral nave, a stone-framed front under a stepped gable with a cross, and a scaffolded tower;
- the palace: white, with a long dark gallery over an arcade, under a hipped roof, flying the Cross of Burgundy;
- the customs house: a long ashlar warehouse with pilasters, a gable end with great doors and a lintel, and crates.

What keeps it from SHIP is the cathedral's tower and front close up, the palace's arcade, and the customs house's doors.

## Checklist

```
A1 FAIL  cathedral.jpg, round the tower: the scaffold's inner poles and plank rings pass through the
         nave's wall and roof (finding 1). The lowest coping steps of the front's gable stick out as stray
         pale blocks against the tower (finding 3).
A2 PASS  nothing hides a landmark. On the plaza the tower stands to the left of the front and the whole
         front shows (plaza.jpg 330-700, 80-330).
A3 PASS  the cathedral and the palace stand on the square's apron; the customs house on paved ground.
A4 PASS  one sun on every picture; the dry sky's lift (sky_power 1.02) brightens the shaded faces
         without turning any building against its neighbours (compare now/plaza.jpg with v5/plaza.jpg).
A5 PASS  one family: the same tile courses, the same block size. The coral cathedral is told apart from
         the rose houses by its grey-beige trim, as intended.
A6 PASS  nothing floats; the scaffold poles stand on the ground; the crates sit on the ground.
B1 PASS  (ground not changed by this work) square, streets and blocks are distinct on plaza.jpg.
B2-B6, C N/A  not in these pictures and not touched by the change.
D1 PASS  the cathedral and the palace face the square and are the largest things on it.
D2 PASS  open centre, fountain, stalls to the east and south.
D3 PASS
E1 PASS  the figures on plaza.jpg stand about a door's height.
E2, E3 PASS
F1, G N/A  these shots have no interface.
F2 PASS  no magenta, no placeholders.
F3 PASS  the palace flies the Cross of Burgundy: a white field and a red saltire drawn in steps, with
         red at the four ends (palace.jpg 1195-1270, 115-200; qa/pal_flag.jpg). No modern flag anywhere.
```

### Grain on the right surfaces: PASS
Every colour in `light.grain.colours` was resolved and checked against every other colour in `voxels.json`. No lime wash, roof, wood, door or ground colour shares a hex with a grained one, and no hex in `main.js` matches one either. On the pictures the white and ochre houses, the palace's white, the roofs, the scaffold, the gallery, the doors and the crates are all flat; only the coral, the trim, the stone pillars and the ashlar carry the grain. The rule `body: 'stone'` also grains the city wall, the bastions and the forts (`VOX.stone`). That is in the approved list, but no picture of them was given (see the observations).

## Findings

1. **FAIL A1: the scaffold goes through the nave.**
   - Where: `cathedral.jpg`, one pole rising out of the nave roof behind the tower (1015-1035, 195-260) and another between the tower and the front gable (1290-1310, 320-420). Planks run over the roof tiles between them; close up in `qa/cat_inner_poles.jpg` and `qa/cat_tower_top.jpg`.
   - Cause: `unfinishedTop` puts a pole at all four corners, `g + pw` = 0.9 block out, and a ring of planks on all four sides. The tower stands only 0.5 block from the nave's wall (`v1 = W - tw - 0.5B` in `buildCathedral`). The inner pole and ring are therefore 0.4 block inside the nave.
   - Fix: pass `unfinishedTop` the side that touches the nave (from `near`/`tv`). On that side draw no ring, and draw no poles at its two corners (or end those poles at the eave, `He`). The other three rings then end at the outer poles.

2. **The tower's ragged top reads as battlements or as fire damage, not as building work.**
   - Where: `plaza.jpg` (330-480, 100-165); `cathedral.jpg` (810-1260, 240-470); `qa/plaza_cat.jpg`.
   - What you see: a central tooth on the back wall and the stepped runs read, at the stream's distance, as a broken crown. That is what the 1586 ruins and the wounded cathedral look like.
   - The concept's tower has a level, open top, with the scaffold rising above it (`c_cathedral.jpg` 1060-1300, 40-130). The level top and the scaffold together are what say "still going up".
   - Fix: lay the top course level all round, at most one straight run a course lower on one side. Keep the poles 2 blocks above it, as now.

3. **FAIL A1: the gable's coping pokes out against the tower.**
   - Where: `cathedral.jpg`, two light grey blocks pressed against the tower's right edge (1225-1300, 480-580; `qa/cat_inner_poles.jpg`, lower right). The same blocks show in `plaza.jpg` at the tower's right edge (480-490, 185-210).
   - Cause: `framedFront` starts both coping runs at `He`, `e` = 0.5 block outside the nave wall and 0.25 block proud of the front. On the tower's side, the gable edge behind them is hidden by the tower, so the steps read as loose blocks stuck to it.
   - Fix: on the tower's side, skip the coping steps that lie below the tower's top. Or draw them flush with the front (`u1 - 0.25B .. u1`) with no overhang to the side.

4. **The stone frame covers most of the front, so the coral front barely shows.**
   - Where: `cathedral.jpg` (1290-1590, 290-760); `plaza.jpg` (505-690, 130-310).
   - What you see: the panel is `2 * fw` = 0.72 of the front's width. The concept's frame is about 0.4 of it, with a broad coral face either side and the coral gable showing round it (`c_cathedral.jpg` 640-1160, 200-900). At plaza distance our cathedral reads as a grey-fronted church with a peach tower.
   - Fix: `fw = snapB(Math.max(3 * B, Wn * 0.21))` or near it. Keep the pilasters and cornice at the panel's edges.

5. **The grain reads as mottle, not as coursed blocks, on the pale trim.** Can be left for Daniel's live judgment.
   - Where: `cathedral.jpg`, the front panel (1290-1580, 380-760; `qa/cat_front.jpg`); `plaza.jpg`, the front panel (`qa/plaza_cat.jpg`); `v4/compare.jpg`, middle and right panels.
   - What you see: the cells are single cubes with no bond. Where neighbours draw near values they merge into blotches, which read as camouflage or damp on a light grey face. On the coral, 0.11 is about right: the face gets a living surface without dirt. The concept's stone reads as stone because its blocks are about twice as long as high and laid in courses (`c_cathedral.jpg`, the nave wall). 0.14 is too strong (`v4/compare.jpg`, third panel); 0.08 is hardly seen at game distance.
   - Fix: in `grained`, make a cell 2 blocks along the face's horizontal axis (x or z, chosen by the normal) and 1 block high, and offset every other course by one block (running bond). Keep 0.11. If the trim still looks dirty, give trim a smaller amount, e.g. 0.08 (a per-colour amount in `light.grain`).

6. **The customs house's great doors read as an iron grille.**
   - Where: `aduana.jpg` (1300-1450, 610-840); `qa/adu_door.jpg`.
   - What you see: black and brown vertical stripes of equal width. The concept's doors are warm brown planks with fine seams and two ring pulls (`c_aduana.jpg` 210-440, 500-740).
   - Cause: `civicWarehouse` alternates the planks at -0.05 and +0.02 lightness on `door` (`#4a2f1c`). In the shade of the gable end, every other plank goes nearly black.
   - Fix: draw the planks in a lighter wood (`props.civic.wood`, or a new `plank` of about `#6e4a2c`) with jitter of ±0.02. Show the seams as thin dark lines, as the centre seam already is, not as dark planks.

7. **The palace's arcade reads as posts under a white beam, with no arches.** `approved_for` names "the palace's arcade".
   - Where: `palace.jpg` (540-1300, 380-950; `qa/pal_arcade_l.jpg`, `qa/pal_arcade_r.jpg`); `plaza.jpg` (950-1240, 180-330).
   - What you see: grey pillars carry a white head, and each haunch is a single half-block notch. The concept's arcade is stone arches on stone piers (`c_palace.jpg` 70-700, 430-720).
   - Fix: when `pillars` is a stone colour, draw the head and the haunches in that colour, not the wall's. Give each opening a second step: haunch 1 block wide at `y1 - 1.5B`, and a further half block at `y1 - 2B`. The openings then close in a stepped arch.

8. **The palace's arms are hidden behind the gallery.**
   - Where: `palace.jpg`, a pale blank square under the eave at the centre of the front (895-925, 455-485; `qa/pal_arcade_l.jpg` 770-830, 400-470).
   - What you see: with `gallery`, the arms (`props.civic.arms`) sit on the set-back upper wall, behind the posts and the rail, half under the roof's eave. They read as a muddy patch, and they take the middle bay's window.
   - Fix: remove `arms` from the `casa_gobierno` rule (the concept has none), or put them on the end wall that faces the square's east side.

9. **The record contradicts itself on the grain.**
   - `concept_landmarks.approved_for` in `studio/voxels.json` still says "not the speckle". `light.grain.about` records that Daniel approved block grain the same day.
   - Fix: add one sentence to `approved_for`, for example "2026-12-21, later: Daniel approved block grain on stone, coral and trim (light.grain); the speckle stays out of lime wash, roofs and wood". Without it, a later reader of the concept record will undo the grain.

## Observations

- OBSERVATION: the grain also falls on the city wall, the bastions, the forts, the fountain, the columns, the wells, and the parish churches' and convents' stone. None of these is in the pictures. Take one shot each of the wall with a bastion, a fort and a parish church before merging, to see the grain on long, low stone and at a distance.
- OBSERVATION (code): the cell hash is `fract(sin(dot(cell, ...)) * 43758.5453)` on world cells up to about 10^3. On GPUs with weak `sin` at large arguments (mediump, some ANGLE back ends) this can show as stripes or repeats. An arithmetic hash (the `fract(p * 0.1031)` family) avoids it.
- OBSERVATION (code): `customProgramCacheKey` is `'c16-city'` without `-grain` when the amount comes from the data (`GRAIN` is null unless `?grain=` is given). The key says "no grain" while the grain is on. This is harmless while the city has one material, but misleading.
- OBSERVATION: on the customs house the great doors are in the gable end, facing a narrow lane and the blue house (`aduana.jpg`, right). The long side faces the open paved ground on the left. From this picture alone I cannot tell whether that ground is the Plaza de la Aduana. If it is, the doors should give on it, as in the concept. CANNOT TELL.
- OBSERVATION: the palace's door under the arcade is almost hidden by a pillar at the stream's angle (`qa/plaza_pal.jpg`, 480-500, 590-650). The concept shows no door either, so this is not a fault. A viewer will still look for the governor's door.
- OBSERVATION: in these pictures the coral's lit faces read peach or salmon more than the concept's pink brick. This belongs to Daniel's open coral decision, and is noted only so he sees it on a live view, not on these stills.
- OBSERVATION: the lancets, the side door in its trim frame and the trim base course on the nave are good, and match the concept's nave side (`cathedral.jpg` 500-780, 230-570).
- OBSERVATION: the town hall is unchanged and still fits beside the new palace (`plaza.jpg` 1340-1790, 190-540).

VERDICT: SHIP WITH FIXES: 1, 2, 3, 4, 6, 7, 8 (and 9 in the record); 5 recommended, or Daniel's call on a live view.

## Recheck

*2026-12-21, later. Same reviewer, same rules. Branch `vista-3d-landmarks` at `35606df` (commits `e016631`, `8c44980`, `35606df` since the first pass). New pictures in `logs/b2/v8/` (dry weather, grain 0.11): `cathedral`, `plaza`, `palace`, `townhall`, `townhall_cross`, `aduana`, `church`, `bastion`, `convent`. I read the code for every fix in `git diff b508524..HEAD -- static/vista3d/main.js studio/voxels.json`, and `node --check static/vista3d/main.js` passes. New crops are in `logs/b2/qa/r_*.jpg`.*

Daniel's own changes are not re-decided here: the aisle, the single wide arch a face on the bell stage, the light scaffold, the higher cross bar, the town hall's cross turned, and the coral (confirmed). I judge only whether they are built cleanly.

### The nine findings

```
1 FIXED   the scaffold has no pole or plank on the side against the nave ('inner'). No pole comes out of a
          roof any more (v8/cathedral.jpg, round the tower; qa/r_cat_tower.jpg). The two outer poles carry
          the rings; the rings' inner ends stop at the tower's face.
2 FIXED   the top is level, and the two seen faces are one course higher than the back. It reads as an open
          box with the poles rising above it, as in the concept (v8/plaza.jpg 330-480, 110-170). It no
          longer reads as battlements or fire.
3 FIXED   the aisle has no coping; no loose blocks against the tower. The nave gable's coping is clean
          (qa/r_cat_front.jpg).
4 FIXED   the frame is about 0.4 of the nave's front, with coral on both sides, as in the concept
          (v8/cathedral.jpg 1380-1600, 280-700).
5 FIXED   the running bond reads as coursed stones: bricks on the coral (qa/r_cat_front.jpg), blocks on
          the customs house's gable (qa/r_adu_door.jpg), coursed masonry on the bastion (v8/bastion.jpg).
          On the trim panel the grain is now quiet and reads as dressed stone, not mottle.
          `light.grain.soft` is not needed; leave it empty.
6 FIXED   the customs doors are warm planks with fine dark seams (v8/aduana.jpg 1300-1450, 610-840), not a grille.
7 FIXED   stepped stone arches between the pillars read at plaza distance (qa/r_plaza_pal.jpg) and on the
          town hall, both floors (v8/townhall.jpg). On the palace's own close shot they sit in shade under the
          gallery's floor and mostly vanish (qa/r_pal_arcade.jpg). That is acceptable: the stream mostly
          sees the palace from the plaza distance, where they read.
8 FIXED   no arms behind the gallery (v8/palace.jpg, centre of the front: only the gallery and the windows).
9 FIXED   `approved_for` now records the grain's approval.
```

### Observations from the first pass
- The cache key now follows the data's amount. FIXED.
- The hash is now arithmetic (`hash13` family), with no `sin`. FIXED.
- Grain beyond the landmarks: wall, fort and churches, checked.
  - `v8/bastion.jpg`: the stone courses read as masonry; the merlons and the sentry box are clean.
  - `v8/church.jpg`: the grey piers take a light grain; the ochre plaster stays flat.
  - `v8/convent.jpg`: lime wash, flat.
  - No lime-washed, wooden or roof surface is grained in any v8 picture. The new `plank` (`#6e4a2c`) shares no hex with a grained colour.

### New finding

R1. **The bell stage's arch reads as a stepped point, not a round head in a ring.**
- Where: `v8/cathedral.jpg` (860-990, 460-670 and 1085-1195, 515-670; `qa/r_cat_tower.jpg`); at plaza distance `v8/plaza.jpg` (400-455, 175-225; `qa/r_plaza_cat.jpg`).
- What you see:
  - The head narrows from the full opening to 0.7 and then 0.35 of it, in two half-block steps. It rises only one block over a half-width of about 1.5 blocks, so it closes as a low stepped point (a keyhole or pagoda shape).
  - The "ring" is a plain rectangle of trim, 0.25 block wider than the opening. Only its two upper corners show, as grey triangles beside the shoulders, so the opening looks set in a square board.
  - This is the tower's main feature on the plaza. The concept's openings are round-headed in a band of stone that follows the arch (`c_cathedral.jpg` 1090-1270, 120-200).
- Fix in `unfinishedTop`'s `arch`:
  - Raise the head about as high as its half-width (`ow`), in half-block steps. Half-widths are roughly `ow * [0.95, 0.8, 0.55]`, with `b` lowered to keep the stage's height.
  - Draw the ring as a band that follows the opening: two jambs half a block wide up to the springing, then at each step of the head a trim box half a block wider each side and half a block higher than the opening's step, with no rectangle behind.

### Observations
- OBSERVATION: the rings' inner ends now stop in the air beside the tower, with no pole. At the stream's distance this does not show (`v8/plaza.jpg`), and Daniel preferred this light scaffold. Leave it.
- OBSERVATION (code): `unfinishedTop` raises the course on faces `v1` and `u1`. When the tower is not `near` (`inner` is `v1`), the raised course runs along the side against the nave, and the side the eye sees is the lower one. This does not happen with today's map. If a rule ever sets `right` or `noflip` on this tower, raise the course on the face opposite `inner`.
- OBSERVATION: the aisle's front ends in the lean-to's stepped tiles over coral (`qa/r_cat_front.jpg`, left half). It reads as a roof end, like the kit's houses, and not as a broken wall. It passes.
- OBSERVATION: `crossAt` changed for every building that uses it (shaft 3 blocks, bar at 2 to 2.4). The cathedral, the town hall and the convent all read as upright Latin crosses from the stream's height (`v8/townhall_cross.jpg`: the bar runs along the bell gable, in its plane).

**RECHECK VERDICT: SHIP WITH FIXES: R1.** All nine first-pass findings are fixed. R1 is a small change inside `unfinishedTop` and needs no new review beyond a look at the tower at plaza distance.

**R1 done (2026-12-21):** the bell-stage arch now rises in half-block courses as wide as a round arch is at each height (`ow * sqrt(1 - ((i + 0.5) / n)^2)`), framed by a half-block stone band that follows the opening, with no rectangle behind it. Looked at from the plaza as the recheck asked (`logs/b2/v9/plaza.jpg`, `logs/b2/v9/cathedral.jpg`, not kept): it reads as a round-headed arch.
