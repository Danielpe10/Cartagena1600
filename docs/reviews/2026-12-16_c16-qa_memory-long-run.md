# c16-qa — memory for a long run (PR 92, branch `memory-long-run`) — 2026-12-16
**Status:** AMBER — one stated claim is false: the Governor's dealings tab is not unchanged. The wiring of the cheapest rival and the Governor's path have no test that fails when broken. The gate, the golden run, determinism, save and load, and the folding all hold.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`). **Round:** 1 on this topic. **Took:** about 65 min (17:56 to 19:00).
**Looked at:** commit `d46ae6d` on `memory-long-run` (one commit on `origin/main` `01a9c14`); working tree clean.

## Bottom line
Folding works at every run length from 1 to 1,200 turns: no turn is missing or shown twice, and there are never more than six lines. The new tab order is deterministic and survives a save and load. The claim "the Governor's page is unchanged" is false. `relation_lines(tl, GOVERNOR)` now goes through `in_play`, so the Cabildo candidates and anyone holding a letter with him move to the top of his tab. Either the Governor gets `first=None` or the claim and a test change. In live runs only one rule of `in_play` ever changed a page: the one for the candidates. The case the recall test is written for never came up.

## What I ran
All runs use the Docker image `cartagena-game:latest` (Python 3.12). Probes had `DECISIONS_FILE` set to devnull and the journal sent to scratch. The brain was always offline, with no provider and no keys.
- Gate: GitHub check on #92 for `d46ae6d`: pytest **pass** (5m32s). `build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- The quick suite in one process, test files in **reverse order** (`-m "not slow" -x`): all passed, 22.5 min.
- `tests/test_memory_long_run.py` alone: **10 passed**.
- Defects put back in memory with a pytest plugin (`-p`), one at a time, each against the new file. All 10 are caught:
  - `in_play` returns [] (3 tests fail)
  - `first` is ignored (2)
  - movers are added without a seat (1)
  - the dearest rival is put first instead of the cheapest (1)
  - the old chapters, which drop the oldest (4)
  - the era counted from the end (3)
  - `OfficeMemory` keeps the old `chapters` (1)
  - kin is ignored (1)
  - the "before" line is dropped (5)
  Two more defects ran against the 22 test files that touch the brain, memory or relations (306 passed in each run). **Neither is caught:** `_brief_cast` passes no rivals, and the Governor goes back to plain recency.
- Live probes: `cartagena_1600` seed 1700 with a cast of five houses (Hacienda San Marcos, Cañaveral de Ríos, Vega de Torquemada, Cacao del Orinoco, Taller Moreau) and the Governor, the offline brain wired through `agent_actions.wire`.
  - 45 turns (about 11 min).
  - 155 turns on the new code (A, PYTHONHASHSEED=0).
  - 155 turns on `01a9c14` exported by `git archive` (B).
  - 155 turns on the new code with PYTHONHASHSEED=123 and a save and load at turn 60 (C).
  - Scenario `default`, seed 42, 60 turns (D).
  - Each 155-turn run took about 39 min.
- Folding without a sim: `HouseMemory` at every length from 1 to 1,200 turns; how many of the first page lines stay the same from one turn to the next; gaps in `rows`; a change of good; a `to_dict`/JSON/`from_dict` round trip with three keys removed; `reflection_prompt`; `OfficeMemory` at 159 turns.

## Findings
1. **The Governor's dealings tab changes (run). The claim says it does not.**
   - Where: `c1600/brain/cerebro_cartagena.py:2410` calls `relation_lines(tl, GOVERNOR)`, and line 771 now always passes `first=relations.in_play(...)`. `in_play` adds anyone writing to or from him, and, whenever candidates have stood, every candidate (`relations.py:150`; `next_election` is set on every turn outside a prologue world).
   - Reproduction: a `RelationBook` with petitions from Casa 1 to Casa 6 at turns 10 to 15, and `tl["cabildo"] = {"next_election": 49, "candidates": ["Casa 1"]}`. `lines_for(rel, GOVERNOR)` gives Casa 6, 5, 4, 3. `relation_lines(tl, GOVERNOR)` gives Casa 1, 6, 5, 4.
   - In the live runs it did not show, because the Governor had only one pair ("El Cabildo"). It will show once more than four houses petition him.
   - Direction: pass `first=None` for the Governor, or drop the claim and add a test for his order.
2. **The live wiring of the cheapest rival and the Governor's path are untested (run).** The defect "`_brief_cast` calls `relation_lines` without `rivals`" (line 2238) passes all 306 tests of the 22 related files. So does "the Governor is back on recency". `test_the_cheapest_rival_is_the_one_put_first` calls `relation_lines` directly, never through a briefing. Direction: one test through `_brief_cast` that reads the tab's first line.
3. **In live runs only the candidate rule fires, and it pushes out newer dealings (run).**
   - In run A (155 turns), the tab differed from the recency order on 81 briefings (Cañaveral 53, Vega 28). All 28 names that came onto a page did so because they stood for the Cabildo. No guild formed, no cast house had kin, and no open offer came from a house it already had a pair with.
   - Example, turn 155, Cañaveral de Ríos: Pesquera del Caribe (an offer left unanswered, turn 65) and Compañía de Algodón (turn 37) push out Ahumadero El Humo (turn 81).
   - In `default`, 12 houses had stood by turn 60. They fill most of every house's `in_play` list, in the order they stood, whatever the house's stake in the vote.
   - The recall case of the test (a guild breach, then an offer from its maker) did not come up in 155 turns.
   - Not a defect of the code. The weight given to candidates is a design question (see Asks).
