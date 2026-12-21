# c16-qa — re-check of `agent-cases` after 86d22ad — 2026-12-15
**Status:** AMBER (low). F1, F2, F4, F5 and F6 are closed. F3 is closed for verb and good, but `where` is still compared as written, and no test fails if the loop stops reading orders as the gates do.
**Looked at:** commit 86d22ad on `agent-cases`; working tree clean. Earlier note: `2026-12-15_c16-qa_agent-cases.md`.

## Bottom line
Fit to merge. GitHub's `pytest` check on 86d22ad passed. Two small items are left, and neither changes a count for any of the six committed cases:
- `where` aliases can still escape a rule;
- the alias reading in `run_case` has no test.

## Earlier findings
**F1. Closed (run).**
- Recipe case, stub providers, no `--model`:
  - gemini sent `gemini-2.5-flash` and anthropic sent `claude-haiku-5-5`, with no failed calls;
  - local cost 0.0.
- After a case, `gc` finds one live `Cerebro`, the case's own. Setup's offline brain is collected: `wire` only sets attributes on the brain, and nothing on the sim points back to it.
- With the old `build` of f2541d8 put back by a plugin, the new slow test fails on `cost_usd 0.00647 == 0.0`.

**F2. Closed (read and run).**
- The loop stops before its last brief and take. The new test asserts "HOLD: 2 times, T1 to T2" at turn 3.
- With the old `build` put back, that test fails (it fails first at F1's assertion).

**F3. Changed (run).** Closed for verb and good, open for `where`.
- In the loop, a stand-in that orders `{"verb":"price","good":"caña","pct":5}` on `canaveral-cuts-running` breaks `forbid PRICE sugar_cane rise`.
- Still open:
  - `where` is compared as written (`tools/agent_cases.py:84`, `as_the_gates_read` at :116). No committed case uses `where`.
  - Nothing tests the call in `run_case`. With a plugin that makes `as_the_gates_read` an identity inside `run_case`, all 16 tests pass. Only the function itself is tested.
- Direction:
  - resolve `where` through the gates' place words as well;
  - add one `run_case` test with an aliased answer.

**F4. Closed (run).** Each defect put back into `tests/test_agent_cases.py` by a pytest plugin:

| Defect put back | Result |
|---|---|
| The asks commit | 1 failed: "an ask committed an order to the city", `[{'clothing': 32.13}] == [{}]` |
| `--budget` ignored | 1 failed: 5 asks where 0 were wanted |
| One more turn played | 1 failed: "the city must stand at the case's turn", `3 == 2` |

**F5. Closed (run).**
- These are reported as skipped, and the table goes on:
  - an unknown house in a recipe;
  - a damaged save;
  - an empty run folder.
- Low note: `run_case` now catches any `ValueError` or `KeyError` from `build`, so an engine error during a recipe would also show as "cannot be built". The reason is printed, and the slow test's counts would catch it.

**F6. Closed (run).**
- A scratch run folder holding only `world_latest.sav` and `memory.json`, copied from the 2026-12-08 run, builds at turn 40 with the note "the run did not end cleanly: its last ten-turn save is used".
- The doc line now says what the tool reads.

## What I ran
Docker image (Python 3.12) for pytest; the laptop's Python 3.9 for probes. Decision record sent to `os.devnull`, stub providers, no key, no network beyond GitHub's public API. Cases as committed (`cartagena_1600`, seed 1700).
- `tests/test_agent_cases.py`: 16 passed. The same file with each defect put back is in the table under F4. The loop without alias reading: 16 passed (see F3). The old `build` of f2541d8: 3 failed.
- All six cases, forward and in reverse, 2 asks each with the scripted stand-in: identical turns, briefing lengths, counts and orders. Four pass and two break, as before.
- Full suite: not run locally. GitHub check `pytest` on 86d22ad: completed, success (public API).

## Checked and sound
- The doc's QA paragraph agrees with the code, except "all closed" for F3's `where`.
- The committed earlier note matches what I wrote.

## Not checked
- A real model.
- A local full-suite run on 86d22ad (I relied on CI).

## State I left
- Scratch subfolder and my container removed.
- I copied two files of the 2026-12-08 run into scratch; they were deleted with it.

## About my brief
- Nothing new.
