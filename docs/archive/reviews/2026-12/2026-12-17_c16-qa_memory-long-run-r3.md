# c16-qa — memory for a long run (PR 92, branch `memory-long-run`), re-check — 2026-12-17
**Status:** AMBER — merged with today's `main`, the gate passes and every round-2 finding is fixed. But the worst-case briefing now has 12 tokens to spare, and that case is not the worst: four ordinary marriage offers take both `main` and the merge past 9,000.
Round 3: the approach is in question, not the patch. The relevance order holds. The budget keeps failing because it is measured on a sample, not a bound (Asks).
**Level:** 3 (asked: 3; `c1600/systems/relations.py`). **Round:** 3 on this topic. **Took:** about 30 min (10:17 to 10:46).
**Looked at:** commit `162845c` on `memory-long-run` (= origin), tried as a trial merge with `origin/main` `76d7aa5`; the worktree is clean.

## Bottom line
The PR can leave draft as far as its own claims go. On the merge with today's `main`:
- 705 passed, 2 skipped, 0 failed. Ruff and the ontology check are clean, and the golden run is unchanged.
- The worst-case briefing is 8,988 tokens. That is 7 under `main`'s own 8,995, so the branch no longer makes the budget worse.
- A reused name is no longer ruined.

Before more work lands on the briefing, Daniel should rule on how the budget is kept (Asks). In the worst-case test the dealings tab's lines are shorter than the ones a live run writes. With four marriage offers, of the shape a live run wrote at turn 77, `main` measures 9,020 and the merge 9,021.

## What I ran
Docker image `cartagena-game:latest` (Python 3.12) for every test and run. I started Docker Desktop to do it (see State I left). The interpreter the caller named ran the short scripts and the plugins on the host. The brain was offline: no provider, no keys, `DECISIONS_FILE` to devnull through `clean_room`, the journal to the container's disk.
- **Trees.** `git merge-tree --write-tree origin/main origin/memory-long-run` gave a clean tree, `5edf793`. It wrote loose objects and moved no branch. I exported that tree, `162845c` alone and `origin/main` alone with `git archive` into scratch. The merge differs from the branch only in `main`'s Vista 3D files: no Python under `c1600/` or `tests/`, and two lines of `tools/qa/shots3d.py`.
- **Gate on the merge.**
  - `build_ontology.py --check`: up to date. `ruff check .`: all checks passed.
  - `tools/golden.py`: unchanged. The run itself took 2.6 s; I timed it apart because 3 s looked too fast.
  - The whole suite, slow tests included, in 6 containers by file: 705 passed, 2 skipped, 0 failed (longest shard 5 min).
  - The whole suite again in one process with the 50 test files in reverse order: 705 passed, 2 skipped (7m10s).
  - `tests/test_memory_long_run.py` alone: 15 passed.
- **GitHub's check** on `162845c`: pytest success, 02:43 to 02:48 UTC. That run predates `main`'s last commits (`5fa881a` onward), so it does not cover today's `main`. The runs above do.
- **The budget.** A plugin (`-p`) kept every briefing `test_the_briefing_with_every_list_full_stays_inside_its_budget` builds (both params, `cartagena_1600` seed 1700). Worst briefing per tree:

  | Tree | Worst briefing | Chars | Result |
  |---|---|---|---|
  | merge | **8,988** | 35,954 | pass |
  | merge, round-2 `lines_for` put back from `49b4529` | 9,027 | | fails, as in round 2 |
  | `main` alone | 8,995 | 35,981 | pass |
  | branch alone | 8,988 | | pass |

  So the fix takes 39 tokens off the merge: four lines lose "you made 0 (it accepted 0, refused 0); ".
- **Defects put back** in memory (plugin `-p`):
  - On `tests/test_memory_long_run.py`:
    - The old `_ruined`: fails `test_who_is_in_play_and_in_what_order`.
    - `_ruined` the wrong way round: fails the same test.
    - The old offers line: fails `test_a_side_that_made_no_offer_is_not_spelt_out`.
    - `BRIEFING_DEALINGS_PUBLIC = 2`: fails `test_a_dozen_candidates_...`.
  - On the 8 files that read the tab (`test_sim`, `test_memory_*`, `test_guardrails`, `test_intel*`, `test_cabildo`, `test_politics`; slow tests included):
    - "it made" dropped when both sides offered: **170 passed** (finding 2).
    - "you made" dropped: fails `test_sim.py:836`.
