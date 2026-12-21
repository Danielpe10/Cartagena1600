# Studio QA: Vista 3D weather, night, lights, clouds and sound (four batches)

*2026-12-16. Reviewer: the studio's QA (`studio/crew/qc.md`), a fresh subagent that did not make this work. Subject: commit `81162af` (branch `vista-3d-clouds`), the four batches that bring the 2D stream view's effects into `/vista3d`: rain and sea glints; night, lit windows and sound; ships, trees, splashes and townsfolk going in; cloud shadows, more lights and the sound of places. Reviewed from an export of that commit served twice on the real map with the offline brain: the 1586 layer and the 1600 layer. The builder's account (`docs/shots/vista3d/2026-12-16/README.md`, from "Rain and waves in the 3D view" to the end) was read as claims to test. Filed as returned; nothing here has been fixed. Approval of looks is Daniel's alone; this note recommends.*

**Verdict:** SHIP WITH FIXES. Scope as before: a labelled work-in-progress preview, not yet a stream view. Every effect the four batches claim exists and moves when driven: rain falls and slants with the wind, the town goes dark and wakes at the 2D view's hours, windows and torches light, ships bob, trees lean, clouds drift, and the sound wakes on a click, a key or a drag and feeds on the same wind, rain and hour as the picture. Rain and night are computed the same as in the 2D view to the last digit. The frame time is not hurt (about 1 ms for heavy rain). Nothing that was right in step 2.5 was found broken. What is wrong: one claim is false (no inn or tavern has a door lantern), one figure is wrong (lit houses are about one in four, not six in ten), the rain does not hold up in the whole-city view, and several effects start or look rough in ways a viewer would notice.

**First three fixes:** (1) the door lantern for inns, taverns and warehouses, which no building of those kinds gets today (finding 1); (2) the rain in the whole-city view, a leaning column over part of the town (finding 2); (3) the start of a squall, where the rain and the townsfolk change in a third of a second (finding 3).

## What was reviewed, and how

The builder said nobody had watched any of it move and nobody had heard the sound. So this review was done in motion, with numbers read from the running page.

- A hidden Chrome on this machine's own graphics chip (not software rendering), 1920x1080, sound output muted, driven through the browser's debugging port by scripts of my own kept outside the repository. Real key, click, drag and wheel events were sent.
- **Test hook, said plainly:** in the test browser one line was added to `static/vista3d/main.js` on its way from the server; it only exposes the camera, the people, the rain, the lamps, the clouds and the clock for reading. Nothing on disk or on the server was changed. The official tools (`tools/qa/shots3d.py`, `tools/qa/fps3d.mjs`) were also run with no hook.
- A live run of seven turns at 12 s a turn on the 1600 layer, sampled about every 0.1 s (rain, wind, night, light, people hidden, frame gaps), with pictures at each change.
- The wind peaks only 75 s after a page loads, so for the trees and ships the page clock was moved forward to the gust.
- For the sound, the page's audio output was tapped and its level measured (RMS, peak, three bands); I did not hear it.
- My testing advanced both test servers by some turns.

Pictures named below are my scratch pictures, by file name only.

## Findings, in order of weight

1. **FAULT. No inn, tavern or warehouse has a door lantern; the claim says they do.** The README says "a lantern by the door of the inns, taverns and public buildings". On the 1600 layer exactly 10 buildings have a door lantern: the two portales, the cabildo, the customs house, two convents and two convent gardens, the hospital and the lazaretto. None of the 69 taverns, 26 mesones, 9 posadas or 4 large warehouses has one. Cause, as read in the code: the lantern is added only in the branch for buildings that have a shape of their own; these kinds are drawn as plain houses and never reach it. The public buildings do have it (`X00_cabildo_door_lantern.jpg`). Also: no sentry box is placed on the 1600 layer, so the sentry-box torch the README names could not be seen at all.

2. **FAULT. The share of lit houses is 27%, not "about six in ten".** On the 1600 layer 442 of 1,612 plain houses show a lit window at night. The data says 0.6 (the 2D view uses 0.5); houses with a narrow front or a balcony never get a window that can light, so the share that is drawn is under half the share that is set. The night town therefore reads emptier than the number in the data promises (`g_night.jpg`). On the 1586 layer: 81 lit windows and 14 torches; no light in a ruin, a scorched house or a house in works, 6 of 42 neglected houses lit, no gate torch (no wall yet): as claimed.

3. **FAULT. From high up the rain is a leaning column over part of the town.** The rain is drawn in a box round the point the eye looks at, at most 180 tiles wide; the map is 385 by 450. In the whole-city view (key `f`) the box covers x 36 to 282, z 162 to 342, its top pushed about 70 tiles sideways by the wind's slant, with clear edges; the rest of the town and all the far sea have no rain while the light says squall (`r_rain_all_0.jpg`, `r_rain_zoomout_0.jpg`). At plaza, harbour, street and follow distance the rain is fine. Recommendation: either a different treatment at that distance (a veil, or no streaks and the grey light alone) or a box that grows with the view.

