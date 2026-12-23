# c16-qa — revocation for cause, branch `licence-revoke` — 2026-12-22
**Status:** AMBER — the money holds and a save mid-run repeats exactly. But a save from older code, loaded with force, crashes the first time the Crown takes a building; the tests miss 9 of 22 defects I put back, among them the price going to the old house instead of the Real Caja; and one unpaid fine answers any number of licence revocations, which the journal says it does not.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (first command 15:31, last 15:50).
**Looked at:** commit 5be5f90 on `licence-revoke` (one commit on origin/main 4c5f5c6); working tree clean.

## Bottom line
Fix findings 1 and 2 before the pull request: give `this_turn` defaults for the two new counts and answer the cause after the building is cried, and add tests for the Real Caja's figure, the rate gate, the work, ruin and one-a-turn filters, and standing orders and workers. Findings 3 to 6 are behaviour that only Daniel can rule on (see Asks). Finding 7 is a figure in the journal that needs its roster named.

## What I ran
Interpreter: the one the caller named. Scratch: `_crew_scratch/tomas/`, pytest `--basetemp=logs/pt_tomas -p no:cacheprovider`.
- `tools/build_ontology.py --check`: up to date. `ruff check --no-cache .` in the game image, worktree mounted read-only: all passed (ruff is not installed locally).
- `tools/test_fast.py --all` (container, 520 s): 1310 passed, 4 skipped, 1 failed. The failure is `tests/agents/test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`: the container has no `.git`. The test passes locally on this branch, so the cause is the environment, not the change.
- Reverse order: `tests/core` and `tests/whole` test files in reverse name order, `test_fast.py --workers 1` (178 s): 923 passed, 3 skipped.
- `tests/core/test_crown_revoke.py` alone: 17 passed, 7.5 s.
- `tools/golden.py`: "golden run unchanged".
- Probes (scripts in scratch, all rule-driven, `DECISIONS_FILE` set to the null device):
  - money: cartagena_1600 s1700 (6 houses) and default s42 (8 houses), each fined 20,000 at turn 4, run 24 to 30 turns;
  - save at turn 11 with two Crown remates open, then a load under another `PYTHONHASHSEED` (1 against 7);
  - a save written by the old commit (`git archive 4c5f5c6`), loaded with force;
  - an unsold Crown remate cried again, with the old owner bidding;
  - one cause answering several revocations; preview against apply;
  - the briefing's size, old tree against new (cartagena_1600 s1700, 24 turns, the test's cast);
  - the Crown's fines re-counted, 150 turns, seeds 1700, 42 and 9, on three start and roster pairs;
  - 22 defects put back in memory one at a time by a pytest plugin, each against the new test file.

## Findings
1. **A save from older code, loaded with force, crashes on the Crown's first take, half done** (run). `c1600/systems/censos.py:356` `self.this_turn["crown_taken"] += 1`, and the same at `:398` for `crown_sold`. A save's `this_turn` holds the keys of the code that wrote it, and it is not reset until the end-of-turn snapshot. Reproduce: save at turn 4 with 4c5f5c6 (cartagena_1600, s1700), then on 5be5f90 call `worldstate.load(path, force=True)`, give Compañía de Algodón a 400 fine due 6 turns back, and call `run_turn()`. The result is `KeyError: 'crown_taken'` from `rule_governor`, `_revoke_building`, `cry_for_crown`. By then `answer_cause` (`agent_actions.py:3191`) has closed the fines and the building has left its house into a remate, and the grant, `book.act` and `_drop_orders` never ran. This breaks the claim that a book saved before E83 is handled. The path is reachable: `tools/agent_cases.py:172` force-loads old runs, and so does `SimEngine.load(force=True)`. Direction: read the two counts with a default (or fill a stale `this_turn` from `_blank()`), and answer the cause after the cry succeeds.
2. **The tests pass with 9 of 22 defects back in, the ruling's own among them** (run). Plugin `_crew_scratch/tomas/defect_plugin.py`, loaded with `-p defect_plugin` (`DEFECT=<name>`), rewrites one function in memory. These defects survived all 17 tests:
   - **`price_to_old_owner`**: `_sell` pays the old house instead of `sim.governor.treasury`. `test_the_crown_keeps_the_whole_price...` (`tests/core/test_crown_revoke.py:118`) checks the `crown_sold` and `to_owners` counters and the flows, but never the treasury or the old house's gold after the sale.
   - **`pick_open_work`, `pick_razed`, `pick_player`**: the three `_crown_pick` filters (`agent_actions.py:3166`) have no test.
   - **`rule_no_break`**: "one a turn" (`:3311`) is tested with one house only.
   - **`no_act`**: the rate gate, `GOV_ACTS_PER_TURN`, for REVOKE building has no test. The house rule asks for a test for each gate of a new verb. The legality gate (censos off, switch on) is also untested.
   - **`no_drop_orders`, `keep_workers`**: standing orders and hands are not tested.
   - **`spend_all`**: one revocation spending every open conviction; the test has one conviction only.
   - **`snapshot_no_seller`**: the snapshot's `seller` key.

   The other 13 were caught: no treasury, cistern, pledged, a rule Governor acting on any cause, no spend, no clear, no wait, the wait off by one, the reach off by one, always the largest, the licence gate off, the Crown's text, and the switch. Direction: assert the treasury's rise and the old house's unchanged gold at the sale. Add one test each for open work and ruin, two houses overdue in one turn, the act count, two convictions, standing orders and workers.
