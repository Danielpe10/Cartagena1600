# c16-qa — the agent loop's L1, the tools, second re-check after the fix (draft PR #170) — 2026-12-21
**Status:** AMBER — round 2's A, C, D, E and F are fixed and the city is still untouched; but `check` and `project` let a house find a rival's cash to the peso, and (new with fix A) its stock, by searching with free calls that nothing records.
**Round 3: the approach is in question, not the patch.** The patches work. What is left is not a wording: a tool that carries out a dealing with another house on a copy answers with a bit that depends on that house's books, and a search turns the bit into the figure (finding 1). Daniel's call, under "Asks".
**Level:** 3 (asked: 3; `c1600/orders/agent_actions.py`). **Round:** 3 on this topic. **Took:** about 15 min of commands (23:00 to 23:12), the reverse suite in the background.
**Looked at:** commit a5f5ff9 on `loop-tools` (the fix; the same as `origin/loop-tools`), in the `c16-loop-tools` worktree; working tree clean.

## Bottom line
Fix A does what it claims. `project`'s copy turns and its "change nothing" run are now carried out as the city's would be, with nothing recorded and the city unchanged. The figures in the commit hold to the decimal, and the run matches the same orders done by hand on a full copy. Before L3 gives these tools to a model, Daniel has to answer one question: may a tool's yes or no depend on another house's cash or stock? Today a house can find Obraje de Getsemaní's cash (1,844.75) to within a peso in 21 `check` calls, and Hacienda San Marcos's cotton (39.4) in 10 `project` calls. The tests also miss a "change nothing" run that runs dry (finding 2).

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to `os.devnull` or my scratch folder (`clean_room`); probes in `_crew_scratch/tomas/`; pytest with the base folder the caller named, outside the repository.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py` "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 88 s): 1239 passed, 4 skipped, 1 failed: `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, because the container has no git (the same as round 2; it passes here). No GitHub check: PR #170 is a draft on `books-l0`, and a5f5ff9 has `total_count: 0`.
- Test files in reverse order, one process (4 min 21 s): 1143 passed, 42 skipped, 6 failed. They are the same six as rounds 1 and 2, all for want of Flask here, and they passed in the container. `test_loop_tools.py` alone: 14 passed in 2.6 s. `logs/decisions.jsonl` had 3,552 lines before and after this run and after the reverse suite (round 2: +72 a run).
- Round 2's repros first. A: the OFFER of cloth at turn 20. B: the ACCEPT of #7 at turn 8. D: the five defects put back.
- The city left alone (`p2`): 144 `project` calls (2 houses, 18 order sets, 3 turns and 1 turn, `rivals_follow` on and off), at turns 6 and 12 of 18 turns. Run on `cartagena_1600` seed 1700, `default` seed 42 and `cartagena_1586` seed 7; with `PYTHONHASHSEED` 1 and 2; and with a save and load at turn 9. Compared with the same play without the calls: every turn log, the decision record's digest, the final cash, `STATE_VERSION`, `sim.rng`, and every module- and class-level value under `c1600` and `random`'s state before and after each set of calls. Two engines alive (`p6`), with projections on each between the other's turns and orders given to one.
- The money invariant: `flows.unexplained` on every copy's turns read in these probes.
- Tests tested: a pytest plugin put 10 defects back in memory, one at a time.
- The suggested check: `project`'s 3-turn "change nothing" against the city's own next 3 turns, and against a full copy of the city run live with the projection's seed (`p1`).