4. **FAULT. A squall starts in a third of a second.** In the live run (turn 3) the rain went from 0 to 0.45 and 18 townsfolk vanished within 254 ms. The ramp is 3% of the day, which is 0.36 s at 12 s a turn; the 2D view has the same ramp, but in 3D the people do not hurry or walk to a door, they disappear where they stand (the README says so), so the pop is plain to see (`g_squall_start.jpg`). The share is right: 36 of 60 hidden at rain 0.9, heads of house never. No frame stutter at the start of a squall on 1600 (worst gap 51 ms).

5. **FAULT. Splashes glow at night, and read as confetti close up.** The splashes are flat white squares that are not dimmed at night; the sea glints are dimmed, the splashes are not, so in rain at night the ground is strewn with bright white squares (`C_night_rain_street.jpg`). By day, at street and follow distance they are large enough to read as scraps of paper and not as water (`r_rain_street_0.jpg`, `r_rain_follow_0.jpg`). The first is a fault; the size is a look for Daniel.

6. **FAULT. Cloud shadows show through the haze on the far sea, in rows.** The shadow is multiplied in after the distance haze, and the cloud picture repeats every 320 tiles. With a low eye looking out to sea, the pale band at the horizon carries repeated rows of dark blobs, and the patch of glints ends in a square edge (`C_farsea_b.jpg`). Only a free camera reaches this; the plaza, harbour and whole-city views do not show it (`g_clouds_all.jpg`: about five soft patches, no seam, on land and sea alike). Recommendation: fade the shadow with the haze.

7. **FAULT. In a strong gust the palm's trunk breaks into steps and the ceiba slides off its foot.** Measured at wind 1.0: a palm's trunk pieces shift 0.006, 0.051, 0.141 and 0.277 tile, more than the trunk's width (0.12) between neighbours, so the trunk is a stair of separate blocks; a ceiba's trunk moves 0.06 tile while its foot block stays (`M_palma_above_gust.jpg`, `M_ceiba_gust_0.jpg`, `g_trees.jpg`). At the mean wind (0.55) it is mild. Ships are right: they rise and fall about 0.05 tile, nothing comes apart (`g_ship.jpg`). Shadows of trees and ships stay put, as the README says; at this size it does not show.

8. **FAULT. On the 1586 layer the picture freezes for about half a second at each turn the town changes.** Each turn where the map is redrawn gave one frame of 396 to 542 ms (turns 2 to 7 of my run). It falls at the turn's change, which is at night. On the 1600 layer, where the map does not change, there is no such gap. I did not measure the commit before these batches, so I cannot say whether the weather work made it longer; the step-2.5 note had not caught a redraw either.

9. **FAULT (small). Pausing at night flashes the town to day.** Space at full night takes the picture to full day in under 0.12 s, and to night again on release: a paused page is held at mid-morning. The 2D view does the same by the same rule; in 3D with lit windows it is a hard flash.

10. **SOUND. It works; it is faint and low, and the default view feeds it the least.** What could be checked:
    - Before any gesture the state is `waiting`, the top line says "♪ clic para oír", 13 sound files are loaded. A click, a key or a drag turns it on and the hint goes; the wheel alone does not (the browser does not count it). `m` mutes (top line "♪ en silencio", output silent) and unmutes; `m` as the very first gesture leaves it muted. `?amb=0`, `?shot=` and the measuring page have no sound at all. No music is loaded or played in 3D.
    - The feed follows the picture: wind 0.54 to 0.93 and rain 0 to 0.66 over a turn, night from 0.87 of the day and dawn before 0.12, the 2D view's thresholds.
    - Level at the page's output: plaza about -34 dBFS, harbour -29, heavy rain -33, almost all of it below 300 Hz. The 2D view's ambience alone is the same (-35), but the 2D view also plays music at -24. So the 3D view is about 10 dB quieter than what Daniel is used to from the 2D view, and what there is sits where laptop speakers give little.
    - In the default plaza view the page tells the sound "harbour 0, market 0": the sea is at its floor and gulls and market cries come half as often. The market's mark on the map is 47 tiles from the Plaza Mayor's stalls, so looking at the market stalls is not "near the market". The whole-city view feeds 0.3 and 0.3; the harbour view 1 and 0. The 2D view's default feeds harbour 0.5.
    - What could explain "heard nothing": the click fault (fixed in this commit, verified); the low level and low pitch; the default view feeding nothing. I found no case where the state is `on` and the output is silent. I could not hear it, and I could not rule out the listener's own device, tab or OBS source.

11. **OBSERVATION. Fixed shots with water in them are not the same twice.** `shots3d.py` run twice: plaza and street identical (0 pixels differ); harbour 28,721 pixels differ and whole city 3,262, nearly all on the water: the glints keep moving in a fixed shot. Ships and trees are held still as claimed (largest move 0.00001 tile; 0.45 with `?wind=1`), rain and clouds are off unless asked, and with `?clouds=1` the clouds are held still. So "pictures stay comparable" holds for land and not for sea.

12. **OBSERVATION. The frame reading "taken without clouds" was not.** The page the measuring tool opens has the clouds on (their strength read 0.012 there at the moment I looked, not 0). It matters little: see the cost below.

