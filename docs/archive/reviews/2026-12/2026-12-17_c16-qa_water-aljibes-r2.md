# c16-qa — branch `water-aljibes` (plan step 2, water, E43), re-check after round 1 — 2026-12-17
**Status:** AMBER — F1 (RED) is fixed and no RED is left, but F2 is still open: a real save from `main` on `cartagena_1600` still crashes on its first turn. Four new gaps: a house with two cisterns, the player's cistern, the needs record, and statements in the documents.
**Level:** 3 (asked: re-check; the fixes touch `c1600/sim/engine.py`, `c1600/systems/town.py`, `c1600/systems/agua.py`). **Round:** 2 on this topic. **Took:** about 15 min of commands (12:40 to 12:55), plus reading.
**Looked at:** commit 8d553df on `water-aljibes`, base `origin/main` 9fea20f. The working tree was clean.

## Bottom line
- The leak into the bodegas is gone. I checked six 200-turn runs, put the defect back to see the test fail, and reran the probes, which match the committed file to the digit.
- With water off, every turn log I tried is still identical to `main`. Money is conserved with water on.
- Before merging:
  - **F2:** give a loaded market its water row even when the saved world's era goods lack water.
  - Decide **F14** and **F15**: two cisterns in one house; the player's cistern losing 85% of its profit.
  - Correct the statements in **F17**.

## What I ran
Interpreter: the one the caller named, with `PYTHONUTF8=1`. Scenario `cartagena_1600` unless named.
- **Gate.**
  - Whole suite in reverse file order, one process, slow tests included: **749 passed, 1 skipped** (4 min 35 s).
  - `tools/build_ontology.py --check`: up to date.
  - `tools/golden.py`: unchanged.
  - `ruff check .`: all passed.
- **Water off against `main`.**
  - `git archive origin/main` into my scratch folder. I hashed the whole turn log of each world and compared:
    - `cartagena_1600` seed 42, 1586 start, 120 turns;
    - `cartagena_1600` seed 7, 1600 start, 80 turns;
    - `default` seed 99, `frontier` seed 42 and `ciudad` seed 5, 60 turns each.
  - `main` ran under `PYTHONHASHSEED=12345`, the branch under 0. All 5 are identical; unexplained 0.0.
  - `golden.run()` with `WATER_ON=False` against `main`'s `rule_city.json` figures: 0 moved.
- **Water on.**
  - 4 worlds (`cartagena_1600` 1700/1586/120 turns, `default` 7, `frontier` 11, `ciudad` 99, 80 turns each), each run under `PYTHONHASHSEED` 1 and 777: identical logs, unexplained 0.0.
  - Save at turn 9 (seed 42, 1586 start) and load: the next 12 turns are identical to a continuous run.
  - Two worlds turned alternately in one process: identical to each run alone.
- **The builder's figures, rerun.** Every figure matched the files and the journal:
  - `tools/water_probe.py`, both starts;
  - `tools/econ_scorecard.py`, six seeds, on and off;
  - the twelve-seed scorecard, on and off.
