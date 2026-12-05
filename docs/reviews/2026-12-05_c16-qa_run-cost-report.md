# c16-qa — run cost report (branch `run-cost-report`) — 2026-12-05
**Status:** AMBER — the ledger and the totals hold in every case I tried, but "decisions" counts houses the model did not answer, the HOLD share is taken over the last 300 thoughts only, and six of eight defects I put back pass the new tests.
**Looked at:** commit d2fe1c3 on `run-cost-report` (parent 6177c13); working tree clean.

## Bottom line
Safe to merge as far as the simulation goes: no simulation file changed, the gate is green and the golden run is unchanged. Before the report's per-decision and HOLD figures are used to set the O14 ceiling, fix the decision count (F1) and the HOLD-share base (F2), and add tests for multi-speaker calls, repairs, reflections and the log (F3). Without those tests, a later change could break any of them and the suite would still pass.

## What I ran
Interpreter: the one the caller named (`python`, 3.13). No key in the environment and no `.env`; every model call went to a fake in `PROVIDER_CALLS`. Scenario `cartagena_1600`, seed 1700 (and 42 for the score sheet).
- Gate: `python tools/build_ontology.py --check` (up to date, exit 0, 0.5 s); `python -m pytest tests -q -p no:cacheprovider` (246 passed, 52 s); `python tools/golden.py` ("golden run unchanged", 1.4 s). `tests/test_run_report.py` alone: 3 passed. The whole suite with the files in reverse order: 246 passed.
- Probes (a scratch script, fake providers): a 4-speaker call with no cast plus the Governor every 2nd turn (6 turns); 90 turns, 4 speakers; a cast of two with typed JSON orders, a repair on every decision, `decide_every=1`, `reflect_every=3` (7 turns); a budget of 0.01 USD (10 turns); a provider that fails every other call (16 turns, plus a second brain in the same process); a provider that returns `None`; a schema provider that raises `TypeError`; `background=True` with a slow provider.
- Score sheet: `agent_trial.run` with the `script` provider, then `agent_eval.score_run` / `summary` / `markdown` called in memory, 2 seeds × 8 turns. I did not run `agent_eval.main`, so no file went to `scriptoutputs/`.
- Tests of the tests: a pytest plugin put eight defects back, one at a time, over `tests/test_run_report.py`.

## Findings
**F1 (run) — a "decision" is counted for every speaker named in the call, answered or not.** `cerebro/cerebro_cartagena.py:1718` adds a decision for each name in a successful `decide` row. In a call for several speakers where the model answers only some of them, the others get the offline stand-in (`_take`, `src = "offline"`), and they still count as decisions. Repro: no cast, `speakers_per_turn=4`, `governor_every=2`, and a fake that returns a block for the first name only. Over 6 turns: decisions 24, thoughts from the model 6. That makes the cost per decision four times too low, and a house can show `decisions` 1 with `orders` 0. The same happens with a cast of one when the reply cannot be parsed (the house is counted as both `cast_turns_missed` and a decision). This breaks claim 3 ("a decision is one house answered by one call", in the docstring of `run_report`). Direction: count a decision when `parsed` holds the name, not when the name was sent.

**F2 (run) — the HOLD share is taken over the last 300 thoughts, while every other figure covers the whole run.** `self.thoughts` is `deque(maxlen=300)` (`:1457`), and `run_report` takes `orders`/`holds` from it (`:1721`). The call ledger keeps 20,000 rows. Repro: no cast, 4 speakers, 90 turns, every answer HOLD: decisions 360, orders counted for the HOLD share 300. With a cast of four deciding every turn, the window covers about the last 75 turns. Nothing in the report says so. Claim 4 holds only for runs that short. Direction: count orders and HOLDs as they happen (in `_take` or in the ledger row), not from the display buffer.

**F3 (run) — the new tests do not guard most of the claims.** These defects, put back one at a time with a pytest plugin, all leave `tests/test_run_report.py` passing (3 passed):
- cost not split among speakers;
- offline thoughts counted in the HOLD share;
- `_log_error` made a no-op;
- every row recorded as kind `decide`;
- reflections not recorded;
- repairs counted as decisions.

Two defects are caught: the per-100 formula changed, and the failed-call row dropped. I checked that each defect really changes what the report says. For example, dropping reflections gives report calls 28 against `status()` 30 in the typed probe. Every test uses a cast of one house, the text format, no repair, no reflection (6 turns against `reflect_every` 10), and does not look at the log. Claims 1 (repair/reflect), 3, 4 and 6 are untested. Direction: add a 2-speaker call with a partial answer, a typed run with a repair, `reflect_every` below the run length, and `caplog` for the 5-warning rule.

**F4 (run) — `calls` means two things on the same console.** The report counts failed calls in `calls` (`:1735`). `status()["calls"]` does not. Repro: a provider that fails every other call over 16 turns gives report "Calls (failed) 19 (11)" and `status` calls 8, errors 11. `agent_trial` prints both, the second just below the first (`tools/agent_trial.py:197`). If the provider returns `None`, the call is counted in both `status` calls and errors, so status reads 3/3 and the report reads 3/3. `status["errors"]` also counts errors in `_process` that are not model calls (`:1537`). So claim 2 holds for tokens and cost but not for the call count when anything fails. The test asserts the difference (`r["calls"] == status["errors"]`) instead of naming it. Direction: label the report's figure "attempts", or report ok and failed separately.

