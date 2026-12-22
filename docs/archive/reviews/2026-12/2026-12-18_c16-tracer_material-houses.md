# c16-tracer — why the building-material houses lose money — 2026-12-18
**Status:** AMBER — the path reproduces hop by hop. The cause is plain and shows in the books. Nothing is a code defect; two behaviours (wages paid with no output, the tools bill) are real gaps.
**Level:** 3 (not asked; set by the files read: sim/, houses/, buildings/). Nothing was changed. **Round:** 1. **Took:** about 70 min.
**Looked at:** commit c0ce051 on `house-failures` (main aac6ffc is its ancestor). The tree was not clean: `tools/failure_probe.py`, `tools/water_probe.py` and, appearing during the run, edits to `c1600/sim/engine.py` and `config.py` (a new `_owner_draws` and the switch `OWNER_DRAW_CARRIES_LOSSES`, default False, which is the old rule moved into a method). Left alone. With the switch off the figures below do not depend on it; line numbers for engine.py are those of HEAD (`git show HEAD:c1600/sim/engine.py`).

## Bottom line
Each of the four is a `Casa` with one `Mill` (engine.py:455-475). Over 200 turns its sales (market plus the royal depot) roughly equal its wages and overhead alone, so inputs, tools and storage are paid out of the starting purse of ~1,100-1,400. The price is above the unit cost of a working crew; what is missing is volume. The city buys about 2 teja a turn in steady state against a crew of two that can make 2-4, and the crew sized for the first 20 turns (the repair wave after the fire) is paid for 30 turns after the wave has gone. Dominant cause: demand too small for a standing crew, plus a staffing rule that sheds hands at 3 per 4 turns. Second: the tools bill (25-45% of sales). Not the cause: input price, the sale price, unsold stock (everything made is sold in the end).

## What I ran
Free rule runs, `golden.clean_room()`, `config.START_1586_THIRDS = True`, `SimEngine(seed, verbose=False, scenario="cartagena_1600")` (39-48 houses; 1586 start), 200 turns, the interpreter the caller named, scripts in the worktree's `logs/tracer/` (git-ignored; kept for you to re-run: `probe.py`, `probe2.py`, `probe3.py`, `probe4.py`, `probe5.py`, `abl.py`). Gold changes attributed by function and line (the same `__setattr__` hook as failure_probe), wages by `_deduct` label, sales/purchases from `turn_log["trades"]`, depot buys from the `DEPOT` events, inventory moves by a dict subclass. Seed 1700 for all four; seeds 42 and 7 as a check. Figures below are seed 1700 unless said.

## The path, Tejar de Turbaco, seed 1700

**0. How it produces.** `_DEFAULT_ROSTER` engine.py:292 -> `elif stage == "processor"` engine.py:455 builds `Casa(...)` + `Mill(chain=TILE_CHAIN)`; gold 1,081.6, 12 teja in stock, `max_workers` 9, `reserve_gold` 175. Recipe `RECIPES["teja"]` resources.py:424: 2 clay + 2 workers -> output_qty 1, times `NPC_PRODUCTIVITY_MULT` 2.0 (config.py:1575, applied mill.py:329-331), times the tools bonus up to x2 (base.py:378-380). So a crew of two makes 2 teja, up to 4 with tools. The probe found "no buildings" because it reads `a.buildings` after the loop (failure_probe.py:102), and the Church's censo seized the Mill: `censos._seize` censos.py:302-310 (`house.buildings.remove(b)`), turn 136 for the Tejar and 152 for the Aserradero in seed 1700. A failed house is then a Casa with `buildings == []`. This is why "no buildings list" shows on the failed ones.

