# c16-tracer — a seized building through the spectator view, report.html and run.txt — 2026-12-17
**Status:** AMBER — nothing breaks, but a house that loses every building keeps walking to work at home, and the stream feed shows only 3 of 19 CENSO events and cuts the seizure line mid-number.
**Level:** 3 (asked by the caller; nothing run changes code). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** commit 185a7ee on `censos` (PR #101), worktree `c16-censos`; working tree clean except this note.

## Bottom line
- The spectator view and the report never hold a sim building by owner, so a building with owner None, or one that changes house, causes no exception, no stale sprite, no duplicate. Nothing is drawn or walked to per building.
- Two gaps for a viewer: (F1) a house with no building left still shows "trabaja en su casa" for the rest of the run; (F2) the ticker cap `[:8]` and a 140-character cut hide or truncate CENSO lines. Both are cosmetic and none are in the engine.

## What I ran
Docker image `cartagena-game:latest` with the worktree mounted read-only (so nothing was written in it). Flask's test client in-process: `POST /api/spectate/step` 200 times, then `GET /api/spectate/state`. Seed 1700, scenario `cartagena_1600`, `START_1586_THIRDS=True`, map `cartagena_real`, the offline brain, decisions to devnull. Second run with `RunRecorder` (root in the container's /tmp) and `rec.finish()`, which writes run.txt and report.html. Both runs repeated to turn 200.
- Run A seized 5 buildings (turns 133, 170, 170, 190, 200), sold 4 (135, 172, 172, 192), one still open at 200. All 200 steps answered 200; no exception.
- Run B (same seed): `rec.meta["errors"]` empty; turns.jsonl, run.txt (4.7 MB), report.html (72 MB), world saves all written.
- The two runs did not seize the same buildings or sell to the same buyers (the tejar went to Compañía de Algodón in A, to Saladero El Ancla in B). Cause not found; the spectator route also runs the brain's background thread. CANNOT TELL whether that is the brain or something else; tools/golden.py runs of the engine alone are deterministic.

## Path (read, and confirmed by the runs)
1. Seizure: `c1600/systems/censos.py:296` `_seize` sets `b.owner = None`, `house.buildings.remove(b)`; the building lives only in `CensoBook.remates[rid]["building"]` until `censos.py:352` `_sell` calls `buyer.add_building(b)`.
2. Events: `engine.py:1452` extends `turn_log["events"]` with `dict(e, name="CENSO")`; `turn_log["censos"]` is the snapshot (`censos.py:~395`), plain data.
3. Stream: `spectate.py:402` `_build_state` -> `_assign_homes` (`:208`) keyed by house name and fixed on first sight from `buildings[0]` (`:194`); `_errands` (`:234`) never reads buildings; `_smoke` (`:338`) reads each house's current `buildings`; `events = [_event_line(e) ...][:8]` (`:441`). The page prints them (`static/spectate.html:1535-1538`).
4. The 1586 layer: `ashes_view.Driver._tie` (`c1600/map/ashes_view.py:~235`) ties map houses to building objects from `sim.burned_1586` and gets the stage from `obras.condition_of(b)`, not from an owner. At turn 200 no tie pointed to a building owned by nobody (0 of 447); none of the 5 seized buildings was in the tie list.
5. Report: `run_record.py:255-256` -> `SimEngine.export_txt` (`engine.py:~3185`) and `export_html.build_html` (`export_html.py:162`). They read `turn_log["agents"]` by position and `events` by name; they have no CENSO-specific code.

## Findings
**F1 (AMBER, run): an emptied house is shown at work forever.**
- `spectate.py:262-263`: any non-bankrupt house with no trade, fleet or merchant event gets `("work", home, "trabaja en su casa")`. After its only building is seized the house is not bankrupt, so it gets this line every turn. At turn 141 to 200 of run A, Tejar de Turbaco, Horno de Ladrillo, Aserradero del Río and Calera de la Bahía (no building, gold 12 to -15 PoE) all stayed at "trabaja en su casa", the walking actor going to its home tile. Their home is the tile they were given on turn 1; it was not lost.
- The same holds in run.txt: "[active] workers=0/0 ... cap=—" (e.g. Tejar de Turbaco, 11.8 PoE) and in report.html (card with 0 workers, no BANCARROTA badge).
- Reproduce: the script is in the steps above (200 steps, then read `agents[*].doing` for houses with `buildings == []`).
- Direction: choose a state for a house with no building (for example a different errand line); it is a design choice, no engine invariant.

**F2 (AMBER, run): the stream feed loses most CENSO lines and cuts the long one.**
- `spectate.py:441` keeps the first 8 of the turn's events (21 events in a busy turn), and CENSO events are appended late (`engine.py:1452`). Counting the events that fell within the first 8 across 200 turns (run B): 3 of 19 (taken 1 of 11, redeemed 0 of 2, seized 1 of 3, sold 1 of 3).
- `_event_line` (`spectate.py:280-311`): "CENSO" is a raw id, so the name is dropped and the text is cut at `desc[:140]`. The seizure line is about 150 characters: the feed showed "... (remate-14, postura 23". The sale line ("...47 vuelven a Tejar de Turbaco.") fits.
- Direction: put the convent's events ahead of the cap, or add `CENSO` to `studio/world.json` "events" for a short wording.

**F3 (low, read): smoke after a sale comes from the buyer's home.**
- `_smoke` (`spectate.py:338`) lists the house's own buildings, and the chimney is chosen near the house's home (`spectate.html:2033`). A bought tejar therefore smokes near the buyer's door, not where the building stood. The same is true of any building, since the map keeps no sim building except in the 1586 ties. Not specific to censos.

**F4 (low, read): the report has no convent section.**
- `export_html.py` and `export_txt` list the CENSO events but nothing from `turn_log["censos"]` (fund, lent out, open remates); the buildings still held by the convent in an open remate are in no house, so the city drawing (`export_html.py:112-126`, random placement per owned building) leaves them out. Nothing breaks.

## Acknowledged
None met.

## Checked and sound
- 200 stream steps and a final `/api/spectate/state`: no exception; `houses_stage` and `smoke` present.
- No building drawn twice or vanished in the stream: the 447 map houses are tied to buildings by object, and each building's stage follows its condition.
- No worker walks to a seized building: errands go to the house's home, the market, the dock or the palace.
- The new owner's house keeps the home it was given; the old owner's is unchanged.
- `RunRecorder.finish` wrote every file with no error, with seized, sold and open remates in the log; JSON dumps of `turn_log["censos"]` (`default=str`) are fine.
- Building names: "toma el tejar de Tejar de Turbaco" reads oddly (house and building share a word) but is correct.

## Not checked
- The page's JavaScript was read, not run (no browser); `spectate.html` takes only the `/state` payload, which holds no buildings.
- A seized building that is in the 1586 tie list (a damaged one): none of the five was. The code derives its stage from `obras.condition_of`, which is owner-free.
- The 72 MB size of report.html: not compared with the base branch; the CENSO key adds little. CANNOT TELL.

## Asks
- None.

## Next
- Next: Tomas - the run-to-run difference in the spectator route (same seed, different seizures and buyers) is unexplained; check whether it is the brain thread or a source of randomness in censos.

## State I left
- `_crew_scratch/walter/` deleted. Nothing written to `logs/` (worktree mounted read-only; the recorder's folder was inside the container's /tmp). The container was started with `--rm`.

## About my brief
- The brief's claim that homes are "assigned per building" is not so: they are per house name (`spectate.py:208`).
