# c16-librarian — baseline: are the documents true and current? — 2026-12-03
**Status:** RED — `CLAUDE.md` points a session at two things that do not exist and denies live runs that are on record, and the map says the repository has only `main`; all are text fixes, none touches a run.
**Looked at:** commit 5b2e254 on `crew` (= `origin/crew`); working tree clean except one untracked note by another agent (`docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md`). First run: a baseline.

## Bottom line
The documents written today are mostly true: every figure in `docs/project/FOUNDATION_PLAN.md` that can be re-counted is right, and the corrections of commit 5709b6a are confirmed. The false lines are older ones in `CLAUDE.md` (5 lines) and `docs/README.md` (the branch note, three misplaced rows, eleven files with no status row), plus one false line in Sofia's brief. `docs/project/FOUNDATION_PLAN.md` says step 4 is not started while `docs/project/CREW.md` says the crew is part of step 4.

## Findings
"run" = confirmed by a command today; "read" = read in code or git.

| # | file:line | Says | Is (evidence) | Replacement |
|---|---|---|---|---|
| 1 | `CLAUDE.md:111` | "inheritance runs in `start_server()`" | No `start_server` anywhere; no inheritance code in `play_server.py`. The player is added in the `__main__` block, `play_server.py:5693-5721` (`_sim.add_player`). run: `grep -rn "start_server" --include=*.py .` returns nothing | "Server needs `--player "Name"` for player mode; the player is added in the `__main__` block of `play_server.py` (`_sim.add_player`)." |
| 2 | `CLAUDE.md:88` | `TILE_SPRITES` / `ZONE_BUILDING_SPRITE` "duplicated in `play_server.py` and `spectate.html`" | Only in `play_server.py:2426,2438`. `static/spectate.html` has neither; it loads sprites from the served metadata (`spectate.html:188`). run: grep | "…lives in `TILE_SPRITES` / `ZONE_BUILDING_SPRITE` in `play_server.py` (game UI only). The stream view takes its sprites from `studio/world.json` and `static/buildings.json`; see `studio/README.md`." |
| 3 | `CLAUDE.md:81` | "Not yet verified against a live API — only the offline path and the parser have been exercised" | Live runs are recorded: `docs/agents/AGENT_SYSTEM_DESIGN.md` §14, §23, §25, §27-29 (grok); `docs/agents/TOKEN_ECONOMY.md:9,16` (71 runs, about 50.8 USD). read | "Live runs with xAI are recorded in `docs/agents/AGENT_SYSTEM_DESIGN.md` (§14, §23-29). Which other providers have been run live is not recorded." |
| 4 | `docs/README.md:37` | "The repository has only `main`; all work has gone there" | `origin` has `main`, `crew`, `foundation-step0`, `foundation-step1`, `foundation-step1-fixes`, `society-s1`. Pull requests 1 and 2 merged; 3 (`foundation-step1-fixes`) and 4 (`crew`) open; 5709b6a is not on `origin/main`. run: `git branch -a -vv`; GitHub API `pulls?state=all` | "The two workstream branches were never created. Since 2026-12-03 work goes to `main` by pull request from a branch (`foundation-*`, `crew`, `society-s1`)." |
| 5 | `docs/README.md:12-14` | Three rows (`POLITICS_DESIGN`, `SOCIETY_FAITH_INQUISITION`, `TOKEN_ECONOMY`) with three columns inside the two-column "Read in this order" table; line 13: "Proposal 2026-12-02; nothing built" | Rows belong in "What each document is". `docs/core/SOCIETY_FAITH_INQUISITION.md:3` says "Step 1 built (S0, F1-F3, F6; §9)"; `tests/test_guardrails.py` has 9 tests; commit bff2d69. run + read | Move the three rows to the second table; status for the second: "Proposal 2026-12-02; step 1 built (S0, F1-F3, F6); S1 on branch `society-s1`, not merged". |
| 6 | `docs/README.md:24-35` | "lists every document" (`CLAUDE.md:14`) | No status row for: `CREW.md` and `DECISIONS.md` (both named only in the read-order table, lines 19-20), `docs/archive/reviews/`, `crew/GUIDE.md` (named at line 19), `crew/ACKNOWLEDGED.md` (not named at all), the seven files in `.claude/agents/`, `studio/ontology.json`. read | Add a row for each, with status: "written 2026-12-03" (CREW, GUIDE, briefs), "proposed 2026-12-03, not yet read by Daniel" (ACKNOWLEDGED, DECISIONS), "generated; never edited by hand" (ontology). |
| 7 | `CLAUDE.md:78` | Lists 10 house verbs and 4 Governor verbs as what `ACTION` accepts | `agent_actions.VERBS` has 40 (adds OFFER, ACCEPT, REJECT, SAY, SPY, GIFT, REPAY, DEMAND, FORGIVE, GRANT, REVOKE, SEIZE, FINE, PARDON, DISMISS, SMUGGLE, DENOUNCE, INQUIRE, STAND, VOTE, TASA, BREAK, NOMINATE, AYE, NAY, VETO). run: `len(agent_actions.VERBS)` | Keep the examples, add: "the full table has 40 verbs (2026-12-03): `agent_actions.VERBS`, listed in `studio/ontology.json` under `order_verbs`". |
| 8 | `docs/project/FOUNDATION_PLAN.md:3` | "steps 2-6 not started" | Step 4 is begun: seven briefs committed in 07d73e6 on `crew` (pull request 4, open); `docs/project/CREW.md:3` says "Part of: step 4". Step 1's corrections are in pull request 3, open, not on `main`. read | "…step 1 merged (pull request 2); its corrections are on `foundation-step1-fixes` (pull request 3, open); step 4 begun on `crew` (seven review agents, pull request 4, open); steps 2, 3, 5, 6 not started". Same for `docs/README.md:32`. |
| 9 | `docs/project/FOUNDATION_PLAN.md:152-158` against `docs/project/CREW.md:9-17` | Step 4 names three roles: Simulation reviewer, Evaluator, Historian | The files in `.claude/agents/` are seven other roles; none is an evaluator or a historian. The code agrees with `CREW.md`. read | A dated line under step 4: "2026-12-03: built as seven agents, see `docs/project/CREW.md`. Tomas covers the simulation reviewer; the evaluator and the historian are not built." (Ask 1.) |
| 10 | `.claude/agents/c16-security.md:18` | "Score sheets `scriptoutputs/eval_*` ARE committed" | None is in git on any branch. run: `git ls-tree -r --name-only origin/main \| grep -c ^scriptoutputs/` = 0 (same for `crew`, `society-s1`, `foundation-step1-fixes`). `FOUNDATION_PLAN.md:67` says committing them is still to do | "Score sheets `scriptoutputs/eval_*` are kept by `.gitignore` and will be committed from Daniel's laptop (none is in git on 2026-12-03): when they are, read what they contain." `c16-versions.md:18` needs the same half-sentence. |
| 11 | `docs/project/FOUNDATION_PLAN.md:101` | "the tests wrote to `logs/`" … "Fixed, with tests" | `tests/test_sim.py:267` still points `DECISIONS_FILE` at `logs/_test_decisions.jsonl`; after today's test runs that file is 5.1 MB and `logs/cerebro_journal.txt` 8.9 MB. run: `ls -la logs/` after `pytest tests -q`. Several agents ran tests at the same time, so which run wrote which byte: CANNOT TELL | "the worldstate tests wrote to `logs/` (fixed); `tests/test_sim.py` still writes `logs/_test_decisions.jsonl`". |
| 12 | `crew/ACKNOWLEDGED.md:11` (K5) against `docs/project/FOUNDATION_PLAN.md:104` | K5 lists "the guild join rule" and says the list is in the plan | The plan's list has no guild join rule; `tools/golden.py` SCRIPT has `JOIN clothing`. Which is right: CANNOT TELL without an experiment | Make the two lists the same once Tomas says whether the join rule is reached. |
| 13 | `docs/project/FOUNDATION_PLAN.md:121` against `:110`, `crew/ACKNOWLEDGED.md:12`, `docs/agents/AGENTS_AND_WORLD.md:179,210` | "This closes A6" (first plan, kept for reference) | A6 is "save and load memory and session state… replay". The world saves; the brain's memory does not (plan line 110); `AGENTS_AND_WORLD.md:210` still says A6 "Not built". read | Plan: "This is the world half of A6". `AGENTS_AND_WORLD.md:210`: add "A6: the world saves and loads since 2026-12-03 (`worldstate.py`); the brain's memory does not". |
| 14 | `docs/agents/AGENTS_AND_WORLD.md:3`, `:9` | B10 "module built, not yet wired" | Same file `:59` and `:211` say "Built, wired and tested"; `tests/test_intel_wired.py` has 10 tests, all pass. run | Line 3: "…B10 built and wired". Line 9: "(built and wired 2026-12-02)". Leave the log heading at `:258`. |
| 15 | `docs/README.md:11` | `INTEL_AND_LIES.md` "(module built, wiring listed in §5)" | Wired (`README.md:29` says so itself) | "(built and wired 2026-12-02)" |
| 16 | `docs/README.md:30`, `docs/core/SOCIETY_FAITH_INQUISITION.md:173` | `INTEL_WIRING.patch`; "Wire intel (`INTEL_WIRING.patch`) before step 3" | Not in git, not in this clone; intel is wired | Drop the row from the map; in the society plan: "Intel is wired (2026-12-02)". |
| 17 | `CLAUDE.md:54` | Golden run: "the rule-driven city on two seeds as nine figures" | Also one scripted run with 15 orders and a cast of two, and three sizes for each of the 25 turn-log keys. run: read `tests/golden/rule_city.json` and `tools/golden.py` SCRIPT (4+6+5 orders) | "two rule runs and one scripted run with agent orders: nine headline figures each, and the size of every turn-log key" |
| 18 | `CLAUDE.md:119` | "`STRATA_SAVINGS_CAP_POOR = 400`" | `config.py:1136` is 20,000. The bullet is headed "before the fixes", so it is history, but it reads as the constant's value | Add "(400 then; 20,000 since the fixes)". |
| 19 | `CLAUDE.md:63` | "Requires `flask`, `flask-cors`, `pillow`, `matplotlib`" | `requirements.txt` also has `numpy` and `pytest`; the simulation and tests need only pytest | "See `requirements.txt`. The simulation, the brain and the tests need only `pytest`." |
| 20 | `docs/project/FOUNDATION_PLAN.md:112` | The cast, order table, alcabala rates and "the ledger in use… `_collect_module_state` lists them" | `worldstate.py:85-99` lists the order table, the cast, the player id counter and two alcabala values. The ledger is not listed there; it is put in use in `_apply_module_state` (`:116`) | "…`_collect_module_state` lists the first three and the player id counter; the ledger and the counters are put in use on load". |
| 21 | `docs/project/FOUNDATION_PLAN.md:111` | "about 95 KB a turn, 41 MB at turn 400" | run (saves at turn 20 and 40, seed 1700): `cartagena_1600` 89 KB a turn (36 MB at 400); `default` 125 KB a turn (50 MB) | Add "(`cartagena_1600`; the default roster of 56 houses is about 125 KB)". |
| 22 | `docs/project/FOUNDATION_PLAN.md:44-47` | 989 lines; six modules use `global`; "No CI, no `requirements.txt`, no committed `.claude/`" | All true at 25801f0, as line 7 says. Today: `run_turn` 990 lines, seven modules (`agents/merchant.py` added), and all three missing things exist on `crew` | A dated line under the table: "State on 2026-12-03 after steps 0, 1 and the crew: gap 4 closed except branch protection". |
| 23 | `studio/README.md:277` | "The MP3s are not in git (`static/music/` is untracked)" | Four are tracked since f718225. run: `git ls-files static/music` | A log line: add a dated correction below it, do not edit. |
| 24 | `docs/README.md:3`, `:27` | "Written 2026-12-02"; "Sections 1-9 are the state; 9-10 hold the dated log" | Last changed 2026-12-03 (5b2e254). Sections 1-8 are the state; 9 and 10 the log (`AGENTS_AND_WORLD.md:217,265`) | "Written 2026-12-02 · Last updated 2026-12-03"; "Sections 1-8 are the state; 9 and 10 hold the dated log". |
| 25 | `studio/README.md:3`, `docs/view/WORKSTREAM_ART.md:91` | `<Projects>\DGVP\studio` | A private path on another laptop, in a public repository; no session on this machine can open it | Daniel's call (Next: Sofia). |

