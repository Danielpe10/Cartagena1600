# c16-qa — re-check of `bake-off` before the pull request (8512ea2) — 2026-12-14
**Status:** AMBER — the local switch changes nothing when it is unset, the merge is the exact union, the Qwen sheets' rules play reproduces on every seed and house, and the gate passes; but the Qwen full run's balance column is scored by the rule A28 replaced, and `TOKEN_ECONOMY.md` §8 still says the Qwen work is uncommitted.
**Looked at:** `bake-off` at 8512ea2 (merge of 97da1be with 70e312a), detached worktree `<Projects>\c16-qa-recheck`, clean. New since my last note: fb84153 (fixes after it), 97da1be (local Qwen work), 8512ea2 (merge). `origin/bake-off` is 70e312a: 97da1be and 8512ea2 are not pushed.

## Bottom line
The branch can go to a pull request. Before it does, fix two things in documents. They need no code:
- Correct `TOKEN_ECONOMY.md:170`: the Qwen work is now committed, so the "schema refused" fix no longer waits for it (finding 2).
- Mark the Qwen full run's balance as scored with Sombra in it, or drop that column. Its "−34.1 [−52.5, −15.7]" is a "stands" that A28 scoring turns into "within noise" (finding 1).

The `call_local` change is safe for every caller that sets neither variable. Its test fails when the switch is sent always or never.

## What I ran
I used the interpreter the caller named, with `PYTHONUTF8=1`. Decisions went to `nul` and the journal to scratch. No provider was called, and the worktree has no `.env`. All runs used scenario `cartagena_1600`. I worked on `git archive` exports of 8512ea2, 97da1be and fb84153 in `_crew_scratch/tomas/`.
- **Gate on 8512ea2:**
  - `build_ontology.py --check`: up to date.
  - `golden.py`: unchanged.
  - `ruff check .`: clean.
  - Full suite: **661 passed, 1 skipped** (232 s). The skip is `test_run_record.py:192`, which needs a git checkout, so this matches the caller's 662.
  - The same suite with the test files in reverse order: **661 passed, 1 skipped** (212 s).
- **Request bodies:** a stand-in server captured `call_local`'s request on fb84153 and on 8512ea2. I tried ten settings of the two variables, each with and without a schema, and compared the bytes.
- **Defects put back in memory:** a `-p` plugin rebuilt `call_local` from its source with one defect each time, and I ran `tests/test_local_provider.py` against each. The five defects:
  - always send the switch;
  - never send it;
  - send `enable_thinking: false` by default;
  - drop the effort;
  - send the switch only on the call without a schema.
- **Rules-only plays** on the 97da1be export and on the 8512ea2 export: seed 1700 at 4 turns, and seeds 1700, 7 and 42 at 30 turns, watching the cast. The two exports ran under different `PYTHONHASHSEED` values (0 and 999). I compared worth, cash, Mando, Honra, Sombra and deeds with every rules figure in the four Qwen folders (68 values), and with `bakeoff_20261214`.
- **Code stamps:** sha1 over the nine `VERSIONED` files, for every LF/CRLF mix (512), with three versions of the brain:
  - 97da1be's;
  - fb84153's, which has no switch;
  - two plausible drafts of the switch.
- **Sheet checks:**
  - I recomputed the Qwen sheets' totals: typed answers, cached share, tokens a call.
  - I recomputed balance from the stored places under A28.
  - I paired Qwen4's run against all six contestants of `bakeoff_20261214` with `bake_off_stats`, at 95% and at 99.17%.
- **`bake_off.py report`** on copies of the four Qwen folders, run with the merged code, then diffed against the committed `comparison.md`.
- **Merge:**
  - `git merge-tree --write-tree 97da1be 70e312a`. This is a trial merge: it writes loose objects and moves no branch.
  - The patch on each side, compared.
- **Hygiene:** a scan of the 16,254 lines 97da1be adds, and the authors and messages of 97da1be and 8512ea2.

