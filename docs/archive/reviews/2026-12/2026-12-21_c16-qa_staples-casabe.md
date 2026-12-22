# c16-qa — E80 step S3, casabe (branch `staples-casabe`) — 2026-12-21
**Status:** AMBER — the money balances and the runs repeat exactly in every world tried, and the gate passes; but the journal's and §9's per-house figures come from the 1600 start while they say the 1586 start, the council's "poor's table" still leaves out maize while it includes wheat, and two of the claims have no test that fails when they break.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (21:12 to 21:30).
**Looked at:** commit 2270c72 on `staples-casabe` (code 26a8107, documents 2270c72) against `main` dde4840; working tree clean before this note.

## Bottom line
Nothing corrupts a run: unexplained money is 0.0 on every turn of 14 worlds (the frontier, the default roster, `ciudad`, the 1586 and 1600 starts, the 1650 and 1780 eras, saves and loads in the middle). Casabe pays no alcabala and trades inside its bounds. Before merging, fix three things. First, the "What casabe does" block in the journal and the "Measured" line in §9 come from the 1600 start, though both say the 1586 start (finding 1). Second, `_abasto`'s "poor's table" (finding 2): Daniel should say whether it should be the needs' poor mix. Third, the stale bread sentence in `POLITICS_DESIGN.md` (finding 3). None of the five older test changes hides a regression.

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; probes in `logs/tomas/` with `golden.clean_room`; `main` exported with `git archive dde4840` into that folder to run old beside new.
- **Gate.** `tools/test_fast.py --all` (Docker, 6 processes): 1197 passed, 4 skipped, 1 failed, the known `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash` (a worktree path), 230 s.
  - `tools/build_ontology.py --check`: up to date.
  - `tools/golden.py`: unchanged.
  - `ruff`: not installed for that interpreter, not run (no pull request yet, so no GitHub check to read).
- **Reverse order.** Every test file in reverse order, one process (`test_fast.py --all --workers 1`): the same result: 1197 passed, 4 skipped, the one known failure (`test_run_log.py::test_the_git_state…`), 354 s; no result depends on order.
- **Changed and new test files, each alone:** `test_casabe.py` 7 passed; `test_sim.py` 35; `test_live_run_1208.py` 7; `test_politics.py` 13; `test_ashes_view.py` 16 passed, 3 skipped. `test_casabe`, `test_staples_by_sea` and `test_cabildo` together: 48 passed.
- **Money, casabe's price, tax and sellers, and a hash of every turn log.** Every turn of:
  - `cartagena_1600`: 1586 start, seeds 1700 and 42, 200 turns; 1600 start, seed 1700, 200 turns;
  - `default`, 1600 start: seeds 1700 and 99, 150 turns;
  - `frontier`: 1600 and 1586 starts, seed 1700, 100 turns;
  - `ciudad`, seed 7, 100 turns;
  - the 1650 and 1780 eras (`cartagena_1600` with the era set), seed 1700, 100 turns.
- **Save and load.** `worldstate.save` and `load` at turn 30 of 60, on `cartagena_1600` (1586 start), `default` and `frontier`: each turn-log hash is the same as the run without the save.
- **Determinism.** The same seed under `PYTHONHASHSEED` 0 and 4242 gives the same hash. So do two engines alive in one process, with their turns interleaved (seeds 1700 and 42).
- **Main beside the branch.**
  - the election in `test_cabildo`'s world;
  - the old seed (123) and the new seed (7) of the long-run debt test;
  - `frontier`, six seeds × 150 turns;
  - council caps over 200 turns, seeds 1700 and 42, 1586 start.
- **Defects put back in memory** (pytest plugins with `-p`, over `test_casabe`, `test_staples_by_sea` and `test_cabildo`):
  - brake back on bread: 3 failed;
  - old `_abasto` (the old row only): 2 failed;
  - casabe out of the tasa: 4 failed;
  - casabe and cassava out of `PRODUCT_ALCABALA`: 0 failed;
  - out of `LOCAL_ONLY_GOODS`: 0 failed;
  - towns' casabe priced from maize's market: 0 failed.
- **The author's `logs/_cb2.py`,** run as written and with `START_1586_THIRDS=True`. The new houses' lowest gold over 200 turns, six seeds, 1586 start.