### Proposals for Daniel (split, archive, status line)
- `studio/README.md` has no status line (783 lines; rules to line 113, then a log). Add `Status · Owner · Last updated`.
- `docs/view/WORKSTREAM_ART.md` and `docs/core/WORKSTREAM_ECONOMY_REVIEW.md` are "open" and name files that were never made (`tools/art/compile.py`, `tools/art/pack.py`, `build_buildings.py`, `static/CREDITS.md`, `docs/STREAMING.md`; `docs/CODE_REVIEW.md`, `docs/econ_baseline_2026-12.md`, `docs/econ_after.md`). Whether they are still wanted: CANNOT TELL. (Ask 3.)
- `docs/agents/AGENTS_AND_WORLD.md` is 382 lines; the map's own rule (`README.md:55`) moves its log out at about 400.
- `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` keeps its name (three documents cite it) though it predates the name pattern in `crew/GUIDE.md:35`.

## Acknowledged
- K7: `docs/agents/AGENT_SYSTEM_DESIGN.md:3` still says "Nothing here is built yet". Also names seven modules never made (`:48-54`).
- K8: branches `economy-review`, `art-pipeline` in both briefs and in `CLAUDE.md:17-18`.
- K1, K2: `play_server.py:5734` and `server.py:158` bind to the local machine; inside the limit.
- K3: no server file or tool imports `worldstate`; inside the limit.
- K4, K6: as the plan says. K5: see finding 12. K10: 990 / 5,734 / 2,418 lines; inside the limit.

