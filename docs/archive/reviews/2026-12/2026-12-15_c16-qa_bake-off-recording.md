# c16-qa — the bake-off recording changes (uncommitted) — 2026-12-15
**Status:** AMBER — play is unchanged in every case I tried, but a rerun mixes two attempts into one record, the code stamp refuses less than the plan says, and the journals and the machine record are not kept out of git.
**Looked at:** `bake-off` at 41b9203 plus the uncommitted working tree (8 modified files, 3 new: `c1600/brain/run_log.py`, `tools/machine_sampler.py`, `tests/test_run_log.py`). HEAD exported with `git archive` into my scratch subfolder for the old-against-new runs.

## Bottom line
The recording does not change play. Request bodies match HEAD byte for byte with `CEREBRO_THINKING_DISPLAY` unset. Every prompt matches across HEAD, the new code, and the new code with a recorder. So do the tables, orders and memory, on two scenarios and five seeds. The gate passes. Fix three things before the sitting:
- A rerun after a failed run appends to the old record (finding 1).
- The stamp refusal sees 9 files and not the git commit (finding 2).
- Journals and `machine.jsonl` sit in a folder that git will commit (finding 3).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, provider keys blanked in the environment so `.env` could not supply them, `C1600_DECISIONS_FILE=nul`, and the brain's journal sent to my scratch folder. No model was called. Port 8090 was not touched.
- Gate: `tools/build_ontology.py --check` reported "ontology up to date". `tools/golden.py` reported "golden run unchanged". The full suite gave 670 passed in 4 min 26 s. The three changed test files alone gave 38 passed. The suite with test files in reverse order gave 670 passed in 3 min 55 s. `ruff check` on the changed files passed.
- Request bodies: the anthropic (haiku, sonnet), xai (named, default) and local providers, with and without a schema, under 7 settings of `CEREBRO_*` (70 requests). `_http_json` was replaced by a capture. HEAD output and new output were byte-identical. With `CEREBRO_THINKING_DISPLAY=summarized` added, the harness found the difference: 4 bodies, the adaptive ones only.
- Prompts: each prompt of a scripted play was hashed through a capturing provider. Seed 2003 on `cartagena_1600` (30 turns, 59 prompts) and seed 2004 on `default` (20 turns, 38 prompts), with the cast Casa Aguirre, Compañía de Algodón and El Gobernador. HEAD, new code, and new code with a recorder gave the same hash sequence.
- Play: seeds 1700, 2001 and 2002 on `cartagena_1600`, 30 turns, same cast, three seeds in one process. Table, orders, memory, world and timeline hashed equal on HEAD, on new code, and on new code with a recorder under `PYTHONHASHSEED=123`.
- Record contents: 63, 61 and 72 calls. `n` runs 1..72 in order, and the turn of each decide call equals its decision's turn. 9 repairs were recorded with `repaired: true`. Reflections fell at turns 10, 20 and 30, and 2 messages were recorded. Ledgers are present in `turns`.
- Call rows under faults: a stand-in provider failed every third call, and every third call set usage and then raised. Each row carried its own tokens, stop, thinking and timings. Failed rows carried none.
- `bake_off run` end to end: seeds 2001 and 2002, `--repeats 2`, 4 turns, into a folder under `scriptoutputs/`. A stand-in contestants file (`BAKE_OFF_CONTESTANTS`) held the scripted player and a "local" contestant served by a stub llama.cpp-like server on a private port. The stub answered with the scripted policy and reported slow writing. Both contestants got `seed<s>_r<n>/rules` and `/model` folders with the expected streams (no `messages.jsonl` in 4 turns). `machine.jsonl` and `slow_stretches.json` appeared, and the SLOW lines were printed.
- Stamp: the new `code_version` over HEAD's LF blobs (`git show`) equals the stamp over the CRLF checkout (35de271d15). A plan with another stamp was refused before any run. A plan without `code_version` resumed.
- Sampler: `--samples 6 --every 1` with one core loaded. A version with `nvidia-smi` replaced by a raising stub. A version with `WINDOWS=False`. A real run under WSL (Python 3.14). Finally a parent that starts it the way `bake_off` does was killed with `Stop-Process -Force`.
- Test of the tests: three defects put back by `-p` plugins, run against `tests/test_run_log.py` (results in finding 7).