**F5 (run) — the per-100-turn cost counts turns when the model was not asked.** Two cases:
- After a budget stop, `agent_trial` passes the whole run's turns. Repro: budget 0.01 USD over 10 turns stops at turn 3. Per 100 turns shows 0.1267 USD, while the rate before the stop was about 0.42. `agent_eval` takes the mean of this per run (`tools/agent_eval.py:197`), so a stopped run pulls the mean down.
- With `background=True` and no `turns` argument, `turns_seen` counts only the turns the brain handled. Repro: 10 turns submitted, 7 skipped, per 100 turns computed over 3 turns.

The formula itself is right (claim 5); the trouble is the turn count it is given. Direction: in the report, show the turns the model was live, or mark a stopped run.

**F6 (run; older code, not this change) — one decision can make two provider calls and record only one.** In `_ask`, a provider that takes a schema and raises `TypeError` is called again without the schema (`:1650-1653`). The ledger gets one row, and the first request, which may have been billed, is lost. Repro: a fake `p(prompt, model, schema=None)` that raises `TypeError` when given a schema: 6 provider calls, 3 rows, `status` calls 3. In `call_xai`, a `TypeError` can come after the HTTP request (`d["choices"]` being `None`). Claim 1 ("every model call") does not hold on this path. Direction: try the schema form only once per provider and remember the answer, as `_schema_refused` does.

**F7 (read) — T7 is only partly built.** `docs/TOKEN_ECONOMY.md:43` asks for cached share, HOLD share and USD per agent per 100 turns on the score sheet, and for a test that keeps cost per decision under a ceiling. The sheet gains decisions, cost per decision, mean per-100-turn cost and the slowest p95. It has no HOLD share, no per-agent cost per 100 turns, and no ceiling test. The commit message does not say T7 is done, so nothing false is written. It should not be marked built yet.

Minor, no status of its own: the per-agent costs are rounded row by row and drift from the total (0.02536 against 0.02531 over 6 multi-speaker calls). `tests/test_run_report.py` does not redirect `JOURNAL_FILE`/`DECISIONS_FILE`, so each run of it appends about 170 KB to `logs/cerebro_journal.txt` and 16 KB to `logs/decisions.jsonl`.

## Acknowledged
- K4 (the cast and the order table shared per process): met when I ran several probes in one process. Within its limit.

## Checked and sound
- The ledger against `status()` (calls, tokens in/out, cost to 1e-5): the typed run with 14 repairs and 2 reflections (30 rows, 30 calls), the budget stop, the background thread with `run_report()` called while it worked, a multi-speaker call with the Governor speaking. Kinds are recorded as decide/repair/reflect. A failed call records cost 0 and the error text.
- Split cost: in a 4-speaker call each name gets a quarter. Repair cost goes to the house; repairs are not decisions.
- Log: 11 failures give 5 warnings, then one "further errors go to debug" warning, then 6 debug lines. A second brain in the same process starts its count again. The budget stop is logged once, at warning.
- `cost_per_100_turns_usd == round(cost*100/turns, 4)`.
- No simulation file changed (`git show --stat`: cerebro, tools, tests only). The golden run is unchanged.
- `agent_eval.summary` and `markdown` with two seeds give the new line ("Decisions 16 · cost per decision 0.006436 USD · …"). `format_run_report` handles an empty offline report (dashes, no error). `scriptoutputs/*` is git-ignored except `eval_*`, so `run_report_*.md` stays out of git.

## Not checked
- A live provider (forbidden: it costs money). How `LAST_USAGE` behaves with real cached-token figures: CANNOT TELL.
- `agent_trial.main` end to end: I did not run it, because it writes to `scriptoutputs/` and `logs/` in the working folder. I read the code that saves the file.
- Over 20,000 calls (the ledger cap), the report would fall behind `status()` without saying so. Read, not run.

## Asks
- Should "decisions" mean houses sent to the model, or houses the model answered (F1)? The O14 ceiling depends on which.
- Should the per-100-turn cost after a budget stop use the turns the model was live, or all turns with a "stopped" flag (F5)?

## Next
Next: Bruno - the report's `decisions` against the count of model-sourced thoughts in `agent_trial`'s orders list, on a multi-speaker run.

## State I left
Scratch subfolder `_crew_scratch/tomas/` deleted. My probes sent the journal to that subfolder and decisions to `os.devnull`; I measured that they added nothing to `logs/`. The gate and the test runs (the full suite twice, the new file alone 10 times with defects put back) appended to `logs/cerebro_journal.txt`, `logs/decisions.jsonl` and `logs/_test_decisions.jsonl`, as the guide expects. Files of others seen and left: `.pytest_cache/` (14:44, before I started), `logs/agent_trial_20261205_144529.json`, `scriptoutputs/agent_trial_20261205_144526.txt`, `scriptoutputs/latest.txt`, `scriptoutputs/run_report_20261205_144529.md`. This note is not added or committed.

## About my brief
The guide asks for the interpreter by name. The caller named `python` only through the commands it listed; I took that as the interpreter. The brief's advice to point `DECISIONS_FILE` at `os.devnull` fails across `agent_trial.run`, which reloads `agent_actions` and sets it back. I had to wrap `importlib.reload` to keep it.
