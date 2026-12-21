# c16-qa — pre-PR review of `bake-off` merged with `main` (735818d) — 2026-12-14
**Status:** AMBER — the gate passes on the merge and every committed figure I tied back holds; but the code stamp cannot be reproduced from any commit, the merge changes the rules' city on seed 1700 while the tool lets a paid contestant join the old folders, and `TOKEN_ECONOMY.md` §8 is stale after the grok and Haiku sittings.
**Looked at:** `bake-off-merge` at 735818d (= `bake-off` 20b5bc8 + merge of `origin/main` 40bea5f), worktree `<Projects>\c16-merge`, clean. `origin/bake-off` is still b6a9855 (e4a4b40 and 20b5bc8 are not pushed).

## Bottom line
The branch can merge: nothing in the game moves, the sheets are sound, and the merge is the exact union of both sides. Before the next sitting, fix three things:
- Keep the code version in `plan.json` and refuse a run into a folder of other code before anything is spent (finding 1).
- Make the stamp reproducible (finding 2).
- Bring §8 up to date (finding 3).

After this merge the committed folders are closed. On seed 1700 the rules' play is not the one these sheets were scored against, so a future contestant cannot be paired with them. No document says so yet.

## What I ran
Interpreter: the one the caller named, with `PYTHONUTF8=1`. I sent decisions to `nul` and the journal to scratch, and set both API-key variables to a dummy (the worktree has no `.env`). No provider was called. Scenario `cartagena_1600` throughout.
- **Gate**, on a `git archive` export of 735818d:
  - `build_ontology.py --check`: up to date.
  - `golden.py`: unchanged (2 s).
  - `ruff check .`: clean.
  - Full suite: **660 passed, 1 skipped** (232 s). The same with the test files in reverse order (235 s). The caller counted 661 passed.
- **Rules-only plays**, seeds 1700, 7, 42, 1701, 1702, 1703, 30 turns, watching the cast. Run on an export of 20b5bc8 and on the merge, and compared with every committed sheet's `worth_rules`/`cash_rules`. I also ran `PYTHONHASHSEED` 0 against 999, and seed 42 alone against seed 42 after 1700.
- **Code stamp**: sha1 of the nine `VERSIONED` files, for every commit 1097fec..20b5bc8 and for 4d61a78, in LF and CRLF. I also searched all 512 per-file LF/CRLF mixes of 20b5bc8 for the sheets' `ec5fa82e16`.
- **Independent recomputation** of the full-run comparison: my own t quantile (Simpson integration), the 95% intervals and the paired 99% gaps. Simulated power (20,000 draws) at "seeds needed" and one below it.
- **`bake_off.py report`** on copies of all three committed folders, run with the merged code.
- **`bake_off.py run`** of a scripted contestant (`BAKE_OFF_CONTESTANTS` in scratch) into a copy of `bakeoff_20261214`, on the merged code.
- **Probe**: a cast house that gives the Governor 30 pesos at each decision, 6 and 7 turns, every=3. I compared the timeline's last row with the scored worth.
- **Defect plugin** (`-p`, patches in memory) over the 37 tests of `test_bake_off_stats.py` and `test_bake_off.py`.
- **Hygiene**: a scan of every line `git diff origin/main...HEAD` adds (42,314 lines) and of the branch's commit messages.

## Earlier findings
From `2026-12-14_c16-qa_bake-off_ledgers.md`:

| # | State | Evidence |
|---|---|---|
| 1 | **Fixed** | Balance is the lowest of Caudal, Mando and Honra (A28). The Haiku sitting's balances run from 0 to 82.2, with no cap at 50. |
| 2 | **Changed** | A ruined house scoring 0 is now deliberate. It is commented, and the brief says so (`cerebro_cartagena.py:1118`). |
| 3 | **Partly** | `--reference` and Bonferroni are built, and §8 now says "one sitting in three". `bakeoff_20261214` has no reference, so its leader is still picked afterwards; the report says so. |
| 4 | **Fixed (run)** | Ledgers zeroed: 1 test fails. Plays swapped: 2 fail. |
| 5 | **Fixed (run)** | Repeats counted as seeds: 2 fail. |
| 6 | **Fixed** | — |

