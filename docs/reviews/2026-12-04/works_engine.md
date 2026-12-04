# Review: construction-works (integration part) vs construction-goods
Range 0aed41e...116db4c, HEAD 116db4c. Scope: engine.py, town.py, buildings/, config.py, tests/test_sim.py, tools/works_solvency.py, cerebro/, worldstate.py.

## Findings

### F1. important: a razed bodega keeps working and paying wages (CONFIRMED, traced)
- `obras.py:255` (start_1586 includes bodegas) / `engine.py:2418-2464` (bodega wages) / `buildings/bodega.py` (no condition check anywhere)
- The condition is honoured only by Farm/Mill/Workshop (`agents/casa.py:265-325`); a bodega drawn razed by the 1586 start still stores tenants' goods, collects fees, upgrades, and pays estibadores and escribanos every turn.
- Scenario: START_1586_THIRDS on; bodega odds are 40% timber (raze weight 2.0), so on many seeds a bodega is drawn razed, yet the step-11 bodega loop pays `n_dock*WORKER_UPKEEP` + clerks from its owner and `deposit()` keeps accepting stock in a ruin.
- Ran (snippet, from the worktree root): seed 42 with the 1586 start on draws Almacén del Barrio razed; after 2 turns it has 9 dock workers, 3 clerks, labour_cost 20.25 PoE/turn and 275 units stored, same as a sound bodega.
- Fix: in the bodega loops (9a-9d, 11 wages, 11c fees/upgrade) skip or zero a bodega whose `obras.condition_of(b) == "razed"` (capacity 0, no wages), or exclude bodegas from the 1586 draw until they are modelled.

### F2. important: player buildings no longer charge the deed and usually never finish (CONFIRMED, traced; see run below)
- `engine.py:787` (`self.player.gold -= operating_budget`) and `engine.py:824` (`obras.open(agent, _new, "new", material or BUILD_NEW_MATERIAL)`)
- The work is paid from the building's own Casa, seeded only with `operating_budget`; the deed price is a gate, never charged, and the default material is timber, whose cost (farm 150, mill 350, workshop 500) exceeds the UI's default budget (`play_server.py:5521`, 200) for mills and workshops.
- Scenario: player builds `finisher:grain` from the UI (budget 200): pays 200, keeps the 220 deed, the Panadería Casa needs 280 materials + 220 labour = 500 and stalls forever with its cash sunk in materials; `PlayerCasa.to_dict` still counts `deed_price` in net worth (`player.py:766`).
- Ran (snippet, from the worktree root): seed 1700, `add_player_building('grain','finisher', operating_budget=200)`: player 600 -> 400 (deed 220 not charged); after 12 turns the Panadería Casa has 0.0 gold, 0 buildings, work still open (`needs cut_timber 5.47`, `turns_left 2`, paid 192.31).
- Fix: charge the work's cost (or the deed) up front into the building's Casa, or gate on `operating_budget >= obras.cost(plan(...))`, and give a stalled player work an abandon/refund path.

### F3. important (pre-existing, not fixed by the depot cap): Casas Grandes can never be built (CONFIRMED, arithmetic)
- `town.py:582-585` `depot_cap` = regen x 6 x 3; `config.py:255,259,276` give fired_brick 2 x 6 x 3 = 36; `config.py:789` `GOV_HOUSING_BRICK_CASAS_GRANDES = 40`.
- The reserve never holds more than 36 fired_brick when the Governor checks it (step 1, after the depot at 0b; regenerate only tops up to 12), so `governor.py:870-878` always defers Casas Grandes. All other goods fit (cut_timber 36>=25, piedra 72>=20, cal 36>=10, teja 36>=15); mesones (25 brick) now fits.
- Fix: make depot_cap at least the largest tier need per good (e.g. `max(regen*6*3, max tier need)`), or TOWN_FIRED_BRICK_REGEN 3 / TOWN_DEPOT_CAP_MULT 4, in config.

