# c16-qa — pull request #75 (`bake-off`) since df5bbab: the plain persona, the merge of main, the dashboard tools — 2026-12-18
**Status:** AMBER. With `CEREBRO_PERSONA` unset, play is unchanged from main in every case I tried, the merge lost nothing, and the new tests catch every defect I put back. Two statements in `docs/agents/LOCAL_MODELS.md` are wrong, and three of the four new tools cannot run from the repository.
**Level:** 2 (asked: 2; the only file under `c1600/` changed since df5bbab is `c1600/brain/cerebro_cartagena.py`). **Round:** 1 on this topic (but see finding 5). **Took:** about 15 min (12:43 to 12:58).
**Looked at:** commit fce3bc0 on `bake-off`. Working tree clean apart from `.vscode/`, which is not mine.

## Bottom line
Nothing has to be fixed before the merge. The persona switch is off by default. On two scenarios, prompts, orders, memory, the table and the world hash the same as on main. The golden run is unchanged. GitHub's check on fce3bc0 is green (lint, ontology, tests). The findings are about documents and tools and can follow in a later change. One question for Daniel: whether 31 MB of bake-off records should go into main's history now that ruling C16 sends them to a sibling repository (Asks).

## What I ran
All runs used the interpreter the caller named, with `PYTHONUTF8=1` and the provider keys set to empty strings, so `.env` could not supply them. Decisions and the journal were sent to `nul`. No model was called. Old code was main at 062ca5d, exported with `git archive` into my scratch subfolder.
- **Q1, unset against main.** A scripted play went through a capturing provider (`agent_eval.scripted`), cast Casa Aguirre, Compañía de Algodón and El Gobernador. Two cases: seed 2003 on `cartagena_1600` for 30 turns (58 prompts) and seed 2004 on `default` for 20 turns (42 prompts). HEAD and main gave equal hashes of every prompt, of the orders, of memory, of the world summary, and of the table's shared fields (rank, gold, worth, workers, bankrupt). HEAD's table also has the ledger fields added before df5bbab.
- **Values of `CEREBRO_PERSONA`** (seed 2003, `cartagena_1600`). With `plain`, ` PLAIN ` and `Plain`, every prompt is the same as with the setting unset once the `Who:` and `Character:` lines are taken out. No archetype name and no archetype line appears anywhere in a prompt. The Governor keeps his own line. Orders, memory and the table are unchanged, because the scripted player does not read the persona. With `neutral`, `1` and an empty value, the prompts are byte-identical to the unset run. The run with `plain` under `PYTHONHASHSEED=123` gave the same hashes. The `default` roster with `plain` gave the same result.
- **Golden run.** `tools/golden.py` said "golden run unchanged", both unset and with `CEREBRO_PERSONA=plain` in the shell.
- **Tests of the tests.** A `-p` plugin put back 7 defects, one at a time, against `tests/test_plain_persona.py`. Baseline: 4 passed. The defects were: the switch on by default; the persona text ignoring `plain`; the label ignoring `plain`; an heir told his temper's own line (the code before 53d35fd); the Governor made plain too; `plain` dropping the head's traits; the reflection told the archetype's line. Each one failed 1 to 3 tests.
- **The conftest guard.** With `CEREBRO_PERSONA=plain` in the shell, `test_plain_persona`, `test_laurels_and_wants`, `test_agent_behaviour` (26 passed) and `test_sim.py::test_a_new_head_brings_his_own_temper_and_inherits_the_lessons` all passed. The last one fails with `--noconftest`, so the guard is what protects it.
- **Order.** 10 brain and bake-off test files: 122 passed in 41 s in the given order, and 122 passed in 42 s in reverse order.
- **Q2, the merge.** `git merge-tree --write-tree fce3bc0^1 fce3bc0^2` (a trial merge; it wrote loose objects and moved no branch). `cerebro_cartagena.py`, `studio/ontology.json`, `tools/README.md` and `docs/README.md` in fce3bc0 are blob-identical to git's own auto-merge. `docs/project/DECISIONS.md` differs from it only in the resolved conflict: main's status line, with both A28 and A29 kept.
- **Main moved during the review.** At 17:43 UTC, PR #106 (`3abab1a`, documents only) was merged, so the branch is now 2 behind. A trial merge of HEAD with 3abab1a was clean. GitHub's check on fce3bc0 (run 50352404663: lint, ontology, tests, all green) started 37 s before #106 landed, so it tested the merge with 062ca5d.
- **Q4, hygiene.** I grepped all 488 files the PR adds or changes against main. The patterns were: home paths (`X:\Users\...`, `/home/`, `/c/users/`), the Windows user name, the host name, the tenant prefix, key prefixes (Anthropic, xAI, Google, Bearer), e-mail addresses, private IP ranges and VPN or security product names. There were no real hits. The only matches were "Francisco" (for "cisco"), the labels `laptop-a`/`laptop-b`, a placeholder `C:\Users\Some` in `tests/test_run_log.py:96`, and `fcc-runtime\...` paths relative to the repository's parent in `docs/agents/LOCAL_MODELS.md`. Commit authors are the GitHub noreply address and, on 4 commits, `daniel@local`, which is not a real address.
- **Tools.** `tools/base_s15_1216.py` into scratch: all 7 tables matched their sha256 (CRLF). Each of the other three stopped with FileNotFoundError (finding 3).
- **Document figures.** I re-counted the `docs/agents/LOCAL_MODELS.md` §4 figures from the committed `comparison.md` files and `calls.jsonl` files (findings 1 and 2).

