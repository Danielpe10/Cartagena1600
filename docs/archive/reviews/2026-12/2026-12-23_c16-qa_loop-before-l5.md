# c16-qa — the loop before L5: cache writes billed, shared tools, ruling 8, the affairs tool (draft PR #193) — 2026-12-23
**Status:** AMBER. The four claims held in every case I built. There are two gaps. A loop that finds no decision too late still has its single-pass stand-in carried out late. And three of the new behaviours pass the tests with the feature broken.
**Level:** 3 (asked: 3; `c1600/sim/config.py` gains two constants). **Round:** 1 on this topic. **Took:** about 25 min of commands (07:04 to 07:29), the suites in the background.
**Looked at:** commit 1abd0e3 on `loop-before-l5` against `origin/loop-l3` (0c36bf6); working tree clean.

## Bottom line
The arithmetic, the shared tool definitions, the drop at three turns late and the affairs lines are right. The rule city is untouched. Before merging:
- decide whether ruling 8 covers the fallback (finding 1);
- add three small tests: the live server's turn count, the affairs wiring, the default write price (findings 2 to 4);
- fix two lines of the documents (finding 5).

Nothing here corrupts a run or the money.

## What I ran
The interpreter the caller named. `PYTHONUTF8=1`. My probes sent decisions to `os.devnull`. Scripts and an export of `origin/loop-l3` went in `_crew_scratch/tomas/`; each pytest run had its own `--basetemp`.
- **Gate.** There is no GitHub check: the base is `loop-l3`, and the workflow runs on pull requests to `main` (check-runs for 1abd0e3: 0). `tools/build_ontology.py --check`: up to date. `tools/golden.py`: "golden run unchanged". Lint not run (no ruff here).
- **The whole suite.** `tools/test_fast.py --all` (Docker, 131 s): 1447 passed, 4 skipped, 1 failed. The failure is the git-state test, which fails because the container has no git, as in earlier rounds.
- **Reverse order, one process** (8 min 28 s, a plugin that reverses the file order): 1346 passed, 42 skipped, 8 failed.
  - Seven need Flask: the four the caller named, the two seat tests through `seat_play`, and `test_seat_cards`, which fails alone too.
  - One is mine: `test_a_sheet_carries_no_folder_of_this_machine` fails because my `--basetemp` was inside the repository.
  - No failure depends on order.
- **The three changed test files alone:** 48 passed.
- **Spend counter**, new against old (`p_account.py`): seven usage cases, with prices set by hand.
- **Definitions** (`p_defs.py`): every house's Desk and Anthropic request body.
  - `cartagena_1600` seed 1700, turn 6: 45 houses.
  - `default` seed 1601, turn 6: 63 houses.
- **Verbs not open to the house** (`p_check.py`): nine orders put to `check`, on new and on old code.
- **Ruling 8** (`p_late.py`): a `background=True` brain, as the server runs it. The script provider was slowed to 1.5 s a step, and the city was stepped and submitted 2 or 3 turns while it thought.
- **Affairs** (`p_affairs.py`): the loop's lines against the single pass's functions. Every house, turns 10, 20, 30 and 40, on both scenarios.
- **Rule city** (`p_sim.py`): 16 turns, new against old code, on `default` s1601 and `cartagena_1600` s1700. Each run once straight and once with a save and load at turn 8. The `default` run also under `PYTHONHASHSEED=7`.
- **Tests tested:** 10 defects put back one at a time through a pytest plugin (`-p defect`). Each was run over `test_loop_brain`, `test_loop_tools`, `test_loop_providers`, `test_local_provider` and `test_run_report` (63 tests).

## Findings
**1. A late loop that gives no decision hands the house to the single pass, whose orders are carried out late** (run). `c1600/brain/cerebro_cartagena.py:2456`: an answer is dropped only when it carries a decision. With no decision, `_decide_by_loop` returns None at :2349-2353, and `_process` asks the single pass at :2020-2023. That call adds its own time to a decision already late.
- Reproduction: `p_late.py`, case 3. The script gives prose twice, and the single pass answers PRICE clothing -7%.
- What I saw: the looks row says `late 3, dropped False, ended text`. The order decided on turn 5's log was carried out with the city at turn 8.
- What it breaks: the intent of A31 (8), that an answer more than two turns old is not acted on. The ruling's words name only the loop's own answer, so this is a gap, not a breach.
- Direction: test lateness before falling back, or have Daniel rule the fallback outside (8) (Asks).