**1. `base:_deduct` = wages and overhead (-1,400 over 200 turns).** base.py:169-187; `self.owner.gold -= amount` at base.py:177. Two callers: `Building.pay_upkeep` base.py:211, workers x `WORKER_UPKEEP` 1.5 (config.py:715) x skill mult (1.0 while `SKILLS_ENABLED` is False): 1,128; and `Mill.pay_overhead` mill.py:96-101, `MILL_OVERHEAD_PER_TURN` 2.0 (config.py:1388): 272. Called from `Casa.pay_workers` casa.py:322-338, engine.py:2585. It is paid every turn whatever the house sells.
Per turn at three moments (probe.py, rows for turns 20, 30, 80):
- turn 20: 12 hands, wage 18 + overhead 2 = 20; sells 11 teja at 4.29, takes in 37. Profitable.
- turn 30: 18 hands, 27 + 2 = 29, plus storage 4.1; output 0, sales 0, 81 teja in store. Loses 33 a turn.
- turns 60-100: 2 hands, 3 + 2 = 5 a turn; sells about 0.9 teja a turn, 2-3 PoE. Loses 2-3 a turn.
Of the 1,128 wages, **712 were paid in turns with zero output** (80 of 200 turns made nothing); seeds 42 and 7: 514 of 819 and 804 of 1,192.

**2. What they sell, to whom, at what price.**
- Market (Stage 1.5 wholesale, `Market._fill_raw_agent_trades` market.py:778; seller credited at market.py:902): 256 teja, 931 PoE, mean 3.63. Buyers are houses' own works (repairs and rebuilding, obras.py) and a few houses holding a work; `TOWN` also sells 69 units against them (the countryside backstop).
- Royal depot (engine step 0b, `agent.gold += cost` engine.py:1986): 169 teja, 504 PoE, mean 2.98, 40 buys, paid from the treasury at 5% of it a turn (`TOWN_DEPOT_TREASURY_SHARE`, config.py:284) and only up to 36 units held (`TOWN_TEJA_REGEN` 2 x cap 6 x `TOWN_DEPOT_CAP_MULT` 3, config.py:259-277). The depot is full from about turn 30 (endowment 36.0 at turns 100 and 200), so it buys only what the Governor's housing draws down.
- Price against `BASE_PRICES["teja"]` 5.0 (resources.py:235): 3.35 at turn 1, 5.14 at turn 5, 4.3-4.5 through turn 25, 2.3 at turn 50, 2.4-2.7 at turns 80-100, 3.3-3.6 at turns 140-180. The ask follows the market by `Mill.decide_pricing` mill.py:360-410 (95% of ask after any no-sale turn with stock, line 396).
- Volume of the whole city's market teja, units a turn by 20-turn block: 8.5, 1.4, 1.9, 0.8, 1.3, 0.8, 1.2, 0.7, 0.3, 0.7 (probe2 `trades`, all sellers). The first block is the repair wave; after it the city takes about 1 a turn on the market and about 0.85 a turn from the depot.
- Output and unsold stock: the mill made 425 teja (mill.py:333), and 256 + 169 + 8 (its own works) + 3 (decay) = 436 left it, with 12 in store at the start. **Nothing is left unsold at the end.** The stock peaked at 81 at turn 28-35 and sold off slowly; that cost 322 in storage charges (`pay_storage_costs` base.py:187-222, 1% of base price a unit a turn beyond 2 turns, config.py:1403).

**3. What the inputs cost per unit of output.** Clay: 341 units bought, 285 PoE (0.83 a unit, base 0.8). The mill yields 2.5 teja per 2 clay (batch x 2.0 x tools). Clay is about 0.7 PoE per teja made: small. Chain margin at usual prices is **positive**: a crew of two on a batch makes 2 teja x 3.4 = 6.8 against clay 1.7 + wages 3.0 = 4.7, about +2.1 a batch before overhead and tools. The brick kiln (3 clay, 2 hands, x2) and the calera (2 piedra) and the sawmill (2 logs) have the same shape; only the calera's price (7.2 a unit, base 8) and input (2.1 a unit) differ.
**Tools are the one input that is dear.** `Mill.desired_purchase("tools")` -> `Building._desired_tools` base.py:382-394 holds `TOOLS_TARGET_STOCK` 6 (config.py:751); each batch wears 0.1 tool (`TOOLS_CONSUMPTION_RATE`, config.py:752); bonus x(1 + stock/3, capped at 2). The Tejar bought 13 tools for 826 PoE (63.5 each against `BASE_PRICES["tools"]` 40, resources.py:211): `_fill_raw_buys` market.py:746 (381, from the town) and the wholesale buy (market.py:897). That is 0.1 x 64 = 6.4 PoE of wear a batch for at most +2 teja (+6.5 PoE at 3.24): break-even at full bonus, a loss below it, and the stock of six (about 380) is bought up front and sits idle in the zero-output turns. Tools bill over 200 turns, mean of seeds 1700, 42, 7: Tejar 984, Horno 1,228, Calera 1,678, Aserradero 1,131 PoE.