From `2026-12-14_c16-qa_bake-off_recheck.md`:

| # | State | Evidence |
|---|---|---|
| A | **Fixed (read)** | `agent_eval.py:417` |
| B | **Fixed** | `bake_off.py:136` |
| C | **Fixed** | — |
| 2 | **Fixed** | — |
| 6 | **Fixed** | — |
| 5 (stamp) | **Still open, and worse than written** | See finding 2. |

From my page review (`qa_tomas.md`, v41), the items that bear on this branch:
- Typed %: **partly**. §8:163 explains it, but `comparison.md` does not.
- The timeline's end against the scored worth: **still open**, now in the branch's own code and test (finding 4).
- The rest concern the page and its builders, which are not on this branch.

## Findings
1. **AMBER (run). The merge changes the rules' city on seed 1700, and the tool spends money before it notices that the code differs.**
   - With the merged code, the rules' play of seed 1700 at 30 turns gives:
     - Casa Aguirre: worth 3,937.1 against 3,855.8 in the sheets, cash 3,752.1 against 3,524.8, Honra 30 against 29.
     - Compañía de Algodón: worth 4,412.9 against 4,427.8.
   - Seeds 7, 42 and 1701 to 1703 are unchanged at 30 turns.
   - The export of 20b5bc8 reproduces every committed `worth_rules` exactly, and so do all eight sheets of the two folders, grok's included: the second laptop played the same game.
   - So no future sitting can be paired with these sheets. Seed 1700's "vs rules" would move with identical play.
   - `bake_off.py:231-255`: before a run into an existing folder, the check compares seeds, repeats, turns and cast, but not the code. Running a scripted contestant into a copy of `bakeoff_20261214` on the merged code went ahead. Only afterwards did the comparison print "Code versions ec5fa82e16, f7b20753cc — the sheets come from different code", and it still paired the new row with the leader at a 6-comparison level.
   - With a billed contestant, the money is spent first.
   - §8 point 4 says only "the comparison flags a mix". Nothing says the committed folders are closed after the merge.
   - Direction: put `code_version` in `plan.json` and refuse a differing run before the check. Say in §8 that a new sitting re-runs every contestant it compares.
2. **AMBER (run). The stamp `ec5fa82e16` is not the stamp of any commit, so "same code" cannot be re-established.**
   - `agent_eval.py:35-43` hashes the bytes on disk. For 20b5bc8, and every commit back to 1097fec:
     - a checkout on this laptop (system-wide `core.autocrlf=true`) stamps `76e105af7c`;
     - an LF checkout (Linux, CI) stamps `c21617dfe2`.
   - `ec5fa82e16` is the stamp only when eight of the files are CRLF and `c1600/sim/config.py` is LF: one folder's mix. I found it by searching all 512 mixes; it was the only match.
   - Hence:
     - The `code_version_note` in `bakeoff_20261214/local-llama-8b.json` (line 1807) says "the committed code hashes to ec5fa82e16". That is false.
     - 20b5bc8's message says it was "played from a clean worktree of 4d61a78" with stamp ec5fa82e16. A clean worktree here would stamp 76e105af7c, so the two cannot both be right (CANNOT TELL which). 4d61a78 is also not on the branch: e4a4b40 is its rebase.
     - An honest re-run of the same commit would be bannered "different code".
   - The merged tree stamps `f7b20753cc` (CRLF) or `72ad84ecfa` (LF). Here the change is real (finding 1), and the stamp catches it only because `config.py` and `agent_actions.py` changed too. Main also changed `engine.py`, `cabildo.py`, `rescate.py`, `town.py` and `resources.py`, none of them stamped.
   - Direction: when the stamp is changed after the bake-off, hash the git blobs (or normalise line endings) over the engine and systems as well. Correct the note. Say in the Haiku folder how its stamp was obtained.