**2. The live-server half of ruling 8 is not tested** (run). The test (`tests/agents/test_loop_brain.py:358`) sets `brain._latest_turn` by hand on a `background=False` brain. With the line in `submit` removed (`cerebro_cartagena.py:1898`), the server never records the city's turn and nothing is ever dropped. All 63 tests still pass. Direction: one test that submits turns to a background brain while it thinks, as `p_late.py` does.

**3. The affairs tool's wiring is not tested** (run). Two defects each pass all 63 tests:
- `loop_decision` builds its Desk without `affairs=` (`cerebro_cartagena.py:2374-2375`). The page then says "Also on your desk: household (12 lines)" while the tool answers "nothing on this subject now".
- `loop_brain.affairs` is called with another house's name. That is the visibility case: the affairs tool has no visibility test of its own, unlike `house`.

Direction: one test through `loop_decision` with a scripted `affairs` look, which checks that the answer is the house's own lines and that its count matches the page.

**4. The default write price and the clamp are not tested** (run). The test sets `price_write` by hand (`test_loop_brain.py:250`):
- `CACHE_WRITE_FACTOR = 1.0` passes everything;
- billing a write larger than `in - cached` whole, with no clamp (`cerebro_cartagena.py:2864-2865`), passes everything.

The arithmetic itself is right (Checked and sound). Direction: assert `Cerebro(provider="anthropic").price_write == 1.25 * price_in`, and add one case with `cache_written > in - cached`.

**5. Two statements in the documents are wrong or stale** (run and read).
- `docs/agents/AGENT_LOOP_DESIGN.md:215` says the `affairs` tool reads "one subject a look". In fact one look reads all four: four `affairs` calls in one round cost 1 look (`run_loop` on the script provider). Write "one subject a call".
- `docs/project/DECISIONS.md:132`: A31's status column still says "The rest not built", and (8) is now built.
- `docs/agents/STATE.md:77`: the L1 row's list of tools has no `affairs`, and no row mentions the drop. Before this change the row was only incomplete; now it lists the tools without the new one.

**6. A new number outside `config`** (read). `CACHE_WRITE_FACTOR = 1.25` is at `cerebro_cartagena.py:2944`, while the loop's other limits are `config.LOOP_*`. There is a precedent: the `CEREBRO_PRICE_*` defaults have always been in the brain. Direction: move it to `config`, or say in its comment why it stays with the prices.

**7. Before this change: `test_loop_providers.py` writes to the live decision record** (run). Its module fixture (`tests/agents/test_loop_providers.py:27-32`) builds a city without pointing `aa.DECISIONS_FILE` away. A module fixture runs before conftest's redirect, as `test_loop_tools.py:24-26` notes and works around.
- Reproduction: count the lines of `logs/decisions.jsonl` before and after `pytest tests/agents/test_loop_providers.py`. I saw 908, then 951: 43 lines a run. Run in the full suite it may not write, because another test reloads the module first.
- What it breaks: conftest's rule that no test writes to the live logs (QA 2026-12-05).
- Direction: the same redirect `test_loop_tools`' fixture uses.

**8. A dropped decision leaves two traces** (read). Low.
- Its fix marks warnings as told (`cerebro_cartagena.py:2433-2442`), so the same warning is not given back at the house's next decision, although nothing of the dropped one was carried out.
- `stats["loop_ended"]` gets a key per lateness, such as "dropped (3 turns late)" and "dropped (4 turns late)" (:2459).

Optional.

## Acknowledged
- K4: `_strict_refused`, the cast and the order table are process state. This change adds only the two constants and `Cerebro._latest_turn`, which belongs to one instance.

