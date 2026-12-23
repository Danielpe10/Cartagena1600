# c16-qa — memory for a long run (PR 92, branch `memory-long-run`), re-check after the merge with `main` — 2026-12-22
**Status:** AMBER — the merge is right, the gate is green and every claim with a figure holds. But the briefing's bound still does not reach the dealings tab: four dense lines take `main` and this branch alike to 10,362 tokens (budget 10,000). Two small faults in documents remain.
Round 4: the approach is in question, not the patch (C15). My answer is that the approach is sound and the work is done. What is still open is `main`'s, not this PR's (Asks).
**Level:** 3 (asked: 3; `c1600/systems/relations.py`, `c1600/sim/config.py`). **Round:** 4 on this topic. **Took:** about 30 min (08:06 to 08:36; 18 of them the reverse-order suite).
**Looked at:** commit `4d9d7e6` on `memory-long-run` (= origin). It has `origin/main` `b03d42a` as an ancestor, and `main` has not moved since. The worktree is clean apart from this note.

## Bottom line
PR 92 can leave draft.
- The two hand-resolved conflicts and the three auto-merged files drop nothing from either side.
- GitHub's check on `4d9d7e6` is green: lint and ontology, and all four suites with the slow tests.
- The PR body's figures re-measure exactly: bound 9,545 -> 9,539, cases 5,231 -> 5,222, 239 briefings paired.

Two things are left, and neither blocks the merge:
- Two stale lines, fixed in a minute: "15 tests" (there are 16) and `docs/agents/STATE.md:97`.
- `main`'s bound test still fills "Who you deal with" with short SELL lines only. Daniel should decide whether that tab gets a cap on line length (Asks).

## What I ran
The interpreter the caller named, on the host, for the scripts, the single test files and the bound test. Docker image `cartagena-game:latest` for the whole suite in reverse order. Offline throughout: no provider, no keys. `tools/agent_briefings.py` and `golden.clean_room` send the decisions file and the journal to devnull.
- **Merge.**
  - I compared the branch's patch before the merge (`a9b6e01..d5a1df8`) with its patch against today's `main` (`b03d42a..4d9d7e6`), file by file, on the +/- lines.
  - `relations.py`, `house_memory.py` and `config.py` are identical, line for line.
  - `cerebro_cartagena.py` differs only in the resolved line, which now sits in `main`'s `parts` list. `studio/ontology.json` differs only in the count (`world -> foundations` 80 -> 81).
  - What `main` changed in `relations.py` and `house_memory.py` since the old merge base: document paths in comments and docstrings, and the `standing` docstring of `record_order`. All of it is kept.
  - The three documents carry the branch's text at their new paths.
  - `4d9d7e6` changes four citations in the archived notes, and the first note's line endings (CRLF to LF). No other text changed.
- **Gate.**
  - GitHub on `4d9d7e6`: areas, lint and ontology, whole, core, agents, view and pytest, all success (13:06 to 13:08 UTC). The area jobs run the slow tests.
  - On the host: `build_ontology.py --check` up to date; `tools/golden.py` unchanged. Ruff is not on the host: I relied on GitHub's lint job.
  - `tests/agents/test_memory_long_run.py` alone: 16 passed (1.2 s).
  - The whole suite in one process, the 103 test files in reverse order, in the image: 1,245 passed, 4 skipped, 1 failed (18m21s). The failure is `test_run_log::test_the_git_state_names_new_files_and_is_one_hash`, which needs `.git` (the container has none; known). These are the PR body's counts.