## Earlier findings (`2026-12-14_c16-qa_bake-off-pr.md`, on 735818d)
| # | State | Evidence |
|---|---|---|
| 1 (merge moves seed 1700; `run` spends before it notices) | **Still open, left on purpose. §8 states it truly** | §8 (after "After main is merged") gives 3,937.1 against 3,855.8 and says the folders are closed and that `run` does not yet refuse. I re-ran it on 8512ea2 and got the same figures. It now applies to the Qwen folders as well. |
| 2 (stamp not reproducible) | **Still open, left on purpose. §8 states it truly; one sentence still disagrees** | §8 gives ec5fa82e16 as the mix of eight CRLF files and `config.py` LF, and 76e105af7c / c21617dfe2 for a clean checkout. My search confirms all three. But `bakeoff_20261214/local-llama-8b.json:1807` still says "the committed code hashes to ec5fa82e16", and `TOKEN_ECONOMY.md:167` calls that note "the proof". See finding 3. |
| 3 (§8 stale) | **Fixed** (except finding 2 below, new since) | The grok rows, the 99% gaps (−46.0, −4.8, −39.9, −16.8, −19.7; 5, 37, 19, 8, 17 seeds), balance per A28, the seed as the unit, the Haiku sitting and the past-tense Sombra sentence are all in. |
| 4 (timeline's last row is not always the scored worth) | **Still open; not in §8** | `agent_trial.py:90` and `tests/test_bake_off_stats.py:108` are unchanged. Only my note records it. |
| 5 (no test notices if the Bonferroni level is dropped) | **Still open; not in §8** | The test is unchanged. |
| 6 (report wording) | **Fixed, with one leftover** | "sheets written before the bake-off recorded them" and "1 comparison" are in. With a single contestant the report still prints "With 0 comparisons each interval is 95% (Bonferroni)" over an empty table (`bake_off.py:363`; committed in `bakeoff_qwen4_full_20261214/comparison.md:37`). |
| 7 (line endings) | **Still open** | There is still no `.gitattributes`, and 21 files are `i/crlf` in the index. The Qwen files are all LF. The fb84153 message ties this to the stamp's fix; §8 mentions only the stamp side of it. |

## Findings
1. **AMBER (run). The Qwen full run's balance is scored by the rule A28 replaced. After a rebuild, the comparison would label it A28.**
   - The run started at 14:05 (`plan.json`). 6baaad6, which made balance the lowest of Caudal, Mando and Honra, came at 14:19. The run's process scored with the older `agent_eval` (Sombra counted). `agent_eval.py` is not stamped, so the stamp b6bdd9e890 cannot show this.
   - In 4 of the 6 house-runs the stored balance is not A28's. Example, seed 1700, Casa Aguirre, the rules' play: the places are Caudal 91.1, Mando 93.3, Honra 90.0 and Sombra 50.0. The stored balance is 50.0; A28 gives 90.0.
   - Effect on the committed `scriptoutputs/bakeoff_qwen4_full_20261214/comparison.md:33`:
     - It reads balance vs rules **−34.1 [−52.5, −15.7]**, an interval clear of 0.
     - Recomputed under A28 from the stored places it is **−44.5 [−90.4, +1.5]**, which holds 0.
   - The committed text (:29) says "lowest place … across the four ledgers", which is true of its figures but against A28.
   - `bake_off.py report` with the merged code keeps the figures, because they are read from the sheet (`agent_eval.py:167-169`). It rewrites the text to "on Caudal, Mando and Honra; Sombra … not counted in it" (`bake_off.py:332`), which is then false for this folder.
   - The two Qwen4 smoke sheets and the Haiku sitting agree with A28.
   - Reproduce: for each run's agent in `local-qwen4-35b.json`, compare `standing.balance` with `min(standing[k] for k in ("caudal","mando","honra"))`, and do the same for `standing_rules`.
   - Direction: recompute balance from the stored places when summarising, or mark the column in this folder. Add a test that feeds an old sheet.
2. **AMBER (read). `TOKEN_ECONOMY.md:170` is false now.** It says the "schema refused" fix "belongs in `cerebro_cartagena.py`, which holds another session's uncommitted work (the Qwen contestant); it waits until that work is committed". 97da1be committed that work, so the fix waits on nothing. The same section is also incomplete:
   - the contestant list (:120) names the optional local 3B, Opus at medium and Fable, but not the four Qwen contestants now in `tools/bake_off_contestants.json`;
   - neither the §8 heading (:116) nor the text mentions the four Qwen folders.

   Direction: correct :170, and add a Qwen paragraph with the caveats below.
3. **AMBER, small (read). The llama sheet's note is still false and §8 still cites it as proof.** `bakeoff_20261214/local-llama-8b.json:1807` says "the committed code hashes to ec5fa82e16", and `TOKEN_ECONOMY.md:167` says the sheet "carries a `code_version_note` with the proof". §8's later paragraph says a clean checkout stamps 76e105af7c, so the section contradicts itself. This finding is now confirmed in part: the 97da1be brain with the same byte mix (`config.py` LF, the other eight CRLF) stamps exactly b6bdd9e890. So the "own stamp" of the Qwen full run and smoke is 97da1be's stamped code as that one working copy held it, and ec5fa82e16 is the same copy without the switch. Direction: reword :167 and the sheet's note ("the same working copy, before the edit, stamps ec5fa82e16").
4. **Small (run). A misspelt switch is dropped silently.** At `cerebro_cartagena.py:1647-1650`, `CEREBRO_LOCAL_THINKING=true`, `1` or `no` sends nothing, so the server's default applies and nothing says so. `off` with an effort is sent as `{"enable_thinking": false, "reasoning_effort": "low"}`. The comment at :1645 says Qwen4 refuses that, and an HTTP 400 is then filed as "schema refused" (the open item of §8:170). Direction: refuse any value other than on/off, or print it on the sheet.
5. **Small (run). The new test does not cover the call that carries a schema, which is the one the bake-off makes.** A defect that adds the switch only to the request without a schema passes all 4 tests in `tests/test_local_provider.py` (the new test at :72 calls `call_local("decide", "")`). Today the body is shared, so the code is right. Direction: assert the switch once with a schema.
6. **Small (read). The second Qwen 3.5 thinking sitting cannot be repeated from the repository.**
   - `bakeoff_smoke_qwen_20261214` has all 12 calls cut off at 8,000 tokens: typed 0%, HOLD only.
   - `bakeoff_smoke_qwen_budget_20261214` answers every call. Its `plan.json` has the same env as the first sitting. What changed was the server (a reasoning budget, judging by the folder's name), and that is written nowhere.
   - The contestant's note in `tools/bake_off_contestants.json` (local-qwen35-9b-thinking) does not name a server cap. Qwen4 thinking's note does.
   - Both Qwen 3.5 folders also carry stamp ca5b2bf5b3, which is no commit and none of the drafts I tried, so CANNOT TELL what code they ran (the llama note gives the time, 11:38).

   Direction: put the server setting in the contestant's note.

## Acknowledged
- K4 (cast and order table are module state): `agent_trial.run` reloads `agent_actions` for each run. All my rules plays ran in one process per export, and the results matched the sheets.

## Checked and sound
- **(1) `call_local`, the default path.** With neither variable set, or with either one empty or blank, the request body is byte for byte fb84153's, with and without a schema. That covers the live game, the local 8B and the 3B. The non-local providers do not read the variables. `bake_off.env_for` strips every `CEREBRO_*` from the caller, so one contestant's switch cannot reach another.
  - The test fails when the switch is sent always, never, by default as off, or without the effort (1 failure each). It passes with all four other tests otherwise.
- **(2) The Qwen sheets.**
  - **Rules figures.** All 68 rules figures (worth, cash, Mando, Honra, Sombra and deeds, on every seed and house of all four folders) are reproduced exactly by the rules play of 97da1be. Worth and cash equal `bakeoff_20261214`'s on every seed and house (1700, 7, 42), and the smokes equal `bakeoff_smoke_20261214`'s. `bakeoff_20261214` has no ledgers to compare. So the commit message's claim holds.
  - **On the merge** seed 1700 moves as finding 1 of my last note says, so the Qwen folders are closed too.
  - **Stamp b6bdd9e890.** It is reproduced from 97da1be's nine stamped files with `config.py` LF and the rest CRLF. A clean checkout of 97da1be stamps f2b878b58f (CRLF) or 067ce75b76 (LF).
  - **Totals.** Calls 214, of which 187 typed (163 decisions plus 24 repairs; the 27 reflections are text), so 87.4%, as §8:166 explains. Cached share 12.4%. 6,528 tokens in and 393 out a call. No cut-offs, refusals, errors or budget stops, and cost 0. The longest call took 55 s against a 600 s timeout.
  - **Money.** Unexplained money was 0.0 in every run.
  - **Qwen4 smoke.** Thinking at low effort under the server cap: 3,140 tokens out a call, nothing cut off.
  - **"+24.7%".** The interval is [−18.5, +67.9]. Note that this does not show Qwen4 above the rules either.
  - **"Within noise of Haiku 5.5 with thinking".** True: −18.7 [−50.6, +13.2] at 95%, −18.7 [−99.3, +61.9] at the six-contestant Bonferroni level. Qwen4 trails on all three seeds (by 30.5, 20.6 and 5.1 points). Against grok-4.20 the gap is −1.9 [−11.2, +7.5]. These pairings cross folders and stamps: no committed comparison shows them.
- **(3) The merge.** `git merge-tree --write-tree 97da1be 70e312a` gives tree 31d8aa88, which is 8512ea2's tree. Each side differs from its source patch only in hunk offsets and index lines:
  - `git diff 70e312a 8512ea2` against 97da1be's patch;
  - `git diff 97da1be 8512ea2` against `git diff fb84153 70e312a`, which is main's 36 files (+2,389/−119).
- **(4) Hygiene.** In the lines 97da1be adds and the two commits' messages there is no home path, user name, e-mail address, key, token, host name or hardware model. The only notes are "on the laptop's GPU" and "system RAM". Author: the GitHub noreply address. `_console.txt` names a relative folder only. `_console_err.txt` is empty: clutter, nothing else.
- **fb84153.** `bake_off.py` changed in wording only. The three rebuilt comparisons are consistent with it.

## Not checked
- Whether the llama.cpp build the notes name accepts `chat_template_kwargs` and `reasoning_effort` as described: no model server was run.
- Whether llama.cpp reports reasoning tokens apart. The sheets say "reasoning, where reported, 0", so a thinking contestant's "out" includes its thinking. That is free here and labelled.
- The code behind ca5b2bf5b3: CANNOT TELL (finding 6).

## Asks
- Should the Qwen full run's balance be re-scored under A28 from the stored places, or should the column be marked as pre-A28? The places are in the sheet, so a re-score needs no new run.

## Next
- Next: Bruno - balance vs rules of `bakeoff_qwen4_full_20261214`: −34.1 [−52.5, −15.7] committed against −44.5 [−90.4, +1.5] under A28, from the same stored places.
- Next: Danilo - "balance" in `comparison.md` (four ledgers, :29) against `DECISIONS.md` A28 (three).

## State I left
- Scratch `_crew_scratch/tomas/` held three exports (8512ea2, 97da1be, fb84153), probe scripts, the defect plugin, folder copies for `report`, and the exports' own `logs/`. I deleted it at the end. `_crew_scratch/` itself stays.
- `git merge-tree` added loose objects to the repository and moved no branch.
- I committed nothing. This note is the only file I wrote in the worktree.

## About my brief
- The caller named the folder (`c16-qa-recheck`, not one of the brief's two names) and the interpreter. Both override the brief.
