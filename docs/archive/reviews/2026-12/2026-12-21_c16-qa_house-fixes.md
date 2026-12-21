# c16-qa — branch `house-fixes` before merge (rulings E64-E67) — 2026-12-21
**Status:** AMBER — money balances, saves resume exactly and the gate passes, but a merchant with no ship still takes charter cargo and its fee (E66 is not whole), and three of the new rules survive their own tests when broken.
**Level:** 3 (asked: none named; `c1600/sim/`, `c1600/houses/`, `c1600/buildings/`, `c1600/systems/`, `tests/golden/` are level 3). **Round:** 1 on this topic (the study itself was `2026-12-19_c16-qa_house-failures.md`). **Took:** about 25 min over two sessions (08:10 to about 08:20, then 08:22 to 08:35 by the machine clock; the first session ended before a note).
**Looked at:** commit `1867b49` on `house-fixes` (three commits over `4535176`); working tree clean before and after (only this note is new).

## Bottom line
Safe to merge once F1 is settled: it is a gap in E66 as built, not a corruption. A merchant whose last ship is taken still gets return cargo for the bodegas, and the fee for it, in the same turn (on all four seeds tried). Either close that route or write down that it stays open. F2 is test work that can come in the same pull request or the next. The claim that the extra failures at the end are noise holds up: on 12 seeds not used before, all four fixes fail fewer houses than the draw alone (0.42 a seed against 0.83).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, scratch in `logs/tomas/`. The scripts named `probe1.py` to `probe5.py` were in that scratch and are deleted; each is described where it is used, enough to rebuild it.
- **Gate.** `tools/build_ontology.py --check` → up to date. Ruff in the image → all checks passed. `tools/golden.py` → unchanged, and unchanged again under `PYTHONHASHSEED=987`. `tools/test_fast.py --all` → 959 passed, 2 skipped, 1 failed (`tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, the container-only failure the caller named), 144 s. The quick suite in one process with every test file in reverse order (`--workers 1`, files `sort -r`): see "Reverse order" below.
- **Changed tests alone:** `tests/core/test_house_fixes.py`, `tests/core/test_owner_draw.py`, `tests/whole/test_sim.py::test_crown_buys_gold_in_1600` → 14 passed.
- **Mutations**, each loaded as a pytest plugin that patches at import (`-p tmut`). The targeted tests catch these: dust off; licence back to "industry"; dust before bars; `lose_ships` leaves the slots; `replace_ship` pays nobody; `lay_off_idle` off; layoff without the hire-lock; the Crown's payment not booked. They miss five, shown in F2. The golden run catches three of the five (E, F, L) but not G or J.
- **Money and ships** (`probe1.py`, which wraps `lose_ships`, `replace_ship`, `lay_off_idle` and `_assign_charter_cargo`): `cartagena_1600`, 1600 start, seeds 1700, 42, 7, 123, 200 turns each; `default` seed 1700, 120 turns; plus `cartagena_1600` seed 1700, 30 turns, with pirate risk forced to 0.25. Worst unexplained money 0.0 in every turn of every run. A merchant lost its last ship 3 to 8 times a seed; every time it bought one back the next turn (each held 600), so in plain runs "no ship" lasted one turn. 12 more were bought back in the stress run. No 0-ship merchant embarked new export cargo.
- **Save and load** (`probe2.py`, seed 1700, `cartagena_1600`): at turn 12 one merchant was set to 0 ships and kept poor, and one to 0 ships and kept rich (2 buildings had `_hands_idle` set). Saved, then 15 more turns. The loaded world's 15 turn logs hash identical to the straight run's.
- **Old world without the new state:** the save loaded, `_hands_idle` stripped from every building, and the poor merchant's `max_shipments` put back to 3 (as before E66). It runs. See F5.
- **The mint** (`probe4.py`, seeds 1700 and 42, starts 1586 and 1600, 200 turns, Crown's dust on and off in memory). The Casa de Moneda bought 186→182, 272→371, 210→192 and 237→236 units of dust. The Crown took 2 bars a turn either way (400 or 327-349). The mine ends at 19-40k instead of 0-715. The Moneda ends 4-7% lower, and 38% lower on seed 1700 at the 1600 start, because it bought more dust there, not less. The mint is not starved.
- **Player-owned building** (`probe5.py`): a player's grain mill, glutted and starved, with 20 hands. With no head count set → "laid off 19 idle workers". With `player_worker_target=20` → untouched (the guard runs first). See F4.
- **The noise claim:** `econ_scorecard.py --seeds 1,2,3,4,5,6,8,9,10,12,13,14` (1586 start, 200 turns, no `--write`) on the branch, and on an export of `4535176` with `--set OWNER_DRAW_CARRIES_LOSSES=True` (the draw alone). Failed at the end: **branch 0.42 (5 of 12 seeds' houses), draw alone 0.83 (10)**. At turn 100: 0.25 against 0.17. Unexplained 0.0 in both. Contentment 0.693 against 0.700.
- **Documents against the code:** the journal's scorecard table matches `eval_econ_aguada.md`, `eval_econ_owner-draw-carry.md` and `eval_econ_house-fixes.md`. "563 units / 36,000" is reproduced: seed 1700, 1586 start, 563 units at 64 (the 1600 start gives 400). The Tejar goes 18 hands → 4 → 2 at turns 27-29 on the branch and stays at 18 through turn 30 on `main` with the draw on ("two by turn 33, 18 at turn 30" holds). The 300-turn file has 22 failures: 21 building-material houses, all from turn 222 on, plus La Casa Flamenca at turn 114.
- **Personal data:** the diff has no home path, user name or e-mail. The three commits carry the GitHub no-reply address.

**Reverse order:** `tools/test_fast.py --workers 1` with all test files in reverse order (quick suite, one process) gave 932 passed, 2 skipped, 27 deselected (slow) and 1 failed, the same container-only test; 199 s. Nothing depends on the order.

## Findings
**F1 (AMBER, run) — a merchant with no ship still takes charter cargo and is paid for it.** `c1600/sim/engine.py:1314` (`_assign_charter_cargo`) matches any merchant with an outbound export shipment at sea. It does not ask whether the house still has a ship. A capture (`c1600/systems/fleet.py`, severity "capture") takes the ship but leaves the cargo sailing, so the house that just lost its last ship in Phase C3 is matched in Phase D3 of the same turn (every case seen was in the turn of the loss). It is then paid the commission (`engine.py`, `matched_merchant.gold += commission`) and given a return cargo. Seen without stress on every seed: 1700 (1 assignment, 7 units), 42 (3; 65 units), 7 (1; 6), 123 (2; 15). It was 17 assignments in the 30-turn stress run. Reproduce: in `golden.clean_room()`, `SimEngine(seed=42, scenario="cartagena_1600")`; wrap `e._assign_charter_cargo` so that after each call it lists any cargo new to a `Merchant` whose `ships_owned == 0`; run 200 turns. Turns 11, 23 and 47 show it. This breaks E66 as written, "trades nothing until it buys another ship", and the study's §8 line "5 fixed" (`docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md:104`). The same cargo also still arrives and sells: a capture leaves `shipment.quantity` whole (`merchant.py`, `_tick_cargo`), which was so before. Direction: give `_assign_charter_cargo` a `ships_owned > 0` test, or record in E66 that cargo already at sea, and its charter, are kept.

**F2 (AMBER, run) — five ways to break the new rules that the new tests do not catch.** With the defect put back in memory, `test_house_fixes.py` and the edited tests still pass:
- E: `decide_trade` never calls `replace_ship`. Golden moves 224 figures. No targeted test fails.
- F: engine Phase C3 decrements `ships_owned` as before instead of calling `lose_ships` (`engine.py:2383`). That is the very wiring of E66. Golden moves only 6 log sizes.
- G: `replace_ship` ignores `MERCHANT_SHIP_REPLACE_KEEP`. With gold 599 the merchant buys a ship inside `decide_trade` (ships 0 → 1, gold 599 → 299). Yet `test_a_merchant_whose_ships_are_all_taken_embarks_nothing` passes, because it checks only cargo and stock, and its good has no viable route even with a ship. Golden: only log text lengths move.
- J: `lay_off_idle` ignores `_hands_idle`. A sawmill under gold stress alone (not glutted) drops 20 → 12 hands in one turn past the hire-lock (`probe3.py`). `test_a_glut_alone_lays_off_nobody` cannot see this: its gold is 5,000, so its target is never below its hands.
- L: `Workshop.decide_hiring` does not lay off. Only a Mill (the Aserradero) is tested. Golden moves 60 figures.

Direction: assert `ships_owned == 0` after the poor merchant's `decide_trade`. Add a gold-stress case that keeps the slow rule, and a Workshop case. Add one engine-level test where a capture takes the last ship, for both F and F1.

**F3 (low, run) — the Governor can pay a ransom for a ship the house no longer has.** `c1600/systems/fleet.py:213,234` mirrors `ships = max(1, ships_owned)`, so a 0-ship merchant's fleets still at sea can be "captured" again. The ransom (`PIRATE_CAPTURE_RANSOM`) then leaves the treasury. Seen once in the plain runs (`default` seed 1700, turn 93, El Contrabandista: two captures in one turn, the second at 0 ships) and twice in the stress run. This was possible before. E66 makes 0 ships a lasting state, with cargo still at sea, so it now matters more. Direction: a fleet whose house has 0 ships cannot lose a ship or cost a ransom; or ask Daniel.

**F4 (low, run; an ask) — a player's own building with no head count set is laid off at once.** `c1600/buildings/base.py:293-304` through `mill.py:235` and `workshop.py:244`. A player-built mill, glutted and starved, went 20 → 1 in one turn. A player's building runs the house rules when the player has set no head count (`engine.add_player_building`'s docstring; `play_server.py:4555` "NPC automation resumes"), and the old rule also cut it, 3 every 4 turns. A set head count is never touched (checked). So this is design, not a broken gate. But the caller's brief expected "it must not", and the player now sees 19 hands go in one turn without having asked. Direction: an Ask below.

**F5 (low, run) — a world saved before E66 and forced to load keeps a 0-ship merchant trading.** `merchant.py:240-250`: `replace_ship` fixes the slots only when the house can buy. A poor 0-ship merchant from an old world keeps its old `max_shipments` (3), and over 15 turns it embarked 3 shipments with no ship (`probe2.py`). Old saves load only with `force=True` (K3), so this is narrow. Direction: zero the slots when `ships_owned == 0` where the slots are read (for example `desired_purchase`), not only in `lose_ships`.

**F6 (low, run) — a false sentence in `config.py`.** `c1600/sim/config.py:521`: "Before it the mint was the dust's one buyer". On `main` the merchants also bought dust for export: 24 to 39 units over 200 turns on each seed and start tried (`probe4.py`, dust off). Direction: "the mint was the dust's main buyer".

**F7 (low, read) — small code points.**
- `merchant.py:235` copies the old slot formula `int(1 + self.profile.alpha * 3)`, and its magic numbers, from `__init__`. A second copy will drift. Direction: one helper.
- `engine.py:2383-2386` grows `run_turn` by three lines. The `else` branch is unreachable, because fleets come only from `Merchant` (`fleet.sync_all` filters on `isinstance(Merchant)`). Direction: call `lose_ships` directly.
- `lose_ships(-1)` as "add a ship" works: slots come back as `max(1, int(1 + alpha*3))`, the same as a new house, and the stress run's 12 buy-backs all got 2 or 3 slots. But it reads as a trick. Direction: name it.

## Acknowledged
- K3 (a save is a pickle tied to its code): F5 lives only behind `force=True`.
- K5 (the golden run does not reach piracy): this is why F, G and J pass it.
- K10 (`run_turn` long): +3 lines, F7.

## Checked and sound
- E64: the draw's switch is on. `test_owner_draw.py`'s pop of `draw_loss_carry` is needed and correct. Mutating the default back to off moves the golden run 223 figures.
- E65: the Crown pays 64 a unit from CORONA, after bars and coin, from the same 500. The licence check keeps dust out of a merchant's hands (tested and mutated). Only Minas del Chocó holds dust under a farm licence in `cartagena_1600`. A player's own licences are names of goods, never "farm".
- E66: 0 ships → no slots, no fleet upkeep, no purchases (`desired_purchase` → 0). The office overhead and the insurance on cargo still at sea are still paid (`pay_workers`). That matches the config comment "pays its office". The buy-back is paid to the construction stratum. Slots after a buy-back are right.
- E67: past the hire-lock only when glutted and starved; the hire-lock is set after; a guild or contract sets no head count (no such rule in `c1600/systems/`); an order's head count (`player_worker_target`) is never touched.
- Determinism and save and load, as above.

## Not checked
- The journal's "median +28,500 over 200 turns, six seeds, the same rains; it failed on three of 18 seeds before" and "worth only 30 to 230 pesos a house" were not re-run (`failure_probe.py --pin-rain` over six seeds). The mine's 19-40k on four runs agrees in size.
- Two engines alive in one process with different casts: the change adds no module state (read: `_hands_idle` is per building, the ships are per house).

## Asks
- E66: should cargo already at sea when the last ship is taken still arrive and sell, and still carry bodega charters (F1)? Options: keep both; keep the cargo but no new charter; or lose the cargo with the ship.
- E67: should a player's building with no head count set lose its idle hands at once, like a house's (F4)? Options: yes, as built; the slow rule for the player; or never cut a player's building without an order.

## Next
- Next: Walter - trace `_assign_charter_cargo` → `matched_merchant.gold += commission` for a 0-ship house, and the fleet ransom at 0 ships (F1, F3).

## State I left
- Scratch `logs/tomas/` (probes, the export of `4535176`, outputs) deleted at the end. The temporary save `logs/tomas/mid.world` was removed by its probe.
- Runs wrote nothing else: decisions went to `os.devnull` through `golden.clean_room`; the test containers were removed by `test_fast.py`.
- Others' files seen and left: the worktree's `logs/` holds the builder's scratch (`_build.py`, `_dust.py`, `_p1.py`, `fp_all*.json`, `score*.txt` and more) and `logs/walter/`. Git ignores all of it.

## About my brief
- The guide says scratch goes in `_crew_scratch/tomas/`; the caller said `logs/tomas/`. I followed the caller. Both are git-ignored.
- The machine's interpreter has no `flask`, so a local reverse-order run stops at `test_structure.py`. `test_fast.py --workers 1` with the files listed in reverse does it in the container. Worth a line in the brief.
