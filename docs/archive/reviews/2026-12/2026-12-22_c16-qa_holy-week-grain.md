# c16-qa — Holy Week halts work, not eating (E81) and Sevilla's grain 25 -> 18 (E80), branch `staples-river` — 2026-12-22
**Status:** AMBER — the code does what both rulings say, money balances and every journal figure re-counts, but the journal names the wrong cause for the smaller town, two of its river figures mix two rules, Holy Week's text to the agents now overstates, and the new tests miss three defects that only the golden run catches.
**Level:** 3 (asked: 3; `c1600/sim`, `c1600/systems`, `tests/golden/`). **Round:** 1 on this topic. **Took:** about 35 min.
**Looked at:** commit 0922c27 on `staples-river` (17d5a1f, 0b12fd5, 0922c27 on 5fd4d7c); working tree clean apart from ignored files. The branch is behind `origin/main` by PR #92; a trial merge (`git merge-tree --write-tree`, which adds loose objects and moves no branch) is clean and the golden run passes on it.

## Bottom line
Both changes are built as ruled. With the old numbers set (`HOLY_WEEK_FOOD_MULT` 0.3 or None, grain 25), every turn log matches the base commit in seven worlds, so the new plumbing and the change to `needs.asked` are a pure move. The golden file is exactly the two changes. Holy Week turns now read basic food at 0.97 / 0.98 / 0.95 against about 0.90 on other turns. The town really is smaller (−789 ± 439 people on 24 seeds), but not because the Governor's dwellings wear. Holy Week food pays no alcabala, so his chest is lower, he spends fewer turns in investment mode, and the sanitation term that adds housing is off more often. More houses failing is seed noise. Fix the journal paragraph and Holy Week's text before merging; the test gaps can go in the same change.

## What I ran
All runs used the interpreter the caller named, with `PYTHONUTF8=1`. Rule-driven city, `clean_room`. "1586" means `cartagena_1600` at the 1586 start, 200 turns; "default" means the 56-house roster at the 1600 start, 150 turns.
- The gate: `tools/build_ontology.py --check` (up to date). `tools/test_fast.py --all` in Docker: 1,248 passed, 4 skipped, 1 failed (`test_run_log.py::test_the_git_state…`, the known one), 164 s. `tools/golden.py`: unchanged. `ruff` is not installed here (Not checked). `tests/core/test_holy_week_food.py` alone: 5 passed, 0.8 s.
- Reverse order, locally in one process: the 85 files of `tests/core`, `whole` and `agents`, slow tests included, 12 min. 5 failed: four for want of flask, and `test_bake_off.py::test_a_sheet_carries_no_folder_of_this_machine` because `--basetemp=logs/pt` puts `tmp_path` inside the repository (it passes in Docker). Nothing failed because of the order.
- Pure move: the base commit exported with `git archive`, and every turn log hashed against the branch with `HOLY_WEEK_FOOD_MULT=0.3` and grain 25 set. Seven worlds matched: default seeds 1700 and 42 (120 turns), `frontier` and `ciudad` 1700 (80), era 1650 seed 1700 (120), 1586 seeds 99 (120) and 7 (200). Golden figures on the branch: 0.3/25 and None/25 both match the old file with 0 figures moved. 1.0/18 matches the new file. 1.0/25 differs from it only in `log.sea_wheat`.
- Scorecards rebuilt in-process (`trace` of every turn): 1586, 24 seeds (1700, 42, 7, 11, 99, 123, 1–6, 8–10, 12–20), each under four rules: S4 (0.3/25), Holy Week (1.0/25), both (1.0/18) and grain alone (0.3/18). Default: six seeds under three rules, and 24 seeds before and after. That is 186 runs of about 9 s each.
- Save at turn 5 and at turn 6 (Holy Week), load in a process with another `PYTHONHASHSEED` and run to turn 30: the same log as a straight run. `PYTHONHASHSEED` 0 against 99 on 1586 seed 42, 120 turns: the same log. Two engines interleaved in one process: equal to each other and to one run alone.
- Tests tested: 11 defects put back in memory by a `-p` plugin (list under F4).

## Findings
**F1 (AMBER, run). The journal blames the wrong thing for the smaller town.** `docs/core/ECONOMY_JOURNAL.md:1633` says the housing falls because "the Governor's dwellings wear and are not all repaired (`governor.py`, E72)". Line 1635 lists "the Governor's housing falling behind" as open.
- **The Governor's built stock does not fall.** On seed 1700 it ends at 7,200 places with the new rule and 6,900 with the old. Over 24 seeds it is 6,338 against 6,350.
- **What falls is the town's own housing,** which wear takes first under both rules.
- **The difference is the slum term** (`engine.py:2650-2677`). When the town is full and sanitation is over 25, the town gains housing equal to 1% of its people a turn. Sanitation is over 25 on exactly the turns the Governor is in investment mode. On seed 1700, turns 101–200, he was in investment mode on 71 turns under the old rule and 33 under the new; his sanitation sits at 20 and the housing only wears.
- **On 24 seeds:**

