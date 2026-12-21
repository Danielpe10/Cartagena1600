# Vera — the open pull requests and the branches without one — 2026-12-04
**Status:** AMBER — `main` is unprotected; #11 and #12's work reached `main` while this note was being written (so #12 is a stale open PR); five branches hold work with no PR or a stale one, and three of them no longer merge cleanly.
**Looked at:** `origin/main` at 6177c13 (fetched twice; it moved from 74272c4 during the run), GitHub API read at about 22:00 UTC. Working trees: every linked tree is clean and level with its `origin/` branch, except the main clone (`human-seat` checked out): two modified `studio/maps/*.png` and two untracked items (`_review_out/`, `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md`), no known session claims them.

## Bottom line
"The PRs are a mess" is mostly one thing: PRs #11 and #12 were merged into `main` by a local merge (6177c13, checked green on push at 21:54 UTC), and #12 is still shown as open on GitHub though its tip (48a3ef4) is on `main`. Close it. Of the real work left, **#8 `art-ashes` is the only PR that is ready now** (clean merge, gate passes on the merge result); `world-1586` merges clean on top of it. The construction line (`construction-contracts`, then `play-1586`) and `human-seat` and `society-s1` each conflict with today's `main` and need `main` merged into them first.

## What I ran
- API (GET): `pulls?state=all`, `pulls/<n>`, `commits/<sha>/check-runs`, `actions/runs`, `branches`. `main` `protected: false`.
- `git fetch --all --prune`; `merge-base --is-ancestor`, `rev-list --count`, `diff --stat A...B`.
- **`git merge-tree --write-tree --name-only`** (trial merges; adds loose objects, moves no branch) of every branch against `origin/main`, and of each stack against its base.
- Gate on merge results: `git archive` of the merged tree into a scratch subfolder (deleted afterwards), then `tools/build_ontology.py --check` and `pytest tests -q -p no:cacheprovider` with the interpreter the caller named, `PYTHONUTF8=1`. `tools/golden.py` was not run as a separate step (the workflow runs ontology + pytest only). Done for `art-ashes` and `world-1586` only; the others do not merge, so there is no tree to test.