3. **One unpaid fine answers any number of licence revocations; the journal says each revocation answers its cause** (run). `agent_actions.py:3045` spends a conviction but leaves the debt standing. Reproduce (`probe_cause.py`, cartagena_1600 s1700, turn 4): give Compañía de Algodón all three licences and a 400 fine 6 turns overdue, then REVOKE trade, industry and farm. All three apply in one turn, and REVOKE building applies the next turn. Two convictions answered two revocations and the third was refused, as claimed. `docs/core/ECONOMY_JOURNAL.md:1739`, "Each revocation answers its cause", is true for convictions only. Direction: rule on it (Ask 1), then make the code or the sentence match.
4. **A building with an open work is out of the Crown's reach for as long as the work stays open** (run). default s42, 8 houses fined at turn 4. Bodega Castillo's only building, a telar, took a repair at turn 12, before the one-a-turn queue reached the house. The repair was still open at turn 26, with 18,508 overdue all along and no revocation (`probe_bodega8.py`). Fined alone, the same house lost the telar at turn 10. A model house can open a repair to escape. Direction: the Crown takes the building with its work, or takes another building, or the rule says this is accepted.
5. **A house that loses its last building can never have one again** (run and read). FOUND refuses a house with no building of its own (`agent_actions.py:4146`), and the rule's remate bids skip it (`:4566`). cartagena_1600 s1700: all 6 fined houses had no building from turns 10 to 15 through turn 34. Under "smallest that covers, else largest", one unpaid fine ends a one-building house's production for good. Before this change only the convent's seizure could do that. Direction: Ask 3.
6. **The whole Crown debt is wiped, and the old house may buy its building back at the floor** (run). `politics.py:246`, `answer_cause(building=True)`, closes every Crown fine. In `probe_recry.py` (rule bids off) the old house had its 400 fine wiped and then won its own algodonal (appraisal 425) back for 232 on the second cry. In `probe_money.py`, 15,413 still owed was wiped for a 1,175 cacaotal. The rule bidders skip the old owner (`:4566`), but the BID gate does not, so a model house can do what a rule house will not. Direction: Ask 2.
7. **The journal's "6 to 9 fines a run" holds on the default roster, not on the 1586 start's roster** (run). `ECONOMY_JOURNAL.md:1736`. At the 1586 start, 150 turns, seeds 1700, 42 and 9:
   - default roster: 6, 8 and 9 fines;
   - cartagena_1600, the roster `play_server` gives the 1586 start: 1, 3 and 3;
   - cartagena_1600 and default at the 1600 start: 0 each.

   Every fine was paid, no conviction, and no Crown take. Direction: name the roster.
8. **Texts** (read; the first two seen in a run). The grant record `"edificio: <place>"` reads "the Governor REVOKED your edificio: algodonal" in the English briefing (`politics.py:339`) and "retira a X su edificio: algodonal" in the chronicle (`:443`). A BID on a closed Crown remate is refused in the convent's name (`censos.py:259`, `lender("El")`). Direction: a Crown wording for each.
9. **A preview overstates a second revocation on one cause** (run). `preview` of REVOKE building and then REVOKE industry on one conviction says both pass; applied, the second is refused, because dry runs do not spend the cause (`agent_actions.py:3188`). The rate gate was already blind in preview in the same way. Low.