| Measure | Change, old rule to new |
|---|---|
| Investment turns | −6.5 ± 2.8 |
| Final town | −789 ± 439 people |
| Alcabala over 200 turns | −3,488 ± 464 |

  Across 96 runs, the final town tracks the investment turns (r 0.93, 125 people a turn): 6.5 × 125 ≈ 810, which covers the gap. Per seed, the change in investment turns explains the change in the town (r 0.80).
- **Upstream, the alcabala falls.** Staples pay none (`config.py:50-56`), and in Holy Week the households' money now goes to food instead of taxed goods. On the first Holy Week, seed 1700, the poor spend 686 instead of 345 and the tax is 121 either way. The tax and the investment turns go together less tightly (r 0.41), so this step is likely but not fully traced.
- **It is E79's mechanism again** (journal:1397), and it is caused by this change, not by something else.
- **Repro:** run seed 1700 at the 1586 start under 0.3/25 and under 1.0/25. Each turn, record `governor.ratchet_mode`, `town.housing_capacity` and `sum(s["capacity"] for s in governor.built_structures)`.
- **Direction:** name the chest, investment mode and slum-term chain in the paragraph and the Open line. Ask Daniel (below).

**F2 (AMBER, run). The river paragraph mixes figures from two rules.** `ECONOMY_JOURNAL.md:1610`, repeated in `config.py:286-287` and `STAPLES_DESIGN.md:72`. The figures below are seeds 42, 1700 and 99, turns 21–200.
- **"450 to 1,030 on average and up to 3,200":** under S4, the rule that was measured and the one shown to Daniel ("about 1,340 … up to 3,200"), the grain store averages 362, 1,337 and 409 and peaks at 3,213. The range 453–1,030 comes from the Holy Week rule at 25, which peaks at 1,951.
- **"The fleet's store of grain never ran out":** under S4, grain alone was out on 10 turns (seed 42) and 30 turns (seed 99) of 180. What never emptied was grain and flour together. Under the Holy Week rule at 25, both were empty on 14 turns of seed 42.
- **"The poor about 4,800 pesos"** (`:1612`) does not re-count. The poor's purse averages 1,554 to 2,617 over the run under S4 and peaks at 3,041 to 5,981.
- **The probe it cites is not available:** `logs/_r1.py` is git-ignored, so a reader cannot run it.
- **Direction:** give one rule's figures, say "grain and flour" where both are meant, and put the probe in `tools/` or in the entry itself.

**F3 (AMBER, read + run). What the agents are told about Holy Week now overstates it.**
- **The texts:** `events.py:240-242` says "little is bought or made this week", and `cerebro_cartagena.py:513-517` puts that line into every briefing on that turn. `events.py:320` (`calendar_outlook`, also a briefing line) says "Holy Week … (trade nearly stops)".
- **What a run shows:** on Holy Week turns the households now spend 0.78 of what they spent on the two turns before (24 seeds, turns 61–200). Under the old rule it was 0.56. The staple sellers sell in full.
- **The risk:** a bakery run by the model and told that little is bought may cut its baking for a week in which bread sells as usual.
- **Direction:** the text should say that work stops and food is bought as usual. See Danilo under Next.

**F4 (AMBER, run). The new tests hold the claims "the rest is still cut" and "work still stops" only at unit level.** `tests/core/test_holy_week_food.py`. Of 11 defects put back, 8 fail the file and 3 pass all five tests:
- **(a) `config.EVENT_FOOD_NEEDS` set to every need, so Holy Week cuts nothing.** The test passes because it reads its list of "the rest" from that same setting (`:48`).
- **(b) The whole cut lifted in Holy Week.** `Town.consumer_demand` is given `food_mult` in place of `demand_mult`. On turn 6 the poor meet drink at 0.62 and tobacco at 1.00.
- **(c) The engine drops the labour cut.** The aggregate function the engine imports returns `labour_mult` 1.0.

(b) and (c) are caught only by `test_worldstate.py::test_golden_run_has_not_moved`, which says that something moved, not what. (a) was not run against the golden.

The 8 that fail the file: the engine, the market or the town not passing `food_mult` on; `asked` ignoring it; the calendar not setting it; an event without one leaving food at 1.0; Holy Week's `labour_mult` set to 1.0; the cut lifted inside `asked`.

**Direction:** in the run test, name `basic_food` literally. On the Holy Week turns, also assert that one need not in basic food stays near 0.3 of a usual turn and that the labour pool is cut.

**F5 (AMBER, run). The trim pins grain at its ceiling on one seed, and the journal's table leaves out the row that shows it.** The committed `eval_econ_grain-18.md` gives "Goods held at a bound" as 0.00 -> 0.17. On seed 11, grain sits at its ceiling of 2.5 for 11 turns running, up to turn 118, with Sevilla's grain store empty. The table at `ECONOMY_JOURNAL.md:1622-1629` does not carry that row. **Direction:** add the row, or a line.

