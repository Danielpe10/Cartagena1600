# c16-versions — where everything is after the rewrite, and how to land the stack — 2026-12-04

**Status:** AMBER — nothing is lost and no branch brings the old identity back, but the six pre-rewrite commits are still publicly retrievable from GitHub, `main` is unprotected, four pushed branches have never been checked, and three of the other sessions' branches will not pass the gate once the stack is on `main`.
**Looked at:** `origin/main` = `139666e`, top of the stack `origin/clocks-calendar` = `cc2ef08`, after `git fetch --prune` at 10:10 and again at 10:40 (-05:00). Run from `<Projects>\_wt_Cartagena_chest` on `clocks-calendar`; tracked files clean. Re-check of `2026-12-03_c16-versions_baseline.md`.

## Bottom line
1. **Land the stack with "Create a merge commit" only, bottom to top, or as one pull request from `clocks-calendar`.** Never "Squash and merge" or "Rebase and merge" on any of them: a squash of any step makes every branch above it conflict in `tests/golden/rule_city.json` (table in F4). `clocks-calendar` has no pull request and has never been checked on GitHub.
2. **The old identity is gone from every branch, but not from GitHub.** All six old commits answer by hash on the public API, and two are pinned by `refs/pull/1/head` and `refs/pull/2/head`. Only GitHub Support can remove them.
3. **After the stack lands, `construction-goods`, `construction-works` and `society-s1` each need a merge of `main` with hand work** (golden figures regenerated; for the first two, conflicts to resolve). `art-ashes` and `human-seat` are safe.