**4. `engine:run_turn` in and out.**
- In +504: the royal depot above (engine.py:1986). Same line gives the Horno 2,183, the Aserradero 1,057, the Calera 222 in seed 1700.
- Out -193 (HEAD engine.py:2677, now `_owner_draws`): the owner household takes `AGENT_PROFIT_HIGH_FRAC` 25% (config.py:1583) of any turn in which the house's gold rose, and nothing returns on a losing turn. The Tejar's gold rises in the boom turns and falls through the idle ones, so it paid 193 while losing 1,145 overall. (That is what the new `OWNER_DRAW_CARRIES_LOSSES` switch in the tree is for; I did not run it on.)
- Other lines on its list: `_credit_step_inner` +825 / -464 (engine.py:1584 lends `CREDIT_LOAN_AMOUNT` at `CREDIT_INTEREST_RATE`; 1505 repays), `censos:take` +175 (a Church loan on the building), `censos:collect` -102 (interest), `_execute_terms` +277 / -89 (contract and gift terms), `apply_penalties` -70 (a fire event penalty), `_probanza` -60, `obras:advance` -77.
Reconciliation, seed 1700 Tejar: sales 931 + depot 504 + credit 361 net + censo 119 net + terms 188 net + 26 bribe = +2,129; outflows wages/overhead 1,400, clay 285, tools 826, storage 322, owner draw 193, works 77 and 46, penalty 70, probanza 60 = -3,279; net -1,150 against the observed -1,145.5 (1,081.6 -> -63.9). **Operating result without the borrowed 361 + 119 is about -1,840.**

**5. Is demand too small, or are costs above the price?**
Costs are not above the price: a working crew earns about +2 a batch and about 3 a unit of wages sits against 3.2-4.4 a unit sold. Demand is too small for a standing house:
- Fixed cost of the smallest crew: 2 hands x 1.5 + overhead 2 = 5 PoE a turn; the whole steady demand for teja (about 1 market + 0.85 depot a turn at about 3.2) is about 6.5 PoE a turn, shared with the Governor's backstop. Break-even at best, with zero tools and zero storage charge.
- The crew is sized for the wave: `CAPACITY_EXPAND_STEP` 7 (config.py:764) per sold-out turn (`CAPACITY_EXPAND_STREAK` 1) took `_capacity_top` 9 -> 16 -> 23 -> 30 -> 37 -> 40 by turn 15 (mill.py:198-204); hiring fills it at 3 a decision with a 4-turn lock (`MAX_WORKER_CHANGE_PER_TURN` 3, `WORKER_COMMIT_TURNS` 4, config.py:892-894). When the wave stops (turn 23) the guard `inter_held > inter_cap` mill.py:141-144 stops clay purchases, so no output, while shedding takes `CAPACITY_CONTRACT_STREAK` 4 idle turns to cut the ceiling by 7 and `staffing_cap` (base.py:266-290) to cut hands, again 3 at a time: 18 hands at turn 30, 12 at 40, 2 at 60. Those 35 turns cost about 700 in wages for no output.
- Mean over seeds 1700, 42, 7 for the four, 200 turns (probe5): sales (market + depot) / wages (of which in zero-output turns) / overhead / raw / tools / end gold: Tejar 1,337 / 1,046 (677) / 246 / 255 / 984 / -90; Horno 2,731 / 1,269 (658) / 362 / 576 / 1,228 / -11; Calera 1,983 / 1,702 (1,066) / 356 / 1,224 / 1,678 / -52; Aserradero 2,857 / 1,518 (1,057) / 287 / 637 / 1,131 / -57. Zero-output turns of 200: 69, 75, 98, 87.
- The Horno lives on the depot: 2,158 of 2,731 (79%); the Tejar 39%, Aserradero 47%, Calera 14% (the calera sells to houses at 7.2 and also buys 797 piedra for 1,673).

