# c16-qa — branch `land-human-seat`: is the human seat, ported into `c1600`, fit to merge? — 2026-12-06
**Status:** AMBER — the port holds in every case I ran (gates, routes, static files, saves, a continued game equal to an uninterrupted one); what is left is a test that does not check what it says about a continued game, a test that writes to the owner's `logs/`, and several stale statements in documents.
**Looked at:** commit `0bdb59f` on `land-human-seat` (`human-seat` at `070a44c` plus `main` at `46c6f94`); working tree clean. `origin/main` has since moved one pull request (`ee23463`, `runs/main.py`); a trial merge (`git merge-tree --write-tree`, which adds loose objects and moves no branch) is clean.

## Bottom line
Fit to merge as far as the simulation is concerned. The branch changes no file under `c1600/`, so the golden run and the save's code version are those of `main`. The seat imports only the package (no old module name is loaded) and takes every order through `agent_actions`. With the town on, a continued game gave the same turn logs as an uninterrupted one, byte for byte. That held at two save points, with another `--seed` and with another `PYTHONHASHSEED`. Before or soon after merging, make `tests/test_seat.py` play turns after the continue (finding 1) and send the test's logs out of `logs/` (finding 2). Findings 3-5 are wording.

## What I ran
Interpreter: the one this machine has (Python 3.13; CI uses 3.12, not tried). `PYTHONUTF8=1`, scenario `cartagena_1600`, seed 1700, house Casa Aguirre unless I say otherwise. No model was called and no Flask server listened. I drove `tools/seat_play.main(serve=False)` in-process with Flask's test client and `--dir` pointing into my scratch subfolder. `DECISIONS_FILE` went to `os.devnull` and the brain's journal to scratch. One host per process, and a new process for a continue.
- Gate: `tools/build_ontology.py --check` up to date. `ruff check .` passed. `pytest tests -q -p no:cacheprovider` gave 398 passed in 151 s, and 398 passed in 145 s with the files in reverse order. `tools/golden.py`: unchanged (1.4 s). `node --check static/seat.js` passed. `tests/test_seat.py` alone: 1 passed, about 4 s.
- `p1`: after `main()`, `sys.modules` was searched for 24 old names (`engine`, `agent_actions`, `spectate`, `play_server`, `worldstate`, `merchant`, `agents`, `cerebro` ...). None was loaded, and no `tools.*` second copy either. The probe also covered `app.static_folder`; `GET` of `/play`, `/static/seat.js`, `/static/spectate.html`, `/spectate`, `/`, `/api/spectate/map`, `/api/spectate/state` and `/api/seat/state`; and every non-GET rule of the app (20).
- `p2`: process A played a new game with the town on, with a different decision each turn (PRICE with a letter, HIRE with a GIFT, STOCK with SMUGGLE, nothing), and copied the save at a chosen turn. Process B continued the copy with the same decisions. I compared the turn-log hashes, the seat state's keys, the shipment counter, the order table's size, `Town.said`/`wants` and the ledgers. Runs: 24 turns saved at 10; 30 turns saved at 17 with `PYTHONHASHSEED` 0 against 4242; 20 turns saved at 10, continued plain and with `--seed 999`.
- A save written by the pre-move code (`070a44c`, exported into scratch, 3 turns played), then continued by the new code.
- `--house "La Casa Flamenca"`, and `--scenario default` with two houses (6 turns each).
- Defects put back (finding 1). I loaded a `sitecustomize` module from scratch, on `PYTHONPATH`, into `test_seat`'s child process, and applied the same patches in my own probes.
- `tools/local_model_check.py --url http://127.0.0.1:1 --turns 1` (a closed port on this machine), to see that it still imports.

## Earlier findings
From `2026-12-04_c16-qa_human-seat.md`:
1. Letter waiting breaks the state: **fixed (run)**. 200 with letters waiting at turns 25-29 of `p2`; the test checks it too.
2. Turns pass without the desk: **fixed (run)**. All 16 non-GET routes of the old UI answer 409 and the turn did not move. An unsealed step stands still.
3. Continue drops the order table: **fixed (run)**. 3 entries before and after the continue. Not tested: see finding 1.
4. Merchant seat: **fixed, as a refusal (run)**. The refusal message is printed; `agent_actions.partners` still raises for a merchant.
5. Continued game not the same: **fixed (run)**. Turn logs identical, fleet ids included. Since step 1 on `main`, the options projection restores the counter itself (`c1600/orders/agent_actions.py:2099`).
6. Seed from the command line: **fixed (run)**. `--seed 999` on a continue gave the same 20 turn logs.
7-10: **fixed** in my re-check. Not re-run one by one; the town's `said`/`wants` and the ledgers were equal across continues in `p2`.
11. K11: **closed**. Re-ruled by Daniel (`docs/project/DECISIONS.md` C12).

