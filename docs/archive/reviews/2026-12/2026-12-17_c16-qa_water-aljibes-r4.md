# c16-qa — branch `water-aljibes` (plan step 2, water), round 4 after ruling E51 — 2026-12-17
**Status:** AMBER — no RED. E51 holds on every path I tried: stone, untaxed, no bodega, the 1586 sparing, `main`'s saves with water off. Three gaps remain: no test fails when the rule's founding prices an *aljibe* in timber; a world that has run with water off never gets its cisterns; and two statements, one in the journal and one in the PR body, are false.
**Round 4, so the approach is still in question** (guide, C15). Option (c) has now been built and it works: each finding below is small and local. The ask is under "Asks".
**Level:** 3 (asked: re-check; the change touches `c1600/systems/`, `c1600/sim/engine.py`, `c1600/orders/agent_actions.py`, `c1600/buildings/aljibe.py`). **Round:** 4 on this topic. **Took:** about 40 min (15:54 to 16:32), with runs in parallel.
**Looked at:** commit 34ef7f5 on `water-aljibes`, the same commit as `origin/water-aljibes`. Base `origin/main` is 9fea20f. The working tree was clean. This round covers 9ab1830 (the work) and 34ef7f5 (the scorecard rewritten).

## Bottom line
- **What holds.**
  - Every cistern is stone, and so is every work on one, whatever path opens it.
  - Water pays no tax.
  - The 1586 start leaves every other building as it is with water off, on 105 worlds.
  - With water off, `main`'s saves and new worlds give turn logs identical to `main`.
  - Every figure in the documents reproduces to the digit.
  - R1 to R6 are fixed.
- **Before merging, fix or accept:**
  - **S1:** add a test for the rule's founding of an *aljibe*. The journal says every reverted call site fails a test; this one does not.
  - **S2:** a world that has run with water off stays without cisterns when water is switched on.
  - **S3, S4:** two statements, in the journal and the PR body.

## What I ran
The interpreter was the one the caller named, with `PYTHONUTF8=1`. Scenario `cartagena_1600` unless named.
- **The gate.**
  - The whole suite, in reverse file order, one process, slow tests included: **762 passed, 1 skipped** (27 min 40 s; the machine was running my other jobs at the same time).
  - `test_agua.py`, `test_obras.py` and `test_ashes_view.py` alone, in both orders: 126 passed each time.
  - `tools/build_ontology.py --check`: up to date.
  - `tools/golden.py`: unchanged.
  - `ruff check .`: all passed.
  - GitHub's check on 34ef7f5 (public API): `pytest` success.
- **Water off against `main`.** I exported `origin/main` with `git archive` into my scratch folder.
  - **New worlds.** Six worlds hashed over their whole turn logs:
    - `cartagena_1600` 42, 1586 start, 80 turns;
    - `cartagena_1600` 11, 50 turns;
    - `default` 99, 50 turns;
    - `ciudad` 5, 50 turns;
    - `frontier` 42, 50 turns;
    - `default` 3, 1586 start, 50 turns.

    `main` ran under `PYTHONHASHSEED=4242` and the branch under 0. All six are identical, with 0.0 unexplained.
  - **Saves written by `main`'s code:** `cartagena_1600` 42 (1586 start, turn 10), `default` 7 and `ciudad` 5 (turn 6).
    - Each ran 15 turns on `main`, on the branch with water off, and on the branch with water on.
    - With water off, the hashes are identical to `main`'s.
    - With water on there were two cisterns and a water price. Unexplained money was 0.0 everywhere.
  - **The builder's own scripts** on the builder's two `main` saves: `load_save.py` and `load_save_off.py` both ran 8 turns, unexplained 0.0.
- **Water on.**
  - `cartagena_1600` 5 (1586 start, 50 turns) under `PYTHONHASHSEED` 1 and 777: identical.
  - A save at turn 20, then a load: the last 30 turns are identical to a continuous run. Also `default` 9, with a save at turn 15.
- **Claim 2 (the 1586 start with water off):** I built each world with water on and with water off, and compared every building that is not a cistern: owner, kind, chain, condition, material, workers, land. I also compared the town's housing.
  - Worlds: `cartagena_1600` seeds 1-60, `default` 1-15, `ciudad` 1-15 and `frontier` 1-15, all with the 1586 start.
  - Result: **0 mismatches.** Every cistern was sound and stone. `frontier` has no cisterns, by design (`engine.py:613`).
