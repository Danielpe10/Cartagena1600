# c16-qa — branch `water-aljibes` (plan step 2, water, E43) before its pull request — 2026-12-17
**Status:** RED — in every 200-turn run I tried, the cisterns' water flows into the bodegas: there it never runs off, the turn log and the briefing do not count it, and the owner's season-1 rationing sells nothing while the town goes short. Claim 3 is false, and the shortage figures in the journal include this leak.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 35 min (11:56 to about 12:30).
**Looked at:** uncommitted work in the `water-aljibes` worktree, against `origin/main` 9fea20f. Working tree not clean: the builder's changes, with the new files staged. I wrote this note and nothing else.

## Bottom line
The switch is clean. With `WATER_ON=False`, the full turn log of every rule-driven world I tried is byte-identical to `main`. Money is conserved with water on: 0.0 unexplained in every run. The gate passes. Before merging, fix F1: keep water out of the bodegas (`engine._bodega_thresholds` treats a cistern as a farm). Then rerun the probes, because the journal's dry-season figures will move. F2-F5 are smaller defects in code. F6-F13 are false statements or weak tests in the documents.

## What I ran
Scenario `cartagena_1600` unless named otherwise. Interpreter: the one the caller named. `PYTHONUTF8=1`.
- **Gate.**
  - Quick suite split by file over 10 processes: 719 passed, 1 skipped (74 s).
  - Slow suite: 23 passed.
  - **Whole suite in reverse file order, one process: 742 passed, 1 skipped (3 min 40 s).**
  - `tools/build_ontology.py --check`: up to date.
  - `tools/golden.py`: unchanged.
  - `ruff check .`: all passed.
- **Claim 1, rule worlds.** `git archive origin/main` into my scratch folder. I compared a hash of the whole turn log, turn by turn, for main and for the branch with water off.
  - 15 worlds, all identical, unexplained 0.0 in each:
    - `cartagena_1600`, 1586 and 1600 starts, seeds 1700, 42, 7 and 123, 60 to 200 turns;
    - `default`, seeds 1700, 99 and 7;
    - `frontier`, seeds 1700 and 42;
    - `ciudad`, seeds 11 and 5.
  - Half of the runs used `PYTHONHASHSEED=12345`.
- **Claim 2.** Water on, 9 worlds (all four scenarios, 100 to 200 turns): worst unexplained 0.0.
- **Determinism.**
  - Seed 1700 for 48 turns gives the same log under `PYTHONHASHSEED` 0, 1, 2, 3 and random, with water on and with it off.
  - Save at turn 7 and load: the next 10 turns are identical to a continuous run.
  - Two worlds turned alternately in one process: identical to each run alone.
- **Claim 9.** I reran both scorecards: six seeds on and off, and the 12 extra seeds on and off. I reran `tools/water_probe.py` (six seeds, and `--seeds 1700 --turns 100`). Every figure matched the files to the last digit.
- **Probes.**
  - Each turn's water record (4 seeds, 200 turns, 1586 start).
  - A trace of a cistern's stock through turns 187 and 188 of seed 42.
  - Water held in bodegas: 6 runs.
  - A probe with water kept out of the bodegas (patched in memory): 6 seeds.
  - A tasa on water in a running city.
  - An agent's PRICE on a cistern.
  - FOUND aljibe with water off, on main and on the branch.
  - An old save from main, loaded on the branch.
  - The austerity count inside `test_governor_chest`'s own run: a plug-in that counts.
  - 10 seeds of austerity, with water on and off.
  - Sales tax and the chest over 40 turns: 4 seeds, water on and off.
  - Households' spending on seed 1700.
  - 12 and 6 seeds with `BASE_WATER_DEMAND=0`.
  - The briefing budget test with its news filled to the cap.
- **Tests of the tests.** I put each defect back in memory with a plug-in loaded by `-p`. The tests caught each one:
  - carriers taxed: 2 tests fail;
  - tasa ignored: 1;
  - no run-off: 2;
  - rain drawn every turn: 1;
  - an agent's price keeps a share back: 1;
  - owner's draw at 25%: 1.

  Two defects got through (F11, F12).

## Findings

