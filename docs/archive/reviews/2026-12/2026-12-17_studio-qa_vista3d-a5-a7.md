# Studio QA: Vista 3D, boats (A5), sound by place and event (A6), one switch for every effect (A7)

*2026-12-17. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: five commits, HEAD `a6b1c83`: `2398751` (A5, boats), `5f517f7`, `f694e6a` and `3862215` (A6, sound by place and event, and its long-run probe), `a6b1c83` (A7, `fx=0`). Reviewed on a server of my own started from a detached worktree at `a6b1c83` (offline brain, the real map, 1600 layer), in a hidden Chrome on the real graphics chip, through a probe of my own that takes a picture and reads the page's `window.__sound`, `window.__boats`, `window.__bay` and `Ambience.look()` at the same moment. The builder's account (`docs/shots/vista3d/2026-12-17/README.md`, the A5 section; the A6 and A7 commit messages; `docs/view/VISTA_PLAN.md` §6 and §7) was read as claims to test. Filed as returned; nothing here has been fixed.*

*Standing of this note: A5 was approved by Daniel in session, so for A5 this is advice, not a gate. A6 and A7 are not approved: for them this note is part of the gate. Approval of looks and sound is Daniel's alone. I cannot hear: everything said here about sound is read from the page, not heard.*

**Verdict:** SHIP WITH FIXES.
- **A5, boats: SHIP.** No hull on land, on a pier, on a placed ship or on another hull, and no boat moving stern first, in any of my runs. The galleon comes in bow first. Only observations below.
- **A6, sound by place and event: SHIP WITH FIXES.** The side given to each sound is right, and I checked it against the camera's own geometry in four set-ups, including the camera turned round and the ship behind the eye. Two things are wrong. (1) The salute meant "as she comes in" mostly comes after she has berthed and stopped (finding 1). (2) In the sound map, a name at the picture's lower left edge is written over the corner panel, so neither can be read (finding 4).
- **A7, `fx=0`: SHIP WITH FIXES.** By day, a picture with `fx=0` shows the bare city. Two claims do not hold. (1) `fx=0&boats=1` brings the ship and her salute back heard but not seen: no flash, no smoke, and no side (finding 3). (2) At night `fx=0` keeps every lit window, lantern pool and torch, where the isometric page's `fx=0` drops them for the old flat tint (finding 2, which is for Daniel to rule on).

**First three follow-ups:** (1) the salute's timing against her berthing (finding 1); (2) `fx=0&boats=1` and the gun smoke's switch (finding 3); (3) the sound map's edge names over its own panel (finding 4).

## What was reviewed, and how

- **The builder's pictures:** 54, 56, 57, 59, 61, 63, 64, 65, 67, 68, 69, 70 and 71, each at full size. I did not open 55, 58, 60 and 62, the `boats=0` partners.
- **My own pictures:** 74 live pictures at 1920 by 1080 on the real chip, each with the page's state read in the same second. My probe is a copy of the builder's `pics.mjs` on its own debugging port, with sound allowed to start and the audio muted. Runs:
  - **The salute in four set-ups**, each from load to her berthing and about 40 s after:
    - the eye at `at=180,290,34`;
    - at `at=170,290,34`, so the ship lies clearly right;
    - the same, with the camera dragged half a turn round the target (a drag of half the canvas height is half a turn in OrbitControls), so she lies left;
    - at `at=150,235,34`, so the ship and her berth lie behind the eye.
  - **The switches:** `fx=0&boats=1&ship=1&sounds=1`; `fx=0` and `fx` on at the harbour (same turn, same view); `fx=0` and `fx` on at night on the plaza (`day=0.95`); `fx=0&rain=0.8`; `fx=0&sounds=1`.
  - **The boats:** two ships at once (`ship=2`, a wide view, 14 pictures over 90 s), a squall (`rain=0.8`) and dusk (`day=0.83`).