**Counterfactual (one run, seed 1700, 200 turns; a read of the sizes, not of a fix):** `TOOLS_TARGET_STOCK = 0` leaves the four at gold 8 / 118 / 154 / 455 (Tejar, Horno, Calera, Aserradero) instead of -64 / 16 / 9 / -105. Each still falls 900-1,300 from its purse, so tools are the second cause, not the first. Same run: 3 of 48 houses bankrupt in both.

## Findings
1. **AMBER, run.** Wages and overhead are paid in turns when the house makes nothing: 53-70% of the wage bill (above). Cause: one-sold-out-turn ceiling jumps of 7 (config.py:763-764) against a shed rate of 3 hands a 4-turn lock and the back-pressure guard (mill.py:141-144); a house with 81 teja in store pays 18 hands. Direction: the staffing rule has no memory that demand was a wave.
2. **AMBER, run.** The tools bill (984-1,678 PoE per house per 200 turns, bought at 64 against a base of 40) is as large as the input bill and as large as the sales of the Tejar. At full bonus a tool's wear costs about what the extra output earns; the up-front stock of 6 does not. Direction: Bruno's side (price and wear).
3. **AMBER, read + run.** The depot's cap of 36 teja and 5%-of-treasury budget (config.py:259-284) are the only steady buyers for brick and tile besides repairs; the depot is full from turn ~30 for teja. A house that depends on it (the Horno, 79%) is paid only for what the Governor consumes.
4. **AMBER, run.** failure_probe.py:102 reads `buildings` after the run, so a failed house whose Mill was seized by the censo shows none (also `Casa.open_works`). Not a game defect; the table's "Buildings" column is wrong for those rows.
5. **Info.** The owner draw takes 25% of a good turn with no carry-back (the in-tree switch addresses this). Its size on these four: 193 / 349 PoE over 200 turns in seed 1700; small against the rest.

## Acknowledged
Not checked (see below).

## Checked and sound
- Per-unit economics of a working crew (positive). Money reconciles: observed net equals the sum of the named flows to 5 PoE for the Tejar.
- Production books balance: Tejar teja made 425 = sold 256 + depot 169 + own works 8 + decay 3 less 12 start (inventory probe, `mill.py:333` in, `market.py:904`, `engine.py:2006` out).

## Not checked
- `crew/ACKNOWLEDGED.md` was not opened for this note.
- Whether the Horno / Calera / Aserradero wages-in-zero-output share is the same cause in every seed beyond 1700, 42 and 7; the other 15 seeds of the caller's 18 were not run.
- The 1600 start and the default (56-house) scenario; only `cartagena_1600` 1586 start.
- Why `TOWN` sells 69 teja against the Tejar (countryside backstop) and how much it takes from the works; the share of obras demand by house.
- The new `OWNER_DRAW_CARRIES_LOSSES` switch was not run on.
- Tests were not run.

## Asks
- Is a material house meant to live off a repair wave and the depot (so a standing crew is the defect), or to be a viable business at 1 to 2 units a turn (so demand is)? Options: raise the demand side (works, depot cap), or let the crew shrink to a sleeping minimum.

## Next
Next: Bruno - tool price 64 against base 40 and the up-front stock of 6, against what the bonus earns per batch; the depot's 79% share of the Horno's sales.
Next: Tomas - a house with 81 unsold tiles still pays 18 hands for 5 turns (turns 26-35, seed 1700): the staffing rule against a one-off wave.

## State I left
Scratch scripts and JSON in the worktree's `logs/tracer/` (git-ignored, kept so you can re-run; delete when done). Nothing written outside the worktree except this note. Files of others seen and left: `tools/failure_probe.py`, `tools/water_probe.py`, `tests/test_owner_draw.py`, `scriptoutputs/eval_econ_owner-draw-carry.*`, and the edits to `c1600/sim/engine.py` / `config.py`, which appeared mid-run.

## About my brief
The guide asks for scratch in `_crew_scratch/<name>/`; the caller named `logs/`, which I used. The brief names `c1600/sim/engine.py` lines 170 and 286 for the houses: they are 172 and 292 at this commit (the first is the frontier roster).
