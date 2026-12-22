# c16-qa — the agent loop's L1, the tools, sixth re-check: the probe count fails closed (draft PR #170) — 2026-12-22
**Status:** GREEN. Round 6's search on an empty store is now refused. Each defect from round 6 that changes what an order costs fails a test when put back. I found no remaining way to get another house's figure free. Three code defects still pass the tests, but each changes no order's cost.
**Level:** 3 (asked: 3). The change itself touches `c1600/brain` only. **Round:** 7 on this topic. **Took:** about 13 min of commands (08:51 to 09:04), the suites in the background.
**Looked at:** commit 384377d on `loop-tools` and 7233081 on `loop-providers` (the merge of it); both working trees clean.

## Bottom line
L1 can go on to L3 as far as A32 goes. Two kinds of orders now cost a look:
- one where any text names a house the books have held;
- one where a party's field (`to`, `house`, `son_of`, `about`) names anyone but the house itself and the Governor, even a name the books do not know.

Round 6's empty store and its Desk at turn 0 now refuse every probe at room 0. What stays free is what Daniel's ruling leaves free:
- BRIBE, BID, AYE/NAY and JOIN;
- the plaza;
- the house's own orders.

None of them gives a figure in the cases I tried.

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to nowhere (`clean_room`); probes in `_crew_scratch/tomas/`; a fresh `--basetemp` subfolder for each pytest run.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py` "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 155 s): 1243 passed, 4 skipped, 1 failed, the same git test as rounds 2 to 6 (the container has no git).
- Test files in reverse order, one process (7 min 20 s): 1147 passed, 42 skipped, 6 failed, all for want of Flask (the same six as rounds 4 to 6; they passed in the container). `test_loop_tools.py` alone: 18 passed.
- `s1`: `cartagena_1600` seed 1700, turn 20, hooks wired with `cerebro.GOOD_ES`. Three Desks for Casa Aguirre: at turn 0, on an empty store, and a normal one. Each sent 10 orders to `check` at room 0.
- Tests tested: 11 defects put back on `test_loop_tools.py`, one at a time. Six are round 6's. Five are new, on the new code: the party keys narrowed, list items losing their key, and the own house, the Governor and the books' roster each counted the wrong way.

## Round 6's findings
| # | Now | How I know |
|---|---|---|
| 1 | **Fixed** | `s1`: on an empty store (roster 0) and at turn 0 (roster 47, every house the books have held), each of these is refused at room 0, with 0 probes: a BORROW to Obraje de Getsemaní (round 6's search); a GIFT with `to` the Governor and `house` the rival; MARRY with `son_of` the rival; a SAY to the Governor with a claim about the rival; a BUY of "algodón"; DEMAND with `house` a list; ACCEPT. Round 6's count put back (the roster at the Desk's turn, no party fields) fails the test (run) |
| 2 | **Accepted, statement fixed** | The docstring (`loop_tools.py:53-61`) and the design note name the four verbs and say why they stay free. Both match what I read in round 6 (read) |
| 3 | **Fixed** | Doubled spaces left uncollapsed, and lists skipped, each fail the test now ("Casa  aguirre"; a claim about the rival inside a list) (run) |

## Findings
**1. Three code defects pass the tests, and none changes an order's cost** (run). Cosmetic: no order that reaches another house becomes free with any of them.
- **The roster read at the Desk's turn only** (round 6's source). It passes all 18 tests. A house that joined later is still caught when named in a party field, and no gate finds a house through any other field.
- **List items losing their key in `_texts`.** It passes all 18. Only a list of strings under a party key (`"to": ["..."]`) is affected, and every gate refuses a list as a name.
- **`son_of` and `about` dropped from `_PARTY_KEYS`.** It passes all 18. A known house in them is still counted through the roster. An unknown one is either refused (MARRY's `son_of` must be the sender or `to`) or never read for the truth (an INTEL `about`).

Direction, optional: a test with a house founded after the Desk's turn named in `son_of`, to pin the party keys.

## Acknowledged
- K4: `_PROJ` and the flags are process state; `_roster` lives on the Desk, one per decision.

## Checked and sound
- **Every round-6 defect that changes what an order costs now fails a test.** Accents not folded, spaces not collapsed, lists skipped, the round-6 count (roster only), the roster without party fields, the Governor counted, the house's own name counted: 1 failed of 18 each.
- **The house's own orders stay free** at room 0: PRICE; GIFT to "El Gobernador"; VOTE for "casa   AGUIRRE" (refused by its gate, not by the count).
- **Nothing gives a figure free** in what I tried, this round and in round 6:
  - a named party costs a look even when the books do not know it;
  - a counted order's answer gives one bit and names no figure (loan, marriage, report, sale and purchase name the amount asked);
  - the four free verbs give no book figure;
  - an input bought in the plaza saturates at the buyer's own caps (round 6, `r2`).
- Golden unchanged; no `config`, verb, `engine.run_turn`, `play_server.py` or `build_html` change. `logs/decisions.jsonl` had 4,098 lines before and after.

## Not checked
- Lint (no ruff here). The six Flask tests here (they passed in the container).
- L2's tests on 7233081: not re-run. The merge brings only L1's change, and round 5's L2 defects failed as they should.
- A house founded live after the Desk's turn: no city I ran founds one (round 6). It is caught by the party rule, by reading.

## Asks
- Still Daniel's, from rounds 4 and 6: does a Governor with a Desk pay a look for an order on a house? Should BRIBE, BID, AYE/NAY and JOIN cost a look?

## Next
- None needed for L1. When L3 builds the host: Next: Sofia - how the host builds the Desk on a play's first turn and after a store fails, against the count's fail-closed rule.

## State I left
- `_crew_scratch/tomas/` deleted (`s1.py`, the plugins `qa_defect.py` and `qa_reverse.py`). `_crew_scratch/` itself left.
- My pytest folders (`<Projects>\_pytest_tmp\qa_r7_*`) deleted. Others there (`l1`, `l2`, `l3a` to `l3c`, `l3cases`, `lp1` to `lp5`, `lt1` to `lt7`) were seen and left.
- No test container running at the end. `logs/decisions.jsonl` unchanged at 4,098 lines.
- Both branches checked out as found; nothing committed. This note is untracked.

## About my brief
- My brief says a test that passes with the feature broken is a finding. This round, three defects passed without breaking the feature (no order's cost changed). The brief could say to separate "the feature broken" from "the code changed" when ranking such a defect.
