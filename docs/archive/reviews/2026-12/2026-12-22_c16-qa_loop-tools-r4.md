# c16-qa — the agent loop's L1, the tools, third re-check: A32's probe count (draft PR #170) — 2026-12-22
**Status:** AMBER — A32 is built and holds for the orders its tests use, and the city and the golden run are untouched; but an offer that names its good in Spanish ("algodón") is not counted, in every host that wires the hooks as the live ones do, so round 3's stock search is free again.
**Round 4.** Daniel settled the approach in A32. What is left is a patch-level gap in the count, not a new question of approach.
**Level:** 3 (asked: 3; `c1600/orders/agent_actions.py`). **Round:** 4 on this topic. **Took:** about 14 min of commands (07:52 to 08:06), with the reverse suite and the container run in the background.
**Looked at:** commit 86e1bbd on `loop-tools` (the `c16-loop-tools` worktree) and a45c511 on `loop-providers` (the `c16-loop-providers` worktree); both working trees clean.

## Bottom line
The count, the refusal past the looks left and the loop's charging all work for the orders the tests use. `Desk.probes_in` parses each order without the host's good names, but the hooks parse with them (`cerebro.GOOD_ES`). So `OFFER Hacienda San Marcos BUY algodón ...` counts 0 and is still carried out on the copy. Ten `project` calls found that house's raw cotton (39.35) to within 0.4, with no look spent. Count with the same parse the hook uses, and test with hooks wired as the hosts wire them, before L2 or L3 give the Desk to a model.

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to nowhere (`clean_room`); probes in `_crew_scratch/tomas/`; pytest with a fresh `--basetemp` subfolder for each run.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py` "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 113 s): 1242 passed, 4 skipped, 1 failed, `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, because the container has no git (the same as rounds 2 and 3). No GitHub check: the PR is a draft stacked on `books-l0`.
- Test files in reverse order, one process (4 min 57 s): 1146 passed, 42 skipped, 6 failed. All six fail for want of Flask: the four the caller named, and `tests/view/test_seat.py`'s two, whose child process imports Flask. All six passed in the container. `test_loop_tools.py` alone on L1: 17 passed (10.9 s). `test_loop_providers.py` and `test_loop_tools.py` on L2: 28 passed (11.3 s).
- Round 3's repros first: its finding 2's two defects, put back again (below).
- `p1`: seed 1700, `cartagena_1600`, 20 turns, Casa Aguirre's Desk, hooks wired with `cerebro.GOOD_ES` as `spectate.py:99`, `tools/agent_cases.py`, `seat_desk.py` and `agent_trial.py` wire them. `p2`: 19 kinds of order through `probes_in` and through `preview`, side by side; hooks that raise; rooms of -1, 0 and 2; five orders over the cap of 3. `p3`: `run_loop` with a scripted chat on L2 (seed 1700, 6 turns). `p4`: the rule city, old (79d3579, exported with `git archive`) against new, on `cartagena_1600` seed 1700 (40 turns), `default` seed 42 (30) and `cartagena_1586` seed 7 (30); new with `PYTHONHASHSEED` 1 and 2, and with a save and load at turn 20. `p5`: 10 turns with and without a decision's desk calls at turn 20, on `cartagena_1600` seed 1700 and `default` seed 42.
- Tests tested: a pytest plugin put 19 defects back in memory, one at a time (12 on L1's file, 7 on L2's).

## Round 3's findings
| # | Now | How I know |
|---|---|---|
| 1 | **Changed** (finding 1 below) | Ruled A32 and built: the search by loans (cash) now costs a look a probe and stops at the room (run). The search by purchases (stock) is free again when the good is named in Spanish |
| 2 | **Fixed** | `test_change_nothing_is_played_as_the_orders_are` fails with the "change nothing" run played dry, and with the run kept from an earlier city (run) |
| 3 | **Fixed** | `tls =[` gone; the `turns` error says "at most 3 are played"; the design note says 0.05 s (read). Its size figure has moved again (finding 4) |

