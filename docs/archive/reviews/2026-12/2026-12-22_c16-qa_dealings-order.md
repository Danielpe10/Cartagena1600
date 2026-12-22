# c16-qa — loans and defaults earlier in the dealings line (PR #178, branch `dealings-order`) — 2026-12-22
**Status:** AMBER — all five claims hold in every case I tried and the gate is green. Two small faults in the comments and documents: three examples of the cut-off list now show a case that can no longer happen, and the record of the bound skips the 24 tokens that #177 took off.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`). **Round:** 1 on this topic. It answers the Ask in `2026-12-22_c16-qa_dealings-cap.md`. **Took:** about 30 min (12:06 to 12:36 local time). The reverse-order suite took most of that, running alongside the other checks.
**Looked at:** commit `58a8c7b` on `dealings-order` (the same as origin), base `33fe574` (`origin/main`, unmoved when I fetched). The worktree is clean apart from the author's untracked `_wip/` and this note.

## Bottom line
- #178 can leave draft once the two documentation faults below are fixed. Daniel can also accept them as they stand: neither changes what a house reads.
- In 5,000 random books, the code change only reorders the line. Loans made and defaults are counted unless a single count has 19 digits or more.
- The briefing figures in the PR re-measure exactly, byte for byte.

## What I ran
I ran everything with the interpreter the caller named, apart from the suite, which ran in the image `cartagena-game:latest`. No model was called and no key was used.
- **Gate.** GitHub's check on `58a8c7b`: areas, lint and ontology, whole, core, agents, view and pytest all succeeded (17:05 to 17:07 UTC). On the host, `build_ontology.py --check` reports the ontology up to date and `tools/golden.py` reports the golden run unchanged (18 s).
- **Reverse order.** The 107 test files in reverse order, in one process in the image (`test_fast.py --workers 1 --all <files reversed>`). Result: 1,274 passed, 4 skipped and 1 failed, in 25m56s. The failure is `test_run_log::test_the_git_state_names_new_files_and_is_one_hash`, which needs `.git` and is known. These are the same counts as the author's.
- **New test file alone.** `tests/core/test_dealings_line.py`: 7 passed.
- **Claim 3, the briefings.** I ran `tools/agent_briefings.py write` on `main` (`git archive 33fe574`) and on the branch, then `compare`.
  - My files are byte-identical to the author's `_wip/before.jsonl` and `_wip/after.jsonl`.
  - The branch's file is the same again with `PYTHONHASHSEED=77`.
  - Bound worst 9,858 -> 9,860. Each world's hash is the same, run for run. Only the 80 bound briefings differ; the 142 in run1586, run1600, letters and cases are byte for byte the same.
  - `compare` exits 1 with "figure 42" facts gone. All of them come from the bound's synthetic lines: "and 14 more" becomes "and 15 more", and the count for "its spying" is now named, not counted. The PR body does not mention that exit code. It is expected: the ruling trades a count for another.
- **Claim 1, the threshold.** `lines_for` on one pair with every counter (four offer kinds) set to 10^d - 1, for d from 1 to 39, against a house and against the Governor. Loans and defaults stay counted up to d = 18. At d = 19 the offers part is 194 characters, and "defaults" is named. At 99999 the offers part is 110 characters, as the comment says.
- **Claim 2, only the order.** 5,000 random books (24 counters, values from 1 to 99999, one to five partners, the Governor among them, events of up to 30 words), each run through `_pair_parts` and `lines_for` of `main` and of the branch:
  - All 14,974 pairs hold the same (kind, text) parts as a multiset.
  - The branch's order is in every case "offers, loans made, defaults, then the rest in main's order".
  - 6,244 lines are identical. Of the 13,730 that differ, 120 are only reordered and 13,610 are capped lines.
  - In no line are loans or defaults named rather than counted.
  - Run through `_counts`, every part list is accounted for: the parts counted, then the parts named, then "N more", adding up to the number of parts, all within 340 characters. No kind is lost.
- **Claim 4, defects put back in memory** (a `-p` plugin, on `test_dealings_line.py`):

  | Defect | Fails |
  |---|---|
  | main's order (`_CREDIT` empty, `_WORDS` as on main) | the new test |
  | only defaults moved back to its old place | 2 |
  | loans and defaults swapped | the new test |
  | defaults dropped | 3 |
  | the two placed after kin | the new test |
  | the two placed after the intel counts | the new test |
  | `BRIEFING_DEALINGS_COUNTS_CHARS` = 200 | 2, the new test among them |

- **A real loan, through the gates.** A offers B a LOAN, B ACCEPTs, B GIFTs A, then 3 turns, a save, a load and one more turn. I did this on `cartagena_1600` seed 1700 and on `default` seed 2024. The line reads "offers: ...; loans made: you 1, it 0; gifts: you 0, it 1; debts repaid: you 0, it 1". The engine and the loaded copy print the same line, and `flows.unexplained` is 0.0 on every turn.
- **Save and load, two scenarios, the rule city.** Every house's tab (with `in_play` and `in_the_public_eye`) hashed every turn, 40 turns, once straight and once saved and loaded at the cut:
  - `default` seed 2024 (cut at 20): the same digest `3621a36a...`, 7,326 lines.
  - `cartagena_1600` seed 7 (cut at 25): the same digest `f8b95267...`, 5,358 lines.
  - `flows.unexplained` was 0.0 throughout.
  - Not one of these lines holds a loan or a default: the rule city makes none between houses. The 48 `calls.jsonl` of recorded live prompts in the records repository hold none either.
