# c16-qa — Is `land-construction` fit to merge into `main`? Re-check of the contracts note's findings 1-11, the merge of `main` (#15-#19), and money — 2026-12-05
**Status:** AMBER — the gate is green, money is explained to the cent in all 24 runs I tracked, and findings 1-11 are fixed or recorded. What is left: the merge dropped six reasons from the golden file's history, the hiring-cap reason among them, although the merge commit says that reason is recorded there; the code cites old ruling numbers; and the player's building purchase has no means gate.
**Looked at:** merge commit a3329e3 on `land-construction` (worktree `c16-land`): `2ac56e3` (construction-contracts) + `a45312f` (main). Fixes `9f8a656..2ac56e3` against my note on 9d2287c. Working tree clean at start and at end, apart from this note.

## Bottom line
Fit to merge once the golden history is put right. Restore the six construction-branch entries in `tests/golden/rule_city.json` and add a line saying what the merge moved (workers 385 → 332, 427 → 341, 346 → 294). That is a data edit through `tools/golden.py`; no figure changes. The other findings are documents (ruling ids E24/E25 → E32/E33, a stale A4 sentence) and one A4 gap that was already on `main` (finding 4). They can follow in the next change. The 1-89 PoE leak that `main` has with a player's farm is gone on this branch.

## What I ran
With the interpreter on the machine (Python 3.13; the caller named none and the machine has one), `PYTHONUTF8=1`. In probes the decisions file went to `os.devnull`, the cast and `agent_actions._overrides` were cleared, and no brain was built. `main` (a45312f) and the pre-merge head (2ac56e3) were exported with `git archive` into my scratch subfolder. "Start on" means `START_1586_THIRDS = True`.
- Gate: `tools/build_ontology.py --check` up to date (0.5 s). Full suite **329 passed** (110 s). Suite with the files in reverse order: 329 passed (113 s). `test_contracts` + `test_player_gates` + `test_guardrails` alone: 67 passed. `tools/golden.py`: unchanged. `ruff check .`: all checks passed.
- Merge: I ran `git merge-tree --write-tree 2ac56e3 a45312f` (a trial merge; it writes loose objects and moves no branch). Conflicts were only `tests/test_guardrails.py` and the golden file. The committed merge differs from the trial in those two files plus 2 lines of `studio/ontology.json` (the rebuild). Every file `main` added or changed for #15-#19 (`player_gates.py`, `tests/test_player_gates.py`, `tests/test_run_report.py`, the CI workflow, `requirements.txt`, `ruff.toml`, `docs/project/ARCHITECTURE.md`, `docs/project/DECISIONS.md`) is byte-identical to `main`. `server.py` is gone.
- Money: 24 runs of 100 turns. Both scenarios, seeds 1700 and 42, start off and on, each with no player, with a player's grain farm, and with four player buildings (grain farm, mill and finisher, textiles finisher; budget 200). The same farm runs on exported `main`, start off, 4 runs.
- Player buildings: paid-out, net, lowest cash and bankruptcy turn for the four buildings, 8 runs on head and 8 on 2ac56e3.
- The wall: `default` seeds 7, 2024, 1700, 42 and `cartagena_1600` seeds 1700, 42, start on, 100 turns. Each `default` seed also ran with the bar removed in memory.
- Mutation: 11 defects put back in memory one at a time by a pytest plugin (`-p`, nothing edited). Each ran against `test_contracts`, `test_obras` and the two briefing-bound tests of `test_sim` (100 tests, about 45 s each).
- Determinism: full-log hash under `PYTHONHASHSEED` 1 and 987, and a save and load at turn 45 (`default`, seed 7, start on, two player buildings, 70 turns, wall bars live): all three equal.
- The 1586 draw over seeds 1-40 on both rosters. `run_turn` and `play_server.py` lengths, counted with the parser and `wc`. The building route through Flask's test client.