## Findings
1. **(run) `docs/agents/LOCAL_MODELS.md:62`: the row "Calls answered without a repair" holds the sheets' "Typed %" column, not the share without a repair.**
   - First run: the doc says 87.4%. The sheet has 214 calls and 24 repairs, so 88.8% of calls had no repair.
   - Thinking run: the doc says "100% (3 repairs)". The sheet has 30 calls and 3 repairs, so 90%. The cell contradicts itself.
   - The fast run's 88.3% matches only by coincidence (231 calls, 27 repairs).
   - To check: compare the "Calls / Typed % / Repairs" rows in `scriptoutputs/bakeoff_qwen4_full_20261214/comparison.md` and `.../bakeoff_qwen4_thinking_rec_20261214/comparison.md` with the doc.
   - Direction: relabel the row "Answers typed" or recompute it.
2. **(run, low) `docs/agents/LOCAL_MODELS.md:67` says "Prompts are about 5,600 tokens".** The sheets give 6,576 and 6,528 tokens per call for the two no-thinking runs this paragraph compares, and 5,642 for the thinking run. Direction: give the figure of the runs compared.
3. **(run) Three of the four new tools cannot run from the repository.**
   - `tools/build_grok_s15_1216.py:32-34` and `tools/build_grok_reasoning_1216.py:22-23` read `scriptoutputs/bakeoff_20261215_xai_*`, the second laptop's runs.
   - `build_grok_reasoning_1216.py:47` and `merge_s15_1216.py:15` read the dashboard's own tables in `scriptoutputs/bakeoff_page_1216/`.
   - None of these folders is in any branch: `git log --all -- 'scriptoutputs/bakeoff_20261215_xai*'` is empty. Each script stops with FileNotFoundError.
   - The grok rows of the dashboard therefore cannot be rebuilt or checked from the repository. `tools/README.md:15-16` describes the tools without saying that their inputs are elsewhere.
   - Direction: say in the README row and in each header where the inputs live, or move the tools with the records (C16, phase 4b).
4. **(read, low) `tools/bake_off_contestants.json:26` still tells the operator to use `--fit`.** `docs/agents/LOCAL_MODELS.md:49` says that is out of date and that `--fit off` is required. A stale instruction ships in the file the bake-off reads. Direction: correct the note.
5. **(read, low) A cited review note is missing.** The note "QA 2026-12-16, plain-persona" is cited by commit 52a59e4, by `tests/conftest.py:31-32` and by `tests/test_plain_persona.py:60`, but it is in no branch. `tools/review_rounds.py` cannot count it, so this note may really be round 2 on the plain persona. Direction: commit that note, or cite it as a session.
6. **(run, low) Any value of `CEREBRO_PERSONA` other than "plain" is silently off** (`c1600/brain/cerebro_cartagena.py:211`). `neutral`, `1` and `true` all gave the full archetype lines. A contestant with a misspelled value would run the usual persona without a word. `plan.json` records the env, so this can be found afterwards. Direction: warn on an unknown value.
7. **(read, low) No document names `CEREBRO_PERSONA` or the plain run's result.** `git grep` in `docs/`, `CLAUDE.md` and `crew/` finds nothing. The setting is described only in the module docstring (line 35) and in `scriptoutputs/bakeoff_20261216_long100_plain/`. Direction: a line in `docs/archive/BAKEOFF_PLAN_2026-12-15.md` or `docs/agents/TOKEN_ECONOMY.md` §8, where the bake-off is described.