- **The figure history.** I ran `agent_briefings.py write` on `3dcde92` (#176 merged): the bound measures 9,882 there. #177 took it to 9,858 (finding 2).

## Findings
1. **Three examples of the cut-off list now show a case that cannot happen (read, and run for "cannot"). AMBER, small.**
   - Where: `c1600/sim/config.py:2244` ("also, not counted: gifts, defaults"), and the docstrings of `_named` (`c1600/systems/relations.py:243`) and `_counts` (`relations.py:256`), both "also, not counted: gifts, defaults and 3 more".
   - Since this change, defaults comes before gifts and is always counted. A list that names "gifts, defaults" is the old order and, by claim 1, cannot be printed.
   - Reproduce: `grep -n "gifts, defaults" c1600/sim/config.py c1600/systems/relations.py`, against the fuzz above (defaults never named).
   - Breaks: a statement in the code that the code no longer makes true (guide: a stale statement is AMBER). It is the example the next reader of `_named` will trust.
   - Direction: give the three examples kinds that can still be named (for example "its spying, sales and 3 more").
2. **The record of the bound jumps from 9,882 to "main's 9,858" without naming #177 (run). AMBER, small.**
   - Where: `docs/agents/STATE.md:32` says "the bound fills the tab, 9,882, so 118 tokens (1.2%) were left. Loans made and defaults then moved ...: 9,860 against main's 9,858". The `BRIEFING_TOKEN_BUDGET` comment (`c1600/brain/cerebro_cartagena.py:1315`) has the same two figures.
   - Measured: 9,882 on `3dcde92` (#176) and 9,858 on `33fe574` (#177 merged). The -24 is #177's: run1600 and letters also moved there. #177 did not record it, and this PR's text reads as if 9,882 and 9,858 were one state.
   - Breaks: two figures in one paragraph whose difference has no cause given.
   - Direction: one clause, "(#177 took it to 9,858)".

## Acknowledged
- K4: the cast and the order table live in modules. I used one world with a cast per process, through `golden.clean_room`.
- K3 and K11: saves are pickles and carry the whole log. I loaded only saves this run wrote, in my scratch folder, and deleted them.

## Checked and sound
- **The code (read).** `_CREDIT` and `_WORDS` are module-level tuples of labels, not numbers, and are read at call time. There is no new state and nothing keyed by `id()`. The `words` helper keeps main's test (`me.get(key) or them.get(key)`) and main's text. No money path, order or save is touched. `run_turn`, `play_server.py` and `build_html` are not touched.
- **Length.** A line under the cap has the same length in either order: the same parts and the same separators. So the change cannot cap a line that was not capped before. That is why the live-like worlds do not move.
- **Who reads the line.** The brain (`cerebro_cartagena.py:829-831`) and the human seat's desk (`tools/seat_desk.py:184`, `tools/seat_play.py:255`, limit 6). No code parses the order. The tests that read the line look for substrings (`test_politics.py:142`, `test_sim.py:352-355`, `test_intel_wired.py:82`).
- **The claim's floor.** It needs the cap at about 210 characters or more. The test fails at 200, so a lowered cap would be caught.
- **Documents (read and re-counted).**
  - `AGENTS_AND_WORLD.md:222` ("always counted") holds at 340 for any count under 10^18.
  - STATE's "140 tokens (1.4%)" is 10,000 - 9,860.
  - The budget comment's "names its spying instead" matches the bound's lines: "also, not counted: its spying and 15 more", where main had "your spying, sales, a guild and 14 more".
  - A30's status cell says what was built.

## Not checked
- Ruff on the host (not installed): I relied on GitHub's lint job on `58a8c7b`.
- Five of the six frozen cases: their recorded runs are not on this machine. The author could not run them either.
- A live model run in which a house lends: it would cost money. No recorded prompt holds a loan or a default.

## Asks
- Debts repaid, forgiven and demanded stay at the end, so a full line can count "loans made" and only name "debts repaid", and in a short line a gift sits between a loan and its repayment (the real-loan run above). Keep it as built ("loans and defaults" only), or move repaid too? At 99999 it would still fit: about 245 of 340 characters.

## Next
- Next: Laura - Daniel's ruling of 2026-12-22 ("move defaults and loans earlier") is recorded only inside A30's status cell, as "(Daniel, 2026-12-22)". The Source column quotes only the words of 2026-12-21. Should it be its own row, or quoted in A30's source?

## State I left
- Scratch subfolder `_crew_scratch/tomas/` deleted, and `_crew_scratch/` with it, because it did not exist before this review. It held `main` and `3dcde92` exported with `git archive`, the plugin, the probes, the briefing files and the run saves (all deleted).
- My container `c1600-tests-b93af0f4` ended and was removed (`--rm`). I touched no other container, the GPU, port 8090, or any other worktree.
- Runs on the host wrote no bytecode (`PYTHONDONTWRITEBYTECODE=1`). My runs sent the decisions file to devnull (`clean_room`) and wrote nothing in `logs/`.
- Files of others seen and left: `logs/` (`decisions.jsonl`, `cerebro_journal.txt` and `_test_runs/`, all from 12:04 to 12:05, before my first command) and `_wip/` (the author's `before.jsonl`, `after.jsonl`, their logs and `suite.log`). I read them only.
- This note is the only file added. It is uncommitted.

## About my brief
- The caller said "scratch goes in the worktree's `_wip/`", and the guide says `_crew_scratch/<name>/`. I used `_crew_scratch/tomas/` inside the worktree, which satisfies both: it is git-ignored, so `test_fast.py` does not pack it, and it is not a temp folder.
- Starting three background runs in one shell line lost the interpreter variable for two of them. That was my error, and I re-ran them. It cost about 5 minutes.
