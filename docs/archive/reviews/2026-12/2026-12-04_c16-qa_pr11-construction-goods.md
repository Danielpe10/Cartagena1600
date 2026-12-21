# c16-qa — Is PR #11 (construction-goods → main) fit to merge? Re-check after the fix — 2026-12-04
**Status:** AMBER — the five earlier findings are fixed and each new test fails when its defect is put back, but the depot's one budget goes to houses in roster order (an unstated rule that decides which house lives), and a document and a comment still give the pre-fix figures.
**Looked at:** commit df4497b on `construction-goods` (diff `139666e..df4497b`; 139666e is `main`, also the remote `main`, so the merge is a fast-forward); working tree clean apart from my scratch subfolder.

## Bottom line
Fit to merge: nothing is RED, the gate is green, money stays explained, and G1-G5 hold in every scenario I ran. Before or right after the merge, correct one line of `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md` and the step 0b comment in `engine.py` (N2). Daniel should decide how the depot shares its budget (N1, Ask 1). Today the houses at the end of the roster get what is left, and the Tejar's poverty comes from that order as much as from the 5% share.

## What I ran
Everything ran from the `construction-goods` worktree with the interpreter the caller named and `PYTHONUTF8=1`, the cast empty and the decisions file sent to `os.devnull` in my probes.
- `tools/build_ontology.py --check`: "ontology up to date".
- Full suite, `-p no:cacheprovider`: **144 passed** in 47 s. In reverse file order: **144 passed** in 81 s. `tests/test_construction.py` alone: **13 passed** in 3 s.
- `tools/golden.py`: "golden run unchanged" (cartagena_1600, seeds 1700 and 42, 40 turns).
- Pre-fix tree `0aed41e` exported with `git archive` into scratch, to run the same probes on it.
- Depot probe, new tree against the pre-fix tree: default 1700 and 42 (80 turns), cartagena_1600 1700 and 42 (100 turns), ciudad 1700 (80), frontier 1700 (80). It measures spend against the budget, reserve sales of depot goods to houses, unexplained money, house fates and builds. 12 runs.
- Roster-order probe: step 0b's loop over the houses reversed in memory (source patched at import, no file edited), cartagena_1600 1700 and 42 (100 turns), default 1700 (80). 6 runs.
- Mutation runs: a pytest plugin in scratch puts one defect back in memory per run. The defects: G1 reverted, G2 reverted, G3 reverted, the own-input skip dropped, the Governor checking only timber and brick, the Governor drawing only timber and brick, `settle_bankrupt` a no-op. Each ran against `tests/test_construction.py` plus the long-run debt test. 7 runs, about 6 s each.
- Determinism: the hash of the full turn logs for cartagena_1600 1700 and default 42 (40 turns), compared across a first engine, a second engine in the same process, and a save at turn 20 followed by a load, each under `PYTHONHASHSEED` 0 and 12345.
- The buy-order claim: Casa Aguirre's cloth bought with and without the order (cartagena_1600, 1700).

