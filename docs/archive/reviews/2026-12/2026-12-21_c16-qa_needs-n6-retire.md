# c16-qa — Needs N6, the rest: the old demand tables retired (branch `needs-n6-retire`) — 2026-12-21
**Status:** RED — the "pure move" holds on the 1586 and 1600 starts, but not on the default roster, `ciudad` or a 1650 world. There the new fixed fill order changes the run from turn 21 to 37 onward, with no error, while the journal says "no figure moves".
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 15 min (15:46 to 16:00).
**Looked at:** commit 9eb4a79 on `needs-n6-retire` (worktree `<Projects>\c16-needs-retire`), against its merge base aab6615. Working tree clean. `origin/main` has moved on to 9301c82 (the vista rooms), so diff against aab6615, not origin/main.

## Bottom line
The three new tables are faithful. With the fill order set aside, every turn log matches main on all the worlds I tried, including 100 turns of the default roster on three seeds. That includes `NEEDS_OTHER` (cloth, indigo, quina with its boost) and `OFFER_ELASTICITY`. The cause of the default-roster change is the fill order alone. The old order depended on the era: molasses came before cured tobacco in 1600 (the stand-ins), and cured tobacco came first in 1650 and in the blended era. One fixed tuple cannot reproduce both. Either make `NEEDS_FILL_ORDER` era-aware (then it is a true pure move), or keep the new order and say so: correct the journal, E78 and the config comment, and run the scorecard on the default roster. Smaller items: two `test_needs.py` tests now compare the branch with itself, the deleted `test_substitution.py` took three tests of live code with it, and `BASE_<GOOD>_DEMAND` is also read by the abasto, which the journal's "read only" leaves out.

