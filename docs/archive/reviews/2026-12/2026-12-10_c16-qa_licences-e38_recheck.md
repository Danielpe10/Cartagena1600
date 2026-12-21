# c16-qa — re-check of branch `licences-e38` after the QA fixes (827c3a9, 616597c) — 2026-12-10
**Status:** AMBER. Every code fix holds in the cases I ran and the off switch is exact. The journal entry still states things that are not true: its first evidence table no longer reproduces, and its sentence on the tax tier is wider than what was built. There are also two small gaps, one in a test and one in a config comment.
**Looked at:** commit 616597c on `licences-e38` (pull request 61), against `main` b4cedcf (the merge base; `main` has not moved). Working tree clean before and after.

## Bottom line
- **Merging with `RULE_FOUND_ON` off is safe for runs.**
  - Six rule-only turn-log hashes are the same as main's.
  - The golden run is unchanged.
  - Both committed scorecards reproduce on 616597c.
  - No money goes unexplained in any run, including the new abandon notice.
- **Before merge, correct two things in `docs/core/ECONOMY_JOURNAL.md`** (findings 1 and 2):
  - The `staples_probe --found 10` table is a run of b93fbd7. Every entrant in it is a farm-only house, so the tier fix changed every figure in its second column.
  - "A house's alcabala tier follows its licences" holds for FOUND only.
- The rest can wait. The rule still re-founds a trade the turn after the first works serves, but it stays off.

## Earlier findings (note `2026-12-10_c16-qa_licences-e38.md`)
| # | Then | Now | How I know |
|---|---|---|---|
| 1 | A briefing with FOUND lines was over budget (9,022) | **Fixed** | Run. Worst case with two FOUND lines: 8,961 of 9,000. The schema measures 1,442 of 1,450. The same case without FOUND lines: 8,942. Other casts: Charcutería La Salchicha with Cantera de Tierrabomba, 7,551 (7,511 without FOUND lines); Casa Aguirre with Arcillares del Pueblo, 8,219 (8,198). The longest FOUND line any trade can make (`secadero de quina`) is 3 characters longer than the test's line. The test catches the old defect: three long lines put back in memory fail it at 9,020. |
| 2 | The journal joined a 1600-start run to the 1586 runs | **Fixed**, except one clause (finding 4) | Run on b93fbd7. Seed 123: 14 foundings, 13 between turns 7 and 37; bakeries at 10, 25 and 37, smithies at 8, 20 and 32, salting works at 9, 21 and 33; 13 failed, 9 of them non-founders, and 4 of the 11 founders. Seed 1700: 10 foundings, turns 7 to 36; 7 failed, 6 non-founders, and 1 of the 9 founders; 53 buildings. The patient settings give 42 / 35 / 33 / 24 failed, with mean population from 21,498 to 22,556. All of these are as the journal says. |
| 3 | The rule re-founded a trade before the first works served | **Fixed in part**, as the journal says (see finding 3) | Run, 616597c, rule on, 200 turns, seeds 1700, 42 and 123: 0 of 40 foundings were made while a works of the same trade was being built (on b93fbd7: 4 of 10 on seed 1700, 6 of 14 on seed 123). |
| 4 | No test for the standing gate or for "already runs those works" | **Fixed** | Run. Each defect put back in memory fails its new test: standing gate removed; the "already runs" exclusion removed; the new "being built" check removed. |
| 5 | A farm-only house that founds a workshop sold free of alcabala | **Fixed for FOUND** | Run. Hacienda San Marcos goes from `{farm}` "farmer" to `{farm, industry}` "resident". It stays "resident" after a save and a load. The test fails when the recomputation is removed. Other routes: finding 2. |
| 6a | The gift's margin was written in the code | **Fixed** (`RULE_FOUND_GIFT_MARGIN`), with a floor nobody wrote down (finding 5) | Run |
| 6b | An abandoned founded work said "0 pesos perdidos" | **Fixed** | Run on seed 42, in real runs, not by calling `_abandon`. A stalled stone bakery: "1659 pesos perdidos" = 658.7 paid + the 1,000 fee, with `licence_fee` 1000.0. A house gone bankrupt: 1480 = 479.7 + 1,000. Unexplained money 0.0. The grant stays on the book, as the journal says. |
| 6c | FOUND's trades join the shared `where` list | **Still open**, as stated | Read: `agent_actions.py:3804` is unchanged |
| 6d | `orders_open` crashes for a Merchant | On main; not this change | — |