- **Live probes on the merge.** Cast: Hacienda San Marcos, Cañaveral de Ríos, Vega de Torquemada, Cacao del Orinoco, Taller Moreau and the Governor. Offline brain wired with `agent_actions.wire`, PYTHONHASHSEED=77. Each turn and for each cast house I checked:
  - What the shorter offers line hides.
  - The longest tab.
  - `_ruined` against the engine's own bankrupt names (a name counts only when no house of it stands).
  - `flows.unexplained`.

  Results:
  - A: `cartagena_1600` seed 1700, 120 turns (7.5 min). 720 tabs, 395 offer lines.
  - B: `default` seed 2024, 100 turns (7.9 min). 600 tabs, 260 offer lines, 4 houses ruined.
- **Save and load.** Rule city, `default` seed 31, 50 turns, PYTHONHASHSEED=5. I compared every house's tab and the ruined set over turns 21 to 50, straight against saved and loaded at turn 20. Same digest (`b8bc3bf0fb0d9391`), unexplained 0.0, 2 ruins.
- **The reused name** (synthetic, `relations` directly): five orders of agents, with the namesake as guild fellow and candidate.

## Earlier findings (round 2)
1. **The gate fails on the merge with `main`: fixed (run).** 9,027 has become 8,988 on the merge with today's `main`, and the test passes. With the round-2 `lines_for` put back it fails at 9,027 again, so this change is what fixed it. How real the margin is: new finding 1.
2. **A live house whose name a ruined house also holds is in nobody's play: fixed (run).**
   - With `Nueva Taller de Ropa` ruined and alive, in either order or with no `bankrupt` key, it is in play and in the public eye. It heads the tab.
   - With only ruined houses of that name, it is left out.
   - The new assertion fails if the old `_ruined` is put back.
   - Live: `_ruined` matched the engine on every turn of A, B and the save run. No name was shared in any run, so the case is synthetic only.
   - The older root cause stays: two houses of one name share one record.
3. **`PUBLIC_ROOM` outside config: fixed (run).** It is now `config.BRIEFING_DEALINGS_PUBLIC` (`config.py:1990`), read at call time. The ontology was rebuilt (`world -> foundations` 61) and the check passes on the merge. No name `PUBLIC_ROOM` is left in code or documents.
4. **Small faults in the documents: fixed (read), with leftovers.**
   - `AGENT_LITERATURE_REVIEW.md:132` now marks the old sentence "As first proposed".
   - The PR body now says "apart from the one line a candidate may take during a canvass" and counts the merge's run (707 tests).
   - Leftovers are in new finding 3.

