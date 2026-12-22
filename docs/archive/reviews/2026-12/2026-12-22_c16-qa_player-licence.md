# c16-qa — the player's licence (E38, E83), branch `licences-rest` — 2026-12-22
**Status:** AMBER — the fee, the favour and the exemption hold in every case tried (the page, the gate and the engine agree, saves keep it all, no money unexplained), but the gift is written to the process's ledger, not the world's, and never reaches a turn's record, and two tests pass with the defects they guard put back.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** commit f53c2ec on `licences-rest` (f9ebb7e, 65d106f, f53c2ec over main f8ad404); working tree clean. Re-pointed to f53c2ec mid-review by the caller; every run below was on f53c2ec except the first single-file run, which passed on both.

## Bottom line
Safe to merge once finding 1 is fixed (one line: `self.ledger.household(...)` in `SimEngine.player_gift`). Findings 2 to 5 are a missing record and weak tests. The fee equals a house's for all 17 buildings, the page shows what the engine charges for all five archetypes, the gate and the engine agree, and the exemption has no hole I could find.

## What I ran
Interpreter: the one the caller named. City `cartagena_1600` (39 houses), seed 1700 unless named.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: "golden run unchanged".
- `tools/test_fast.py --all` (Docker, on f53c2ec): 1285 passed, 1 failed, 4 skipped, 155 s. The one failure is `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash` (the container has no `.git`), the failure the caller called known.
- `tests/core/test_player_licence.py` + `tests/core/test_worldstate.py` alone: 21 passed.
- Reverse file order (a plugin in my scratch), `tests/core tests/whole tests/agents -m "not slow"`: 1082 passed, 5 failed, 247 s. All 5 fail for local reasons, not order: 4 need `flask`, and `test_bake_off::test_a_sheet_carries_no_folder_of_this_machine` needs a basetemp outside the repository (mine was `logs/pt`). All 5 pass in the Docker run.
- Probes (scratch scripts):
  - two worlds in one process;
  - the gift in the turn log;
  - every archetype × every catalogue building × favour off/on × three amounts of cash (5,000; work + budget; work + fee + budget), gate against engine against the page's `_licenceFee` logic;
  - save at turn 3 with a gift and a licensed mill, load, 6 turns, compared with the run that never stopped;
  - an abandoned licensed bakery (1586 start);
  - scenario `default` seed 123 and the 1586 start seed 42, with comerciante (cistern), hacendado (sastrería) and pescador (pesquera), 15 turns each;
  - `PYTHONHASHSEED` 0, 1 and 77.
- Defects put back in memory by plugin: the gift destroys its money; the fee ignores the material; no grant or licence recorded; the licence forced on in the five modules that pin it off.

## Findings
1. **The gift is written to the process's ledger, not the world's (run).** `c1600/sim/engine.py:960`: `ledger.household("high", ...)` goes to `ledger.CURRENT`. This is the first ledger write made between turns, when nothing has set CURRENT to this world. Repro: world A with a comerciante, one turn; then make world B (seed 7); then `A.player_gift(100)`. A's money stock falls by 100.0, B's `ledger.pending["high"]` gains 100.0, and A's next turn reports `unexplained` 0.0, because the stock is read at the turn's start. Money moves between worlds with no error. It breaks the money invariant (E9) whenever two worlds share a process (tests, tools, a load beside a running world), and it widens K4: before this, every ledger write happened inside `run_turn`, after `ledger.use(self.ledger)`. The game server holds one world, so the live game is safe today. Direction: `self.ledger.household(...)`.
2. **The gift never reaches a turn's record (run).** Made between turns, it is added to `turn_home` after that turn's log has been written, and the next `begin_turn` clears it. Repro: one turn, `player_gift(100)`, two more turns: no `regalos` key in either turn's `flows["households"]`. The money itself is kept (it sits in `pending`, which the stock counts). The comment in `tests/core/test_player_licence.py:126` ("the gift is a named flow") is therefore false. Direction: carry a between-turns payment into the next turn's record.
3. **Weak test: a gift that destroys its money passes (run).** With `player_gift` patched to take the player's gold and credit no one, all 8 tests in `test_player_licence.py` pass. The `unexplained < 0.01` check cannot see a move made before the turn starts. Direction: assert the world's `money_stock()` before and after `player_gift`, and the 100 in `ledger.pending["high"]`.
4. **Weak test: a cistern's fee by its material is never charged in a test (run).** With `licence_due` patched to ignore the material (a cistern charged 150 instead of 300), all 8 tests pass. `test_agua` pins the switch off, and the fee test compares the two `licence_fee` functions, not what the engine takes. My probe found the engine takes 300 today. Direction: one charge test on `farm:water` against `building_prices()["farm:water"]["fee"]`.
5. **What the pins hide (run).** With the licence forced on, 20 tests fail across `test_agua`, `test_contracts`, `test_obras`, `test_staples_s4` and `test_worldstate`, every one on favour (they build as a comerciante), so each pin is sound for what its test is about. What is lost: `test_obras::test_the_page_shows_what_the_engine_charges_and_the_worth_counts_what_was_paid` now checks page against engine with the fee at 0. The fee is checked only as strings in `game.js`. No defect today: my probe (5 archetypes × 17 buildings × favour × 3 cash levels) found the page's figure equal to the engine's charge, and the fee equal to the Caja's gain, in every case. Direction: one parametrized test over the archetypes, with favour, of page fee against engine charge.
6. **The Construir page's favour goes stale after a turn (read; no flask or browser here).** `static/game.js:3104` `_renderConstruirPanel` refetches `/api/player/licence` only when the tab is opened, a gift is given or a building is bought. `nextTurn` → `updatePlayerPanel` does not call it. With the tab open, the favour shown stays at its pre-decay value and "(ya regaló esta vuelta)" stays after the turn. The engine still refuses correctly. Direction: call `_refreshLicence()` from `updatePlayerPanel`.
7. **The journal's list is out of date (read).** `docs/core/ECONOMY_JOURNAL.md`, entry "The player's licence": "pin the switch off: `test_agua`, `test_contracts`, `test_obras`, `test_staples_s4`". f53c2ec pinned a fifth, `test_worldstate`. Its "Open" line names the hacendado's and artesano's "start with" descriptions; the pescador's ("Starts with a coastal fishing operation", `c1600/houses/player.py`) is the same. Direction: add the fifth module and the pescador.
8. **The gift's legality gate has no test (read).** `player_gates.gift` refuses at "legality" when there is no politics book. Shape, means and rate are tested; legality is not (house rule: a new verb has a test for each gate). Direction: one case with `sim.politics = None`.
9. **Small, read.**
   - Two functions are now named `building_good` with different arguments: `c1600/sim/resources.py:1173` takes a building, `c1600/houses/player.py` takes a catalogue key. `player_gates` imports the first.
   - The stage-to-good map is now kept in four places: `player._STAGE_OUTPUT`, inline in `player_gates.building`, `agent_actions._OUTPUT_ATTR`, `resources._STAGE_GOOD`.
   - `tools/turn_fingerprint.py`'s player now builds a farm that pays no fee and gives no gift, so a later pure-move proof does not exercise either.

   Direction: one helper, and a gift plus a licensed building in the fingerprint's player world.