## What I ran
Interpreter: the one the caller named. `PYTHONUTF8=1`. Pytest with `-p no:cacheprovider --basetemp=_crew_scratch/tomas/pt/...`. City: `cartagena_1600` with the 1586 start, rule-only with a clean room (empty cast, decisions file sent to nowhere), unless marked otherwise.
- **Gate:**
  - `tools/build_ontology.py --check`: up to date.
  - `ruff check .`: clean.
  - `tools/golden.py`: unchanged.
  - Full suite: 573 passed in 270 s.
  - Test files in reverse order: 573 passed in 246 s.
  - `tests/test_licences.py` alone: 19 passed in 4 s.
- **The off switch:** I hashed the full turn logs of the branch and of `main` (exported with `git archive` into scratch). All six hashes are identical:
  - seeds 1700, 42 and 123, 200 turns;
  - seeds 42 and 1700, 120 turns, 1600 start;
  - seed 7 on the default roster, 120 turns.
  
  Those runs hold 12 abandoned works, all stretches of the wall (public works). None carries `licence_fee`, and their notices are identical to main's.
- **Scorecards on 616597c** (`econ_scorecard.py`, without `--write`):
  - Rule off: the body is identical to `eval_econ_licences-found.md` and to `eval_econ_class-purses.md`.
  - Rule on: the body is identical to `eval_econ_licences-rule-found-on.md` (made on 827c3a9). That gives 39 failed, 7 at turn 100, contentment 0.707, hands ÷ room 0.365 and population 22,937.
- **b93fbd7** (exported): the four rule-on scorecards of evidence 3, and a trace of each founding on seeds 123 and 1700.
- **Determinism, rule on, seed 1700:**
  - `PYTHONHASHSEED` 0 and 4242 give the same hash over turns 11 to 50.
  - A save at turn 10 (two new works open), loaded under `PYTHONHASHSEED` 7, gives the same hash too.
  - Unexplained money is 0.0 in all three.
- **Briefing budget:** a copy of the worst-case test that prints the measures, with three casts, FOUND lines on and off.
- **Mutation:** a pytest plugin that rewrites one function in memory. It was run over `test_licences.py`, and over the budget test in `test_sim.py`.
- **Probes:**
  - the tax tier on the FOUND, GRANT and REVOKE routes, and across a save and load;
  - a founded work abandoned for a stall and for a bankruptcy;
  - the gift margin at 1.0 and at 0.0;
  - `staples_probe.py --baker 3.5 --turns 100`, with and without `--found 10`, on 616597c and on b93fbd7.

## Findings
**1. The journal's first evidence table is a run of b93fbd7 and no longer reproduces.** Run. `docs/core/ECONOMY_JOURNAL.md:171-183`.
- The "No entry" column reproduces exactly. The "second bakery" column does not:

| `--found 10`, mean of 6 seeds | Journal (= b93fbd7, re-run) | 616597c |
|---|---|---|
| The baker's cash at the end | 6,818 | 7,055 |
| Bread's price | 9.35 | 12.15 |
| Flour basket / flour price | 0.21 / 4.78 | 0.17 / 3.18 |
| Population | 14,464 | 14,690 |
| Contentment | 0.613 | 0.611 |
| Houses failed, a seed | 0.33 | 0.17 |
| Loaves the entrant baked | 2,892 to 4,898 | 2,785 to 4,828 |
| The entrants' cash at the end | 15,157 to 31,338 | 16,548 to 36,003 |

- **Cause** (read, by elimination). The entrants are Cacao del Orinoco, Vega de Torquemada and Minas del Chocó, all `{farm}` "farmer" houses. Up to 827c3a9 they sold their bread free of alcabala. Of the code changed since b93fbd7, only the tier fix acts in this probe.
- **Breaks:** a statement in a document. The entry's "Change" section names 827c3a9; it does not say this table is older.
- **Direction:** re-run the probe and replace the column, or label the table b93fbd7.

