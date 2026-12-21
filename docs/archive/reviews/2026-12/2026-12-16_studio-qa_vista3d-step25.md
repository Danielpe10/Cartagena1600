# Studio QA: Vista 3D step 2.5, the follow camera, bubbles, day light by season

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: commit `0823dc4` (branch `vista-3d-follow`, pull request #90), reviewed from an export of that commit served twice on the real map with the offline brain: the 1586 layer and the 1600 layer. The builder's account (`docs/shots/vista3d/2026-12-16/README.md`, "Step 2.5", and the 2.5 row of `docs/view/VISTA_3D_PLAN.md`) was read as claims to test. Filed as returned; nothing here has been fixed. Approval of looks and of colours is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope as before: a labelled work-in-progress preview, not yet a stream view. Everything the step claims is there and works when driven: the keys, the follow camera, the cut and the glide, the eight-second stay, the name and pointer on a bubble, the larger bubble for the one followed, the four lights and their easing. Text from the simulation is escaped before it reaches the page. Nothing that was right in step 2.4 was found broken. What is wrong is in the choices the follow camera makes and in what the bubbles do when there are many of them; on a stream these would be seen within the first minute.

**First three fixes:** (1) who the camera follows when nobody has just spoken: never a nameless townsperson, and not a walker picked a moment before the turn's line arrives (finding 1); (2) the speaker hidden behind a roof or a tree while the bubble points at the roof (finding 2); (3) the pile of old lines put up at once when the page loads (finding 3).

## What was reviewed, and how

The builder said nobody had watched the camera move or pressed a key. So this review was done in motion.

- A hidden Chrome on this machine's own graphics chip (not software rendering), 1920x1080, driven through the browser's debugging port by small scripts of my own, kept outside the repository. Real key, mouse-drag and wheel events were sent to the page.
- **Test hook, said plainly:** the page keeps its camera and its people private, so in the test browser one line was added to `static/vista3d/main.js` on its way from the server; it only exposes the camera, the people, the boxes and the follow state for reading. Nothing on disk or on the server was changed. One run was made with no hook at all (reading only the top line and taking pictures) and behaved the same.
- With the hook, the eye's position, the followed person's position and the state were read about every 0.1 s, and for each sample two things were worked out from the city's own boxes: is the eye inside a box that stands above the ground, and is the straight line from the eye to the followed person's head cut by one.
- Pictures were taken every two seconds and in bursts of eight (0.3 to 0.5 s apart) each time the followed person changed.
- Runs: follow for 100 s (1586) and 130 s (1600) at 6 s a turn; follow for 80 s (1600) at the stream's own 12 s a turn with every bubble's rectangle measured; a keys, drag and zoom run (1600, paused); the four seasons as stills from three cameras on each layer, then 45 s at 3 s a turn reading the light ten times a second; a sweep of where the follow eye would stand for every place a head of house stands or goes, and for every open tile of the map.
- The project's own tools, from the export: `tools/qa/shots3d.py` for `follow` (both layers) and `plaza` (1586); `tools/qa/fps3d.mjs quick` once on each layer.
- The code where a run raised a question: `pickFollowed`, `updateFollow`, `takeThoughts`, `renderLabels`, `setSeason`, `easeLight` and the key handler in the export's `static/vista3d/main.js`; `static/vista3d.html`; `camera` and `light.seasons` in `studio/voxels.json`.

All scratch pictures are outside the repository and not committed; they are named by file name. Pixel regions are x-range, y-range at 1920x1080. Line numbers are in the export's `static/vista3d/main.js`.

## Findings, in order of weight

### 1. Who the camera follows

**1a. With nobody speaking and nobody walking, it follows a nameless townsperson, and says so.** On every fresh load with `?follow=1` the first person followed was the crowd figure `·0`, for 7.5 s (1586) and 5.9 s (1600), and the top line read "siguiendo a ·0" (`f002_1217.jpg` of the 1586 run: top line, x 368-460; a lone figure on a field path). The same happened on pressing `c` a second time, 30 s after the last line: "siguiendo a ·0". Cause: line 1403 falls back to the first person in the list, and the crowd is made before the houses. The README says "with nobody speaking, one who is out on an errand"; when nobody is on an errand it is this. `·0` on screen is raw data (checklist G2).

**1b. It leaves for a passer-by a moment before the turn's line arrives, and then cannot go to the speaker for eight seconds.** Seen at the stream's speed (12 s a turn, 1600): the camera had been with one house for more than 24 s; the turn arrived and people began to walk; the camera took a walker ("Confitería Porras", whose own line had vanished 24 s earlier); 0.6 s later the turn's line arrived from "Casa Rondón"; the camera stayed its eight seconds with the walker and reached Casa Rondón 7.3 s after it spoke, with 1.7 s of its bubble left. The lines reach the page after the turn does (1.7 and 2.7 s on the two turns where I could time it), so this happens whenever turns are more than 24 s apart: the first turn after a load, and, I would expect, any slow turn with a live model. The general cause is three clocks that do not agree: a speaker may be chosen for 30 s after speaking (line 1400), the camera stays 8 s (`dwell_s`), the line stays up 9 s (`bubble_s`). From the code, the camera can cut to someone whose line vanished up to 21 s before; I saw the 1.7 s case, not the worse ones.

**1c. One line in four is followed.** The offline brain gives four lines a turn. The camera goes to the last of the four (line 1449 keeps only the last speaker). The other three show only if they happen to stand within 28 tiles of the eye. In 80 s at stream speed the most bubbles on screen at once was two. Whether a follow view should show one voice a turn is for Daniel; I record that three of four are not seen.

### 2. The speaker hidden from the eye

The camera takes no account of what stands between it and the person. On the 1600 layer the line from the eye to the followed head was cut by a building or a tree in 99 of 917 samples (11%); on the 1586 layer in 4 of 615 (under 1%, because there the heads of house are mostly in open fields). The sweep agrees: from the default angle, 28 of 193 places where a 1600 head of house stands or goes are hidden, and 2 of 139 in 1586; of every open tile, 8% (1600) and 3% (1586).

- `f145_124250.jpg` (1600): the followed "Destilería Pedraza" is wholly behind a tiled roof; the large bubble (705-1088, 393-468) points down at the roof. Checklist G3: the bubble points at nobody the viewer can see.
- `f041_30398.jpg` (1600): the followed "Bodega del Puerto" is behind a tree crown (970-1300, 385-610); the bubble points into the leaves.
- `f064_47765.jpg` (1600): the followed "Casa de Moneda" is behind its own building; the bubble (692-1077, 338-413) sits on the building's wall, and a different house's head stands in front at (700-780, 625-795), so the line reads as his.

**What did not happen, and this matters as much:** the eye was never inside a building, a roof or the wall in any of the 1,532 samples of the two follow runs, and from the default angle it cannot be on either map as it stands today: the sweep of every open tile found none (0 of 111,117 on 1600, 0 of 115,772 on 1586; the eye stands 5.5 tiles up and only 18 boxes in the 1600 city reach that height). It never went under the ground: the lowest the hand can tilt it is 2.0 tiles up at the default distance. A user who turns or zooms the view by hand can of course put the eye anywhere the free camera could before.

### 3. Bubbles

**3a. On loading the page every house that has ever spoken gets a bubble at once.** The page asks for all lines since the start (up to 300 are kept by the server) and puts each up for nine seconds as if just spoken. `k02_c_1800ms.jpg` (1600, turn 16, follow just switched on): twelve bubbles at once; the large one (768-1152, 368-443) covers the left end of "Minas de Hierro Andes" and the head of the man behind; two bubbles lie across the top line (385-745, 0-65) so neither can be read; several are cut by the top edge. Anyone who opens or reloads the stream source mid-run sees this for nine seconds. The lines are also old: the first person followed after a load is whoever spoke last before the load.

**3b. Bubbles are not kept apart, are not kept on screen, and show through buildings.** The builder says the first of these. `v3d_follow.png` from the tool on 1600: the large bubble (768-1152, 368-443) covers the name of the bubble under it; "Finca Rodrigues" at the right (1743-1860, 388-490) is squeezed to a column five lines tall because a bubble near the right edge is only allowed the width left to the edge; in `k02` the one at the far right is squeezed to ten words on six lines. Street camera, any season (`s_street_season1.png`, 1600): three bubbles hang in front of the far buildings with no speaker to be seen under them, and one covers half of another (1375-1790, 170-235). Checklist E4 and G3.

**3c. What works.** Each bubble has the speaker's name above the line and a pointer at the bottom centre. The pointer's tip sits about 35 px above the top of the followed head at the default distance (measured over 178 samples in the 80 s run, never more than 44 px), and it stayed with the head through cuts and glides. It is a fixed height above the head, so the gap grows as one zooms in. The followed bubble is the larger (16 px text against 12 px). A line vanished 9.1 to 9.8 s after it was spoken in every case measured (`bubble_s` is 9). While a bubble shows, the name tag is hidden, so a name is not shown twice. At stream speed no two bubbles overlapped in 448 samples; the pile-ups are at load, in the still tool (which keeps lines up on purpose) and outside follow.

**3d. Size for a stream.** The followed bubble (16 px, about 380 px wide) reads comfortably at 1920x1080. The others (12 px) and the name tags (12 px) are small for a stream that viewers see scaled down. Name tags overlap each other often when houses stand together (in 111 of 448 samples at least one pair; `k05_tilt.jpg`, 1290-1440, 370-390: "Granja de Trigo" over "Rancho del Norte"). The tags are older than this step; the follow view brings the eye down among them.

**3e. Text injected as HTML: safe.** The bubble and the top line are built with `innerHTML`, but every name, line and number goes through `esc` first (line 41: `&`, `<`, `>`, `"`), and the name tag uses `textContent`. I fed the page a line containing an image tag with a script handler, a script tag and a bold tag: it was shown as plain text, no element was made and nothing ran. Had it not been escaped, a line written by a model (or by anyone who can get text into a house's voice) could have run script in the viewer's page; it is escaped.

### 4. The glide is a whip, not a glide

Cuts work as claimed: when the next speaker was more than 30 tiles from the last, the picture changed in one frame (14 of 14 such changes in the two follow runs), keeping whatever angle and distance the hand had set. Under 30 tiles the camera "glides", and there it starts at full speed and only slows at the end: the aim point moved at up to 75 tiles a second in the first tenth of a second and covered a 26 to 30 tile move in about half a second, while the whole picture is some 12 tiles wide. `f080_66020.jpg`, `f081_66386.jpg`, `f082_66918.jpg` (1600; 0.37 s and 0.53 s apart): three pictures with nothing in common, the top line already naming a person who is not yet in frame. Short moves (6 to 14 tiles) are pleasant. I recommend either easing in as well as out, or cutting at a shorter distance; `cut_beyond` and `ease` are data, so the second is one number. Once with someone, the camera keeps up well: a walking person stays within 0.7 tile of the centre of aim and was outside the middle nine tenths of the frame only during glides.

The stay is exact: the camera never left anyone in under 8.0 s, and with a new speaker waiting it left at 8.0 to 8.2 s (16 changes measured).

### 5. Day light by season

- **It works and it eases.** All four lights load at once with `?season=N` and match `light.seasons`. When the season changes with the turn the light moves without a jump: half way in 0.6 to 1.1 s, nine tenths in 2.4 to 3.0 s (12 changes measured). The README's "a second or two" is a little kind; it is about three.
- **The season changes every turn.** A turn is one season of the calendar, so the light goes 1, 2, 3, 4, 1 turn by turn: at the stream's speed the whole year of light passes every four turns, about a minute, and the step from 4 back to 1 (the dullest to the brightest) comes every fourth turn. Neither the README nor the plan says this. It reads as the weather pulsing, not as a season. For Daniel: whether the light should follow the turn's season at all at this speed, or something slower (the year, or rain when it is drawn).
- **None is too dark or washed out.** Mean brightness of the plaza view, top line and help cut off, on a 0-255 scale: season 1 132, season 2 129, season 3 122, season 4 111 (both layers within one point of each other). No more than 1% of the picture is near white or near black in any. Season 4 is flat and grey-skied but the walls and roofs keep their colours. Season 2 is the light of step 2.4 (129 against 129 for `22_step24_plaza_after.jpg`), so the approved concept light now shows one turn in four; seasons 1, 3 and 4 are new looks nobody has approved. The builder says they are first guesses. The differences are small enough that in the plaza view seasons 1 and 2 are hard to tell apart; the sky colour is what shows, and the sky is only in frame from the street and follow cameras.
- **The fixed QA pictures are no longer fixed.** `shots3d.py` promises that two runs can be compared. The light now depends on which turn the server happens to be at: the tool's plaza view of 1586 taken at a season-3 turn has mean brightness 122, the same view at season 2 has 129. A before-and-after pair taken at different turns will differ all over. The tool would need to pin a season (the page already accepts `season=N`).

### 6. Keys and the hand

All on the 1600 layer, real key events.

| Action | Result |
|---|---|
| `c` | Follow on; the eye goes down to 11 tiles from the person; top line gains "siguiendo a *name*". Pass |
| `c` again | Follow off; the top line loses the name; the eye stays where it was, at street level. Pass (a viewer must press `f` or `0` to get the city back; the help line does not say `c` also leaves) |
| `c` a third time | Follow on again, and the distance and angle set by hand are thrown away (back to 11 tiles from the default side). With no fresh speaker it follows `·0` (finding 1a) |
| `f`, `0` while following | Follow off, whole city or plaza, top line cleared. Pass |
| Left-drag while following | Turns round the person; the person stays at the centre; no drift after release. Pass |
| Wheel while following | From 3.9 to 420 tiles and back; the person stays at the centre. Pass |
| Right-drag while following | The view moves and springs back to the person within about a second. Harmless, but the help line still offers "clic derecho: mover" |
| Space, right arrow while following | Pause and one turn, as before; follow carries on. Pass |
| Capital `C` (Caps Lock on) | Nothing happens. Small |

The help line matches the keys. It does not say that `c` toggles.

### 7. Against step 2.4

- **Free camera and plaza:** the plaza from the free camera on both layers looks as it did in `22_step24_plaza_after.jpg` apart from the light of the turn's season (finding 5). Drag, zoom and pan with follow off behave as before. Nothing floats, is missing or shows an error; the browser's console was clean in every run but for one warning from the 3D library about its shadow type, which is not new.
- **Frame time, one reading per layer** (`fps3d.mjs quick`, hidden browser, frame cap off, shadow once, plaza, follow off): 1586 layer 8.8 ms a frame (113 fps), 503,876 triangles; 1600 layer 13.0 ms (77 fps), 725,036 triangles. The committed reading for this step is 16.1 ms on the 1586 layer; mine is nearly twice as fast on the same chip, which says the machine was in a different state, as the tool's own header warns. Nothing here suggests the step costs frame time. On a page with turns running and the normal frame cap, follow on gave 17.4 ms a frame and follow off 16.7 ms (eight seconds each, different cameras, one reading): both at the cap.

### 8. The committed pictures and the README's claims

| Claim | Finding |
|---|---|
| `23_step25_follow_view.jpg` | Matches what the tool gives today (same camera, same kind of picture, every line kept up) |
| `23_step25_plaza_season1.jpg`, `..season4.jpg` | Match fresh pictures of the same views to within half a point of brightness |
| "whoever spoke last, once the one it is with has had eight seconds" | True, for the last of the turn's four lines (1c) |
| "with nobody speaking, one who is out on an errand" | Partly: a nameless townsperson when nobody is (1a), and a walker taken just before the line arrives (1b) |
| "cuts when the next one is more than 30 tiles away and glides otherwise" | True; the glide is a whip at 15 to 30 tiles (4) |
| "Turning and zooming by hand still work while it follows" | True. Moving with the right button is undone |
| "`f` and `0` leave it. The top line says who is followed" | True |
| "A bubble carries the speaker's name, has a pointer down to the speaker, and the one followed has a larger bubble" | True; the pointer points at a roof when the speaker is hidden (2) |
| "In the follow view only the followed one's line and those near the eye show" | True; "near" is 28 tiles, which is most of the frame |
| "the light eases over a second or two" | About three seconds to nine tenths |
| "`tools/qa/shots3d.py` knows the view `follow`" | True, on both layers |
| "16.1 ms a frame, 507,344 triangles" | Not reproduced as a figure (8.8 ms, 503,876); see 7 |
| "Gate passes; 7 tests passed" | Not checked |
| The five things the builder holds against it | All true as far as I could test them. The first ("seen in still pictures only") is what this note answers |

## Observations

- OBSERVATION. At 12 s a turn the turns arrived 13.6 to 18 s apart, and the first one 31 s after the page loaded. The server answered a turn in 0.5 to 2.5 s when asked directly. I did not find where the rest goes and it may not be this step's; it matters to finding 1b, which needs a gap of more than 24 s.
- OBSERVATION. With the lines up for nine seconds and turns 14 to 18 s apart, the follow view has no bubble on screen for a third to a half of the time: the camera sits on someone who is silent.
- OBSERVATION. In both layers many heads of house stand in rows in a green field and speak from there (`k02_c_1800ms.jpg`, `23_step25_follow_view.jpg`). The builder says so for 1586; it is true of 1600 as well for the farm houses. The follow view shows fields as often as streets.
- OBSERVATION. `f064_47765.jpg` (700-780, 625-795): a head of house stands in the scaffold at the mint's door. Not this step's.
- OBSERVATION. The state carries where it rains; nothing draws it. The builder says so.

## What was not checked

- **A person watching a visible window.** Motion was judged from positions read every tenth of a second and from pictures 0.3 to 0.5 s apart, taken by a hidden browser on the real graphics chip. That shows where the camera goes and how fast; it does not show stutter, tearing or how a move feels to the eye. Nobody has yet sat and watched it.
- **A live model.** Only the offline brain was run. With a live model the lines arrive later and less evenly; findings 1b and 1c are likely to be stronger there, but I did not see it.
- **OBS**, a second browser, a real mouse or touch pad, other window sizes than 1920x1080, `panel=0`.
- **The tests and the ontology gate.** Not run; I took no part in the code checks.
- **A map change during follow.** The 1586 town rebuilds as turns pass; I did not catch the camera at the moment the map is redrawn.
- **Long runs.** The longest was 130 s. Bubbles are never removed from the page, only hidden (39 after a short run); I did not measure whether that grows into a cost.
- **The eye inside a building after the hand has turned the view.** The sweep was for the default angle only.
- **The season colours against the approved concept picture** beyond the brightness figures above. Whether they are right is a matter of look.

## For Daniel to rule on

1. **The four season lights** (`light.seasons`): the colours and strengths are the builder's first guesses. Season 2 is the approved light. Recommendation: none is wrong enough to block a preview; season 4's sky is the one to look at.
2. **Should the light change every turn?** As built, a year of light passes about once a minute on a stream.
3. **What the camera does when nobody has spoken.** A walker, the plaza, the last speaker, or the whole city.
4. **One voice a turn or all four** in the follow view.
5. **Glide or cut.** A long glide is a whip today. Cut sooner, or ease in.
6. **The follow distance and height** (11 tiles, 5.5 up). From there a speaker in a 1600 street is hidden about one time in nine. Higher hides fewer and shows less of the person.
7. **Bubble and tag size for a stream**, and whether a bubble may show for a speaker the viewer cannot see.