3. **AMBER (read, figures recomputed). `TOKEN_ECONOMY.md` §8 is stale after b6a9855 and 20b5bc8.**
   - :116 still says "xAI's full run to come", and :112 (§6, 1b) "not yet run".
   - The full-run table (:151-160) has no grok rows.
   - :176 gives the gaps "corrected for three comparisons": −46.0 [−120.8, +28.9], −4.8 [−40.8, +31.2], −39.9 [−240.5, +160.7], with 5, 33 and 17 seeds needed. The committed comparison now has five comparisons at 99%: [−143.1, +51.2], [−51.5, +41.9] and [−300.2, +220.4], with 5, 37 and 19 seeds needed.
   - :174 says balance is "the lowest of the four places", against A28.
   - :176 says "the unit is the run", against ed40769's seed.
   - The Haiku sitting on seeds 1701 to 1703 is not mentioned.
   - :178 says "nobody in the city has scored on Sombra in any play so far". Grok's cast houses ordered SPY 14 times (reasoning, seed 42, Aguirre) and GIFT 16 times (seed 1700). Their sheets carry no ledgers, so whether those orders scored is CANNOT TELL; put the sentence in the past tense.
   - Also small: 1701 and 1702 are called "new seeds", but the economy was measured on 1700 to 1702 (`ECON_REVIEW_FINDINGS_2026-12-01.md`). They are new to the prompts, not to the city.
   - Direction: update §8 with the grok rows, the 99% table and the Haiku sitting.
4. **AMBER, small (run). The timeline's last row is not always "the worth as scored".**
   - `agent_trial.py:90` says so, and `tests/test_bake_off_stats.py:108` asserts it. But a decision taken after the last turn's row still moves money before the score.
   - Probe, seed 1700 with a 30-peso GIFT at each decision:
     - At 7 turns, the row reads 1,153.3 worth and 922.1 cash; the score reads 1,123.3 and 892.1.
     - At 6 turns the last decision was turn 4, so the two agree.
   - The test passes because the scripted player spends nothing on the last turn. In the committed Haiku sitting, all 12 house-runs agree exactly.
   - The same decision is also scored with no turn after it, which costs a model that gifts or hires at the end. That pattern is older than the branch.
   - Direction: add a row after the last decision, or say the last row comes before it. Test a last-turn spend.
5. **AMBER, small (run). No test notices if the Bonferroni level is dropped.** With `paired` held to 95% while the text still says "99%", all 37 tests pass. `tests/test_bake_off_stats.py:132` checks only the wording. Direction: assert one interval's width at the stated level.
6. **Small (run). False wording in the report.** `bake_off.py:346` says the sheets without ledgers are "from before 2026-12-14". Every sheet in `bakeoff_20261214` was written on 2026-12-14, from 10:25 to 16:26. Direction: "made before the ledgers were recorded (c522427)". Also "With 1 comparisons" (`bake_off.py:363`).
7. **Small (read). Line endings in the repository.**
   - The second laptop commits CRLF into the index: 10 files under `scriptoutputs/` show `i/crlf`. This laptop commits LF, and there is no `.gitattributes`.
   - b6a9855 therefore rewrote every line of `comparison.md` (136) and `plan.json` (196).
   - Direction: a `.gitattributes`, or `autocrlf` on the second laptop.

## Acknowledged
- K4 (cast and order table are module state): `agent_trial.run` reloads `agent_actions` per run. Seed 42 alone equals seed 42 played after 1700.

