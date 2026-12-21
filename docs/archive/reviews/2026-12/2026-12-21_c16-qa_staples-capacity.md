# c16-qa — the staple works grow (branch `staples-supply`, E79) — 2026-12-21
**Status:** AMBER. The code does what it claims and the poor's food gain holds on 24 seeds. But the journal's and E79's explanation of the smaller default roster ("held by brick") is not what the runs show, and two of the change's paths have no test.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 25 min (16:54 to 17:19).
**Looked at:** commit abd5d54 on `staples-supply` (the change is 570303a + ae1ed35, origin/main 59337f2 merged in). Working tree clean apart from the caller's untracked `.vscode/`. No pull request and no remote branch, so there is no GitHub check to read.

## Bottom line
The sold-out line and the 80-hand ceiling work as described. Money stays at 0 unexplained in every run. A save from `main` loads with `force` and runs. The run is deterministic across hash seeds and across a save and load in the middle. Over 24 seeds the poor's basic food rises on the 1586 start (0.579 to 0.709) and on the default roster (0.575 to 0.634), and failures do not rise.

Before merge, fix the documents. The default roster's population gap is about 900, not 2,300, once you take 24 seeds. That gap is not brick holding new houses: the Governor builds the same on both, and the whole gap is in the sanitation-driven slum term. The sentence "the higher ceiling helps" is not borne out. Also add a test for the player's 80-hand WORKERS bound.

A staples-only line gives the same population loss and more failures, so I see no case for narrowing the change.

## What I ran
All with the interpreter the caller named and `PYTHONUTF8=1`. The rule-only runs were in `golden.clean_room` (nothing written to the owner's `logs/`). `main` means the caller's `git archive` of e901e9a in `logs/_main/`; its `c1600/` matches 59337f2 except for the server's spectate files. My probes were in `logs/_tomas/` (since deleted).
- `tools/build_ontology.py --check`: up to date. `ruff` is not installed in that interpreter (see "Not checked").
- `tools/golden.py`: unchanged, under the default hash seed, `PYTHONHASHSEED=7` and `PYTHONHASHSEED=12345`. The history reason is present. The headline figures quoted in the journal (seed 1700: contentment 0.748 to 0.768, households' money 10,728 to 9,926, houses' money 96,464 to 102,641) match the file's diff.
- `tests/core/test_staple_capacity.py` alone: 11 passed.
- The quick suite with the test files in **reverse order** (a `-p` plugin), `-m "not slow"`: 1026 passed, 6 failed, 41 skipped, in 2 min 23 s. All six failures are `No module named 'flask'` (test_structure, test_live_run_1207 ×3, test_seat ×2), so nothing depends on order.
- The caller's Docker gate (`tools/test_fast.py --all`, `logs/gate.txt`): 1148 passed and 1 failed. The failure is `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, an environment fault: the worktree's `.git` file points to a Windows path that the container cannot see, so `agent_eval.git_state()` returns `{}`. It passed in my local run.
- Defects put back by plugin, against the new test file:
  - a flat line of 2: 5 failed;
  - a ceiling of 40: 4 failed;
  - the flat 2 in the ordered branch only: 2 failed;
  - the flat 2 for the idle streak only: 0 failed;
  - `main`'s `player_gates.workers`, run over core, agents and whole with `-k "gate or worker or hire or staple or player"`: 0 failed (72 passed).
- Scorecards: `tools/econ_scorecard.py` on both trees, `cartagena_1600`, 1586 start, 200 turns, 6 seeds. Every figure in the journal's table reproduces.
- My variant runner, the same measures as the scorecard plus a split of the housing changes. Variants: `main`, the branch, `flat` (the line a flat 2, ceiling 80), `staples` (the new line for flour and bread works only), `lineonly` (`MAX_WORKERS_BY_GOOD={}`), `noidle`.
  - **Default roster**, 1600, 150 turns: 24 seeds (1700, 42, 7, 11, 99, 123, 1-6, 8-10, 12-20) for `main`, branch, `flat`, `staples` and `lineonly`; 6 seeds for `noidle`.
  - **1586 start**, 200 turns: the same 24 seeds for `main`, branch, `flat` and `staples`.
  - **`ciudad` and `frontier`**: 16 seeds, 150 turns, `main` and branch.
  - **Eras 1650 and 1780** (default roster, `SCENARIO_CONFIGS["default"]["era"]` set): 3 seeds, 100 turns.
- Save and load (`worldstate`), seed 1700, default roster and 1586 start:
  - A save at turn 20 on `main` is refused without `force` (code version), loads with `force`, and runs 20 turns on the branch with 0 unexplained.
  - On the branch, 20 turns plus save plus load plus 20 turns under `PYTHONHASHSEED=99` give the same turn-log digest as 40 turns straight under a random hash seed.
- Two engines (1700 and 42) interleaved in one process: the same digests as each alone.
- A player's flour mill (`processor:grain`) under a WORKERS order of 1000 and of 40, seeds 1700 and 42, 80 turns, on both trees.
- `export_txt` after 120 turns at the 1586 start, to read the "AT MAX" tag.

## Findings
**F1 (AMBER, run): the explanation of the smaller default roster is wrong, and the size of the gap is a six-seed figure.**
- **Where:** `docs/core/ECONOMY_JOURNAL.md`, the entry's "Evidence" bullets (the default roster's size, and "Why the default roster is smaller"); `docs/project/DECISIONS.md` E79 ("about 2,300 smaller, held by brick"); the `docs/core/STATE.md` housing row.
- **Size:**
  - Default roster: 2,319 people lower at the end on the six scorecard seeds, but **886** lower on 24 seeds (22,519 against 23,405). Over turns 100-150 it is **580 ± 264** lower (standard error), lower on 17 of 24 seeds.
  - 1586 start: the table shows 24,530 to 24,624 on six seeds, but on 24 seeds the town ends 818 smaller (351 ± 229 lower over turns 100-200, lower on 15 of 24).