## Round 2's findings
| # | Now | How I know |
|---|---|---|
| A | **Fixed** | Turn 20, seed 1700, `cartagena_1600`: Casa Aguirre's `OFFER Obraje de Getsemaní SELL cloth 2 8.67` is accepted on the copy, and `project` moves by -0.8 cash and -0.8 worth (round 2: 0). With orders, the cash is 216.7, the same as the same order carried out by hand on a full copy whose turns run live. The "change nothing" run equals a full live copy with the same seed for all 48 houses (66 on `default` and on `cartagena_1586`). An empty `project` gives a difference of 0.0 (run) |
| B | **Open, wider** (finding 1) | The same answer, "Hacienda San Marcos sólo tiene 121 de raw cotton", from `project`, while `check` says "aceptaría #7" (run). Daniel's question still open |
| C | **Fixed** | `logs/decisions.jsonl` +0 lines from `test_loop_tools.py` (run) |
| D | **Fixed** | All five fail now. Copy's orders recorded: 2 failed, 5 errors. Old `read_house`: the new F4 test fails. Rival's cash to the whole peso: the visibility test fails. `_ON_COPY` left set: 8 teardown errors. `_overrides` left: 1 teardown error (run) |
| E | **Fixed** | Docstring at `agent_actions.py:2756-2764` and the design note say what runs live (read; checked against the runs above) |
| F | **Fixed, one leftover** (finding 3) | The comment, the count in the error, `turns` 0 and -2, and `rivals_follow` "no" and `null` now give errors (run) |

## Findings
**1. A rival's cash and stock can be found by searching with `check` and `project`, with nothing given and nothing recorded** (run; round 2's B, wider). Round 2's direction (reword the refusal without the number) would not close this. The leak is whether the order passes, not the words.
- Cash, through the lender's means gate (`agent_actions.py:2962`: a loan is at most `LOAN_MAX_SHARE` (0.3) of the lender's cash). Repro: seed 1700, `cartagena_1600`, 20 turns, a `Desk` for Casa Aguirre. Bisect `amount` in `check` with `OFFER <rival> BORROW amount rate 5 turns 3` and read `passed`, then divide the edge by 0.3. Obraje de Getsemaní: true cash 1,844.75, found 1,843.8 in 21 checks. Bodega del Puerto: 850.4, found 850.4 in 21. `project`'s refusals give the same, also in 21 calls. A `check` carries up to 3 orders, so that is about 7 calls, inside one decision's 4 looks. `STATE_VERSION` and the decision record did not move. In the city the same search costs 21 refused orders, each recorded.
- Stock, through a rule house's answer, which fix A now lets land on the copy (`agent_actions.py:2461-2463`: a rule house sells only if its stock is at least `qty`). Repro: the same state. Bisect `qty` in `project(e, "Casa Aguirre", [OFFER Hacienda San Marcos BUY raw_cotton qty at 1.5 x market], 1)`, taking "accepted" as cash difference < -0.5·qty·price. True stock 39.4, found 39.0 in 10 projections. A rule house's answer to MARRY (`agent_actions.py:2443-2452`) depends on its cash in the same way (read, not searched).

Every test calls a rival's cash a secret (`test_no_tool_shows_another_house_its_books`), and A31 (5) says no tool returns a rival's private figure. Nothing wires the `Desk` into a run yet, so no play is harmed today. Once L3 wires it, this is a guardrail an agent can get round. Direction: Daniel's ruling (Asks), then one of: limit the number of looks or orders per decision that touch another house; project an OFFER as unanswered and `check` only the offerer's own side; or accept the leak and record it.

**2. Nothing tests that `project`'s "change nothing" run is "played the same way"** (run). With a plugin that runs only the "change nothing" turns dry, all 14 tests pass. That defect gives Bodega del Puerto a projected +119.8 cash for changing nothing at turn 20 (-573.2 dry against -453.4 live) and -2.1 at the fixture's turn 8. The tests look only at Casa Aguirre, whose dry and live runs agree at turn 8. A second defect also passes all 14: "change nothing" runs kept from an earlier city state (a `_snapshot` that does not clear `live`). No test projects at two states. Direction: assert that `project(e, h, [], n)` gives a difference of 0 for every house, and project once at two turns.

**3. Small leftovers** (run and read).
- `loop_tools.py:241`: `turns` 4 or 99 silently becomes 3. Yet 0 is refused, and the error says "from 1 to 3", like the schema's maximum. The answer's `turns` does show 3.
- `agent_actions.py:2830`: `tls =[`, a spacing slip.
- `AGENT_LOOP_DESIGN.md:187`, "about 0.1 s a projection after the first": measured 0.05 s (0.047 to 0.057; 0.11 s the first). "About 5,600 characters": 5,714 now, with the longer `check` description, under the test's 9,000.