From `2026-12-04_c16-qa_human-seat-recheck.md`:
- A. Sealed turn not run: **fixed (read)**. `seat.js` `seal()` calls `runTurn()` when `st.decided`, and "Pasar vueltas" skips the decide. Not tried in a browser.
- B. No test: **changed**. `tests/test_seat.py` drives the host and fails if the step gate is undone (run). It does not catch a broken continue: finding 1.
- C. Plain `/spectate` replays one turn: **still open (read)**. `static/spectate.html:1359` still calls `applyState` with the unchanged turn the seat's step returns. Cosmetic.
- Sofia's 4 (body size): **fixed (run, by the test)**. 413 over 64 KB.

## Findings
1. **(run) `tests/test_seat.py` does not test that a continued game is the same game.** At `tests/test_seat.py:94-96` it continues a game that has already ended at turn 8 and compares only the ledgers, without playing a turn. I put three defects back one at a time, and the test passed with each:
   - `seat_town.Town.load` does nothing. Turn logs then diverge from turn 14 of a game continued at 10.
   - `agent_actions` is reloaded after the load, as before fix 3. The order table goes from 3 entries to 0.
   - The overrides are dropped from the saved module state. Again 3 entries to 0.

   The same patches undoing the step gate do make it fail (`assert 2 == 1`). Reproduce: a `sitecustomize.py` on `PYTHONPATH` that patches `seat_town.Town.load = lambda self, d: None` when `sys.argv[0] == "-c"`, then `pytest tests/test_seat.py`. Breaks: the commit's claim and `GAME_CONCEPT.md` §18 ("a continued game equal to the saved one"). Direction: save at turn 4 of 8, continue in a second process, play to 8, and compare the turn logs and the order table with the first run.
2. **(run) `tests/test_seat.py` writes to the owner's `logs/`.** The host runs in a child process, so `tests/conftest.py`'s redirection does not reach it, and `seat_desk.setup` reloads `agent_actions`, which puts `DECISIONS_FILE` back to `logs/decisions.jsonl`. One run of the test added 26,649 bytes to `logs/decisions.jsonl` and 118,963 to `logs/cerebro_journal.txt`. Breaks: `tests/conftest.py:2`, "no test writes to the live logs". Direction: have the driver set both files under `DIR` after `setup`, or give the host an option for them.
3. **(read) `docs/world/GAME_CONCEPT.md` has stale statements after the port.**
   - `:94`: "lines 549, 851, 1810, 1984, 2332, 2593" of `agent_actions.py`. The `PERSISTENT_HOUSES` checks are now at 621, 951, 1951, 2126, 2474 and 2735.
   - `:229`: the GOAL line is "about line 951" of `cerebro_cartagena.py`. It is at 994.
   - `:205`: "the options projection moves the shipment counter without putting it back" is no longer true.
   - `:231`: K11 "waits for Daniel's ruling". It was ruled as C12 on 2026-12-05.
   - The header still says "Last updated: 2026-12-03".

   The same stale claim is in a comment at `tools/seat_play.py:378`, under an import of `merchant` that is no longer used (`:377`; ruff F401). The save-and-restore around it is now harmless and redundant. Direction: update the line numbers or drop them, and mark K11 and the counter as settled.
4. **(read) The commit message says the seat "no longer put[s] the removed cerebro/ folder on sys.path", but `tools/local_model_check.py:14` still does.** It is harmless: the script imports through `seat_desk`, and it ran against a closed port. Direction: drop the entry.
5. **(read) Document map and structure are stale or misplaced.**
   - `docs/README.md:10` puts `GAME_CONCEPT.md` as a three-cell row into the two-column "Read in this order" table. It belongs in "What each document is".
   - `docs/project/STRUCTURE.md:102` (also on the new `origin/main`) says `human-seat` "use[s] old imports" and must be ported. Merged, that is false.
   - `tools/README.md` lists every script but the five seat ones (`seat_desk`, `seat_play`, `seat_town`, `seat_ledgers`, `local_model_check`).

   Direction: move the row, strike the STRUCTURE line, and add one row to `tools/README.md`.

