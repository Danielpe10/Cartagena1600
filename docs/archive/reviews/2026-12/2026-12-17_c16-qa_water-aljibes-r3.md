# c16-qa — branch `water-aljibes` (plan step 2, water, E43), round 3 after rulings E49 and E50 — 2026-12-17
**Status:** AMBER — no RED, and every figure in the documents reproduces to the digit. But "every cistern is stone" fails once a cistern is rebuilt, water is still taxed on a private sale, and a save from `main` still crashes when water is off.
**Round 3: the approach is in question, not the patch** (guide, C15). The ask is under "Asks".
**Level:** 3 (asked: re-check; the change touches `c1600/systems/market.py`, `c1600/systems/obras.py`, `c1600/sim/engine.py`, `c1600/buildings/aljibe.py`, `tests/golden/`). **Round:** 3 on this topic. **Took:** about 12 min of commands (14:20 to 14:32), plus reading.
**Looked at:** commit 10a4111 on `water-aljibes` (the same commit as `origin/water-aljibes`), base `origin/main` 9fea20f. The working tree was clean. Round 2 reviewed 8d553df, so this round covers 5f21313 (round 2's fixes), f07df46, 480acfb, f93efc9 and 10a4111.

## Bottom line
- **What holds.** With water on, the ledger balances. With water off, every turn log I compared is identical to `main`. The golden run is unchanged. The scorecards and probes reproduce exactly. Round 2's fixes hold for F14, F15, F16 and F17, and for F2 with water on.
- **Before merging, decide or fix:**
  - **R1:** a razed cistern is rebuilt in timber (by the rule) or thatch (by an agent's REBUILD).
  - **R2:** the briefing quotes FOUND *aljibe* at timber prices, half what the verb then charges.
  - **R3:** a private SELL of water still pays the alcabala.
  - **R4:** a save from `main` crashes on the branch when water is switched off.
- **R6 is for Daniel.** Stone makes the 1586 start raze 60% of the cisterns, up from 15%. No document reports this.

## What I ran
Interpreter: the one the caller named, with `PYTHONUTF8=1`. Scenario `cartagena_1600` unless named.
- **Gate.**
  - The whole suite in reverse file order, one process, slow tests included: 755 passed, 1 skipped (4 min 47 s).
  - The three changed test files alone, in both orders: 108 passed each time.
  - `test_live_run_1208.py` and `test_obras.py` with water switched off by a plug-in: 72 passed.
  - `tools/build_ontology.py --check`: up to date.
  - `tools/golden.py`: unchanged.
  - `ruff check .`: all passed.
- **Water off against `main`.**
  - `git archive origin/main` into my scratch folder. I hashed the whole turn log of each world: `cartagena_1600` seed 42 (1586 start, 100 turns), `cartagena_1600` seed 11 (1600, 60 turns), `default` 99, `ciudad` 5 and `frontier` 42.
  - `main` ran under `PYTHONHASHSEED=4242` and the branch under 0. All 5 logs are identical, with 0.0 unexplained.
- **Saves written by `main`'s code**, loaded on the branch with `force=True`:
  - `cartagena_1600` 1700 at turn 6, `cartagena_1600` 42 with the 1586 start at turn 10, and `default` 7 at turn 6.
  - With water on, each ran 12 turns: two stone cisterns, a water price, unique ids, 0.0 unexplained.
  - With water off, see R4.
- **Water on.**
  - `cartagena_1600` 11 (1586 start, 80 turns), `default` 7 and `ciudad` 99 (60 turns each), under `PYTHONHASHSEED` 1 and 777: identical logs, 0.0 unexplained.
  - A save at turn 20 of seed 11 (1586 start), then a load: the next 15 turns are identical to a continuous run.
- **The builder's figures, rerun at 10a4111.**
  - `tools/econ_scorecard.py` on six seeds, on and off.
  - The same tool on the twelve seeds (1-14 without 7 and 11), on and off.
  - `tools/water_probe.py` with the 1586 start (200 turns) and the 1600 start (100 turns).
- **Probes.**
  - Cistern material and condition each turn: seeds 1-40, 1586 start, 45 turns.
  - Cisterns razed at the 1586 start, at 10a4111 and at f07df46.
  - The FOUND offer in the briefing against the verb's charge.
  - A private SELL of water, and accepting it.
  - REBUILD of a sound stone cistern in thatch.
  - The player's cistern through `player_gates.building` and `add_player_building(material="thatch")`, then 40 turns.
- **Tests of the tests.** A plug-in loaded with `-p` executed each module from source with one line reverted, before anything imported it:

  | Defect put back | Result |
  |---|---|
  | Water taxed again (`market.py:1092`) | `test_water_is_untaxed_whoever_sells_it` fails |
  | The 1586 draw no longer skips the cistern (`obras.py:474`) | `test_every_cistern_is_stone_…` and `test_obras` fail |
  | FOUND takes the named material (`agent_actions.py:3874`) | the stone test fails |
  | The catalogue prices water in timber (`player.py:136`) | the stone test fails |
  | The `Aljibe` default material removed | the stone test fails |
  | `add_player_building` takes the named material (`engine.py:859`) | **nothing fails**, see R5 |
  | F14: the one-cistern gate off | `test_one_cistern_a_house` fails |
  | F15: the player's draw at 85% | the player-share test fails |
  | F16: the needs record not rescaled | 2 tests fail (`test_agua`, `test_needs`) |
  | F2: `adopt` not called | the old-world test fails (`KeyError`) |
  | The repair line's queue note removed (the changed `test_live_run_1208` test) | it fails |

## Earlier findings
| # | Now | Evidence |
|---|---|---|
| F2 | **Fixed with water on; still open with water off** (run) | Three `main` saves run with water on. With water off they crash: R4 |
| F14 | Fixed (run) | FOUND refuses a second *aljibe* (gate "rate"). No other path hands a house a building: the only `add_building` calls are the engine's start, `agua.found_cisterns` and the finish of a work |
| F15 | Fixed (run) | The player's cistern draws 0.25 and gains 197 over 40 turns (seed 1700) |
| F16 | Fixed (run) | The test fails with the rescale removed. Each pair of constants now reads one name (`config.py:579`, `:644`) |
| F17 | Fixed (read) | The plan's budget line now says 9,350 / 9,209 / 9,240. The sales-tax lines follow E50. The Construir page is named. `resources.py:825` and `test_agua.py:3` are corrected. The scorecard names f93efc9, whose code it measured |

## Findings

**R1 (AMBER, run). A razed cistern is not rebuilt in stone.**
- **What happens.** E50 says every cistern is stone. `DECISIONS.md` E50, plan line 44 and journal line 654 say this is built. It holds only when a cistern is first built. A REBUILD sets the material named in the order (`obras.py:364`).
- **By the rule.** The 1586 start razes 60% of the cisterns (R6). Each one is rebuilt by `rule_houses`, whose material comes from `rule_material` (`obras.py:559`): timber when the house cannot pay for stone.
  - Seeds 1-40, 1586 start, 45 turns: of 48 cisterns rebuilt, **17 were rebuilt in timber**, in 14 of the 40 seeds.
  - One of them is scorecard seed 11: *Aljibe de los Portales* is timber from turn 18. Seed 5 does the same with *Santo Domingo*.
- **By an agent.** The REBUILD verb takes any material (`agent_actions.py:4048`).
  - `apply(e, "Aljibe de los Portales", "REBUILD farm thatch", 3)` on its sound stone cistern (seed 1700) is accepted: "manda levantar su aljibe en pie en paja: unos 69 pesos".
  - Three turns later the cistern is thatch.
  - For a razed cistern the briefing offers `thatch ~74/1t; timber ~139/2t; stone ~290/4t` (`agent_actions.py:4105`).
- **The test** checks the cisterns only as the world is built, before any rebuild.
- **Reproduce.** Set `START_1586_THIRDS=True`, seed 11. Run 20 turns and read `obras.material_of` of each `Aljibe`.
- **Direction.** For a building with `fixed_material`, REBUILD keeps that material (refuse others at the legality gate) and the briefing offers only it. Add a test of a razed cistern rebuilt by the rule. Or rule otherwise (Asks).

**R2 (AMBER, run). The briefing's FOUND offer prices an *aljibe* in timber.**
- **Where.** `_found_open` (`agent_actions.py:3915`) and `rule_house_founds` (`:3970`) use `BUILD_NEW_MATERIAL` (timber) for every place.
- **Reproduce.** Seed 1700, turn 3, `FOUND_OFFER_MAX=30`, a house with 20,000 and the favour.
  - The offer says "aljibe … licence 150 + work ~139/2t".
  - `FOUND aljibe` then charges "licencia de 300 … obra unos 294 … en 4 vueltas".
- **What it breaks.**
  - The claim that no path prices a cistern in another material.
  - The briefing quotes half the real cost, and its cash filter admits houses that cannot carry the stone work.
  - With `RULE_FOUND_ON` (off by default), the rule picks its founder by the timber cost. It gives the Governor a gift before FOUND (`:3992`), so a founder that cannot pay for stone keeps its loss.
- **Direction.** Use the one material function in all three places. Assert the offer against the verb's charge in a test.

**R3 (AMBER, run). Water sold by a private offer pays the alcabala.**
- **Where.** `_execute_terms` (`agent_actions.py:2208`) taxes every SELL/BUY at the Governor's rate.
- **Reproduce.** Seed 1700, turn 3.
  1. `apply(e, "Aljibe de Santo Domingo", "OFFER Hacienda San Marcos | sell water 10 1.0 | agua", 3)`.
  2. `apply(e, "Hacienda San Marcos", "ACCEPT 1", 3)`.
  3. The treasury gains 0.40 and the seller 9.60.
  4. The message says "alcabala 0": it rounds 0.40 to whole pesos, which hides the tax.
- **What it breaks.** E50: "water pays no sales tax (neither the carriers nor the cistern houses)". The commit says "from any seller".
- **Direction.** No tax on water in `_execute_terms` either, with a test.

**R4 (AMBER, run; F2 residual). A save from `main` crashes on the branch when water is off.**
- **Reproduce.**
  1. With `main`'s code, build `SimEngine(seed=1700, scenario="cartagena_1600")`, run 6 turns, `worldstate.save`.
  2. On the branch, set `config.WATER_ON=False`, then `worldstate.load(path, force=True)` and `run_turn()`.
  3. The result is `KeyError: 'water'` at `market.py:663`. A `default` save does the same.
- **Why.** `agua.adopt` returns at `agua.py:195` when the switch is off, before it adds the market's row. `market.clear` still loops over every good in `RESOURCES`, water included. Round 2's direction was to add the row "whatever `on()` says".
- **What it breaks.** "Off, identical to `main`" holds for new worlds only. The PR body's "All findings are fixed" is not true for F2.
- **Direction.** Add the row whenever it is missing, whatever the switch. Test with water off as well.

**R5 (AMBER, run). The player's stone cistern has no test.**
- **What I saw.** With `engine.py:859` put back to `material or config.BUILD_NEW_MATERIAL`, all 196 tests pass in the six files that build a player's building (`test_agua`, `test_obras`, `test_player_gates`, `test_calidad`, `test_contracts`, `test_worldstate`).
- **What the defect would do.** The gate quotes "obra 300" and the engine would charge 150 for a timber cistern.
- **Today it holds** (run): `add_player_building("water", "farm", 150, material="thatch")` builds stone and charges 450.
- **Direction.** Add a test of `add_player_building` for water that asks for another material.

**R6 (AMBER, run and read). Stone quadruples the cisterns razed at the 1586 start, and no document says so.**
- **Why.** `START_1586_RAZE_WEIGHT` weighs stone 4 and thatch or timber 1 (Drake pulled down the good houses).
- **Figures.** Seeds 1-40, `cartagena_1600`, cisterns at the start:

  | Commit | Razed | Damaged | Sound |
  |---|---|---|---|
  | f07df46 (thatch or timber) | 12 of 80 | 36 | 32 |
  | 10a4111 (stone) | **48 of 80** | 19 | 13 |

  A razed cistern yields nothing until it is rebuilt, which took 17 to 34 turns in my runs.
- **The journal.** Journal line 656 explains why the seed's path moved (the material draw). It does not mention the razing.
- **Journal line 670** says the "one more house" was "mostly the thatch cisterns and the six seeds' luck". That is not shown. On the same six seeds, stone fails 4.50 against thatch's 4.33. And stone changes the 1586 damage of every house in the city (its own generator's draws and the raze weights), so a seed's thatch and stone runs are not like for like.
- **Direction.** State the razing figure and drop the causal reading, or rule the cistern's raze weight (Asks).

## Acknowledged
- K3: saves are pickles tied to their code version. R4 is about the branch's own claim on `main`'s saves, not the format.
- K4: module state shared by a process's worlds. E50 adds none.
- K5: the golden run covers `cartagena_1600` only. Covered here by the five-world comparison with water off.
- K10: `engine.run_turn` stays within its cap: `test_guardrails` passes.

## Checked and sound
- **Untaxed in the market.** Every water trade in the market pays 0 tax. That includes a house that is not a farmer, and a per-good player rate, which line 1092 overrides. Water is not in `TOWN_SUPPLIES` or `TRADEABLE_GOODS`, so no other stage of the market sells it. Money balanced in every run.
- **Stone at construction.** Stone holds for the roster, a world adopted by `agua.adopt` (from three `main` saves), FOUND with "madera" named, the player's catalogue price (300) and `add_player_building`.
- **No bodega.** `_bodega_thresholds` skips an `Aljibe`. Water bought privately stays in the buyer's own stock, because deposits only take the goods of the house's own farms and mills.
- **The two changed tests.**
  - `test_obras` still holds every other farm to "not stone", and now also requires a cistern to be stone.
  - `test_live_run_1208`'s repair test sets the damage itself and still fails when the queue note is removed.
  - With water on, seed 1700 leaves no bodega damaged, as the journal says.
- **Every figure in the documents.** These reproduce at 10a4111:
  - the six-seed scorecard, identical to `eval_econ_water-aljibes.md` apart from a trailing blank line;
  - the off column: 3.33, 0.684, 0.556;
  - the twelve seeds: 3.42 against 3.75, middle class 0.577 against 0.553;
  - both probe tables (1.22 / 0.91 / 3.9% / 2.0%; 1.19 / 0.88 / 3.0% / 1.4%);
  - the 18-seed means of 3.8 and 3.6;
  - `test_agua`'s 36 tests.
- **The rulings' rows.** E49's and E50's sources and texts match the journal.

## Not checked
- Agent runs with a model: nothing that costs money was run.
- The play server's pages: not served. Port 5000 and the containers were left alone.
- A branch save made before E50 (cisterns in thatch). It keeps its thatch cistern when loaded, by reading, since `fixed_material` defaults to false. Only the builder's own runs could hold one.

## Asks
- **Round 3: go on as it is, cut it down, or do it another way?** The water core has been sound since round 2: money, determinism, the switch for new worlds, the figures. Each round has found more paths around one rule: a bodega, a tax, a material. My options:
  - **(a)** Fix R1 to R5 here and merge.
  - **(b)** Merge now with E50's stone and tax claims marked partly built, and take R1 to R4 as a follow-up.
  - **(c)** Move "a cistern is stone and untaxed" into one place (`agua.py`) that FOUND, REBUILD, the briefing and every sale ask. Today each path carries its own special case.
- **A razed cistern** (R1): must it be rebuilt in stone, even if its owner can then pay only later? Or may a poor owner rebuild in timber?
- **The 1586 raze weight for a cistern** (R6): should a cistern carry stone's weight of 4, as a house pulled down for the ransom, or a weight of its own?

## Next
- Next: Bruno - water sold over 200 turns against the cisterns' capacity, at the 1586 start, on seeds where a cistern is razed (60% of cisterns) and where none is (R6).
- Next: Danilo - "every cistern is stone" (E50, plan line 44, journal line 654) against REBUILD, which takes any material (R1).

## State I left
- **Scratch.** I worked in `tomas/` inside the scratch folder the caller named, and deleted it at the end. It held exports of `origin/main` and f07df46, three saves, scripts and outputs. The builder's files in that folder were seen and left.
- **Logs.** Test runs appended to `logs/` in the worktree (`_test_decisions.jsonl`, `_test_runs/`, `cerebro_journal.txt`). My own scripts ran inside `clean_room`.
- **Git.** I used `git archive` (`origin/main`, f07df46) into scratch only, and one `git fetch`.
- **Files.** No branch, index or code file was touched. The one file I wrote is this note.

## About my brief
- The caller named a scratch folder outside the repository instead of `_crew_scratch/tomas/`. I followed the caller.
- The caller said round 2 reviewed f07df46. The round 2 note reviewed 8d553df, so this round also covered 5f21313's fixes.
- Single-process runs were fast on this machine: the suite took 4 min 47 s, the golden run 2 s, and the six-seed scorecard about 10 s.