- **Stone, every turn:** seeds 1-12, 1586 start, 120 turns, with `RULE_FOUND_ON=True`.
  - Every cistern, and every open work on one, was stone at every turn.
  - No cistern was razed.
  - Seven *aljibes* were founded by the rule, each "en piedra: 300 pesos".
  - At most 4 cisterns stood at once. Unexplained money was 0.0.
- **Quote against charge.**
  - REBUILD of a razed cistern, named thatch, timber or stone. Every time the offer reads `stone ~294/4t`, the order says "en piedra: unos 294", and the work costs 294.
  - The player's `farm:water`: the gate quotes "obra 300 + presupuesto 100", and the engine takes 400 and opens a stone work.
- **The builder's figures, rerun at 34ef7f5.**
  - `tools/econ_scorecard.py`: six seeds on and off, and twelve seeds (1-14 without 7 and 11) on and off.
  - `tools/water_probe.py`: the 1586 start (200 turns) and the 1600 start (100 turns).
- **Tests of the tests.** A `-p` plug-in ran each module from source with one line reverted, before anything imported it. Each run covered `test_agua`, `test_obras`, `test_ashes_view` and `test_player_gates`:

  | Line put back | Result |
  |---|---|
  | `_found`: the named material (`agent_actions.py:3874`) | the briefing-against-charge test fails |
  | `_found_open`: timber (`:3927`) | the same test fails |
  | **`rule_house_founds`: timber (`:3975`)** | **nothing fails**. Also nothing in `test_licences`, `test_worldstate`, `test_calidad` or `test_contracts`. See S1 |
  | `_works`: the material set to stone (`:4054`) | the razed-cistern test fails |
  | `_works`: the sound-cistern candidates (`:4034`) | the sound-stone test fails |
  | `_works_open`: every material (`:4112`) | the razed-cistern test fails |
  | `_execute_terms`: taxed (`:2209`) | the private-sale test fails |
  | the market: taxed (`market.py:1093`) | `test_water_is_untaxed_whoever_sells_it` fails |
  | `add_player_building` (`engine.py:859`) | the player's-cistern test fails |
  | `_bodega_thresholds` (`engine.py:2949`) | the run-off test fails |
  | `obras.spared_1586` without the cistern (`obras.py:439`) | 3 tests fail, including `test_ashes_view` |
  | `building_prices` (`player.py:137`) | `test_every_cistern_is_stone_however_it_is_built` fails |
  | `adopt` returns while water is off (`agua.py:239`) | the R4 test fails |
  | `WorksBook.open`'s correction (`obras.py:261`) | nothing fails. It is a backstop: every caller already passes stone |
  | `rule_houses`' `allowed` (`obras.py:569`) | nothing fails, as the builder says; behaviour is unchanged |

## Earlier findings
| # | Now | Evidence |
|---|---|---|
| R1 | **Fixed** (run) | An order naming thatch or timber is turned to stone. The offer lists stone only, and a sound stone cistern refuses thatch. The rule's rebuild opens a stone work (test). No cistern is razed at the 1586 start any more |
| R2 | **Fixed** for the briefing (run). The rule's founding is built, but no test holds it: S1 | The offer and the charge are the same (test, and the mutant above). The rule founds in stone, at 300 |
| R3 | **Fixed** (run) | The private sale pays no tax and the treasury is unchanged (test, and the mutant above) |
| R4 | **Fixed** (run), with a new residual: S2 | Three `main` saves with water off give turn logs identical to `main` |
| R5 | **Fixed** (run) | The test fails with `engine.py:859` put back |
| R6 | **Fixed by ruling E51** (run, read) | 0 cisterns razed at the start. The journal now marks the old causal reading "Not shown" |
| F2, F14-F17 | Still fixed (run) | Their tests pass. F2's mutant (`adopt` with water off) fails its test |

## Findings

**S1 (AMBER, run). No test holds the rule's founding of an *aljibe* to stone, and the journal says one does.**
- **Where.**
  - `rule_house_founds` (`agent_actions.py:3975`) picks the founder by `_agua.material(good)`.
  - `ECONOMY_JOURNAL.md:685` says: "Each defect put back fails a test, with one exception: with the rule's own rebuild left choosing timber…"