## Findings
1. **(run) A rerun appends to the record of the failed attempt.** `tools/bake_off.py:246` always uses `<stem>_record`, and `c1600/brain/run_log.py:43-47` opens every stream in append mode.
   - Seen: after deleting a contestant's sheet (a failed run, as fairness rule 7 reruns it) and running again, `seed2001_r1/model/turns` held turns `[1,2,3,4,1,2,3,4]` and `calls.jsonl` held 16 rows with `n` restarting at 1. `record.json` said `"calls": 8`.
   - Local runs: `machine.jsonl` appends in the same way.
   - Effect: the analysis the record exists for (latency by turn, errors by turn) silently reads two attempts as one. The sheet is not affected.
   - Direction: before a contestant runs, move an existing `<stem>_record` aside (for example `_record_failed_<time>`), or have `RunLog` refuse a folder that already holds `record.json` or streams.
2. **(run) The refusal covers 9 files, not the commit.** `tools/bake_off.py:312` compares only `code_version`, and `VERSIONED` (`tools/agent_eval.py:31`) leaves out `c1600/sim/engine.py`, `glossary.py` (prompt text), `laurels.py`, `behaviour.py`, most systems, `tools/agent_eval.py` (scripted policy, worth), `tools/agent_trial.py` and the contestants file.
   - Seen: in an exported copy I appended a line to engine, glossary, laurels, agent_eval and the contestants file. The stamp stayed 35de271d15.
   - The commit is recorded (`git`) but never compared, and `write_report` flags only stamp differences. On resume, old contestant entries are replaced by the new ones without a word.
   - Two laptops tomorrow: one at another commit that differs outside those 9 files passes the refusal and the report.
   - Documents: plan §8 rule 1 ("One commit for every run on both laptops, shown by the stamp. The run refuses otherwise") and §4 "a folder refuses a run from other code" claim more than is built.
   - Direction: refuse, and flag in the report, on `git.commit` plus a non-empty `changed_files` among play files, or widen `VERSIONED` to `c1600/**/*.py`, `tools/agent_*.py` and the contestants file.
3. **(run) Journals and the machine record are not ignored by git.**
   - Seen: `git check-ignore --no-index` on `scriptoutputs/bakeoff_x/haiku_record/seed1/model/journal.jsonl.gz`, `.../turns.jsonl.gz` and `.../haiku_record/machine.jsonl` returned nothing. The pattern `!scriptoutputs/bakeoff_*/` re-includes them, and only `*.log` is excluded.
   - Decision 6 (plan line 232) says journals stay out of git.
   - `machine.jsonl` lists the busiest program names. On this laptop that included the VPN client, the allowlisting agent's tray, the editor and the agent CLI. A public repository should not inventory the security software of the machine.
   - Size: a 30-turn scripted play wrote 590 KB of journal and 248 KB of turns, compressed. Each line is its own gzip member, so compression is poor.
   - Direction: add ignore lines for `*_record/**/journal.jsonl.gz` and `*_record/machine.jsonl` (and decide on `turns`).
4. **(run) `C16_LOCAL_SERVER_NOTE` goes into `plan.json` verbatim** (`tools/bake_off.py`, `server_props`, the `note` field).
   - The plan (line 122) tells the operator to put the server's launch flags there. A llama.cpp launch line carries `-m <full path of the model>`, which is under the home folder.
   - Seen: I gave a note with a fake `C:\Users\<name>\models\...` path, and it reached `plan.json`. The `/props` part was clean: basename only, and a string param holding a path was dropped.
   - Direction: reduce path-like tokens in the note to their basenames, or keep the note out of the committed plan.
5. **(run) A resume overwrites the machine label and the server settings of sheets already in the folder.** `tools/bake_off.py:315-316` does `dict(old, **new)`, the opposite of its own comment ("what was noted for the sheets already here is kept").
   - Seen: a folder whose sheet came from `C16_MACHINE=qa-box2`, resumed with `laptop-b`, printed "sheet already here, not run again", and the plan then said `laptop-b`.
   - `local_server` behaves the same way: yesterday's server settings would be replaced by today's.
   - Direction: as is already done for budgets, keep the old entry for any contestant whose sheet exists.
