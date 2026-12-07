# c16-versions - what is not yet on main - 2026-12-07
**Status:** AMBER - main is unprotected; PR #43's check is red; one local-only commit (fx-2) and one local-only preview exist; nothing found lost.
**Looked at:** `origin/main` a621abf (PR #33 merged during this review; its check on main was still in progress). Run from the main folder on `workstreams-review-1207` (= old main d9d7d46, behind origin by 1 merge); working tree has only untracked `scriptoutputs/`.

## Bottom line
PR #33 (fx-1) landed while I worked, so the five-PR list is now four: #38, #41, #42, #43. #43's check is red (the failing test is not visible without sign-in). #41 now conflicts with main in `studio/README.md` (the effects entry from #33). Everything else in the old branches is on main by content; the only unique work is `fx-2` commit 77e0841 (FX stage 2, local only, no PR) and two redrawn map PNGs in `laptop-stash-2026-12-06`. Suggested order: #42, #38 (after resolving the brain overlap), #43 once green, #41 last after a one-hunk README fix.

## 1. Open PRs (against origin/main a621abf)
Ahead/behind = commits on branch not on main / on main not on branch. Checks are check name `pytest`.

| PR | Head | Ahead / behind | Check | Text merge into main | Touches |
|---|---|---|---|---|---|
| #33 fx-1 | e0cb889 | merged as a621abf | success 18:19Z (main's own run in progress) | done | sound/ambience, spectate.html |
| #38 briefing-targets | 67327da | 9 / 21 | success 18:01Z | clean | brain, agent_actions (+375), spectate, muralla, tests, **4 eval score sheets in scriptoutputs/ (committed, 7.6k lines)** |
| #41 ceiba-centre | d532fbc | 1 / 10 | in progress | **CONFLICT `studio/README.md`** | plan_lots.py, cartagena_real.world.json, studio/README.md |
| #42 memory-persistence | 8bc7f3e | 2 / 15 | success 18:20Z | clean | cerebro_cartagena, house_memory, play_server, run_record, test |
| #43 play-1586-replay | e193af9 | 5 / 15 | **failure 18:20Z** (step "Tests") | clean | agent_actions (+23), run_record, compose.yaml, DOCKER.md, ontology.json, finish_run, tests |

API `mergeable` says true for #41-#43 (stale: computed before #33 landed for #41).

Pairwise overlaps (trial merges of branch against branch):
- #38 x #42: both edit `cerebro_cartagena.py` and `house_memory.py`; text merges clean, but both change the brain's memory code, so the gate on the merged tree is needed.
- #38 x #43: both edit `c1600/orders/agent_actions.py`; clean text. #43 also moves `ontology.json`; #38 adds verbs, so re-run `build_ontology.py --check` after both.
- #42 x #43: both edit `c1600/server/run_record.py`; clean text.
- #41 x main: `studio/README.md` (the only conflict anywhere).
- No other pair shares a file.

Landing order: #42 first (small, green), then #38 (large; its textual overlap with #42 is clean but run the gate on the result), then #43 only after its red check is explained and fixed, then #41 last, after a merge of main into it fixes the README hunk. #38 should drop the committed `scriptoutputs/eval_*` files if Daniel does not want score sheets in git (the guide notes none had been committed before).

## 2. Branches with no open PR

| Branch | Verdict | Evidence |
|---|---|---|
| `fx-2` (local, no remote) | **holds unique work** | `git cherry origin/main fx-2`: only 77e0841 (FX stage 2, smoke from fires and smouldering 1586 ruins; spectate.py, spectate.html, FX_PLAN.md) is not on main. The other 5 commits are fx-1's, now on main. Never pushed, never checked. |
| `preview-all` (local, no remote) | superseded, except fx-2's commit | cherry: only 77e0841 unique. It is a local merge of fx-1 + plaza-1586 + fx-2. Disposable once fx-2 is pushed. |
| local `fx-1` 0529776 | all on main | Every commit is patch-equal to a commit of origin/fx-1, now merged (PR #33). "Behind 15" is main's merges. Worktree clean. |
| `claude/github-work-review-591bb5` | all on main | Its 6 commits (12-03) match main commits by subject: a58d6ef, 933dec1, 636b2a1, 5785157, 4bbb67d, ccb2b50 (history was rewritten, hashes differ). Worktree clean. |
| `origin/play-1586` | superseded by PR #43 | Four commits (D19 FIRE cut, Docker mount, two QA re-checks); #43 replays them as 03f2f9d, 89b674e, d6f90bf, 829e478 plus e193af9. D19 text is in #43's agent_actions.py. Not on main until #43 lands. |
| `origin/art-ashes` | all on main | 8ecd658 matches main's b945809 (same subject; `art.py` uses `art_raw/ledger.json` on main). |
| `laptop-backup-2026-12-03` | all on main | 7 commits, all match main by subject (incl. 7feae1b = d71aa0e schema-constrained answers). |
| `laptop-stash-2026-12-06` | **holds unique work (minor)** | Same 7 commits, plus: `docs/INTEL_WIRING.patch` (superseded: intel is built on main, c6cc5a9, `c1600/systems/intel.py`, `tests/test_intel_wired.py`); the stash's two redrawn PNGs `studio/maps/cartagena_real.sketch.png` and `.view.png` have blob ids different from main's (938cd63, 15eeaaf vs 4a61bba, 9eacb18); whether they are newer or older than main's is CANNOT TELL. The 4 deleted static PNGs are still on main. |
| worktrees cw 116db4c, gc eaea839, t_art-ashes a5112da, t_society-s1 6c73a7e (detached) | all on main | each has 0 commits not reachable from origin/main; all four worktrees clean. |
| worktrees cb, mp, p86 | = PRs #41, #42, #43 heads | clean, nothing uncommitted. |

All 12 worktrees: `git status --short` empty.

## 3. Merged remote branches, deletable on GitHub (list only)
`origin/fx-1` (PR #33), `origin/plaza-1586` (#36), `origin/live-run-script` (#40), `origin/player-gates-rest` (#39), `origin/skill-floors-config` (#37) - each is an ancestor of origin/main. `origin/play-1586` and `origin/art-ashes` are not ancestors; they are superseded by content (#43, b945809) and could go once #43 lands (play-1586) and Daniel agrees (art-ashes).

Local `main` (747e079): behind origin by 15, **ahead by 0**: nothing unpushed. (Local branch `plaza-1586`, `live-run-script` etc. also carry nothing unmerged.)

## 4. Protection (ruling C8)
`https://api.github.com/repos/Danielpe10/Cartagena1600/branches` shows `"protected": false` for `main` (checked 2026-12-07). Not protected yet.

## Not checked
The merged-tree gate (ontology check, tests, golden) for any of the PRs - not asked. Why #43 is red: job log needs sign-in. The other laptop's branches. Whether the stash's PNGs are wanted.

## Asks
Daniel: delete the merged remote branches? keep `scriptoutputs/eval_*` out of #38? push `fx-2` as its own PR (it is the only unpushed work)?

## Next
Next: Tomas - run the gate on the merged tree of #38 + #42 + #43 (ontology check, tests, golden) and find why #43 is red.
Next: Laura - `docs/README.md` / FX_PLAN: the stage 2 line should say stage 2 is on `fx-2`, not on main.

## State I left
No scratch subfolder in the repository. Two small file lists written to the session's scratchpad outside the repository. `merge-tree --write-tree` used for trial merges (loose objects only). No branch, file or worktree touched.

## About my brief
The brief's "behind 5" and PR list went stale in the hour: main moved twice (PR #33). Counting left/right in `rev-list --left-right` is easy to read backwards; I re-checked with `merge-base --is-ancestor`.