- **The true side, worked out by hand:** with the eye's fixed direction (`VIEW_DIR` = (1, 1.15, 1)), the picture's right-hand direction on the ground is (+1, 0, −1). So a place's true side is the sign of (x − z) − (target x − target z), turned over after half a turn. I compared that with the side the page gave the sound (`__sound.near.salutePan`, `harbourPan`, and the side stored with each logged sound).
- **Code read:** the diff of `static/vista3d/main.js` in all four commits; `static/ambience.js` (`panOf`, `told`, `guns`, `pump`, `setMood`, `salute`); `weather.boats.salute` in `studio/voxels.json`; `static/spectate.html` under `fx=0`; and `docs/view/FX_PLAN.md` on night and `fx=0`.
- **Pixel differences:** the share of pixels that differ by more than 6 levels between two pictures of the same view at the same turn.
- **Not done, as briefed:** the hour-long soak (gate 8, the builder's). Nothing was sent to ports 5000 or 5078.
- **Housekeeping:** my server (port 5083) and my browsers are stopped. All my pictures are at turn 1, paused (`auto=0`). They are in `logs/qa_2026-12-17_a5a7/` (git ignores it), not committed, and are named below by run and short name.

## Findings, in order of weight

**1. FAULT (A6). The salute "as she comes in" is mostly fired after she has berthed and stopped.**
- **What I timed.** I timed six salutes against the ship's place, read every 5 to 7 s:
  - In three the first gun came after she was at her berth and still: `run1/s1_default` (berthed between 80.7 s and 86.4 s, first gun 86.9 s), `run2/s2_right` (berthed by 90.7 s, first gun 95.0 s) and `run2/s3_turned` (berthed by 75.5 s, first gun 80.9 s).
  - In two she was still under way: `run4/b1_two_ships` (the patache, about 15 tiles out) and `run3/f3_fx0_boats1_salute` (about 11 tiles out).
  - One I cannot tell: `run2/s4_behind`.
  - The picture `run1/s1_default_12.jpg` (centre) shows the smoke rising from a ship lying still at her berth.
- **The cause, from the code.** She asks for the salute once within `salute.at` = 16 tiles of her berth. At her pace on the last stretch, that is about 5 s of sailing. The ambience then fires "in the next clear quiet". That is at least 8 s after any short sound (`GAP`), and after a song if one is playing (it waits up to `SALUTE_WAIT` = 180 s). In `s1` a gull had started 0.6 s before the ask, and the guns waited 11 s for it.
- **A risk I did not see live.** A ship stays at her berth about a minute and then sails out. When a song holds the salute back for more than that minute, the guns go off from a ship that is leaving. `updateSalute` gives up on a ship that is leaving only if she has not yet asked, and `gunsDue` checks only that she still exists.
- **What it breaks.** `docs/view/VISTA_PLAN.md` A6 ("the salute when the ship of A5 comes in"), the code's own comment ("she fires coming into the harbour") and the isometric page's rule ("she fires her guns as she comes in").
- **For the builder:** ask earlier (a larger `at`), or let the salute claim a quiet ahead of the short sounds.

**2. FAULT of consistency (A7), the rule is Daniel's. At night `fx=0` keeps the lit windows, lantern pools and torches.**
- **The pictures.** `run3/f1_fx0_night_plaza.jpg` against `run3/f2_fx1_night_plaza.jpg` (same view, same turn, `day=0.95`). The lantern pool at left centre, the lit windows across the top row of houses, and the pools at the lower right and right are the same in both. Only 3.4% of pixels differ, and those are people.
- **The isometric page does otherwise.** Its `fx=0` draws neither `drawNight` (the blue veil with its lights) nor rain, and puts back "the old flat night" (`static/spectate.html`). `docs/view/FX_PLAN.md`, "Night": "`fx=0` keeps the old flat tint".
- **What the 3D page claims.** The commit and the comment at the top of `main.js` say "Kept: the light, day and night". In 3D the night's blue is the light itself, so keeping it is fair. The windows, inns and torches, though, are an effect in the effects plan, and the two pages' `fx=0` now differ.
- **For Daniel:** should the 3D page's bare city at night keep its lights?

**3. FAULT (A7, and A6 with `smoke=0`). `fx=0&boats=1` brings the salute back unseen and unplaced.**
- **The pictures.** `run3/f3_fx0_boats1_salute_00.jpg` (lower right: the galleon coming in, the first gun counted) and `_01.jpg` (centre right: at her berth, all three guns counted, `__sound.salute.guns` = 3). There is no flash and no powder smoke in either.
- **No flash or smoke.** `fireGun` returns at once when `FXS` (the smoke switch) is off. Under `fx=0`, the smoke is off unless `smoke=1` is given as well. The same happens with `smoke=0` alone and `fx` on: the guns are then never seen.
- **No side.** The guns are heard from the middle of the picture. Under `fx=0` the page gives the ambience no places, so `salutePan` stays null and `harbourPan` is never set.
- **The sound map contradicts itself.** It pins "♪ gun salute" to the ship while its own panel says "no places (fx=0): heard as before".
- **What it breaks.** The A7 claim that "one effect can be had back by its own switch set to 1 (`fx=0&boats=1`)", for the effect the commit names as "boats and the salute". The A6 rule that "each gun throws a flash and a burst of powder smoke … so the eye can find the sound".

**4. FAULT (A6, the sound map). A name at the picture's lower left edge is written over the corner panel.**
- **The picture.** `run2/s4_behind_01.jpg`, lower left: "♪ gun salute" with its pulsing ring sits on the panel's "market … heard left" and "ship … heard left" lines. Neither the name nor those lines can be read.
- **Why.** Names whose place is off the picture are held at least 110 px from the side and drawn about 86 px above the picture's foot. The panel takes the lower left 360 by about 100 px. So any sound whose place lies off the picture to the lower left, or behind the eye on the left, lands on it.
- **What it breaks.** The sound map is for reading: checklist G4, by analogy (labels must each be readable and must not overlap).

**5. MINOR (A6 and A7). Under `fx=0` the sound map still marks places that are not used.**
- The harbour's ring is drawn (`run3/f5_fx0_harbour_soundmap_03.jpg`, upper centre). Short sounds are still named at their places: the page's log gives the gull the place `harbour` and no side (`run3/f3`, log).
- Yet the ambience plays them at a random side, and the panel says "no places". A reader of the map is told a sound comes from the harbour while it comes from anywhere.

**6. MINOR (A7, the claim). Two of the effects that `fx=0` turns off have no switch of their own.** The comment says any effect comes back by its own switch set to 1. The crowd that follows the city has no such switch: under `fx=0`, `pull=` does nothing, because the market and the wharf stay closed. The sound's places have none either. Either give them switches or say in the comment that these two come back only with the rest.

**7. MINOR (A7, the evidence). The builder's before-and-after pairs are not pairs.**
- 67, 68 and 69 are turns 48, 49 and 50, and 70 and 71 are turns 51 and 52, live. So their differences in people and boats are not from the switch alone.
- No smoke, crews, clouds or rain are in any of the "on" pictures, so the pairs show those effects neither on nor off.
- My own pair at one turn and one view (`run3/f6_fx1_harbour.jpg` with `clouds=1`, `run4/f7_fx0_harbour.jpg`): 20.3% of pixels differ, 16.3% darker without `fx`. That is the cloud light gone, the sea's edge and corners gone, and no boats. On the evidence of 68, 71, `f5` and `f7`, the city by day under `fx=0` is bare.
- I did not see the smoke and crews switched off: there were none on screen at turn 1 on the 1600 layer. That rests on the code (`FXS = fxOn('smoke')`).

**8. OBSERVATION (A6). With sound waiting for a click, the ship fires nothing, not even seen.** Until the page has been clicked, `Ambience.salute()` refuses. `updateSalute` then keeps her waiting, and she leaves without a salute. With `amb=0` she fires all the same, seen only. So a page that has sound but no click yet shows less than a page with no sound at all. Picture 54 ("clic para oír", top right) is such a page. OBS starts the sound without a click, so the stream itself is not affected.

**9. OBSERVATION (A6). The side is fixed when a sound is scheduled.**
- Short sounds are scheduled up to 2 s ahead, and up to 65 s in a hidden tab. Each keeps the side it had at that moment.
- The three guns span 5.2 s and keep the side of the moment before the first. If the camera turns during a salute, the later guns come from the old side, while each flash is placed at fire time.
- Seen only in the code.

**10. OBSERVATION (A6). Behind the eye, a place swings to full left or full right very quickly.** In `run2/s4_behind` the ship lay about 29° off the line straight behind, and was given −1.0, full left. Only a narrow cone straight behind gives anything less than full. The side is right. Stereo has no "behind", so this may be what is wanted. Daniel will hear it.

**11. OBSERVATION (A5 and A6). With two ships, only the first to come near her own berth salutes.** In `run4/b1_two_ships` the patache reached her own berth (further out) first and fired. The galleon, the big fleet's ship, then fired nothing, because of the ambience's limit of one salute in 150 s (`b1_two_ships_08.jpg`, right centre: the smoke at the patache).

**12. OBSERVATION (A5).**
- **Sails set at berth.** A ship that has sailed in lies a minute at her berth with every sail set and her flag out: 61, centre right; `run1/s1_default_12.jpg`, centre. The anchored ships placed on the map have their sails furled.
- **Out in open water.** Her berth is in open water in the middle of the bay, not at a pier: `run2/s3_turned_03.jpg`, left centre.
- **The rowing boat's oars.** In 63 (lower right) her two oars cross the hull from side to side. The README says "the oars out over one side".
- **The wake.** Behind the slow rowing boat (63) it is as wide and bright as a ship's.

**13. OBSERVATION (G1). The sound map is in English** ("SOUND MAP (n hides)", "harbour", "heard left", "gun salute"), as the isometric page's is. It is a developer overlay and off by default. But the Spanish help line now offers it to every viewer ("n: mapa del sonido", bottom left in 64, 65 and 67 to 71). A streamer who presses n puts English on the stream.

## A5, A6 and A7 against their "done when"

| Step | Done when | Judged |
|---|---|---|
| A5 | No boat on land, through a pier or another boat | **PASS.** Across 67 readings in ten runs, about 10 minutes of boats (one ship, two ships, a squall, dusk, night), the page's own hull check (`window.__boats`, four times a second) counted land 0, placed 0, touch 0. In every picture I opened, each boat is on water and clear of piers and hulls |
| A5 | The galleon arrives bow first | **PASS.** `astern` 0 throughout. In `run4/b1_two_ships_08.jpg` and 54, the wake lies astern of the incoming galleon |
| A6 | Daniel hears where a sound comes from | **CANNOT TELL** (I cannot hear). What can be read holds: the side is right in four set-ups, before and after a half turn and behind the eye (table below). The salute's timing fails its own rule (finding 1) |
| A6 | The one-hour soak on the creak and the salute, in a real browser | **CANNOT TELL.** It is the builder's and was running elsewhere; not repeated |
| A7 | A picture with `fx=0` shows the bare city | **PASS by day** (68, 71, `run3/f5`, `run4/f7`). **Open at night** (finding 2). `fx=0&boats=1` does not bring back the whole of its effect (finding 3) |

The side, as the page gave it against the geometry:

| Run | Ship (x, z), at berth | Target | True side | Page's `salutePan` |
|---|---|---|---|---|
| `s1_default` | (177.5, 284.5) | (180, 290) | +3, barely right | +0.11 |
| `s2_right` | the same | (170, 290) | +13, right | +0.57 |
| `s3_turned` (half a turn) | the same | (170, 290) | −13, left | −0.53 |
| `s4_behind` (behind the eye) | the same | (150, 235) | −22, left | −1.00 |

The harbour's side was right as well: −0.10 in `s1`, +0.27 in `s2`, −0.32 in `s3`.

## The checklist (`studio/crew/qc.md`), where it carries over

- A (buildings), D (Plaza Mayor), E1, E3: not changed by this work. Nothing in my pictures breaks them.
- B5 PASS: no ship or boat on land, and no hut on water, in any picture.
- C2 PASS: the moving ships and boats are on water; berths and moorings are in open water, clear of the piers.
- E2 PASS: no person stands on water; the only people on the sea are the boats' own crews, inside their hulls.
- E4 PASS for the bubbles and name tags seen. The sound map's names fail by analogy (finding 4).
- F1 PASS: the corner panel and names of the sound map are off by default, and the top bar and ticker are untouched.
- F2 PASS: no error text, missing-image box or placeholder. No page errors in any of my runs (0 exceptions over 74 pictures).
- F3 PASS: the boats, the galleon, the patache and the guns' smoke are in period.
- G1 PASS for what a viewer sees by default. The sound map is English (observation 13).
- G2 PASS by default. The sound map is developer text, off by default.
- G3, G5: N/A (not changed by this work).
- G4 FAIL for the sound map only (finding 4).

## What was not checked

- Anything heard. The A6 gate's first half is Daniel's ears.
- The hour-long soak, and anything that needs hours: the music's clock, memory.
- A visible browser and OBS. All my pictures are from a hidden browser on the real chip.
- The 1586 layer, so smoke, smouldering ruins and crews were not seen switched off by `fx=0` (finding 7).
- The other map (`--map standard`), whose bay I did not open for boats.
- Motion, watched. Wakes, oars and the sway of the ships are judged from stills.
- A salute held back by a song, and so fired from a ship sailing out (finding 1). This rests on the code only.
- Frame time.
- A page that has sound but was never clicked (finding 8). This rests on the code only.

## For Daniel to rule on

1. Night under `fx=0`: keep the lit windows, lanterns and torches, or put back the flat night as on the isometric page (finding 2).
2. The salute: fired as she comes in, which wants an earlier ask, or at her berth as now (finding 1). And with two ships coming in, whether the big fleet's galleon should be the one that salutes (observation 11).
3. Whether the sound map should be in Spanish, now that the help line offers it to viewers (observation 13).
4. Whether a place behind the eye should swing to full left or right as quickly as it does (observation 10). This is a question of listening.