6. **(run) The sampler outlives a hard-killed bake-off.** `tools/machine_sampler.py:140` loops forever and is stopped only by the `finally` at `tools/bake_off.py:257-259`.
   - Seen: I killed the parent with `Stop-Process -Force`. The sampler process stayed alive, and its file grew from 15 to 18 lines in 3 s, until I stopped it by its id.
   - A normal end, a crash of the contestant and a Ctrl+C in the same console all stop it (read).
   - A resumed run would then have two writers in one `machine.jsonl`.
   - Direction: pass the parent's pid and exit when it is gone, or put the sampler in a Windows job object that is closed with the parent.
7. **(run) The new tests would pass with a recorder that changes play.** `tests/test_run_log.py:24-28` compares only the table and the orders, under a scripted player that ignores most of its brief.
   - Two defects passed all 8 tests:
     - (a) With a recorder, each house's brief reversed. This changed the prompt hash, so a real model would see a different brief.
     - (b) With a recorder, the house's creed overwritten. This changed `memory`, which the test does not compare.
   - Also untested: the stamp refusal in `cmd_run`, the filtering in `server_props`, `git_state`, `machine_sampler.py`, and `C16_RECORD_DIR`'s folder naming with repeats.
   - Direction: compare `kept[3]` and the hash of every prompt (a capturing provider) with and without a recorder, and add a `cmd_run` refusal test.
8. **(run) Recorder code outside a try can stop a play.** The call sites are:
   - `c1600/brain/cerebro_cartagena.py:2285-2286` (decisions) and `:1999-2001` (standing vote)
   - `tools/agent_trial.py:108-109` (`world_row` and its write) and `:114-120` (memory snapshot)

   These rely on `RunLog.write` catching only `OSError`, `TypeError` and `ValueError`.
   - Seen: a `KeyError` from `world_row` stopped the play at `agent_trial.py:109`. A `RuntimeError` from the write of `decisions` stopped it at `cerebro_cartagena.py:2286`.
   - Realistic write failures are counted correctly. A deleted folder gave `writes_failed`, and the play went on.
   - The claim "the record never stops the play" holds only as long as `world_row` never meets an unexpected turn log.
   - Direction: wrap each call site in `try/except Exception` and count it in `failed`.
9. **(run, low) The clock reading may not show a slowdown.**
   - Seen: `machine.jsonl` read `mhz_mean = mhz_min = mhz_top = 2401` at idle and with a core busy (`CallNtPowerInformation`, `tools/machine_sampler.py:66`).
   - CANNOT TELL whether it would move under throttling. Windows' `CurrentMhz` is often static.
   - Direction: also sample the `% Processor Performance` counter.
10. **(run, low) Stamp metadata and failed-call rows.**
    - `git_state` uses `--untracked-files=no` (`tools/agent_eval.py:58`). A run before today's commit records commit 41b9203 with 8 changed files and does not show that `run_log.py` and `machine_sampler.py` exist.
    - A call that spent tokens and then failed records 0 tokens and no stop: for example an xAI answer with `content: null`, which raises after `LAST_USAGE` is set. Only the error text locates such a cut answer. This is the ledger's old rule, now also in the record.

## Acknowledged
- K4: the cast and order table are per process. My comparisons ran one world at a time, through `agent_trial`'s reload.
- K6: brain memory is not in a save. The recorder adds nothing to saves.