## Acknowledged
- K4: the cast and the order table belong to the process. My comparisons ran one world per process, through `agent_trial`'s reload.

## Checked and sound
- `persona_for` and `who_label` (lines 214-223) are used at the three places that build a house's `Who:` (589, 1021, 2503). The Governor's own lines (625, 2567) and the tempers restored from a save (2466) are untouched. The heir's traits are appended after `_succession` (2394-2397), so under `plain` an heir keeps his own character.
- The setting is read from the environment at each call and keeps no state. `bake_off.env_for` strips the shell's `CEREBRO_*` and sets the contestant's own, and `plan.json` records `"CEREBRO_PERSONA": "plain"` for the plain contestant.
- The conftest guard covers in-process tests, which is every test that compares prompts. A subprocess test re-reads `.env` at import. Today's `.env` holds no `CEREBRO_PERSONA` (I checked key names only), so this is CANNOT TELL for a future `.env`, and the subprocess tests play the scripted player anyway.
- House invariants on the changed lines: no money path and no random draw are touched, and no constant was added. `engine.run_turn`, `play_server.py` and `export_html` are not grown. The briefing can only get shorter under `plain`, since the default line is shorter than every archetype line.

## Not checked
- `ruff`: it is not installed on this interpreter. I read the lint result from GitHub's check instead (green).
- The whole suite in one process: at level 2 I read the gate from GitHub's check instead.
- What a real model does with `plain`: that would cost money. The scripted player ignores the persona, so the runs above show only that the prompts change and nothing else does.
- The hardware figures in `docs/agents/LOCAL_MODELS.md` §2, the read and write speeds of the first run (336 and 28.9 tok/s, from server logs outside the repository), and the web sources in §5.

## Asks
- **Records in main.** Merging #75 puts about 31 MB of bake-off records into main's history, including 4 files over 1 MB (the largest is `bakeoff_qwen4_full_fast_20261214/calls.jsonl`, 6.5 MB). Ruling C16, phase 4b, sends these folders to the sibling records repository and adds a guard test for any tracked file over 1 MB. Phase 4b would take them out of the tree later, but not out of the history. Should #75 merge with the records as they are, or have the `scriptoutputs/bakeoff_*` folders moved to the records repository first?

## Next
- Next: Bruno - the dashboard's grok rows (`s15_*` and `sitting_1215`) against the second laptop's `calls.jsonl` and sheets, once those records are somewhere the repository can reach.
- Next: Danilo - the "Typed %" column of the bake-off sheets against the doc's "answered without a repair": two names for two different counts.

## State I left
- My scratch subfolder `_crew_scratch/tomas/` (the export of main, the probe scripts and outputs, the rebuilt tables) is deleted. `_crew_scratch/` stays.
- One run of mine wrote to the owner's logs: the `--noconftest` check of the `test_sim` succession test appended to `logs/decisions.jsonl` and `logs/cerebro_journal.txt` at 12:48:30.
- Not mine, left alone: `.vscode/` (untracked) and an empty folder `scriptoutputs/bakeoff_20261216_long100_plai/` (dated 2026-12-16 20:13, probably a misspelled run name).
- No tracked file changed. `git merge-tree --write-tree` added loose objects and moved no branch.

## About my brief
- Ruling C18 (main, 2026-12-18) says a level 1 or 2 change needs GitHub's green check and no QA note. It is not yet written into the guide or my brief, so I reviewed as asked.
- The scratch folder is right for this machine. The harness's own scratchpad sits in a temp folder, which the machine forbids, and the brief gives no hint of that conflict.