- **Housing capacity split**, 24 seeds, default roster (`main` → branch):

  | Change in capacity | `main` | Branch |
  |---|---|---|
  | Built by the Governor | +6,538 | +6,525 |
  | Lost to ruin | −4,008 | −3,829 |
  | Sanitation slum term (`c1600/sim/engine.py:2615-2645`) | +11,259 | +10,192 |

  On the six scorecard seeds themselves, the Governor built 6,233 on `main` and 6,250 on the branch, and the slum term was 12,190 against 9,301. The slum term is larger than the whole gap.
- **Seed 1700:** the journal's account reproduces on seed 1700 alone: with the line alone, 6,000 places are built against 7,500. It does not hold for the mean (six seeds with the line alone: 6,350 built against 6,233).
- **The STATE row** describes capacity as the Governor's tiers. On the default roster, the slum term is the largest part of capacity growth (+11,259, against +6,538 built and −4,008 ruined, on `main`).
- **Lead, not traced** (12 seeds):
  - turns with sanitation spending above 25 fall from 107 to 100.5 on the default roster and from 143 to 130 at the 1586 start;
  - customs (almojarifazgo) fall from 2,232 to 1,216 on the default roster and from 3,553 to 950 at the 1586 start, as local bread and flour replace imports.
- **Reproduce:** wrap `Governor._housing_wear` and `Governor.act` to record the change in `town.housing_capacity`; the rest of each turn's change is the slum term. Run `scenario="default"`, `START_1586_THIRDS=False`, 150 turns, on both trees.
- **Breaks:** the documents (a false statement of cause, and an overstated figure).
- **Direction:** give the 24-seed size and the measured split, and leave the cause open or say "sanitation's slum term" until it is traced.

**F2 (AMBER, run): "the higher ceiling helps" is not supported, and narrowing the line to staples does not help either.**
- **Where:** `ECONOMY_JOURNAL.md`, the default-roster bullet.
- **What I saw:**
  - Six seeds: the line alone ends at 22,199 and the full change at 21,309, so the ceiling lowers the town.
  - 24 seeds: the line alone against the full change is −70 ± 151 people, with failures 2.62 against 2.38. That is no difference.
  - The population loss comes with the line: the 80 ceiling with the old flat line is +125 ± 137 against `main`.
  - Staples-only line, default roster: −597 ± 267 against `main`, failures 2.88 against 2.38 for the branch, poor's food 0.641 against 0.634.
  - Staples-only line, 1586 start: −1,413 ± 279 people and failures 0.38, against −351 and 0.25 for the branch.
