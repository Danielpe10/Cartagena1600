# c16-qa — the agent loop's L1, the tools, re-check after the fix (draft PR #170) — 2026-12-21
**Status:** AMBER — the city, its draws, the books, the decision record and every module value are still untouched by the tools, and findings 1, 4, 5, 7, 9, 10 and 11 are fixed; but `project` still runs the turns after the orders dry, so an OFFER a rival house would accept projects as nothing, and it now hands back a rival's exact stock for free.
**Level:** 3 (asked: 3; `c1600/orders/agent_actions.py`, `c1600/sim/config.py`). **Round:** 2 on this topic. **Took:** about 20 min (22:36 to 22:56).
**Looked at:** commit 947f6ba on `loop-tools` (the fix is d5d5792; the rest are merges of `books-l0` and `main`), in the `c16-loop-tools` worktree; working tree clean.

## Bottom line
Nothing calls `project` yet, so no run is harmed. Before L3 calls it, two things need a decision. First, the turns after the orders still run dry (finding A): another house's answer to the order never lands, and the "change nothing" run differs from the real city's next turns. Second, `project` now carries out an ACCEPT, so its refusal gives the rival's exact stock, with nothing recorded and as often as the model likes (finding B, which widens round 1's finding 3; Daniel's call). The test file also writes 72 decisions into `logs/decisions.jsonl` on every run (finding C).

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to `os.devnull` or a scratch file through `clean_room`; probes in `_crew_scratch/tomas/`.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py`: "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 91 s): 1237 passed, 4 skipped, 1 failed. The failure is `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, because the container has no git; it passes here. No GitHub check: PR #170 is a draft based on `books-l0`, and 947f6ba has `total_count: 0`.
- Test files in reverse order, one process (4.1 min): 1141 passed, 42 skipped, 6 failed. All six need Flask (`test_live_run_1207` x3, `test_seat` x2, `test_structure`'s old-name test), the same six as round 1. They passed in the container. `test_loop_tools.py` and `test_books.py` with every test reversed: 23 passed.
- Round 1's repros, first: F1 (`default` seed 42, 8 turns, six houses' options, then again after a `project`), F2 (turn 20, seed 1700, `cartagena_1600`, Casa Aguirre, four orders against the same order applied to a pickled copy), F4, F5 (30 bad calls), F7, F9.
- The city left alone. 36 orders per house as `project` and `check` calls, for two houses at turns 6 and 12, 18 turns in all, on `cartagena_1600` seed 1700, `default` seed 42 and `cartagena_1586` seed 7. Compared with the same play without the calls: the turn logs, the books' tables, the decision file and the final cash. Every module- and class-level value under `c1600` was compared before and after each set of calls. Also `PYTHONHASHSEED` 1 and 2; a save and load at turn 12 after the calls, then 6 turns; two engines alive, with the tools run on one between the other's turns. A second set used JSON orders that pass (STAND, OFFER, SAY, SMUGGLE, GIFT, DENOUNCE, GREMIO, PROBANZA, CENSO, VOTE: 134 passed on the copies).
- The money invariant: `flows.unexplained` on every copy's turns, 224 projections of 14 verbs on two cities.
- Tests tested: a pytest plugin put 12 defects back in memory, one at a time (finding D).

## Round 1's findings
| # | Now | How I know |
|---|---|---|
| 1 | **Fixed** | `default` seed 42, turn 8: "change nothing" cash +149, +87, +0, -4, +182, -27, with or without a `project` first (run) |
| 2 | **Changed**: the orders now act; the turns after them still do not (finding A) | GIFT 200 (to the Governor or to Hacienda San Marcos) -200.0, SMUGGLE clothing 5 -51.3, PROBANZA 50 -110.0. Each equals the same order carried out on a copy (run) |
| 3 | **Changed, wider** (finding B) | Daniel's question still open |
| 4 | **Fixed, untested** | Letter #7 (sent turn 11, answered 12): a Desk at 11 shows `""`, the same as an open letter; at 12, `rejected`. The old `read_house` passes all 12 tests (run) |
| 5 | **Fixed** | 30 bad calls (names that are lists, dicts, None or 3; a list or dict for a good; turns "three", 2.5, True, NaN, 10^30): none raises (run). Two small slips: finding F |
| 6 | **Open, as left** | Recorded in the design; the `check` tool's own description, which the model reads, still says "what the gates would do". `project` of the same ACCEPT now gives the true answer (run) |
| 7 | **Fixed** | Looks of 1, 2, 1, then 3 turns keep `_PROJ`'s key and base; `options()` is unchanged before and after, and after an `options(horizon=2)` (run) |
| 8 | **Partly fixed** (finding D) | 7 of the 12 defects are caught |
| 9 | **Fixed** | At 947f6ba: HIRE 4 -2.3/-2.5, FIRE 4 -69.2/-142.8, PRICE clothing -10% -106.2/-110.4, GIFT 200 -200/-200, 0.05 s a projection, 5,623 characters (6,025 on `default` and `cartagena_1586`). `options()` gives the same differences to the peso (run) |
| 10 | **Fixed** | `_PROJ` and `_ON_COPY` are in `state_outside_the_engine` (run) |
| 11 | **Fixed, two leftovers** (finding F) | `config.py:1950-1952`; the Desk reads them and `max_orders()` (read) |