## Acknowledged
- K3 and K11: a save is a pickle tied to its code. Finding 1 is about a forced load, which the code offers and a tool uses.
- K4: `_overrides` and the cast are module state. The change adds none.
- K5: the golden run cannot reach this. No rule run left a Crown fine unpaid in 9 runs of 150 turns, so the feature fires only in model play or when forced.

## Checked and sound
- **Money:** `flows.unexplained` was 0.0 on every turn through 7 takes, 7 Crown sales and an unsold re-cry, on cartagena_1600 s1700 and default s42. The price reaches the treasury, and nothing reaches the old house (`to_owners` 0, surplus 0).
- **Save and load:** saved at turn 11 with two Crown remates open and loaded under another hash seed: the turn hashes for turns 12 to 18 are identical. A book without `convictions` and a remate without `seller` are read correctly. `snapshot` gives `"convent"`.
- **The convent's remates:** `seller()` falls back to `lender()` and the convent's texts are unchanged. Golden unchanged; only `log.censos` leaves and chars move.
- **Gate order:** rate, then cause (standing), then remates off (legality), then no building (standing). The rate check before standing for GRANT and REVOKE is older code.
- **Conviction-only causes:** the rule Governor does not revoke for a conviction alone. Convictions are spent one at a time. Each lasts 8 turns.
- **Switch, parser and preview:** the switch off gives back the old REVOKE. GRANT building is refused, and the text form reads `edificio`. A preview changes nothing.
- **The Crown's choice of building:** cisterns and pledged buildings are refused. The player is not in `sim.agents`, so the Governor cannot name the player, as `docs/core/STATE.md` says.
- **The rule Governor:** one take a turn (turns 10 to 16 above). A house left with no building runs on, does not fail, and borrows.
- **Briefings:** the worst case (Compañía de Algodón, about 6,258 tokens) is unchanged. The Governor's own briefing grew about 28 tokens (3,599 to 3,627) and his schema about 3. The budgets are 10,000 and 1,550.
- **Documents:** the Crown's debt sources the journal lists match the four `_crown_fine` callers. The DECISIONS and STATE lines match the code.

## Not checked
- The spectator view and the 3D view showing a building with no house: CANNOT TELL, not run here.
- A model Governor live (no provider calls, by the guide's rule).
- A model Governor revoking from a bankrupt house: read only.
- Two engines interleaved in one process: read only; the change adds no module state.

## Asks
1. When the Governor revokes a licence for a fine unpaid 6 turns, does the fine stay a cause for more revocations (as built), or is it answered (spent, or cleared)?
2. "Crown keeps all": does it also mean every fine the house owes the Crown is wiped, whatever its size (as built)? And may the old house bid for its own building at the Crown's remate?
3. A house the Crown leaves with no building can never found or bid again under the rule. Keep that, or let it found again?
4. The 6-turn wait for a model Governor's debt cause is the author's choice: confirm it, or let a model Governor act at once?

## Next
- Next: Danilo - E38 says "the Governor can revoke a licence, and the building then passes to the Crown"; the code built two separate REVOKE forms: a licence revocation leaves the building, and a building revocation leaves the licence.
- Next: Bruno - the Real Caja's rise from a Crown remate sale (`censos.turn.crown_sold`) against the Governor's income lines in the turn log and the run report.

## State I left
- Scratch `_crew_scratch/tomas/` (scripts, an exported old tree, three `.world` saves) and `logs/pt_tomas/` deleted at the end.
- Containers from `test_fast.py` are removed by the tool. No other file was written.
- Seen and left: the author's scratch scripts in `logs/` (`_checks.py`, `_crown_causes.py`, `_e1.py` and others).

## About my brief
- The guide puts scratch in `_crew_scratch/<name>/`; the caller said `logs/`. I used the guide's folder and the caller's basetemp, both git-ignored.
- `ruff` is not in the interpreter the caller named; the game image has it, so I ran it there, read-only.