10. **Old, not added here (run).** For claim 3's reverse direction: the engine accepts `finisher:spirits` (rum), which the gate refuses on era. The route passes the gate first, so no harm today. It is the only gate/engine disagreement in 510 cases.

## Acknowledged
- K4 (the ledger in use is module state): finding 1 is a new reader of it outside a turn, so it is reported.
- K10: `play_server.py` grows by 24 lines for two routes; the journal says why.
- K5: the golden run has no player, so it cannot see this change; it is unchanged.

## Checked and sound
- Claim 1:
  - The fee goes player → Real Caja: money stock unchanged by a build.
  - The house gets the work and the budget, not the fee.
  - An abandoned licensed bakery returns the house's cash only (636), and the 500 fee stays in the Caja, as Daniel ruled for a house's FOUND (E38, pull request 61). Unexplained 0.0 throughout.
  - In one world the gift keeps its money: stock difference 0.0.
- Claim 2: the fees are 150 for a farm, 300 for a cistern (stone), 350 for a processor and 500 for a finisher, as the journal says. The page's `licensed_goods` test against `spec.good` gives the engine's charge for every archetype and building.
- Claim 3: the gate and the engine agree on favour and on cash in 510 cases (only finding 10 differs). The material is the same on all three sides (the route passes none; the cistern is always stone). The favour timing is consistent: a gift between turns is recorded at the turn just run, and so are the gate and the engine.
- Claim 4: the comerciante and the contrabandista get nothing free. The hacendado gets the milpa, the rancho and the cotton hacienda, and pays for the mill. The artesano gets the mill, the weaving shop and the saladero. The pescador gets the pesquera and the saladero. Every listed good is made by some catalogue building. `licenses` is set only from `ARCHETYPES`, and no route writes it.
- Claim 5: a save and load at turn 3 keeps the favour (168.18), the grant, the building's `licence`, and `licenses`, and gives the same 6 turns as the unbroken run.
- Other scenarios: `default` seed 123 and the 1586 start seed 42, unexplained 0.0 over 15 turns, the fee to the Caja exact.
- `PYTHONHASHSEED` 0, 1 and 77 give the same log.
- Claim 7: `add_player_building`'s only callers are the server route, `tools/turn_fingerprint.py` and tests. The brain, the prologue, Act I, the spectator view and the run record do not read the building's charge (grep). The run record misses the gift (finding 2).
- STATE.md's new switch row and E83 match the code.

## Not checked
- `tests/view` and the routes, run locally: `flask` is not installed here. They passed in the Docker run.
- The page in a browser.
- `ruff check .`: ruff is not installed here.
- `tools/turn_fingerprint.py` not run.

## Asks
None.

## Next
None needed.

## State I left
- `_crew_scratch/tomas/` deleted.
- My test temp folders `logs/pt/tomas` and `logs/pt/tomas_rev` deleted.
- Seen and left: `logs/` files that were there before (`_checks.py`, `_gh.py`, `_merge.py`, `_p1.py`, `_pr_template.py`, `decisions.jsonl`, `gate.txt`, `pt/`).
- My probes sent decisions to nowhere (`clean_room`).
- The save file of the save/load probe was removed.
- No commit.

## About my brief
- The level-3 step "the suite with the test files in reverse order" cannot be done in `tools/test_fast.py`, which has no option for it. Locally it meets missing `flask` and the bake-off's basetemp rule, so I ran it without the view folder and read those 5 failures by hand.
