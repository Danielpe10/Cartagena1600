# c16-qa — branch `human-seat`: re-check after "fixes from the crew's first review" — 2026-12-04
**Status:** AMBER — every fix claimed holds in the cases I ran, and nothing in the simulation moved; what is left is a desk that can be left sealed with no way on from its own buttons, no test for any of the fixes, Sofia's finding 4 only partly closed, and K11 waiting for Daniel.
**Looked at:** commit `f157a9a` on `human-seat` (4 commits on `main` at `139666e`); the fix commit against `6801202`. Working tree not clean, all from other sessions: two modified map PNGs, `_review_out/`, `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`, `docs/archive/reviews/2026-12/2026-12-04_c16-definitions_human-seat.md`, an uncommitted section 17 in `docs/world/GAME_CONCEPT.md`, and the scratch subfolder `_crew_scratch/danilo/`. I read section 16 as committed.

## Bottom line
The RED is gone: the desk's state answers with a letter waiting, a turn passes only after a seal, a continued game is now the same game turn for turn (24 of 24 turn logs identical, fleet ids included), and the host refuses other sites and other host names. The branch can merge as far as the simulation is concerned. Before it does, give the desk a way on when a turn is sealed but not run (new finding A). Add at least one test that drives the seat host: today the suite passes with any of these fixes taken out (new finding B). K11 still needs Daniel's ruling.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, scenario `cartagena_1600`, seed 1700, house Casa Aguirre unless I say otherwise. No model was called and no Flask server was started. I drove `tools/seat_play.py`'s own `main()` in-process with `app.run` switched off and Flask's test client. Its `ROOT` pointed at my scratch subfolder (so the save and the sitting log went there), `DECISIONS_FILE` went to `os.devnull` and the brain's journal to scratch. One `main()` per process; a continued game is a new process, as on the laptop.
- Gate: `pytest tests -q -p no:cacheprovider` gave 131 passed (45 s). The same with the test files in reverse order: 131 passed (37 s). `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged. The fix commit adds no test.
- `p1`: every route with a non-GET method listed from `app.url_map`. Origin and Host cases against the `before_request` check, each route the page needs, two seals at once from two threads. Then 40 turns with the town on: a SAY and a GIFT at turn 4; at turn 8, three SAYs (the gate refuses the third) and a gift the gate refuses. State read after every turn.
- `p2`: process A played a new game for 24 turns with a SAY and a gift at turns 5 and 15, copying the save at turn 12. Process B continued that copy with `--seed 999` and played turns 13-24 the same way. I compared the full turn logs, plus the ledgers, the town's `said`/`wants`, the order table and the shipment counter at turns 12 and 24.
- `p3`: a PRICE order for the seat and one for a rule-played house (expiry 5) before the save at turn 3, then a continue with `--turns 6` played past the end. One decide and one preview carrying three 2 MB fields.
- `p4`: 60 turns with the town on: every head's traits and want each turn, and `caught`/`convicted` recounted from the turn logs against the ledgers.
- `p5`: 30 turns watching whether a letter from the town shows on two turns, then a seal without a step.
- The merchant seat (`--house "La Casa Flamenca"`), and `seat_desk.local_call` with `file:` and `https:`.
- Unexplained money in `p2`: at most 0.01 a turn.

## Earlier findings (my note `2026-12-04_c16-qa_human-seat.md`)
1. **FIXED (run).** `seat_play.py:213-214` sets `char` before the letters loop. Letters were waiting at turns 23-28 of `p1`, and the state answered 200 on all 40 reads. No 500 in the 24-, 30- and 60-turn runs either. `seat.js:271-272` now shows the error if the state fails.
2. **FIXED (run).** An unsealed `POST /api/spectate/step` stands still (`seat_play.py:176`; turn 1 stayed 1). `POST /turn`, `POST /end_run`, `POST /directives`, and POST, PATCH and DELETE on `/api/player/*` answer 409 (`:191-192`). Those are all the non-GET routes the app has besides the seat's own. So Space and ArrowRight, and the plain `/spectate` page, no longer pass a turn before the seal.
3. **FIXED (run).** `seat_desk.py:50-51` reloads `agent_actions` only for a new game. Both entries of the order table at the save (the seat's, expiry 10^9, and the rule-played house's, expiry 5) were there after the continue.
4. **FIXED, as a refusal (run).** `seat_desk.py:62-64` stops with "La Casa Flamenca is a merchant house … Houses that can be held: …". `agent_actions.partners` still fails for a house with no buildings, as section 16 says.
5. **FIXED (run).** With the town on, continued at turn 12 and played to 24, all 24 turn logs are byte-identical to the uninterrupted game, fleet ids included (`seat_play.py:368-371`). The ledgers, `Town.said`, `Town.wants`, the order table and the shipment counter are equal at turns 12 and 24. Not saved, and harmless: `Town.news`, the town's words of the loaded turn, so the desk opened after a continue shows none for that one turn.
6. **FIXED (run).** `--seed 999` on a continue still gave seed 1700 to the town and the brain (`seat_play.py:338-339`). `--turns 6` on a continue ended the game at 6 (`:342`). A small gap is left: the help (`:307`) says a continued game ends "as saved", but `--turns` now overrides the save. A `--turns` below the saved turn ends the game at once.
7. **FIXED (run).** `seat_town.py:141-145` draws a want once per (house, head, successions). 60 turns, 52 persons, 0 changes of traits or want.
8. **FIXED (run).** `seat_ledgers.py:33,71-72`. Over 60 turns, the recount from the turn logs (2 `caught`, 4 `convicted`) equals the ledgers' deeds house by house.
9. **FIXED (read).** `GAME_CONCEPT.md` §14, `seat_ledgers.py:4` and `seat.js:97` now say stock at half. `_worth` uses `_STOCK_FACTOR` 0.5.
10. **FIXED (run).** The gift option is gone from the letters (`seat.js:158`). The town answers from the turn log's events (`seat_town.py:176-187`). At turn 9 it answered the two SAYs that passed, and neither the third SAY (refused, "más de 2") nor the refused gift. A SAY or a gift sent at turn N was answered once, at N+1, and never again (40 turns). The gift event appeared once. When one house gets both a letter and a gift, it answers once (one answer per house per turn, as before).
11. **NOT (read): left for Daniel.** K11 on the branch `crew` still says "only the tests write or load a save". The host still writes one every turn: 2.3 MB at turn 24 in `p2`. Section 16 says so plainly.

## Sofia's findings claimed fixed (`2026-12-04_c16-security_human-seat.md`)
- **1. FIXED (run).** These were refused with 403: a foreign `Origin`, `Origin: null`, a `Host` of another name (`localhost.`, `[::1]` and a rebinding name included), a foreign preflight, and a page on `127.0.0.1` calling with a `localhost` origin. An unsealed step stands still. Not part of the fix and not claimed: a backup of the last save.
- **3. FIXED (run).** `git check-ignore` covers `runs/saves/` (`.world`, `.desk.json`, `.old`, `.tmp`) and `_crew_scratch/`.
- **4. PARTLY (run).** Only the lengths of the lists are capped (`seat_play.py:152-154`): 10 orders, and 10 letters of 400 characters. One decide whose `say`, `plan` and orders carried 2 MB strings grew the sitting log by 20 MB, and one preview by another 20 MB (`:268`, `:291` log the orders whole). There is no limit on the body size, and the deep copy under the lock is unchanged. Now reachable only from this machine (finding 1).
- **7. FIXED (run).** Two seals at once from two threads gave 200 and 409 (`seat_play.py:284-288`).
- **8. FIXED (run).** `--local file:///…` stops with a message (`seat_desk.py:74-75`); `https:` is accepted.
- 5 and 6: not claimed; not re-checked.

## New findings
A. **(run on the routes; read on the page) A sealed turn that was not run cannot be moved on from the desk.** The desk never reads `st.decided`. After a seal without a step, the state says `decided: true` on the same turn. "Sellar" and "Pasar vueltas" both get 409 (`seat_play.py:276-277`): `seal()` shows the error and returns without stepping (`seat.js:248-249`), and `skip()` breaks (`:261-262`). With the page paused, as `/play` is by default, nothing moves until the person presses ArrowRight or Space, which the desk never mentions. Three ways in: a reload or a closed tab between the decide and the step; a step that fails; or `step()` returning at once because another step is in flight (`spectate.html:1293`, possible once Space has un-paused the page). Reproduce: `POST /api/seat/decide {}`, skip the step, `GET /api/seat/state` (turn 31, decided true), then `POST /api/seat/decide` (409); only `POST /api/spectate/step` moves on to 32. The 409 on a second seal is older than the fix. Until the step route started waiting for the seal, though, a running `/spectate` tab could move the turn on; now nothing but the keys can. Breaks: the desk's own path from one turn to the next. Direction: when `st.decided` is true, have the seal button call `step()`.
B. **(read) No test covers any of the fixes.** No test imports `seat_play`, `seat_town`, `seat_ledgers` or `seat_desk`, so putting any of the defects back (finding 1's unbound name included) leaves the suite at 131 passed. Sofia's note asked for two of these tests. Direction: one test that drives `add_routes` with the test client, covering the state with a letter waiting, the unsealed step, a foreign Origin, the double seal, and a continue compared with an uninterrupted game.
C. **(read) The plain `/spectate` page on this host replays one turn.** Un-paused by default, it asks for a step every SPEED seconds. Now the step stands still, so `applyState` sends the same turn's errands and coins round again each time, under the label "en vivo" (`spectate.html:1462`, `:1254-1276`). After a seal, its tick may be the one that runs the turn. That turn runs once and is counted once (the second step stood still in `p1`). Cosmetic. Direction: skip `applyState` when the turn did not change.

## Acknowledged
- K3: the save is a pickle, loaded from a fixed path chosen by `--house`; inside the limit.
- K4: module state shared in the process (the shipment counter the host now puts back).
- K6: the brain's memory is not saved; no effect on the turn logs in `p2`.
- K1/K2: the routes still have no sign-in and CORS is still open. The new check narrows K1 and K2 for this host and does not change them.

## Checked and sound
No simulation file changed; the gate, the golden run and the test order are the same. `seat_state` now takes `_step_lock`, a plain (non-reentrant) `Lock`. Nothing it calls takes the lock again. The brains `wire` gives orders to call `agent_actions` directly; the plaza has no `on_action`; `spectate._apply_action`, the one function that takes the lock, is never wired here. No run hung under a 15-minute watchdog, two-thread seals included. The page's own needs pass the check, with and without its own `Origin`: `/play`, `/spectate`, `/static/seat.js`, `/api/spectate/map`, `/state` and `/thoughts`, `/api/seat/state`, `/`. A page opened on `127.0.0.1` works too. The first turn, a continued turn and the end: the desk opens undecided on the first and the continued turn. At the end the step stands still, the state says over, and decide and preview give 409. A town letter is not shown twice on consecutive turns (30 turns). Unexplained money stayed at or under 0.01 a turn. Section 16's statements match the code; it says "`/directives` refused", and a GET of `/directives` still reads, which changes nothing.

## Not checked
A real browser (no browser run): finding A is read on the page side. The author's 30-turn live-host run (its script is not in the branch). `--neighbours` (needs a model server). Sofia's 5 and 6 (not claimed).

## Asks
- K11: re-rule it for the seat host (keep every turn / every N turns / only on exit), or keep it a finding? (Unchanged from my first note.)

## Next
- Next: Walter - trace the desk in a real browser: a seal followed by a reload, and a seal while the page is un-paused (finding A).
- Next: Sofia - a decide or a preview carrying a large body, and the sitting log's size (her finding 4, partly closed).

## State I left
`_crew_scratch/tomas/` deleted at the end. My saves and sitting logs were written inside it; `runs/saves/` was empty before and after. `logs/` gained only what the test suite itself appends. I left the other sessions' files listed under "Looked at". `_crew_scratch/danilo/` was there at my start and gone at my end; I did not touch it.

## About my brief
To run the host without `app.run`, I had to monkeypatch `seat_play.ROOT` and `seat_desk.setup` so that the save, the sitting log and the decisions file stay out of the owner's folders. The host has no option for a save folder or a log folder; one would make it testable and would also serve finding B.
