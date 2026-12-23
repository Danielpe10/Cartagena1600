# c16-qa — the house card's engine half (A29 (2), PR #196) — 2026-12-23
**Status:** RED — two tests in `tests/whole` fail on the branch, and no check has run on GitHub because the pull request conflicts with `main`. The card's own claims hold in every case I tried, apart from one leak in preview and the gaps below.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (07:23 to 07:42).
**Looked at:** commit ea9e915 on `house-card` (two commits on b1147d1). The working tree is clean apart from the untracked `_wip/`, which is the author's.

## Bottom line
Two things to fix before the PR is marked ready. Add `cards.py`'s line to `c1600/systems/CLAUDE.md`. Move the page test out of `tests/core`, because it imports `c1600.brain`. Then merge `main` (b8c9b85), regenerate `studio/ontology.json` and let GitHub's check run. Everything else is AMBER or smaller. The page and the schema are unchanged, I measured that. Fix preview for a world with no book (F4), strip control characters from the line (F5), and give the save test and the privacy test some teeth (F6).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, single process.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged, 4 s.
- `tests/core/test_house_card.py`: 15 passed, 0.6 s. Together with `test_cabildo.py` and `tests/agents/test_brain.py`, forward and reversed (a collection-reversing plugin): 64 passed both ways.
- Targeted `tests/whole`, `tests/view/test_seat_cards.py`, `tests/agents/test_brain.py`, `test_briefing_review.py` (`-m "not slow"`): 4 failed, 66 passed. Two of the failures come from the branch (F1, F2). The other two also fail on `main` at b1147d1 on this machine (flask is not installed; the seat-card label).
- GitHub: PR #196 is `mergeable: false`, `mergeable_state: dirty`. There are 0 workflow runs on the branch.
- `git fetch`, then `git merge-tree --write-tree origin/main HEAD` (a trial merge; it writes loose objects only). It conflicts in `studio/ontology.json` only, in the import-edge counts. I exported the merged tree with `git archive` into scratch. There: the card tests pass (15), golden is unchanged, and the regenerated ontology passes `--check`.
- The page claim. The author's `_wip/before.jsonl` and `after.jsonl` hold 221 briefings, and all 221 prompts are identical. I rewrote the branch's file with the `cards` key stripped from each turn log before hashing, and compared it with main's: exit 0, "nothing lost". So the world hashes now equal main's on every turn of all five worlds, and the only difference is the new key. `agent_actions.decision_schema` and `orders_open`, for every house with buildings and the Governor, with a cast of three, on `cartagena_1600` s1700 after 3 turns, at both the 1600 and the 1586 start: the same hash on main and on the branch (184 objects).
- Probes (`cartagena_1600` s1700 unless named):
  - preview on a world with no book;
  - turn stamps;
  - the gates for the Governor, an unknown name, a failed house, a lowercase verb, quotes, control characters, 5,000 characters, and two SEEKs in one decision;
  - houses with no buildings (`default`, 5 of 68) and the player;
  - two engines in one process;
  - `options()` after a SEEK;
  - every leaf of `log["cards"]`;
  - the size of the key;
  - the 1586 start (`default` s1700, `cartagena_1600` s42);
  - `worldstate.save` and `load` in the middle, with lines pending;
  - money (`default` s7, 30 turns, six SEEKs a turn);
  - `PYTHONHASHSEED` 1, 2 and 3 (s42, 5 turns, with SEEKs).
- Mutations: 19 defects put back in memory through a `-p` plugin. 17 caught, 2 survived (F6).

## Findings
**F1 (RED, run).** `tests/whole/test_state_pages.py::test_every_system_module_has_its_line` fails: "c1600/systems/CLAUDE.md has no line for: ['cards.py']". Reproduce with `pytest tests/whole/test_state_pages.py -p no:cacheprovider`. It breaks the gate. That folder's own header says a new module gets its line in the same PR. Direction: add the line.

**F2 (RED, run).** `tests/whole/test_areas.py::test_a_test_file_imports_only_what_its_area_may` fails: `{'core/test_house_card.py': ['c1600.brain']}`. The import is at `tests/core/test_house_card.py:189` (`test_seek_is_not_on_the_single_pass_page`). Reproduce with `pytest tests/whole/test_areas.py`. It breaks the gate (C16 areas). Direction: move that test to `tests/agents`.