- **What I saw.** With `:3975` put back to `config.BUILD_NEW_MATERIAL`, every test in seven files passes: 153 in four, and 115 in three others, including `test_licences`, which holds the rule's founding.
- **What the defect would do** (run, `rulefound.py` in my scratch; seed 1700, turn 3, `RULE_FOUND_ON`, water held at 2.0, one house with 517 in cash):
  - As built: the rule founds nothing, because the stone cistern costs 594.
  - With the line put back: it founds a stone *aljibe*. The house pays the 300 licence, keeps 217, and the 294 of work is still to pay.
- **What it breaks.** The journal's statement. And claim 3, quote against charge, has no guard on this path.
- **Direction.** Add a test where the rule meets a house that can pay for timber but not for stone. Correct line 685.

**S2 (AMBER, run). A world that has run with water off never gets its cisterns when water is switched on.**
- **Where.** `agua.adopt` (`agua.py:239`) takes the market's water row to mean "this world already has water", and stops there.
  - Since R4's fix, the row is added whatever the switch says.
  - A world built on the branch with water off has had the row from the start, so it was already caught before this round.
- **Reproduce** (`offon.py` in my scratch).
  1. Build `cartagena_1600` 1700 with `WATER_ON=False`, or load a `main` save with water off.
  2. Run 2 turns and `worldstate.save`.
  3. Set `WATER_ON=True`, load, and run 6 turns.
- **What happens.**
  - Both worlds end with `agua.on` True, **0 cisterns**, and about 20 water sold a turn, all of it by the carriers at twice the usual price.
  - No error is raised.
  - The same `main` save loaded straight with water on gets its 2 cisterns.
- **What it breaks.** The plan's line 45: "A world saved before water gets, on its first turn with water on, … the two cistern houses." Whether a world gets its cisterns depends on whether it ever ran with water off.
- **Direction.** Decide adoption from the cisterns and the era's goods, not from the market row. Add a test that goes off, save, on.

**S3 (AMBER, run and read). "What is left is water's own effect" is not shown.**
- **Where.** `eval_water_probes.md:44` ("so what is left is water's own effect") and `ECONOMY_JOURNAL.md:699` ("that half house is water's own cost").
- **Why not.**
  - With water on, the world still draws from the engine's own generator: the cistern houses' cash and size at the start (`agua.py:225`), and the year's rain (`agua.py:144`).
  - So every later draw differs from the run with water off. Only the 1586 start's draws, which have a generator of their own, match.
- **The 18 seeds, paired by seed** (re-counted from the scorecards):
  - water on minus water off, a mean of +0.50 houses failed, standard error 0.41;
  - 8 seeds worse with water, 5 better, 5 the same.

  That is the same size of luck the journal itself credits for E50's 3.42.
- **Direction.** Say that the half house is inside the spread of the seeds. Or measure it on more seeds before calling it water's cost.

**S4 (AMBER, run). The PR body on GitHub is out of date.**
- **What it says.** Pull request 100's body, read through the public API at 34ef7f5:
  - houses failed 4.33, contentment 0.688, middle class 0.547;
  - water 1.21 / 0.93 / 4.3% / 1.9%;
  - review: rounds 1 and 2 only.
- **What the branch says.** 4.00, 0.699, 0.590, and 1.17 / 0.86 / 2.8% / 1.4%. Rounds 3 and 4 and rulings E50 and E51 are missing.
- **Direction.** Rewrite the body from the journal's E51 entry before merging.

**S5 (AMBER, run; mostly older than this branch). The player's BUILD gate passes building types the engine does not have.**
- **Where.** `player_gates.building` (`player_gates.py:294`) reads the price from `building_prices()`, and uses 0 for a key the catalogue lacks.
- **What I saw.**
  - `primary:water`, `processor:water` and `finisher:water` pass with "obra 0". The water chain names water at all three stages.
  - Then `add_player_building` refuses with "Unknown building type".
  - `primary:grain` does the same, so the gap is the gate's alias, not water's.
- **The harm.** No money moves. But the gate's verdict is recorded as "ok".
- **Direction.** Refuse at the gate a key that is not in `BUILDING_CATALOGUE`.

## Acknowledged
- K3: saves are pickles tied to their code version. S2 is about which worlds the branch adopts, not the format.
- K4: module state shared by the worlds of a process. E51 adds none: the new `agua` functions are pure.
- K5: the golden run covers `cartagena_1600` only. Covered here by the six-world comparison with water off.
- K10: `engine.run_turn` stays within its cap. The engine's diff changes two lines.