## Answers to the caller's questions
- **Is `needs.asked`'s restructure a pure move when `food_mult` is None?** Yes, confirmed by running: the logs match in all seven worlds and the golden figures match. `wealth`, `headcount_ratio` and `residents_ratio` are read per need now, and none of them writes anything. When `food_mult` equals `demand_mult`, the floats are identical too.
- **Does anything else read `demand_mult` for food?** The Governor's call, `governor.py:185` (`town.consumer_demand()` with no events), takes the old path, unchanged. Water keeps its own rule. `NEEDS_OTHER` is still cut by `demand_mult`. `CALENDAR_SHADOW` (`events.py:278-284`, "less was made, so less is to hand") still holds, because work is cut to 0.4: poor basic food on the turn after Holy Week is 0.964 against 0.870 on other turns. The texts are F3.
- **More houses failing:** not caused by the change.

| Run | Old rule | Holy Week | Both changes |
|---|---|---|---|
| 1586, 24 seeds, at the end | 0.71 | 0.67 | 0.71 |
| Default, 24 seeds, turn 100 | 0.96 | | 0.96 |
| Default, 24 seeds, at the end | 3.38 | | 3.54 (+0.17 ± 0.23) |

  The rises in the six-seed table are seed noise. Which houses fail does shift: La Casa Flamenca fails on 10 seeds before and 5 after, La Compañía Sevillana on 3 before and 5 after. Grain 18 on its own, 24 seeds: town −362 ± 334, failures +0.17 ± 0.12. Neither is significant.
- **Holy Week turns now:** basic food met poor / middle / high 0.972 / 0.975 / 0.945, against 0.312 / 0.309 / 0.303 before (24 seeds, turn 50 on). On the first Holy Week the change is confined to basic food: other goods' demand, the labour pool and the hands at work are the same to the unit. Bread and cured meat are asked about 2.0 times as much, not 3.3, because their part for another need stays cut.

## Checked and sound
- **Money:** unexplained 0.0 on every turn of all 186 runs and the fingerprint runs.
- **Journal table:** every figure re-counted. 1586 on six seeds (food, contentment within 0.001 of rounding, failures, town); 24 seeds (0.757 / 0.667 / 22,707 / 0.71; 0.921 / 0.689 / 21,918 / 0.67; 0.921 / 0.686 / 21,931 / 0.71); default (21,233, 20,897, 20,457 with their food, contentment and failures).
- **Seed 1700 story:** 19,072 against 18,185 at turn 140; 19,024 down to 16,887; 24,406; the failure turns 134, 139 and 116; which seeds end larger and which smaller. All hold.
- **Grain 18:** the store averages 199 to 299, and grain is out on 22 to 46 of 180 turns. Holds.
- **Golden history reason** names both changes. The single-turn drop in golden contentment (0.811 to 0.781 at turn 40) is one turn: over turns 10–60 the mean rises, 0.743 to 0.763.
- **Invariants:** no new number outside `config.py`. No new random draw. `engine.run_turn` grows by one argument line (K10). The ontology is generated and up to date.

## Acknowledged
- K10: `engine.run_turn` gains one line (`food_mult=`), with a reason given.
- K5: the golden run does not reach the 1586 start or the default roster; that is why the scorecards above were rebuilt.

## Not checked
- `ruff check .` (ruff is not installed here; GitHub's check runs it).
- The journal's "the mill bought 16 to 40 a turn and the households 4 to 7", and "bread costs 0.2 to 2 more, the mill and the bakery end with 10,000 and 18,000": my traces did not keep trades or house cash.
- Hands ÷ room and the houses' share of money for the two new columns: read from the committed scorecards, whose towns match mine, not recomputed.
- The flask tests, locally (they ran in Docker).

## Asks
- The new Holy Week rule costs the Governor about 17 pesos of alcabala a turn, and the town ends about 800 smaller on 24 seeds through his investment mode (F1). Accept that, or look at the chest's investment line or the staples' exemption next? Options: accept, or open it with the health design.

## Next
- Next: Danilo - Holy Week's effect on buying: the code says food is bought in full and only other goods are cut (`config.HOLY_WEEK_FOOD_MULT`), while the event text and the briefing's calendar line say "little is bought" and "trade nearly stops" (`events.py:240-242, 320`).
- Next: Walter - trace the Governor's chest under the two Holy Week rules (1586 start, seed 1700, turns 100–200): which income line moves `treasury_ratio` across `GOV_RATCHET_NORMAL` (alcabala on taxed goods is the suspect).

## State I left
- My scratch subfolder `logs/tomas_qa/` is deleted: traces, the exported base and merge trees, two saves, and the mutation plugin.
- `logs/pt/` was there before. My pytest runs used it and it is left.
- Files of others seen and left: the author's probes in `logs/` (`_r1.py`, `_hw*.py`, `_g1*.txt` and others) and the untracked `.vscode/` in the main checkout.
- This note is the one file I wrote in the repository; it is not committed.

## About my brief
- The caller's `--basetemp=logs/pt` puts `tmp_path` inside the repository, so `test_bake_off.py::test_a_sheet_carries_no_folder_of_this_machine` fails locally for that reason alone. Two pytest runs at once on the same basetemp also wipe each other's folder. I used `logs/tomas_qa/pt_mut` for the mutation runs.
- The guide sends scratch to `_crew_scratch/<name>/`; the caller said a subfolder of `logs/`. I followed the caller.
