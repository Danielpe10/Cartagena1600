# c16-qa — the dealings line's cap (PR #176, branch `dealings-cap`) — 2026-12-22
**Status:** AMBER — every figure and claim holds, and so does the bound. Two small faults: two kind labels that a model reads the wrong way, and a test that does not see a wrong label.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`, `c1600/sim/config.py`). **Round:** 1 on this topic (it answers finding 1 of `2026-12-22_c16-qa_memory-long-run-r4.md`). **Took:** about 15 min (09:50 to 10:05; the reverse-order suite took 11 of them, alongside the rest).
**Looked at:** commit `a8fa124` on `dealings-cap` (= origin), base `7e23fdb`. `origin/main` has since moved to `4218b32` (view files only: sounds and the 3D view). Nothing there touches this change, and GitHub reports the PR as mergeable, `clean`. The worktree is clean apart from this note.

## Bottom line
- #176 can leave draft once two kind labels are fixed (finding 1), or as it stands if Daniel accepts them.
- The cap holds for any content (fuzzed). A line under both caps is byte for byte what `main` prints.
- Every figure in the PR body re-measures exactly: 9,555 -> 9,906, uncapped 10,631, the other four worlds unchanged.
- Measured against the cap, the bound's fill is the worst case to within about 6 tokens.

## What I ran
I used the interpreter the caller named on the host, and the image `cartagena-game:latest` for the whole suite. No model was called and no key was used. `agent_briefings.py` and `golden.clean_room` send the journal and the decisions file to devnull.
- **Gate.** GitHub's check on `a8fa124`: areas, lint and ontology, whole, core, agents, view and pytest all succeeded (14:46 to 14:48 UTC). On the host, `build_ontology.py --check` is up to date and `tools/golden.py` reports the golden run unchanged.
- **Reverse order.** The 106 test files in reverse order, in one process in the image (`test_fast.py --workers 1 --all`; the image has no xdist, and fetching it would mean a host other than GitHub): 1,263 passed, 4 skipped, 1 failed, in 10m46s. The failure is `test_run_log::test_the_git_state_names_new_files_and_is_one_hash`, which needs `.git`; it is known. These are the author's counts.
- **New tests alone, with the neighbouring files.** `test_dealings_line.py`, `test_memory_long_run.py`, `test_intel.py` and `test_politics.py`: 49 passed (11 s). The bound test `-k every_list_full`: 2 passed (44 s).
- **The PR's figures.** I ran `tools/agent_briefings.py write` three ways: on `main` (`git archive 7e23fdb`), on the branch, and on the branch with both caps set to 10^9 by a wrapper. Then `compare`:
  - bound worst 9,555 -> **9,906**; uncapped **10,631**.
  - cases (one case; the other five need runs that are not on this machine), letters, run1586 and run1600: unchanged, to the token, and the worlds are the same turn for turn. There are 239 briefings in each run.
  - No fact is gone from any briefing. The "links gone" lines are the bound's old short lines that the fill replaced.
  - With `PYTHONHASHSEED=77` the branch's file is byte-identical (sha256 `53f8ba30...`).
- **Live lines.** Every `calls.jsonl` in `<Projects>\Cartagena1600-records\scriptoutputs` (48 files). 208 prompts carry the tab, all from the two runs of 14 December, and they hold 575 lines. The longest counts are 323 characters (324 with the line's full stop), and 2 lines pass 300. The longest last event is 88 characters of text, 105 with the actor's name. The 100-turn bake-offs (14 runs of 15-16 December) record only the tab's size, at most 746 characters for the whole tab, so no single line of theirs can be near the cap. I also ran two 100-turn plays with the scripted cast (1586 seed 1700, 1600 seed 42): the longest counts were 105, and no line was over the cap.
- **Old against new.** 4,000 random books (27 counters, events up to 16 words, five partners, Governor included), run through `lines_for` of `main` and of the branch. 18,623 lines are identical. Of the 1,361 that differ, none is under both caps.
- **Edges and fuzz** of `_counts`, `_named` and `_cut`: 20,000 random part lists, rooms from 0 to 400, kinds up to 35 characters. The output passed the room only where the room was below 3 (`_cut` returns "...").
- **Save and load, other scenario.** I ran the rule city with both rooms set small (60 and 25), so that the cap runs on ordinary pairs, and hashed every house's tab (with `in_play` and `in_the_public_eye`) every turn, once straight and once saved and loaded at the cut:
  - `default` seed 2024, 40 turns, cut at 20: the same digest `6245bc37...`, with 765 lines capped.
  - `cartagena_1600` seed 42, 40 turns, cut at 25: the same digest `8f9dc13c...`, with 468 lines capped.
  - `flows.unexplained` was 0.0 on every turn of all four runs, and on every turn of the two 100-turn plays.
- **Defects put back** (a `-p` plugin, in memory):

  | Defect | Fails |
  |---|---|
  | cap off (`_counts` joins everything) | 3 in `test_dealings_line`; the bound's tab assertion (`:310`) |
  | the event's cap off | 1; the bound's tab assertion |
  | the parts that do not fit dropped without a word | 3; the bound's tab assertion |
  | `_named` loses its number | 3 |
  | `_named` reverses its order | 1 |
  | room +15 | 3 |
  | parts sorted by length | 2 |
  | `kin` dropped | 1 |
  | only one kind named | 3 |
  | **"its spying" and "your spying" swapped** | **none, the bound included** (finding 2) |

## Findings
1. **Two kind labels say the opposite of the fact, and one count lacks its noun (run). AMBER, small.**
   - `c1600/systems/relations.py:261`: the part "you were expelled" is named `you expelled`, and "it was expelled" is named `it expelled`. When the line names it, "also: a guild, you expelled, it expelled" reads as "you expelled it" and "it expelled you". `relations._named(["a guild", "you expelled", "it expelled", "gifts"], 100)` shows it. In the bound's lines `you expelled` is the next name after "you left a guild and 13 more".
   - `relations.py:194`: when no name fits, a single kind comes out as "also: 1 more kinds". That needs `BRIEFING_DEALINGS_COUNTS_CHARS = 20` and one part "Cabildo votes for the other: you 1, it 2". At 340 it needs a line whose leftover room is 18 to 39 characters with one long kind left.
   - The count with names, "and 13 more", has no noun either. It reads well enough after "also:", but nothing tells the model that the named kinds were not counted.
   - Breaks: a briefing line that an agent sees states a false fact. It cannot happen at today's live sizes (nothing reaches 340), so this is AMBER, not RED.
   - Direction: label them "you were expelled" and "it was expelled", write "1 more kind" in the singular, and perhaps open the list with "also, not counted:".
2. **No test sees a wrong kind label (run). AMBER, small (a weak test).**
   - The plugin swapped the kinds `its spying` and `your spying` in `intel.intel_parts` (`c1600/systems/intel.py:280-292`). Every test passes, the bound included. The tests check the order of kinds and the count, never which kind names which part. `test_every_kind_is_either_counted_or_named_in_order` uses invented kinds.
   - Direction: one test that builds a pair with a single count of each kind and checks the named list against the expected labels (it would also have caught finding 1).

## Acknowledged
- K4: the cast and the order table live in modules. I used one world with a cast per process, through `clean_room`.
- K6: the brain's memory is not in a save. The save runs were rule-driven; the relation book came back whole.

## Checked and sound
- **The bound is a bound (run).** `_counts` returns at most `BRIEFING_DEALINGS_COUNTS_CHARS` characters for any parts: in the code, the `also` part is given exactly the room that is left. In 20,000 fuzzed lists the output never passed a room of 3 or more. A single part longer than the room is named, not cut ("also: offers"). The loop is at most n²/2 joins for n of about 22, so it is cheap.
- **Small rooms (run).** When the room is smaller than "also: N more kinds", `_cut` cuts the joined text at a word. Below 3 characters it returns "..." and passes the room by up to 3. That cannot happen at 340 or 120.
- **`_cut` (run).** When the cut falls just after a whole word, it drops that word too: `_cut("aaaa bbbb cccc", 12)` gives "aaaa..." where "aaaa bbbb..." would fit. A text that already ends in "..." gets three more. A last event that ends in "..." with no cut loses its full stop. All three are cosmetic.
- **The fill is the worst, measured against the cap (run).**
  - The four lines go to the four longest names of the roster: Charcutería La Salchicha (24), Aljibe de Santo Domingo (23), Aljibe de los Portales (22), Cantera de Tierrabomba (22). Those are the senders with open offers, so they come first through `in_play`.
  - The last event is the other's, so its name is printed twice, and the event is cut at 120.
  - The counts reach 335 of 340 characters. With 5 more on each line and a three-digit turn (the fill's is 11), the true worst is about 6 tokens above 9,906.
  - The Governor's briefing in the bound is 5,411 tokens, so his tab, which the fill does not fill, is far from the ceiling.
  - Every pair carries the petitions part, although in play only a pair with the Governor does. That makes the counts no longer, because the cap is reached anyway.
  - The order of kinds decides only which kinds are counted, not the length.
- **340 and 120.** 340 is 16 characters above the longest live line (323). 120 is 32 above the longest live event (88). The 94 tokens of headroom (0.9%) are thin. A31 (1) freezes the single-pass briefing ("no new lines"), so no new line is waiting for that room.
  - If Daniel wants more headroom, the event's cap could go to 100 and save about 20 tokens across the four lines without cutting any live event recorded.
  - The cost of the cap: in a line that reaches it, the kinds named rather than counted are the late ones in the order: loans, defaults, denunciations, votes. For a house deciding whether to lend, those matter more than the intel counts that come first. No live line reaches the cap, so this is a note, not a finding.
- **Documents (read and re-counted).** The `BRIEFING_TOKEN_BUDGET` comment (10631, 9906 against 9555, 94 left, the other worlds not moved), `docs/agents/STATE.md:32` (10,631; 9,906; 94 tokens, 0.9%) and the ledger in `AGENTS_AND_WORLD.md:222` all agree with the code and the runs. The config comment's "324" is 323 characters plus the full stop. Its "live up to ~95" is loose (88 of text, 105 with the name), but harmless. The STATE row on #92 is true: #92 was merged as `7e23fdb`.
- **Invariants.** Both numbers are in config and read when called. No new module or class state, and nothing keyed by `id()`. No money path is touched; the golden run is unchanged. `run_turn`, `play_server.py` and `build_html` are not touched. The ontology is up to date.
- **Since `intel_summary`:** it is now called only by `tests/core/test_intel.py:176`. It is harmless, but it is dead code in the game.

## Not checked
- Ruff on the host (not installed): I relied on GitHub's lint job on `a8fa124`.
- Five of the six frozen cases: their recorded runs are not on this machine (the same for the author).
- A live model run of 100 turns with prompts recorded: it would cost money. The 100-turn bake-offs record only the tab's size, not its lines.
- A player's house name in the tab: names are free text and appear twice in a line. That is not this change's, and the bound does not cover it for any list.

## Asks
- Is a dealings line that reaches its cap better off naming its late kinds (as built), or keeping the money kinds (loans, defaults, denunciations) counted ahead of the intel counts? Today no live line reaches it, so this can wait.

## Next
- Next: Danilo - `docs/project/DECISIONS.md` A30's status cell says "#92 ... given its third round (QA round 4: ...)". The ruling asked for "a third round", and by C15's count the round given was the fourth. One of the two words should go.

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted, and `_crew_scratch/` with it: it did not exist before this review and was empty. It held `main` exported with `git archive`, the wrapper, the plugins, the probes, the briefing files and their outputs.
- My container `c1600-tests-6d65eaea` ended and was removed (`--rm`). I touched no other container, the GPU or port 8090, and none of the loop worktrees.
- Runs on the host wrote no bytecode (`PYTHONDONTWRITEBYTECODE=1`) and nothing in `logs/` (there is no `logs/` in this worktree).
- Files of others seen and left: `scriptoutputs/briefings_dc.jsonl` and `.log` (09:33 to 09:41, the author's), and the `__pycache__` folders under `c1600/`, which are older than my runs.
- This note is the only file added. It is uncommitted.

## About my brief
- Step 1 asks for the gate "as it stands". On this machine that means no ruff on the host, and an image without xdist, so `test_fast.py` runs in one process (`--workers 1`). For a pull request with a check on the very commit, GitHub's check is the gate, and my run added the reverse order.
