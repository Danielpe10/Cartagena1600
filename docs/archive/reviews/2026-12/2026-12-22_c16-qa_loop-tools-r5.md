# c16-qa — the agent loop's L1, the tools, fourth re-check: the probe count read from the order as written (draft PR #170) — 2026-12-22
**Status:** AMBER. Round 4's fixes hold: "algodón" counts, accents and doubled spaces fold, a failed check gives its looks back, and every test fails when its defect is put back. But an order that gives both `to` and `house` is counted by `to` alone, while the gates of GIFT, DENOUNCE, VOTE, DEMAND and the rest act on `house`. So `{"verb": "GIFT", "to": "El Gobernador", "house": "Obraje de Getsemaní"}` reaches a rival and counts 0.
**Round 5. One finding is still open after two fixes, so the approach is in question.** Two parsers read the same order: the count reads it one way, the gates another. Each fix has closed one difference and left the next, so Daniel is asked under "Asks" whether the count should come from the gates' own parse.
**Level:** 3 (asked: 3; `c1600/orders/agent_actions.py`, a docstring only). **Round:** 5 on this topic. **Took:** about 20 min of commands (08:09 to 08:30), most of it waiting on the reverse suite and the container.
**Looked at:** commit bfa2ba7 on `loop-tools` and 05901c0 on `loop-providers`; both working trees clean.