- **Direction:** drop or restate the sentence. Keep the line general.

**F3 (AMBER, run): the player's WORKERS bound of 80 has no test, and the gate's docstring is stale.**
- **Where:** `c1600/orders/player_gates.py:125-126`.
- **What I saw:**
  - With `main`'s `workers` put back, nothing in core, agents or whole fails.
  - The one view test of the bound, `tests/view/test_player_gates.py:171-176`, uses a grain farm, so it reads 40 either way.
  - Run directly: `processor:grain` gives "brazos: 80"; `processor:textiles` and `farm:grain` give 40. So the gate is right, but untested.
  - `player_gates.py:18-19` still says a head-count is bounded by `config.MAX_ABSOLUTE_WORKERS`.
- **Direction:** add a test with a player's flour mill or bakery, and fix the docstring.

**F4 (low, run): the idle streak's new line is untested.**
- **Where:** `c1600/buildings/workshop.py:182`, `c1600/buildings/mill.py:186`.
- **What I saw:** keeping the flat 2 for the idle side only fails no test. In runs it makes no measurable difference: six seeds, default roster, 21,280 against 21,309 people and the same poor's food. The claim "for both streaks" is true, but nothing guards it.
- **Direction:** one test (stock 3, nothing sold, a keep of 3: not idle).

**F5 (low, read and run): the "AT MAX" edit in the labour report is unreachable.**
- **Where:** `c1600/sim/engine.py:3510-3519`.
- **What I saw:** the loop is over `self.agents` (`Casa`, `Merchant`), and none of them has `_capacity_top` in any of the four scenarios. So the tag branch never runs: no "AT MAX" in a 120-turn `export_txt`. This dead branch was there before the change. The journal's "The labour report's 'AT MAX' reads it" is true of the code but has no effect. The change adds an import to `engine.py` for it.
- **Direction:** read the buildings, or leave `engine.py` alone and drop the sentence.

**F6 (low, run): a works' room grows when its shelf is empty because it made nothing.**
- **What I saw:**
  - The line cannot tell "sold out for want of supply" from "input-starved". On `frontier` (a town of 850 to 1,200), the bakery's room reaches 41 to 80 with 2 to 6 hands; on `main` it is 6 to 13.
  - Non-staple works' rooms grow too (default roster, 24 seeds, summed by good): clothing 77 to 142, molasses 70 to 135, cured tobacco 57 to 98, smoked fish 9 to 40, sausages 12 to 40. Hands change little.
  - Room costs nothing directly, but it feeds three things: the mill's bodega keep threshold (`engine.py:3090`, `mill._capacity_top * excess_turns`), the agents' HIRE bound, and the scorecard's "hands at work ÷ room" (0.331 to 0.296), which falls partly by construction.
  - No house fails for it: failures are flat on 24 seeds at both starts, and the houses hold more money.
- **Direction:** say in the journal that the hands-to-room figure falls by construction. Whether the line should also need some output is a later question.