### F4. nit: the depot can buy a house's own works materials (PLAUSIBLE)
- `engine.py:1801-1804`: `own_inputs` protects only building recipe inputs, not what the house's open works still need; `obras.rule_houses` opens works at the top of `run_turn` (`engine.py:1778`), before step 0b.
- Scenario: the Aserradero opens a stone REBUILD needing 5 cut_timber, holds 8 of its own; step 0b sells them to the treasury, then `obras.want` makes it buy cut_timber back in the clearing at market price.
- Fix: add `{g for w in agent.open_works for g, q in w["needs"].items() if q > 0}` to `own_inputs`.

### F5. nit: "1586 off moves nothing" holds only where no new building is made (PLAUSIBLE)
- `engine.py:824` (player) and `engine.py:1545-1548` (chain respawn) now open works regardless of START_1586_THIRDS: a respawned workshop or player building comes into service turns later, not at once.
- Scenario: any run past 40 turns where a finisher chain dies and respawns differs from the base branch with the switch off; the golden run (40 turns) has no respawn, so it does not show it. This is by design per commit dfa3f4d, but the golden history line and checklist item 5 overstate it.
- Fix: say so in the golden history line (or add a respawn-path test that pins the new timing).

### F6. nit: the briefing worst-case test alternates razed/damaged rather than taking the longest form (PLAUSIBLE)
- `tests/test_sim.py:850-852`: `("razed","damaged")[i % 2]`. If a razed building's REBUILD lines (three materials) are longer than REPAIR, every-building-razed is the true worst case and the 5850 budget is not proved for it.
- Fix: parametrize over all-razed and all-damaged, or take the max of both. The test edit is otherwise a strengthening (adds a case); the +30 budget is explained.

### F7. nit: tools/works_solvency.py restores START_1586_THIRDS to False, not to its prior value; `--old-depot` monkeypatches Town.regenerate for the whole process (CONFIRMED, read)
- `tools/works_solvency.py:56`, `:66-72`. Harmless as a CLI; wrong if imported from a test. Fix: save and restore the old value.

## Checked and fine
- Condition factor: applied exactly once in Farm (`buildings/farm.py:302`), Mill (`mill.py:328`), Workshop (`workshop.py:342`); these are the only producers (`.produce()` is called only from `agents/casa.py:285-303`; merchants have no buildings). Razed: hiring/produce skipped, workers zeroed, overhead skipped, no input purchases (`agents/casa.py:220, 265-325`). A building under REPAIR/REBUILD keeps its pre-works condition (only "new" sets condition in `obras.open`), so pre-works output is kept as designed. Player buildings go through the same Casa path. Bodegas: see F1.
- Depot cap: step 0b and `Town.regenerate` both read `config.TOWN_DEPOT_GOODS`, so all five goods share one cap; regenerate never cuts stock above the free cap. No other code trims the reserve. Only the housing tier vs cap mismatch remains (F3).
- Saves: `worldstate.save` pickles the whole sim; `sim.obras`, works dicts, `owner.open_works` and buildings' `condition/material/work` keep identity through pickle; no new module-level state in obras.py, so `_collect_module_state` needs nothing new; `run_turn` back-fills `sim.obras` for older saves; class-level defaults cover old buildings. test_obras covers save mid-work = straight.
- Determinism: `start_1586` uses its own `random.Random("<seed>-1586")` (str seeding is deterministic, not hash-randomised) and does not touch `sim.rng`.
- 1586 thirds: ran seeds 1700, 42, 7: 14/14/15 of 43 each time (within one).
- turn_log: additive only (`city`, `works`, per-building `condition/material/works`, new event names with extra keys). No existing key renamed or retyped; `city` was not a turn_log key before (spectate builds its own `city`).
- Numbers: all new tunables in config.py WORKS block; works labour goes through `ledger.household`; player and respawn money paths unchanged in kind.
- cerebro: BRIEFING_TOKEN_BUDGET 5820 -> 5850 with a reason and a new worst-case test.
- Golden diff: explained by the depot cap commit (bc95472): depot spends far less, treasury higher, construction houses hire fewer (workers 408 -> 382).

## Verdict: MERGE WITH FIXES
Required before merge:
1. F1: a razed bodega must not store, earn fees or pay wages (or keep bodegas out of the 1586 draw).
2. F2: player buildings: charge/seed the work's real cost (or gate on it) and give a stalled work a way out; today a UI-bought mill or workshop never comes into service.
Recommended: F3 (depot cap below the Casas Grandes brick need; pre-existing, one config line), F4.