**2. "A house's alcabala tier follows its licences" is true only for FOUND.** Run. The sentence is at `docs/core/ECONOMY_JOURNAL.md:163`. The routes that change licences without recomputing the tier are at `agent_actions.py:2873` (GRANT and REVOKE) and `:3294` (the Cabildo's trade licence).
- **GRANT:** the Governor gives a trade licence to Cañaveral de Ríos. It holds `{farm, trade}` and is still "farmer", so it is still exempt.
- **REVOKE:** the Governor takes "industry" from Hacienda San Marcos after it founded a bakery. It holds `{farm}` and is still "resident".
- The routes are older than this change; the sentence is new. A rule Governor grants a trade licence at favour 60, the same favour a founder buys.
- **Direction:** recompute the tier in one helper that every licence change calls, or narrow the sentence to FOUND.

**3. The rule now founds the same trade again the turn after the first works serves.** Run. `agent_actions.py:3820-3826`. The rule is off, so this is not a run-time fault.
- **Seed 1700:**
  - herrería served at turn 24 and was founded again at 25;
  - ahumadero served at 26, founded again at 27;
  - chacinería served at 28, founded again at 29.
- **Seed 42:**
  - molino de harina served at 28, founded again at 29;
  - panadería served at 33, founded again at 34;
  - saladero served at 33, founded again at 35;
  - pesquería served at 33, founded again at 36.
- The six-turn price average cannot yet see a maker that has only just started. Failures on the six seeds went from 42 to 39.
- The journal's "fixed in part" is accurate.
- **Direction:** also wait `RULE_FOUND_TURNS` turns after a founded works of that trade comes into service.

**4. Small statements in the journal.** Run.
- (a) Evidence 4 gives "18 tests" and "Full suite: 572 passed". At 616597c, the commit that also edited this entry, it is 19 and 573.
- (b) "Smokehouses at turns 12, 24 and 36, each founded before the one before it served" (line 204). On b93fbd7, seed 1700, the second smokehouse (turn 24) served at turn 30, and the third was founded at 36. So the clause holds for the second only. By the same trace the works took 13 to 21 turns to serve, not 15 to 21; my earlier note gave 15.
- (c) The Open list says the schema is at 1,443 of 1,450. With two FOUND lines it is 1,442.
- **Direction:** correct the three.

**5. `RULE_FOUND_GIFT_MARGIN` has a floor that is not written down.** Run. `config.py:587`, `agent_actions.py:3853`.
- The gift is sent as `GIFT El Gobernador {:.0f}`, so it is rounded.
- With the margin at 0.0 (seed 1700, rule on, 60 turns): 6 of 13 gifts were followed by FOUND refused, "su favor es 60 y pide 60". Casa Aguirre gave 46, then 5 and 5 on the next two turns, and lost each gift.
- At 1.0: 0 refused of 9.
- **Direction:** say in the comment that the margin must cover the rounding (at least 0.5), or round the gift up.

**6. No test guards "events of works without a licence are unchanged".** Run.
- A defect put back in memory that always adds `licence_fee` (0.0) to the event passes `test_obras.py`, `test_licences.py` and `test_worldstate.py` (97 passed).
- The claim holds in runs (the hashes above).
- **Direction:** in one of `test_obras.py`'s abandon tests, assert that the event has no `licence_fee` key.

## Acknowledged
- K4: the cast and the order table live in the module. I used a clean room.
- K5: the golden run does not reach these paths.
- K10: `run_turn`, `play_server` and `build_html` are not touched by this change.

## Checked and sound
- **The off switch:** six hashes, the golden run, the rule-off scorecard.
- **Money keeps its names:**
  - The abandon notice moves no money.
  - Unexplained money is 0.0 in every run: scorecards on and off, traces, abandon probes, save and load.
- **Determinism with the rule on:** across `PYTHONHASHSEED` and across a save and load.
- **The figures of evidence 2 and 3** and the b93fbd7 traces (except finding 4b).
- **The journal's Review table and Decision section** match the code. The E38 row in `DECISIONS.md` matches the code.

## Not checked
- Validation with `jsonschema` (not installed).
- A live model run.
- Two engines alive in one process: this change adds no module-level or class-level state (read).

## Asks
- Should the tax tier follow every licence change (GRANT, REVOKE, the Cabildo), or only a founding? The second is what is built.

## Next
- Next: Bruno - alcabala paid by houses that hold `{farm, trade}` against their sales of goods that are not raw, rule off, seed 1700. The two figures should agree with the tier.

## State I left
- I created `_crew_scratch/` (it did not exist) and worked in `_crew_scratch/tomas/`. I deleted both when done.
- The test suite wrote to `logs/_test_decisions.jsonl` and `logs/_test_runs/` (git-ignored), as it always does.
- `.ruff_cache/` was written by `ruff check` (git-ignored).
- `.pytest_cache/` (12:46) predates my test runs; I left it.

## About my brief
- Nothing new. The note of the first review asked for `--basetemp` in the guide's test command; the caller supplied it this time.
