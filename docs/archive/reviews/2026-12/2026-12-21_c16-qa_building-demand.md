# c16-qa — building demand, rulings E72-E74 (commit 063b02e, `git diff e10e67a..063b02e`) — 2026-12-21
**Status:** RED. The change makes 7 tests fail that pass on its parent: six in `tests/core/test_construction.py` and one in `tests/whole/test_ontology.py`. The money balance holds in every run I tried.
**Level:** 3 (asked: none named; `c1600/sim/`, `c1600/systems/` and `tests/golden/` reach 3). **Round:** 1 on this topic. **Took:** about 15 to 20 min by the clock (09:47 to 10:05).
**Looked at:** commit 063b02e on `building-demand`, in the worktree `<Projects>\c16-building`, working tree clean. The parent e10e67a is left to its own review.

## Bottom line
- **The gate fails.**
  - `Governor.act` now draws the dwellings' repairs from the depot in the same call as a new build, so the construction tests' exact draws no longer hold.
  - `sim.tiendas` is not in the ontology's `engine_holds`. The generator does not see how `tiendas.book()` attaches it, so `build_ontology.py --check` still passes.
- **The money claims hold.** Money stock change less net outside was under 5e-10 in every turn of seven 300-turn runs (two scenarios, two starts, four seeds), and in every edge case I built. `unexplained` stayed at 0.0. A save made with repairs and shops in progress loads to the same turn logs. So does a forced load of a save from before this change.
- **The wall's repairs churn on some seeds.** They stall on stone, are abandoned, and are cried again the same turn, with no cap and no treasury check. Seed 7 (1586 start): 408 of 464 repairs abandoned, up to 43 open at once, 23,442 pesos of the Crown's materials sunk. Half of the new code's broken variants pass the new tests.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, the scratch folder in the worktree's `logs/` (deleted).
- **The gate.**
  - `python tools/build_ontology.py --check`: up to date. `ruff` is not installed in that interpreter, so the lint was not run.
  - `python tools/golden.py`: "golden run unchanged". The golden file's history line names E72-E74.
  - `python tools/test_fast.py --all` (Docker, 6 processes): **8 failed, 1006 passed, 4 skipped**, 124 s.
  - The same in reverse file order with `--workers 1`: the same 8 failures, 264 s. Nothing depends on order.
  - `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash` fails only in the container, which has no `.git`. It passes locally.
  - The other 7 fail locally too: `pytest tests/core/test_construction.py tests/whole/test_ontology.py tests/agents/test_run_log.py`, 7 failed and 27 passed. On the parent, exported by `git archive e10e67a`, the first two files give 22 passed.
- **The new tests alone:** `tests/core/test_building_demand.py`, 13 passed.
- **Long runs**, 300 turns each, with the per-turn balance, `flows.unexplained`, treasury, shops, wall repairs and housing lost:
  - `cartagena_1600` with the 1600 start: seeds 1700 and 42.
  - `default` (56 houses) with the 1600 start: seed 42.
  - `cartagena_1600` with the 1586 start: seeds 1700, 42 and 7.