## Earlier findings (2026-12-04 note on 9d2287c), re-checked
| # | Finding | Now | How I know |
|---|---|---|---|
| 1 | A player's building could only lose cash; half failed while showing a profit | **Fixed** (E33, cited as E25: finding 2) | run: the profitable buildings never fail (Panadería paid the player 1,103-2,444 on `cartagena_1600`). Failures now come only from a net loser, the textiles finisher: 4 of its 8 runs, at turns 75-92. Its net was negative in 7 of 8, with 194-365 paid out and the float run through. The old rule (sweep profits) put back fails 2 tests; no float fails 2; paying out during the works fails 4. One gap is left: the player has no way to top up the float (finding 3) |
| 2 | A failed wall contractor won the same stretch again | **Fixed** | run: no house failed one stretch twice in 6 start-on runs. With the bar removed in memory, `default` seed 7 again shows the Calera failing stretch 1 three times and the Aserradero failing stretch 2 twice, and seed 2024 the Calera failing stretch 4 twice. The test fails with the bar removed (1 test) |
| 3 | The hiring cap is a balance change for every chain | **Recorded** in the findings log (2ac56e3) | read. The golden history lost the hiring cap's reason in the merge (finding 1 below) |
| 4 | The briefing's bound was a sample | **Fixed** | run: every list is capped in config; the new worst-case test with every list overfull passes, and with every `BRIEFING_MAX_*` raised to 1000 2 tests fail. The budget went from 7,000 to 9,000 with no ruling (finding 5 below) |
| 5 | No test for `late` or for the retention | **Fixed** | run: `MURALLA_GRACE_TURNS = 10000` fails 1 test; `MURALLA_RETENTION_SHARE = 0` fails 1 |
| 6 | Tie rotation fair only when the tied bids are contiguous | **Fixed** | run: my earlier cases now give 40/40/40 for `[hi, a, b, c]` and for 20 higher bids before `a, b, player`; tied bids scattered through the book give 30 each over 120 turns. The old rotation put back fails 1 |
| 7 | E22 half built (stone share; wall dates) | **Fixed / dropped by Daniel** | run: seeds 1-40, stone is 41.6% / 43.1% of the drawn buildings and 64.0% / 71.0% of the razed (`cartagena_1600` / `default`), as the findings log says. 7b (wall dates) was dropped by Daniel (E31) |
| 8 | `cost * 1.15` outside config | **Fixed** | read: `MURALLA_BRIEFING_BID_MARKUP` (config.py:1124) |
| 9 | `run_turn` grew by 17 lines | **Fixed** | run: 1,009 lines after the merge (1,005 on 2ac56e3; 1,020 on `main`). A guardrail test holds it at 1,016 or fewer. `play_server.py` 5,673 lines (5,681 on `main`) |
| 10 | A work abandoned for "bankrupt" was not wound up | **Fixed** | run: putting back "wind up only after `stalled`" fails 1 test |
| 11 | BID is a verb the player cannot use (A4) | **Recorded, still open** | read: findings log line 484. That line is now stale (finding 2 below) |

## Findings
**1. The merge dropped six reasons from the golden history, and the merge commit says the hiring cap is recorded there. AMBER (golden invariant; false statement in a commit), run.** `tests/golden/rule_city.json` `history`.
- What I saw: 2ac56e3's golden file had 13 history entries. The merged file has `main`'s 8 plus one new entry. The construction branch's entries 7-12 are gone: wear (A), the wall by auction (D), the depot's rotating start, the sawmill fix with `Building.staffing_cap`, the market ties, and the QA-fixes entry.
- The merge commit says workers fell 385 → 332 "from the hiring cap recorded in the golden history (QA finding 3)". No entry in the merged history mentions hiring or `staffing`.
- The new entry ("land construction-contracts ... the construction economy and the rulings 1204 together") gives no figure. Against `main` the merge moves workers 385 → 332 (seed 1700), 427 → 341 (seed 42) and 346 → 294 (scripted).
- Reproduce: `git show 2ac56e3:tests/golden/rule_city.json` against `git show a3329e3:tests/golden/rule_city.json`; compare the `history` lists.
- Direction: put the six entries back in order before the merge line, and say in that line what moved and why.