## Findings
1. **AMBER (run). The "What casabe does" figures are the 1600 start's, but both documents say the 1586 start.**
   - **Where.** `docs/core/ECONOMY_JOURNAL.md:1509` ("seed 1700, 1586 start, turns 51-200, `logs/_cb2.py`") and `docs/core/STAPLES_DESIGN.md:119` (the same words).
   - **Cause.** `logs/_cb2.py` never sets `START_1586_THIRDS`, which is False by default (`config.py:1335`). Run as written, it prints exactly the journal's figures: farm 7,826, maker 8,394, 60.4 yuca, 63.9 and 13.8 casabe a turn.
   - **At the 1586 start** (`python logs/_cb2.py 1700 "START_1586_THIRDS=True"`):
     - the maker buys 75 yuca a turn and ends with 4,116 pesos, not 8,400;
     - the farm ends with 9,139;
     - the households buy 73 casabe a turn from the houses and 12.6 from the towns;
     - the maker is down to 50 pesos at turn 47;
     - on seed 99 the farm falls to 17 pesos (turn 52) and the maker to 59 (turn 55).
   - **What still holds.** "Both houses gain money" holds by the end, and no new house fails in the 24 seeds. But at the 1586 start the two run within a few pesos of failing in the first 50 turns, and the documents do not say so.
   - **Direction.** Relabel the block as the 1600 start, or rerun it at the 1586 start, and add the low point.
