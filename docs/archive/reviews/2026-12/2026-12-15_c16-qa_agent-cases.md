# c16-qa — branch `agent-cases` before its pull request — 2026-12-15
**Status:** AMBER. The gate passes and the main claims hold in every case I tried. But the recipe path asks a paid or local model with the wrong model id and the wrong price, the recipe moment is one decision late, `forbid`/`require` compare spellings the gates would treat as the same order, and the one end-to-end test would still pass if the asks committed orders to the city.
**Looked at:** commit f2541d8 on `agent-cases` (two commits on `origin/main` 76b103f); working tree clean.

## Bottom line
It can merge as a tool, because nothing under `c1600/` changes and the gate passes. Fix F1 before the first count on a local or paid model. If you don't, every recipe ask on gemini or anthropic fails, and a free local model is charged at xAI's prices against `--budget`. F2 to F4 are small, and each one changes a count without any error.

## What I ran
Interpreters: the Docker image the caller named (Python 3.12) for pytest; the laptop's Python 3.9 for the probes (it has no pytest). `PYTHONUTF8=1`. In the probes the decision record went to `os.devnull` and the journal to scratch, through `C1600_DECISIONS_FILE`/`C1600_JOURNAL_FILE`, which survive `seat_desk`'s reload. No `CEREBRO_*` variable was set, no key was used and no network was called. Every provider was a stub in `PROVIDER_CALLS`. Run cases were read from the main checkout's `logs/runs` through `RUNS`/`--runs-dir`. Scenario `cartagena_1600`, seed 1700 (the six cases as committed).
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- The CI command `pytest tests -q -p no:cacheprovider` (slow tests included): **644 passed, 1 skipped, 29 min**. The same suite with the test files in reverse order: **644 passed, 1 skipped, 28 min**. An earlier run of mine showed `test_seat.py::test_seat_host_end_to_end` failing. The cause was me: two of my containers ran `test_seat` on the same tree at once, and it uses the fixed folder `runs/_test_seat`. It passes when run alone, in both orders.
- `tests/test_agent_cases.py` alone: 13 passed, 12 s. Then the same file with five defects put back, each by a pytest plugin (`-p`). Results under F4.
- Probes (scripts in scratch, now deleted):
  - All six cases, forward and in reverse order, in one process each, 3 asks each with the scripted stand-in.
  - Each provider (local, gemini, anthropic) through both paths.
  - Preview pairing with 5 orders, an unknown verb, an empty order and HOLD.
  - Goods aliases against `forbid`.
  - The recipe briefing before and after the turn's decision.
  - A profile of one recipe build.

## Findings
**F1. The recipe path keeps the offline brain's model id and prices (AMBER; run).** Claim 4 fails in part.
- Where: `tools/agent_cases.py:154`. The line `brain.provider, brain.budget_usd = provider, budget` runs after `seat_desk.setup` (`tools/seat_desk.py:66`) has built the brain with `provider="offline"`. `Cerebro.__init__` (`cerebro_cartagena.py:1669-1673`) fixes `model` and the three prices from the provider at that moment.
- What I saw, case `obraje-razed-1586`, 2 asks, stub providers, no `--model`:
  - gemini and anthropic sent model `""`, and both asks were counted as "Call failed". A real gemini call builds the URL `.../models/:generateContent`, and a real anthropic call sends `"model": ""`.
  - local was charged 0.0065 USD an ask, at 1.25/2.50 USD per million tokens. With `--budget 0.03` it stopped after 5 of 20 asks: "stopped at the budget of 0.03 USD". At the default of 1.0 USD, a free model stops after about 150 asks a case.
  - The same three providers on the run path (`canaveral-cut-under-cost`) sent `gemini-2.5-flash` and `claude-haiku-5-5`, and local cost 0.0.
- `--model` itself works on both paths (`main` sets the variable before any brain is made). On paid providers the ceiling is real: `_ask` → `_account` adds every call that returns.
- Reproduce: put a stub that records `model` into `PROVIDER_CALLS["gemini"]` (or `["local"]`), then call `agent_cases.run_case(case, "gemini", 2)` on the recipe case.
- Direction: build the recipe's brain with the case's provider and budget (pass them through `setup`), not by assigning them afterwards.

**F2. The recipe moment comes after the house's own decision of that turn (AMBER; run).**
- Where: `tools/agent_cases.py:156-163`. The loop briefs and takes an empty decision on the last turn as well. `run_case` then briefs the same turn again (line 190).
- What I saw: the asked briefing differs from the one the game shows at turn 5. It says "5 turns left alone" (the game says 4) and "HOLD: 5 times, T1 to T5" (the game says "T1 to T4").
- Reproduce: rebuild the loop of `build()` for `obraje-razed-1586`. Keep the text of the last `seat_desk.brief` before its `take`, and diff it against the text `run_case` asks with.
- This breaks the doc's §2.1 step 2, "build the house's briefing as the game would". Every recipe case's memory page shows one HOLD the house has not yet given.
- Direction: play `turns - 1` turns with the take, then run the case's turn with no take.

**F3. `forbid` and `require` compare the answer's own spelling, but the gates resolve aliases (AMBER; run).**
- Where: `tools/agent_cases.py:79-93`.
- What I saw on case `canaveral-cuts-running` (turn 40) with the rule `forbid PRICE sugar_cane rise`:
  - `{"verb":"PRICE","good":"caña","pct":5}` and `"good":"sugar cane"` both pass the gates as `PRICE sugar_cane +5%`.
  - `judge` returns `[]` for both. The canonical spelling is caught.
