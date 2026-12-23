# c16-qa — PR #187, a ruin as a mark and the Cabildo's and family's books (engine half) — 2026-12-22
**Status:** RED — after any ruin the single-pass page changes: the ruin is written into the pair's last events, so the "Who you deal with" tab shows "X quebró" and moves the ruined house ahead of a live one. That breaks A31 (1) and the claim that the page is unchanged. The books and the marks themselves hold in every run I built.
**Level:** 3 (asked: 3; `c1600/systems/*`, `c1600/sim/engine.py`, `config.py`, `tests/golden/`). **Round:** 1 on this topic. **Took:** about 25 min (16:44 to 17:09), kept to one process at a time.
**Looked at:** commit 8cde574 on `memorable-books` (merge base 12a1371 = `origin/main`); 8cde574 changes only documents compared with 187a426. Working tree clean apart from the caller's untracked `_wip/`.

## Bottom line
Do not mark it ready yet. Finding 1 is a small fix: write the ruin as a mark only, not as a pair event. The fix also needs a world with a ruin in the briefing sets or a test, because the caller's sets hold no ruin and so could not catch it. The rest: city figures, money, the books against the events, save/load and old saves all hold. Findings 2 to 7 are AMBER, can go in the same pull request, and are small.

## What I ran
Interpreter: the one the caller named, for the probes; tests in the `cartagena-game` image with `--cpus=1`.
- Gate: GitHub's check on 8cde574: all seven jobs passed (lint and ontology, areas, core, agents, view, whole, pytest). The check on 187a426 was cancelled when 8cde574 was pushed. Locally: `build_ontology.py --check` up to date; `tools/golden.py` "golden run unchanged".
- New file alone: 10 passed (5.6 s). Reverse order, one process, plugin reversing the items: `test_memorable_books`, `test_memorable_events`, `test_cabildo`, `test_calidad`, `test_dealings_line`, `test_laurels_and_wants`, `test_politics`, `test_worldstate`, `test_prologue` (core), `test_briefing_bound`, `test_brain_cabildo`, `test_brain_calidad`, `test_memory_long_run` (agents): 153 passed, 1 min 50 s.
- A probe ran the branch and main (`git archive origin/main` into scratch) in the same way and hashed each turn log, with the new keys taken out (`cabildo.book`, `people.books`, `votes` on closed motions, `house` on BANKRUPTCY, `why` on guild events, `ruined` marks and counters, and the guild book's `ruined` read back as `left`). It compared the pair events apart. On the branch it rebuilt both books from the turn's events, every turn, and checked each ruin's marks:
  - `cartagena_1600` s1700 120 turns, s42 300; `default` s7 200; `frontier` s3 120; `ciudad` s99 120. Stripped hashes are equal to main's on every turn of all five runs. Unexplained money is 0.0 in all of them. The books agree with the events, with 0 differences, across 40 to 49 marriages a run, up to 160 successions, 28 probanzas, 147 births, 130 deaths, 584 seated votes, and every motion outcome (vetoed 9, lapsed 2, failed 11). No event's own turn differs from its log's turn. Nine real ruins happened (`default` s7 five, `ciudad` s99 four). Each marked every pair of its house on its turn. The probe flagged two pairs in which both houses had failed, and that was my check's error.
  - Save and load at turn 110 of `default` s7, after a ruin, run on to 130: the full hash is the same as the unbroken run. `PYTHONHASHSEED` 1 and 2: same full hash.
  - Old save: main's tree saved `cartagena_1600` s1700 at turn 40. The branch loads it (`force=True`) and runs on to 120. Turns 41 to 120, stripped, are the same as the branch's unbroken run, and the books start at the load.
  - Forced cases (`cartagena_1600` s1700): Minas del Chocó, an alcalde with 25 pairs, was ruined on turn 16, recovered on 24 and ruined again on 34. Its mark reads n 2, first 16, last 34; a pair made on turn 33 got a fresh n 1 at 34; unseated 2, `unseated_why` "quiebra". A grain chain was killed over and over (finding 2).
  - Dealings tabs (`cerebro_cartagena.relation_lines`) for all 56 houses and the Governor, every turn, `default` s7 170 turns, branch against main (finding 1).
- Tests tested (monkeypatch plugins, no edits): the Cabildo's book dropping vetoed, enacted, lapsed and unseated: 2 tests fail. The family's book handed out live: 1 fails. A second ruin not entered: **all 54 pass** (finding 3). The ruin kept off the pair's events: all 54 pass.

## Findings
1. **RED: a ruin changes the frozen page** (run). `relations.py:132` calls `_count(..., "ruined", turn, "quebró")`. Because the text is not empty, `_count` (`relations.py:60-61`) also appends `{"turn", "by", "text": "quebró"}` to the pair's last six events. `lines_for` (`relations.py:303`, `314-317`) sorts a house's pairs by their last event and prints that event. After a ruin, every counterpart of the ruined house sees it jump to the top of the recent pairs, with "Last (turn 101): La Casa Flamenca quebró.".
   - `default` s7, 170 turns: 799 of 11,730 tabs differ from main's, across 32 houses, from turn 101 to the end. In 724 of them a live counterpart that main shows is pushed off the tab by the ruined house. The Governor's tab did not change.
   - Pair event windows lost older events to the ruin on 237 pair-turns (`default` s7) and 167 (`ciudad` s99).
   - With the ruin as a mark only (text kept off the pair's events), 0 tabs differ and the 54 tests still pass.
   - The caller's briefing sets hold no ruin: 0 lines with "quebró", "has collapsed" or "Quiebra " in either `_wip` file. That is why they compared identical.
   - Reproduce: `default` seed 7, 170 turns, in `golden.clean_room(())`. Each turn, call `cerebro_cartagena.relation_lines(tl, name)` for every house, on both trees, and compare. Turn 101, Vega de Torquemada: main shows Bodega Castillo; the branch shows La Casa Flamenca "quebró".
   - Breaks: A31 (1) (the single-pass page frozen, no new lines); claim 5; "the single-pass page does not show them" (`docs/agents/AGENTS_AND_WORLD.md:222`). Under a model cast the prompts change, and the error says nothing.
   - Direction: mark the ruin without a pair event, and put a world with a ruin in the briefing compare or in a test.
2. **AMBER: a name used again is marked wrong** (run). `_was_bankrupt` (`engine.py:3184-3191`) reads the first agent of that name in the last log. `_respawn_dead_chains` gives every new house of a chain the same name ("Nueva Panadería", `engine.py:1743`).
   - Forced on the grain chain from turn 7 (`cartagena_1600` s1700, 40 turns): five houses named Nueva Panadería were founded and all failed. Only the first failure (turn 8) has a BANKRUPTCY event and so a `ruined` mark. The failures on turns 16, 25, 33 and 41 have neither.
   - The pair "La Casa Flamenca|Nueva Panadería" (since 8) shows `ruined` n 1, last 8 for every later house of that name. The new house's other pairs carry the defaults only.
   - The name-keying is older than this change (`relations._ruined` says so). The mark makes it permanent: a live new house carries its namesake's ruin, and its own ruin is not recorded.
   - Direction: decide the failure by the agent, not its name (the BANKRUPTCY event goes too), or say in the ledger paragraph that a mark belongs to a name.
3. **AMBER: no test of a second ruin** (run). With a plugin that drops a ruin when the pair already has one, `test_memorable_books`, `test_memorable_events`, `test_cabildo` and `test_dealings_line` all pass (54). The claim holds in the forced run (n 2, first 16, last 34). Direction: one test that ruins, recovers and ruins a house again and reads `n` and `last`.
4. **AMBER: "deaths" counts some deaths only** (read, counted in runs). `people.py:303-307` writes a death event only for a wife or a child aged 12 or more. A head's death is a succession, and a younger child dies with no event. The `book_of` docstring (`people.py:63-66`) says the book "keeps ... the dead", but it counts them, and only those. The PR's and `AGENTS_AND_WORLD.md`'s "births and deaths counted" read as all deaths. Direction: name what is counted, or count a head's death with the succession.
5. **AMBER: two counts of a councillor's votes disagree** (read; counted in runs). The book's `aye` includes the mover's own aye, which `move` sets (`cabildo.py:227`, `{by: True}`), so a house that moves a motion "votes aye" without casting a vote. `laurels` counts `motion_voted` without the mover (`laurels.py:87-90`). The two differ by the motions moved: 23 in `cartagena_1600` s1700 over 120 turns, out of 184 seated votes. Direction: say which one the book means, or leave the mover's vote out.
6. **AMBER: documents** (read).
   - `docs/agents/AGENTS_AND_WORLD.md:222` still says "of the ten kinds `relations.MEMORABLE`"; it has eleven since this change. The same line says the single-pass page shows none of it, which is false while finding 1 stands.
   - `docs/project/DECISIONS.md` A29 and `docs/agents/STATE.md:105` say "the loop's tools hold to it", in the present tense. No such tool is on `main` (`c1600/brain/books.py` is on `books-l0` only). Write "will hold to it".
   - I cannot tell whether Daniel said the quoted words in A29 ("Confirm the Cabildo book open to all, family book to kin"). The two cells agree with each other, with the coordinator's message, and with the PR's proposal.
   - The PR body says the golden run moved "the cabildo, people and relations logs". `tests/golden/rule_city.json` moves only `log.cabildo.*` and `log.people.*`, because the golden runs have no ruin.
7. **AMBER, small: where the new constant sits** (read). `config.py:2000`: `BOOK_MAX_ENTRIES` sits inside the guild block, between `GREMIO_MAX_BREACHES` and `GREMIO_BAN_TURNS`. Only the family's book uses it, and its name suggests every book. Direction: move it beside the people constants, or name it for the family's book.

## Acknowledged
- K3 (a save is a pickle tied to the code version): main's save loads only with `force=True`, within its limit.
- K11 (a save carries the whole turn log): the books add about 5% (below), within its limit.
- K5 (the golden run reaches no failed house): it is why finding 1 leaves the golden run untouched.

## Checked and sound
- Money: no changed line moves money. Unexplained 0.0 in all runs, the forced ones included. Rule-city figures and every stripped turn log are equal to main's on four rosters, up to 300 turns.
- Cabildo's book: the per-house counts equal the events every turn. Votes come only from councillors seated at the tally, and ayes and nays equal the event's counts. The book outlives the seat. The earlier turn's log is a copy.
- Family's book: both sides of each marriage; the cap keeps the latest entries; the counts are uncapped; the rows are copies.
- One turn per deed: both books stamp the log's turn. A ruin's mark, the guild's `ruined` entry and the Cabildo's "quiebra" unseat fall on the same turn.
- Readers: `cerebro` (Cabildo events by kind, `people.events`, `households`), `chronicle`, `laurels`, `residencia`, the seat tools (`households` only), the spectate state (its `people` is the map's people, not the simulation's) and `ticker` read named keys. None iterates the new keys, and the `house` on BANKRUPTCY changes no ticker line. `POST /turn` (`play_server.py:245`) and the run record carry the whole log.
- Size: at the last turn the new books are 23,850 of 493,318 characters (`cartagena_1600` s1700, turn 120) and 39,014 of 623,562 (s42, turn 300, 6.3%). Over a whole run the log grows 5.2% against main (s42, 300 turns) and 4.9% (`default` s7, 200 turns). Every book is bounded (counts per house; lists capped at 20). The cap is far above what 300 turns reach.
- No module or class state added; there is no new random draw. Old saves still run: the books start at the load, as `AGENTS_AND_WORLD.md` says.

## Not checked
- `ruff` locally (not in the interpreter); GitHub's lint job passed on 8cde574.
- The full suite locally (CPU limit); GitHub ran it on 8cde574.
- Regenerating the briefing sets (the caller asked not to); finding 1 came from the dealings tab built directly, not from the full briefing.
- The live server, the spectate page and a model cast (no flask in the interpreter; no paid calls).

## Asks
- None for Daniel. Finding 2's choice (fix it, or document a mark as belonging to a name) can be made in the session.

## Next
- Next: Danilo - what a Cabildo "aye" is (the book counts the mover's own; laurels' `motion_voted` does not), and what "deaths" counts in the family's book (findings 4, 5).
- Next: Bruno - the Cabildo book's `alcalde`+`regidor` per house against laurels' `election_won`, which should agree.

## State I left
- `_crew_scratch/tomas/` (probes, plugins, main's export, run outputs, a save) deleted. `_crew_scratch/` itself left.
- The caller's untracked `_wip/` seen and left. Nothing written to `logs/` (`logs/decisions.jsonl` was last written before I started). No process left running; port 8090 and other worktrees not touched.

## About my brief
- The brief says to check claims with the briefing sets. Those sets hold no failed house, so a change to what a ruin does cannot show in them. A failure-forced world in `tools/agent_briefings.py` would close that gap.