## Checked and sound
- **Claim 1, the spend counter** (run). Prices in 1.0, cached 0.1, out 2.0, write 1.5625:
  - 1M in, 200k cached, 400k written: 1.0452 new against 0.8202 old;
  - a write larger than `in - cached` is clamped (700k cached, 900k written, billed 300k);
  - no write field reported (xAI, local): 0.7302 on both old and new;
  - prices: `local` 0, the default write price 1.25 times `CEREBRO_PRICE_IN` (3 gives 3.75), `CEREBRO_PRICE_WRITE=0` gives 0.
  
  `call_anthropic` (the single pass) sends no cache mark, so it reports no writes.
- **Claim 2, shared definitions** (run).
  - On both cities every house's definitions are identical, and so is the request's prefix up to the mark: 1 distinct value each.
  - One `cache_control` sits at tool 7 of 9, just before `decide`.
  - The prefix is 7,776 and 8,178 characters, under the test's 9,000.
  - `house` on the asking house's own name, or the name in capitals, returns an error.
  - Widening `check`/`project` gives no new power. Nine verbs not open to the house (SEIZE, GRANT, TAX, INSPECT, BID, BRIBE, REPAIR, FOUND, VOTE) get the same answers and the same probe count (3) on old and new code. The narrowed schema was advice: the Desk never enforced it.
- **Claim 3, ruling 8** (run, on a background brain).
  - Three turns late: dropped, recorded (`late 3`, `dropped True`, `loop_dropped 1`), nothing carried out, no fallback, and the house asked again on the next turn.
  - Two turns late: carried out.
  - Without background, `_latest_turn` is never set, so late is always 0 (read).
  - Turn numbers restarting is not possible today: `spectate.brain()` keeps one brain per process, and the server never replaces its simulation (read).
- **Claim 4, affairs** (run). 0 differences from the single pass's functions over 4 turns, every house, both cities (relations compared without the rivals argument, which only reorders). At most 12 lines a subject, so the cap of 30 is not reached. Each line comes from functions keyed by the house's own name (read).
- **Tests tested** (run). These fail a test when put back: drop at two turns late, a dropped answer that falls back, a mark on every tool, the house's schema back in `check`, no affairs cap. The other five are findings 2 to 4.
- **Rule city** (run).
  - Golden unchanged.
  - Turn-log hashes are identical on old and new code (`default` s1601 `89c737ee…`, `cartagena_1600` s1700 `39dee5c9…`). A save and load at turn 8 gives the same hash, and so does `PYTHONHASHSEED=7`.
  - The largest unexplained money in a turn is 0.0.
  - The loop is off unless `CEREBRO_LOOP=tools`.
  - No change to `engine.run_turn`, `play_server.py` or `build_html`.

## Not checked
- **Whether Anthropic caches the shared tools across houses.** That needs a paid call. A cache mark caches nothing when the prefix is shorter than the model's minimum. On the models I know that minimum is 1,024 to 4,096 tokens, and these tools are about 2,000 tokens at 4 characters a token. I could not check the minimum for the default `claude-haiku-5-5` (no other host allowed). On the first paid call, read `cache_read_input_tokens` on the second house's first look.
- Lint (no ruff). The seven Flask tests here (they passed in the container).
- `compose.yaml` passes neither `CEREBRO_PRICE_WRITE` nor `CEREBRO_LOOP` into the container. It was like this before; in Docker the write price follows `CEREBRO_PRICE_IN`.

## Asks
- Does A31 (8) cover the single pass that stands in for a loop with no decision: drop it when late, or carry it out?
- In the live server the cast houses decide one after another on one thread. Each house's thinking adds to the lateness of the houses after it, so the last house of a large cast is the likeliest to be dropped. Is that acceptable, or should the live server wait for the brain (as the tests and the bake-off do)?

## Next
- None.

## State I left
- `_crew_scratch/tomas/` deleted.
- `logs/decisions.jsonl` in this worktree went from 392 to 951 lines. Thirteen of my test runs that include `test_loop_providers.py` added 43 lines each (finding 7). The file is git-ignored; I left it as it was.
- No GitHub writes. No `merge-tree`. The Docker container of `test_fast.py` removes itself.

## About my brief
- The brief says to read GitHub's check. A stacked pull request into a branch other than `main` has none, and the brief could say so: the gate must be run by hand.