## Answers to the questions asked

**A, motion.** Rain: streaks fall and slant with the wind, the box follows the eye, splashes come and go. Glints: 315 of 700 showing at the harbour, all in line, the longest 1.4 tiles; they move. Night: comes on at 0.80 to 0.82 of the day, full at 0.90 to 0.92, gone by 0.08 to 0.095; the change of turn falls inside the night and shows no flash; the season's light eases in during dawn. Ships and trees: finding 7. Clouds: the picture drifts with the wind (a tenth of its width in about 10 s at the plaza), fainter at night (0.24 to 0.07), none in a squall. Lamps: 711 on the 1600 layer (688 windows, 23 torches).

**B, the same moments as 2D.** Yes. Both pages took the same squalls for the same turn (`[[0.183,0.391,0.7]]`, season 3), and rain and night worked out at 27 moments of the day differ by zero. Each page keeps its own clock for the turn and for the wind, so two pages opened at different times are not in step with each other; that is how the 2D view works too.

**C, combinations.** Rain at dusk and at night works apart from finding 5 (`g_rain_dusk_t3.jpg`). Clouds with the follow camera and rain in the follow view work; at follow and plaza distance one cloud covers the whole picture, so it reads as the light dimming, not as a shadow crossing. Follow, `f`, `0` and a drag behave as in step 2.5 on both layers. Fixed shots: finding 11.

**F, cost.** `fps3d.mjs quick`, one reading each: 1600 layer 9.1 ms (109 fps), 733,436 triangles; 1586 layer 9.4 ms (106 fps), 513,536 triangles. My own readings on 1600, one each: clouds off 9.6 ms, clouds on 9.9, rain 0.9 10.7, night 9.9, rain at night with clouds 10.5; whole city 15.7 and 16.9 with rain; harbour 8.2 and 8.3 with rain; follow with rain 11.2. Single readings on one machine; differences under 1 ms are within the noise I saw between runs. Stutter: finding 8 only.

**G, regressions.** None found in the keys, the follow camera, bubbles, the season lights or the 1586 ruins and works (`g_x86.jpg`). The two lights hold: turns 1, 2 dry; 3, 4 rainy; 5, 6 dry; 7 rainy; a forced squall in a dry season turns the light grey.

**H, the README and the committed pictures.** Pictures 27 to 30 match what I saw (`g_committed.jpg`). The things the builder holds against the work are true: people vanish where they stand, shadows of ships and trees stay, the door lantern sits at the middle of the south face, the pier torch throws its square on the water (`X00_pier_torch.jpg`). False or wrong: findings 1, 2, 11 (for sea) and 12.

## Observations

- Night light pools are hard-edged squares, one inside another, with bright seams where neighbours overlap (`C_night_houses.jpg`); the pier torch lays a pale glassy square half on the water.
- Under rain the sea stays a saturated blue while the land goes grey.
- Rainy against dry season: clearly flatter and greyer at plaza level, hardly different for sea and fields from high up (`g_dry_rainy.jpg`).
- Cloud shadows also show under the rainy season's grey light, where there would be no sun to cast them.
- In the whole-city view speech bubbles pile on each other (`r_rain_all_0.jpg`). Not this work's.
- A right-drag can push the point looked at under the ground, and full zoom-in then gives a blank grey picture. The camera library's behaviour, not this work's.

## What was not checked

- **Hearing.** Levels and bands were measured from the page's output; nobody on the review side heard it. Whether it sounds like sea, wind and rain, and whether it is pleasant, is unknown to me.
- **A person watching a visible window.** Motion was judged from numbers every tenth of a second and pictures; how the rain, the clouds and the dusk feel to the eye was not.
- **The listener's side of "I hear nothing":** the device, the tab's mute, OBS's browser source and its audio settings.
- **Other machines.** One graphics chip (integrated). No software rendering, no second browser.
- **A long run.** The longest was seven turns; nothing was measured over hours.
- **The 2D and 3D views side by side on one clock.** They were compared by their numbers, not on screen together.
- **A live model**, `panel=0`, other window sizes.
- **The frame time before these batches**, so the cost of the 1586 redraw freeze cannot be put on this work or taken off it.
- **The tests and the ontology gate.** Not run; I took no part in the code checks.

## For Daniel to rule on

1. **The night at 12 s a turn.** The town is dark about 3.4 s of every 12, as in 2D; in 3D with windows it is a strong blink. Keep, shorten, or lengthen the turn on a stream.
2. **How many windows light.** The data says six in ten, the picture shows about one in four. Which is wanted.
3. **Splash size and count**, and whether the glints are too many and too stark (315 dashes at the harbour).
4. **Cloud darkness (0.24) and count**, and whether clouds should show under the rainy season's light.
5. **Square light pools**: acceptable for the voxel look, or to be softened.
6. **The rainy light at city scale**: sea and fields barely change.
7. **The sound level**, with no music under it: louder bed, or music in 3D too; and whether the default plaza view should count as "at the market".
8. **Townsfolk in a squall**: vanish, or hurry to a door as in 2D.