## Bottom line
The count now reads names as written and folds them well, and the tests catch each defect I put back. One way round is left. Write the rival in `house` and your own name, or anything with "gobernador" in it, in `to`, and an order on a verb that acts on `house` counts 0. `project` then carries it out at a room of 0. Counting every name the order gives (`to` and `house`) closes this and passes all 18 and 30 tests. Better still, count from the houses the gates resolved, so the two readings cannot part again.

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to nowhere (`clean_room`); probes in `_crew_scratch/tomas/`; a fresh `--basetemp` subfolder for each pytest run.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py` "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 313 s, slower beside the reverse suite): 1243 passed, 4 skipped, 1 failed, `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`, because the container has no git (as in rounds 2 to 4).
- Test files in reverse order, one process (13 min 21 s, beside the defect runs): 1147 passed, 42 skipped, 6 failed. They are the same six as round 4, all for want of Flask here, and they passed in the container. `test_loop_tools.py` on L1: 18 passed. `test_loop_providers.py` with `test_loop_tools.py` on L2: 30 passed.
- `q1`: seed 1700, `cartagena_1600`, turn 20, Casa Aguirre's Desk, hooks wired with `cerebro.GOOD_ES`. 17 orders went through `probes_in` and through `preview` side by side. `project` ran at a room of 0. Hooks that raise were tried for `check` and for `project`. Every roster in `config.SCENARIO_CONFIGS` (`cartagena_1600`, `ciudad`, `default`, `frontier`) was searched for a name containing "gobernador" or two names that fold to one.
- Tests tested: 9 defects put back on L1's file and 4 on L2's, one at a time, plus the repair this note suggests.
- The rule city: `agent_actions.py` changed only in `project`'s docstring, so I ran the golden run and did not repeat round 4's old-against-new runs.

## Round 4's findings
| # | Now | How I know |
|---|---|---|
| 1 | **Fixed; a new hole beside it** (finding 1 below) | `OFFER Hacienda San Marcos BUY algodón` counts 1 (run). The fixture wires `GOOD_ES`. A count put back to the old parse fails the test |
| 2 | **Fixed** | The room set on the first round only fails `test_the_looks_left_are_told_to_the_desk_on_every_round`. A name compared without folding accents fails, and so does one without collapsing spaces (the new desk "Compañía de Algodón"). A refusal that spends the looks left fails on L1 now, not only on L2 (run) |
| 3 | **Accepted as ruled; refund fixed for `check`** | A check whose hook raises leaves room 1 and probes 0. A refund put back as missing, or given twice, fails `test_a_check_that_fails_spends_no_look`. `project`'s hook is not refunded (finding 2) |
| 4 | **Fixed** | `project`'s docstring now says no gate's answer names another house's cash or stock. The design note says about 5,900 characters (measured 5,946). Its "QA's search of 21 checks now takes 4 looks a decision" holds for the searches tried, but not for the way round in finding 1 (read and run) |

## Findings
**1. An order with both `to` and `house` is counted by `to`, and the gates act on `house`** (run). `loop_tools.py:65` reads `o.get("to") or o.get("house")`. For GIFT, REPAY, DEMAND, FORGIVE, DENOUNCE, INSPECT, VOTE and NOMINATE, `order_from_json` takes `house` and never reads `to` (`agent_actions.py:1681-1701`).
- Repro (`q1`):

| Order | Count | Gate |
|---|---|---|
| `{"verb": "GIFT", "to": "El Gobernador", "house": "Obraje de Getsemaní", "amount": 10}` | 0 | "regala 10 pesos a Obraje de Getsemaní" |
| The same with `to` set to the house's own name | 0 | the same |
| DENOUNCE with `to` "Gobernador" | 0 | passed, "denuncia a Obraje de Getsemaní" |
| VOTE with `to` "gobernador" | 0 | passed, "vota por Obraje de Getsemaní" |

  With `probe_room = 0`, `project` carries out a GIFT of 100 to Obraje de Getsemaní (cash difference -100), and DENOUNCE too, with 0 probes spent.
- What it can give (read, not run): a DEMAND before the rule Governor ends in `SEIZE`. That takes "cash first, then goods" (`_take`, `agent_actions.py:2975`) and pays the creditor. So where the debt is larger than the debtor's cash, one projected DEMAND shows the debtor's cash, whole, as the creditor's cash difference. That needs an overdue debt and the Governor's favour test, and I did not build one. Counted, it is one figure for one look. With finding 1 it costs nothing.
- Breaks A32 (2): "an order naming it" costs a look.
- Direction: count every house the order names (`to` and `house`, and `terms.son_of` if it ever names a third). Better, have the hooks return the houses the gates resolved, and count those. Counting `to` and `house` both, put in place in memory, passes all 18 and all 30 tests.

**2. A `project` whose hook raises keeps its looks** (run). `loop_tools.py:291`: with `on_project` raising, `call` answers `{"error": "project failed: down"}`, leaving room 1 and probes 1 of 2. `check` gives them back since bfa2ba7. `agent_actions.project` catches its own errors, so only a host's wrapper that raises (the server's step lock) reaches this. Direction: the same refund in `project`, or say in the docstring that only `check` refunds.

## Acknowledged
- K4: `_PROJ` and the flags are process state. The change adds none (the count lives on the Desk).

## Checked and sound
- **The new count**, against the gates:
  - **Over-charges with no figure given (as ruled):** a name in a list, a number or a dict; `to` 0 with `house` a rival; a non-breaking space; ACCEPT written as a message kind; ACCEPT in lower case with spaces round it. Each counts 1 and the gate refuses it.
  - **Counted and passed:** a decomposed accent counts 1 and passes. An OFFER with `to` a rival and `house` "El Gobernador" counts 1.
  - **Counted 0 and refused:** "El Gobernador de Obraje de Getsemaní".
  - **Counted 0 and harmless:** `{"verb": "HOLD", "kind": "ACCEPT"}` counts 0 and holds.
- **The "gobernador" substring** hides no house: no roster has a house name containing it, and no two houses fold to one name.
- **A count that ignores the `kind` form** passes all 18 tests, but that changes nothing that matters. Neither hook reads `kind` (`preview` and `project` call `order_from_json` without `as_order`), so a kind-only order is refused either way.
- **L2 charging:** a look per round, the room set once, and a refusal that spends all fail a test.
- No new constant outside `config`, no new verb, golden unchanged; `engine.run_turn`, `play_server.py` and `build_html` untouched. `logs/decisions.jsonl` had 4,098 lines before and after.

## Not checked
- Lint (no ruff here). The six Flask tests here (they passed in the container).
- The DEMAND seizure as a figure in one projection: read, not built (no overdue debt in the fixture city).
- Round 4's old-against-new runs of the rule city, save and load, and other seeds: not repeated, since `agent_actions.py` changed in a docstring only and the golden run is unchanged.

## Asks
- Round 5, one finding open after two fixes: should the count go on reading the order beside the gates (patched hole by hole), or should `check` and `project` count the houses the gates themselves resolved (the hooks return them), so the two readings cannot differ?
- Round 4's ask, still Daniel's: does a Governor with a Desk pay a look for an order on a house?

## Next
- Next: Sofia - finding 1, and any other field a gate reads a house from (`terms.son_of`, `terms.about`, a future verb), before the Desk reaches a model in `tools/agent_cases.py`.

## State I left
- `_crew_scratch/tomas/` deleted (`q1.py`, the plugins `qa_defect.py` and `qa_reverse.py`). `_crew_scratch/` itself left in both worktrees.
- My pytest folders (`<Projects>\_pytest_tmp\qa_r5_*`) deleted. Others there (`l1`, `l2`, `l3a`, `l3b`, `l3c`, `l3cases`, `lp1` to `lp3`, `lt1` to `lt5`) were seen and left.
- Containers at the end: `c1600-tests-0ac452b2` (created 08:25, still up after my container run had reported "Finished"; I cannot tell whether it is mine on its way out or another session's run) and `tomas-r4-rev` (created 08:15; I named no container). Both left running. `logs/decisions.jsonl` unchanged at 4,098 lines; `logs/_test_runs/691b4bf3` someone else's.
- Both branches checked out as found; nothing committed. This note is untracked.

## About my brief
- The guide's round rule ("one finding still open after two fixes") fits here, but the brief does not say what counts as "the same finding" when each fix closes one hole and leaves another of the same kind. I counted it as one: the count and the gates read an order differently.
