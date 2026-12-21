# Handoff: the 3D view (Vista 3D), 2026-12-14

*A dated record. Since it was written (2026-12-15): Daniel approved the concept picture for buildings and light only, the studio QA reviewed stage 1, the fountain and lanterns got shapes, and the frame rate was measured and the shadow changed. `VISTA_3D_PLAN.md` has all of it (status line, sections 12 and 13).*

**For:** the next session, on Daniel's other laptop · **From:** the session on the work laptop, branch `vista-3d` ·
**Read with:** `docs/view/VISTA_3D_PLAN.md` (the plan, Daniel's rulings, stage 1 as built) and `studio/README.md`.

## 1. In one paragraph

The game has a second view of the city in 3D boxes, at `/vista3d`. It reads the same data as the 2D stream view
and changes nothing in the simulation. Stage 1 (the city as plain blocks, box people walking) is built, committed
and was watched by Daniel on the real map to turn 89 ("looking really good"). Stage 0 (one concept picture that
sets the 3D look) has a result waiting for Daniel's verdict. The work moves to the other laptop because that one
has no application allowlisting, reaches xAI and Gemini, and holds the studio's `art_raw/` and spend ledger.

## 2. How it works, plainly

- **The game draws the 3D city itself, in code, every frame.** Nothing in the 3D view is a generated image or a
  generated 3D model. Each building is a stack of boxes: a body, a stepped roof, a door, sometimes a balcony. Its
  height is read from the building's approved 2D sprite. The colours and shapes come from `studio/voxels.json`.
- **The concept picture is a target, not a part of the game.** It is one picture of what the city should look like.
  The model was given our own stage-1 screenshot and asked to repaint the same view as Cartagena in 1600. Once
  Daniel approves it, its colours go into `studio/voxels.json` and the details it shows (wooden balconies with
  railings, coloured houses on the plaza, palm trees, wattle market stalls) are built in code, one at a time, and
  each is compared with the picture.
- **The image model never makes the game's 3D.** No model on SJinn outputs 3D. Language models write specs and
  judge screenshots; code builds the blocks (plan §6).

## 3. Where things stand

| Item | State |
|---|---|
| Plan | `docs/view/VISTA_3D_PLAN.md`; ruling V18 in `DECISIONS.md` |
| Stage 1, the city in blocks | Built and committed (`9265ec4`). Both maps. Daniel watched it |
| Stage 0, the concept picture | One result, **waiting for Daniel's verdict**. Task and link in `studio/voxels.json` → `concept` (`python tools/voxel/concept.py status`). Not reviewed by the studio's QA yet |
| Frame rate on a real graphics card | Not measured. Open `/vista3d?fps=1` |
| Q1 (second view or stream view) | Daniel answered "Yes"; read as "second view until stage 4 passes". To confirm |

**What the concept picture gives, and does not.** It gives the buildings: plaza houses in ochre, pale blue and rose;
dark wooden balconies with railings; timber-and-wattle market stalls under thatch; palms; warm late light from the
left. Ordinary houses stay white with clay roofs. It does **not** give the people: they are a few pixels tall, so
their dress cannot be read. Redoing the box people (Q2) needs a second picture: a close street scene, or a sheet of
figures, made the same way.

## 4. Continue on the other laptop

```
cd <the Cartagena1600 folder on that laptop>
git fetch origin
git switch vista-3d
python play_server.py --spectate --no-browser --port 5001 --map cartagena_real
```
Then open `http://127.0.0.1:5001/vista3d?fps=1`. Keys: drag turn, wheel zoom, right-drag move, space pause,
→ next turn, `f` whole city, `0` plaza. Open `/spectate` or `/vista3d`, not both: each plays turns on its own clock.

Screenshots for review: `python tools/qa/shots3d.py http://127.0.0.1:5001` → `logs/vista3d_shots/`. It uses the
Chrome or Edge on the machine (set `C16_BROWSER` to choose). Paths are made absolute inside the tool: a relative
profile path made Chrome hang.

The concept: `python tools/voxel/concept.py status | emit | record <task> <url> | approve | reject --why "..."`.
`art_raw/` is not in git: the reference image and the result are at the links in `studio/voxels.json` → `concept`.
**The spend of this one image is in the work laptop's ledger only:** add the same entry to `art_raw/ledger.json`
on the other laptop (`"stage": "vista3d-concept"`, dated 2026-12-14), so the studio's total stays true.

## 5. Next steps, in order

1. **Daniel's verdict on the concept.** On yes: `concept.py approve`, then take the palette from the picture into
   `studio/voxels.json` (`walls`, `roofs`, `ground`, `light`). On no: `concept.py reject --why "..."`, change the
   `lines` in `voxels.json`, `emit`, submit, `record`.
2. **The studio's QA** (`studio/crew/qc.md`, a fresh subagent) on the stage-1 screenshots and the concept picture,
   before anything is shown on a stream. Its checklist is written for the 2D view: A (buildings), B (ground), E
   (people) and F/G (screen, text) apply; the isometric-only items do not.
3. **A picture for the people** (Q2): a close street scene of box figures in 1600 dress, made like the concept.
4. **Stage 2** (plan §9): specs and the generator for each building kind; the landmarks by specs (Q5); the follow
   camera; then stage 3, inside a house. Stages 2 onward come after the release candidate of 2026-12-29 (Q3).

## 6. What the other laptop's access changes

- **Gemini.** Daniel ruled "no keys, chat only" (Q4) on the work laptop, where the reason was simple: one less key.
  The other laptop reaches Gemini's API, but the ruling stands until Daniel changes it. Until then: Daniel pastes
  the screenshots and the review prompt into Gemini chat and pastes the answer back.
- **If a Gemini key is ever added for the studio, it must not be called `GOOGLE_API_KEY` in the game's `.env`.** The
  game's brain takes the first key it finds and Gemini's comes first: the houses would start talking through Gemini
  and spending on it. Check that laptop's `.env` before any run.
- **Grok (xAI)** answers from the other laptop. Its studio role is unchanged: Daniel's concept riffs and polish in
  Grok chat. If Grok is used to redraw the concept, the result goes through `concept.py record` like any other.
- **The local model** port rule (8091 for the studio, 8090 for the bake-off) only matters where the bake-off runs.

## 7. Traps met on 2026-12-14

- **A server whose output goes to a file crashes on every turn** on Windows: the engine prints a box-drawing line
  and the file's encoding (cp1252) cannot hold it. A server in a terminal is fine. This is on `main` too, not new;
  a one-line UTF-8 setting at start fixes it (Daniel to say when, given the freeze).
- **Port 5000 is often already taken** by an old server; the server refuses to start and says so. Use `--port 5001`.
- **Headless screenshots render in software**: they show the picture, never the frame rate.
- **The work laptop's shared Python has no Flask**: use the game's own `.venv`.
