# c16-qa — re-check of branch prologue-p3 after the fixes and rulings N18-N20 — 2026-12-13
**Status:** AMBER — all five claims held in every case tried and the four earlier findings are fixed, but the new money outflow (Seville repayments) and the hoard's reset have tests that pass with the code broken, and `Prologue.adopt` can silently build the wrong 1586 world.
**Looked at:** commit e995a61 on `prologue-p3` (two commits on main d768dd9), in its worktree; working tree clean.

## Bottom line
The ordinary game is unchanged, the reset is still exact, unexplained money is 0.0 in every turn tried, and no house fails at 800/2,400 with the cargo (12 seeds, 40 turns; 4 fail without it, as stated). Before the pull request: add a test that the Seville repayment is a named flow (finding 1), stop the hoard test clearing `town.hoard` by hand (finding 2), and make `adopt` keep or check the roster (finding 3). Findings 4-6 are small. Daniel may want to look at the two Asks: about 95% of the Seville debt is written off, and part of the cargo is shipped straight back out.

## What I ran
Interpreter: the one the caller named (Python 3.9.13). `PYTHONUTF8=1`. Probes ran clean-room by hand (empty cast unless stated, order table cleared, decisions file sent to `os.devnull`). Parent 0e3600e and main d768dd9 were exported with `git archive` into my scratch folder. "SAME" below means `START_1586_THIRDS` and `START_1586_SAME_FOR_ALL` on (ransom on).
- `tools/build_ontology.py --check`: up to date.
- `tests/test_prologue.py` + `tests/test_rescate.py` alone: 39 passed (73 s).
- Full suite: **3 failed, 603 passed** (41 min, sharing the machine with other runs). The 3 are the known ones: `test_golden_run_has_not_moved` and two `test_substitution` tests.
- Full suite with the test files in reverse order: **3 failed, 603 passed** (42 min), the same three tests. Nothing depends on order.
- `tools/golden.py` on the branch and on main: output byte for byte the same.
- Normal game, branch against parent against main, hash of every turn log: default/1700/14 turns; cartagena_1600/42 with THIRDS only/14; default/3 with a cast of two and `n_merchants=2`/12. All three trees identical.
- The 1586 world with purse 800 and `SEVILLA_1586_CARGO = {}` on the branch, against the parent with purse 800: cartagena_1600/1700/20 turns and default/42 with a cast/14 turns. Identical. So the cargo is the only change in the 1586 world besides the purse.
- Reset, each world in its own process, 10 turns after: Prologue → `finish()` against a direct SAME start. cartagena_1600 seeds 1700, 42, 5; default seed 7; seed 99 with `n_merchants=3`; seed 99 with a cast of two; seed 99 saved at P5, loaded, `Prologue.adopt`, finished; seed 99 under `PYTHONHASHSEED=123`. All identical to the direct start.
- A SAME world (1700) and a prologue (42) advanced turn by turn in one process: each identical to its run alone.
- Bankruptcy and money, SAME, cartagena_1600, 40 turns, seeds 1700, 42, 1-10: with the cargo 0 bankrupt; without it 4 (El Contrabandista on seeds 2, 3, 7, 10). Largest unexplained money in any turn of the 24 runs: 0.0.
- Hoarding: the prologue on seed 1700 with `PROLOGUE_HOARD` as built, with it empty, and with `NEEDS_DEMAND` on.
- Saves written by the parent's code (a prologue at P3, a SAME world at turn 3, a plain world at turn 3), loaded on the branch with `force=True` and run 12 turns.
- Defects put back in memory with a pytest plugin (`-p mutplug`) against the two test files. Caught (a test failed): marriage guard removed; hoard loop in `consumer_demand` removed; `stores` logged empty; `check_turn` a no-op; `first_election` ignored; `prologo.start` a no-op; Seville write-off never done; Seville lots with an upfront cost; Seville arrival moved to turn 5. **Not caught:** findings 1 and 2. My mutation of `adopt`'s guard broke on the decorator and proves nothing; by reading, the test's last `pytest.raises` covers it.