## The picture (against `origin/main` 6177c13)
| Branch | PR | Head matches PR / pushed | Check on that head | Contained in main? | Behind / ahead of main | Merge into its base | Merge into `main` today (merge-tree) | Gate on merge result |
|---|---|---|---|---|---|---|---|---|
| `art-ashes` | #8 open → main | yes (29e0a0e) | pytest success 16:29 UTC | no | 66 / 11 | clean | **clean** (exit 0) | **pass**: ontology current, 243 passed |
| `construction-works` | #12 open → `construction-goods` | yes (48a3ef4) | none on this head (base is not main; the push to main ran on 6177c13, success 21:54) | **yes**, tip is an ancestor of main | 37 / 0 | n/a | n/a | main's own push check: success |
| `construction-goods` | #11 merged 21:54 UTC | yes (df4497b) | pytest success 17:03 UTC | **yes** | 55 / 0 | n/a | n/a | n/a |
| `construction-contracts` | none | pushed (2ac56e3) | never checked | no | 37 / 23 | clean onto `construction-works` | **conflicts**: `tests/golden/rule_city.json`, `tests/test_guardrails.py` | CANNOT TELL |
| `world-1586` | none | pushed (31c2b30) | never checked | no | 66 / 17 (11 are `art-ashes`' own) | clean onto `art-ashes` | **clean** | **pass**: ontology current, 258 passed |
| `play-1586` | none | pushed (b2240a9) | never checked | no | 37 / 43 | clean onto `construction-contracts` | **conflicts**: same two files | CANNOT TELL |
| `human-seat` | none | pushed (070a44c) | never checked | no | 66 / 5 | n/a | **conflicts**: `.gitignore` only (both sides appended lines) | CANNOT TELL |
| `society-s1` | none | pushed (6c73a7e), dated Dec 2 | never checked | no | 68 / 1 | n/a | **conflicts**: `agent_actions.py`, `tests/test_politics.py` | CANNOT TELL |

Stacks: #12 was stacked on #11 (both now in main). `construction-contracts` is stacked on `construction-works` (now in main, so it can go straight to `main`). `world-1586` is stacked on `art-ashes` (#8). `play-1586` contains `construction-contracts` and a merge of `world-1586`: it is the two lines joined, 43 commits ahead of main.

## Findings
1. **#12 is open but its work is on `main`** (tip 48a3ef4 is an ancestor of `origin/main`; #11 shows merged at 21:54:33 UTC, #12 does not). Cause: both were landed by one local merge commit, 6177c13 ("Merge pull requests #12 and #11"), then pushed. *read/run*. Harmless; leaves a misleading open PR with a dead base.
2. **`main` is still unprotected** and 6177c13 was a push that skipped the pull-request check; the push check on it came out green afterwards (success 21:54 UTC), so nothing was lost. AMBER, as before.
3. **`construction-contracts` and `play-1586` conflict with `main`** in `tests/golden/rule_city.json` and `tests/test_guardrails.py` (`play-1586` the same two). The golden file moved on `main` through rulings 1204/1204b and the depot cap; it has to be regenerated on the merged result, not hand-picked. Reproduce: `git merge-tree --write-tree --name-only origin/main origin/construction-contracts`. Neither branch has ever had a gate run (no PR). *run*.
4. **`human-seat`**: one-line conflict in `.gitignore` (both sides added lines at the end: `runs/saves/`, `runs/_test_seat/`, and on main `*.world.*.tmp`; `_crew_scratch/` is on both). Never checked. Five commits, 15 files, none touches the engine files the other lines change (merge-tree with `construction-goods` and `construction-contracts` was clean earlier). *run*.
5. **`society-s1`** has had no PR since its commit on Dec 2; it now conflicts in `agent_actions.py` and `tests/test_politics.py` with `main`, and it also touches `config.py`, `engine.py`, `people.py`, `studio/ontology.json`, which the construction line changed too. Of all the branches it is the oldest and the one most likely to need a decision on whether it is still wanted (main now holds "calidad" rulings and `tests/test_contentment_and_interest.py`). *read*, Daniel to say.
6. **Overlap between the open lines:** `art-ashes`/`world-1586` share `studio/README.md`, `docs/view/ART_ACT1_ASHES.md`, `tools/art/ashes.py` (a stack, no conflict). `art-ashes` touches no code the construction line touches. `construction-contracts`/`play-1586` and `society-s1` both change `agent_actions.py` (conflict after contracts, clean before: `merge-tree construction-goods + society-s1` conflicted only in `tests/test_politics.py`). Everything else is disjoint. Merge order matters only between the construction line and `society-s1`.
7. **History:** `art-ashes`, `world-1586`, `human-seat` and the construction branches all have `139666e` (the rewritten step-1 commit) as their merge-base, so no pre-rewrite hash problem. `society-s1`'s base `25801f0` is in `main`'s history too.

## Recommended merge order
| # | What | Action | Needs first | What Daniel clicks |
|---|---|---|---|---|
| 1 | #12 `construction-works` → `construction-goods` | **Close as already merged** | nothing | On PR #12: "Close pull request" with a one-line comment "in main by 6177c13". Then delete branches `construction-goods` and `construction-works` if wanted (their tips are in main). |
| 2 | #8 `art-ashes` → main | **Merge** | nothing; gate passes on the merge result (243 passed) | "Merge pull request" (plain merge commit) once the check on the PR is still green after `main` moved (it ran before 6177c13; GitHub will show it). If GitHub says the branch is out of date, press "Update branch" first (it merges `main` in; no rebase). |
| 3 | `world-1586` (no PR) | **Open a PR → main after #8 lands**, merge | #8 | "Compare & pull request" for `world-1586` → `main`; after #8 merges the PR shows only its 6 own commits. Gate passes on the merge result (258 passed). Do not merge before #8. |
| 4 | `construction-contracts` (no PR) | **Needs a fix first** | `main` merged into it, `tests/golden/rule_city.json` regenerated, `tests/test_guardrails.py` conflict settled, suite run | Nothing until the owner has pushed the fix; then open a PR → `main` (its base `construction-works` is already in main, so no stacking) and merge. |
| 5 | `play-1586` (no PR) | **Hold**; it is contracts + `world-1586` | #3 and #4 | After #3 and #4, merge `main` into it (it should become clean or nearly), then open a PR → `main`. Or close the idea and keep only #3 and #4. |
| 6 | `human-seat` (no PR) | **Needs a fix first** (trivial) | `.gitignore` resolved by keeping all lines | After the fix: open PR → `main`, check, merge. Independent of everything above. |
| 7 | `society-s1` (no PR) | **Daniel's call**: bring it up to date or retire it | `main` merged into it; conflicts in `agent_actions.py` and `test_politics.py` | Nothing now. |

Why this order: #8 and `world-1586` are the only ones that pass the gate on the merge result today, and they do not touch the engine, so they cannot disturb the construction line. The golden file is touched by every code line; do the construction line next so that `human-seat` and `society-s1` are brought level only once.

## Acknowledged
None from `crew/ACKNOWLEDGED.md` bore on this question (I did not re-read it for this run beyond the guide; if the unprotected `main` is listed there, it stays acknowledged).

## Checked and sound
- Every PR head SHA equals the pushed branch tip (#8, #11, #12). #4, #13, #14 and the earlier ones are merged and their branch tips are ancestors of `main` (`rulings-1204`, `rulings-1204b`, `crew`, `clocks-*`, `governor-chest`, `small-defects`, `foundation-*`): nothing lost there.
- Check runs: `art-ashes` and `construction-goods` heads each have a green `pytest` check; every `main` push since #14 is green.
- All worktrees are clean and level with `origin/`: no unpushed commits in any linked tree.

## Not checked
- The other laptop; anything in `logs/`, `art_raw/`, saves.
- A gate run for `construction-contracts`, `play-1586`, `human-seat`, `society-s1`: they do not merge, so I did not build a resolved tree (that would be fixing).
- GitHub's own `mergeable` field: null for #8 and #11 (not yet computed), `clean` for #12; I relied on `merge-tree`.
- Stale stashes / unreachable commits (`git fsck`) were not searched this time.
- The untracked/modified files in the main clone: not claimed by a known session; left alone.

## Asks
- `society-s1`: bring it up to date, or retire it? (Only Daniel knows whether the S1 calidad work is still wanted.)
- `main` unprotected: turn on "require the pytest check"? Today 6177c13 went in without a PR check.

## Next
- Next: Tomas - the merged trees of `art-ashes` and `world-1586` against `main` 6177c13 (gate already passes; a code look is optional, these are docs, art data and `ashes_layer.py`).
- Next: Laura - `docs/archive/HANDOFF_2026-12-04_ashes_and_construction.md` and the crew notes for PRs 11 and 12 describe them as open/mergeable; they are now merged.

## State I left
Scratch subfolder `_crew_scratch/vera/` deleted (other agents' subfolders untouched). Loose objects added by `merge-tree`. No logs written by me.

## About my brief
It said #11 and #12 were open; they were merged mid-run. A reviewer's "mergeable" rating goes stale the moment `main` moves (it did, 36 then 66 commits). Also the brief's "gate on merge result: ontology check and the suite" is correct but the suite now takes about two minutes.