2. **AMBER (run). The council's "poor's table" leaves out maize and still includes wheat.**
   - **Where.** `c1600/orders/agent_actions.py:3557`. The line reads `STRATA_BASE_DEMAND["poor"]` (grain, bread, flour, fish…) plus the brake's goods.
   - **What I saw.** On a dear plaza, a councillor with no stake agrees to a cap at the base price on bread, flour and grain, though the poor's share of them is 0.0. He does not agree to one on maize, which is 0.54 of the poor's food (`logs/tomas/p8.py`: maize False; casabe, bread, flour, grain True).
   - **In a run** (seed 42, 1586 start). The bakery moved a flour cap at 8.47 on turn 11, and all eight councillors voted aye; it held for 8 turns. That is the risk `STAPLES_DESIGN.md` §8 leaves open (a cap on Sevilla's wheat), reached through the "poor's" rule.
   - **What it breaks.** §9's own sentence, "a councillor with no stake agrees to a cap on a good of the poor's table". The S3 comment on that line knows the row "does not name" maize, and mends casabe alone.
   - **Before S3.** The maize and wheat part was already there after S1 and S2, but S3 rewrote this line.
   - **Direction.** Take the poor's table from `NEEDS_MIX["poor"]` (shares above 0), or ask Daniel (Asks).
3. **AMBER (read). `docs/core/POLITICS_DESIGN.md:213` still says the brake is on bread.** It says the council moves its own cap "on bread alone (`CABILDO_ABASTO_GOODS`)", and that the poor's table is `STRATA_BASE_DEMAND["poor"]`. Both are false since this change. Direction: one line pointing to `STAPLES_DESIGN.md` §9.
4. **AMBER (run). The election test's new comment gives a false reason.**
   - **Where.** `tests/core/test_cabildo.py:49-50` says "the rule houses seated the two encomenderos richer by their casabe".
   - **What I saw.** At the vote, Rancho del Norte has less gold on the branch than on `main` (2,405 against 2,688). The cause is a marriage at turn 4, which the branch's draws give and `main`'s do not: a son of Cañaveral de Ríos marries a daughter of Rancho del Norte (+20 Honra each). The voters with no leaning then give their votes by Honra: Rancho del Norte 18 and Cañaveral de Ríos 14, against Casa Aguirre's 7. On `main`, Casa Aguirre's 7 led, and only 18 votes were cast in all.
   - **Verdict.** The new assertion (the two most voted are the alcaldes) is sound and hides no regression; only the reason is wrong.
   - **Repro.** `logs/tomas/p_elect.py` on both trees.
   - **Direction.** Correct the comment.
5. **AMBER (run). Two claims of §9 have no test that fails when they break.**
   - Take cassava and casabe out of `PRODUCT_ALCABALA`, or out of `resources.LOCAL_ONLY_GOODS` and `world.LOCAL_ONLY_GOODS`: all 48 tests of the three casabe files still pass.
   - `test_the_towns_bring_their_own_maize_and_casabe_each_priced_on_its_own` (`tests/core/test_casabe.py:53`) runs on a new world, where maize and casabe both stand at their base. So pricing the towns' casabe from maize's market (× 6) also passes.
   - **Direction.** In the 20-turn fixture, assert `tax == 0` on the casabe and cassava trades. Assert no port quotes casabe. Move casabe's price off its base before the ask test.
6. **AMBER (run). The frontier world asks for casabe that nobody sells, and it was not measured.**
   - `frontier` has neither new house nor any Indian town. The poor's mix still asks for about 0.4 casabe a turn, and none is sold.
   - Over six seeds × 150 turns (1700, 42, 7, 11, 99, 123):
     - failures went from 3.0 to 4.5 a seed (18 to 27);
     - contentment from turn 20 went from 0.556 to 0.551;
     - the poor's basic food stayed level (0.792 to 0.797).
   - It may be the seeds' path, but no figure in the journal covers this world.
   - **Repro.** `logs/tomas/p2.py <tree> frontier 1600 <seed> 150`.
   - **Direction.** Measure it, or say in §9 that the frontier has no casabe.
7. **AMBER (run and read). Figures in §9 and in code comments that the code or a run contradicts.** Each is small; they are listed together so the fix is one pass.
   - **a. "About half the poor's casabe".** `STAPLES_DESIGN.md:116` and `config.py:260` say "the towns bring about half the poor's casabe and the maker the rest". Measured (1586 start, seed 1700, 200 turns), the towns' own casabe is 17% of the casabe the households buy (2,548 of 15,312), and 33% with the tribute.
   - **b. "Maize carries two thirds".** `config.py:257` says this of the tasa, but the tasa falls from 0.20 to 0.15, a quarter. §9's "maize falls by a third" holds only for the tasa and surplus together (1.00 to 0.70).
   - **c. "Two to one".** §9:115 says the high's maize is split "two to one" with casabe; 0.03 to 0.02 is three to two.
   - **d. "16 chains".** `config.py:1866` says the 59-entry roster has "16 chains"; it has 17.
   - **e. "Buys yuca here".** `resources.py:471` says "the casabe-maker buys yuca here" (`TOWN_SUPPLIES`). The town never holds cassava (there is no regen): in the seed-1700 run, all 12,726 yuca came from the farm.
8. **AMBER (read). The encomenderos count as having no stake in casabe.**
   - **Where.** `agent_actions._makes` (`agent_actions.py:2168`) reads buildings only.
   - **What it does.** Hacienda San Marcos, Cañaveral de Ríos and Rancho del Norte sell their tribute casabe every turn, yet count as having no stake. So they may move the casabe brake and vote for it; on seed 1700 two of them are the alcaldes.
   - **Effect.** Small today: the brake never fired in my runs, because casabe peaked at 1.0 to 1.1 times its base.
   - **Direction.** Count `tribute_stock` as a stake, or write down that it is not one.
9. **Low (run). The casabe-maker prices like a mill selling to a works.**
   - **Where.** `c1600/buildings/mill.py:380-412`: cost-plus pricing, with no retail logic.
   - **What I saw.** On the default roster, seed 1700, turn 114, it asked 32.12 for one casabe. The households paid the ceiling, 15.0, while the quote was 6.36. In the same run on `main`, no good sold to the households at its ceiling while it was quoted under 0.6 of it.
   - **Size.** One unit, once.
   - **Repro.** `logs/tomas/p4.py 1700 1600 default 150`.
10. **Low (read). `tools/econ_scorecard.py:32` adds `casabe` to `STAPLES` to no effect.** The basket line reads `Town._STRATA_GOODS` (`town.py:911`), whose poor row is still grain, bread and flour. Neither maize nor casabe ever appears in "Staples' baskets got".

## Acknowledged
- K4: the cast and the order table are module state. Every probe ran in `clean_room`.
- K3 and K11: saves are pickles of the whole log. The save and load tried here is same-version only.
- K10: `engine.run_turn` did not grow; this change touches it only through `_DEFAULT_ROSTER` and two comments.

## Checked and sound
- **Money.** Unexplained money is 0.0 on every turn of the 14 runs. The towns' takings go through `ledger.outside(CAMPO)` and `ledger.household`.
- **Casabe trades.**
  - Alcabala 0.00 on every casabe and cassava trade, from all sellers: the maker, three holders, the towns ("PUEBLOS") and the Crown's reserve ("ENDOWMENT").
  - Prices within the market's bounds of 1.8 to 15.0, the same bounds the gates use (`_price_bounds`).
  - The households are the only buyers of casabe; the maker is the only buyer of cassava.
- **Determinism.** Same seed, same full log: across a save and load at turn 30, under two hash seeds, and with two engines interleaved.
- **The other four test changes.**
  - `test_sim`, 68 agents: 59 roster houses, 2 bodegas, 5 merchants and 2 cisterns.
  - `test_ashes_view`, 62 burned buildings: two more buildings.
  - `test_live_run_1208`: setting `bod.material` is what `obras.material_of` reads.
  - `test_politics`: on the branch, seed 123 has no failure in 80 turns; seed 7 has La Casa Flamenca fail with its loans written off. On `main`, seed 123 had two failures, settled the same way.
- **Every scorecard figure in the journal**, against `scriptoutputs/eval_econ_staples-{by-sea,casabe}{,-default}.md`: all 40 cells of the six-seed table match.
  - The 24-seed run, against `logs/sc_s3c.txt`: 0.757, 0.667, 22,707, 0.71 (17) and 0.905 match. Its six first seeds equal the committed scorecard's.
  - The lists of who fails (Flamenca 10, Armador 3, Sevillana 3, Dulcería 1; Moneda on six default seeds, Botica on five against three) re-count exactly.
  - `main`'s 24-seed figures are the ones QA confirmed in round 2 of S2, and `c1600/` is the same at f473b15 and dde4840.
- **The golden file.** Updated, with an S3 reason line.
- **The roster.** `DEFAULT_COMPANIES` is 59 and `len(_DEFAULT_ROSTER)` is 59.
- **The ontology** is regenerated, not hand-edited (the check passes).
- **The Fiel Ejecutor** follows any cap generically (`fiel.caps`) and names casabe through `GOOD_ES`.
- **The Crown's casabe room.** It has no maize regen in it (`encomienda.py:88`), and it is tested.
- **The bread brake's move does what was ruled.** Over 200 turns from the 1586 start (seeds 1700 and 42), `main` carried 4 to 5 bread caps. The branch carried none on bread or casabe; casabe peaked at 1.1 times its base, bread at 2.5 times.

## Not checked
- `ruff`: not installed for this interpreter.
- GitHub's check: there is no pull request yet.
- The player's archetypes, the brain's lines and the 1586 stores. These are open for S4 by §9's own list. I did read one leftover: the brain's world primer still says "Bread, fish and meat are what the poor buy first" (`c1600/brain/cerebro_cartagena.py:704`), and its chain list has no maize or casabe. The player's building catalogue (`c1600/houses/player.py:99`) has no yuca farm or casabería.
- Saves written by `main` loaded into the branch: refused by design (K3).

## Asks
- The council's "poor's table" (`_abasto`): should it be the needs' poor mix, so maize is in and wheat is out? Or the old row plus the brake goods, as built? Or something else?

## Next
- Next: Bruno - the journal's "What casabe does" figures against a run at the 1586 start (finding 1).
- Next: Danilo - "the poor's table": `STRATA_BASE_DEMAND["poor"]` in the code, `NEEDS_MIX["poor"]` in the design (findings 2 and 3).

## State I left
- This note is the one file written to the repository; it is not committed.
- My scratch folder, `logs/tomas/`, is deleted: probes, plugins, the `main` export and the gate outputs. The caller named `logs/` for scratch, not `_crew_scratch/`.
- `logs/pt/` (pytest's base temp) is left; others use it too.
- Files of others seen and left: `logs/_c*.py`, `_cb2.py`, `_gh.py`, `_p1.py`, `_pc.py`, `_wait.py`, `_wh.py`, `sc_s3a.txt`, `sc_s3b.txt`, `sc_s3c.txt`, `sc_w1.txt`, `sc_w2.txt`, `_test_runs/`, `decisions.jsonl`, `__pycache__/`.
- I ran `_cb2.py` but did not change it.

## About my brief
- The guide still says scratch goes in `_crew_scratch/<name>/`. On this machine the caller set `logs/`, and I followed the caller.
- The guide's "the quick suite took 14 to 23 minutes" and "`scenario="default"` is the roster of 56 houses; the golden run uses `cartagena_1600`, with 39" are out of date. Today the roster has 59, `cartagena_1600` builds 50 agents, and the Docker gate with the slow tests took under 4 minutes.