## Earlier findings (baseline note, 2026-12-03)
| Earlier | Now |
|---|---|
| F1 `society-s1` merges as text and fails the gate | **Still open, grown**: three tests fail on the stack top (F5) |
| F2 five untracked files in the main clone in no commit | **Changed**: that tree is now on `human-seat`; its untracked files today are five under `_review_out/` (another session's probes and notes) and the QA note below |
| F3 untracked `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` there will block a pull | **Still open**: same file, same content as the tracked one (blob found once in `git rev-list --all --objects`). It will block a checkout or merge that brings the tracked copy; delete the untracked copy first |
| F4 `main` not protected | **Still open** (F3) |

## Where everything is (item 1)
Ahead/behind is against `origin/main`. Every local branch equals its remote tip; nothing committed is unpushed. Check = `pytest` from `/commits/<sha>/check-runs`, times in UTC.

| Branch | Tip | Behind/ahead | Pull request | Check on the tip | Working tree `<Projects>\...` and uncommitted files |
|---|---|---|---|---|---|
| `main` | `139666e` | 0/0 | (PR 1, 2 closed, merged) | success 12-03 19:27 | none checked out |
| `foundation-step0` | `2b0247c` | 1/0 | PR 1, closed | - (on `main`) | - |
| `foundation-step1` | `139666e` | 0/0 | PR 2, closed | as `main` | - |
| `foundation-step1-fixes` | `fdcdf5c` | 0/2 | PR 3 open, mergeable clean | success 12-03 19:31 | `_wt_Cartagena_fixes`, clean |
| `crew` | `e8d70d2` | 0/11 | PR 4 open, clean | success 12-03 22:03 | `_wt_Cartagena_crew`, clean |
| `small-defects` | `8ddde75` | 0/3 | PR 5 open, clean | success 12-04 15:06 | `_wt_Cartagena_defects`, clean |
| `governor-chest` | `eaea839` | 0/14 | PR 6 open, clean | success 12-04 15:08 | - |
| `clocks-voyages` | `b802421` | 0/15 | PR 7 open, clean | success 12-04 15:13 | - |
| `clocks-words` | `df51cda` | 0/16 | PR 9 open, clean | success 12-04 15:20 | - |
| `clocks-calendar` | `cc2ef08` | 0/17 | **none** | **never checked** (gate run here: passes, F4) | `_wt_Cartagena_chest`; untracked: today's crew notes in `docs/archive/reviews/` |
| `art-ashes` | `c836133` | 0/10 | PR 8 open, clean | success 12-04 15:18 | `_wt_Cartagena_ashes`, clean |
| `construction-goods` | `df4497b` | 0/11 | **none** | **never checked** | `_wt_Cartagena_construction`; 7 untracked `_scratch_*.py` at the root |
| `construction-works` | `116db4c` | 0/8 | **none** | **never checked** | `_wt_Cartagena_works`, clean |
| `construction-contracts` | `116db4c` | 0/8 | none | never checked | `_wt_Cartagena_contracts`, clean. Same commit as `construction-works`: a branch with nothing of its own yet |
| `society-s1` | `6c73a7e` | 2/1 | **none** | **never checked** | remote only; no local branch |
| `human-seat` | `6801202` | 0/3 | **none** | **never checked** | the clone, `_review_Cartagena1600`; 2 modified `studio/maps/cartagena_real.*.png`, untracked `_review_out/` (5 files) and the QA note (F3) |

Changed while I worked: `construction-goods` moved from `0aed41e` to `df4497b` (seven commits made and pushed between 10:10 and 10:40). A session is writing there now.
`human-seat` is no longer local only: it is pushed and equal to `origin/human-seat`. No tags on the remote. No stash in the clone. The second laptop: not verifiable from this machine.

## What I ran
- `git fetch --prune origin` (twice), `git worktree list`, `git branch -vv`, `git ls-remote --heads|--tags origin`, `git ls-remote origin 'refs/pull/*'`, `git status --porcelain` in all nine trees, `git rev-list --left-right --count`, `git merge-base`, `git merge-base --is-ancestor`, `git log --format=%ae/%ce`, `git fsck --unreachable --no-reflogs`, `git stash list`.
- `git merge-tree --write-tree` (trial merges; they add loose objects and move no branch): 7 stack branches into `origin/main`; 20 squash simulations (`--merge-base=origin/main <lower> <upper>`); 5 other branches against `origin/clocks-calendar` and against `origin/main`; 7 pairs among the other branches.
- Public GitHub API, GET, no sign-in, 32 requests: `/pulls?state=all`, `/pulls/3`..`/pulls/9`, `/branches/main`, the repository, `/commits/<sha>/check-runs` for 13 tips, `/commits/<sha>` for 9 old hashes.
- The gate (`tools/build_ontology.py --check`, `pytest tests -q -p no:cacheprovider`, `tools/golden.py`; golden scenario `cartagena_1600`, seeds 1700 and 42) with the interpreter the caller named, `PYTHONUTF8=1`, on `git archive` exports in `_crew_scratch/vera/` only: results in F4 and F5.

## Findings

**F1 (run) — AMBER — the six pre-rewrite commits are still public on GitHub; nothing on any branch carries the old identity.**
- Every commit reachable from the 16 remote branches (151 commits), author and committer alike:

  | Address | Author | Committer |
  |---|---|---|
  | `daniel@local` | 150 | 150 |
  | `n***@anthropic.com` (the one `society-s1` commit, name "Claude") | 1 | 1 |
  | anything else | 0 | 0 |

  Commit messages carry 149 `Co-Authored-By` trailers, all `n***@anthropic.com`. No e-mail-shaped string in any tracked file on `clocks-calendar`.
- No branch and no tag reaches any of `b5785ef`, `e3de382`, `5709b6a`, `07d73e6`, `58f5240`, `5b2e254` (`git for-each-ref --contains` empty for each).
- **Still publicly retrievable:** `refs/pull/1/head` = `b5785ef` and `refs/pull/2/head` = `e3de382` on the remote (`git ls-remote origin 'refs/pull/*'`), so `git fetch origin refs/pull/2/head` hands anyone both commits with the old name and address. All six answer `200` on `GET /repos/.../commits/<full sha>`, each showing author and committer `d***@<a work domain>` and a linked account. The pages of pull requests 1 and 2 list those commits too. `refs/pull/3/head` to `9/head` point at new commits and are clean.
- **Who can remove what:** nobody outside GitHub can delete or move `refs/pull/*`; a pull request cannot be deleted by its owner. The four hashes no ref reaches stay served from GitHub's cache until GitHub collects them. Removing all six needs a request to GitHub Support (remove cached views and dereference pull requests 1 and 2), or deleting the repository and creating it again, which loses the pull requests and the check history. Until then the address is public; the rewrite fixed the branches, not the exposure.
- Eight tracked notes in `docs/archive/reviews/` and one line in `tests/golden/rule_city.json` quote the old hashes (38 lines in all); each is a working link to an old commit on GitHub. Old to new, same tree in every pair: `b5785ef`→`2b0247c`, `e3de382`→`139666e`, `5709b6a`→`22e3ffb`, `07d73e6`→`bbc641f`, `58f5240`→`85fd933`, `5b2e254`→`4788a2e`.
- On this laptop the six, plus three old `art-ashes` commits (`afba69e`, `6de5295`, `fd8a7cc`; never on GitHub: API answers 422), sit unreachable in the clone's object store. A push cannot send them unless a branch is made from one.

**F2 (run) — GREEN — none of the other sessions' branches brings the old commits back (item 3).**

| Branch | `git merge-base` with `origin/main` | Old commits reachable | Addresses in `origin/main..branch` |
|---|---|---|---|
| `art-ashes` | `139666e` (new `main`) | none | 10 commits, all `daniel@local` |
| `construction-goods` | `139666e` | none | 11, all `daniel@local` |
| `construction-works` / `-contracts` | `139666e` | none | 8, all `daniel@local` |
| `human-seat` (local and remote) | `139666e` | none | 3, all `daniel@local` |
| `society-s1` | `25801f0` (two commits before the tip; older than the rewrite and not changed by it) | none | 1, `n***@anthropic.com` |

Merging any of them adds no old commit and no old address. `society-s1` was made by a session with no git identity set, hence the Anthropic address; that is within ruling C3's intent but is not `Daniel <daniel@local>`.

**F3 (run) — AMBER — four pushed branches have never been checked, and `main` takes anything (items 1, 6).** `clocks-calendar`, `construction-goods`, `construction-works` and `human-seat` have no pull request, so the workflow never ran on them (`check-runs` total 0); `society-s1` is the same as on 2026-12-03. `GET /branches/main` → `"protected": false`, `required_status_checks.enforcement_level: "off"`, no contexts. The plan and the workflow's own header say `main` should require `pytest`. Direction: Settings > Branches > protect `main` > require a pull request and the status check `pytest`, and leave "Require linear history" off (merge commits are needed, F4). Which merge buttons the repository allows is not readable without sign-in: CANNOT TELL.

**F4 (run) — the stack is sound and lands cleanly in order; a squash anywhere breaks it (item 4).**
- Each step contains the one before: `main` ⊂ `foundation-step1-fixes` (+2) ⊂ `crew` (+9) ⊂ `governor-chest` (+3, and it contains `small-defects`) ⊂ `clocks-voyages` (+1) ⊂ `clocks-words` (+1) ⊂ `clocks-calendar` (+1). `small-defects` sits on `foundation-step1-fixes`, not on `crew`.
- Trial merge of each into `origin/main`: exit 0, and the merged tree equals the branch's own tree (a fast-forward). So the check each pull request already passed is the check of what lands. GitHub agrees: `mergeable: true`, `clean` for PR 3 to 9.
- Gate on the top of the stack, exported tree `94d1ca9` (= `cc2ef08`): ontology up to date, **154 passed**, golden run unchanged.
- **Out of order with merge commits: harmless.** Merging PR 7 first lands 3, 4, 5 and 6 with it and GitHub marks them merged.
- **Squash or rebase merge: breaks every branch above.** The squashed commit has the same content under a new hash; the next branch still carries the originals, so git sees both sides changing the same lines. Simulated with `git merge-tree --write-tree --merge-base=origin/main origin/<squashed> origin/<next>`:

  | Squashed | Next branch conflicts in |
  |---|---|
  | PR 3 `foundation-step1-fixes` | `crew`: `.gitignore`, `docs/project/FOUNDATION_PLAN.md`, `docs/README.md`, `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`. `small-defects`: `tests/golden/rule_city.json`. `governor-chest` and all above: those five files |
  | PR 4 `crew` | `governor-chest` and all above: `docs/project/DECISIONS.md`, `docs/core/UNITS_AND_TIME.md`, `tests/golden/rule_city.json` |
  | PR 5 `small-defects` | `governor-chest` and all above: the same five files as under PR 3 |
  | PR 6 `governor-chest` | `clocks-voyages`, `clocks-words`: `docs/core/UNITS_AND_TIME.md`, `tests/golden/rule_city.json`. `clocks-calendar`: also `docs/project/DECISIONS.md` |
  | PR 7 `clocks-voyages` | `clocks-words`: `docs/core/UNITS_AND_TIME.md`, `tests/golden/rule_city.json`. `clocks-calendar`: also `docs/project/DECISIONS.md`, `tests/test_sim.py` |
  | PR 9 `clocks-words` | `clocks-calendar`: `docs/project/DECISIONS.md`, `docs/core/UNITS_AND_TIME.md`, `tests/golden/rule_city.json`, `tests/test_sim.py` |

  `tests/golden/rule_city.json` conflicts in every case but one: each step appends to its "history" list and rewrites the figures, and the right resolution is always "take the upper branch's file whole". `studio/ontology.json` does not conflict in any of the 20 cases (only `crew` changes it). A squash also makes "is it on `main`?" unanswerable by hash from then on.

**Recommended landing (Daniel, on GitHub; about ten minutes):**
1. Protect `main` first (F3), so each merge waits for `pytest`.
2. Merge PR 3 with **Create a merge commit**. Wait for the `tests` run on `main` to go green.
3. Merge PR 4 the same way. Then PR 6 (PR 5 closes itself as merged: `small-defects` is inside `governor-chest`). Then PR 7. Then PR 9.
4. Open a pull request `clocks-calendar` → `main`, wait for `pytest`, merge the same way.
5. Do not press "Update branch" with rebase, and do not merge PR 8 or any other session's branch in the middle: `main` then moves and each remaining pull request is re-tested against a merge nobody has run. Land the stack, then the others (F5).
6. Afterwards every laptop and working tree: `git fetch --prune`, and the sessions on `construction-*`, `society-s1`, `human-seat` and `art-ashes` merge `origin/main` into their branch before they open a pull request.

**Simpler alternative:** open one pull request `clocks-calendar` → `main` (17 commits; its tree is exactly what the six steps produce), let `pytest` run, merge it with a merge commit. PR 3, 4, 5, 6, 7 and 9 then show as merged by themselves. Cost: one review page instead of six. This is the safer of the two because there is one button and no order to get wrong.

**F5 (run) — AMBER — conflicts ahead between the stack top and the other sessions' branches (item 5).** `git merge-tree --write-tree origin/clocks-calendar origin/<branch>`. All five merge cleanly into today's `main`; the trouble starts once the stack is on `main`.

| Branch | Text merge with `clocks-calendar` | Gate on the merged tree |
|---|---|---|
| `art-ashes` `c836133` | clean (tree `41a11ff`) | ontology up to date, 154 passed, golden unchanged. **Safe** |
| `human-seat` `6801202` | clean (tree `f0f8f06`); touches no file the stack touches (9 files: `docs/world/GAME_CONCEPT.md`, `static/seat.js`, `tools/seat_*`, `tools/local_model_check.py`) | ontology up to date, 154 passed, golden unchanged. **Safe** (its tools have no tests of their own, so this says only that it breaks nothing) |
| `society-s1` `6c73a7e` | clean (tree `3a5230a`) | **Fails.** Ontology out of date; **3 failed, 164 passed**: `test_sim.py::test_ontology_is_current_and_consistent`, `test_sim.py::test_a_briefing_stays_inside_its_token_budget`, `test_worldstate.py::test_golden_run_has_not_moved`. The briefing-budget failure is new since the baseline |
| `construction-goods` `df4497b` | **conflict**: `tests/golden/rule_city.json`, `tests/test_sim.py` | not runnable with conflict markers. `config.py`, `engine.py`, `studio/ontology.json`, `town.py`, `governor.py`, `play_server.py`, `export_html.py`, `cerebro/cerebro_cartagena.py`, `tests/test_politics.py` are changed on both sides and merge as text: CANNOT TELL whether the result passes; the golden file must be regenerated and the ontology rebuilt in any case |
| `construction-works` `116db4c` | **conflict**: `engine.py`, `tests/golden/rule_city.json`, `tests/test_sim.py` | as above. The `engine.py` conflict is one block at the end of `Engine.__init__` (the stack's `_use_counters` against the branch's 1586 start); both halves are wanted. `run_turn` is changed by both sides (24 and 9 hunks in the file) and merges as text, which is exactly where a silent change to the turn would hide |

Among themselves: `construction-works` + `construction-goods` conflict in `tests/golden/rule_city.json` (goods moved on by seven commits after works branched from it at `0aed41e`); `construction-works` + `society-s1` conflict in `agent_actions.py` and `tests/test_politics.py`; every other pair is clean. The golden file is the standing collision: every branch that moves the city rewrites it, so only one such branch can land without regenerating. Direction: whichever lands second merges `main` into itself, takes `main`'s golden file, runs `python tools/golden.py --update "why"` and `python tools/build_ontology.py`, and says in the commit what moved.

**F6 (run) — AMBER, small — files in working trees that no commit holds.** `<Projects>\_wt_Cartagena_construction`: seven `_scratch_*.py` at the root (a live session's). `<Projects>\_review_Cartagena1600`: `_review_out/` (two probe scripts, three notes) and two modified map images. Dropped stashes in the clone: seven "WIP on ..." commits no ref reaches (`git fsck --unreachable --no-reflogs`), from `foundation-step1`, `construction-works`, `construction-goods` and `clocks-calendar`; for five of them every file equals the branch tip, and the other two differ only in files the branch went on to edit. Nothing looks lost. CANNOT TELL for the two map images whether the change is meant.

## The second laptop after the rewrite (item 7)
Not verifiable from this machine. Rewritten on 2026-12-03 and force-pushed: `main`, `foundation-step0`, `foundation-step1`, `foundation-step1-fixes`, `crew` (and `art-ashes` before its first push). Run this there, in the repository folder, before any other git command. **Do not `git pull` and do not `git push` first:** a pull merges the old history into the new, and the next push would put the old commits and the old address back on GitHub.

```
git status                                  # 1. commit or copy aside anything open; the steps below discard uncommitted changes to tracked files
git config user.name  "Daniel"
git config user.email "daniel@local"
git fetch --prune origin

# 2. what is only on this laptop? (run before any reset; write the output down)
git log --oneline --branches --not --remotes
git stash list
```
If step 2 prints only commits with the six old hashes (`b5785ef`, `e3de382`, `5709b6a`, `07d73e6`, `58f5240`, `5b2e254`) or nothing, there is nothing to rescue. If it prints anything else, that is unpushed work sitting on old history. **Warning: `reset --hard` and `branch -f` below delete it from the branch.** Rescue it first, one line per commit, oldest first:

```
git switch -c rescue-<name> origin/<the branch it belongs to>
git cherry-pick <sha> [<sha> ...]           # only your own commits, never one of the six
```
Then bring every rewritten branch to the remote's version:

```
git switch main
git reset --hard origin/main
git branch -f foundation-step0       origin/foundation-step0        # each line only if that branch exists locally
git branch -f foundation-step1       origin/foundation-step1
git branch -f foundation-step1-fixes origin/foundation-step1-fixes
git branch -f crew                   origin/crew
git branch -f art-ashes              origin/art-ashes                # only if step 2 showed nothing of yours on it
```
(`git branch -f` refuses the branch you are on: `git switch main` first, as above.) Check (in Git Bash, for `sort` and `uniq`), then clear the old commits out of that clone:

```
git log --all --format="%ae%n%ce" | sort | uniq -c     # expect daniel@local and the Anthropic no-reply address only
git reflog expire --expire=now --all
git gc --prune=now
```
The last two lines also destroy dropped stashes and anything else no branch holds: run them only after step 2 came back clean or the rescue branches are pushed.

## Acknowledged
- K8: `docs/WORKSTREAM_*.md` still name `economy-review` and `art-pipeline`; neither exists on the remote. Inside its limit.

## Checked and sound
- Every local branch equals its remote tip (15 of 15); no stash; no tag.
- `origin/main` check green; all seven open pull requests green on their current tip and mergeable.
- The rewrite changed identity only: each old commit and its replacement have the same tree.
- `art-ashes` on top of the stack passes the whole gate.

## Not checked
- The second laptop, and anything git-ignored (`logs/`, `art_raw/`, `.env`, saves, `studio/maps/*.grid.json`): not verifiable from this machine.
- The gate on the two `construction-*` merges (conflicts; resolving them is the authors' work, then Tomas's review), and on the unmerged tips of `construction-goods`, `construction-works`, `society-s1`, `human-seat` on their own, without the stack: started and stopped for time (a gate run took six minutes with three other agents testing in the same folder). All four stay "never checked"; a pull request each will check them.
- Forks of the repository, and whether anyone fetched the old commits while they were on `main`: CANNOT TELL from the public API without sign-in (the repository page shows the fork count).
- GitHub's event feed and Actions logs for traces of the old address: not read.

## Asks
1. The old address on GitHub: write to GitHub Support to dereference pull requests 1 and 2 and collect the six commits, or accept it as public, or delete and recreate the repository (loses pull requests and check history)?
2. One pull request from `clocks-calendar`, or six in order?
3. Protect `main` now (require a pull request and `pytest`)? Proposed line for `crew/ACKNOWLEDGED.md` if not: "`main` is unprotected; limit: Daniel alone merges; look again when a second person pushes".
4. Is the `society-s1` commit's Anthropic address acceptable under C3, or should that one unmerged commit be re-made as `Daniel <daniel@local>` before it lands?

## Next
- Next: Tomas - the merged trees of `construction-goods` and `construction-works` with the landed stack, once their authors have resolved the conflicts: `run_turn` and `config.py` merge as text on both.
- Next: Tomas - `society-s1` on the stack: the new briefing token-budget failure, and whether the city moving is intended.
- Next: Laura - eight notes in `docs/archive/reviews/` quote pre-rewrite hashes (map in F1); ruling C3 in `docs/project/DECISIONS.md` says "Done" while the commits are still public on GitHub.

## State I left
- `_crew_scratch/vera/` (exports, API answers) deleted. Other agents' subfolders (`bruno`, `danilo`, `tomas`) and their new notes in `docs/archive/reviews/` seen and left.
- The gate runs wrote `logs/` only inside my exports, deleted with them. Nothing written outside the repository by me.
- `git merge-tree --write-tree` added loose objects to the clone's object store; `git fetch --prune` updated remote-tracking refs. No branch, index or working tree touched.

## About my brief
- The brief says `human-seat` is a local branch; it is pushed. It also lists four other-session branches; there is a fifth name, `construction-contracts`, on the same commit as `construction-works`.
- The guide forbids an e-mail address in a note while the task asked for counts by address: I masked the local part and, for the old address, the domain too.
- The gate took about 40 seconds per tree alone and up to eight minutes with three other agents running tests in the same folder; a brief that asks for gate runs on several merges should say which ones matter most.
- "Squash simulation" is not in the brief's toolbox: `git merge-tree --write-tree --merge-base=<old main> <squashed branch> <next branch>` does it read-only and belongs there.
