# c16-qa — the agent loop's L3 (#183) and "before L5" (#193), one review — 2026-12-23
**Status:** AMBER. Every claim held in the cases I tried, and the gate passes apart from the seven known Flask and `main` failures. Two of the new guards fail no test when they are taken out. `check` and `project` now send a bare order schema that a grammar-held local server would probably reduce to a verb alone. The server half of the loop has never run.
**Level:** 3 (asked: 3; `c1600/sim/config.py` and `c1600/server/run_record.py` set it). **Round:** 1 on this topic (L0 to L2 were `loop-tools`, rounds 1 to 7). **Took:** about 22 min of wall clock (07:06 to 07:28), the suites in the background.
**Looked at:** `git diff origin/loop-providers...origin/loop-before-l5` (21 files), the code at 1abd0e3 exported by `git archive` into my scratch folder, the base 506bc36 beside it. The worktree `c16-loop-before-l5` was not touched.

## Bottom line
L3 and #193 can be marked ready once two tests are added: one drives the real `submit` for ruling 8, and one keeps El Gobernador off the loop. Before the 100-turn run, if it plays the loop on the local server, run one frozen case through `check` with an order that has a good and a pct. Finding 1 says why. If the run plays the loop through `play_server`, also run a few turns of the server with `CEREBRO_LOOP=tools` first (finding 4). With `CEREBRO_LOOP` unset nothing changes, and I checked that byte for byte.

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions to `os.devnull`, journals into scratch; a fresh `--basetemp` under `<Projects>\_pytest_tmp\` for each pytest run. No model was called and no server was started.
- Gate on 1abd0e3. `tools/build_ontology.py --check`: up to date. `tools/golden.py`: "golden run unchanged". `ruff check .`: all passed. GitHub has no check on 1abd0e3 or 0c36bf6, because neither PR targets `main`.
- Full suite, one process (8 min 44 s): 1344 passed, 45 skipped, 7 failed. The 7 are the ones the caller listed: `test_live_run_1207` x3, `test_structure` x1 and `test_seat` x2 for want of Flask, and `test_seat_cards` x1, which also fails on the base 506bc36 (run).
- The same 118 test files in reverse order (6 min 1 s): the same 1344, 45 and 7.
- The three loop test files alone: 48 passed.
- Claim 1, single pass unchanged. The offline brain with a cast of 4 ran on old and new code: `cartagena_1600` seed 42 for 8 turns, and `default` seed 7 for 6 turns with `CEREBRO_LOOP=tools` and `PYTHONHASHSEED=7`. The hashes of every prompt, thought and turn log are identical between old and new (32 and 24 prompts).
- Loop plays on the scripted provider, 14 turns, a cast of 3, each house asked every turn, with PRICE, HIRE and an OFFER to another house (42 loop decisions each):
  - `cartagena_1600` seed 1700 and `default` seed 42: worst `flows.unexplained` 0.0.
  - Saved at turn 8; two loads played 3 more turns alike.
  - `cartagena_1600` seed 7 under `PYTHONHASHSEED` 1 and 999: the same turn-log and looks-row hashes.
- Probes:
  - The Anthropic request bodies for two houses.
  - A32 in the fix with 3 looks spent.
  - Ruling 8 on a real background brain, with the city moved on 0, 2 and 3 turns during the loop.
  - El Gobernador in the cast.
- Tests tested, by defects put back as pytest plugins over the three loop files:
  - the tool cache mark removed;
  - `drop_blank` made a no-op;
  - the own house dropped from `house`'s list;
  - a house's name added to a shared description;
  - the late limit made infinite;
  - cache writes zeroed.
  Each fails a test. Two defects pass: `submit` not updating `_latest_turn` (48 passed), and the Governor guard removed (all of `tests/agents`, 265 passed).
- `git merge-tree --write-tree origin/main origin/loop-before-l5` (a trial merge; it wrote loose objects and moved no branch): the one conflict is `studio/ontology.json`, which is generated.

## Findings
1. **`check` and `project` may lose every field but the verb on the local server** (read; CANNOT TELL until run). `c1600/brain/loop_tools.py:116` now gives each order in these two tools `{"type": "object", "properties": {"verb": ...}, "required": ["verb"]}`, with no `additionalProperties`. Before, it was the house's own strict order item, with every field. llama.cpp builds a grammar from a tool's parameters for the tool call. Its schema converter documents that a missing `additionalProperties` is taken as false. So `local` could only send `{"verb": "PRICE"}`: the gates refuse it for want of a good, and the look is spent with no error raised. Anthropic and xAI do not hold these tools to their schema. The tests use the script provider, and the 2026-12-22 local bake-off ran on code from before this change. Repro: on the local server, one frozen case whose house checks a PRICE, then read `calls[].args` in the looks row. Breaks: #193's claim that check and project are only made house-neutral. Direction: `"additionalProperties": true` on that item (it stays the same for every house), and one local proof.
2. **Ruling 8's test never drives the real `submit`** (run). `tests/agents/test_loop_brain.py:268` sets `brain._latest_turn` by hand. If the update at `c1600/brain/cerebro_cartagena.py:1898` is put back to the old `submit`, the 48 loop tests still pass. The feature itself works: on a background brain whose city moved on during the loop, a lag of 3 gave `late 3, dropped True, ended "dropped (3 turns late)"`, with no fallback; 2 and 0 were carried out. Direction: a test that submits a later turn while the loop is held, as `probe_late` did.
3. **No test keeps El Gobernador off the loop** (run). Without `not sp.get("_governor")` at `cerebro_cartagena.py:2339`, every test in `tests/agents` passes. As built the claim holds: with cast `[Casa Aguirre, El Gobernador]` and `governor_every=1`, only Casa Aguirre has looks rows. With the guard removed, El Gobernador decides through the loop. Direction: one assertion in a loop test with the Governor in the cast.
4. **The loop's server half is untested and has never run** (read). It is three pieces:
   - `c1600/server/play_server.py:811-815`: books and `on_looks` given to the brain.
   - `c1600/server/spectate.py:1433-1436`: the books written before `submit`.
   - `_latest_turn` on the background thread.

   No test reaches the first two without Flask, and none is in the change. The bake-offs ran through `tools/agent_trial.py`, not the server. `tools/full_run.ps1` does not set `CEREBRO_LOOP`. Direction: a few turns of `play_server --spectate` with `CEREBRO_LOOP=tools`, then check that `looks.jsonl` has rows. Do this before the 100-turn run if it plays the loop.
5. **`docs/project/DECISIONS.md:132` (A31) says "L0 to L3 built … The rest not built"** (read). #193 builds (8) and leaves the row as it was. The design note (`AGENT_LOOP_DESIGN.md`, "Before L5") says (8) is built, so the two disagree. Direction: add "(8) built on `loop-before-l5` (#193)" to the row.
6. **`_latest_turn` only rises** (read, low). `cerebro_cartagena.py:1898` takes the max. `spectate._wire` already handles a simulation replaced under the same brain (`test_live_run_1207`: "follows a new game"). If that ever happens with an earlier turn, every later loop answer is dropped as late, without an error. No route in `play_server` replaces the simulation today. Direction: reset it when the wired simulation changes.
7. **After `finish()` the brain keeps a closed store** (read, low). `run_record.py:282-283` closes the books and clears only the recorder's own reference; `_brain.books` still holds the closed store. `RunRecorder.looks` has no `_done` check. A decision still in flight at the end gets tool errors, and its line lands in `looks.jsonl` after `meta["files"]` was written. This is harmless today.

## Acknowledged
- K4: the cast and the order table are module state shared by the process. `loop_providers._strict_refused` is one more process-wide value of the same kind (it dates from L2).
- K6: the brain's memory, and now its `_latest_turn` and `_warned`, are not in a save.
- K10: `play_server.py` grows by 5 lines in the `__main__` block, with the reason given in place.

## Checked and sound
- **Claim 1, with `CEREBRO_LOOP` unset (run, and read for the server):**
  - The single pass is identical to the base, byte for byte.
  - The golden run is unchanged.
  - The single-pass Anthropic request carries no cache mark, so the new write price never applies to it.
  - `looks.jsonl` is written only through `on_looks`, which is set only when `wanted`.
  - The spectate write runs only when the brain has books.
- **Claim 2, A32 (3) and A31 (4) (run).** With 3 looks spent, a decision held a REPAY to the Obraje, a PRICE and an OFFER to the Obraje. The REPAY was checked and cost the last look. The OFFER was left unchecked and named in the note. The PRICE was checked free. The row reads `looks 4, probes 1`. `probes_in` counts an ACCEPT message by its number alone, an OFFER or SAY to a house, and not a SAY to no one. A rival's private figures come through `affairs`/`intel` only as what the house's own inquiries bought, which `AGENT_LOOP_DESIGN.md` allows (who sees what; §12, point 5).
- **Claim 3 (run).** Blank entries are dropped before the gates and after a fix. Without the drop, a test fails.
- **Claim 4 (read, and the tests).** A text decision goes through `checked()`. A budget halt ends with "budget", or keeps a decision it paid for, and the next house goes to the single pass.
- **Claim 5 (run).** For Casa Aguirre and the Obraje on the same turn, the tools up to and including the mark are byte-identical: about 7,800 characters. The mark sits on `project`, the last tool before `decide`; on `affairs` when there are no hooks; and stays there when strict is off. `decide` differs between the houses; the system text does not. The body has 3 breakpoints. The next turn gave the same definitions. The bodies allow a cross-house cache hit.
- **Claim 6 (run and read).** The cost formula is fresh = input − read − written, with written billed at `CACHE_WRITE_FACTOR` 1.25 × price_in. That is 0 for `local`, and `CEREBRO_PRICE_WRITE=0` is honoured. The late drop is checked in finding 2.
- **Documents (read).** These figures agree with the code: `CEREBRO_PRICE_WRITE` in `STATE.md`; `LOOP_ANSWER_MAX_TURNS_LATE` (2), `LOOP_AFFAIRS_LINES_MAX` (30) and `CACHE_WRITE_FACTOR` (1.25) in the design note. From `l3_play_loop/looks.jsonl` I re-counted 58 decisions, all ended by `decide`, 36 fixes, 29 of them for an empty SAY, 3.4 looks and about 42,000 input tokens a decision, 81% cached. The bake-offs' comparison pages show 467 loop calls with 0 errors (local) and 201 loop calls with 0 errors (Haiku).
- **Merges (read).** Against `loop-providers`, the merges changed only the status line and rows A31 and A32 of `DECISIONS.md`, and added `loop_brain` to the ontology. Nothing of main's (e9dc069) is lost.

## Not checked
- Whether Anthropic serves the shared tools from its cache: that needs a paid call. The shared prefix is about 2,000 tokens at 4 characters a token. If that is under the model's minimum cacheable length, the tools' mark caches nothing on its own, and no error says so.
- Anything on llama-server (finding 1) or in the live server (finding 4).
- The "135 orders passed and 2 refused" of the 30-turn play: `orders.jsonl` there has another layout, and I did not re-count it.

## Asks
- For the 100-turn run: is it on the loop (`CEREBRO_LOOP=tools`), and on which provider? Off, findings 1 and 4 do not touch it. On `local`, finding 1 comes first. On any provider through the server, finding 4 does.

## Next
- Next: Rafa - a few turns of `play_server --spectate` with `CEREBRO_LOOP=tools` (local server), then `looks.jsonl` and the `check` arguments in it (findings 1 and 4).
- Next: Danilo - A31's status cell against the design note's "Before L5" (finding 5).

## State I left
- I deleted `_crew_scratch/tomas/`, which held the two exported trees, the probes and the plugins, and my `_pytest_tmp/tomas_*` folders.
- This note is the only file I left, in `_crew_scratch/tomas-note/`, for the caller to file on the branch.
- The runs wrote `logs/` only inside the exported trees, which are gone.
- `git merge-tree` left loose objects in the main clone.
- The main checkout still has its `.vscode/` (not mine). I did not open other sessions' worktrees except to read `c16-loop-l3/scriptoutputs/`.

## About my brief
- The guide forbids `worktree add` and the caller offered one. I used `git archive` into scratch, which the guide allows.
- The guide says notes go in `docs/archive/reviews/`, but on a branch that belongs to another session I cannot write there without touching its working tree. The note is handed back instead.