- **The author's measures, re-run.** `tools/failure_probe.py --seeds 1700,42,7,11,99,123 --turns 300 --start 1586 --scenario cartagena_1600 --pin-rain --window 20` gives the same table as `scriptoutputs/eval_failures_building_300.md` (0.33 a seed). `tools/econ_scorecard.py` gives the same as `eval_econ_building.md`. The same probe with `--set MURALLA_REPAIR_EVERY=0` gives 0.17 a seed, so the measured gain does not come from the repairs.
- **Determinism:** 220 turns of seed 42 under `PYTHONHASHSEED` 1 and 2, and again with a second engine (seed 1700) stepped in between in the same process. The digest of the turn logs was the same in all three runs.
- **Save and load (new code):** seed 42 (`cartagena_1600`) saved at turn 203, with 21 repair works open, a shop building and materials in store. Loaded in a fresh process under `PYTHONHASHSEED=7` and run on 25 turns, it gave the same turn-log digests as the run that never stopped. The repair records are still the same objects as the stretch, the stand-in and the book's work.
- **Old save:** the parent's code ran seed 1700 to turn 230 (wall 24/24) and saved. The new code loaded it with `force=True` and ran 60 turns. Nothing failed and the balance held. `sim.tiendas`, `muralla.repairs` and `_ruin_owed` were made on first use, and 6 repairs were opened on the old 24 stretches.
- **Edge cases, by hand:** a negative high purse; a seller holding 0.5 against an offer of 50; a bankrupt seller; a purse of 100; no `"high"` key; one depot good empty; built structures larger than the capacity.
- **Mutations:** 14 defects put back in memory through a pytest plugin, against `tests/core/test_building_demand.py`.

## Findings
1. **RED, the gate fails on the branch (run).** Seven tests pass on e10e67a and fail on 063b02e. Reproduce with `python -m pytest tests/core/test_construction.py tests/whole/test_ontology.py -q -p no:cacheprovider`.
   - `test_a_tier_waits_when_any_one_new_material_is_short[piedra|cal|teja]` and `test_a_build_draws_exactly_its_bill_of_materials[casas_comunes|mesones|casas_grandes]`. `governor.py:857` calls `_housing_wear` inside `Governor.act`, before the build, and it draws from the same depot. For example, cut_timber is 19.06 against 25.0 left after a deferred build.
   - Which should come first on a short depot, the repairs or a new build, is not stated anywhere. As built, the repairs come first.
   - `test_ontology_lists_every_book_and_log_key_a_run_has` (line 36): `['tiendas']` is not in `engine_holds`. `tools/build_ontology.py:172-185` only sees `sim.X = Book(...)`. `tiendas.py:265-268` assigns through a local name (`t = Tiendas(...); sim.tiendas = t`), so `--check` passes and the ontology is incomplete.
   - Direction: state the order and set the construction tests to match. Then attach the book in a form the generator reads, or teach the generator the two-step form.
2. **AMBER, the wall's repairs churn without bound (run).** In `muralla.py:351-381`, a repair is 1 turn of 11 piedra, 6 cal, 3 brick and 2 timber.
   - The Crown buys only from houses (`_crown_buys`), and the houses hold little piedra while the depot holds 72 to 96. So the repair takes in cal, brick and timber, then stalls on stone. After `WORKS_STALL_TURNS` it is abandoned and those materials are sunk.
   - Line 366 drops the abandoned repair, and line 372 cries it again in the same turn, because `mended` was never set.
   - No cap applies: repairs are not counted against `MURALLA_MAX_UNDER_WORKS` (2), and there is no treasury check like `_cry`'s `MURALLA_TREASURY_FLOOR`.
   - Seed 7, `cartagena_1600`, 1586 start, 300 turns: 464 opened, 26 done, 408 abandoned (405 "stalled"), up to 43 open at once, 23,442 pesos lost by the event texts.
   - Seed 42 with the 1600 start: 309 opened, 119 done, 182 abandoned, up to 29 open at once. Seed 1700: 1 abandoned.
   - The viewer sees "El salitre y las lluvias abren el lienzo ..." and "La Corona abandona ..." again and again. `obras.abandoned` counts every round.
   - Reproduce: set `config.START_1586_THIRDS = True`, run `SimEngine(seed=7, scenario="cartagena_1600")` 300 turns in `golden.clean_room()`, count `MURALLA_REPAIR` events and the `WORK_ABANDONED` events with `work == "public"`, and sum their "pesos perdidos".
   - Direction: count repairs in the under-works cap and the treasury floor, and after an abandoned repair wait (as `works_cooldown_until` does for buildings) instead of reopening at once.