## Checked and sound
- `_brief_cast` (`cerebro_cartagena.py` near 2346): same eight parts, same order, same call order. Prompts are identical. `_page_sizes` counts `len+1` per line, as `memory_chars` does.
- `first = got` in `_typed_orders`: holds the pre-repair answer. `got is not first` is true exactly when a usable repair was taken. No order dict is mutated in place: `apply_order` and `parse_json_decision` were read for this.
- Message rows: `on_messages` returns one result per message, in order, so the `zip` lines up.
- `LAST_USAGE` is cleared before every call, including reflections. Rows for failed calls ignore it.
- Thinking display is sent only in adaptive mode and only when set. `env_for` strips any shell `CEREBRO_*` setting, so it cannot leak into other contestants.
- The CRLF/LF stamp is the same on either line ending.
- A recorded scripted run and the bake-off folder contained no home path, user name, host name, e-mail or key prefix in any stream, plan, sheet or log. The only hit was my own planted path in finding 4.
- House invariants: no money path touched, and no new random draw (the seed gives the same log under another hash seed). `engine.run_turn`, `play_server.py` and `export_html` are not grown. The ontology is regenerated, not hand-edited. The new thresholds (`SLOW_WRITE`, the sampler's 10 s) are tool settings, not game constants.

## Not checked
- Real providers: no calls were billed, and the shared local server was not touched. Whether Anthropic accepts `display: "summarized"` with structured output, and whether grok returns `reasoning_content`, is CANNOT TELL.
- Standing votes (`_standing_vote`): no election reached a standing vote in the seeds I ran. That path was read, not run.
- Sampler on Windows under real throttling. Sampler on Python older than 3.12 off Windows (`ctypes.wintypes` import).
- A player in the city, and save and load mid-run: the recorder is wired only into `agent_trial`.

## Asks
- Journals and `machine.jsonl` in git: keep them out as decision 6 says (add the ignore lines), or commit them after a scrub?
- The stamp for two laptops: should a run refuse on the git commit (strict), or should the report only warn?

## Next
- Next: Sofia - `C16_LOCAL_SERVER_NOTE` and `machine.jsonl` process names in committed folders, before anything from tomorrow is pushed.
- Next: Bruno - in every record folder, `record.json` stream counts against the line counts of the files (this detects finding 1), and the sum of `calls.jsonl` tokens against the sheet's report totals.
- Next: Danilo - two things are called the run's record: `run_record.RunRecorder` (play_server) and `run_log.RunLog` (brain). Ask whether the documents keep them apart.

## State I left
- Deleted: my scratch subfolder `_crew_scratch/tomas/` (the HEAD export, scripts, recorded plays) and the bake-off folder I made under `scriptoutputs/`. The empty `_crew_scratch/` stays.
- Stopped by their ids: the stub server and the orphaned sampler from finding 6. No sampler is left running.
- Not mine, left alone: four untracked `scriptoutputs/bakeoff_*_20261214/` folders and `docs/archive/BAKEOFF_PLAN_2026-12-15.md`.
- The test suites I ran wrote to `logs/`: `_test_decisions.jsonl`, `_test_runs/`, and `cerebro_journal.txt` at 08:42. `logs/decisions.jsonl` gained lines from a `default`-roster seed 1700 play at 08:33, which my runs did not play. Its source is probably the tests or another session.
- No tracked file changed. No git command that writes was used.

## About my brief
- The caller allowed a git worktree. The guide forbids `worktree add`, so I used `git archive` into scratch as the brief says.
- The brief does not say how to exercise a local contestant without the shared server. A stub on a private port worked, and could be named in the brief.

## Re-check (same day, still uncommitted)
**Status:** AMBER (narrow). The ten findings are fixed or nearly so, and play is still unchanged. Three small things are open: a launch-flag path with a space in it keeps part of the folder name, the report still compares sheets by the 9-file stamp only, and the new safeguards have no tests of their own.

**What I ran** (same rules: the named interpreter, no model calls, port 8090 untouched, a stub server on a private port, my own folders removed):
- Gate: ontology up to date, golden unchanged, 674 passed (4 min 19 s), 674 passed with test files reversed (3 min 59 s), ruff clean on `c1600`, `tools` and `tests`.
- Play: request bodies against HEAD byte-identical (70 requests). Prompts plus a hash of table, orders, memory, world and timeline identical on HEAD, new code, and new code with a recorder under another `PYTHONHASHSEED`. Cases: seeds 2003 and 2001 on `cartagena_1600` for 30 turns, seed 2004 on `default` for 20 turns.
- Bake-off: run end to end on the scripted player and the stub local contestant, `--repeats 2`. I then deleted sheets and reran, resumed with a sheet present, resumed from an old-format plan, and edited the plan's commit, state, stamp and `git` to check the refusal.

**Earlier findings:**
1. **Fixed (run).** The rerun printed "an earlier attempt's record is kept as ..._record_failed_<time>". The fresh `seed2001_r1/model` holds turns `[1,2,3,4]` and `n` 1..8, matching `record.json`. The old `machine.jsonl` moved with its folder.
2. **Fixed (run), with one remainder.**
   - `cmd_run` refused when the plan's state, its commit, its stamp, or its whole `git` entry differed, before any run.
   - An old-format plan (no `code_version`) resumed and was given the new fields.
   - "NOT COMMITTED: 7 file(s)" is printed. `git_state` now lists the two untracked modules.
   - Remainder: `write_report` still compares sheets only by `code_version` (`tools/bake_off.py:516` and `:540`), although each sheet now carries `git`. So sheets from two laptops brought into one folder are flagged only if they differ in the 9 files. Plan §8 rule 1 (line 194) and §10 (line 223, "The stamp refuses it") read as if the second laptop were caught; it is caught only when it resumes the same folder.
   - Direction: let the report flag differing `git.commit`/`git.state` across sheets, or say in §8 and §10 that each laptop's folder is checked on its own.
3. **Fixed (run).** On real files, `git status --untracked-files=all` lists no `journal.jsonl.gz`, `turns.jsonl.gz` or `machine.jsonl`, including inside `_record_failed_*`. `calls`, `decisions`, `orders`, `memory`, `record.json` and the sheets remain.
4. **Mostly fixed (run).** `no_folders` cuts unquoted paths, `--model=C:\...`, forward-slash paths and `/home/...`. `/props` stays clean.
   - Still open, low: a quoted path with a space in a folder name keeps the part after the space. `-m "C:\Users\Some User\models\m.gguf"` becomes `-m "Some Userm.gguf"`, so a user name with a space leaks.
   - `test_launch_flags_lose_their_folders` passes here only because this machine's home has no space. The same test would fail, and the note would leak, on a machine whose user name has one.
   - Direction: cut each quoted token as a whole first.
5. **Fixed (run).** A resume on label `laptop-b` with qa-local's sheet present kept qa-local at `qa-box2`. The rerun contestant took the new label. A server note left unchanged for a sheet already there was also kept.
6. **Fixed (run).** I killed the parent with `Stop-Process -Force`: the sampler wrote one more row and exited within 4 s. Off Windows (WSL, Python 3.14) `--parent` with a dead pid stopped after one row.
7. **Fixed (run).** Both planted defects now fail `test_recording_a_play_changes_nothing...`: the reversed brief and the overwritten creed. Each fails on the prompts.
   - Still untested: the refusal inside `cmd_run`, the set-aside rename, the label merge on resume, and the sampler's `--parent`. The new tests cover `code_of`, `git_state` and `no_folders` only.
8. **Fixed (run).** With every `RunLog.write` raising, with `world_row` raising, and with a 5,000-deep row, the play ended with the same hash as unrecorded and the failures counted. One remaining unguarded call, `rec.finish` at `tools/agent_trial.py:167`, matters only for a recorder that is not `RunLog`, since `RunLog.finish` catches everything.
9. **Fixed as far as I can test (run).** `cpu_speed_pct` reads 187 to 199 (boost) at idle and with a core busy. Whether it falls under real throttling is CANNOT TELL; no throttling happened.
10. **Fixed (run).**
    - (a) Untracked files are now in `git_state`.
    - (b) A stand-in provider that set usage and then raised gave rows with `reported_in`/`reported_out`, its own stop and timings, and `tokens_in` 0. A call that failed before usage carried nothing.

**Checked and sound:** the hygiene grep of the new bake-off folder (plan, sheets, records, logs) found no home path, user name, host name, e-mail or key prefix. The only hits were my planted paths, which were cut.

**State I left:** my scratch subfolder, the bake-off folder `scriptoutputs/bakeoff_qa_tomas_recheck/` and the HEAD export are deleted. The stub server and the test parent and sampler are stopped. No tracked file changed. The test suites appended to `logs/` as before.