- The same holds for `where` (building words). The schema's enum blocks this while the provider enforces the schema. It can happen when a local server refuses the schema (`_schema_refused`), and then the count is wrong with no error.
- Direction: match the pattern against the gates' canonical order (`order_from_json`, or the preview's `text`), not the raw order.

**F4. The end-to-end test does not test what its name says (AMBER; run).**
- Where: `tests/test_agent_cases.py:71-96`. Results of `tests/test_agent_cases.py` with each defect put back:

| Defect put back | Result |
|---|---|
| `judge` ignores `no_refused` | 2 failed |
| The recipe leaves `START_1586_THIRDS` set | 1 failed |
| The asks commit: `on_preview` replaced by `on_orders` | 13 passed |
| `--budget` ignored | 13 passed |
| The world played one more turn after the brief | 13 passed |

- With the asks committing, the counts stay (4, 2, 1, 1), and the Obraje's workshop ends up holding a price target of 32.13 on clothing. The test checks only `START_1586_THIRDS`, so "nothing is committed" (claim 1) is untested. The budget stop, `--model` and the run path are also untested (the run path is known).
- Direction:
  - Assert that the city is unchanged after the asks: the price and worker targets, and `agent_actions._overrides`.
  - Add one test of the budget stop with a stub.

**F5. A broken case ends the whole table instead of being skipped (low; read).**
- Where: `tools/seat_desk.py:61,63` (a recipe for an unknown house or a merchant house raises `SystemExit`), and `tools/agent_cases.py:131-139` (a damaged `world_final.sav` raises `ValueError` again under `force`; an unreadable `memory.json` raises `JSONDecodeError`).
- None of these is a `Skip`, so the other cases are lost.
- Direction: turn them into `Skip` with the reason.

**F6. Doc nit (low; read).**
- Where: `docs/agents/AGENT_LITERATURE_REVIEW.md:55`.
- The doc says "a run keeps one world, the last (`world_latest.sav` ...)". The tool reads `world_final.sav`, which is written only at a clean end (`c1600/server/run_record.py:248`); `world_latest.sav` is kept beside it.
- A run that died before its end has a `world_latest.sav` and `memory.json` of the same turn, and its cases are skipped as "not on this machine".
- Direction: say which file is read, or fall back to `world_latest.sav`.

## Acknowledged
- K4: the order table is per process. Each run case adds its world's 22 entries to `agent_actions._overrides`, and they stay (22 → 110 over five run cases). No count, briefing or order changed with case order.
- K3: the cases load pickled saves, but only from a folder chosen on the command line.

## Checked and sound
- **Claim 1 (run).**
  - Six cases, forward and in reverse: the briefing hash, turn, counts and orders were identical for every case.
  - The saved world's body hash was the same before and after the asks in all six.
  - `START_1586_THIRDS` is restored; it is read only when an engine is built (`engine.py:734`).
  - A recipe reloads `agent_actions` and leaves the process's cast as `{the case's house}`. The full suite, with the slow test early in CI order and in reverse order, still passes.
- **Claim 2 (run).** `apply_orders` returns one result per order, in order (`agent_actions.py:1663-1670`):
  - a 4th or 5th order gets gate "rate";
  - an unknown verb or `{}` gets "shape";
  - HOLD passes ("mantiene sus órdenes");
  - non-dict orders are dropped earlier, by `parse_json_decision`.
  - An empty message list skips the letters (`agent_actions.py:1693`). Pairing by `zip` is correct.
- **Claim 3 (read and run).**
  - One `_ask`, no repair: this matches the doc.
  - §2.5: `TREND_ROWS` 10, `CHAPTER_SIZE` 10 and `MAX_CHAPTERS` 6 (`house_memory.py:28-30`). The earliest turns drop off the page after turn 70.
  - `relations.lines_for` shows 4 counterparts, most recent first, `KEEP_EVENTS` 6, last one shown.
  - §4: reflection every 10 turns, one repair (`cerebro_cartagena.py:2053-2089`), sticky cache header (line 1568).
  - "About 3 s a turn": a 5-turn build took 13.7 s with setup, and the options table dominates the profile.
  - "First count: four pass, two break": reproduced.
  - §7, "PR 75 takes A28": PR 75 is open and its `DECISIONS.md` has A28.
  - §1, PR 77: it holds four guides; the two named are the agent ones.
- **Claim 4 (budget).** Real on `_ask` for any provider in `PROVIDER_CALLS`. It is estimated at 4 characters a token, at xAI's prices, when the provider reports no usage (gemini, anthropic), which predates this branch. The ceiling is per case, so a six-case run may spend six times `--budget`. The help says "for each case".
- **Claim 6 (read).** No home path, user name, address or key in the diff. The commits carry `daniel@local`, as other commits on `main` do.

## Not checked
- A real model (none was serving, and the guide forbids paid calls).
- Whether the read-only-mount failures the caller saw also happen on untouched `origin/main`: I ran only writable mounts.
- `ruff` over the whole tree.
- A run case from a run older than 2026-12-08.

## Asks
- None.

## Next
- None needed.

## State I left
- Scratch `_crew_scratch/tomas/` deleted. `_crew_scratch/` left (empty).
- My containers removed.
- The test runs appended to the worktree's `logs/_test_decisions.jsonl` and `logs/_test_runs/` (git-ignored; those tests write there on any run).
- Seen and left, not mine: `scriptoutputs/agent_cases_20261215_113618.*` and `logs/cerebro_journal.txt` (11:59), both git-ignored.
- Used `git fetch origin pull/75/head` and `pull/77/head` (read only).

## About my brief
- The step "the suite with the test files in reverse order" takes about 28 min in the container, as the forward run does. Running both at once on one tree breaks `test_seat`, whose folder is fixed. The guide could say: one suite per tree at a time.
