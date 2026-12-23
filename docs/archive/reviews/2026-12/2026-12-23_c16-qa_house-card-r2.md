# c16-qa — the house card's engine half (A29 (2), PR #196), re-check — 2026-12-23
**Status:** AMBER — GitHub's gate is green on e0ec900 and every round-1 finding in this change is fixed or ruled on; the F5 fix brings a small defect of its own, and one character class still gets through.
**Level:** 3 (asked: 3; the fix touches `c1600/systems/cards.py` and `agent_actions.preview`). **Round:** 2 on this topic. **Took:** about 10 min (07:46 to 07:56).
**Looked at:** commit e0ec900 on `house-card`; the fixes are c6d91ef and e14934b, the merge of `main` is 506ee2d, and e0ec900 itself changes documents only. The working tree is clean apart from the untracked `_wip/`, which is the author's.

## Bottom line
Mergeable on the gate. The PR is `mergeable: true, clean`, and all seven checks passed on e0ec900. Two small defects in `cards.clean_line` are worth fixing before or soon after the merge. (N1) It strips a quote that belongs to the text. (N2) It lets a lone surrogate through, which then breaks the decision record and the run record. One question for Daniel stays open: should a rule house write a line (A3)?

## Round 1's findings
| # | Then | Now |
|---|---|---|
| F1 | `c1600/systems/CLAUDE.md` had no line for `cards.py` | **Fixed** (run: `test_state_pages.py` passes) |
| F2 | The page test in `tests/core` imported `c1600.brain` | **Fixed**: the test is now `tests/agents/test_house_card_page.py` (run: `test_areas.py` passes) |
| F3 | The PR conflicted with `main`; no check had run | **Fixed**: merge 506ee2d. All seven checks passed on e0ec900 (areas, lint and ontology, core, agents, view, whole, pytest; 12:48 to 12:50 UTC) |
| F4 | A preview leaked a SEEK into a world with no book | **Fixed** (run: the round-1 reproduction leaves `e.cards.lines == {}`, and the next card is empty). The new test fails when round 1's preview is put back |
| F5 | Control characters passed the shape gate | **Fixed for Cc and Cf** (run: `"\x01\x02\x03"` and `"\u200b\u200e"` are refused at shape, and ESC and U+202E are dropped). **Changed:** see N1 and N2 |
| F6 | Two tests passed with the defect in | **Fixed**: dropping `cards` from the saved world, and a stock dict inside each hold, now fail the tests. See N3 for one gap that is left |
| F7 | The player and the rule houses write no line | **Changed**: the player's card is left for later (Daniel, 2026-12-23, recorded in A29 and in the agents STATE row). Whether a rule house writes a line is still the Ask below |
| F8 | "every line kept" was in three documents | **Fixed**: they now say "each line an event once, the latest 20 kept". Missed: the module docstring of `tests/core/test_house_card.py:7` still says "every line is kept with its turn" |
| F9 | Two conventions for the turn | **Fixed**: a line is stamped with the turn of the log it first appears in (`{turn, given, text}`), and the decision record keeps the turn it was given. Run: 6 turns with a preview between each write and its log, and a save and load in the middle. In every one, the event's turn equals the log's turn, `seeks_since` equals the log's turn, the book's entry is `{turn: log, given: e.turn, text}`, and the record's turn is the turn given |
| F10 | The stage tables are kept twice | **Acknowledged in code**: a comment at `cards.py:74`. Still two tables |
| F11 | `orders_open` crashes for a merchant (on `main` too) | **Still open**, outside this change. The caller will propose a separate session |

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, single process.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- The card file, the page test and five `tests/whole` files (state pages, areas, ontology, doc links, small defects): 35 passed. The card, page, cabildo and brain files in reverse order: 68 passed.
- GitHub's public API: PR #196 is at head e0ec900, draft, `mergeable: true`, `clean`. 7 check runs, all success.
- The page and the schema at the head, against the `c16-card-main` checkout at b1147d1:
  - `decision_schema` and `orders_open` for every house with buildings and the Governor, at the 1600 and 1586 starts: the same hash (184 objects).
  - The briefings rewritten with `cards` stripped from each log, compared with `_wip/before.jsonl`: "worlds: the same, turn for turn", 221 paired, nothing lost. The merged engine split leaves every turn as it was.