3. **AMBER, the new tests miss half the broken variants (run).** 7 of the 14 mutations pass all 13 tests:
   - tiendas buys past the seller's inventory (`tiendas.py:75`, the inventory term removed);
   - tiendas pays a bankrupt seller;
   - tiendas leaves the offer's quantity unchanged;
   - tiendas ignores `TIENDAS_PURSE_SHARE`;
   - an abandoned repair is never dropped (`muralla.py:366` made `elif False`), so that stretch is never mended again;
   - `_repairs` reads `self.repairs`, which raises on a wall saved before E74;
   - `_ruin_owed` is not carried from turn to turn.

   The 7 that are caught: purse not charged, labour free, no ruin, a repair every turn, `mended` not set, `short` as a min, built structures ignored. Reproduce: a plugin module that, on import, takes `inspect.getsource` of `tiendas._buy`, `tiendas.step`, `Muralla._repairs` or `Governor._housing_wear`, replaces the one line named, `exec`s it in the module's namespace and sets it back; load it with `-p` and run `tests/core/test_building_demand.py` (the plugin was in the scratch folder, now deleted). Direction: a test with the seller holding less than its offer, one with a bankrupt seller, one of a repair struck from the book, and one that loads a wall without `repairs`.
4. **AMBER, a shop stands with its builders unpaid (run).** In `tiendas.py:130`, `labour = min(labour, max(0, high))`.
   - With the high purse at -500 and a full shop's bill in store, a shop is built and 0 is paid to the construction stratum. With a purse of 100, it pays 15 (15%).
   - `config.py` says of `TIENDAS_PURSE_SHARE` "most of the high purse spent on shops in one turn". The code caps only the materials by that share, and the labour comes on top.
   - E73 says "the builders' pay to the construction stratum".
   - Direction: leave the shop unbuilt until its labour is paid, and cap the whole spend or reword the comment.
5. **AMBER, the dwellings' wear draws materials that change nothing (run).** In `governor.py:1056-1059`, each good is drawn up to what the depot has, but the ruin uses the worst shortfall (`short = max(...)`).
   - With cut_timber empty and 10,000 places, the wear drew 4 brick and 2 tile and still lost the full 100 places.
   - Over a run the depot's fired_brick sits at 2.0. Seed 42 (`cartagena_1600`, 1600 start) lost 18,136 places in 156 of 300 turns, and the Governor's building put them back.
   - Also, `built_structures` never shrink when places are lost, so a stock that has lost more than the base share is billed for structures that are gone. With 5,000 built against a capacity of 1,000, the wear asked for 5 times the bill.
   - Direction: draw in proportion to the scarcest good, or say in E72 that the others are spent anyway.
6. **AMBER, the view and the documents still assume 24 stretches (run and read).**
   - `ashes_view.py:290` cuts the line into `config.MURALLA_STRETCHES`, not `sim.muralla.total`. A world from before E74, loaded with `force=True`, keeps 24 stretches, so only 50 of 100 points along the line are ever drawn, even with all 24 built. Only a forced load reaches this.
   - `docs/view/MAP_1586.md:276` says "`MURALLA_STRETCHES` (24)", and line 280 says "muralla b/24 lienzos".
   - `muralla.py:8-10` and `config.py:1260-1261` describe a stretch as "(piedra, cal)" / "(piedra and cal)", and the module's docstring does not mention the repairs.
   - Direction: read `total` from the wall, and update the text.
7. **Minor, the shops' purchases escape a guild's floor (read).** `tiendas.step` runs at `engine.py:2728`, after `gremios.settle` at line 2300, and adds nothing to `market.fleet_trades`. `retornos.py:84` adds its trades there "so a guild's floor binds it". A member that ordered a price under the floor and was left unsold can be bought by the shops without a fine. Direction: settle the shops' trades with the guild, or skip offers in breach.
8. **Minor, the player's own unsold offers are never bought (read).** In `tiendas.py:61`, `by_id` is built from `sim.agents`. `PlayerCasa` is not in it, though its own sell orders carry its id (`player.py:509`). `retornos` does the same, so this adds to an existing gap.
9. **Minor (run):** `tiendas.py:117` raises `KeyError` if `strata_gold` has no `"high"` key. Every town is built with the key (`town.py:153`), so only a hand-built town reaches it.

