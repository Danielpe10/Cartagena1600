# Handoff: the 3D view (Vista 3D), 2026-12-17

*A dated record, written at the end of the session of 2026-12-16 for the next session to pick up the same line
of work. Where it and `VISTA_3D_PLAN.md` differ, check the code and git: this note is the later word only on
what it says was done on 2026-12-16.*

**Read first:** this note, then `docs/view/VISTA_3D_PLAN.md` (the plan and Daniel's rulings), `studio/README.md`
(the studio's hard rules), and the day's record with every picture and figure:
`docs/shots/vista3d/2026-12-16/README.md`.

## 1. Where it stands

The 3D view is one page, `/vista3d`: `static/vista3d.html` and `static/vista3d/main.js` (Three.js, vendored in
`static/vendor/three/`). Its look is data in `studio/voxels.json`. It only reads the simulation
(`/api/spectate/map`, `/state`, `/thoughts`).

Stage 2 of the plan is built through 2.6:

| Step | State |
|---|---|
| 2.1 to 2.3 | House kit, contact sheet, landmark shapes: built earlier |
| 2.4 | City faults. **Approved as built by Daniel, 2026-12-16** |
| 2.5 | Follow camera (`c`), bubbles, two season lights (dry, rainy). Merged |
| 2.6 | The concept's palette in the data. **Approved by Daniel, 2026-12-16** |
| Ported from the 2D view | Rain, sea glints, night with lit windows and lanterns, ships and trees that move, splashes, the crowd going in under rain, cloud shadows, the ambience and the town's music |
| After Daniel's live run | A map redraw writes only the changed tiles; windows on every wall of a house; trees swing |
| Shadows | Seen, sharp and warm: branch `vista-3d-shadows`, see section 2 |

## 2. Git, as left

- `main` has everything up to pull request #97.
- Branch `vista-3d-shadows` holds the shadow work and this note. Look at GitHub for its pull request and
  whether it is merged; Daniel asked for it to be pushed, and a merge needs his word.
- The shadow work changed the dry light Daniel had approved (he asked for warm crisp shadows; he had not seen
  the result when this was written). It is his to approve.
- An untracked folder named `--help` may sit at the root of the worktree used that day: test pictures left by
  a QA run. It is not part of the work and must not be committed.

## 3. How to see it and check it

```
python play_server.py --spectate --no-browser --map cartagena_real --start 1586
```
Then `http://localhost:5000/vista3d?follow=1`. Click once for sound. Keys: `c` follow, `m` sound, `f` whole
city, `0` plaza, space pause, right arrow one turn.

URL switches worth knowing: `shot=<view>` (a fixed paused view: all, plaza, close, harbour, street, follow,
back), `season=dry|rainy`, `rain=0..1`, `day=0..1` (0.95 is night), `music=0`, `amb=0`, `perf=1`, `sheet=N`
(contact sheet pages), `smap=4096` and `sfit=0` (the old shadow size and spread), `soft=1` (the old blur),
`sun=x,y,z` (another sun), `fullground=1` (rebuild the whole ground on a redraw).

Checks, all of which passed at the last commit:
- `python tools/voxel/voxel.py check` (the look data can be built as written).
- `python -m pytest tests/view/test_voxel_kit.py tests/whole/test_structure.py -q` (7 tests; needs Python 3.12).
- `python tools/qa/shots3d.py <base> <out_dir> [views]` takes the fixed pictures in software, in the dry
  light, with a 4096 shadow map; a view takes about a minute.
- `node tools/qa/fps3d.mjs <base> quick <out_dir>` reads the frame time on the machine's own graphics chip.

Every visual or performance change leaves before and after pictures and the measured figures, with a README,
in `docs/shots/vista3d/<date>/` (Daniel's rule).

## 4. Open, in the order I would take it

1. **Daniel's verdict on the shadows and the changed dry light**, from a live run. Two things nobody has
   seen: the 8192 shadow map on a real graphics chip (only its frame time was read), and the trees' swing.
2. **Studio QA's palette findings**, none acted on (`docs/archive/reviews/2026-12/2026-12-16_studio-qa_vista3d-palette.md`):
   the street is darker than the concept's cream; a block's bare plot is greyer than the concept's brown;
   plaza and beach sand are nearly one colour from afar; leaves are close to the garden ground; white and
   blue walls are cooler than the concept's; the concept's stalls are thatch, ours cloth. Several are
   Daniel's to rule on; the note lists which.
3. **The rest of the light.** The rainy light is a placeholder and still takes the sky's own colour for its
   shade. Darkened corners where walls meet the ground (the concept has them) are not started and their cost
   is not measured. The contact sheet was not rendered again under the new light, and the shadow work has
   not been through studio QA.
4. **The sea's edge**: shallows, foam, a swell. Not started.
5. **People**: still Claude's stand-in; they need their own approved picture (plan, Q2).
6. Older open items: no line-of-sight check for the follow camera, bubbles are not kept apart, right-drag
   springs back while following; in 2.4, houses against the cathedral's long sides and roofs that meet.
7. Stage 3 (inside a building) and stage 4 of the plan are not started.

## 5. What Daniel has ruled, 2026-12-16

- Two seasons of light, dry and rainy, very different; not four.
- The follow camera glides to the next speaker; one voice a turn.
- Bubbles and name tags are for developers; their size is not a concern.
- The palette taken from the concept is approved; step 2.4 is approved as built.
- Shadows are to be warm and crisp, as the concept's.
- He heard the ambience and found the animals, waves and wind good. "no spanish music" was read as "the music
  is missing" and the town's music was added to the 3D page; he has not yet said whether that reading was
  right. `?music=0` turns it off.

## 6. Traps

- A measured figure from a hidden browser on a busy machine moves by a factor of two between runs: take
  several, and say how many.
- The shot tool draws in software. A page that waits on `requestAnimationFrame` never finishes there: the
  staged map redraw skips its waits when `shot=` is set.
- Two direct screenshots compare only under the same light: pass `season=dry`.
- The sun and the buildings do not move, so the city's shadow is drawn once (`light.shadows.redraw`); people
  cast no real shadow and get a patch under the feet.
- A mouse click does not reach a bubbling listener in the 3D page (the camera controls take it): the sound
  modules listen in the capture phase for that reason.
- `studio/voxels.json` is rewritten whole by scripts (`json.dumps(..., indent=2, ensure_ascii=False)` and a
  final newline); keep that form so diffs stay small.
- The studio's rules stand: colours and looks are approved only on Daniel's word; review agents report and
  never fix; the view only reads the simulation; nothing private in anything committed.