## Checked and sound
- Tests (run): 137 pass in 37 s; by file 61, 16, 13, 11, 10, 9, 9, 8. `build_ontology.py --check`: up to date. The plan's "126" at 25801f0 = 137 less the 11 in `test_worldstate.py`.
- `FOUNDATION_PLAN.md` at 25801f0 (run): 110 commits; `run_turn` 989; `agent_actions.py` 2,805 lines, 177 calls; `build_html` 2,418; `play_server.py` 5,734; `studio/README.md` 783 lines, 60 commits; six `global` modules; five `to_dict`; 25 turn-log keys; 40 art reviews; no issues on GitHub; pull requests 1 and 2 merged without a merge commit. The 5709b6a corrections match the QA note line by line.
- Houses (run): 56 default, 39 `cartagena_1600`. 487 constants in `config.py`. Ontology: 25 keys, 62 turn steps, 16 books, 7 modules with outside state; its last four sections are named as `crew/GUIDE.md:15` says.
- Every path, function, constant, test and route named in the seven briefs, `CREW.md`, `GUIDE.md` and `ACKNOWLEDGED.md` exists, apart from finding 10. Models in `CREW.md` match the briefs. Code citations of document sections (design doc 5, 9, 15, 20, 22, 24, 26; `AGENTS_AND_WORLD.md` section 10) all land.
- `CLAUDE.md` Key Files, Running, URL parameters, provider order, speakers default, contracts and the other gotchas: names exist (read).