## Earlier findings (note `2026-12-13_c16-qa_prologue-p3.md`)
1. Marriage and probanza guard untested: **fixed** (run). `test_no_yearly_marriages_or_proofs_in_the_prologue` fails with the guard removed (`('boda', 8)` recorded).
2. `prologue.stores` showed a price nobody traded at: **fixed** (run). The price shock is gone (ruling N20); `stores` holds the turn's demand multipliers, which are what was done. A mutation that empties it is caught.
3. Nothing stopped a prologue world at the eve: **fixed** (run). A loaded prologue world from the parent's code, run on the branch, stops at P10 with `RuntimeError`; a direct `SimEngine(prologue=True)` does too (tested). `Prologue.adopt` exists. **Changed:** `adopt` brings a new gap, finding 3 below.
4. N12's wording: **fixed** (read). It now names the residencia and the Cabildo's grants, which I had found still counting.

## Findings
1. **No test sees whether a Seville repayment is a named flow** (run). `c1600/systems/rescate.py:218` (`ledger.outside(ledger.EXTERIOR, -pay, "Seville credit repaid")`). With that line replaced by `pass` in memory, all 39 tests in `test_prologue.py` and `test_rescate.py` pass; they are the only test files that turn SAME on, so no other test can see it either. The same mutation on cartagena_1600, seed 6, SAME, 40 turns gives 236.18 pieces of eight unexplained at turn 13, all of it that turn's repayment. `test_a_seville_repayment_leaves_the_city_after_the_ransom` checks `money_stock()`, which counts gold and not the ledger. Breaks: house invariant E9 is untested for the one new outflow. Direction: in a SAME run past the grace turns with a repayment, assert `turn_log["flows"]["unexplained"] < 1.0` (or the EXTERIOR entry).
2. **The hoard's reset on a quiet turn is untested** (run). `tests/test_prologue.py:91-94`: the test sets `town.hoard = {}` itself, then calls `prologo.step` on a quiet turn and checks `town.hoard == {}`. With `prologo.py:110` changed to `if hoard: sim.town.hoard = hoard` (the hoard is then never cleared), all 39 tests pass. In a run that defect makes P4's ×1.3 last through P5, P6's ×1.5 through P7, and P10's ×1.6 stay on the town after the prologue. Direction: drop the hand reset before the quiet step, or check `town._last_demand` at P5 of a real run against a run with `PROLOGUE_HOARD = {}`.
3. **`Prologue.adopt` without the original `engine_kwargs` builds a different 1586 world, with no error** (run). `c1600/sim/prologue.py:53-64` (`adopt`); the engine does not keep `n_merchants` or `n_agents`. A prologue built with `n_merchants=3` (seed 99, 44 houses), saved at P3, loaded and adopted without kwargs, finishes into a world of 46 houses: La Compañía Sevillana and Casa de los Genoveses are added. They never lived through the prologue, and they get a sea purse and a Seville cargo. The docstring tells the caller to pass the kwargs again, but the save does not carry them, so a host that resumes from a file cannot know them. Breaks: claim "the reset is still exact" for a loaded prologue. Today it bites only a non-default roster. Direction: keep the engine kwargs on the world (they are then in the save), or have `finish()` refuse when the new roster differs from the prologue's.
4. **After P7 the turn log names an election the world will never hold, and the rule houses canvass for it** (run). `c1600/systems/cabildo.py:78-83` with `first_election = 7`: `next_election` is 7 for P1-P6 and 11 for P7-P10. `check_turn` refuses turn 11. At P9 and P10, 12 rule houses STAND for that election (seeds 1700 and 42; `agent_actions.py:3410`). PROLOGUE §9 says "then a turn after the raid". But the 1586 world is a new world whose first election is its own turn 5, so "11" is true of no world. The claim that `next_election` is "true every turn" holds for P1-P6 only. Nothing reaches 1586 (the reset), and no host shows the prologue yet. Direction: in a prologue, no election and no canvass after `PROLOGUE_ELECTION_TURN` (or say in the doc that the field and the candidates are notional after P7). Next: Walter.
5. **The needs (N1) do not see the hoard** (read; NEEDS on, run without error). `c1600/systems/needs.py:58` builds `needs_asked` from `demand_mult` and prices only. `town.hoard` is applied at the end of `town.consumer_demand` (`town.py:1249-1252`), so with `NEEDS_DEMAND` on, a news turn's needs show no hoarding. Off today, and N1 only records. When the needs buy (N2), the rumours would stop raising demand without an error. Also read: the hoard multiplies demand after substitution, so the share of a store that turned to its substitute on price is not hoarded. Unmet hoarded flour and cured meat then seek grain and salted fish through the availability spill. On seed 1700 the effect is small: the only extra sale is about 5 units of cured meat at P8-P10. Direction: when N2 is built, carry `town.hoard` into `needs.asked`. Next: Danilo.
6. **A stale purse in the P1 paragraph** (read). `docs/world/PROLOGUE_1585.md:192` still says `START_1586_PURSE` is "provisional 1,200". It is 800 (`config.py:1270`). Direction: say 800 and point to N19.