- Probes (`cartagena_1600` s1700 unless named):
  - the round-1 reproductions of F4 and F5;
  - quotes, in text and JSON form;
  - a lone surrogate in the JSON text, beside the same in a SAY;
  - the stamps over 6 turns, with previews and a save and load;
  - money, `default` s7, 30 turns with six SEEKs a turn: worst unexplained 0.0;
  - two engines in one process: separate books;
  - `PYTHONHASHSEED` 1, 2 and 3 (s42, 5 turns, with SEEKs): one hash.
- Mutations of the new tests, through a `-p` plugin: 11 defects, 10 caught. The defects: round 1's preview, a saved world without the book, private stock in a hold, a head count on the card, no Cc/Cf filter, the stamp at the given turn, the rate gate on the wrong field, the copy being the city itself, a load that drops lines not yet in a log, and events repeated each turn. One defect survived (N3).

## Findings
**N1 (AMBER, run). `clean_line` strips a quote that is part of the line.** At `c1600/systems/cards.py:87`, `.strip(" '")` takes off every apostrophe at either end, not only a pair that wraps the line. Results:
- `SEEK busco 'socios'` is kept as `busco 'socios`;
- `SEEK 'socios' de fiar` is kept as `socios' de fiar`;
- `{"verb":"SEEK","text":"\"crédito\" barato"}` is kept as `crédito' barato`.

Every house and the spectator read a line the house did not write, and nothing says so. The test only checks a line wrapped whole (`'"crédito"'`). Direction: strip one pair of quotes only when it wraps the whole line, and test a quote inside the line.

**N2 (AMBER, run). A lone surrogate gets through the card's cleaning and then breaks the records.** Reproduce with `aa.apply_orders(e, name, [{"verb": "SEEK", "text": json.loads('"cr\\ud800dito"')}], e.turn)`, with `DECISIONS_FILE` pointing at a real file.
- The line is written into the book first. Then `_decide` raises `UnicodeEncodeError` (`agent_actions.py:337`: `ensure_ascii=False`, utf-8).
- The line then stands on the card every turn. Each later turn log cannot be encoded as UTF-8, and `run_record.turn` (`c1600/server/run_record.py:172`) would raise on every turn after that.
- A SAY with the same character fails the same way when it is recorded, so the class is older than this change (`messages.clean_words`). The card adds a way in that lasts.
- A model must emit a `\ud800` escape, which is valid JSON.

Direction: add `Cs` (and perhaps `Co`, `Cn`; `\ue000` passes today) to `clean_line`'s categories. The same fix for `clean_words` is for another session.

**N3 (low, run). The no-figure walk exempts any key named `turn` or `seeks_since`, at any depth.** At `tests/core/test_house_card.py:240`, a number added to every card under a key `turn` passes all 18 tests. The card's own key set, as opposed to the engine part's, is never checked. Direction: assert each card's exact keys, and exempt only `seeks_since` at the card's top level.

**N4 (AMBER, doc; read).** The module docstring at `tests/core/test_house_card.py:7` still says "every line is kept with its turn" (left over from F8).

## Acknowledged
- K11: the `cards` key adds about 5% to each turn log. That was measured in round 1; the fix does not change the size.

## Checked and sound
- Pending lines keep their identity through `preview`'s deepcopy and through pickling. After either, the snapshot stamps the entry in the book as well as the event (run).
- `seeks()` gives `turn: None` until a line is in a log. The rate gate reads `given`.
- A SEEK on `aa._clone(e)` stays on the copy (the new test fails if the copy is the city).
- Lines past the cap are still each an event once (test).
- The test's save file `logs/_test_house_card.sav` is gone after the run.

## Not checked
- The full suite on this machine (the caller asked to keep the CPU light). GitHub's check ran it on e0ec900.
- The live server and the agent loop, which is not built.

## Asks
1. Should a rule house write a line from its own state (A3), or is SEEK a verb for the loop only, outside A3? Options: a rule line now; a line when the loop is built; exempt it in A3's row.

## Next
- Next: Sofia - a line on a public card that no one checks, once the loop shows cards to models (an injection channel), and N2's surrogate in the record writers.

## State I left
- Scratch was `_wip/tomas/`; it is deleted. The author's `_wip/` files I left as they are.
- The test runs appended to `logs/_test_decisions.jsonl` and left `__pycache__/` folders in `c16-card`, and in `c16-card-main`, where I ran the schema probe.
- I ran `git fetch`. Nothing committed.

## About my brief
- Nothing new since round 1.
