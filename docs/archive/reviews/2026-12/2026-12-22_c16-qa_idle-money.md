# c16-qa — idle money: rule founding on (E82) and FOUND held to the era — 2026-12-22
**Status:** RED — the gate fails on a1dc199: two core tests fail with founding on as built, and each passes with `RULE_FOUND_ON=False`.
**Level:** 3 (asked: 3; `c1600/sim/config.py`, `c1600/orders/agent_actions.py`, `tests/golden/`). **Round:** 1 on this topic. **Took:** about 35 min (11:49 to 12:24).
**Looked at:** branch `idle-money` at a1dc199 (c0b6e36, b1dd0c4, a1dc199 on main 33fe574). The tree was clean at a1dc199. The branch moved during the review: c0b6e36 (patient 12/24), then the era fix in the working tree, then a1dc199 (as built 6/12). Every figure below says which code it comes from; a figure without a label is from a1dc199.

## Bottom line
The claims hold. The era fix is right and its test catches the defect. The journal's figures reproduce exactly. Money stays explained (unexplained 0 in every run). Seeds, processes, a save and load, and a player do not change a run. The branch cannot merge yet: `test_agua`'s rain test and `test_politics`' debt test fail once founding starts at turn 7 (findings 1 and 2), and the PR check will fail on them. After that, correct the stamps on the scorecards and the E38 row (4, 5).

## What I ran
Interpreter: the one the caller named. `PYTHONUTF8=1`. Scratch went in `_crew_scratch/tomas/`. Pytest ran with `--basetemp` under `logs/`.
- **Gate on c0b6e36, one process per area, slow tests included.**
  - core: 4 failed, 808 passed (5 min). The four are those the author names: `test_sim` 1600 era, `test_contracts` player bakery, `test_licences` founded building, `test_staples_s4` casabería.
  - agents: 1 failed, 203 passed. `test_bake_off` sheet-folder failed because my basetemp was inside the repo. Environment.
  - view and whole: 2 and 4 failed. `flask` is not in this interpreter. Environment.
- **Gate on a1dc199, all of it, in the container** (`tools/test_fast.py --all`, 8.5 min): 4 failed, 1271 passed.
  - `test_agua` rain: finding 1.
  - `test_politics` debt: finding 2.
  - `test_doc_links`: the journal cites this note, which did not exist yet. Commit this note with the change.
  - `test_run_log` git state: the container has no `.git`. It passes in a local run.
  - An earlier container run of a half-edited tree (config at 12/24, test at 6/12) means nothing. I discarded it.
- **Reverse file order, core and agents, on a1dc199** (18 min): the same two failures, plus the basetemp one. No other test depends on order.
- **Ontology and lint:** `build_ontology.py --check` is up to date. `ruff` is not in this interpreter.
- **Golden run:**
  - At c0b6e36 and at a1dc199: "unchanged".
  - With `RULE_FOUND_ON=False` on the branch: 0 differences against main's `rule_city.json`. The golden run moves only because of the founding.
  - `PYTHONHASHSEED=77`: unchanged.
- **Scorecards** (`cartagena_1600`, 1586 start, 200 turns), run three ways: off, as built (explicit 6/12), and patient (explicit 12/24).
  - On c0b6e36: the journal's first table reproduced to the digit.
  - With the era fix: the 18 journal seeds plus seeds 21-56, so 54 seeds. Each scorecard took 20-40 s.
  - The 1600 start and the default roster, six seeds, 150 turns, off and on: the second table reproduced to the digit.
- **Probes on a1dc199:**
  - Player worlds: seed 1700 at the 1600 and 1586 starts, seed 42 on the default roster; 120 turns.
  - Save and load at turn 30 of 90: seed 1700 at the 1586 start, and seed 42 on the default roster.
  - Two engines in one process, against each run alone.
  - `PYTHONHASHSEED` 0 and 77.
  - `frontier` and `ciudad`, 80 turns.
  - Founding traces on seeds 1700 and 123, and a works-start and works-done trace on seed 1700.
- **The defect put back:** c0b6e36's `_found_what`, in memory, through a pytest plugin.
- **Old code beside new:** `git archive c0b6e36` into scratch, to count smithies.

