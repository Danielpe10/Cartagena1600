# Cartagena 1600 — art and map workstream: handoff (2026-12-02, night)

Read this first, then `studio/crew/art_director.md` (how the art and map work is done), `studio/README.md` (the dated log) and `studio/crew/qc.md` (the reviewer's checklist).

## Where things stand
Spectator view of the real-plan map: `python play_server.py --spectate --map cartagena_real --port 5001`,
then open http://127.0.0.1:5001/spectate (Ctrl+F5 once after changes). The default port 5000 may be held by an
old server: if the view looks unchanged, it is almost always an old server or a missing `--map`.

Done tonight, all approved by Daniel and published on the laptop (last commit 5feb222):
- **Walls (option A):** drawn wall dressed in the approved stone; mipmaps (no grain at mid zoom); fitted art
  slope 0.5364 (no corbel steps); garitas, posterns and moss cut from `walls-across-1`.
- **Plaza Mayor:** `plaza_set` composed square: cathedral (west, front +c), arcaded row, governor's palace and
  cabildo (north, either side of Calle Real), own paving, fountain, justice column, stalls; one stroll in six
  ends there.
- **Doña Dhyna Luna** (Daniel's grandmother): `notables` entry; Finca Medialuna (east of the Media Luna causeway)
  → her amiga by the Plaza de la Trinidad with pupils Isabelita and Juanita → sometimes the Plaza Mayor.
- **Plaza de Mercaderes** (1600 name of the Plaza de los Coches): merchants' arcade, **María Mulata** (name chosen
  by Daniel; flagged once that "Mulata" was a casta term, his call) at her fruit and flower stall, Boca del Puente
  shown under construction (`wall.gate_art`), two stonemasons.
- **Walking fixed:** city ↔ Getsemaní crossing (was impossible), Media Luna causeway lands on the mainland track,
  gate cheeks closed, passage plus approach lane open, walkers hidden where the wall stands between them and us.
- **Tools:** `art.py publish <sheet>` merges one sheet and deletes nothing; the full publish refuses when approved
  sprites are not packed in that copy.

Spend: 7,300 credits (about $4.38) on SJinn in total.

## Open items, in order
1. **Walkers beside the wall read as standing between the merlons.** Failed review 3 times; tuning stopped.
   Next approach: test each walker's feet against a pixel mask of the wall as drawn, not against tiles. Same family
   as the old "people behind towers read as on them".
2. Nits logged: palm over the lantern by the cathedral steps; crowd bunching at wide zoom; floating money numbers
   overlapping or clipped at the edge; postern opening tapers; garita finial ragged; grass strip under a bridge;
   small square icons over speakers; repeated merchant dialogue templates (other session's area).
3. Map items from before: Bocagrande reads as a lattice from far; Manga and Bocagrande have no road into town; a
   track on the beach; a stray orange fragment by the castle; the rowboat clips the galleon.
4. 18 clipped Grok redraws, 5 never sent (baluarte_alto, bateria, bodega, bodega_grande, bohio).
5. Tell the other session: `engine.py` keeps `sim.log` in memory (~400 KB a turn): keep the last N turns, write the
   rest to disk. Then an 8-hour soak run.
6. The laptop's git shows `static/tileset.png`, `static/characters.png` and their previews as deleted; not this
   workstream's doing; ask Daniel before restoring.

## Lessons (the rules that cost us time)
- **Reviewer before Daniel, every time.** A fresh subagent with `studio/crew/qc.md`, reporting only. It caught
  real problems in every round tonight.
- **Same item fails twice → stop tuning, change approach, take stock with Daniel.**
- **Measure the art before trusting it:** the wall art's slope was 0.536, not 0.5; plaza sheets face +c, not +r;
  set footprints to the art as drawn ([along c, along r]).
- **Never run the full `art.py publish` in the cloud copy:** it rebuilt the manifest from what was packed there and
  wiped the sprite folders twice. Use `publish <sheet>`; `--preview` only in the working copy, never Daniel's.
- **Flags are not arguments:** strip `--flags` before reading positional args.
- **A named character's spot needs open ground in front of it (down-screen)** and its own clear tiles while it
  stands; choose spots by computation, not by eye.
- **Only the low-c and low-r sides of a square can show a front to it** in this view; put grand buildings there.
- **Check routes with a path test**, not screenshots: the city ↔ Getsemaní bridge had never been crossable.
- **Empty per-place spec must mean "nothing added"**, not "fall back to the default" (a cross ended up inside the
  fountain).
- **When a reviewer contradicts my own context, check the pixels**, not my notes.
- Spend is announced before it is made; sheets go to Daniel for approval before publishing on his laptop.

## How the hand-off to the laptop works
Cloud copy `/home/claude/game`; laptop repo via the device bridge. Bundle files to
`/mnt/user-data/outputs/cg/`, `device_commit_files` into `static/music/_to_delete/`, check md5, copy into place,
commit named files only (the other session has uncommitted work), move stale `.git/*.lock` aside before and after.
Daniel runs `python tools/art/art.py sync` to pull new sheets (the cloud cannot reach SJinn's file host).