**F7 (AMBER, pre-existing, not this change's doing; run): mills and workshops never invest capital, on `main` or the branch.**
- **Where:** `c1600/buildings/workshop.py:305` and `mill.py:290` check `_sold_out_streak >= CAPITAL_INVEST_STREAK` (2) in `produce()`. But `decide_hiring` resets the streak to 0 each time it reaches `CAPACITY_EXPAND_STREAK` (1) (`workshop.py:194-200`, `mill.py:198-204`).
- **What I saw:** the streak test never passed and capital stayed at 0 on every mill and workshop, on both trees, for seeds 1700 and 42, on the default roster and at the 1586 start (150 turns). For the same reason `in_demand` (`workshop.py:224`, `mill.py:216`) is always False. The brief asked about this: the change does not alter it, because the sold-out turns it makes reachable are reset before `produce` reads the streak.
- **Direction:** a separate fix: read the streak before the reset, or ask Daniel.

**F8 (low, pre-existing; run): the growth step can cut a room.**
- **What I saw:** `min(room + 7, ceiling)` lowers a works that starts above its ceiling. On the default roster, Casa del Caribe's molasses works starts at 90 and drops to 40 on its first sold-out turn (turn 4 on the branch, turn 5 on `main`). Its hands peak at 15 to 18, so nothing changes in practice.
- **Direction:** `max(room, min(room + step, ceiling))`.

**F9 (low, read): the documentation of the value the line reads is wrong.**
- **What I saw:** the docstring at `c1600/houses/profile.py:106-107` gives `target_inventory` as `int(5 + (1-β) × 20)`, in the range [5, 25]. The code (`profile.py:130`) gives [1, 5]. The owners of works hold 1, 3 or 4 (default roster: 7, 26 and 6 houses). `base.py:291` falls back to a bare 5, copied from `post_sell_orders`.
- **Direction:** fix the docstring; keep the fallback in one place.

## Acknowledged
- K3: a save is a pickle tied to the code version. A `main` save is refused without `force`, as designed.
- K5: the golden run does not cover the other scenarios or eras; I ran them separately.

## Checked and sound
- **Claim 1 holds on 24 seeds at the 1586 start:** poor's basic food 0.579 to 0.709; failures 0.25 to 0.25 (6 to 6 in total). La Compañía Sevillana also fails on `main` (seeds 16 and 17). On seed 123, `main` has it at 165 at turn 130, recovering, as the journal says. On the branch it is already down to 33 by turn 100.
- **Default roster, 24 seeds:** poor's food 0.575 to 0.634, failures 2.54 to 2.38.
- **Other scenarios:**
  - `ciudad`, 16 seeds: poor's food +0.020, population +171 ± 191.
  - `frontier`, 16 seeds: no change.
  - Eras 1650 and 1780, 3 seeds: poor's food up (0.578 to 0.673, 0.595 to 0.687) with no new failures.
- **Money:** `flows.unexplained` was 0.0000 on every turn of every run above, on both trees.
- **No new state:** `sold_out_line` and `hands_ceiling` are pure. The new constants are in `config.py` and in a save's config check. Two engines in one process do not interact.
- **The player's ordered branch** grows past 40 under an order (to 72 to 79). The player's money was higher on both seeds (10,189 against 6,889; 10,688 against 5,650). A 1000-hand order failed the mill at turn 75 on seed 1700. On `main` the seed-42 mill fails at turn 35.
- **The agents' HIRE** is bounded by the building's room, which the ceiling bounds: no gap against the player.
- **Every figure in the journal's 1586 table, the default-roster figures as six-seed figures, STATE's "three seeds of six" and E79's numbers reproduce.**

## Not checked
- `ruff check .`: not installed in the named interpreter, and I did not install it.
- The server tests: flask is missing locally; the Docker gate ran them.
- The slow tests in reverse order (the quick suite only; the Docker gate ran them forward).
- A run with a cast (`PERSISTENT_HOUSES`); the change touches no brain code.
- What lowers the Governor's sanitation spending on the branch: handed to Walter.

## Asks
- Is a default roster about 600 to 900 people smaller (24 seeds, both starts) an acceptable price for the poor's food gain? Options: accept it and note it in E79; hold the merge until the sanitation/customs lead is traced; or take the sold-out line alone and revisit.

## Next
- Next: Walter - trace `governor.sanitation_spend` into the slum term (`engine.py:2615-2645`) and the customs line (`tariff_revenue`), `main` against branch, default roster, seeds 1700 and 123, turns 50-150.

## State I left
- My scratch folder `logs/_tomas/` is deleted, including the two `.world` saves written there. The caller's probes in `logs/` (`_grow.py` and the rest, `_main/`, `gate.txt`, `sc_*.txt`) are left as found.
- Python wrote `__pycache__` folders in the worktree (git-ignored).
- `logs/_test_decisions.jsonl` appeared during my work. It was not in `logs/` when I started, so it is most likely from my test run. I left it (git-ignored).
- I used no `git merge-tree`. I made one GET to the GitHub API for the branch's pull request (none found).

## About my brief
- The guide puts scratch in `_crew_scratch/tomas/`; the caller asked for the worktree's `logs/`, and I followed the caller. Both are git-ignored.
- With six seeds the end-of-run population moves by thousands between runs that differ by almost nothing. The guide's "look at several turns" helps, but more seeds did more. A line saying that population claims want 20 or more seeds would have saved a round of doubt.
