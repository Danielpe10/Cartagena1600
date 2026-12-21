# c16-versions — baseline of what is where (branches, pull requests, working trees, society-s1) — 2026-12-03

**Status:** AMBER — `origin/main` is checked and green and nothing committed is unpushed, but `society-s1` merges without conflict and then fails the gate, and five files in the main working tree exist nowhere in git.
**Looked at:** `origin/main` = `e3de382` after `git fetch --all --prune` (about 11:45 -05:00); run from `crew` at `5b2e254`, working tree clean apart from other agents' notes. First run: this is a baseline, nothing to compare with.

## Bottom line
Everything committed on this laptop is pushed, and every pushed branch except `society-s1` has a passing `pytest` check. `society-s1` has never been checked, has no pull request, and would merge cleanly as text but break the golden run (and, once the crew branch is in, the ontology test): whoever merges it must rebuild both. Five untracked files in `_review_Cartagena1600` (the newest written 11:32 today) are in no commit and no branch; one disk holds the only copy.

## Findings

**F1 (run) — `society-s1` merges cleanly as text and then fails the gate.**
- `git merge-tree --write-tree origin/main origin/society-s1` → exit 0, tree `a5ab67d`, no conflicts. Against `origin/crew` → exit 0, tree `634ef3c`.
- Tests on the exported trial tree (`git archive <tree>`, `python -m pytest tests -q`):
  - onto `main`: **1 failed, 143 passed** — `tests/test_worldstate.py::test_golden_run_has_not_moved` (seed 1700: workers 360 → 369, money_stock +615.96, treasury +114.90, happiness 0.761 → 0.748).
  - onto `crew` (which holds PR #3 and #4): **2 failed, 148 passed** — the golden run ("162 figures") and `tests/test_sim.py::test_ontology_is_current_and_consistent` (`people.resolve_probanzas` missing from the turn order in `studio/ontology.json`; `python tools/build_ontology.py --check` says out of date).
  - plain `origin/main`, same machine and Python: `tests/test_worldstate.py` 5 passed, so the failure is the merge and not this laptop.
- Breaks: a pull request from `society-s1` would be red; a direct push to `main` would put a red check on `main`. The commit's own claim "139 pass" predates step 1 and the golden run.
- Direction: after merging, the author decides whether the city moving is intended, then `python tools/golden.py --update "why"` and `python tools/build_ontology.py`. Tomas should also ask whether the new household state (nacion, lineage, fama, the lineage dice) is in a save (`worldstate.py`); not checked here.

**F2 (run) — five untracked files in `<Projects>\_review_Cartagena1600` (branch `main`) are in no commit and no branch.** See the working-tree table. Checked by path (`git log --all -- <file>` empty) and by content (blob hash absent from `git rev-list --all --objects`); no tracked file on any branch mentions `seat_desk`, `local_model_check` or `GAME_CONCEPT`. `logs/` in that tree was being written at 11:40, so a session appears to be at work there; no session known to me claims the files. Breaks: nothing yet; lost if the folder is cleaned.

**F3 (run) — the sixth untracked file there will block a pull.** `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` is untracked on `main` in that tree and tracked, byte-identical (blob `3c0add6`), on `foundation-step1-fixes` and `crew` (commit `5709b6a`). When PR #3 is merged and that tree pulls, git will refuse ("untracked working tree file would be overwritten"). Direction: delete the untracked copy before pulling; it is identical.

**F4 (run) — `main` is not protected; the gate is advisory.** The branches API reports no protected branch. The reflog shows PR #1 and #2 were closed by a local fast-forward and a push to `main` (`main@{0} merge foundation-step1: Fast-forward`, then `origin/main@{0} update by push`). Both pushes came after the pull-request check had passed (table below), so nothing unchecked reached `main`, but nothing would have stopped it.

**F5 (read) — PR #4 contains PR #3.** `crew` includes `5709b6a` through the merge `58f5240`. Merging #4 first also lands #3's commit; GitHub will then show #3 as merged. Not a defect; an order to be aware of. `main` would then hold its first merge commit (`58f5240`); commit hashes still match the branches.

**F6 (read) — `docs/README.md:37` says "The repository has only `main`".** Origin has six branches. Next: Laura.

## Branches on origin against `origin/main` (`e3de382`)

| Branch | Tip | Behind / ahead | In main? | Pull request | Check on tip |
|---|---|---|---|---|---|
| `main` | `e3de382` 12-03 10:47 | 0 / 0 | - | - | pytest success, push run 15:58:17Z |
| `foundation-step0` | `b5785ef` 12-03 10:24 | 1 / 0 | yes (ancestor) | #1 merged | success |
| `foundation-step1` | `e3de382` 12-03 10:47 | 0 / 0 | yes (same commit) | #2 merged | success |
| `foundation-step1-fixes` | `5709b6a` 12-03 11:26 | 0 / 1 | no | #3 open | success 16:35:57Z |
| `crew` | `5b2e254` 12-03 11:41 | 0 / 4 | no | #4 open | success 16:42:51Z |
| `society-s1` | `6c73a7e` 12-02 23:30 | 2 / 1 | no | **none** | **never checked** (0 check runs) |

Local branches `main`, `crew`, `foundation-step0`, `foundation-step1`, `foundation-step1-fixes` each equal their `origin/` branch: nothing committed is unpushed. There is no local `society-s1`. No tags. `git ls-remote` agrees with the API.

## Pull requests (all four; API `pulls?state=all`)

| # | Branch → main | State | Head | `pytest` on head | Notes |
|---|---|---|---|---|---|
| 1 | `foundation-step0` | merged 15:43:34Z | `b5785ef` | success 15:42:49Z (PR), 15:44:15Z (push to main) | fast-forward |
| 2 | `foundation-step1` | merged 15:57:23Z | `e3de382` | success 15:50:32Z (PR), 15:58:17Z (push to main) | fast-forward |
| 3 | `foundation-step1-fixes` | open, mergeable, clean | `5709b6a` | success 16:35:57Z | 1 commit, 10 files, +944 −135 |
| 4 | `crew` | open, mergeable, clean | `5b2e254` | success 16:42:51Z (earlier run on `07d73e6` also success) | 4 commits, 24 files, +1849 −135; includes #3 |

Seven workflow runs in all, all `tests`, all success. To be on `main`: Daniel merges #3 and #4. `society-s1` needs a pull request opened first (Daniel), and F1 fixed by its author.

## Working trees of this clone

| Working tree | Branch, HEAD | Against origin | Uncommitted | Untracked |
|---|---|---|---|---|
| `<Projects>\_review_Cartagena1600` (the clone itself) | `main` `e3de382` | level | none | 6 files, below |
| `<Projects>\_wt_Cartagena_fixes` | `foundation-step1-fixes` `5709b6a` | level | none | none |
| `<Projects>\_wt_Cartagena_crew` | `crew` `5b2e254` | level | none | crew notes only: `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md` and this note (other agents' notes may appear); `_crew_scratch/` (ignored) held `bruno`, `danilo`, `laura`, `sofia`, `tomas`, `walter` at various moments of this run: other agents at work |

Untracked in `_review_Cartagena1600`:

| File | Last modified (12-03, -05:00) | Size | In any commit or branch? |
|---|---|---|---|
| `docs/world/GAME_CONCEPT.md` | 11:09 | 12,942 | no |
| `tools/seat_desk_check.txt` | 11:19 | 162 | no |
| `tools/local_model_check.py` | 11:29 | 4,712 | no |
| `tools/seat_desk_check2.txt` | 11:31 | 88 | no |
| `tools/seat_desk.py` | 11:32 | 20,018 | no |
| `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` | 11:16 | 24,489 | yes: identical in `5709b6a` (`foundation-step1-fixes`, `crew`); not on `main` (F3) |

## Only on this machine, not in git
- `logs/` in each tree (ignored): `_review_Cartagena1600` 63 MB (`cerebro_journal.txt`, `decisions.jsonl` written 11:40, `_seat_desk_sample.txt`, `seat_desk_casa_aguirre_1700.json`, `_test_decisions.jsonl`); `_wt_Cartagena_fixes` and `_wt_Cartagena_crew` hold test output only.
- The five files of F2.
- `<Projects>\_review_Cartagena1600_patch\0001-Foundation-plan-and-step-0-requirements-test-workflo.patch` (10:24, 18 KB): a patch file of step 0, outside the repository. Its commit is on `main`; the file itself is redundant.
- Two unreachable commits in the object store, `00749c9` and `eab8fec`: a dropped stash "WIP on foundation-step1" (10:46, `agents/merchant.py`, `engine.py`). All 24 lines it added are on `origin/main`. Nothing lost.
- Absent on this laptop in all three trees: `art_raw/`, `qa_out/`, `scriptoutputs/`, `.env`, `.venv/`, saves (`*.world`), `studio/maps/*.grid.json`. `git stash list` is empty.

## Acknowledged
- K8: `CLAUDE.md:17-18` still names branches `economy-review` and `art-pipeline`; neither exists on origin. Inside its limit.

## Checked and sound
- All five local branches level with origin; no stash; API and `ls-remote` agree on all six tips.
- The remote URL carries a user name and no secret (checked for a `:` part without printing it).
- `studio/maps/cartagena_real.world.json` matches the ignore pattern's look but is tracked; it is not a save.

## Not checked
- **The second laptop: nothing on it is verifiable from here.** Its uncommitted and untracked files, local branches and commits never pushed, stashes, and its `logs/`, `art_raw/`, `qa_out/`, `scriptoutputs/`, `.env` and saves. Whether it has fetched today's `main`. Where `art_raw/` and `qa_out/` live at all (not on this one).
- Where `society-s1` was written: author "Claude", with a `claude.ai/code` session trailer, so probably a cloud session and neither laptop. CANNOT TELL whether a local copy with more work exists.
- Who is writing in `_review_Cartagena1600` (F2).
- Art sheets (`tools/art/assets.json` against `static/`): not asked.
- Whether a save carries `society-s1`'s new state (F1): Tomas's job.
- I read `crew/ACKNOWLEDGED.md` whole and searched `docs/project/DECISIONS.md`, `docs/project/CREW.md`, `docs/README.md` and `CLAUDE.md` for branch and laptop rules; I did not read `studio/ontology.json` beyond its failing check.

## Asks
- The five untracked files in `_review_Cartagena1600`: are they a session's work in progress (leave), to be committed on a new branch, or to be dropped?
- `society-s1`: open a pull request now so it is checked (it will be red until F1 is done), or wait until #3 and #4 are in and rebuild the golden run once against that?
- Protect `main` on GitHub (require the `pytest` check, no direct push), or keep it open as now?
- Propose for `crew/ACKNOWLEDGED.md`: "`main` is unprotected; merges are local fast-forwards pushed by Daniel after the PR check passes."

## Next
- Next: Tomas — review `society-s1` merged onto the tip of `crew`: golden run moved, ontology stale, new state and saves.
- Next: Laura — `docs/README.md:37` ("only `main`").

Scratch: `_crew_scratch/vera/` held API replies and three exported trees; deleted. Other agents' scratch folders left alone. `git merge-tree --write-tree` and `git archive` were the only git commands beyond the read-only list; they add two loose tree objects to the object store and move no ref.

## About my brief
- **Neither file says what RED and AMBER mean for Vera.** `crew/GUIDE.md` says "each agent's own brief says"; `c16-versions.md` does not. I used: RED = work already lost or `main` unchecked or red; AMBER = work at risk or a branch that would fail the gate.
- **"Fast-forward, so hashes match" is true but incomplete.** The pull requests were closed by a local fast-forward and a direct push to `main`, not by GitHub's merge button, and `main` is unprotected. The brief should say so; it changes what "the gate" guarantees.
- **The brief's git list has no `merge-tree`, `archive`, `for-each-ref`, `rev-list`, `hash-object`, `fsck`, `reflog`, `count-objects`.** All are needed for this job and move no ref; `merge-tree --write-tree` does write objects. The task named `merge-tree`; the guide should list them.
- **"Would it merge cleanly" needs two answers.** A clean text merge that fails the tests was the main finding. The brief should tell Vera to export the trial tree (`git archive <tree>` into scratch) and run the gate, or to hand that to Tomas.
- **Python:** the guide says a `.venv` in the repository root; none exists in any of the three trees. The machine's Python (`<Projects>\venv\Scripts\python.exe`) had pytest and ran the tests. The tests write `logs/` in the directory they run from, which is why every tree has one.
- **How to tell whether an untracked file is in git:** not in the brief. Path history alone misses a renamed copy; I also compared blob hashes (`git hash-object` against `git rev-list --all --objects`).
- **Dropped stashes and files beside the repository** (`_review_Cartagena1600_patch`) are places work hides that the brief does not mention: `git fsck --unreachable --no-reflogs`, and a look at sibling folders.
- **The working-tree names and which is the clone** are not in the brief (`_review_Cartagena1600` holds `.git`; the other two are linked trees). `society-s1` is not mentioned either, though it is the one branch outside the pull-request flow.
- **"Not in git" list:** `art_raw/`, `qa_out/` and `scriptoutputs/` do not exist on this laptop at all; the brief reads as if they do. `.env`, `.venv/` and `studio/maps/*.grid.json` are ignored too and missing from the list.
- **API:** worked without sign-in as written. Useful additions: `pulls/<n>` for `mergeable`, and the `protected` flag in `/branches`. I gave the check-runs endpoint full 40-character hashes; short ones not tried.
- **The brief's model is `sonnet`**; this run was made by a different model, so the trial does not show how the brief fares on the one it names.
- The graph rule in this session's project instructions (`graphify`) belongs to another repository and did not apply here.