- **Tests of the tests.** A plug-in loaded with `-p` put each round-1 defect back in memory. Each new test fails:

  | Defect put back | Test that failed |
  |---|---|
  | F1: the bodega skip removed | `test_a_cisterns_water_leaves_it_only_by_sale_or_run_off` |
  | F2: the market rows removed | `test_a_world_saved_before_water_runs_its_next_turn` |
  | F3: `good_on` always true | `test_switched_off_no_cistern_can_be_founded_or_bought` |
  | F4: the restore removed (source patched in memory) | `test_with_the_needs_on_water_keeps_its_headcount_and_floor` |
  | F11: FOUND builds a plain Farm | `test_a_founded_aljibe_is_a_cistern` (and `make_farm`'s own test) |
  | F12: the chain's ceiling at 4.0 | `test_water_has_one_price_ceiling` |

- **Probes.**
  - A save written by `main`, on `cartagena_1600` and on `default`, loaded on the branch.
  - The needs switch on for 12 turns.
  - The briefing's worst case with water on and off.
  - The player's `farm:water` through `player_gates.building` and `add_player_building`, over 24 and 40 turns.
  - A second FOUND *aljibe* by a house that already has one.
  - The sales tax on water sold by a founded cistern.

## Round-1 findings
| # | Now | Evidence |
|---|---|---|
| F1 (RED) | **Fixed** (run) | Six runs of 200 turns (seeds 42, 7, 1700 and 11, 1586 start; 42 and 1700, 1600 start). Bodegas held 0.0 water on every turn. No cistern ever held more than its size after the market. `held` matched the owners' stock within 0.05. The probe tables are identical to `scriptoutputs/eval_water_probes.md` |
| F2 | **Still open** (run) | See below |
| F3 | Fixed (run) | Test fails when undone |
| F4 | Fixed for what is bought (run); **changed**, see F16 | Needs on, Holy Week turns 2, 6 and 10: water asked 39.3, 39.9 and 41.2 (floor 24), and water is first in the buying order |
| F5 | Fixed (run) | Measured 9,240 with water and 9,209 without, against 9,350. The news is now a bound in practice: descriptions are cut at 160 characters, and only the event name is uncut. The longest name in the code is "War Rumour with England" (23 characters, against the test's 21), about 3 tokens more |
| F6 | Fixed in the journal, the plan and `agua.py`; two comments left (F17) | |
| F7 | Fixed | |
| F8 | Fixed for the two roster houses; false for a founded cistern (F17) | |
| F9, F10 | Fixed: both causes are now stated as not known | |
| F11 | Fixed (run): catalogue entry, FOUND test, abasto run parametrized (40 turns with water on). The new catalogue entry raises F15 | |
| F12 | Fixed (run) | Constants moved to config; the per-class elasticities removed; the ceiling test fails when undone |
| F13 | Fixed | |

## Findings

**F2 (AMBER, run; still open). A `cartagena_1600` world saved by `main` still crashes on its first turn on the branch.**
- **Reproduction.** With `origin/main`'s code:
  1. Build `SimEngine(seed=1700, scenario="cartagena_1600")`.
  2. Run 6 turns, then `worldstate.save`.
  3. On the branch, `worldstate.load(path, force=True)`, then `run_turn()`.

  The result is `KeyError: 'water'` at `market.py:663`, by `engine.py:2230`, as in round 1.
- **Why.**
  - `agua.turn` (`agua.py:167`) returns at `if not on(sim)` before its two `setdefault` lines (`agua.py:174-175`).
  - `on()` reads the saved `goods_allowed`, which `main` built without water. `market.clear` loops over the branch's `RESOURCES`, which include water.
  - With water added to the loaded world's `goods_allowed` and `town.allowed_goods` in memory, the same save runs.
- **Why the test passes.** `test_agua.py` deletes the rows from a world the branch built, whose era goods include water. That is not the shape of a real old save.
- **The blended roster.** A `default` save from `main` loads and runs, but it has no cistern houses:
  - water stands at 2.19-2.2 (its ceiling) every turn;
  - about half of it goes unmet: 30 of 60, then 18.5 of 38.5.

  It does not fail, but it runs differently from how it ran on `main`.
- **Who loads such saves.** `tools/agent_cases.py` loads older runs with `force=True`.
- **What it breaks.** The round-1 claim that a world saved before water gets a book and runs.
- **Direction.** Add the market's water row whenever it is missing, whatever `on()` says. Test with a save that `main`'s code wrote, or with a market pickled without water.

**F14 (AMBER, run; new). A house with two cisterns stores only the first one's size, and the record counts its water twice.**
- **Reproduction.** Seed 1700. At turn 3:
  1. Give *Aljibe de Santo Domingo* 20,000 gold.
  2. `politics.gift(..., GOVERNOR, 300)`.
  3. `agent_actions.apply(e, "Aljibe de Santo Domingo", "FOUND aljibe", 3)`.

  The order is accepted, and the work finishes by turn 6.
- **What follows.**

  | Turns | The house holds | Its cisterns' sizes | The log's `held` | The log's capacity |
  |---|---|---|---|---|
  | 7-8 | 50.0 | 50 + 70 | 150.0 (real: 100) | 170 |
  | 19 on | 60 | 60 + 70 | 170 | 180 |

  `turn_log["agua"]["cisterns"]` shows the house with size 70 only: the second entry overwrites the first.
- **Why.**
  - `Aljibe.stock` and `run_off` (`aljibe.py:57`, `aljibe.py:122`) read and cut the house's one inventory, cistern by cistern. The first cistern's `run_off` caps the house at its own size.
  - `WaterBook.snapshot` (`agua.py:135`) adds every cistern's `stock`, which is the same house inventory each time.
- **Who can reach it.** The briefing's FOUND offer leaves out a chain the house already runs (`agent_actions.py:3920`), and the rule founding does too. The FOUND verb itself accepts it. An agent that writes `FOUND aljibe` for a house that already has a cistern gets a second building that stores nothing. Every house's "Water:" line then overstates the cisterns.
- **What it breaks.** "A cistern's water leaves it only by sale or run-off" and "`held` equals the owners' stock" (the F1 test), on the agents' path.
- **Direction.** Either refuse a second cistern in one house at the gate, or keep stock, run-off and `held` per house, against the sum of its cisterns' sizes. Add a test for either.

**F15 (AMBER, run; new). The player's cistern hands 85% of its profit to the high households.**
- **What happens.** `agua.profit_draw_frac` (`agua.py:146`) gives `ALJIBE_PROFIT_DRAW` to any house that holds only cisterns. The house behind a player's building is such a house.
- **Reproduction.**
  1. Seed 1700: `add_player("Jugador", ...)`, then `add_player_building(e, "farm:water", operating_budget=150)`.
  2. The gate says ok ("obra 150 + presupuesto 150"); the player pays 300.
  3. Over 40 turns the player gains **18.5**. With that house's draw put back to `AGENT_PROFIT_HIGH_FRAC` (0.25) in memory, the same run gains **209.5**.
- **Why it matters.** The rule was written for a convent's or a notable's house (the config comment). It now reaches the player's catalogue entry added for F11, with no test of a player's cistern over a run.
- **Direction.** Leave player-owned houses out of the draw, or rule it (Asks), and test it.

**F16 (AMBER, run; new, from the F4 fix). With the needs on, the recorded needs still cut water by the turn's events.**
- **What happens.** The F4 fix restores the quantity bought. `town.needs_asked`, which is the turn log's `town.needs`, and `town.needs_parts` keep the needs' own figure.
- **The figures.** On Holy Week turns 2, 6 and 10, the logged water need sums to 11.8, 12.0 and 12.3 units, while the market asked 39.3, 39.9 and 41.2.
- **Two constants for one rule:**
  - `config.NEEDS["water"]["elasticity"]` (−0.05) beside `DEMAND_ELASTICITY_WATER`;
  - `NEEDS_FLOOR["water"]` (0.60) beside `WATER_DEMAND_FLOOR`.

  After the fix, the first of each pair moves only the record. `test_needs.py:145` writes 0.60 by hand.
- **Today.** The switch is off on `main` (E40), so no run is hurt.
- **Direction.** Let the record carry the figure that is bought, and read one constant for each.

**F17 (AMBER, read and run; new and residual). False or stale statements.**
- **The budget.** `PLAN_FLEET_WATER_ABASTO_CENSOS.md:49` says the budget "rose from 9,000 to 9,200: before water, the worst case was already 8,995". The code says 9,350, and the test measures 9,209 without water (journal line on F5).
- **Sales tax.** `ECONOMY_JOURNAL.md:585` ("Nobody pays sales tax on water") and plan line 46 ("The cisterns pay no sales tax either") hold for the two roster houses only.
  - Casa Aguirre founded an aljibe at turn 3 (seed 1700); its `agent_type` is `resident`.
  - In 30 turns it paid 20.25 of tax on 416 of water.
- **The player's catalogue.** Plan line 40 says the player's catalogue reaches `farm:water`. The Construir page lists five chains only (`play_server.py:1162-1167` and `:4327`), so a player reaches it through the API alone.
- **F6, left over.** Two places still say the cisterns fill only in seasons 3-4:
  - `resources.py:825` ("keeps what the rains of seasons 3-4 put in it");
  - `tests/test_agua.py:3`.
- **The scorecard's commit.** `scriptoutputs/eval_econ_water-aljibes.md` is headed "commit `9fea20f`", which is `main` without water, over the water-on figures. The tool stamps the HEAD of the moment, and the work was not yet committed.
- **Direction.** Correct the lines. For the scorecard, name the branch, or regenerate it at 8d553df.

## Acknowledged
- K3: saves are pickles tied to their code version. F2 is about the branch's own claim, not the format.
- K4: module state shared by a process's worlds. Two water worlds alternated in one process matched their separate runs.
- K5: the golden run covers `cartagena_1600` only. Covered here by the five-world comparison with water off.
- K10: `engine.run_turn` stays within the cap of 1,016 lines in `test_guardrails.py:85`.

## Checked and sound
- **The switch.** Off, the turn log is identical to `main` in 5 worlds across 4 scenarios, and the golden figures equal `main`'s file.
- **Money.** 0.0 unexplained in every run, with water on and off.
- **Determinism and saves, water on.** The log is the same under any `PYTHONHASHSEED`. A save and load mid-run continues identically.
- **The fix tests.** Each test added for a round-1 finding fails when its defect is put back (table above).
- **The builder's figures.** All of them reproduce: the probes (1586 and 1600), both scorecards (failures 4.33 against 3.33; 4.75 against 3.75), and the golden chest (1,452 → 1,062; 1,549 → 960).
- **The player's catalogue.** `building_prices()["farm:water"]` gives a work of 150, the same as `farm:grain`. With water on, the gate passes and `add_player_building` builds an `Aljibe` (land 5) that fills and sells; the player's cistern pays no tax. With water off, both gates refuse.
- **The demand order in the needs path.** Water stays first, at its headcount and floor. Water gets no wealth boost (`STRATA_GOODS` does not list it).
- **The market rows added every turn.** They are `setdefault` lines and add nothing once present.

## Not checked
- Agent runs with a model: nothing that costs money was run.
- The play server's pages were read, not served. Port 5000 and the containers were left alone.
- Whether the abasto's later award with water on comes from the cause the test comment gives: CANNOT TELL.

## Asks
- **The player's cistern.** Should it hand 85% of its profit to the high households, as a convent's does (F15)? Options:
  - no: player houses keep the usual 25% and pay the rest to the player;
  - yes, as built.
- **Two cisterns in one house** (F14). Options:
  - refuse a second at the gate;
  - allow it, with one stock per house against the sum of the sizes.

## Next
- Next: Bruno - `turn_log["agua"]["held"]` against the sum of the cistern houses' water, in a world where one house founded a second cistern (F14).
- Next: Sofia - a save written by `main` and loaded with `force=True` by `tools/agent_cases.py`: which older worlds would crash, and which would run thirsty (F2).

## State I left
- **Scratch.** My subfolder in the scratch folder the caller named is deleted: an export of `origin/main`, two saves, scripts and outputs. The builder's files in that folder were seen and left.
- **A slip.** One command wrote six small result files (`def_*.txt`) into the worktree root by a relative path. I moved them out at once; `git status` is clean again.
- **Logs.** Test runs appended to `logs/` in the worktree.
- **Git.** I used `git archive` (`origin/main`) into scratch only.
- **Files.** No branch, index or code file was touched. The one file I wrote is this note.

## About my brief
- The caller named a scratch folder outside the repository, a sibling under `<Projects>`, instead of `_crew_scratch/tomas/`. I followed the caller.
- The suite ran in 4 min 35 s in one process with the slow tests included. The guide's 14 to 23 minutes is long on this machine.
