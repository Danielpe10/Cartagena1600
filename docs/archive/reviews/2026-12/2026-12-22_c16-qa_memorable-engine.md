# c16-qa — PR #184, memorable marks and the guild's book (engine half) — 2026-12-22
**Status:** AMBER — every claim held in the runs I built to break it (city unchanged, money untouched, marks add up, page byte-identical), but two claims are not pinned by any test, the book and the marks give one deed two different turns, and two documents fall short.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`, `gremios.py`, `tests/golden/`). **Round:** 1 on this topic. **Took:** about 45 min, kept light on CPU after the caller asked mid-review.
**Looked at:** commit a391e32 on `memorable-engine` (merge base 4c5f5c6); working tree clean apart from the caller's untracked `_wip/`.

## Bottom line
The engine half is a faithful port of the old branch's `gremios.py` and `relations.py` changes, with the page parts left out. Over 300 turns on two rosters it changes nothing in the city: the turn log with `marks` and `books` taken out hashes the same as main's, turn by turn. It can be marked ready once findings 2 and 3 have a test each. Findings 1, 4 and 5 can go in the same pull request or be recorded for the loop's L1.

## What I ran
Interpreter: the one the caller named; slow suite in the `cartagena-game` image.
- Gate: `build_ontology.py --check` up to date; `tools/golden.py` "golden run unchanged"; `tools/test_fast.py --all` (6 processes, started before the caller's CPU request): 1,302 passed, 4 skipped, 1 failed (`test_run_log` git state, no `.git` in the container; the same failure the pull request reports), 10.5 min. GitHub's check on a391e32: all seven jobs passed (lint and ontology, areas, core, agents, view, whole, pytest). `git merge-tree --write-tree HEAD origin/main` (a trial merge; it wrote loose objects only): clean. Main's four newer commits touch no core file.
- Reverse order (single process, a `-p` plugin that reverses the collected items): `test_worldstate`, `test_sim`, `test_memorable_events`, `test_cabildo` (core) and `tests/agents/test_briefing_bound.py`: 84 passed, 1.8 min. New file alone: 9 passed.
- A probe (scratch) ran the branch and main exported with `git archive` and compared them turn by turn. For every turn it checked: one mark per (doer, deed, subject); only MEMORABLE kinds; first ≤ last ≤ turn; for each pair, doer and kind, the marks' `n` add up to `by[doer][kind]` and no mark has no counter; `flows.unexplained`; and the log sizes.
  - `cartagena_1600` seed 1700, 300 turns, and `default` seed 7, 300 turns: 0 violations, unexplained 0.0. Stripped hash equals main's (`90634e0cce29daa4`, `bf92c09eaae4367c`).
  - `frontier` seed 3 and `ciudad` seed 99, 80 turns each: 0 violations, unexplained 0.0.
  - The golden script, seed 1700, 120 turns, with and without a save and load at turn 12 (`worldstate.save`, `SimEngine.load`): same full hash.
  - The golden script plus a guild formed again on turn 8 and price cuts every third turn from 10 to 37 ("REFORM", 80 turns): 3 breaches each by Casa Aguirre and Compañía de Algodón, both expelled on turn 13. The fines the book records (162.14) equal the treasury's rise inside `settle` (162.14), counted once. Unexplained 0.0; 0 violations. The same run with a save and load at turn 11 gives the same full hash. `PYTHONHASHSEED` 1 and 2 give the same hash as the random seed.
  - Old save: main's tree saved the REFORM run at turn 11. The branch refuses it (code version), loads it with `force=True` and runs to turn 80. Turns 12 to 80, stripped, are identical to main's own continuation.
- Tests tested (monkeypatch plugins, no edits): subject dropped from the key → 2 fail; fine not written in the book → 1 fails; a re-formed guild starting with an empty book → **all pass** (123 in the guild, golden and memorable files); snapshot handing out live mark dicts → **all pass**, and the golden run is unchanged too.
- Briefings: compared the caller's `_wip/before.jsonl` and `after.jsonl` with `tools/agent_briefings.py compare` and directly. All 205 briefings are identical. Every world hash differs, as expected, since the log carries the new keys. I started regenerating both sets myself and stopped it at the caller's request.
- Sizes (`cartagena_1600` s1700, characters of `json.dumps`): `relations` at turn 300 is 363,456 against 342,039 on main (+6.3%), and the whole turn log 633,139 against 611,709 (+3.5%). Over the 300-turn run the sum of all turn logs, which is what `run_record`'s `turns.jsonl` and `run_log`'s `turns.jsonl.gz` hold, is +2.8% (`default` s7: +2.3%). Marks: 81 at turn 300, at most 3 on a pair. `gremios` gains 13 characters a turn when no guild has a book.

## Findings
1. **The book and the marks give one deed different turns** (run). `gremios.py:53-60` writes the book from the event's own `turn`. For an order (LEAVE) that is the turn the order was given, one less than the turn of the log it appears in. `relations.py:57-59` stamps the mark with the log's turn. In the REFORM run, Compañía de Algodón's LEAVE shows `"left": 5` in `turn_log["gremios"]["books"]`, while the pair's mark says `first 6, last 6` and so does the pair's last event. A failed house's leaving (`sweep`), a breach and an expulsion (`settle`) carry the log's turn, so "left" means two different things in the book. Reproduce: in `golden.clean_room(golden.SCRIPT_CAST)`, run `cartagena_1600` seed 1700 with `golden.SCRIPT` for 8 turns and print `[(e["kind"], e["turn"]) for e in tl["gremios"]["events"]]` each turn: the log of turn 6 holds `('left', 5)`; then compare `tl["gremios"]["books"]` with the pair's `marks`. The `turn` field on order-made guild events is older than this change; the new book makes it permanent and puts it beside marks that disagree. Breaks: claim 2's "left/expelled turns right" as a reader joining the two books will see it. Direction: write the book from the log's turn (stamp at `snapshot`, or pass the log's turn), or say in `book_of` which turn it keeps.
2. **"A guild formed again inherits the book" has no test** (run). A plugin that clears `books[good]` when `join` forms a guild passes `test_memorable_events.py`, `test_worldstate.py` (golden), `test_sim.py`, `test_cabildo.py`, `test_abasto.py` and `test_aguada.py` (123 passed). The claim holds in the REFORM run: Algodón's `left: 5` from the first guild is still there after the second guild forms and expels it. Direction: one test that dissolves a guild, forms it again and finds the old entry.
3. **No test stops a later deed from rewriting an earlier turn's log** (run). The snapshots copy each mark (`relations.py:137`) and each book entry (`gremios.py:142`), so a later `_count` leaves the earlier turn's log as it was. With the copy removed, every test passes and so does the golden run: no mark is ever renewed inside the golden runs. Shown directly: as built, a snapshot taken after one default keeps `n = 1`; with the defect it shows `n = 2, last 9` after a second default. Breaks: nothing now; a refactor that drops the copy would silently rewrite `e.log` and saves. Direction: a test that renews a mark and a book entry after a snapshot and checks the old snapshot.
4. **`docs/agents/STATE.md:98` says the old branch "can go once #184 merges"; it holds work that is on no other ref** (read). These are the handoff `HANDOFF_2026-12-17_agent_memory.md` on branch `memorable-events` (not on `main` under any name) and the page half the loop is to rebuild: `HouseMemory.remember` and the span's deed, `relations.deeds_at`, `in_play` by marks, `_guild_goods_up`, and the bound test's fill. `git ls-remote --tags` shows no `archive/memorable-events`. Breaks: work at risk if the branch is deleted as written. Direction: tag `archive/memorable-events` first, as phase 4a did for three branches, and say so on that line.
5. **The plan in `docs/agents/AGENT_LITERATURE_REVIEW.md` is not brought up to date** (read). §2.5's text above the table still says a house that left the guild "is still off the page until item 2 is built". After #184 item 2's engine half is built, and that house is still off the page until the loop shows it. §6 item 3 has no status, while items 1 and 2 say "Built". The old branch edited both places. Direction: one line in each, "engine half built (#184); the page in the loop (A31)".
6. **A resumed world from before #184 has marks and a book that start at the load** (run). It loads only with `force=True`, which is fine (K3). It then runs exactly as main would. But in the old-save run above, the pair's counter says `broke_floor 3` while the mark says `n 2, first 12`; Algodón's `left_guild` has a counter and no mark; and the book has 2 breaches, not 3, with no `left`. Claim 2's "loads and runs" holds. The property claim 1 tests, that marks add up to the counter, does not hold for such a world, and no document says so. Direction: say it where the loop's L1 will read the marks (a mark's absence is not proof of no deed in a resumed world).
7. **`docs/agents/AGENTS_AND_WORLD.md:222`, "of the ten kinds in `relations.MEMORABLE`, gravest first"** (read) can be read as the marks being listed gravest first. `snapshot` lists them in the order they were first made (insertion order); only the tuple is gravest first. Direction: "the kinds ranked gravest first", or sort in `snapshot` by `gravity`.
8. **Outside this change, on `main`:** `docs/project/DECISIONS.md` A31's status cell says "(7) built 2026-12-21 (#169 ...)" and then "(7) not built" (read). Direction: Laura.

## Acknowledged
- K3 (a save is a pickle tied to the code version): met in finding 6; the force-load is within its limit.
- K11 (a save carries the whole turn log): the marks add about 3% to it; within its limit.
- K5 (the golden run does not reach the guild join rule): it is the reason findings 2 and 3 go uncaught by the golden run.

## Checked and sound
- Marks: one per (doer, deed, subject); never dropped; `n`, `first` and `last` right; only the ten kinds; sums equal the counters on four rosters, up to 300 turns, and in guild-heavy scripted runs. Every one of the ten kinds has a producer (`politics`, `intel`, letters' OUTCOME, `people`, guild events). No caller passes `n ≠ 1`, so `m["n"] += 1` agrees with the counter by construction.
- Guild deeds carry the trade as subject. Other deeds have an empty subject and fold into one mark per kind, which is the old branch's design. Ruin is not a kind, as in the old branch; `STATE.md:105` records it as not built.
- Money: no line moves money. Fines go to the treasury once (book = treasury rise in `settle`); unexplained 0.0 in every run.
- Golden: only `log.relations.*` and `log.gremios.*` moved, and the reason given is accurate.
- Readers: every reader of `turn_log["relations"]` (`lines_for`, `in_play`, `agent_actions._score` reading `pairs`, `seat_desk`, `seat_play`) and of `turn_log["gremios"]` (`cerebro`, `chronicle`, `cabildo`, `laurels`, `agent_trial`, `seat_town`) reads named keys. None iterates a pair's fields or the gremios top level, so the new keys neither show nor break. `POST /turn` returns the whole turn log (+3.5% at turn 300). Run records grow about 3%, linearly in turns as before. Marks are bounded per pair (2 doers × (7 kinds + 3 guild kinds × trades)), the book by trades × houses. About 8 KB of the 21 KB a turn at turn 300 is `"marks": []` on pairs with none.
- Engines and the environment: no module or class state added (`MEMORABLE` is a tuple); same hash under two `PYTHONHASHSEED`s; save and load mid-run gives the same log.
- What was left out compared with the old branch is exactly the page half (`HARM_END`, `deeds_at`, `_guild_goods_up`, `in_play` by marks, `HouseMemory.deeds`, the bound test's fill). Nothing of the engine half is missing.

## Not checked
- `ruff` locally (not in the interpreter); GitHub's lint job passed on a391e32.
- 5 of the 6 frozen cases in the briefing sets: their recorded runs are not on this machine, in both sets.
- My own regeneration of the briefing sets (stopped at the caller's request); I relied on the caller's sets and the page test.
- The live server, the spectate page and a run with a model cast (no flask in the interpreter; no paid calls). Marks of kinds only a cast makes (`told_false`, `denounced`, `accused_falsely`) were not seen in a full engine run, only in the unit test.
- The `books-l0` branch, or any other unmerged reader.

## Asks
- None for Daniel. Finding 4 is a housekeeping choice the session can make: tag, then delete.

## Next
- Next: Danilo - which turn a guild deed has: the event's (order) turn in the book, the log's turn in the marks (finding 1).
- Next: Laura - `AGENT_LITERATURE_REVIEW.md` §2.5 and §6 status (finding 5); the A31 status cell (finding 8).

## State I left
- `_crew_scratch/tomas/` (probes, plugins, main's export, saves) deleted. `_crew_scratch/` itself left.
- The caller's untracked `_wip/` seen and left. No `logs/` written; `__pycache__` only (ignored).
- I stopped my own two `agent_briefings.py write` processes when the caller asked; no one else's process was touched.

## About my brief
- The brief asks for the full suite in reverse order at level 3. On this machine that is about an hour in one process. Under the caller's CPU limit I reversed only the files that read or write the changed books. A level-3 reverse run that fits `test_fast.py` (an order option) would help.
