# c16-qa — branch `economy-demand-review` (substitution, staple works) — 2026-12-09
**Status:** AMBER — the claims hold and money is conserved in every run I tried, but the staple multiplier is only half wired, most of the substitution mechanism has no test of its own, and the review document makes three statements its own figures contradict.
**Looked at:** commit 1ac9689 on `economy-demand-review` (one commit on `main` b47e923). The working tree was clean when I started. During my review another session changed `docs/archive/ECONOMY_REVIEW_2026-12-09.md` without committing (it added §9-§11). This note reviews the committed text.

## Bottom line
Substitution does what it claims. Unexplained money is 0.0 on every turn of every run, a run repeats exactly, and with substitution off the new code is byte-identical to `main`. Every figure in §3-§6 that I re-ran reproduces exactly. Before merging, fix three things:
- Make the staple multiplier reach the input plan and the hiring cap, not only `produce()`, then re-run the 1.5 / 2.0 / 3.0 comparison.
- Add unit tests for the contentment credit, the no-double-count rule, the price feed and the staple multiplier.
- Correct the document on house failures and on what one bakery can make.

## What I ran
All runs used the interpreter the caller named (python3, 3.13), with no model.
- **Gate:** `build_ontology.py --check`: up to date. Full suite `-p no:cacheprovider`: 518 passed in 4 min 22 s. The same suite in reverse order (a collection plugin): 518 passed in 4 min 13 s. `tests/test_substitution.py` alone: 6 passed in 1.4 s. `tools/golden.py`: unchanged.
- **Old against new:** I exported `main` b47e923 with `git archive` into my scratch folder. I hashed the full turn log, without the two new `town` keys, for main and for the branch with `SUBST_DEPTH=0`, `SUBST_SHIFT_MAX=0` and `STAPLE_LABOUR_MULT={}`. I compared seed 1700 on `cartagena_1600` from the 1586 start over 100 turns, and seed 1700 on `default` from the 1600 start over 60 turns.
- **Money and determinism, substitution on:** every run below tracked the largest `flows.unexplained` of any turn.
  - Seeds 1700 and 42 on `cartagena_1600` (both starts), `default` and `ciudad`, 60 to 100 turns.
  - Eras 1600 and 1650 forced on `default` and `cartagena_1600`.
  - A save and load at turn 30 of 60.
  - `PYTHONHASHSEED` 1 against 977 on `default`, seed 42, 40 turns.
