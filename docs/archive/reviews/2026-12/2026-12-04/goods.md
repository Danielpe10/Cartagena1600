# Review: construction-goods vs main (139666e...0aed41e)

## Findings

Checked: money (step 0b is a treasury -> house transfer inside the city, so no ledger flow is needed; a 30-turn run on seed 1700 kept |unexplained| <= 0.01), config placement, turn order (0b -> governor.act -> town.regenerate -> market.clear), own_inputs, goods sets, rosters, test edits, turn_log, saves.

### F1. important. CONFIRMED. The Ciudad scenario still spawns 49 houses, so it gets no quarry, lime kiln or tile works
- `config.py:1423` (`SCENARIO_CONFIGS["ciudad"]["n_agents"] = 49`)
- Defect: the branch raises DEFAULT_COMPANIES to 57 "so the whole roster spawns", but Ciudad hard-codes 49. It takes `_DEFAULT_ROSTER[:49]`, which leaves out the herreria, aserradero, arcillares, horno, cantera, calera and tejar.
- Scenario: `SimEngine(seed=1700, scenario="ciudad")` gives 56 agents (49 + 2 bodegas + 5 merchants) and none of Cantera, Calera, Tejar, Horno or Aserradero (run output). The depot then has nobody to buy from, and stock comes only from the regen backstops, which are capped at regen x 6. Teja tops out at 12, and Casas Grandes needs 15, so that tier can never be built in Ciudad. Brick (cap 12 against a need of 25 and 40) already blocked Mesones and Casas Grandes before this branch; the branch adds a second block.
- Fix: set Ciudad `n_agents` to `DEFAULT_COMPANIES` (or `len(_DEFAULT_ROSTER)`), or say in the scenario why it keeps a short roster.

### F2. important. CONFIRMED (traced and run). The lime kiln buys back the treasury's depot stone from the town reserve, and pays CAMPO for it
- `resources.py:460` (piedra added to TOWN_SUPPLIES) with `market.py:658-687` (Stage 1 `buy_from_endowment` loops over TOWN_SUPPLIES) and `buildings/mill.py:122-124` (`desired_purchase(chain.raw)`)
- Defect: town.endowment is both the Governor's construction depot and the houses' raw-material backstop. Piedra is the first depot good that is also a recipe input, so the Calera can draw down stone the treasury just bought for Casas Grandes.
- Scenario: seed 1700, 80 turns. The Calera bought 97.6 piedra from the reserve in all; at turn 15 it bought 1.7 piedra from the reserve, and endowment piedra fell from 24 to 22. The treasury had paid the Cantera for that stone in step 0b. The Calera's payment goes to `ledger.outside(CAMPO, ...)`, so the Crown's money leaves the city through CAMPO, which is a sharper case of the known "reserve purchases pay CAMPO" bug. The `own_inputs` skip protects the Calera's own stock from the depot, but nothing protects the depot's stock from the Calera.
- Fix: keep depot goods out of `buy_from_endowment` (for example skip `config.TOWN_DEPOT_GOODS` in Stage 1), or hold the depot in its own `town.depot` dict apart from the backstop endowment.

### F3. important. CONFIRMED. The depot's "5% of treasury" limit applies to each lot, not to the turn; five goods now draw on it
- `engine.py:1799` (`budget = treasury * TOWN_DEPOT_TREASURY_SHARE` is recomputed for each (house, good) lot)
- Defect: the config comment says the depot "spends at most TOWN_DEPOT_TREASURY_SHARE of the treasury on one lot", but nothing limits the turn. With 5 goods, and 5 lots on most turns, the depot spends about 1 - 0.95^5, or 23%, of the treasury every turn. Most of that stock is then thrown away by `Town.regenerate`'s regen x 6 trim (the known bug, which the branch copies to the three new goods at `town.py:582-588`).
- Scenario: seed 1700, turns 20-30. The depot spent 125 to 289 PoE a turn (for example 288.7 of 1359 at turn 30) while end-of-turn stock sat at the trim cap of 12/12/24/12/12. On the next turn it buys the same gap again. The Governor's cast test now needs a "later wake (treasury)" allowance (see F6), which fits a heavier treasury drain.
- Fix: track spend per turn (`budget_left = treasury * share` once per turn) and fix the trim. Until then, the three new goods triple the waste.

### F4. important. CONFIRMED. No test covers any new gate
- `tests/` (the only test changes are the edits to test_politics.py and test_sim.py; `grep piedra|TOWN_DEPOT|own_input|building_inputs|.materials tests/` matches only a golden file)
- Defect: nothing tests (a) a tier deferred for lack of piedra, cal or teja; (b) the materials dict being drawn from the depot; (c) the depot buying the three new goods; (d) the `own_inputs` skip (that the Calera keeps its piedra, and that a house with several buildings uses the union of their inputs); (e) `building_inputs` for a farm (returns {}) and for a mill.
- Scenario: a later edit that drops `if good in own_inputs: continue`, or a typo in a GOV_HOUSING_MATERIAL_COSTS key (for example "tejas"), would still pass all 131 tests. A misspelled key never matches a depot good, so that material simply stops being required.
- Fix: add one Governor test (with the depot short of each good in turn, the build is deferred and nothing is drawn; then it builds and draws the exact dict) and one depot test (the Calera's piedra is not bought; the Cantera's piedra is).