## Checked and sound
- **One rule.**
  - Every site that builds, prices, rebuilds, taxes or stores a cistern's water calls `agua.py`.
  - The remaining direct checks on `"water"` outside `agua.py` are the switch (`houses/base.py:62`), labels and config.
  - Every work goes through `WorksBook.open`, and that corrects a cistern to stone; its other callers are the muralla's public works and the Crown's workshop respawn.
- **Other paths I looked for** (read):
  - Merchants buy only `TRADEABLE_GOODS`, and the raw-goods stages only `TOWN_SUPPLIES`. Water is in neither, so a player's water buy order never fills.
  - `ABASTO_GOODS` has no water.
  - The muralla's remate is public works only.
  - Reports (`_pay_report`) carry no goods.
  - Neither the prologue nor the ransom sets a material.
- **The changed tests.**
  - `test_ashes_view` again expects 60, the number on `main`.
  - `test_obras` now lets a cistern into the spared list, and requires it to keep its material.
  - The seven new tests each fail with their defect put back (table above).
  - The R4 test builds a `main`-like world by deleting the row. That is honest, but it does not cover S2.
- **Every figure.** These reproduce at 34ef7f5:
  - **The six-seed scorecard:** identical to `eval_econ_water-aljibes.md` but for the commit named in its header (34ef7f5 against 9ab1830, whose code it measured).
  - **The six seeds with water off:** 0.17, 3.33, 0.684, 0.699 / 0.556 / 0.724, 0.387, 0.457.
  - **The twelve seeds, on against off:**

    | | On | Off |
    |---|---|---|
    | Houses failed at turn 100 | 0.42 | 0.50 |
    | Houses failed at the end | 4.17 | 3.75 |
    | Contentment | 0.689 | 0.685 |
    | Poor / middle / high | 0.708 / 0.549 / 0.728 | 0.708 / 0.553 / 0.706 |
    | Spending ÷ asked | 0.373 | 0.384 |
    | Hands ÷ room | 0.465 | 0.469 |
    | Houses' share of the money | 0.796 | 0.807 |

  - **Both probe tables,** row for row: 1.17 / 0.86 / 2.8% / 1.4% at 1586. The 1600 table is unchanged from 10a4111.
  - **The journal's thatch and E50 columns** match the scorecards committed at f07df46 and 10a4111.
  - **The 18-seed means** are 4.11 and 3.61.
  - **E51's row** in `DECISIONS.md` matches the journal.

## Not checked
- Agent runs with a model: nothing that costs money was run.
- The play server's pages (the Construir page): not served. Port 5000 was left alone.
- A branch save made before E51 with a cistern work open in timber. By reading, it finishes in timber, because the work's material was set when it opened. Only the builder's own runs could hold one.

## Asks
- **Round 4: merge, or one more round?** The approach Daniel ruled, option (c), is built and holds. What is left:
  - a missing test (S1);
  - an edge of the old-save path, off and then on (S2);
  - two statements (S3, S4);
  - an older gate gap (S5).

  My options:
  - **(a)** Fix S1, S3 and S4 here, with no further QA round: they are a test and text. Merge, and take S2 and S5 as follow-ups.
  - **(b)** Fix all five and have one short re-check.
  - **(c)** Merge as it is, with S1 to S5 listed as open in the journal.
- **S2:** is a world built with water off meant to gain cisterns when the switch is later turned on? Or is the switch meant to be fixed for a world's whole life? If the second, the plan's line 45 should say so.

## Next
- Next: Bruno - houses failed with water on and off, paired by seed, on 30 or more seeds, before "half a house more" is written as water's cost (S3).
- Next: Danilo - the plan's line 45 ("a world saved before water") against `adopt`, which takes the market's row as the sign (S2).

## State I left
- **Scratch.** I worked in `tomas/` inside the scratch folder the caller named (`<Projects>\c16-water-scratch`), and deleted it at the end. It held an export of `origin/main`, nine saves, scripts and outputs. The builder's files in that folder were seen and left.
- **Logs.** Test runs appended to `logs/` in the worktree, which git ignores. My own scripts ran inside `clean_room`.
- **Git.** One `git fetch`, and one `git archive origin/main` into scratch.
- **The network.** Two GET requests to the public GitHub API: the pull request and its check runs.
- **Files.** No branch, index or code file was touched. The one file I wrote is this note.

## About my brief
- The caller named a scratch folder outside the repository instead of `_crew_scratch/tomas/`, as in round 3. I followed the caller.
- The full suite took 27 min here because I ran the mutants and the scorecards beside it. Alone it took under 5 min in round 3.