## Findings
**1. RED — `test_agua.py:134` fails: a founded cistern misses the year's rain on the turn it is finished.** Run.
- **What happens:** seed 1700, 1600 start (the test's world). Minas del Chocó founds a cistern on turn 7, and it is finished at step 10 of turn 10 (`obras.py:366`, `_finish`). That is after `agua.py:164-165` gave every cistern the season and the year's rain at step 5c. So on turn 10 it carries `Aljibe`'s default of 1.0 against the book's 0.894.
- **Effect on a run:** none found. It caught 0 that turn, and the next turn's step 5c sets the rain before it catches. Only the test, and that turn's log line, see 1.0.
- **Why the author missed it:** with the patient settings the first founding came at turn 13, outside the test's 12 turns. On c0b6e36 this test passed.
- **Reproduce:** `pytest "tests/core/test_agua.py::test_the_years_rain_is_drawn_once_a_year_within_its_bounds_and_reaches_every_cistern"` fails. It passes with a plugin that sets `config.RULE_FOUND_ON = False` on import.
- **Breaks:** the gate.
- **Direction:** give a cistern its season and the year's rain when it is finished. Or have the test pass over a cistern finished this turn.

**2. RED — `test_politics.py:245` fails: on the default roster, seed 7, no borrowing house fails within 80 turns once founding is on.** Run.
- The test's premise is gone, and it says so itself ("the test checks nothing").
- It passes with founding off.
- **Breaks:** the gate.
- **Direction:** find a seed or world where a borrower fails with the rule on, as the test's comment has done three times before.

**3. AMBER — six committed scorecards name code that does not produce them.** Read the stamps, and ran the figures.
- `eval_econ_rule-found-on-now(.md, -12)` and `eval_econ_rule-found-patient(.md, -12)`:
  - They say commit `c0b6e36`, but they were measured with the era fix, before b1dd0c4 existed.
  - My patient runs with the fix match them to the digit. At c0b6e36 the patient figures were others (1.22/0.72 failures, the smithy in every run).
- `eval_econ_idle-1600-on.md` and `idle-default-on.md`:
  - They say `b1dd0c4` and have no "Set for these runs" line. b1dd0c4's defaults are 12/24.
  - Their figures are the as-built ones: at a1dc199 defaults I get 0.732 / 22,949 and 0.748 / 20,763, the same as the files.
- Someone who re-runs a stamp gets other numbers. The journal's text, "the two 'on' columns are with the era fix", is right.
- **Direction:** re-run them with `--write` at a1dc199, or add a line to each saying what code and settings produced it.

**4. AMBER — `docs/project/DECISIONS.md:53` (E38) still says "rule houses' founding is built and off (`RULE_FOUND_ON`)".** Read. It is false since a1dc199. **Direction:** point it to E82.

**5. AMBER (small) — QA 2026-12-10 recheck finding 3 is live now that the rule is on, and the journal does not cite it.** Run.
- **Seed 1700, 1586 start:**
  - A mill, a fishery, a bakery and a sausage works are founded at turns 8-11.
  - Four of the five founded works (the mill, fishery, bakery and sausage works) are finished at turn 26.
  - The same four trades are founded again at turns 27, 28, 29 and 30. The second works are finished one turn later (`BUILD_TURNS` is 1-4).
- The 12-turn cooldown never binds. What holds a trade back is the "being built" guard (`agent_actions.py:4153`) and the 6-turn price lag.
- On 54 seeds this costs no extra failures (see below).
- The journal's Open list says "repeat trades", but not the earlier finding or its direction: wait `RULE_FOUND_TURNS` after a founded works serves.
- **Direction:** cite it there, or build it.

**6. Low — `tests/golden/rule_city.json:434` keeps a history reason for a state that never reached main.** Read.
- The line reads "12 turns dear, 24-turn cooldown; the rule city founds from turn 13". Line 435 is the reason for the figures in the file.
- **Direction:** before merging, restore main's file and run `--update` once.

**7. Low — `tools/turn_fingerprint.py:12` is now stale.** Read.
- It says "every switch that is off by default turned on". Its `switches_on` world sets `RULE_FOUND_ON`, which is now the default.
- No world runs with founding off. That is harmless for a pure-move proof, but the docstring is stale.

## Acknowledged
- K4 (module state shared by worlds): two engines in one process gave the same hashes as each run alone.
- K5 (the golden run does not reach failed houses or the other scenarios): covered here by the scorecards and the probes.

## Checked and sound
- **The era fix (b1dd0c4):**
  - Run: with c0b6e36's `_found_what` back in memory, the new test fails; with the fix it passes; `test_licences.py` has 21 passing.
  - Run: on c0b6e36 code, the rule founded 1 to 3 smithies on each of the six usual seeds, at both settings.
  - Run: at a1dc199 there are none on seeds 1700 and 123.
  - Read: `default` has no era, so `in_era(..., None)` leaves it unchanged.
- **The journal's 18-seed table (as built and patient, with the fix):** reproduced.
  - As built: 0.72 failures (0.83 / 0.67); contentment 0.700 / 0.701; share 0.891 / 0.903; town 24,865 / 24,303; hands 0.216 / 0.226.
  - Patient: 1.17; 0.694 / 0.700; 0.920 / 0.911; 23,101 / 22,093.
  - "16 of 18 towns at 25,000 or close, the lowest 20,486": 16 at 24,400 or more, then 21,147 and 20,486.
- **The same comparison on 54 seeds, paired against off** (mean ± standard error):

| | Off | As built | Patient |
|---|---|---|---|
| Houses failed at the end, a run | 0.81 | 0.83 (+0.02 ± 0.11) | 0.87 (+0.06 ± 0.14) |
| Contentment from turn 50 | 0.686 | 0.702 (+0.016 ± 0.002) | 0.697 (+0.011 ± 0.002) |
| Houses' share of the money | 0.923 | 0.895 (−0.028 ± 0.004) | 0.914 (−0.009 ± 0.003) |
| Town at the end | 22,129 | 23,923 (+1,794 ± 345) | 22,847 (+718 ± 344) |

  - The journal's "failures within the seeds' noise; the town and the money's share are not" holds.
  - On the 36 new seeds alone, as built fails 0.89 against 0.81 off. So "0.72 against 0.83" is not a gain in failures.
  - The config comment's "patient ... did no better" holds.
- **The 1600 start and the default roster:** reproduced to the digit: 0.00 → 0.00 and 0.697 → 0.732; 3.83 → 3.00 and 0.718 → 0.748; towns, food and shares as written.
- **The golden headlines:**
  - Contentment 0.781 → 0.821, 0.774 → 0.843, and the scripted run 0.751 → 0.823.
  - The houses' money −2,438 and −6,092, the households' −804 and −1,558, as written.
- **"What is founded"** (seeds 1700 and 123, 1586 start, 200 turns): every turn, trade and count in the journal checks out.
  - Seed 1700: 20 foundings. La Casa Flamenca fails at 75 and El Armador Criollo at 136. Both are resident merchants that also fail with the rule off (at 134 and 138), but Flamenca fails 59 turns sooner with the rule on.
  - Seed 123: 26 foundings and no failure.
- **Money:** unexplained 0.0 on every turn of every run: 54 seeds × 3 settings, 12 six-seed runs, the player worlds, `frontier` and `ciudad`.
- **Same seed, same run:**
  - A save and load at turn 30 gives the same turn-log hashes as a straight run to turn 90. Foundings both before and after the save.
  - Two engines in one process match each run alone.
  - `PYTHONHASHSEED` 0 and 77 give the same hash.
- **The player's city:**
  - No founder holds a player's building, and the player is never a founder (`agent_actions.py` excludes both).
  - In the stream view (read: `spectate._building_sites`), a founded building takes its house's home site. Nothing in the map lays out buildings one by one.
- **What else reads the switch:**
  - `obras.rule_turn` (read).
  - The tests, which set it themselves (run).
  - The brain's briefing, which never mentions it (read).
  - Saves, which carry config and refuse a mismatch (read).
- **Invariants:** no new number outside config. `run_turn` does not grow. The ontology is not hand-edited.

## Not checked
- `ruff` and the view/whole tests that need `flask` were not run in this interpreter. The container ran them: they pass except as said above.
- GitHub's check: the branch is not pushed and has no pull request.
- The live server with a player through Flask: CANNOT TELL here. The engine-level player worlds ran.
- `tests/view/fixtures/view_1586_s1700.jsonl.gz` records a city without foundings. `test_view_drift` checks fields only, so it passes. Whether the fixture should be recorded again is for view.

## Asks
None. Daniel's change of answer ("On, as built") is recorded in E82 and the journal.

## Next
Next: Bruno - the treasury's licence fees in `governor` against the grants of the politics book, on one seed with founding on.

## State I left
- `_crew_scratch/tomas/` is deleted, including the c0b6e36 export.
- `logs/pt_tomas_*` are deleted.
- Two containers of `tools/test_fast.py` ran and removed themselves. A second `cartagena-game` container, not mine, was running beside them; I left it.
- No commit, branch or stash.
- This note is the only file I added.

## About my brief
- The branch changed twice under the review: settings and code, with figures re-run. The caller's messages said so, which made it workable. A frozen head before a level-3 review would save a round of runs.
- The guide's single-process suite is too slow here. `tools/test_fast.py --all` was the quickest way to the gate.
- My own `--basetemp` inside the repository makes `test_bake_off` fail. It is worth a line in the guide.
