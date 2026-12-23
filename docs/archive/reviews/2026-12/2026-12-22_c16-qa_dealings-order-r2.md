# c16-qa — debts repaid beside loans and defaults in the dealings line (PR #181, branch `dealings-repaid`) — 2026-12-22
**Status:** GREEN — all five claims hold in every case I tried, the gate is green on the head commit, and every figure in the documents re-measures. One small fault seen on `main`, outside this PR, is listed apart (finding 1); it does not touch #181's figures.
**Level:** 3 (asked: 3; `c1600/systems/relations.py`). **Round:** 2 on the dealings-line order (round 1: `2026-12-22_c16-qa_dealings-order.md`, #178); see "About my brief" on the note's name. **Took:** about 12 min (12:58 to 13:10 local time).
**Looked at:** commit `1f0c256` on `dealings-repaid` (the same as origin), base `f8ad404` (`origin/main`, #180, unmoved when I fetched). The worktree is clean apart from the author's untracked `_wip/` and this note.

## Bottom line
- #181 can leave draft. The code change only reorders the line: debts repaid now sits between loans made and defaults, right after the offers, and is counted in every line I built with counts below 10^13.
- The briefing figures in the PR re-measure byte for byte, and #180's move of the bound from 9,860 to 9,863 is real.
- The PR body says plainly what the bound's full line gives up: "its word checked", with a gloss. The budget comment and `STATE.md` say it more tersely but truly.

## Earlier findings (round 1, #178)
- F1, three examples showing "gifts, defaults" in the cut-off list: **fixed** (in #178 before merge). `config.py:2246` and the docstrings of `_named` and `_counts` (`relations.py:244`, `:257`) now read "sales, gifts", which can still be printed.
- F2, the bound's record skipping #177: **fixed**. `STATE.md:32` and the budget comment now say "#177 had taken it from 9,882 to 9,858", and this PR adds #180's step the same way.
- The Ask (move debts repaid too): answered by Daniel's ruling, which this PR builds.

## What I ran
I ran everything with the interpreter the caller named, apart from the suite, which ran in the image `cartagena-game:latest`. No model was called and no key was used.
- **Gate.** GitHub's check on `1f0c256`: areas, lint and ontology, whole, core, agents, view and pytest all succeeded (17:57 to 18:00 UTC). On the host, `build_ontology.py --check` says the ontology is up to date (7 s), and `tools/golden.py` says the golden run is unchanged (5 s).
- **Reverse order.** The 107 test files in reverse order, in one process in the image (`test_fast.py --workers 1 --all <files reversed>`). Result: 1,275 passed, 4 skipped and 1 failed, in 9m38s. The failure is `test_run_log::test_the_git_state_names_new_files_and_is_one_hash`, which needs `.git` and is known. The counts match the author's `_wip/suite.log`.
- **Changed test file alone.** `tests/core/test_dealings_line.py`: 7 passed.
- **Claim 3, the briefings.** I ran `tools/agent_briefings.py write` on `main` (`git archive f8ad404`) and on the branch, then `compare`.
  - My files are byte-identical (sha256) to the author's `_wip/before.jsonl` and `_wip/after.jsonl`. The branch's file is the same again with `PYTHONHASHSEED=77`.
  - Bound worst 9,863 -> 9,866. The world hashes are the same. Only the 80 bound briefings differ; the 125 in run1586 (37), run1600 (40), letters (47) and cases (1) are byte for byte the same.
  - `compare` exits 1 with "figure 80" gone. That figure is 199998, the "of N things it told you that were later checked" count in the bound's synthetic lines. The bound's line goes from "...; KIN by marriage; of 199998 things it told you ...; also, not counted: its spying and 15 more" to "...; debts repaid: you 99999, it 99999; defaults: ...; KIN by marriage; also, not counted: its word checked, its spying, your spying, sales, a guild, you left a guild and 10 more". The PR body says exactly this.
- **The history of the bound.** `agent_briefings.py write` on `6827923` (#178 merged), compared with `f8ad404`: bound 9,860 -> 9,863. #180 made that step, as the documents now say. #180 also moved the other worlds' runs (they no longer pair), which is #180's business, not this PR's.
- **Claim 1, the threshold.** `lines_for` on one pair, every counter (four offer kinds) at 10^d - 1, d from 1 to 21, against the Governor and a house:
  - At d = 5 (99999) the offers part is 110 characters and the three credit parts end at 209, close to the PR's "near 215".
  - All three are counted up to d = 13. At d = 14 "defaults" is named. At d = 18 "debts repaid" is named too. Loans made are counted throughout.
  - On #178's order, defaults stayed counted up to d = 18 (round 1). So the change moves the theoretical edge from 19 digits to 14; no count in play comes near either.
- **Claim 2, only the order.** I ran random books through `_pair_parts`, `_counts` and `lines_for`, once in #178's order (the module's tuples patched in memory) and once in the branch's: 5,000 books, 14,839 pairs, counters from 1 to 5 and from 1 to 99999, the Governor among the partners, events of up to 30 words.
  - Every pair holds the same (kind, text) parts as a multiset.
  - The branch's order is in every case "offers, loans made, debts repaid, defaults, then the rest in #178's order".
  - 6,136 lines are identical. Of the rest, 577 are only reordered, and the same length, and 8,126 are capped in both orders.
  - No line is capped in one order and not in the other.
  - No credit kind is ever named rather than counted.
  - Every capped line accounts for all its parts: the parts counted, then the parts named in order, then "N more". All are within 340 characters.
- **Claim 4, defects put back in memory** (a `-p` plugin on `test_dealings_line.py`):

  | Defect | Fails |
  |---|---|
  | #178's order (repaid after gifts) | the renamed test |
  | repaid moved to the very end | the renamed test |
  | defaults before repaid | the renamed test |
  | repaid before loans | the renamed test |
  | repaid dropped | 2 |
  | repaid printed twice | 2 |
  | the three moved after kin, intel, sales, guilds and petitions | the renamed test |
  | label "debts repaid" changed to "repayments" | 2 |
  | `BRIEFING_DEALINGS_COUNTS_CHARS` = 200, 215 or 230 | 2, 3 and 2, the renamed test always among them |

- **A real loan, through the gates.** A offers B a LOAN, B ACCEPTs, B GIFTs A, the loan is repaid when it falls due, then a save, a load and one more turn on the engine and its loaded copy, both alive in one process. I did this on `cartagena_1600` seed 1700 and on `default` seed 2024.
  - The lender's line: "offers: you made 1 (it accepted 1, refused 0); loans made: you 1, it 0; debts repaid: you 0, it 1; gifts: you 0, it 1". The borrower's line is the mirror of it.
  - The engine and the loaded copy print the same line on both sides.
  - `flows.unexplained` is 0.0 on every turn, the loaded copy's included.
  - Round 1's Ask is answered: the repayment now sits next to its loan, not after the gift.
- **A default.** The same steps on `default` seed 2024 and `cartagena_1600` seed 7, with the borrower's cash forced under so it ruins: "loans made: you 1, it 0; defaults: you 0, it 1". The forced cash makes that run's money figures meaningless, so I checked money only on the turns before it.

## Findings
1. **On `main`, outside this PR: `agent_briefings.py compare` prints a percentage beside "mean" that is not the change in the mean (run, then read). AMBER on its own; it does not touch #181.**
   - Where: `tools/agent_briefings.py:238-240`. The percentage is `sum(tb) / sum(ta) - 1`, the change in the total, while the two numbers printed are the means.
   - The two agree when the worlds pair one for one, as they do for #181, so this PR's figures are right. They part when the runs differ.
   - Reproduce: `compare` the briefings of `6827923` against those of `f8ad404`. It prints "letters mean 5670 -> 5668 (+4.4%)" (45 briefings against 47) and "run1586 mean 5187 -> 5146 (-34.5%)" (56 against 37).
   - Breaks: a figure the A30 reviews read, the next time a change moves a run (#180 was one).
   - Direction: print the change in the mean, or label the figure as the total.

## Acknowledged
- K4: the cast and the order table live in modules. I used one world with a cast per process, through `golden.clean_room`.
- K3 and K11: saves are pickles. I loaded only saves this run wrote, in my scratch folder, and deleted them.

## Checked and sound
- **The code (read).** The change is two module-level tuples of labels, read when the line is built. There is no new state and nothing keyed by `id()`, and no money path, order or save is touched. `run_turn`, `play_server.py` and `build_html` are not touched. Nothing outside `relations.py` reads `_CREDIT` or `_WORDS`. The tests that read the line elsewhere look for substrings.
- **Documents (re-counted).**
  - The budget comment's figures and `STATE.md:32` match my measurements: 9,866 against 9,863, #180's 9,860 -> 9,863, and "134 tokens (1.3%)" (10,000 - 9,866).
  - `AGENTS_AND_WORLD.md:222` ("always counted") holds for any count under 10^13.
  - The relations comment's "about 110 characters" is the offers part at five digits.
  - A30's status cell says what was built.
  - The PR body's "80 figures gone, all in the bound's made-up lines" is right.
- **"Its word checked", plainly?** The PR body says it plainly and glosses it: "the count of what the other said that matched the books". The budget comment ("names its word checked instead") and `STATE.md` ("names its word checked instead of counting it") are true but read oddly, because the kind's name is not quoted. Quotation marks would help; I do not count it as a finding.
- **A nit in the budget comment.** "(debts repaid beside them, Daniel)" opens the comment, so "them" has nothing before it to refer to. The next clause names the three, so the meaning is clear.

## Not checked
- Ruff on the host (not installed). I relied on GitHub's lint job on `1f0c256`.
- Five of the six frozen cases: their recorded runs are not on this machine (the author's run skipped them too).
- A live model run in which a house lends and repays: it would cost money.

## Asks
- None for this PR.

## Next
- Next: Laura - round 1's hand-off still stands, now for two rulings. Daniel's of 2026-12-22 ("move defaults and loans earlier", then "move debts repaid up too") are recorded only inside A30's status cell. The Source column quotes only the words of 2026-12-21.
- Next: Bruno - the "mean" and its percentage in `agent_briefings.py compare` (finding 1) should agree.

## State I left
- I deleted my scratch subfolder `_crew_scratch/tomas/`. It held `main` and `6827923` exported with `git archive`, the plugin, the probes, the briefing files and the run saves.
- `_crew_scratch/` itself did not exist before this review. I left it, empty, as the guide says; it is git-ignored.
- My container ended and was removed (`--rm`). I touched no other container, port 8090, or any other worktree; the `main` checkout at `c16-order-main` was not used.
- Runs on the host wrote no bytecode (`PYTHONDONTWRITEBYTECODE=1`) and nothing in `logs/`: its files are dated 12:04 to 12:05, before my first command.
- Files of others seen and left: `_wip/` (the author's briefing sets, their logs and `suite.log`); `logs/`; `.pytest_cache/` (11:39); `scriptoutputs/all_dc.log` and `briefings_dc.*` (10:11 to 10:14); `studio/maps/cartagena_real.grid.json` (12:04). All are older than my first command.
- This note is the only file added. It is uncommitted.

## About my brief
- **The note's name.** The caller named this note `..._dealings-repaid.md` and called it round 2. By the guide, a round 2 keeps the topic and ends in `-r2` (`2026-12-22_c16-qa_dealings-order-r2.md`). Under the given name, `tools/review_rounds.py` will count it as round 1 of a new topic. I used the caller's path; rename it before commit if the count should hold.
- The guide says never to delete `_crew_scratch/` itself. In round 1 I deleted it because I had made it; this time I left it.