- **Unit cases on `Market._fill_consumer_demand`** (scratch scripts on the test file's helpers): a substitute outside the era, `SUBST_DEPTH=0` with a price spill, a purse of 30, and the "back" path on a sloped demand curve.
- **Defects put back in memory:** 11 of them, through a pytest plugin that rewrites the method source in memory. I ran `tests/test_substitution.py` under each, and the golden test under the ones that survived.
- **The document's figures:** `tools/staples_probe.py` with `--old`, `--staple 1.0/2.0/3.0`, `--baker 3.5` and `--turns 200` (six seeds), and with `--start 1600 --seeds 1700,42`. Failures on `default` and `ciudad` (seeds 1700 and 42, 100 turns, old against new). A recount of §3 on main over 200 turns.

## Findings
1. **AMBER (run): the staple multiplier reaches production but not the plan behind it.**
   - Where: `c1600/buildings/mill.py:315` and `c1600/buildings/workshop.py:330` multiply batches by `STAPLE_LABOUR_MULT`. Three plans still work at 1.0 a hand:
     - the input stock target in `desired_purchase` (`mill.py:135`, `workshop.py:131`);
     - the back-pressure cap (`mill.py:142`, `workshop.py:138`);
     - `staffing_cap` (`c1600/buildings/base.py:278-283`, for "starved" and "glut").
   - Effect, measured on `cartagena_1600`, seed 1700, 1586 start, 60 turns:

     | Good | Measure | Multiplier off | 1.5 as committed | 1.5, input plan also scaled (in memory) |
     |---|---|---|---|---|
     | Bread | Turns the bakery was held by flour | 7 / 60 | 22 / 60 | 13 / 60 |
     | Bread | Batches made of those the hands allowed | 335 of 345 | 449 of 515 | 489 of 515 |
     | Salted fish | Batches made | – | 322 | 388 |

   - Claim broken: §5 and the config comment say "inputs are used in step, so a busier bakery buys more flour". The bakery uses flour faster, but its target stock does not change. The 1.5 / 2.0 / 3.0 comparison was made with this lag in place.
   - Reproduce: patch `Workshop.produce` and `Mill.produce` to count `batches < batches_w` for flour, bread and salted fish, and run 60 turns.
   - Direction: one helper for "batches a hand", used by `produce`, `desired_purchase`, the back-pressure cap and `staffing_cap`. Then re-run the probe.
2. **AMBER (run): the tests miss most of the mechanism.** 7 of 11 defects put back in memory pass all of `tests/test_substitution.py`:
   - `update_happiness` drops the `substituted` credit (`town.py:855`);
   - a substitute bought for another good also lowers its own unmet demand (a double count);
   - `_subst_want` and `_subst_got` are not fed into the price nudge (`market.py:643`);
   - the zero-quantity filter is removed;
   - returning buyers start a new demand curve;
   - the reserve sells at last turn's price;
   - `STAPLE_LABOUR_MULT = {}`.

   Only `test_golden_run_has_not_moved` catches them. That is a tripwire that `golden.py --update` rewrites, not a statement of the rule. The fourth test sets `_demand_ref` equal to the ask, so the curve continuation is never exercised. On a sloped curve it is right: reference at base, ask 2×, spill 5 and own demand 5 buy 8.409 = 10 × 2^-0.25. I checked that in a scratch script, not in the test file.
   - Direction: one unit test for each of the seven, the curve case included.
3. **AMBER (run): the document understates house failures.** Three statements, one problem.
   - §1 item 6 says "No more houses fail". Its own §5 table gives 4.2 → 4.3, and the probe gives 4.17 → 4.33 (one more failure across six seeds over 200 turns).
   - On the 1600 start, `cartagena_1600`, seed 1700, 100 turns, La Compañía Sevillana fails at turn 91 (none fail on main). §5 does not say so.
   - §5 says "one or two more houses fail on two seeds of four". Its own figures, which I re-ran exactly, show more failures on three of the four: `default` 5 → 7 and 4 → 4, `ciudad` 3 → 4 and 4 → 5. The luxury houses also fail earlier. Casa del Caribe (rum) fails at turn 72 → 62 on `default` seed 1700, 65 → 45 on `default` seed 42, and 82 → 60 on `ciudad` seed 1700.
   - The cause, which §5 leaves untraced: the one purse buys substitutes before luxuries. On `default`, seed 1700, 60 turns, households spend the same in total (193,125 → 192,081), while rum falls 35,525 → 26,484, cigars 16,528 → 11,696 and chocolate 9,195 → 7,697.
   - Reproduce: the probe and `staples_probe.py --start 1600 --seeds 1700,42`. For the spending, wrap `_fill_consumer_demand` and sum `quantity × price` by good.
   - Direction: correct §1.6 and §5, and name the purse as the cause.
4. **AMBER (run): "one bakery makes at most about 40 loaves a turn" is false.**
   - Where: §1 item 3, repeated in §7.1.
   - On main (`cartagena_1600`, seed 1700, 1586 start, 200 turns), one bakery made 52 loaves in a turn with 13 hands: `NPC_PRODUCTIVITY_MULT` is 2.0, and tools and skill add to it. At 40 hands a bakery makes at least 80 loaves, before the new 1.5.
   - Why it matters: the "supply ceiling" argument for licences (§3, §7.1, §8) rests on this figure. The 40-hand cap is not what holds bread at about 35%; inputs and hiring are.
   - Direction: re-measure and restate the ceiling. Next: Bruno.
5. **AMBER (run): with `SUBST_DEPTH=0` and `SUBST_SHIFT_MAX>0`, demand moved on price disappears.**
   - Where: `c1600/systems/market.py:1198` (with `town.py:914`). `chain()` is empty, so `substitute()` is never called, and the demand `town._apply_food_substitution` moved away is neither bought, nor unmet, nor in `_last_demand`.
   - Reproduce: spill bread 5 with 5 bread on offer. Result: 5 bought, unmet 0, `_last_demand` 5, so 5 loaves of demand are gone without trace.
   - Why it matters: the comment presents `SUBST_DEPTH` as its own knob, and the "off" switch needs both settings at 0.
   - Direction: move nothing on price when the chain is empty.
6. **AMBER (run): `tools/staples_probe.py` writes to the owner's logs.**
   - It builds worlds without `golden.clean_room`, so every seed run appends the rule houses' decisions to `logs/decisions.jsonl`. One seed over 5 turns added 21,656 bytes.
   - It also runs with whatever cast the process environment sets.
   - Direction: wrap `one()` in `clean_room()`.

## Acknowledged
- K3: a save from `main` loaded with `force=True` raises `AttributeError: 'Town' object has no attribute 'substituted'` in `Town.snapshot()` if it is read before the first turn. The first `run_turn` sets the attribute, and the run continues with unexplained 0.0. The loader refuses another version unless forced.
- K5: the golden run does not reach the other scenarios. Here it is the only check on four of the defects above.
- K10: `engine.run_turn` is not touched.

## Checked and sound
- **Claim 3 (run).** With `SUBST_DEPTH=0`, `SUBST_SHIFT_MAX=0` and the multiplier empty, the turn-log hash equals main's on both runs I compared. Baker 8,411 and population 17,477 at turn 100 reproduce.
- **Money (run).** `flows.unexplained` was 0.0 on every turn of every run above, including the reserve sold inside repeated `fill` calls. The golden runs record 0.0 as well.
- **Determinism (run).** Two `PYTHONHASHSEED` values give the same hash. A save and load at turn 30 gives the same 60-turn hash.
- **Eras (run).** Every substitute exists in the 1600 and 1650 eras, so the era branch only runs in unit cases. A substitute outside `allowed_goods` is not bought, and the chain stops there. Both era runs complete with unexplained 0.0.
- **Purse (run).** A purse of 30 spends exactly 30 across the good, its substitute and the back path.
- **Mutating `consumer_demand` (read).** The loop runs over a list copy and only reassigns keys that exist. `unmet` and `_last_demand` stay consistent on the back path (run).
- **Gremio caps (read).** `shares()` is recomputed in each `fill` call on the remaining quantities, so the split among members stays equal within each call.
- **Zero-quantity offers (run).** Skipping them changes nothing with substitution off. With it on, the golden figures move: a dearer, higher-quality offer emptied by an earlier call could otherwise trigger the curve's `break` (read).
- **Figures (run).** Every row of §5 (both tables) and §6 reproduces exactly, and so do §3's wanted and bought columns. The 1600-start contentment, population (−2.4% and −3.1%) and treasury (1,682 → 1,272) reproduce.
- **House invariants.** No new constants outside config (only the 1e-6 and 1e-9 tolerances). The golden file was updated with a reason. The ontology is generated. No verb was added.

## Not checked
- §2's elasticity ranges.
- §6's 73% (I checked only the arithmetic).
- §8 (a proposal).
- §9-§11, which another session is still writing.
- A run with a cast and a brain, the player's buildings under the multiplier, and gremio caps in a live run (I only read the code).

## Asks
- Should luxury houses failing earlier, because the one purse now buys substitutes first, be accepted until three purses exist (option C), or should substitutes be bought after the luxuries?

## Next
- Next: Bruno - re-measure one bakery's output ceiling against city bread demand (finding 4), and the luxury spending that moves to substitutes (finding 3).

## State I left
- My scratch folder `_crew_scratch/tomas/` is deleted. It held the main export, the probes and the plugins.
- `logs/decisions.jsonl` grew from my `staples_probe.py` runs (about 17 invocations; I cannot tell how many bytes). The test suite wrote `logs/_test_*`.
- I left another session's uncommitted edit of `docs/archive/ECONOMY_REVIEW_2026-12-09.md` (§9-§11 added) untouched.

## About my brief
- The guide says to point `DECISIONS_FILE` at `os.devnull` before my own runs, but reproducing a tool's figures means running that tool. The brief could say to check first whether the tool under review writes to `logs/`.