**2. Ruling ids and an A4 sentence are wrong after the merge. AMBER (documents), read.**
- When the crew branch was merged, the register renumbered its rows (`docs/project/DECISIONS.md` line 9: "add 8 to an E"). The construction line still cites the old numbers:
  - "E25" for the working balance (`player.py:151`, `:688`, `:691`; `CLAUDE.md:98`; `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md:446`, `:464`; `tests/test_contracts.py:150`; `tests/test_obras.py:233`);
  - "E24" for the stone start (`config.py:1142`; findings log `:447`, `:453`; `tests/test_obras.py:706`).
- In the merged register, E25 is "Construction goods option B" and E24 is "the start spares only the producers of building materials". The rulings meant are E33 and E32.
- E29, E32 and E33 still say "In progress on `construction-contracts`", which is stale once this merges.
- The findings log at `:484` says "Ruling A4 ... is not built; `play_server.py` never calls `agent_actions`". After the merge, A4 is built (bounds only), and `play_server.py` calls `player_gates`, which writes through `agent_actions._decide`. What is true: BID has no route.
- Direction: replace E24/E25 with E32/E33 (the `CLAUDE.md` line included), mark the three rows built, and narrow line 484 to "BID has no player route". Next: Danilo.

**3. The player cannot top up a building's float, although E33 and the docstrings say it fails only if the player stops funding it. AMBER (claim false from the page), run and read.** `player.py:154`, `:667`.
- `PlayerCasa.fund_building` exists and is tested (`tests/test_contracts.py:171`). No route in `play_server.py` calls it (`grep fund_building *.py`: only `player.py`).
- A player watching the textiles finisher run its float down has no button to save it. In 4 of 8 runs it went bankrupt.
- After failing, the building stays in the player's list. It counts its full `cost_paid` (500) in `net_worth` (`player.py:818`), with the house at -117 to -163 cash.
- Direction: a `/api/player/building/<idx>/fund` route through a means gate, or say in E33's row that topping up is not yet on the page. Daniel to say whether a failed building should leave the player's worth (Ask 1).

**4. The building purchase has no means gate: the record says "passed" for a purchase the engine refuses. AMBER (A4: false trace), run. Already on `main`, not made by the merge.** `player_gates.py:186-203`; `play_server.py:5454-5461`.
- What I saw: player cash 400, `POST /api/player/building {"building_type": "finisher:grain", "budget": 200}`. The gate writes `{"passed": true, "gate": "passed", "message": "compra finisher:grain (bread)"}` to the decisions file. Then the engine refuses with "Insufficient gold. Need 700 PoE (the work 500 ...)", and the route answers 400 with no `gate`.
- A budget of `1e308` also passes the gate and is refused the same way.
- The cost the gate should check is construction's (`player.new_building_work_cost` + budget). `player_gates`' own docstring lists "means" as a gate.
- Direction: a means gate in `player_gates.building` using `new_building_work_cost(stage) + budget`, with a test that turns it off.

**5. The briefing budget rose 7,000 → 9,000 tokens with no ruling, while O26 still asks Daniel about 6,000. AMBER (cost guard changed without a record), read.** `cerebro/cerebro_cartagena.py:1120`; `docs/project/DECISIONS.md:150`.
- The new figure is measured and correct as a bound (8,271 worst case, re-run through the test). It is still a 50% higher cost ceiling than the 6,000 that O26 asks Daniel to confirm.
- `docs/agents/AGENTS_AND_WORLD.md:223` still says 5,600.
- Direction: add the 9,000 to O26 for Daniel's answer, and correct the AGENTS_AND_WORLD figure.