## What I ran
All runs used the interpreter the caller named, with `PYTHONUTF8=1` and `golden.clean_room()`. Old code is `git archive aab6615` in my scratch folder, and each world ran in its own process with `PYTHONHASHSEED=0` unless noted. Turn logs were compared line for line as canonical JSON, with `moved_on_price` stripped on the old side.
- **Gate:** `tools/test_fast.py --all` (Docker, 6 workers): 1,122 passed, 4 skipped, 1 failed. The failure is `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, the known container-only git one. 83 s.
- **The same suite in reverse file order**, one process, in the container (`tools/test_fast.py --all --workers 1` with the files listed in reverse): 1,122 passed, 4 skipped, and the same one failure. 302 s. The result does not depend on the order.
- `python tools/build_ontology.py --check`: up to date. `python tools/golden.py`: unchanged. `ruff` is not installed in the interpreter: not run.
- **Old against new**, 22 worlds, 1,640 turns a side (results in Findings 1 and Checked):
  - `cartagena_1600` seeds 1700, 42 and 99, 100 turns each. 1586 start seeds 1700, 7 and 55, 100 turns each.
  - `default` seeds 1700, 42 and 7, 100 turns each, plus seed 1700 with `PYTHONHASHSEED=12345`. `ciudad` 60 turns.
  - A blended world with `era=1650` (60 turns) and with `era=1780` (seeds 1700 and 42, 80 turns).
  - `WATER_ON=False` on 1600 and on default. `CLASS_PURSES=False` on 1600 and on default. `DEMAND_AT_OFFER_PRICE=False`.
  - A save and load at turn 20, the prologue, and the player with a farm.
  - The Governor's reckoning (`consumer_demand(market=None)` on a copy of the town) at turns 30, 40, 50 and 60.
- **A save written by main, loaded on the branch** (`force=True`, refused without it by code version), then 40 more turns, against main running on from the same save. Seeds 42 (1600), 1700 and 7 (1586 start).
- **Defects put back** with `-p` plugins on `PYTHONPATH`: the quina boost removed, the market reading the default elasticity, molasses and cured tobacco swapped, the high's cloth ×10 and inelastic, four offer elasticities at their pre-2026-12-02 values, and the spill's buying not moving prices. Each ran against `test_needs_other`, `test_needs*`, `test_sim`, `test_class_purses` and `test_worldstate` (the golden).
- Three tests from the deleted `test_substitution.py` (aab6615), run against the branch.
- The money invariant over every branch-side turn above: 35 runs, 2,462 turns.

## Findings
1. **RED, run. The fill order is not a pure move outside the 1600 era; the default roster, `ciudad` and a 1650 world change.**
   - **Where:** `c1600/sim/config.py:470-474` (`NEEDS_FILL_ORDER`) and `c1600/systems/needs.py:233`.
   - **What I saw:** the old order was `list(today) + sorted(rest)`.
     - In 1600 the stand-ins entered `today` as molasses, then cured tobacco.
     - In 1650 (rum but no cigars) only cured tobacco was a stand-in; molasses came after it by name.
     - In the blended era neither was a stand-in, and by name cured tobacco comes before molasses.
     - The new tuple always puts molasses first.
   - **What it changes:** when a class's purse binds, that order decides what it buys. Trades, compared as sets, first differ at:
     - turns 37, 25 and 99 for default seeds 1700, 7 and 42;
     - turn 26 for `ciudad`, 21 for 1650, 37 for 1780 and 28 for default without water.
   - **Size:** after 100 turns of default seed 1700, population is 18,476 old against 18,041 new and basic needs met 0.780 against 0.811. Houses failed are unchanged.
   - **The cause is the order alone:** with the two goods swapped in the branch's tuple, default (seeds 1700, 7 and 42, 100 turns), `ciudad`, 1650 and pooled default match main exactly, every turn. The same swap makes 1600 seed 1700 diverge at turn 25 and the 1586 start seed 7 at turn 29. So no fixed tuple can stand for the old order.
   - **Reproduce:** run seed 1700 on `scenario="default"` for 40 turns on aab6615 and on 9eb4a79. At turn 37, `agents[7].gold` is 1247.72 old and 1247.5 new. Then set `config.NEEDS_FILL_ORDER` with molasses and cured_tobacco swapped, and the branch matches main.
   - **What it breaks:** the claim "a pure move", and the journal's "No scorecard re-run: no figure moves" (`docs/core/ECONOMY_JOURNAL.md`, N6 the rest, Evidence). The journal's 30-turn check was too short to see it. `play_server.py` without `--start 1586` runs the default roster, so ordinary play changes. The golden run cannot catch this: it is `cartagena_1600` only (K5).
   - **Direction:** build the order from the era, the stand-ins first as before, and it is a true pure move. Or keep the fixed order as a choice, say so, and run the scorecard on the default roster.
2. **AMBER, read and run. The documents describe the old order wrongly.**
   - `config.py:470-471` says the old order had "the era's stand-ins (molasses, cured tobacco) after it". The journal says `NEEDS_FILL_ORDER` is "the old table's order, with molasses and cured tobacco after it". Both are true for 1600 only (Finding 1).
   - The journal's Evidence says "the old table put cured tobacco before molasses in an era that has rum and cigars". 1650 has rum and no cigars, and the old order put cured tobacco first there too.
   - E78 in `docs/project/DECISIONS.md:93` says "the fill order ... value for value".
   - **Direction:** correct these with Finding 1.
3. **AMBER, read. `BASE_<GOOD>_DEMAND` is read by the abasto too, which the comment and the journal leave out.**
   - `c1600/systems/abasto.py:72` (`duty`, the units the obligado owes the town) reads `BASE_<GOOD>_DEMAND`.
   - `config.py:286-288` says these are read as contentment's log baskets and by `NEEDS_OTHER`.
   - The journal's "Open" says they are "now read only as the log's baskets and by `NEEDS_OTHER`: the baskets could be the needs' usual amounts". Acting on that would change every abasto contract's duty.
   - **Direction:** name the abasto in both places.
4. **AMBER, run. Two tests in `tests/core/test_needs.py` now compare the branch with itself.**
   - **The tests:** `test_at_base_prices_the_needs_ask_for_the_goods_the_town_asks_for_today` (line 161) and `test_what_no_need_lists_is_asked_for_as_today` (line 214).
   - **Why:** each used to set `NEEDS_DEMAND` between its two calls of `consumer_demand`. With the switch gone, `today` and `now` are the same code.
   - **Shown by:** with the high's cloth at ×10 and inelastic (plugin `p_cloth10`), all 102 tests in the needs files, `test_sim` and `test_class_purses` pass. Only the golden run fails.
   - **Direction:** pin the figures they once compared (the high's cloth at base prices, the amounts' calibration) as numbers, or delete the tests.
5. **AMBER, run. Deleting `test_substitution.py` took away the only tests of three live behaviours.**
   - **(a) A spent offer does not stop the town buying from the next** (market fill). Run on the branch, the deleted test fails only on its exact `== 0.0`: unmet is 8.9e-16. The behaviour holds; nothing tests it now.
   - **(b) `STAPLE_LABOUR_MULT`:** the staple works make more a hand and buy their inputs in step. The deleted test passes on the branch, and no other test names the constant.
   - **(c) Spill buying moves prices.** `market.py:657-661` feeds what a class buys in place of a sold-out good (`_subst_want`, now filled by `needs.spill`) into the price. With that cleared after every fill (plugin `p_nospillprice`), 104 tests in the needs files pass. Only the golden run fails.
   - **Direction:** move (a) and (b) to a market or buildings test file. Write (c) again on the needs' spill.
6. **AMBER, read. Comments still name the retired switch and constants.**
   - `config.py:552`: "today's SUBST_AVAIL_SHARE is the same figure".
   - `config.py:556`: "With NEEDS_DEMAND on, contentment reads ...".
   - `config.py:2159`: `BRIEFING_MAX_NEEDS`, "(N5; only with NEEDS_DEMAND on)".
   - `c1600/brain/cerebro_cartagena.py:1302` and `docs/agents/STATE.md` still quote "9887 with them off". The bound test no longer runs that case, so the figure is history, not a measure.
   - **Direction:** reword them.
7. **Low, run. A save differs from main's by more than its config.** The journal says the saved worlds differ "as any config change makes them". They also differ in content:
   - In 1600-era worlds the old path logged `rum` and `cigars` into `town.demand_history`, though the era lacks them; the branch logs nothing for them.
   - A town loaded from a main save keeps the dead attributes `_subst_spill` and `standin_demand`.
   - Nothing reads `demand_history` (grep), so no run moves.
   - **Direction:** one clause in the journal, if wanted.

## Acknowledged
- K3: a save is a pickle tied to the code version. A main save loads on the branch only with `force=True`.
- K5: the golden run does not reach other scenarios or later eras. That is why Finding 1 passes the gate.
- The container-only failure of `test_run_log` (git is absent in the container), as the caller named it.

## Checked and sound
- **Faithful to main, every turn log** (`moved_on_price` aside):
  - `cartagena_1600` seeds 1700, 42 and 99, and the 1586 start seeds 1700, 7 and 55, 100 turns each;
  - water off on 1600, pooled purses on 1600, `DEMAND_AT_OFFER_PRICE=False`;
  - a save and load at turn 20, the prologue, the player.
- **`NEEDS_OTHER` and `OFFER_ELASTICITY` are value for value:** with the fill order swapped back, 100 turns of the blended default roster on three seeds match main exactly. Those are worlds where indigo and quina are in the era and the quina boost is live.
- **The Governor's reckoning with no market** gives the same demand old and new (1600 turn 60, 1586 turn 50, and a fresh 8-turn world at turn 5).
- **A save written by main, run on by the branch,** gives the same 40 turns as main running on (three worlds).
- **The same seed gives the same log** on the branch under `PYTHONHASHSEED` 0 and 12345 (default roster, 60 turns).
- **The money invariant:** `flows.unexplained` is 0.0 on every one of 2,462 branch-side turns.
- **No removed name is still read.** A scan of `c1600/`, `tools/` and `tests/` for `config.X =`, `setattr(config, "X")`, `getattr(config, "X")` and `config.X`, where X no longer exists, finds nothing tied to this change. `econ_scorecard` and `failure_probe` assert the name in `--set`. The test suite's `monkeypatch.setattr` raises on a missing name. `turn_fingerprint`'s worlds set only names that exist.
- **`OFFER_ELASTICITY` drops nothing that mattered:** cotton, sugar, tobacco and cacao never matched a household good name (`raw_cotton` and so on). Molasses and cured tobacco took the default before and still do.
- **The new tests catch a defect put back:**
  - `test_a_full_purse_raises_the_quina` fails without the boost;
  - `test_the_market_reads_the_offer_elasticity` fails when the market ignores the table;
  - `test_buyers_judge_each_offer_by_its_own_price` (`test_sim`) fails with four offer elasticities at their old values;
  - the golden run fails with the fill order swapped.
- **`test_the_goods_come_in_the_fill_order`** reads the order from config, so it checks the order is followed, not that it is right. That is fine, given Finding 1.
- **The golden run's update** is the three `log.town.chars` figures, with a reason, as the journal says.
- **No module-level or class-level state is added.** `engine.run_turn` is not touched: the engine's lines that went are in `SimEngine.__init__` (the stand-ins) and `_city_growth_check`.

## Not checked
- `ruff check .`: ruff is not installed in the interpreter. GitHub's check would run it, but there is no pull request.
- The briefing's worst-case figure (9,979): its test passed in the suite, but I did not measure the figure.
- The scorecard on the default roster with the new order: that is the author's to run if the order is kept (Finding 1).

## Asks
- **Daniel:** should the fill order keep the old era-dependent placement of molasses and cured tobacco (a true pure move), or take the new fixed order, with the default roster's figures re-measured?

## Next
- Next: Bruno - the default roster at 100 turns, aab6615 against the branch: population, basic needs met and contentment over six seeds, once Daniel picks the order.

## State I left
- `_crew_scratch/tomas/` deleted: the old tree, the runs' JSONL, the plugins and the scripts.
- My test runs wrote under the worktree's `logs/` (git-ignored). The Docker runs wrote nothing on the machine.
- Others' files seen and left: `logs/_main/` and `logs/_t1.py` (the author's), and `__pycache__/` folders.
- One untracked file is mine: this note.

## About my brief
- The brief's RED example ("a claim is false in a way that ... changes it without an error") and the guide's AMBER ("a small difference ... whose cause is named") both fit Finding 1. I took RED because the claim is false and the document says nothing moves; the size is small.
- `tools/test_fast.py` with `--workers 1` and files given in reverse order made the reverse-order run cheap. The brief could name it.