## Findings (new)
1. **The worst-case briefing is not the worst; four ordinary offers take `main` and the merge past the budget (run). AMBER.**
   - Where: `tests/test_sim.py:1318-1369` with `_fill_every_list` (`:1264`); `relations.lines_for`, `relations.py:196-239`.
   - The tab has four lines and no cap on a line's length. The test fills it only with what its 12 senders' SELL offers leave, 738 characters.
   - Live run A wrote an 819-character tab at turn 77 for Vega de Torquemada: four marriage offers left unanswered. Each line ends "Last (turn 77): you dejó sin respuesta la oferta (MARRY hijo de Carnicería El Cuchillo con hija de la otra casa, dote 171)".
   - The same four-line shape in the worst case, with the test's longest names:

     | Tree | Briefing (budget 9,000) |
     |---|---|
     | `main` | 9,020 |
     | merge | 9,021 |

   - With four pairs that have every counter set (kin, both sides' offers, intel, debts, votes): `main` 9,585, merge 9,813. The merge is higher because `in_play` puts kin ahead of the Governor's short line.
   - Reproduce: a plugin that wraps `test_sim._fill_every_list` to add, for each cast house and `houses[:4]`, a pair `{"by": {me: {"left_unanswered": 11}, o: {"offered_marry": 11}}, "events": [{"by": me, "text": "dejó sin respuesta la oferta (MARRY hijo de <o> con hija de la otra casa, dote 99999)"}]}`. Then run `-k "every_list_full and True"`.
   - Breaks: "a briefing stays inside its token budget". The comment at `cerebro_cartagena.py:1248` calls the figure "a bound, not a sample". `main` has the same gap; this PR did not open it. But it is why the budget failed this PR once and will fail the next change. The margin is 12 tokens on the merge and 5 on `main`, and the same comment still gives 8911.
   - Direction: cap the dealings tab's line length in config, and fill the tab in the worst case. Or rule the budget again (Asks).
2. **The two-sided offers line has no test (run). AMBER, small.**
   - `relations.py:202-210` joins the two sides with "; ". With "it made ..." dropped whenever the house also made offers, all 170 tests of the 8 files that read the tab pass.
   - Both tests that look at the line, `test_memory_long_run.py:70` and `test_sim.py:836`, have one side only. No live line in A or B had two sides either (655 of 655 were one-sided).
   - Direction: one assertion on a pair where both made offers.
3. **Documents (read). AMBER, small.**
   - `docs/agents/AGENTS_AND_WORLD.md:220` (untouched by the PR) still says the tab shows "only the agent's own pairs, the four most recent". After the merge that is false for every house but the Governor.
   - PR body: "With nobody in play the tab goes by recency, apart from the one line a candidate may take during a canvass". For a house with a seat, a mover of an open motion takes that line too (`relations.py:174-177`).
   - PR body: "Checked, on the merge with main (`162845c`)". `162845c` is the branch head, not a merge. That run (and GitHub's) predates `main`'s last commits. Those commits touch no Python the tests read, so the counts stand; this note's runs cover today's `main`.

## Acknowledged
- K6: the brain's memory is not in a save. The save run here was rule-driven; the engine's relation book did come back whole.
- K4: the cast lives in modules. One world with a cast per process, through `clean_room`.

## Checked and sound
- **What the shorter line hides.**
  - Live: nothing in A and B (0 of 655 offer lines). The side left out never had an answer counted, which is about 10 tokens saved per line.
  - Synthetic: an OUTCOME the book counts with no OFFER before it shows no "it accepted 1" any more. The old line showed it as "you made 0 (it accepted 1 ...)", which contradicts itself. I found no engine path that does this.
- **Determinism and save and load.** The same digest straight and after a save and load at turn 20. `_ruined` is a set used only for membership.
- **Money.** `flows.unexplained` was 0.0 on every turn of A, B and the save run, and the golden run is unchanged. No money path is touched.
- **Order of the tests.** The whole suite in reverse file order passes.
- **State outside the engine.** No new module state, and nothing keyed by `id()`. The new constant is read at call time. `run_turn`, `play_server.py` and `build_html` are not touched.

## Not checked
- `tools/test_fast.py`: the image has no `pytest-xdist`, and fetching it means a host other than GitHub. I ran the same files in 6 containers by hand instead.
- A live run long enough for a chain to be founded twice, so the reused name met live: synthetic only.
- A run with a model: not allowed (costs money).

## Asks
- Round 3: should PR 92 merge as it stands (claims hold, gate green), be cut down, or wait until the budget is done another way?
- The budget: should the dealings tab's lines get a length cap in config and the worst-case test fill them (keeps 9,000), or should the budget be ruled again with a stated margin? Either way `main` is over today in the case above.
- Still open from round 1: should candidates for the Cabildo take one line of every house's tab during a canvass (as built), none, or more for houses that vote or stand?

## Next
- Next: Danilo - `docs/agents/AGENTS_AND_WORLD.md:220` ("the four most recent") against `relations.lines_for` (in play first, one public line, then recent).

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted. It held the exported trees, the plugins, the probe scripts and their outputs.
- My containers (`tomas-r3-*`) all ended by themselves; none is left.
- Docker Desktop was not running when I began. I started it, and I left it running.
  - Starting it restarted other people's containers that have a restart policy (the `h_tracker-*`, `pr39*`, `rev3929-*`, `osl3929-*` and `hbh-*` sets). I did not touch them; they are others' work.
  - I did not touch port 8090.
- `git merge-tree --write-tree` left loose objects. This note is the only file added to the worktree; nothing was written to `logs/` in the worktree.

## About my brief
- The brief's step 1 asks for the gate "as it stands". For a pull request whose base has moved, the useful gate is the trial merge with today's `main`; round 2 asked for this too. The guide could say so, and say how to run `test_fast.py` on a tree that is not a worktree (it packs `git ls-files`).