### F5. important. CONFIRMED. test_no_debt_outlives_a_bankruptcy_over_a_long_run now passes vacuously
- `tests/test_politics.py:233-241`
- Defect: on seed 42 / cartagena_1600 no house goes bankrupt in 80 turns (the run gives `bankrupt 42/1600: []`, with 8 loans). So `broke` is empty, `assert not [... if l["borrower"] in broke]` holds trivially, and the new `if broke:` guard skips the write-off check. The only thing the test still checks is `worst < 1.0`, plus that some loan exists.
- Justified? Partly. The single-case write-off is covered by test_a_bankrupt_borrowers_debt_is_settled_and_written_off (line 175). But the point of this test was the long-run integration (no debt outlives a real bankruptcy), and that is now unchecked.
- Fix: choose a seed or scenario where at least one house fails (or force one, e.g. drain a borrower's gold mid-run), and `assert broke` so the test cannot go vacuous again.

### F6. nit. CONFIRMED (read). The two test_sim.py edits are looser but mostly justified
- `tests/test_sim.py:285-287` (buy order). The old check was "stock on hand > 10 after a 30-unit order". The new one is "bought > 5 over 3 turns". It now measures arrivals rather than stock, which is reasonable because the house works cloth up. But 5 of 30 is a low bar: an order that fills about a sixth would pass. Suggest `bought >= 30 - initial_stock` or at least > 20.
- `tests/test_sim.py:594-601` (Governor cast). The old check was "exactly 2 prompts". The new one is "some prompt is a petition wake, and none is a calendar wake", and it checks the last TAX order rather than the last order overall. This is justified, because a treasury wake is a real trigger, and it still rules out calendar wakes. The treasury wake is probably the depot's spend (F3).
- `tests/test_sim.py:113-114` (56 -> 64 houses). Correct: 57 + 2 bodegas + 5 merchants, matching the run (64 agents).

### F7. nit. CONFIRMED. cal and teja added to dead goods sets (DUAL_GOODS says "households buy these directly")
- `config.py:186-207`
- Defect: `config.WHOLESALE_GOODS`, `config.RETAIL_GOODS` and `config.DUAL_GOODS` are not read anywhere (grep finds only their definitions). Household direct demand comes from `STRATA_DIRECT_DEMAND`, which has no cal or teja. So households do not buy lime or tile: no stratum or reserve buyer of piedra, cal or teja appeared in 80 turns. Adding them to DUAL_GOODS, under a comment saying households buy them, is misleading. `resources.FARM_OUTPUTS` (piedra added at `resources.py:529`) is also unread.
- Fix: take cal and teja out of DUAL_GOODS (they are Governor-only), or delete the dead sets.

### F8. nit. CONFIRMED. Two sources for the bill of materials
- `buildings/housing.py:66-70`, `85-106`
- Defect: `HousingTier.timber_required` and `brick_required` are still set from config, but `governor.act` now reads only `tier.materials`, which takes GOV_HOUSING_MATERIAL_COSTS first. A tier added to HOUSING_TIERS with no entry in that dict silently falls back to timber and brick only.
- Fix: drop the two fields, or assert that every tier name is a key in GOV_HOUSING_MATERIAL_COSTS.

### Notes (no defect found)
- Money (item 1): step 0b moves gold treasury -> house, both inside `money_stock`, so `unexplained` stays 0 (max 0.01 over 80 turns). The new leak is F2, the Calera paying CAMPO.
- Numbers in config (item 2): the depot cap multiplier, the 5% share and the regens moved to config. One literal is left: the `0.5` / `1.0` lot minimum at `engine.py:1789,1803` (pre-existing).
- Order and feasibility (item 3): 0b runs before governor.act, so at act time the depot can hold up to regen x 18. Max seen at act time in 80 turns: ct 29.1, fb 28.7, piedra 54.8, cal 35.1, teja 29.6. Every new material therefore fits Mesones (teja 10, cal 6) and Casas Grandes (piedra 20, cal 10, teja 15); Casas Grandes is still blocked only by the known brick 40 > 36. Only Casas Comunes was built (4 times) in 80 turns. `Town.regenerate`'s regen x 6 trim now also covers piedra, cal and teja (`town.py:582-588`); this is the known discard bug, copied to three more goods.
- own_inputs: the union over all of a house's buildings is right. Only the Calera is affected on the default roster. Farms return {} (no recipe for the raw good).
- Rosters (item 4): `_DEFAULT_ROSTER` = 57 = DEFAULT_COMPANIES; `_FRONTIER_ROSTER` = 22 = frontier n_agents (26 agents with merchants and bodegas). Newly spawning on default: Herreria de Herrera, Aserradero del Rio, Arcillares del Pueblo, Horno de Ladrillo (the cut-off tail of the old roster) plus Cantera, Calera and Tejar. Ciudad was missed (F1).
- turn_log (item 6): additive only. The deferral messages for timber and brick keep the same wording and order; new goods add new lines; the DEPOT event format is unchanged.
- Saves (item 7): town.endowment and the Governor are pickled whole, so the new goods survive save and load. Code reads them with `.get(..., 0)`, so an old save loaded with `force=True` does not crash on missing keys.

## Verdict: MERGE WITH FIXES
Required before merge:
1. F2: keep the treasury-bought depot stock (at least piedra) out of the Stage 1 reserve sale to houses.
2. F1: Ciudad `n_agents` 49 -> DEFAULT_COMPANIES (or a stated reason to keep it).
3. F4 and F5: add tests for the material gate and the own_inputs skip, and make the long-run bankruptcy test non-vacuous.
Strongly advised: F3 (a per-turn depot budget; it matters more once the trim fix lands).