**F1 (RED, run). Cistern water leaks into the bodegas, past the cistern's size and its run-off.**
- **Where.** `engine.py:2958-2963` (`_bodega_thresholds`) counts an `Aljibe` among `agent.farms`. Its threshold is `land × 1.0 × BODEGA_DEPOSIT_EXCESS_TURNS` (3).
- **How it happens.** `engine.py:2161` deposits everything above that threshold after the houses post their orders and before the market clears. `Aljibe.run_off` (`aljibe.py:122`) never sees it.
- **Trace, seed 42, 1586 start, turn 188.** Santo Domingo's cistern holds 335.9 after the rains and 48.0 when the market opens: 48 = 16 × 3. Los Portales holds 234.3 and then 39.0 (13 × 3).
- **Six runs of 200 turns**, both starts: from turn 80 to 179 on, the bodegas hold 700 to 2,300 units of water. That is 2 to 7 times the size of the cisterns.

  | Seed and start | Cisterns hold | Their size | In bodegas | Bodegas' free room |
  |---|---|---|---|---|
  | 7, 1586 | 51 | 370 | 1,527 | |
  | 1700, 1586 | | | | 0 and 1 |

  On seed 1700 the bodegas are full: closed to every other good.
- **Season 1.** The owner keeps 45% of a cistern's size. It reads only its own small stock, so it sells nothing. Seed 42, turns 185, 189 and 193: the cisterns sold 0, and 56 to 63 of about 120 asked went unmet.
- **Fees.** The cistern houses pay 0.008 a unit a turn in bodega fees. They end with 0 to 50 in cash, too little to grow (a unit of size needs 160 on hand).
- **Without the leak.** I kept water out of the thresholds, in memory: six seeds, 1586 start, 200 turns.

  | Measure | As built | Water kept out of bodegas |
  |---|---|---|
  | Dry-season price | 1.38 | 1.22 |
  | Carriers' share | 11.7% | 4.3% |
  | Unmet | 4.8% | 1.9% |
  | Houses failed | 4.50 | 4.33 |

- **What it breaks.** Claim 3. Plan §3: "what is left above its size after the market runs off". The `held` figure in the turn log and the briefing. The journal's probe figures given to Daniel.
- **Reproduction:**
  ```
  run seed 42, START_1586_THIRDS=True, 200 turns. Each turn, sum
  b.tenant_inventory.get(a.id, {}).get("water", 0) over e.bodegas and e.agents,
  against sum(c.stock) over agua.cisterns(e).
  ```
- **Direction.** Keep water out of the bodegas (or count it, and ration on it). Add a test that a cistern's water leaves it only by sale or run-off.

**F2 (AMBER, run). A world saved before water crashes on its first turn.** Claim 7 says an old save "gets a book". It does, then fails.
- **Reproduction.** Save `cartagena_1600` seed 1700 at turn 6 with `origin/main`. Load it on the branch with `worldstate.load(path, force=True)`, then call `run_turn()`.
- **What happens.** `KeyError: 'water'` at `market.py:663`. The market's `price_history` was built from `RESOURCES` before water existed (`market.py:213`).
- **Why the test misses it.** `test_agua.py:230` deletes `agua` from a world the branch built, so it never meets a pre-water market.
- **Who loads such saves.** `tools/agent_cases.py:172` loads older runs' worlds with `force=True`. K3 covers the save format, not this claim.
- **Direction.** Give a loaded market a water row (`price_history`, `last_price`). Test with a pickled pre-water market.

**F3 (AMBER, run). With water off, an agent can still found a cistern.**
- **What happens.** With `WATER_ON=False`, `FOUND aljibe` passes every gate. The branch answers "funda un aljibe de madera: licencia de 150 pesos…". `main` refuses the same order ("orden no reconocida").
- **Why.** `_found_what` (`agent_actions.py:3819`) checks the good's era, not the switch.
- **What follows.** `agua.turn` never runs, so the cistern catches nothing, ever. The house has paid for a dead building.
- **What it breaks.** Claim 1 holds for rule worlds but not for agents' orders.
- **Direction.** Refuse the trade at the gate while water is off, and test it.

**F4 (AMBER, run). With the needs switch on, water follows the turn's events and loses its floor.**
- **What happens.** With `NEEDS_DEMAND=True`, the water asked on turns 2, 6 and 10 (Holy Week, season 2) is 11.8, 12.0 and 12.4. With the switch off it is 39-40. The floor is 60%, which is 24.
- **Why.** `town.py:1369` hands demand to `needs.demand(..., demand_mult, ...)`, which applies the turn's events to water too.
- **What it breaks.** Plan §3: water "follows the bodies… not the turn's events", and "with the needs on it is a need of its own". The switch is off on `main` (E40), so no run is hurt today.
- **Direction.** Keep the water need outside `demand_mult` and its floor. Test with the switch on.

**F5 (AMBER, run). The briefing budget of 9,200 is still a sample.**
- **Reproduction.** A plug-in that also fills `tl["events"]` in `_fill_every_list` with 12 events: names 14 characters long, descriptions cut to 160 characters by the context builder. Then `test_the_briefing_with_every_list_full_stays_inside_its_budget` fails: 9,211 and 9,230 tokens, against 9,200.
- **The code says so itself.** The comment at `cerebro_cartagena.py:1244` admits the news was a sample.
- **Direction.** Fill the news in the worst-case test and set the budget from that, or name what gives way.

