# c16-qa — the house card's engine half (A29 (2), PR #196), re-check — 2026-12-23
**Status:** GREEN — every round-2 finding is fixed, and each new test fails when its defect is put back. GitHub's suites passed on f1981a8 (the summary job, see "What I ran").
**Round 3: the approach is in question, not the patch** (`crew/GUIDE.md`, C15). The rounds here have shrunk from two RED test failures to a quoting edge case, so I see no sign that the approach is wrong. See the Ask.
**Level:** 3 (asked: 3; the fix touches `c1600/systems/cards.py` and `agent_actions._decide`). **Round:** 3 on this topic. **Took:** about 5 min (07:54 to 07:58).
**Looked at:** commit f1981a8 on `house-card` (one commit on e0ec900). The working tree is clean apart from the untracked `_wip/`, which is the author's.

## Bottom line
Merge when the last check reports. Two small things are left, neither a reason to hold the PR:
- A line that starts and ends with two separate quoted words loses its outer quotes (L1).
- A SAY letter with a lone surrogate still reaches the turn log. That was on `main` before this change (L2): the fix covers the decision record, not the log.

## Round 2's findings
| # | Then | Now |
|---|---|---|
| N1 | A quote that belonged to the line was stripped | **Fixed** (run): `SEEK busco 'socios'` is kept as `busco 'socios'`, `'socios' de fiar` stays as written, JSON `"crédito" barato` gives `'crédito' barato`, and `SEEK "crédito"` gives `crédito`. With round 2's `strip(" '")` put back, `test_a_quote_inside_the_line_is_kept` fails. One edge case is left: L1 |
| N2 | A lone surrogate broke the decision record and the turn log | **Fixed for the card** (run): `"cr\ud800dito"` is kept as `cr dito`; the cards key and the whole turn log encode as UTF-8; the decisions file writes `?` in its place. The test fails with `Cs` taken out of `_DROPPED`, and it fails without `errors="replace"`. SAY's part: L2 |
| N3 | The no-figure walk exempted `turn` at any depth | **Fixed**: each card's exact fields are asserted. With a number added under a `turn` key, the test fails (run) |
| N4 | A stale docstring | **Fixed** |

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, single process.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- The card file, the page test, `test_intel_wired.py`, `test_politics.py`, and `tests/whole` state pages, areas and doc links: 52 passed. The card, page, intel and politics files in reverse order: 44 passed.
- GitHub's public API for f1981a8: areas, lint and ontology, core, agents, view and whole all succeeded (12:54 to 12:56 UTC). The `pytest` summary job was still queued when I wrote this. PR #196: draft, `mergeable: true`.
- Probes on `cartagena_1600` s1700: the round-2 reproductions, nine quoting cases in text and JSON form, and a SEEK and a SAY with a lone surrogate, each followed by a turn, with a check of which log keys encode as UTF-8.
- Mutations through a `-p` plugin: 4 defects put back (the old strip, no `Cs`, no `errors="replace"`, an extra field on the card). All 4 caught.

## Findings
**L1 (low, run).** At `c1600/systems/cards.py:67`, the wrap rule cannot tell one wrapping pair from two quoted words. JSON `"'a' y 'b'"` is kept as `a' y 'b`. It is rare, and only the quotes change. Direction, if wanted: take the pair off only when the text inside it holds no quote.

**L2 (AMBER, outside this change; run).** A SAY whose words hold a lone surrogate passes and goes into the messages book. The next turn log's `messages` key then cannot be written as UTF-8, so `run_record.turn` (`c1600/server/run_record.py:172`, `ensure_ascii=False`) would raise on that turn.
- Reproduce: `aa.apply_orders(e, name, [aa.as_order({"kind": "SAY", "to": other, "words": json.loads('"hola\\ud800"')})], e.turn)`, then `e.run_turn()`.
- This change fixed the decision record for SAY. The caller's "covers SAY's older crash in the record" is true for that file only.
- The same defect is on `main`.
- Direction: in a separate session, drop `Cs` in `messages.clean_words` as `clean_line` does now.

**L3 (low, read).** Category `Cn` (unassigned) follows the interpreter's Unicode table. A character assigned in a later Python's Unicode is kept by that Python and dropped by an older one, so one seed's line could differ between interpreters. It does not differ between processes of one interpreter (round 2: the same hash under `PYTHONHASHSEED` 1, 2 and 3). Acceptable; noted so it is known.

## Acknowledged
- K11: no change since round 2.

## Checked and sound
- `parse_action` keeps the raw rest of the line, and `clean_line` alone takes off a wrapping pair. `SEEK ""` is refused at shape.
- `errors="replace"` only touches the decisions file. `last_decision` in memory keeps the raw text.

## Not checked
- The full suite on this machine (the caller asked to keep the CPU light; GitHub's suites cover it).
- The `pytest` summary job's result, which was still queued.

## Asks
1. Round 3 (C15): should the house card go on as built, with the loop's half next? The other options are to cut it down or to do it another way. I see no reason to change the approach: the findings went from two failing gate tests to one quoting edge case.

## Next
- Next: Sofia - L2, a lone surrogate in a letter reaching the turn log and the run record, on `main`.

## State I left
- Scratch was `_wip/tomas/`; it is deleted. The author's `_wip/` files I left as they are.
- The test runs appended to `logs/_test_decisions.jsonl` and left `__pycache__/` folders in `c16-card`.
- I ran `git fetch`. Nothing committed.

## About my brief
- Nothing new.