## Earlier findings (review of 2026-12-04, `construction-goods` at 0aed41e)
| # | Then | Now | Evidence (run) |
|---|---|---|---|
| G1 | The Calera buys the depot's piedra from the reserve and pays CAMPO | **Fixed** | Piedra sold from the reserve to houses: default 1700 / 42 (80 turns) 0 / 0, pre-fix 97.6 / 120.5. cartagena_1600 1700 / 42 (100 turns) 0 / 0, pre-fix 38.1 / 184.2. Put back, `test_houses_never_buy_the_depots_stock_from_the_reserve` fails. With G1 reverted and G3 kept, the leak appears only on the default roster (87.2 piedra from turn 54) and not on cartagena_1600 1700, so the test is right to run the default city |
| G2 | Ciudad spawns 49 houses | **Fixed** | ciudad 1700: 64 agents with the quarry, lime kiln, tile works, sawmill and brick kiln (pre-fix: 56 agents, depot spend 0 in 80 turns). Put back, the ciudad test fails |
| G3 | Depot limit per lot, not per turn | **Fixed** (the budget). The trim half of the old direction is still open, as the branch's own findings log says | `turn_log["depot"]` spent ≤ budget on all 280 turns of three runs. The largest spend against the share, pre-fix, was 4.53 times it (the commit says "~4.5x": true). Put back, `test_the_depot_spends_one_budget_per_turn` fails |
| G4 | No test for any new gate | **Fixed** | Each of four defects put back fails its test: the own-input skip dropped, the Governor ignoring piedra/cal/teja when checking (3 of 3 fail), the Governor drawing only timber and brick (3 of 3 fail), and G1/G2/G3 above |
| G5 | The long-run debt test passes vacuously | **Fixed** | Default 42: with `settle_bankrupt` a no-op the test fails on the open-loans assertion; `assert broke_borrowers` keeps it from going vacuous again |
| Nit | Buy-order bar `> 5` of 30 | **Fixed** | 38.8 bought against a need of 25 in 5 turns. Without the order: 15, all in the first 3 turns, so the old bar was met without the order (commit a4c9f14 is right) |
| Nit | cal, teja in `DUAL_GOODS` | **Fixed** | Removed (the set is still read by nothing) |
| Nit | Two sources for the bill of materials | **Changed** | Guarded by `test_every_tier_has_its_own_bill_of_materials` instead of dropping the fields. `timber_required` / `brick_required` are now read only by the build message's material note, which never prints (`governor.py:898-903`, `material_cost` is always 0). That note was dead before this branch |

## Findings
### N1. AMBER (run). The depot's one budget goes to houses in roster order; the houses at the tail get what is left
- `engine.py:1784` (`for agent in self.agents:` in step 0b), since 84c4f19 shares one budget across all lots. The three new houses are the last entries of `_DEFAULT_ROSTER` (`engine.py:287-294`).
- Seen, cartagena_1600 seed 1700, 100 turns (depot revenue by house, PoE):
  - roster order: Aserradero 4,826, Horno 3,519, Cantera 1,983, Calera 1,095, Tejar 702. Calera and Tejar end with 20 gold each.
  - the same loop reversed, in memory: Tejar 6,342, Calera 4,364, Horno 1,881, Cantera 1,337, Aserradero 198. The Aserradero ends at −36.8 gold, the Tejar at 1,630 and the Calera at 1,493, and housing is deferred 46 times for timber and brick (0 times in roster order).
  - default 1700, 80 turns: the Tejar ends with 142 gold in roster order and 2,889 reversed.