## Acknowledged
- K4: `_PROJ` and the flags are process state. Two engines in one process stayed exact (`p6`).

## Checked and sound
- The suggested check, on three cities. `project`'s 3-turn "change nothing" equals a full copy of the city run live with the projection's seed, for every house (0 of 48 on `cartagena_1600` seed 1700 at turn 20; 0 of 66 on `default` seed 42 at 20; 0 of 66 on `cartagena_1586` seed 7 at 12). The cut log of the copy changes nothing. Against the city's own next 3 turns most houses differ (48 of 48, 44 of 66, 66 of 66). Casa Aguirre is +217.5 projected against +243.8 in the city. The cause is the generator: the projection draws from `Random(7919·seed + turn)`, not the city's own. That is how it should be, since the city's own draws would make the tool an oracle, and the description says "a reckoning, not a promise".
- Re-measured at seed 1700, turn 20, `cartagena_1600`, Casa Aguirre: HIRE 4 -2.3/-2.5, FIRE 4 -69.2/-142.8, PRICE clothing -10% -106.2/-110.4, GIFT 200 -200/-200. Each equals the same order carried out by hand on a full copy.
- The city left alone with copies that run live: turn logs, decision record, final cash, `STATE_VERSION`, `sim.rng` and every `c1600` module and class value are identical, with and without the calls. This holds on three cities, under `PYTHONHASHSEED` 1 and 2, across a save and load, and with two engines alive. 98, 96 and 102 orders passed on the copies, and 38 to 44 projections moved. No call ended in "projection failed".
- The money invariant: `unexplained` at most 0.0 on every copy's turns read.
- The autouse fixture's ledger snapshot (cut at 20,000 characters) holds the whole ledger: 1,920 characters at turn 8.
- New lines in `config` only for the existing limits; no new verb; `engine.run_turn`, `play_server.py` and `build_html` untouched; golden unchanged.

## Not checked
- Lint (no ruff here). The six Flask tests here (they passed in the container).
- `options()` with `CEREBRO_OPTIONS_WORKERS > 1`: read only, as in rounds 1 and 2.
- With a cast set: an OFFER to a cast house is never answered on the copy, since `rule_house_answers` skips the cast (read, `agent_actions.py:2416`). I did not run it.

## Asks
- Round 3: should the look-ahead tools go on as built, be cut down, or be done another way? With a free yes or no on any dealing with another house, a search finds the other house's cash or stock (finding 1). Options: (a) rule that this is allowed, and record it; (b) cut the tools: `check` checks only the giver's side, and `project` leaves another house's answer out; (c) keep them whole but count each order that touches another house against the decision's looks, or record it as given.
- Round 1's question, still open: is a rival's stock a private figure under A31 (5)? Cash already is, by the visibility test.

## Next
- Next: Sofia - finding 1, how far a model can get in one decision of 4 looks with parallel calls, and whether the single-pass brain's preview already opens the same door.
- Next: Danilo - A31 (5) "a rival's private figure": cash is private in `test_no_tool_shows_another_house_its_books`; stock, a rule house's prices and its answers have no definition.

## State I left
- `_crew_scratch/tomas/` deleted at the end: the probes p1 to p10, the plugins `qa_defect.py` and `qa_reverse.py`, and outputs. `_crew_scratch/` itself left.
- My first pytest run with `--basetemp=<Projects>\_pytest_tmp` emptied that folder, as pytest does with a base folder it is given. The caller's own test folders from before went with it. I removed my subfolders there (`tomas_rev`, `tomas_d`, `logs0`) and left the folder.
- `logs/decisions.jsonl` unchanged (3,552 lines). `logs/_test_runs/691b4bf3` is someone else's and was left. The Docker container removed itself. Branch `loop-tools` checked out as found; nothing committed.

## About my brief
- Step 3 says to put a defect back "over a whole test file". Here the useful defects were halves of one claim ("played the same way": only the base dry, only the turns after dry). Defects that split a claim this way could be named in the brief.
- `--basetemp` empties the folder it names. A caller who names a shared base folder loses what is in it. The guide's test command could name `<Projects>\_pytest_tmp\<agent>`.
