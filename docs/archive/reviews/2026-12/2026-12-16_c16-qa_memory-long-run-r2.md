# c16-qa — memory for a long run (PR 92, branch `memory-long-run`), re-check — 2026-12-16
**Status:** RED — GitHub's check on #92 for `471552f` fails: merged with today's `main`, the worst-case briefing is 9,027 tokens (budget 9,000). All six round-1 findings are fixed, and their reproductions now give the expected result.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`). **Round:** 2 on this topic. **Took:** about 55 min (19:13 to 20:08).
**Looked at:** commit `471552f` on `memory-long-run` (two commits on `01a9c14`; `origin/main` is now `00b070f`); working tree clean.

## Bottom line
The fix does what it says. The Governor's tab is by recency on all 155 turns of a live run. Candidates take at most one line. Ruined houses are left out, and the engine's `tl["agents"]` does carry `name` and `bankrupt`. Both wiring defects from round 1 are now caught by a test. The pull request cannot merge as it stands. `main` has moved, and its worst-case briefing is now 8,995 tokens, 5 under the budget. This branch's dealings tab adds about 32 tokens to it, so the merge fails `test_the_briefing_with_every_list_full_stays_inside_its_budget[True]`. Merge `main` into the branch and bring that briefing back under budget.

## What I ran
I used the Docker image `cartagena-game:latest` (Python 3.12) throughout. The brain was offline, with no provider and no keys. `DECISIONS_FILE` went to devnull through `clean_room`, and the journal went to scratch. I counted the characters of two prompt files with the host's Python.
- **Gate**
  - `gh pr checks 92`: pytest **fail** (4m37s) on `471552f`. It is a `pull_request` run, so it tested the merge with `main` `00b070f`: 1 failed, 705 passed.
  - `build_ontology.py --check`: up to date. `ruff check .`: clean. `tools/golden.py`: unchanged (1m11s).
- **Who fails the budget test.** I ran `-k every_list_full` on four trees, made with `git archive` into scratch. Two of them are trial merges by `git merge-tree --write-tree`, which added loose objects and moved no branch.
  - The branch alone: passes.
  - `main` `00b070f` alone: passes.
  - The merge of `471552f` with `main`: **fails at 9,027**.
  - The merge of `d46ae6d` (round 1) with `main`: **fails at 9,027**. So the cause is the round-1 tab order meeting `main`'s new town code, not this fix.
- **Round 1's reproductions, rerun** (scratch script): results under "Earlier findings".
- **`tests/test_memory_long_run.py`**
  - Alone: 14 passed.
  - With 9 defects put back in memory through a pytest plugin (`-p`, source patched with the module's own globals), **each defect fails at least one test**:
    - the Governor's wiring without `by_recency`
    - `_brief_cast` without `rivals`
    - `by_recency` ignored
    - `_ruined` empty
    - the public eye merged back into `in_play`
    - the oldest candidate instead of the newest
    - `public` dropped
    - the good never compared
    - the dearest rival
- **The 22 test files that touch the brain, memory or relations**, slow tests included, files in reverse order: 330 passed, 1 skipped (24.5 min).
- **Live, `cartagena_1600` seed 1700, 155 turns.** The cast was Hacienda San Marcos, Cañaveral de Ríos, Vega de Torquemada, Cacao del Orinoco, Taller Moreau and the Governor. The offline brain was wired with `agent_actions.wire`.
  - Run A: PYTHONHASHSEED=0.
  - Run B: PYTHONHASHSEED=123, with a save and load at turn 60.
  - Each took about 47 min, side by side.
  - Why I repeated a long run: the fix changes which names reach every cast tab, and it adds a reading of `bankrupt` that only a live failure exercises.
- **Live, scenario `default` seed 1700, 100 turns, rule-driven** (no cast). Each turn I compared `relations._ruined(tl)` with the engine's own bankrupt houses, and checked `in_play`/`in_the_public_eye` for every house.

## Earlier findings
1. **The Governor's tab changes: fixed (run).**
   - Round 1's case (six petitioners, Casa 1 standing) now also has an open letter from Casa 2 to him. Through `by_recency=True` it gives Casa 6, 5, 4, 3, the same as `lines_for`.
   - Live: 155 of 155 of his tabs match recency in runs A and B.
   - One caveat (read): `relation_lines(tl, GOVERNOR)` without the flag still goes through `in_play` and gives Casa 2, 1, 6, 5. Only `_brief_governor` (`cerebro_cartagena.py:2415`) calls it for him today, and the test catches a caller that drops the flag.
2. **The wiring was untested: fixed (run).** With `_brief_cast` passing no rivals, the spy test fails at the "rivals reach the tab" assertion. With the Governor briefed without `by_recency`, it fails at `all(by_recency)`. Each fails on the assertion meant for it, not by accident.
3. **Candidates crowd out the recent: changed, as the author chose (run).**
   - With 12 dealings and 8 candidates the tab is Casa 8, 12, 11, 10, one line for the public eye.
   - With four of the house's own offers open, the public eye gets none.
   - Live run A:
     - At most 1 public line in any of 775 cast tabs.
     - 59 tabs differ from recency (81 in round 1). Every one differs only in order: **no name came onto a page that recency would not have shown.** In round 1, 28 names did, all of them candidates.
   - The Ask stays open (below).
4. **A ruined house keeps a slot: fixed (run).**
   - Round 1's repro now gives Casa 6, 5, 4, 3 with Casa Muerta ruined, and Casa Muerta first when it is alive. A ruined house holding an open offer is left out too.
   - I checked the author's open point by reading and by running. `turn_log["agents"]` is `[a.snapshot() ...]` (`engine.py:2806`), and `houses/base.py:328,343` writes `name` and `bankrupt` for every house and merchant. Ruined houses stay in `sim.agents`.
   - `default` seed 1700: the first ruin is at turn 39 (Cía. Real del Cacao), and 3 houses are ruined by turn 100. `_ruined` matched the engine on every turn, and no ruined house was in anyone's lists. Runs A and B: 1 ruin, matched on every turn.
   - A limit (see new finding 2): no ruined house was a candidate or guild member in these runs, so the live runs did not exercise that filter. The unit test does.
5. **Documents and PR: fixed (read).**
   - The PR says 14 tests, and there are 14.
   - `AGENT_LITERATURE_REVIEW.md:115` now pairs row 1 with item 3 and row 3 with item 1, and limits row 3 as I asked.
   - Line 56 says "clothing".
   - Small leftovers are in new finding 4.
6. **A folded line compares two goods: fixed (run).**
   - "price 11.0 (clothing) -> 60.0 (rum)". One good reads as before.
   - A row from an older memory with no `good` reads "(?)".
   - A good that changes and comes back inside one span reads as one price, both ends the same good. That is within the claim.

## Findings (new)
1. **The gate fails on the PR (run). RED.**
   - What I saw:
     - `tests/test_sim.py:1368`, `test_the_briefing_with_every_list_full_stays_inside_its_budget[True]`: Compañía de Algodón's briefing is ~9,027 tokens against `BRIEFING_TOKEN_BUDGET` 9,000.
     - I put a plugin in that keeps the longest prompt. On `main` that prompt is 35,981 characters (8,995 tokens). On the merge it is 36,110 (9,027).
     - The only difference is one line of the dealings tab. `main` shows "El Gobernador: gifts: you 11, it 0. Last (turn 11): ..." (recency). The merge shows "Arcillares del Pueblo: offers: you made 0 ... it made 11 ... Last (turn 11): you dejó sin respuesta la oferta (SELL cut_timber 99999 a 99999.5 la pieza)." That line is an open offer's sender, put first by `in_play`.
   - Reproduce:
     - `git merge-tree --write-tree origin/main 471552f`, then `git archive` that tree.
     - Run `python -m pytest tests/test_sim.py -k every_list_full`.
     - Or read the check: `gh pr checks 92`.
   - Breaks: the gate, and the invariant that a briefing stays inside its budget. In-play lines can be longer than the recent lines they displace, and the worst case had 5 tokens to spare after `main`'s town change (`c1600/systems/town.py`, PR #95).
   - Direction: merge `main` into the branch and bring the worst case back under budget (a cap on the tab's line length, or a ruling on the budget). Do not just raise the number.
2. **A live house whose name a ruined house also holds is in nobody's play (run, synthetic).**
   - What I saw: `_ruined` works by name (`relations.py:124`). A respawn is named `f"Nueva {spec['label']}"` (`engine.py:1633`), so a second respawn of a chain whose first respawn failed takes the same name as the ruined one. Given `agents=[{Nueva Taller de Ropa, bankrupt}, {Nueva Taller de Ropa, alive}]`, `in_play` drops the live one as a guild fellow and as the cheapest rival, and returns `[]`.
   - It did not come up in my runs. The root cause, names that are not unique, is older than this branch: relations and memory already merge such houses. This change adds one more thing that depends on unique names.
   - Direction: unique respawn names, or `_ruined` leaves out any name a live agent also holds.
3. **`PUBLIC_ROOM = 1` is a constant outside `config.py` (read).**
   - `relations.py:19`. It follows `KEEP_EVENTS = 6` in the same module, and `relations.py` is not one of the two systems allowed a `DEFAULTS` table.
   - Breaks: "constants live in `config.py`", a small bend.
   - Direction: move it to config with the briefing's other caps (`BRIEFING_MAX_*`).
4. **Small faults in the documents (read).**
   - `docs/agents/AGENT_LITERATURE_REVIEW.md:132`: the italic "As built" says candidates get one line. The proposal sentence right after it still says the tab "takes first ... the candidates in an election". A reader may take that sentence for the current behaviour.
   - The PR body: "With nobody in play it is as it was". That holds only when nobody stands for the Cabildo either. One candidate the house has dealt with takes the first line it is allowed. In run A, 59 tabs were reordered.
   - The PR body's "683 passed, 2 skipped" was on the branch alone. GitHub's run on the merge counts 706 tests.

## Acknowledged
- K6: the brain's memory is not in a save. In run B the brain stayed in the process across the save and load at turn 60.
- K4: the cast lives in modules. One world with a cast per process.

## Checked and sound
- Determinism and save/load: runs A and B have the same digest (`2f6b54ea6a57b56b`) over all 930 dealings tabs. They differ in PYTHONHASHSEED (0 against 123) and in the save and load at turn 60 in B. `_ruined` is a set used only for membership, so its order cannot leak.
- Never more than 1+4 lines in a tab (runs A and B).
- Money: `flows.unexplained` was at most 0.0 on every turn of A and B. No money path is touched.
- The new tests do not depend on order. The 22 related files pass in reverse order.
- No new module state, and nothing keyed by `id()`. `run_turn`, `play_server.py` and `build_html` are not touched.

## Not checked
- The full quick suite in reverse order. I ran the 22 related files only. The branch's own test run and GitHub's check cover the rest.
- `tools/test_fast.py --all`. I relied on GitHub's run, which covers the merge.

## Asks
- Still open from round 1: should candidates for the Cabildo take one line of every house's tab during a canvass (as built now), none, or more for houses that vote or stand?

## Next
None.

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted. It held the scripts, the exported trees, the journal of runs A and B, the save of run B and the prompts.
- All my containers ended by themselves: `tomas-gate`, `tomas-repro`, `tomas-defects`, `tomas-defects2`, `tomas-smoke`, `tomas-A`, `tomas-B`, `tomas-C`, `tomas-rev`, `tomas-golden`, `tomas-r1m`, `tomas-dump-main`, `tomas-dump-merged`, `tomas-dup` and two unnamed ones.
- Seen and left: the containers `cartagena-game`, `vista3d-qafx-1600` and `vista3d-qafx-1586`, which are others' work.
- The test run wrote again to `logs/_test_decisions.jsonl` and `logs/_test_runs/` in the worktree (git-ignored, already there from round 1). I left them.
- `git merge-tree --write-tree` left loose objects in the repository. This note is the only file added to the tree that git can see.

## About my brief
- The brief says to read GitHub's check for the gate. On a `pull_request` run that check tests the merge with today's `main`, not the branch. This round the two differed, and only the trial merge showed why. It would help to say in the guide that a failing PR check should be reproduced on the merge tree.