**F6 (AMBER, run). The journal says the cisterns fill only in seasons 3-4.** `ECONOMY_JOURNAL.md:582`: "catch the year's rain in seasons 3-4".
- Season 2 catches 10% (`ALJIBE_FILL_BY_SEASON`), with the year's rain drawn the year before. Seed 42, 1586 start: 2,432 of 24,769 caught.
- The plan (0/10/40/50%) is right. Claim 3 as given to me ("fill only in seasons 3-4") is false.

**F7 (AMBER, run). The austerity figure is wrong.** `ECONOMY_JOURNAL.md:616` and `test_governor_chest.py:33` say seed 1700 goes 19 → 24.
- The test's own run counts **27** austerity turns with water on (a counting plug-in).
- Ten seeds give 17 to 28 with water on and 16 to 30 with it off. Seed 42 is 30 on `main`, so `main`'s old bound of < 24 was a one-seed bound.
- The new ≤ 30 keeps the test's intent (well away from 36), with 3 turns to spare on seed 1700.

**F8 (AMBER, run). The cisterns pay no sales tax either.** `ECONOMY_JOURNAL.md:627` says "the carriers pay none and the cisterns pay it".
- The cistern houses' `agent_type` is `farmer`, which is exempt.
- Seed 1700, 40 turns: the cisterns sold 1,829 of water and paid 0.0 in tax.

**F9 (AMBER, run). The stated cause of the lighter chest is not borne out.** `ECONOMY_JOURNAL.md:615`.
- **The scale.** In 40 turns the carriers sold 106 of water: about 4 of tax forgone at 4%. All the water bought was 1,935, about 77 of tax.
- **The fall.** The sales tax fell by:

  | Seed | Sales tax lost in 40 turns |
  |---|---|
  | 1700 | 1,491 |
  | 42 | 566 |
  | 7 | 1,154 |
  | 11 | 0 (its chest is higher) |

- **What it means for Daniel.** The open question he is given ("should water pay the sales tax?") would recover a few pesos. Cause: CANNOT TELL.

**F10 (AMBER, run). The merchants explanation is not borne out.** `ECONOMY_JOURNAL.md:612` says households' spending fell 12% while water was 3.7% of it.
- **The figures.** I measured 189,933 → 154,155 (−19%), with water 4.0% of it. Seed 1700 ends with 21,657 people, against 25,000 with water off. That accounts for most of the fall: per head it is −6%.
- **With no water bought at all** (`BASE_WATER_DEMAND=0`, 12 seeds), the extra failures mostly remain:

  | Water | Failures outside the cistern houses | Merchants' failures |
  |---|---|---|
  | Off | 3.75 | 11 |
  | On | 4.83 | 19 |
  | On, none bought | 4.67 | 14 |

- **The catch.** Contentment also fell in that variant, so it is not clean. The stated cause ("water takes part of what households would spend on imports") is not supported. The real cause: CANNOT TELL.

**F11 (AMBER, read and run). Other plan and test statements are false.**
- **The player's catalogue.** Plan line 40 says "the order FOUND and the player's catalogue reach it with no new code path".
  - FOUND needed `make_farm` (`agent_actions.py:3881`).
  - The player's catalogue (`houses/player.py:99`) has no `farm:water`. `player_gates.building(…, "farm:water", 100)` answers ok ("obra 0"), and `add_player_building` then raises "Unknown building type".
- **The FOUND path is untested.** I made `make_farm` return a plain Farm only on the FOUND path: the one test that failed was `make_farm`'s own unit test. No test checks that a FOUND aljibe is a cistern.
- **The abasto under water.**
  - `test_abasto.py:358` says "tests/test_agua.py runs the two together". `test_agua` asserts nothing about the abasto. The changed test runs with water off, so the shipped default is no longer tested end to end.
  - With water on, the abasto is awarded on all six standard seeds within 60 turns, between turns 20 and 28 (seed 1700: 24). A 28-turn window with water on would test it.

**F12 (AMBER, read and run). Constants outside `config` (house invariant).**
- **Bare numbers in code:**
  - `aljibe.py:76`: `capacity * 0.5` (the growth trigger);
  - `agua.py:189`: 0.8 and 1.2 (dry and wet year; the plan states 0.8 as a rule).