## Findings
**1. An offer that names its good in Spanish reaches the other house and is not counted** (run). `loop_tools.py:57` parses with `order_from_json(as_order(o))`, with no good names. The hooks parse the same order with `good_aliases` (`agent_actions.py:2140-2141`), and every host passes `cerebro.GOOD_ES`. So an OFFER whose SELL, BUY or GREMIO terms name the good as "algodón", "tela" or "ropa" counts 0 and is carried out.
- Repro (`p1`): seed 1700, `cartagena_1600`, 20 turns, `aa.wire(h, e, cb.GOOD_ES)`, `Desk("Casa Aguirre", ...)` with `probe_room = 1`. `probes_in([OFFER Hacienda San Marcos BUY raw_cotton 10])` gives 1. With `"good": "algodón"` it gives 0. Bisect `qty` in `project` with that order (turns 1, price 1.5 x market), taking "accepted" as a cash difference below -0.5·qty·price. The stock is found between 39.06 and 39.45 (true 39.35) in 10 projections. `probe_room` stays 1 and `probes` 0. `check` with three such orders at room 0 answers all three. In L2's `run_loop` (`p3`), eight such projections in one round cost 1 look, with 0 probes.
- The tests cannot see it: both fixtures wire the hooks with no aliases (`test_loop_tools.py:41`, `test_loop_providers.py:37`), and there the Spanish name is refused for its shape.
- Breaks A32 (2) ("each order ... that reaches another house costs one of the decision's looks") and A32 (1) by the search of round 3. No play wires the Desk yet; L2's `tools/agent_cases.py` does give it to a model.
- Direction: count with the parse the hook uses (give the Desk the aliases, or let the hook return the count), and wire the test fixture with `GOOD_ES`. Counting with `GOOD_ES` put in place in memory passes all 17 and all 11 tests.

**2. Three defects pass the tests** (run). A plugin put 19 back. 15 fail a test as they should: count zero, no ACCEPT, the Governor counted, `to` only, own house counted, never refuse, `check` free, `project` free, the stock named again, and on L2 a look per round, no room set, no floor of one look, a refusal that spends. Round 3's two pass as well. These three pass:
- `run_loop` sets `probe_room` in the first round only, and the Desk keeps its own count after that. After a look that only reads, a model gets 4 probes in 3 looks (`p6`: books, then `check` with 3 + `check` with 1, gives 4 probes against 3 when built right). All 11 L2 tests pass. No test reads before it probes.
- `probes_in` compares names without folding accents. All 17 pass, because the test's house, Casa Aguirre, has no accent. Three of the six agent cases seat Obraje de Getsemaní or Cañaveral de Ríos, which would then pay for their own name written without the accent.
- On L1, a refusal that spends the looks left passes, because the one refusal tested is at room 0. L2's test catches it, so only L1's file is short.
- Direction: a loop test that reads before it probes, and a Desk for a house with an accent in its name.

**3. Looks charged where no other house is consulted** (run, `p2`). `loop_tools.py:60-61` counts any name that is not the house's own or "El Gobernador". So each of these costs a look, though the gate refuses it without reading anyone's books:
- a misspelt house;
- "Gobernador" without "El";
- the house's own name with two spaces;
- a `{"kind": "OFFER"}` order, which `preview` refuses at shape;
- ACCEPT or REJECT of an offer that does not exist;
- DENY, a Governor's verb.

A `check` whose hook raises keeps the 2 looks it counted, and L2 charges them (`p3` (b): 2 looks for an error). The direction only spares the model looks; no leak follows. Count a name only when `_canon` finds a live house other than its own and the Governor, and spend after the hook has answered.

**4. Statements left behind** (read, and one measured).
- `agent_actions.py:2763-2764`, `project`'s docstring: "which may name a figure of another house's (an open question for Daniel under A31 (5))". A32 has settled it, and no gate answer I read names one now: loan, marriage, report, sale and purchase name the amount asked.
- `AGENT_LOOP_DESIGN.md:187`: "about 5,700 characters with a generic order schema". Measured: 5,946 with the two probe notes. The same paragraph says "QA's search of 21 checks now takes 4 looks a decision". That holds for the search by loans, not for the search by purchases while finding 1 stands. Its "Left as they are ... is Daniel's to say" now sits before the sentence that says he ruled.