## Money (asked for)
- **This branch:** in all 24 runs (both scenarios, seeds 1700 and 42, start off and on, no player / a farm / four buildings), the largest unexplained move in any turn is **0.00**; no turn reaches 1.0. Two wall runs (`cartagena_1600`, start on) and 8 `default` wall runs, with and without the bar: also 0.00.
- **`main` (a45312f), same farm probe, start off:** largest 88.99 at turn 1 in all 4 runs. 90 to 96 of the 100 turns reach 1.0 or more. **The leak is gone on this branch.**

## Acknowledged
- K4: two engines in one process not tried. The wall's bar lives on the engine (`sim.muralla.barred`) and goes into a save (checked).
- K5: the golden run still does not reach the player's paths or failed wall contracts.
- K10: `run_turn` and `play_server.py` both shorter than on `main` (see the table).
- A4: BID has no player route (finding 11, recorded); findings 3 and 4 are on the same line.

## Checked and sound
- The merge resolution of `tests/test_guardrails.py` keeps all 13 tests of both sides. The two ontology lines (`town.depot_receive`, `town.pay_crown_sales`) are construction's.
- Determinism and save/load with the wall's bars and two player buildings (above).
- The wall: the bar works. A side effect for Bruno: with the new stone odds, the bar spreads failures to more houses on `default` (seed 7: 4 houses fail, 6 stretches built; without the bar, 2 houses fail and 8 are built; seed 2024: 5 built against 8). On seeds 1700 and 42 it changes nothing. The number of failed contracts is the same in every case.
- Mutation table (each defect alone; tests that fail): bar removed 1; late deadline removed 1; retention removed 1; old tie rotation 1; sweep profits only 2; no float 2; pay out during the works 4; wind up only after "stalled" 1; briefing caps at 1000 2; `fund_building` that does not raise the float 1. `MURALLA_BRIEFING_BID_MARKUP = 1.0` passes, as it should: the test reads the constant.

## Not checked
- The page in a browser (the route was called through the test client only).
- A live model; the brain was not built.
- Why my four-building runs differ in detail from the findings log's E25 paragraph (it names seed 42, turn 71). My probe used the `comerciante` archetype with 5,000 cash, and it differs on 2ac56e3 too. I cannot tell whose set-up the paragraph used, so I do not call it false.

## Asks
1. A player's building that goes bankrupt in operation: keep it in the list at its cost, wind it up like an abandoned work, or count it at zero?
2. The briefing budget of 9,000 tokens (O26): accept it as the bound, or ask for tighter caps to stay near 7,000?

## Next
- Next: Bruno - stretches built and failed with and without the bar under the new stone odds, `default` seeds 7 and 2024 (6 against 8, 5 against 8).
- Next: Danilo - E24/E25 cited for rulings now numbered E32/E33 (finding 2).

## State I left
- My scratch subfolder `_crew_scratch/tomas_land/` (scripts, the exported `main` and 2ac56e3 trees, a test save, a decisions file) is deleted. `_crew_scratch/` is left as it was (empty). `git status` is clean apart from this note.
- The suite and the mutation runs wrote to `logs/` in this worktree: `_test_decisions.jsonl`, `decisions.jsonl` (about 40 MB), `cerebro_journal.txt` and a rotated `cerebro_journal_20261205_172124.txt`. `_test_decisions.jsonl` and `cerebro_journal.txt` were there before me. My own probes wrote to `os.devnull` or to my scratch subfolder.
- Git: one `merge-tree --write-tree` (loose objects only). No other writes. No other agent's files seen.

## About my brief
- The guide says to ask if no interpreter is named; as a sub-agent I could not ask, so I used the machine's only one (3.13, where `requirements.txt` says 3.12) and say so here.
- `clean_room` now exists in `tools/golden.py`; the guide's pointer to it is right on this branch.