## Findings
**A. The turns after the orders run dry, so an answer from another house never lands in a projection** (run). `agent_actions.py:2832` sets `_DRY, _ON_COPY = True, False` before the copy's turns, and the "change nothing" run is dry too. In those turns `rule_house_answers` (`engine.py:2070`) and the other rule-house verbs only say what they would do. Repro: seed 1700, `cartagena_1600`, turn 20. Casa Aguirre sends `OFFER Obraje de Getsemaní | sell cloth 2 8.67`. Pickle the city, put its ledger and counters in use, `_apply_act` the offer on the copy, and run 3 turns with `_DRY` False: the Obraje accepts: "Casa Aguirre vende 2 de cloth a Obraje de Getsemaní a 8.67 (17 pesos, alcabala 1)". `project` posts the offer, and then nothing happens: cash 217.5, the same as changing nothing, difference 0. Compañía de Algodón gives the same result. The baseline itself is off as well: 3 turns of "change nothing", dry against live, differ for 6 of 48 houses (Bodega del Puerto -573.2 against -453.4; the live run has the rule houses' marriages). `options()` shares this limit from before L1. But `project` now says "carried out on a copy of the city as they would be in it", and the design says F2 is "fixed". For OFFER, SELL, BUY, LOAN, BORROW, MARRY and GREMIO it is not. Direction: run the copy's turns with `_ON_COPY` (live, nothing recorded) for both runs, or have the tool's description say that other houses' answers are not reckoned.

**B. `project` now gives a rival's exact stock with nothing given and nothing recorded** (run; round 1's finding 3, wider). Since the orders act on the copy, a refused ACCEPT returns the deal's own reason (`agent_actions.py:2322`). Repro: seed 1700, `cartagena_1600`, turn 8. Hacienda San Marcos (121.32 raw cotton) offers Casa Aguirre `SELL raw_cotton 621 2.00`, as #7. `Desk(A).call("project", {"orders": [{"verb": "ACCEPT", "ref": 7}], "turns": 1})` is refused with "no se pudo cumplir: Hacienda San Marcos sólo tiene 121 de raw cotton". No order row is added, and #7 stays open. `check` on the same order says "aceptaría #7". In round 1 the house heard this only by giving the ACCEPT. Now it can ask freely, before deciding, and again on every look. The design's L1 note says only `orders` gives such an answer back. This is against A31 (5) if Daniel rules that a rival's stock is private. Direction: Daniel's answer to the Ask; until then, `project` could reduce a refusal about another house to "no tiene tanto".

**C. `tests/agents/test_loop_tools.py` writes 72 decisions into the worktree's `logs/decisions.jsonl` on every run** (run). The `play` fixture (module scope) runs its 8 turns before the function-level fixture in `tests/conftest.py:36` points `DECISIONS_FILE` elsewhere. The module has read the path at import time, before the session fixture sets `C1600_DECISIONS_FILE`. Repro: count the lines of `logs/decisions.jsonl`, run `pytest tests/agents/test_loop_tools.py`, count again: +72 (seed 1700 turns 1 to 8, AYE votes and the rest). `test_books.py`'s fixture adds 0. The fixture was already like this in round 1, and I missed it then. Direction: set `aa.DECISIONS_FILE` in the fixture, as `clean_room` does.

**D. Five defects pass the tests** (run, `pytest tests/agents/test_loop_tools.py -p qa_defect`; 12 passed with each of these):
- the copy's orders recorded. A projected GIFT then lands in the decision file with the real seed and turn, and `STATE_VERSION` moves (68 to 69). The test counts only the books' order rows, and the books ignore every sim but their own;
- round 1's finding 4 put back (the old `read_house`), since no Desk is earlier than the store's end;
- a rival's cash to the whole peso in the `house` answer (under `asks`). The sweep still matches cents only;
- `_ON_COPY` left True after a `project`;
- an entry left in `_overrides`.

