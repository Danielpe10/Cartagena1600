# c16-qa — PR #187, a ruin as a mark and the Cabildo's and family's books (re-check after the fix) — 2026-12-22
**Status:** GREEN — the RED is fixed: on the run that showed it, 0 of 11,730 dealings tabs differ from main's, and the new tests fail when the old behaviour is put back. Findings 3, 4, 5 and 7 are fixed and finding 6 is fixed in the repository. Finding 2 is now written down as asked; two small wording points remain, and neither raises the status.
**Level:** 3 (asked: 3; the fix touches `c1600/systems/relations.py`, `cabildo.py`, `people.py`, `c1600/sim/config.py`, `tests/golden/`). **Round:** 2 on this topic. **Took:** about 9 min (17:08 to 17:17), one process at a time.
**Looked at:** commit aba2d96 on `memorable-books` (merge base 12a1371 = `origin/main` after a fetch). Working tree clean apart from the caller's untracked `_wip/`.

## Bottom line
The fix does what it claims. A ruin no longer reaches the pair's last events, so the single-pass page is the same as main's again. The Cabildo's book and laurels now give the same vote counts, house by house, on four worlds. The gate is green on this commit. Nothing blocks marking it ready. The two wording points below can be fixed in passing or left alone.

## What I ran
The interpreter was the one the caller named. All runs used `golden.clean_room(())`.
- **Gate:** GitHub's check on aba2d96 passed all seven jobs (lint and ontology, areas, core, agents, view, whole, pytest). Locally, `build_ontology.py --check` reported "up to date" and `tools/golden.py` reported "golden run unchanged".
- **Round 1's reproduction (F1):** `default` seed 7, 170 turns, main (the `c16-books-main` checkout at 12a1371) against the branch. Each turn I took `cerebro_cartagena.relation_lines` for every house, and for the Governor by recency. Result: **11,730 tabs, 11,422 of them not empty, 0 differ.** The same five ruins happen in both (turns 101, 119, 127, 154 and 166), and unexplained money is 0.0. I repeated it on a second roster, `ciudad` seed 99, 120 turns, with four ruins: 8,280 tabs and 0 differ. Each run took about 10 s.
- **F5 against laurels:** I compared the book's `aye` + `nay` per house, the laurels deed `motion_voted` per house, and the votes of the carried and failed events without the mover. On `cartagena_1600` s1700 over 120 turns all three are 161, 0 houses differ, and 23 of the mover's own ayes are left out (round 1 had 184 = 161 + 23). The other worlds give the same result: `default` s7 200 turns 203/203/203 (29 left out), `ciudad` s99 120 turns 70/70/70 (10), and `cartagena_1600` s42 300 turns 511/511/511 (73). In every one, 0 houses differ.
- **Save and load:** the branch, `default` s7, saved at turn 110 (after the first ruin), loaded and run on to 170. Every turn log's full hash equals the unbroken run's.
- **Tests:** `test_memorable_books.py` alone: 12 passed (3.8 s). In reverse order, in one process, I ran round 1's thirteen files (core: memorable books and events, cabildo, calidad, dealings line, laurels and wants, politics, worldstate, prologue; agents: briefing bound, brain cabildo, brain calidad, memory long run): 155 passed in 1 min 27 s (round 1 had 153, and the 2 new tests make up the difference).
- **Tests tested:** I loaded a pytest plugin over the four book and event files (56 tests), with no edits to the code:
  - A ruin told again (`told` forced True): 2 fail, `test_a_ruin_leaves_the_page_as_it_was` and the real-run ruin test.
  - The mover's own aye counted again: 2 fail (the two Cabildo book tests).
  - A second ruin dropped: 1 fails, `test_a_house_ruined_twice_is_one_mark_counted_twice`. In round 1 all of them passed.