- The share is spent first on the goods of the houses near the head of the roster, and the reserve trim (regen × 6) discards most of them: on cartagena_1600 1700 the depot bought 804 cut_timber and housing used 96 (12 Casas Comunes × 8).
- What it breaks: no rule says who the depot pays. A house's place in the roster decides it, so the contracts branch adding or reordering houses will move the treasury's money without saying so. The 5% share (Daniel's decision) is not in question here; who receives it is.
- Reproduce: run step 0b with `for agent in list(reversed(self.agents)):` patched into `SimEngine.run_turn`'s source in memory, and add up the DEPOT events by house.
- Direction: state the rule. For example, split the budget across the goods (or by each good's gap to its cap), or rotate the starting house; or write in the comment that roster order is the priority.

### N2. AMBER (run). A document and a comment give the figures from before G3
- `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md:368` says that on cartagena_1600 over 100 turns "the depot spends ~22,000 PoE", that the treasury ends "~2,000-3,900", and that the spending "keeps the seven construction houses solvent". `engine.py:1776-1778` says the depot "keeps the Aserradero, Horno de Ladrillo, Cantera, Calera and Tejar solvent".
- On df4497b (100 turns, seeds 1700 / 42), the depot spends 12,126 / 14,090 PoE and the treasury ends at 7,808 / 6,447. The Calera and the Tejar end seed 1700 with 20 gold. On frontier 1700 the Horno fails at turn 78 and the Tejar at turn 80 (with G3 reverted, neither fails in 80 turns). The document's figures are right for 0aed41e: 21,931 / 21,950 PoE and a treasury of 2,106 / 3,886.
- Reproduce: sum the "total … PoE" of every DEPOT event over 100 turns of `SimEngine(seed=1700, scenario="cartagena_1600")` (and seed 42), then read `e.governor.treasury`.
- Direction: add a dated line to that entry with the figures after G3, and soften the comment.

## Acknowledged
- K10: this PR grows `engine.run_turn` from 989 to 998 lines, all in step 0b (one budget, the own-input skip). The reason is given in 05c444d and 84c4f19, so this is inside the limit. `play_server.py` and `export_html.py` grow by one line each, for labels (reason given in bc610b2).
- K5: the golden run is cartagena_1600 only. G1's leak does not appear there on seed 1700, but the G1 test runs the default city.
- K4: every probe used one world with an empty cast per process.

## Checked and sound
- Money: worst `unexplained` per turn in every run was ≤ 0.1 (pre-fix ≤ 0.2), well under E9's 1.0.
- Determinism: the full turn-log hash is identical across the first engine, a second engine in the same process, and save at turn 20 then load. It is the same under `PYTHONHASHSEED` 0 and 12345 (cartagena_1600 1700: `caabf9cd…`; default 42: `cf72575a…`). `turn_log["depot"]` is present on every turn and is additive.
- Claims in the commit messages: G1 "0 from the reserve, was 97.6" (true). G3 "~4.5x" (4.53). a4c9f14 "bought 38.8 against a need of 25 … the house rule alone buys 15" (true). d7e3bd7 "on cartagena_1600 seed 42 no house fails in 80 turns" (none in 100), and "Skipping settle_bankrupt now fails it" (true). df4497b "Unexplained money <= 0.1" (true). The roster counts on main are 54 and 19 against 49 and 19 ("the roster had grown to 54": true).
- The config comment on `TOWN_DEPOT_TREASURY_SHARE` matches the code. No new magic number, verb or route. The order of the suite does not matter.
- What Daniel's decision (5% a turn) does, for the record and not as a finding. Depot spend is 12-16k PoE over 80-100 turns, and the treasury ends at 6.2-7.8k. The Tejar ends with 142 / 217 gold on default 1700 / 42 and 20 / 169 on cartagena_1600 1700 / 42. On frontier it fails at turn 80.

## Not checked
- The GitHub check: I took the caller's word that pytest passed on df4497b and did not query the API.
- The 1586 start, the player's paths and the brain: none is touched by this PR beyond labels.
- `play_server.py` was not run (labels only).

## Asks
1. How should the depot share its one budget a turn? (a) Roster order, as today: a house's place decides its income. (b) Split by good, or in proportion to each good's gap to its cap. (c) Rotate the starting house each turn.
2. Your decision says the Tejar is left "nearly broke". On cartagena_1600 seed 1700 the Calera also ends with 20 gold, and on frontier the Tejar and the Horno fail. Does the decision cover these, or should the contracts branch be asked to fix them before merging?

## Next
- Next: Laura - `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md:368` against today's depot figures (N2).

## State I left
- Scratch subfolder `_crew_scratch/tomas_pr11/` deleted. On `construction-goods`, `_crew_scratch/` is not git-ignored, so it showed as untracked while I worked. I left the empty `_crew_scratch/` folder itself in place.
- The test runs appended to `logs/` in the construction worktree (git-ignored): `decisions.jsonl` (about 0.5 MB for each run of `tests/test_construction.py`, which does not redirect the decisions file, like several older test files), `_test_decisions.jsonl` and `cerebro_journal.txt`. My own probes wrote nothing there.
- I did not use `git merge-tree`. The construction worktree is clean after the scratch was deleted. In the crew worktree, two other notes of today are untracked beside mine (`2026-12-04_c16-definitions_construction-terms.md` and `2026-12-04_c16-qa_pr12-construction-works.md`); they belong to other sessions, and I left them as they were.

## About my brief
- The guide's `clean_room` is in `tools/golden.py` only on `crew`; it is not on `main` or on this branch. I did its three steps by hand.
- The ontology's last four sections (`engine_holds`, `turn_order`, `turn_log_keys`, `state_outside_the_engine`) exist only on `crew`. On this branch I could not check the new `turn_log["depot"]` key against them.
- `_crew_scratch/` is git-ignored only on `crew`. On any branch cut from `main`, a reviewer's scratch shows as untracked.