## Checked and sound
- **The merge.**
  - `git diff 20b5bc8 735818d` is exactly main's 36 files (+2,389/−119, the same stat as 96b5f71..40bea5f).
  - `git diff 40bea5f 735818d` holds only the branch's files.
  - In `DECISIONS.md`, main's A27 is kept byte for byte, A28 is appended, and the status line comes from the branch.
  - The tool works on the merged code: the scripted contestant played 3 × 30 turns with ledgers and timelines.
  - `report` rebuilds all three committed comparisons identically except the "written" time.
- **The grok sheets.**
  - Intervals and gaps recompute: grok-4.20 +26.6 [−7.3, +60.5], and against Haiku + thinking −16.8 [−72.4, +38.7]; reasoning +23.7 [−20.9, +68.4] and −19.7 [−138.6, +99.2].
  - Seeds needed is 8 and 17. Simulated power is 0.87 and 0.82 at those counts, and 0.76 and 0.79 one below.
  - Bonferroni: 6 contestants, 5 comparisons, 99%, which is right for one leader.
  - Reasoning is counted once. Visible output is 434 tokens a call with reasoning and 393 without; 1,523,811 reasoning tokens, or 6,457 a call.
  - Cached input is billed at the cached price and taken out of fresh input.
  - Per-run costs were at most 0.892 against a 1.39 ceiling, and 2.208 against 3.0. There were no budget stops, no errors and no cut-offs.
  - The reasoning model's longest call was 124 s, against a 300 s timeout.
  - Unexplained money was 0.0 in every run.
  - All 57 repairs were taken. They are gate refusals and warnings, 29, 16 and 12 by seed, and they cost 0.30 USD of the 2.06. Nothing suspicious, though orders passed was 94.7%, against 100% for Claude.
- **The Haiku sitting.**
  - Reference named in the plan (15:48) before the sheets (15:54 and 16:19).
  - +50.5 [−47.2, +148.2] at 95%; 0.41 USD.
  - The rules' side reproduces on seeds 1701 to 1703, and the timelines have 30 rows a house.
- **Hygiene.** No home path, Windows user name, e-mail address, key or token in the lines added or in the commit messages. Authors are the GitHub noreply address and `daniel@local`.

## Not checked
- **xAI prices.** Both grok ids are priced 1.25/0.20/2.50 in the contestants file, the plan and §5 ("looked up 2026-12-02, check before relying"). CANNOT TELL whether that is the current list price: no host other than GitHub is allowed.
- **How the second laptop got the same byte mix** (finding 2): CANNOT TELL.
- **The one skipped test.** It was skipped in both orders; I did not read its reason.

## Asks
- `TOKEN_ECONOMY.md:149` named the kind of laptop in a public repository. (Builder, before the pull request: now "this laptop".)
- After the merge, are `bakeoff_20261214` and `bakeoff_haiku_20261214` closed? Or should seed 1700 be re-run for every contestant on the new code?

## Next
- Next: Bruno - `worth_rules` of seed 1700 in the committed sheets (3,855.8 and 4,427.8) against the merged code's rules play (3,937.1 and 4,412.9).
- Next: Danilo - "the committed code hashes to ec5fa82e16" (the llama sheet's note) against what `code_version()` gives on a checkout.

## State I left
- Scratch: `_crew_scratch/tomas/` held three exports (20b5bc8, c556cb2, 735818d), probes, the defect plugin, a folder copy and the pytest temp folders. I deleted it at the end. `_crew_scratch/` itself stays, empty.
- My runs' `logs/` went into the exports.
- Seen and left: `logs/` in the worktree (`_test_decisions.jsonl`, `_test_runs`) and `__pycache__`, from the caller's own test run.
- I committed nothing. This note is the only file I wrote in the worktree.

## About my brief
- The caller named the interpreter and the folder, and both override the brief. Scratch went under the guide's `_crew_scratch/`.
- The "earlier note" the caller named is my page review, kept outside the repository. Its items mostly concern the page, so I re-checked the two in-repository notes as well.