## Acknowledged
- K4: `_PROJ` and the flags are process state. Not tried with two engines this round. The change adds no module state (`Desk.probe_room` and `probes` live on the Desk).

## Checked and sound
- **The city is untouched.** The rule city's 30- and 40-turn logs are identical, old commit against new, on all three cities, with `flows.unexplained` 0.0 on every turn. Under `PYTHONHASHSEED` 1 and 2, and across a save and load at turn 20, the digest is the same. The changed line in `_execute_terms` only runs when an accepted deal fails for want of goods. Ten turns after a decision's desk calls (passed, refused and Spanish-named probes) match ten turns without them, with the same `STATE_VERSION` and generator, on two cities. `logs/decisions.jsonl` had 4,098 lines before and after.
- **The count**, for what it parses: the house's own name in any case or accent, "El Gobernador" for GIFT, SAY (claims too) and OFFER count 0. A rival by `to` or `house`, and ACCEPT and REJECT, count 1. Five orders count as the 3 the cap passes. A call over the room is refused whole and spends nothing (room 2, 3 probes). The house's own orders still pass at room 0 or -1.
- **The loop's charging** (L2): a round with 3 probes passed and 2 refused costs 3 looks. A round of six single probes passes four and refuses two. A round of refused probes only costs 1. A round past the looks answers "no looks left".
- **What the count leaves out reads no book**:
  - an INTEL offer's `about` and a letter's claims: the intel gates never read the truth (`intel.py:115-134`), and a rule house rejects INTEL;
  - BRIBE: the officer answers by his traits and the fine (`agent_actions.py:2425-2432`);
  - BID: its answer names the lowest bid so far, which the auction cries in public;
  - BORROW, MARRY and the rest sent to the Governor: refused at standing before any book is read.
- **The stock is private in the refusal**: `"{} no tiene {:g} de {}"` with the amount asked; the old "sólo tiene" put back fails its test.
- No new constant outside `config`; no new verb; `engine.run_turn`, `play_server.py` and `build_html` untouched; golden unchanged.

## Not checked
- Lint (no ruff here). The six Flask tests here (they passed in the container).
- A Governor's Desk: FINE or GRANT of a house counts 1 there (`p2`). No host or agent case seats the Governor at a Desk today (Asks).
- Two engines alive in one process this round (round 3's `p6` held; the change adds no module state).

## Asks
- Does the Governor, if he is ever given a Desk, pay a look for each order on a house (as built now), or are his orders on houses free, as his office sees the books anyway?

## Next
- Next: Sofia - finding 1: which other inputs the hook accepts and the count does not (good names, and any later alias table), before the Desk reaches a model in `tools/agent_cases.py`.

## State I left
- `_crew_scratch/tomas/` deleted in both worktrees: p1 to p6, the plugins `qa_defect.py` and `qa_reverse.py`, and the old commit's export. `_crew_scratch/` itself left.
- My pytest folders (`<Projects>\_pytest_tmp\qa_r4_*`) deleted. Others there (`l1`, `l2`, `l3a`, `l3b`, `l3cases`, `lp1`, `lt1` to `lt4`) were seen and left.
- `logs/decisions.jsonl` unchanged (4,098 lines; 3,552 at round 3, so others have run since). `logs/_test_runs/691b4bf3` is someone else's and was left. My container removed itself. Two containers started by someone else were running at the end and were left.
- Both branches checked out as found; nothing committed.

## About my brief
- Step 3's "put a defect back over a whole test file" works here only with a plugin that can rewrite a function's source (for `run_loop`'s charging line), since the defect sits inside one expression. The brief could say that `inspect.getsource` and `exec` into the module's namespace is allowed for this.
- The caller's tip on `--basetemp` (a fresh subfolder each run) saved the trouble of round 3.