The last two are caught when the test runs alone. In file order, the "before" snapshot is taken after earlier tests' projects have already left the same thing. Caught: orders run dry, `cash0` after the run, a short look dropping the base, no ledger switch, a draw from `sim.rng`, the Desk's catch-all removed. Direction: assert `_ON_COPY is False`, the order table against the fixture's own, the decision file's length and `STATE_VERSION`; one Desk earlier than a letter's answer; whole pesos in the sweep.

**E. `project`'s docstring still says "the copies run dry"** (read). `agent_actions.py:2760` (the docstring at 2756-2761). Since d5d5792 the orders are carried out; only the turns after them run dry. The design's "both fixed" is too broad (finding A). Its "which `orders` gives back whole" leaves out `project` (finding B). Direction: say what runs live and what runs dry, in both places.

**F. Small slips** (read and run).
- `loop_tools.py:23` reads "LOOP_int(config.LOOP_ROWS_MAX)", a replace gone wrong in a comment.
- `loop_tools.py:224` still says "one to three orders".
- `loop_tools.py:238`: `turns: 0` becomes 3, while -4 becomes 1.
- `loop_tools.py:238`: `rivals_follow: "no"` becomes True, since `bool("no")` is True.

Direction: reject what the schema rejects, as is done for `turns` already.

## Acknowledged
- K4: `_PROJ` and the flags are process state. `project` puts back the alcabala, the ledger, the order table, `last_decision`, the flags and the cast; the cast comes back as a new set object of the same content, which nothing holds by reference today.

## Checked and sound
- The city: with the calls against without, the turn logs, the books, the decision file's digest and the final cash are identical on all three cities. The same holds under `PYTHONHASHSEED` 1 and 2, across a save and load, and for a second engine. `sim.rng`, `STATE_VERSION` and `last_decision` are the same right after the calls. No value of any `c1600` module or class moved, `random`'s state included. One whole pickle of the city differed after the first `check` of a run with no attribute changed: the preview's object sharing, not L1.
- An executor that raises inside `project` gives "projection failed". The flags, the ledger in use and the house-ID counter come back.
- The money invariant: `unexplained` 0.0 on every copy's turns, 224 projections, `cartagena_1600` seed 1700 and `default` seed 42.
- New limits in config; no new verb; `engine.run_turn`, `play_server.py` and `build_html` untouched; golden unchanged.

## Not checked
- Lint (no ruff). The Flask tests here (they passed in the container, among them the check that each hook waits for the step).
- FOUND, BID, REPAIR and STOCK never passed on a copy in my sets (licence or wording). Their effect on the city through `project` is read only.
- `options()` with `CEREBRO_OPTIONS_WORKERS > 1`: read only, as in round 1.

## Asks
- Round 1's ask, now wider. Is a gate's answer naming another house's stock ("Hacienda San Marcos sólo tiene 121 de raw cotton") a private figure under A31 (5), now that `project` gives it before any order is given? Options: reword such answers without the number; filter them in the tools; or keep them.

## Next
- Next: Bruno - a 3-turn `project` "change nothing" for a house against the city's own next 3 turns from the same state. They should agree once the turns after the orders run live (finding A); today 6 of 48 houses differ on `cartagena_1600` seed 1700 at turn 20.

## State I left
- `_crew_scratch/tomas/` deleted at the end (probes, the plugins, round 1's `loop_tools.py` from 4a375b7, outputs). `_crew_scratch/` itself left, empty and git-ignored.
- `logs/decisions.jsonl` in the worktree gained 144 lines from my two runs of `test_loop_tools.py` (finding C). I left them, since I do not edit files. `logs/_test_decisions.jsonl` was written by the suite at 22:50. `logs/_test_runs/691b4bf3` (21:18) is someone else's and was left.
- The suite's own `tmp_path` folders went to pytest's default base folder, outside the repository, for the reverse run and the defect runs (see below). The Docker container removed itself. Branch `loop-tools` checked out as found; nothing committed.

## About my brief
- The guide says to never write outside the repository, but `tests/conftest.py` gives every run a `tmp_path` in the system's temp folder unless `--basetemp` is passed. The guide's test command should carry `--basetemp=_crew_scratch/<name>/pt`.
- "A result that depends on the order the tests run" (step 1) caught nothing here. What hid two defects was a test's "before" snapshot taken after earlier tests in the same module fixture. Step 3 could say to put a defect back with the test run alone as well as in file order.