- **A ceiling given twice.**
  - `resources.py:840` writes `price_ceil_mult = 2.20` again, beside `config.PRICE_CEIL_WATER`, and no test holds the two equal. With the chain's ceiling put back at 4.0 in memory, `test_agua` still passes 24 of 24: the "two ceilings" bug the journal reports fixed can return silently.
  - Claim 5 holds today. The market's table, the chain, config and `_price_bounds` all give 2.2; an agent's help line says "allowed 0.3 to 2.2".
- **Dead constants.** `config.py:452/470/488` add water elasticities per class (−0.03, −0.05, −0.08). Nothing reads them for water: `DEMAND_ELASTICITY` is read only for `STRATA_DIRECT_DEMAND`, at `town.py:1337`. The plan says one value, −0.05.

**F13 (AMBER, read). The dry season is named differently in different places.**
- "December to April" in `aljibe.py` and in `agua.py`'s docstring.
- "January-June" in `config.WATER_DRY_SEASONS`.
- With Holy Week in season 2, seasons 1-2 are January to June.

## Acknowledged
- K3: saves are pickles tied to the code version. F2 is about the branch's own claim, not about the format.
- K4: module state is shared by a process's worlds. Two water worlds turned alternately in one process matched their separate runs.
- K5: the golden run reaches only `cartagena_1600`. Covered here by the 15-world comparison.
- K10: `engine.run_turn` grows from 1,014 to 1,016 lines, exactly the cap in `test_guardrails.py:85`; the journal gives the reason.

## Checked and sound
- **Claim 1 (rule worlds):** identical to `main`. No `agua` key, and no water in prices, demand or trades (test, and the run comparison).
- **Claim 2:** unexplained 0.0 everywhere.
  - The carriers' pay goes to the poor stratum, untaxed: the test, and a run showing tax 0 and `poor:water-carriers` equal to what they were paid.
  - Growth is paid to construction (unit test). The owner's draw goes to the high stratum (code).
- **Claim 3 apart from F1 and F6:** the year's rain is rolled only in season 3 (test, and the put-back defect).
- **Claim 4, in a running city:**
  - a tasa of 1.5 keeps the carriers away and leaves 40.7 of 40.7 unmet;
  - a tasa of 2.0 lets them sell 20.
- **Claim 6:** an agent's `PRICE water +10%` in season 3 posts 70.0, the whole stock. The rule owner keeps 30%.
- **Claim 7:** the frontier roster has no cistern houses (test, and a 26-house run).
- **Changed tests that keep their intent:**
  - `test_obras`: the turn-1 wear is real. Water on: Granja de Trigo, thatch, `WORN`. Water off: none. The start is still checked at 1.0 before the turn.
  - `test_cabildo`: lowering the whole term is the sturdier test of the same rule.
  - `test_live_run_1208`: the regular expression is weaker but keeps the intent.
  - `test_needs`, `test_contentment_and_interest`, `test_building_names`, `test_ashes_view`, `test_sim`: these follow the new roster and need.

## Not checked
- Agent runs with a model: nothing that costs money was run.
- The play server and the export page: one dictionary entry each, read only.
- Under a tasa that leaves the town without water, the plaza's quote fell to 0.97 (cap 1.5). At a cap of 2.0 it stood at 2.2, above the cap. This is how quotes behave under any tasa; I did not chase whether that is intended.

## Asks
- May a cistern's water be stored in a bodega at all? Options:
  - no: it stays in the cistern, and what is above the cistern's size runs off;
  - yes: then it is counted in "held" and rationed with the rest.
- Sales tax on water. Today neither the carriers nor the cisterns pay it. Options:
  - leave water untaxed;
  - tax both;
  - tax the carriers only.
- The cisterns are built in thatch, so they wear like a roof. Options: keep it, or build them in stone like the town's other masonry.

## Next
- Next: Bruno - `turn_log["agua"]["held"]` against the cisterns' stock plus the water the cistern houses hold in bodegas. Two figures that should agree.
- Next: Walter - trace the briefing's "Water:" line against the bodegas' tenant stock on seed 42, 1586 start, turns 100-200.
- Next: Danilo - the dry season. Code and documents call seasons 1-2 "December to April" in places and "January-June" in others.

## State I left
- My scratch subfolder, inside the scratch folder the caller named, is deleted. The builder's files in that folder were seen and left.
- The test runs appended to `logs/` in the worktree (`_test_decisions.jsonl`, `_test_runs/`, `cerebro_journal.txt`).
- I used `git archive` (`origin/main`) into my scratch folder only.
- No branch, index or code file was touched. The one file I wrote is this note.

## About my brief
- The caller named a scratch folder outside the repository, a sibling folder under `<Projects>`, instead of the guide's `_crew_scratch/tomas/`. I followed the caller.
- The guide's estimate of the suite's time (14 to 23 minutes) is long on this machine: the whole suite ran in 3 min 40 s in one process.