## Acknowledged
- K3: the save is a pickle, loaded from a fixed path chosen by `--house` or `--dir`, inside its limit.
- K4: `PERSISTENT_HOUSES` and the order table are module state; the seat sets the cast for its process. One world per process.
- K6: the brain's memory is not saved. After a continue, the seat state's `options` (the "seen before" marks) differ on every turn; nothing else did. `news` differs on the continued turn only (`Town.news` is not saved), as in my re-check.
- K11/C12: the seat writes a save every turn (300 KB at turn 3 of the author's run).

## Checked and sound
- **Gates (A4).** Every path the seat takes into the game goes through `agent_actions`:
  - the desk's decide and preview, through `seat_desk.take` → `brain._take` and `brain.on_preview`, wired by `agent_actions.wire`;
  - letters, through `plain_words`, into the same orders;
  - the town, through `agent_actions.apply` (`seat_town.py:151`);
  - the neighbours' brain, wired the same way.

  The other `agent_actions` calls in the seat tools only read (`_find_agent`, `_market_price`, `_output_good`, `partners`). `player_gates` does not apply: the seat's house is not a `PlayerCasa`, and every `/api/player/*` write answers 409. Only reads, ledger absorption and the plaza's thought list are done outside the gates.
- **Layers.** No `c1600` file changed; the ontology's layer check passes. The tools import downward only, which is their place (`tools/README.md`: never imported by the game).
- **Saves.** `worldstate.load` and `code_version` work with the new names. A save written by the pre-move code is refused on its code version, kept as `.world.old` and `.desk.json.old`, and a new game starts. Unexplained money was 0.0 in every turn of `p2`.
- **Static files and routes.** The static folder is the repository's `static/` (`c1600/server/play_server.py:28`, plus the explicit `/static/<path>` route). `/play` serves `spectate.html` with `seat.js` injected. The state, preview and decide routes answer. The step route is replaced by endpoint name `spectate.spectate_step`, which still matches after the move. The seat's step does not call `spectate.on_turn`, and the host never sets it.
- **Other scenarios.** The `default` scenario seats Casa Aguirre and Obraje de Getsemaní (6 turns, all 200).
- **Gate files.** The new `tests/test_seat.py` is order-independent; it passed in both orders.

## Not checked
A real browser (Walter). Python 3.12. `--neighbours` with a model server. `seat_desk.main()` itself, which writes to `logs/`; I tested its functions through the host. The 1586 start (`--start`) is not offered by the seat, so the seat with that layer was not tried.

## Asks
- None new.

## Next
- Next: Walter - trace `/play` in a browser: seal, reload, then the button "La vuelta está sellada: pasarla" (earlier finding A, read only).
- Next: Laura - `docs/README.md:10` row placement, `STRUCTURE.md:102`, `tools/README.md`, and the stale lines of `GAME_CONCEPT.md` (findings 3-5).

## State I left
`_crew_scratch/tomas/` deleted at the end; my saves, sitting logs and the exported `070a44c` tree were inside it. I found and left the author's files from 06:14-06:15 today: `runs/saves/seat_casa_aguirre.world` (+ `.desk.json`), `logs/seat_play_20261206_0614*.jsonl` and `logs/seat_desk_casa_aguirre_1700.json`. `logs/` grew from my runs in three ways:
- My `local_model_check` run wrote to `logs/decisions.jsonl` and `logs/cerebro_journal.txt`; that script has no option to send them elsewhere.
- Every run of `test_seat` wrote to the same two files (finding 2).
- The full suite runs appended to `logs/_test_decisions.jsonl`. That file is written by `test_sim`, `test_run_record` or `test_ashes_view`, all on `main` and not on this branch.

## About my brief
The caller named no interpreter, and this machine has one, so I used it. The guide says to ask in that case; I record it here instead. The brief's instruction to load a pytest plugin with `-p` does not reach a test that drives a child process, as `test_seat` does. A `sitecustomize` on `PYTHONPATH` did.