4. **A ruined house keeps a slot (run).** `in_play` does not read `bankrupt` from `tl["agents"]`. Kin of a house that has failed comes first on every page for the rest of the run. Reproduction: a marriage of Casa A with Casa Muerta at turn 2, then six newer offers, and `agents=[{"name": "Casa Muerta", "bankrupt": True}]`. Casa Muerta is still line 1. Direction: leave the bankrupt out of `in_play`.
5. **Small faults in documents and the PR (read).**
   - The PR body says `tests/test_memory_long_run.py` has 11 tests. It has 10.
   - `docs/AGENT_LITERATURE_REVIEW.md:115`: "Rows 1 and 3 are answered ... by items 1 and 3". The pairing is crossed: row 1 (turns) is answered by item 3, and row 3 (dealings) by item 1. Row 3 is answered only while the old counterpart is in play that turn. A breach-maker that has left the guild and writes nothing is still off the page.
6. **A long folded line can compare two goods (run).** `_chapter_line` prints "price a -> b" from the first and last rows of the span. A house that moved from clothing to rum at turn 40 reads "Turns 1-50: ... price 11.0 -> 60.0", with nothing to say the good changed. The same was possible inside a chapter of 10 turns. The era lines of 50 to 200 turns make it much more likely. Direction: name the good when it differs.

## Acknowledged
- K6: the brain's memory is not in a save. My save and load at turn 60 kept the brain in the process.
- K4: the cast lives in modules. I used one world with a cast per process.

## Checked and sound
- The turn-log keys that `in_play` reads are what the engine writes (run, every turn):
  - `messages.open[]` carries `from`, `to`, `kind`, `terms`
  - `gremios.gremios[good].members`
  - `cabildo.next_election`, `candidates`, `seats`, `motions[].by/status`
  - `tl["relations"]` is the snapshot taken after `absorb` (`engine.py:2856-2857`), so it is this turn's
- The tab never ran over 1+4 lines in about 1,100 briefings (runs A and D). With nobody in play, or with `first` naming houses with no pair, the tab is exactly as before.
- Determinism: runs A and C have the same digest (`73cf077a9b104895`) over every tab of all 155 turns, across two PYTHONHASHSEEDs and a save and load at turn 60.
- Folding:
  - No turn is missing or shown twice, and there are never more than 6 lines, at all 1,200 lengths.
  - 70 turns or fewer read as before.
  - The first line changes only at turns 71, 81 and 91, then every 50 turns. The old code shifted every line every 10 turns.
  - Gaps in `rows` stay covered. An era is 50 rows rather than 50 turns.
  - Folding drops nothing from memory. At turn 155 the page has the same length as before (686 against 686 characters for Cañaveral). Over the whole run, `memory_chars` is 2,360,374 against 2,377,827, 0.7% less.
  - `from_dict` of a dict missing `calendar_seen`, `calendar_quiet` and `lessons_refused` loads and renders.
  - `reflection_prompt` carries 6 lines of "Earlier".
  - `OfficeMemory` folds the same way.
  - A cast house that failed (Cacao, turn 138) keeps a sound page.
- Money: `flows.unexplained` stays under 1.0 on every turn of runs A to D. No money path is touched.
- The xAI table matches `scriptoutputs/agent_cases_20261216_224939.md` (in the `rulings-a29` worktree):
  - 9/0/0/2/0/2 passed, 13 of 60
  - 7 second votes and 2 cuts at the floor
  - 0.2427 USD in all (the six `cost_usd` added)
- No new module state; nothing keyed by `id()`. `run_turn`, `play_server.py` and `build_html` are not touched.

## Not checked
- "On `main` at `01a9c14`", for the xAI count: the output file records no commit. CANNOT TELL.
- `memory.json` files from real older runs. I tested a dict with keys removed.
- `ruff`: I read GitHub's check only.

## Asks
- Should candidates for the Cabildo come before every recent dealing for every house throughout the canvass (as built), or only for houses that vote or stand, or after the recent?

## Next
None.

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted. All my containers (`tomas-A` to `tomas-D`, `tomas-rev` and the unnamed ones) ended by themselves.
- Seen and left: the containers `cartagena-game`, `vista3d-qafx-1600`, `vista3d-qafx-1586` and `fleet-suite` (others' work).
- The run of the 22 test files (mounted into the container from the worktree) wrote `logs/_test_decisions.jsonl` and an empty `logs/_test_runs/` in the worktree, both git-ignored. I left them; the folder did not exist before 18:48. This note is the only file added to the tree that git can see.

## About my brief
- The guide asks for scratch inside the repository, and I used it. A 155-turn live run with a cast of six took about 39 min per run, so three runs side by side were the main cost of this round.