**F3 (AMBER, run).** The PR cannot merge, so GitHub has run nothing. F1 and F2 would have shown there. `main` moved to b8c9b85 (#195, the engine split). The only conflict is the generated `studio/ontology.json`. `engine.py` merges cleanly, and on the merged tree the card tests and golden pass. Direction: merge `main`, rebuild the ontology (never by hand), and wait for the check.

**F4 (AMBER, run).** Preview leaks a SEEK into the real book when the world has no `cards` attribute.
- Where: `c1600/orders/agent_actions.py:1816` takes `copy.deepcopy(getattr(sim, "cards", None))`, which is `None`. The SEEK then creates the book through `cards.book()` and writes the line. The restore at 1846 is skipped.
- Reproduce: `e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600"); e.run_turn(); del e.cards; aa.preview(e, name, [{"verb": "SEEK", "text": "x"}], e.turn)`. Now `e.cards.lines == {name: [{"turn": 1, "text": "x"}]}`, and the next turn's card and events show it.
- What it breaks: "preview ... nothing is recorded", and the claim that an old save gets an empty book.
- Why not RED: it needs a save from before this change loaded with `force=True` (`tools/agent_cases.py:172` does that) and a preview of SEEK (`brain.on_preview`, :2172) before the world's first turn. Nothing offers SEEK yet.
- Direction: call `cards.book(sim)` before the copy in `preview`.

**F5 (AMBER, run).** A line made only of non-printing characters passes the shape gate, and terminal and bidi controls reach the public card.
- Reproduce: `aa.apply_orders(e, name, [{"verb": "SEEK", "text": "\x01\x02\x03"}], e.turn)` gives `applied: True`, and the card shows `'\x01\x02\x03'`. `"SEEK \x1b[31mrojo\u202e"` passes with the ESC and U+202E kept.
- Why: `messages.clean_words` removes only `\x00` and whitespace (`c1600/systems/messages.py:26`). The claim "never an empty one" is tested only with `"\x00 \n "` (`test_house_card.py:111`). Letters already share this cleaning. The card is new in that every house and the spectator read it.
- Also: text and JSON give different lines for a quoted input (`SEEK "socios"` becomes `socios`, while `{"text": "\"socios\""}` becomes `'socios'`).
- Direction: drop the Unicode "C" categories from the card line, and test it.

**F6 (AMBER, run). Two tests pass with the defect in.**
- (a) `test_a_world_saved_before_the_cards_gets_an_empty_book_and_the_book_is_saved` pickles `e.cards` alone. With `SimEngine.__getstate__` patched to drop `cards`, a world save loses every line, and all 15 tests still pass. (A real `worldstate.save`/`load` in the middle does keep the lines, the pending events and the next four logs exactly: run.)
- (b) The privacy test checks the card's top-level keys and three fields of each hold. With the house's whole inventory added inside every hold, all 15 still pass (A32).
- Caught: no rate gate, no shape gate, no cleaning, no cut, no line cap, turn+1, events not cleared, razed counted as making, a failed house carded, cash at the top level, the grammar not filtering `loop`, `orders_open` offering SEEK, preview not restoring, the book's pickle dropping lines, rule houses writing lines, the Governor allowed.
- Direction: round-trip through `worldstate.save`/`load` (to a path inside the repository), and assert the exact key set of a hold.

**F7 (AMBER, run).** The player's house has no card and no way to write a line. This adds to two rulings not yet built, A3 and A4.
- Run: `e.player` is not in `e.agents`. `aa.apply(e, player, "SEEK socios", e.turn)` is refused at standing with "no dirige una casa". `tl["cards"]["cards"]` has no entry for the player.
- The rule houses never write a line either (A3: every verb an agent can use, the house rule can use).
- The documents say "every live house's card". Direction: name both gaps in A29's row, or see the Ask.

**F8 (AMBER, doc; read and run).** The documents say every line is kept, and the book keeps 20.
- Where: "every line kept with its turn" in `docs/project/DECISIONS.md` A29, `docs/agents/STATE.md` (A29 row) and the `cards.py` docstring.
- What the book keeps: the latest `BOOK_MAX_ENTRIES` (20) a house. Run: 30 turns of SEEK leave 20.
- Where every line is: only in the turn log, once, as an event of the following turn.
- Direction: say that.

**F9 (low, run; for Danilo).** A line given at `e.turn` T is stamped T and appears in the log of turn T+1 (run: given at turn 1, so log turn 2, event turn 1, `seeks_since` 1). The guild's, Cabildo's and family's books stamp the log's own turn (`2026-12-22_c16-qa_memorable-books.md`: "No event's own turn differs from its log's turn"). This is deliberate: the test asserts it, and it matches the decision record. But a reader of `log["cards"]["events"]` meets two conventions. Direction: write the rule in `cards.py`, or stamp the log's turn.

**F10 (low, read).** Definitions are now held twice.
- `cards._MAKES`/`_TAKES` (`c1600/systems/cards.py:24-25`) copy `agent_actions._OUTPUT_ATTR`/`_INPUT_ATTR` (`agent_actions.py:52-53`). The layers forbid the import, but the table could live in the world layer, imported by both.
- `BOOK_MAX_ENTRIES` (`config.py:2235`) now caps two books: a change to the family book's cap moves the card's.

**F11 (outside the change, run).** `agent_actions.orders_open` raises `AttributeError: 'Merchant' object has no attribute 'buildings'` (in `partners`, `agent_actions.py:2512`) when asked for a merchant. The same happens on `main`. A merchant may SEEK (run: passed), so the loop will meet this.

## Acknowledged
- K11: the save grows with the turn log. The `cards` key adds about 10,460 characters a turn on `cartagena_1600` (4.9% of the log) and about 15,250 on `default` (5.4%), and it repeats every hold every turn.
- K3: an old save loads only with `force=True` (it bounds F4).

## Checked and sound
- The page and the schema, from the briefing compare and the schema hashes above.
- `action_grammar("house")` and `("governor")` leave SEEK out; `action_grammar()` has it.
- `options()` after a SEEK: the real book is untouched, the projection runs on its pickled copy, and the event lands on the next turn.
- The gates. The Governor, an unknown name and a failed house: standing. A second SEEK in a decision: rate. JSON text that is not a string: shape. 5,000 characters are cut to 140. Each decision is recorded with its gate.
- Two engines keep separate books, and the rest of their logs are equal.
- `PYTHONHASHSEED` 1, 2 and 3 give the same log hash.
- The 1586 start:
  - `default` s1700: 21 razed, 21 damaged, 29 sound. `cartagena_1600` s42: 13, 13, 21.
  - The holds match the buildings.
  - No good is made that is missing from the card.
  - The 18 and 11 houses whose buildings are all razed make nothing.
  - A damaged building is listed as making, which is true at 0.6 of its output.
- No numeric leaf in `log["cards"]`. The leaves are kind, name, good, condition and material of each hold; makes; takes; seeks; seeks_since.
- Money: the worst unexplained figure over 30 turns of `default` s7 is 0.0.
- Golden moves only `log.cards.*`, with a reason line.
- `engine.run_turn` is not grown: one line in `_snapshots`.
- No magic numbers. No module state but two constant tables.

## Not checked
- The full suite and GitHub's check (the caller asked to keep the CPU light, and no check exists yet).
- The live server and the agent loop. The loop is not built, so I could not try showing cards or offering SEEK.
- A model's answer.

## Asks
1. Should the player's house have a card? Options: the engine part from its buildings now, with SEEK through a gated player route; or leave both to A4 and say so in A29.
2. Is SEEK a loop-only verb outside A3, or should the house rule write a line from its own state?

## Next
- Next: Sofia - a public line that any house writes and every house and the spectator read, with control characters kept (F5); a lying line as an injection channel once the loop shows cards.
- Next: Danilo - the turn a card event carries against the other books (F9), and the stage tables held twice (F10).

## State I left
- Scratch was `_wip/tomas/` in the worktree (the caller's folder; the guide names `_crew_scratch/tomas/`). It is deleted, the merged export with it. The author's `_wip/` files I read and left as they are.
- `git merge-tree --write-tree` added loose objects.
- The test runs appended to `logs/_test_decisions.jsonl` and left `__pycache__/` folders, in `c16-card` and in the `c16-card-main` checkout, where I ran four test files to compare with main.
- Nothing committed.

## About my brief
- The brief's suggestion names `agent_actions._ON_COPY`. No such name exists anywhere in the repository.
- The guide puts scratch in `_crew_scratch/<name>/`, while this machine's caller put it in `_wip/`. I followed the caller.
- Level 3 asks for the full suite. With the CPU taken and no check on GitHub, the gate is the part I could not read.