- **Budget, two ways.**
  - (a) `tools/agent_briefings.py write` on `main` (`git archive b03d42a`) and on the branch, then `compare`. The case worlds from recorded runs are not on this machine, so one case of six is built, as in the PR's figures.
  - (b) `tests/agents/test_briefing_bound.py -k every_list_full` on both trees, with a plugin of mine (`-p`). It keeps every briefing and adds four long pairs to each cast house's tab: the four first senders, so they are both recent and in play. Three fillings:

    | Dealings tab filled with | `main` worst (tab chars) | branch worst (tab chars) | Budget |
    |---|---|---|---|
    | nothing added (the test as it is) | 9,545 (759) | 9,539 (733) | pass |
    | four MARRY offers left unanswered (round 3's live shape) | 9,611 (1,024) | 9,572 (868) | pass |
    | four rich pairs: offers both ways, kin, sales, guild turns and floors, gifts, loans, repaid, votes | 9,856 (2,004) | 9,856 (2,004) | pass |
    | four pairs with every counter `lines_for` prints | **10,362** (4,028) | **10,362** (4,028) | **fails** |

  - Each run took about 46 s; all six ran at once.
- **Determinism.** `agent_briefings.py write` on the branch with `PYTHONHASHSEED` 0 and 77 gives byte-identical files, 239 briefings each.
- **Defects put back** in memory (plugin `-p`, on `test_memory_long_run.py`):
  - "it made" dropped when both sides offered: fails `test_when_both_sides_made_offers_both_are_spelt_out`.
  - `BRIEFING_DEALINGS_PUBLIC = 99`: fails `test_a_dozen_candidates_...`.
  - `public` ignored: fails the same test.
  - `first` ignored: fails the turn-120 recall test and `test_the_cheapest_rival_is_the_one_put_first`.
  - Every bankrupt name counted as ruined: fails `test_who_is_in_play_and_in_what_order`.
  - The merge resolution undone (`relation_lines(tl, name)` without `rivals`, in an exported copy in scratch): fails `test_a_cast_house_is_briefed_with_its_rivals_and_the_governor_by_recency`.
- **A lasting candidacy, live.** Rule city `cartagena_1600` seed 1700, 24 turns. Casa Aguirre is cast (not rule-driven) and STANDs after turn 6. Each turn I printed the Cabildo's candidates and `lasting`, and what `in_the_public_eye` and `lines_for` gave a rule house, Almacén del Barrio.
- **Save and load, other scenarios.** Rule city, 50 turns, `PYTHONHASHSEED=5`, the first house with buildings cast and STANDing (lasting) at turn 6. I hashed every house's tab, built with `in_play` and `in_the_public_eye`, over the turns after the cut: straight, and saved and loaded at the cut.
  - `default` seed 2024, cut at 20: same digest (`28220a1c04218618`).
  - `cartagena_1600` seed 42, cut at 25: same digest (`a33f1c38672c9a50`).
  - `flows.unexplained` was 0.0 on every turn of both. `_ruined` matched the engine's bankrupt names every turn, but no house failed in either run.

## Earlier findings (round 3)
1. **The worst case is not the worst (budget a sample): changed (run).**
   - `main` has since ruled the budget a ceiling (A30) at 10,000, and gained the bound test and `tools/agent_briefings.py`.
   - Round 3's own case, four MARRY offers, now fits on both trees: 9,611 on `main`, 9,572 on the branch.
   - The gap itself is still there, on `main`; see new finding 1. The PR body's "answered by #162" is half true.
2. **The two-sided offers line has no test: fixed (run).** `test_when_both_sides_made_offers_both_are_spelt_out` was added (`d5a1df8`), and it fails when "it made" is dropped.
3. **Documents: fixed (read).**
   - `docs/agents/AGENTS_AND_WORLD.md:222` now says how the tab is ordered since 2026-12-16.
   - The PR body names movers as well as candidates, and says which merge its counts come from.

## Findings (new)
1. **The briefing's bound still does not fill "Who you deal with"; four dense pairs pass the budget on `main` and on the branch alike (run). AMBER, `main`'s gap.**
   - Where: `tests/agents/test_briefing_bound.py:101-156` (`_fill_every_list`) leaves the tab to the engine's pairs, whose lines are the senders' short SELL offers (733 characters). `relations.lines_for` (`relations.py:181-239`) has four lines and no cap on a line's length: it prints every counter a pair has, both ways.
   - Table above. Rich but ordinary pairs (offers both ways, kin, sales, guild, gifts, loans, votes) measure 9,856, 144 tokens under the budget. With every counter, 10,362.
   - The branch adds nothing to it. The figures are the same on both trees, because `in_play` and recency pick the same four pairs here.
   - Reproduce: a plugin that wraps `test_briefing_bound._fill_every_list` and, after it, writes into `tl["relations"]`, for each cast house `me` and each `o` in `houses[:4]`, a pair with `by = {me: C, o: C}`, where C sets every counter `lines_for` reads to 99 (offered_* on both sides). Add `kin`, `deals = 999`, `guild_turns = 999`, and one event at `turn + 1`. Then run `-k "every_list_full and True"`.
   - Breaks: "a briefing stays inside its token budget" (A30 (1): a ceiling). A test that measures a sample is again called a bound.
   - Direction: give the tab's line a length cap in config (or fold its counters), and fill the tab in `_fill_every_list`.
2. **Two stale statements (read). AMBER, small.**
   - The PR body says "`tests/agents/test_memory_long_run.py`, 15 tests". It has 16 since `d5a1df8`.
   - `docs/agents/STATE.md:97` (on `main`, not touched by the PR) says "QA round 2 was RED on the briefing budget; the last commit is not seen by QA; a third round is Daniel's call". Round 3 was AMBER and this is round 4. When the PR merges, the row's "Not on `main`" becomes false too.
   - `docs/project/DECISIONS.md` A30 (3) stays "open" once this is built.
   - Direction: put the count right, and update the STATE row and A30 (3) in the same change.

## Acknowledged
- K6: the brain's memory is not in a save. The save runs here were rule-driven; the engine's relation book and the Cabildo's `lasting` came back whole.
- K4: the cast and the order table live in modules. One world with a cast per process, through `clean_room`.

## Checked and sound
- **The lasting candidacy and the public line (run and read).** A lasting candidacy does not put a candidate in every house's public line between elections.
  - `cabildo.py:181` clears `candidates` at each election. `redeclare` (`agent_actions.py:3633`) stands the lasting ones again only when the canvass opens, CABILDO_CANVASS_TURNS (2) before the next.
  - In the probe, candidates were in the public eye on the 2 canvass turns of each 4-turn year (12 of 24 turns), as before #169. On none of the turns in between, although Casa Aguirre's candidacy was lasting all the while.
  - `in_the_public_eye`'s test `cab.get("next_election")` is always true in a world that holds elections: the snapshot always names the next one. So the cleared list is what keeps candidates off the tab between elections, not that test.
  - A house that STANDs mid-year (a cast house may, any turn) is a candidate from then to the election: at most a turn or two more.
  - Whichever turns they take, candidates get at most one line, for the candidate the house dealt with last. That is what A30 (3) rules: "keeps its one line for the candidate the house last dealt with".
- **The PR body's figures.**
  - `compare`: bound worst 9,545 -> 9,539, cases 5,231 -> 5,222, letters, run1586 and run1600 unchanged, 239 paired.
  - 168 + 56 offers lines lose their zero side. 64 gift lines give way. The 32 "figures gone" are the 500-peso gifts to the Governor in the bound.
  - Golden run unchanged; ontology up to date.
- **Money.** `flows.unexplained` 0.0 on every turn of both save runs; no money path is touched.
- **A31 (1)** ("the single-pass briefing is frozen (no new lines)"): this PR adds no line. It reorders the tab and shortens one kind of line.
- **State outside the engine.** No new module state, and nothing keyed by `id()`. `BRIEFING_DEALINGS_PUBLIC` is read at call time. `run_turn`, `play_server.py` and `build_html` are not touched.

## Not checked
- Ruff on the host (not installed). GitHub's lint job passed on `4d9d7e6`.
- `tools/test_fast.py`: the image has no `pytest-xdist`, and fetching it means a host other than GitHub. My single-process reverse run gives the PR body's counts, and GitHub's check covers the forward order.
- Five of the six frozen cases: their recorded runs are not on this machine. The PR's own `compare` had the same one case.
- A run in which a house fails, or a name is used twice: round 3's synthetic checks stand, and no new code touches `_ruined`.
- A run with a model: not allowed (costs money).

## Asks
- Round 4 (C15): merge PR 92 as it stands (my advice: yes, once the two stale lines are fixed), cut it down, or hold it?
- `main`'s bound and the dealings tab: one option is a length cap on a "Who you deal with" line, in config, with `_fill_every_list` filling the tab to it. The other is to accept that tab as outside the bound, and say so beside `BRIEFING_TOKEN_BUDGET`.
- In the bound, four houses in play push the house's own gifts to the Governor off its tab (the 32 figures). Should the Governor count as "in play" for a house with an open petition or a recent gift, or stay off its tab, as built?

## Next
- Next: Danilo - `docs/project/DECISIONS.md` A31's status cell says "(7) built 2026-12-21 (#169 ...)" and then "(7) not built". It is on `main`, not this PR.
- Next: Danilo - `docs/agents/STATE.md:97` (PR 92's row) against the review notes and the branch.

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted. It held `main` exported with `git archive`, a mutant copy, the plugins, the probes, the briefing files and their outputs.
- My container `tomas-r4-rev` ended and was removed (`--rm`). I touched no other container, the GPU or port 8090, and none of the loop worktrees.
- Python runs on the host wrote no bytecode (`PYTHONDONTWRITEBYTECODE=1`). The `__pycache__` folders already in the worktree, among them `tests/__pycache__/test_sim...pyc` from before the partition, are not mine. No run wrote to `logs/`.
- This note is the only file added to the worktree. It is uncommitted.

## About my brief
- Step 1 asks me to run the gate "as it stands". On this machine that is ruff-less on the host, and `test_fast.py` needs a package the image lacks. For a branch that already has `main` as an ancestor, GitHub's check on the very commit is the gate. My own run added the reverse order, which GitHub does not run.