## Not checked
- `docs/project/DECISIONS.md` content (Danilo has it); only that the map names it (`README.md:20`: yes, with no status row).
- The body of the long documents beyond status lines and paths.
- "8 of 22 constants" and "2 of 12 cases": read in the QA note, not re-run. "71 runs, 51 USD": the sheets are not in git. Branch protection: the API needs a sign-in. `Games/el-cid-source/` (`CLAUDE.md:72`): outside the repository.
- Scratch: `_crew_scratch/laura/` held three scripts and two save files; deleted. No tracked file changed.

## Asks
1. Step 4: are the seven agents the roles the plan meant, or are the evaluator and the historian still to be made?
2. A6: closed by step 1, or open until the brain's memory is saved?
3. The two workstream briefs: still open, or superseded by `AGENTS_AND_WORLD.md` and `studio/README.md`?

## Next
- Next: Tomas - whether tests still write to `logs/` (finding 11) and whether the golden run reaches the guild join rule (finding 12).
- Next: Vera - re-state finding 8 once pull requests 3 and 4 merge.
- Next: Sofia - the private path in finding 25; brief line in finding 10.
- Next: Danilo - "A6" means two things (finding 13).

## About my brief
- `c16-librarian.md` has no `PowerShell` tool and `crew/GUIDE.md:9` names "a `.venv` in the repository root": this machine has none. The caller had to give the Python path and `-p no:cacheprovider`. The guide should say "the caller names the Python".
- `crew/GUIDE.md:6` says to delete `_crew_scratch/` when finished. Six agents shared it today; that would delete the others' work. It should say "your own subfolder, `_crew_scratch/<name>/`".
- Running the tests writes to `logs/` (finding 11), which the house rules do not mention; with several agents at once the files mix.
- My brief does not say how to find pull request state; I took the API address from Vera's brief and the caller. One line would do.
- "RED" in my brief fires on any `CLAUDE.md` line naming something that does not exist, so a one-word fix (finding 1) gives the same status as a wrong map. Worth a word on size.
- The brief says the map must list `studio/crew/` and `.claude/agents/`; it does not say `crew/`, which the map also misses.
- Item 3 asks for counts of "runs, costs": those live in `scriptoutputs/`, not in git, so they are always CANNOT TELL from a clone. Say so.
- The brief names one known stale header. `crew/ACKNOWLEDGED.md` already holds it (K7); the brief could just point there.
- This machine's own instruction file demands a `graphify` query before any search; this repository has no graph. I had to work that out.