## Acknowledged
- K3: a save is a pickle. The old save loads only with `force=True`.
- K10: `engine.run_turn` grows by one line, with a comment saying why.

## Checked and sound
- **Money:**
  - **Long runs:** the balance stayed under 5e-10 per turn in all seven 300-turn runs, and `unexplained` was 0.0. The high purse never went negative.
  - **Edge cases** (a purse ≤ 0, a seller with less than its offer, a bankrupt seller): the balance was 0.0 in each. The inventory cap held (0.5 bought of an offer of 50), and a bankrupt seller was skipped.
  - **The treasury and housing wear:** the housing wear moves no money. The treasury held 1,100 to 3,600 in every run, with 1,462 the lowest at turn 200 among the 1586 runs.
- **`market.unsold`:** only `agua.aguada`, `retornos.load` and `tiendas._buy` read it, all after the clearing and in that order. Nothing reads it after `tiendas` in the same turn, nor before the next clearing replaces it, server routes included. Every reader lowers `o.quantity` and is capped by the seller's inventory, so nothing is sold twice.
- **The stand-in Lienzo:**
  - A stretch under repair stays `built`, and its own work cannot reopen, because `_fail` and `_follow` touch only stretches under works.
  - The view draws it standing (`wall_states`).
  - A repair's `_building` is the stand-in, which nothing in the view is tied to.
  - On abandon, `obras._abandon` sets a cooldown on the stand-in only. That cooldown is never read, which is part of finding 2.
- **Order and the golden file:** `tiendas.step` runs right after step 11a. The golden file was updated with a reason.
- **Documents:**
  - The E72-E74 rows match the code: 1%; one shop for 200 people; 40 turns (ten years at `TURNS_PER_YEAR` 4) at a quarter of the bill.
  - The journal's figures match what I re-ran: failures 0.33 a seed, scorecard rows, about 125 shops, the wall done by about turns 225 to 250. The treasury reached 3,641 at seed 1700, turn 275, slightly above the journal's "2,000 to 2,700".
- **The test change:** in `test_contracts.py`, comparing the bid to the cent is right, since `bid()` stores `round(price, 2)`.

## Not checked
- The lint: `ruff` is missing from the interpreter, and there is no pull request whose GitHub check I could read.
- Whether shop purchases should pay the alcabala: a ruling, see Asks.
- The spectator view in a browser.

## Asks
- On a short depot, should the dwellings' repairs come before a new Governor build (as built), or after it?
- Should the shops' purchases pay the alcabala, as a market sale inside the city does, or stay free of it (as built, `tax: 0.0`)?

## Next
- Next: Danilo - `TIENDAS_PURSE_SHARE`: the comment in config says "most of the high purse spent on shops", but the code caps only the materials by it.
- Next: Walter - trace `turn_log["muralla"]["repairing"]` and the `WORK_ABANDONED` public events over seed 7, 1586 start, to see what the viewer is shown.

## State I left
- The scratch folder `logs/_tomas/` in the worktree is deleted. It held the probes, an exported tree of e10e67a and two saves of about 35 MB.
- Two `test_fast` containers ran and removed themselves. No tracked file was changed. I saw no files of others.
- The probes ran in `golden.clean_room()`, with decisions sent to `os.devnull`. The failure probe and the scorecard were run without `--write` or `--json`.

## About my brief
- The caller asked for scratch in the worktree's `logs/` and the guide asks for `_crew_scratch/tomas/`. I followed the caller.
- `ruff` is not in the named interpreter, so the lint step of the gate cannot be run outside the container.