## Earlier findings
1. **Fixed** (run). `relations.py:139` passes `told=False`, and `_count` (`relations.py:64`) appends a pair event only when `told`. The branch's code diff in `relations.py` against main is the eleventh MEMORABLE kind and the ruin loop, nothing else. The mark keeps its `text` "quebró", and no page reads it. Tabs are equal on two rosters with nine ruins between them.
2. **Changed: written down, as round 1 offered** (read). `docs/agents/AGENTS_AND_WORLD.md` §9 now says that pairs are keyed by name and that a re-founded chain shares the old house's pairs and marks. Two wording points remain (findings A and B below).
3. **Fixed** (run). The new test fails when a second ruin is dropped.
4. **Fixed** (read). The `PeopleBook.book_of` docstring and `AGENTS_AND_WORLD.md` name the deaths that are counted: a wife's, or a child's at twelve or more (`people.py:302-308`).
5. **Fixed** (run). `cabildo.py:114-116` leaves out the mover's own vote. The book and laurels agree on four worlds (above). The golden run moves only `log.cabildo.*` in its three runs, and the file gives the reason.
6. **Fixed in the repository** (read). "eleven since #187" is right: `relations.MEMORABLE` has 11 kinds. `docs/project/DECISIONS.md` A29 and `docs/agents/STATE.md` now say "will hold to it". The PR body still says the golden run moved "the cabildo, people and relations logs". The relations log does not move, because the golden runs have no ruin (K5). That text is outside the repository.
7. **Fixed** (read). `config.py:2219` sits beside the marriage constants, and its comment names the family's book.

## Findings (new, at the level of the fix)
- **A. Small, wording: the F2 comment implies a later ruin of that name will be told** (read; run in round 1). `relations.py:131-134` says "the engine tells a second ruin of that name only once the first house is gone from the log". In a rule-driven city nothing removes a failed house from `engine.agents`:
  - `_respawn_dead_chains` counts the failed finishers in the list and appends the new house (`engine.py:1709-1750`);
  - the only `agents.remove` is for a player's abandoned work (`engine.py:993`);
  - the log lists every agent (`engine.py:3046`);
  - `_was_bankrupt` (`engine.py:3188-3191`) finds the old, failed house first.

  So a namesake's own ruin is never told and never marked. Round 1's forced run showed this: five failures of "Nueva Panadería" and one event. The ledger paragraph in `AGENTS_AND_WORLD.md` says the new house shares the old one's marks, but not that its own ruin goes unmarked. I am not raising the status: the behaviour predates this change and the comment is true as a conditional. Direction: say "never, while the failed house stays in the list (it always does)", or decide the failure by the agent.
- **B. Small, outside the repository: the PR body** (read). Besides the golden line in item 6, it still says "`births` and `deaths` counted" with no qualifier. Direction: correct both lines when the body is next edited.

## Acknowledged
- K5 (the golden run reaches no failed house): it is why the golden run cannot see findings 1 and 2. The tab comparisons above cover the gap.

## Checked and sound
- Money: unexplained is 0.0 in all six runs. No changed line moves money.
- Same seed, same log: the full hashes after a save and load equal the unbroken run's.
- No module or class state added, and no new random draw. The new keyword `told` defaults to True, so every other caller behaves as on main.
- `in_play` reads no pair events. Neither `_pair_parts` nor the "also, not counted" list reads `by[...]["ruined"]`, so the extra count does not reach the page.

## Not checked
- The full suite locally (CPU limit). GitHub ran it on aba2d96.
- Another `PYTHONHASHSEED` and main's old save loaded on this head. Both were checked in round 1, and the fix adds no saved state and no iteration over a set.
- The briefing sets and a model cast (no paid calls). The tab is the part of the briefing that the change could touch.

## Asks
- None.

## Next
- None needed. Danilo's and Bruno's hand-offs from round 1 are answered by the fix (F4 and F5 now agree with laurels).

## State I left
- `_crew_scratch/tomas/` (probes, plugins, run outputs, a save) deleted. `_crew_scratch/` itself left.
- The caller's untracked `_wip/` seen and left. Nothing written to `logs/` in either checkout: the branch's `logs/decisions.jsonl` was last written at 16:13, before I started, and the main checkout has no `logs/` and a clean `git status`. That checkout was run from with bytecode writing off, and nothing was checked out in it. No process left running. Port 8090 and other worktrees not touched.

## About my brief
- Nothing new. Round 1's point stands: the briefing sets hold no failed house, so a change to what a ruin does needs the tab comparison above or a forced world.