## Acknowledged
- K10: `engine.run_turn` changes by one line net (`t = self._next_turn()`); the reason is given.
- K4: not met again in these probes (no cast leftovers compared).

## Checked and sound
- Claim 1 (ordinary game unchanged): see the hashes above. `town.hoard`, `sim.sevilla` and `first_election` are all read with `getattr`, so a world without them behaves as before.
- Claim 2 (reset exact): see above. The cargo's import lots are made in `rescate.start`, at the new world's creation, so a direct start and a finished prologue queue the same lots in the same order (sorted goods, merchants by id).
- Claim 3 (money): unexplained 0.0 in every turn of 24 runs. A repayment comes after the ransom and from the gain net of it (test, plus my runs). What the merchants re-export earns its money through the ordinary export path; that is new money from outside, but it is named.
- Claim 4: 0 bankrupt over 12 seeds with the cargo, 4 without. "Thrive" is not met, as stated (not re-measured).
- Old saves: the parent's saves load only with `force=True` (code version and config both differ), and then run. An old prologue world keeps its two elections (P5, P9) and stops at P10. An old SAME world runs without a Seville book. A plain world is unchanged.
- Hoarding with `NEEDS_DEMAND` on: the prologue runs, and its turn logs match those with NEEDS off on the fields I compared.
- Doc figures, re-counted: 58,747 at P10 (seed 1700); 44,800 = 41 × 800 + 5 × 2,400 (76%); 51,000 (87%); 61,200 (104%); 589 per merchant (`sevilla_cost`, 2,945.2 for five); 0 and 4 bankrupt.

## Not checked
- The "houses that grew" and "median house" columns of the PROLOGUE §9 table: the doc does not define worth closely enough to re-count.
- Python 3.12 (CI).
- A roster with a player added.

## Asks
- The Seville debt is almost all forgiven: over 40 turns the five houses repaid between 14 and 412 of 2,945 on the 12 seeds (0.5-14%). Is the cargo meant as a gift in practice (keep it), or should it be repaid (stricter terms or a later write-off)? **Answered by Daniel 2026-12-13: a gift is fine (ruling N21).**
- Part of the cargo goes straight back to sea: on seed 1700, turn 2, 24.4 of the 50 bolts of Seville cloth were loaded for Havana the same turn. About 2.8 of each merchant's 3 wine casks are still in its stockroom at turn 40 on 10 of 12 seeds. Should a merchant be allowed to re-export the Seville goods (it is accounted for either way)? **Answered by Daniel 2026-12-13: re-export allowed (ruling N22).**

## Next
- Next: Walter - trace `turn_log["cabildo"]["next_election"]` and the candidate list over P7-P10 of a prologue (finding 4).
- Next: Danilo - the needs (`needs.asked`) and the demand (`town.consumer_demand`) now differ on news turns of a prologue (finding 5).
- Next: Sofia - a prologue save carries no `engine_kwargs`, so `Prologue.adopt` cannot rebuild a non-default roster (finding 3).

## State I left
- Scratch folder `_crew_scratch/tomas/` emptied. The empty folder itself could not be removed: the stuck shell below has it as its working folder. It is git-ignored; delete it once that shell is gone.
- Test runs and probes wrote to the worktree's `logs/` (git-ignored); probes sent decisions to `os.devnull`. Temporary saves were written in the scratch folder only.
- A shell I started by mistake (a bare `python3 -` waiting on its input, task bq1g8cvu6) is still waiting in the background; it writes nothing.
- No files of others seen.

## About my brief
- The brief says to run the whole suite twice (in order and in reverse). On this laptop that is over an hour when both run at once, against about two minutes for the two changed test files. For a re-check, a rule like "reverse order only if the change touches state outside the engine" would save time.
