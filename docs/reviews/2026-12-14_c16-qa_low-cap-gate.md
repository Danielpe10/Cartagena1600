# c16-qa — the low-cap gate on bread (branch `low-cap-gate`) — 2026-12-14
**Status:** AMBER — the gate does what the ruling says in every case tried, and the council's own work and the rule city are untouched, but three in-memory mutants survive the new test: one lets a cast councillor hold bread at 16.80 instead of 17.29.
**Looked at:** commit dc19f11 on `low-cap-gate` (two commits over origin/main 657a467); working tree clean apart from this note.

## Bottom line
The route from my fourth pass is closed. On the old code, one cast councillor who refiles `TASA bread 14.00` held bread under 17.29 for 26 of 40 turns (seed 1700) and 11 of 40 (seed 42). On this branch the same probe gives 0 turns. The council still renews its own cap, held at 18.20, 18.19, 17.30 or 17.29. No rule house hits the new gate in eight rule runs, and the golden run is unchanged. Before merging, tighten the test so it pins the floor (17.29) and the price it reads (the last quote, not the peak).

## What I ran
All runs used the Docker image `cartagena-game:latest` (Python 3.12), the worktree mounted, `PYTHONDONTWRITEBYTECODE=1` and decisions sent to `os.devnull`. Scenario `cartagena_1600` throughout. About 25 minutes in all.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: "golden run unchanged".
- `tests/test_cabildo.py`: 24 passed (about 31 s). The same 24 tests in reverse order: 24 passed. The new test alone, with `PYTHONHASHSEED=7`: passed. I did not run the full suite (the caller's instruction).
- **Gate probe.** Seed 1700, 3 turns, three cast councillors seated by hand as the test does. Bread was quoted 20, 28.00 and 28.01. I filed `14.00`, `14`, `14 pesos`, 17.28, 17.284, 17.285, 17.2851, 17.29, 18.19 and 18.2, as text and as a typed order (`apply_order`), and through `preview`.
- **Replay of the fourth pass, new code against origin/main** (from `git archive` into my scratch folder). Seeds 1700 and 42, 40 turns. Casa Aguirre is the only cast house and is put back in a seat after each election. He files `TASA bread 14.00` whenever he has no open motion. A variant sets the bread quote to 28.5 once at turn 8, before he files.
- **Rule runs.** Seeds 1700 and 42, each with the 1600 start and with `START_1586_THIRDS`, 40 turns, no cast. A spy on `_cabildo` recorded every TASA and every refusal by the new gate.
- **Renewal probe.** Seed 1700, 7 turns. A held bread cap of 18.2, 18.19, 17.30, 17.29 or 17.28, two turns from its end, quoted 20 for the last four turns. Then `cabildo_step`.
- **Menu probe.** Each house with buildings seated alone, in both rosters (`cartagena_1600` and `default`), bread quoted 20. I read every TASA in `options` and `orders_open`.
- **Mutants.** A pytest plugin rewrote `agent_actions._cabildo` in memory (10 mutants), run over `tests/test_cabildo.py`.

## Findings
1. **(run) Three mutants of the gate pass every test in `tests/test_cabildo.py`.** The gate is at `c1600/orders/agent_actions.py:3238-3247`; the test is at `tests/test_cabildo.py:667-680`.
   - **M9:** `act["amount"] < own - 0.005` loosened to `< own - 0.5`. A cast councillor can then file and refile 16.80 while bread is under the trigger: a cap under the council's own for a whole run, which is the route the ruling closes. The test files only 14.00 (refused) and 17.29 (allowed), so any floor between them passes.
   - **M2:** `_market_price` replaced by `_peak_price`. The gate then stays open for four turns after one spike past 28.
   - **M1:** `<= trigger` changed to `< trigger`, so a quote of exactly 28.00 is let through.

   Seven mutants were caught: the block removed, BINDS dropped, the gate applied to every good, `and` changed to `or`, the trigger read as AT, a strict floor, and the wrong gate name.
   Reproduce: patch `_cabildo` from a `-p` plugin that rewrites its source as above, then run `pytest tests/test_cabildo.py -p no:cacheprovider`. All 24 tests pass under each of the three.
   Breaks: "a new verb or gate has a test for each gate", here a gate whose limit is not pinned.
   Direction: file just under the floor (17.28) and just over it (17.29) with bread under the trigger, and add one turn earlier in the log quoted past 28 while the last quote is under it.

## Acknowledged
- None met. Outside this change: `orders_open` still raises `AttributeError` in `partners` for a Merchant (agent_actions.py:2328), on origin/main as well. This is already in `2026-12-04_c16-qa_human-seat.md` and `2026-12-08_c16-qa_rebuild-quote.md`.

## Checked and sound
- **The fourth-pass route is closed (run).** With bread quoted 20, every filing under 17.285 is refused, gate "rate", with the floor and the trigger named. This holds for text, typed orders and preview (preview reports "refused", as it does for every gate). With bread quoted at exactly 28.00 it is still refused; at 28.01 it is allowed. A filing of 17.285 or 17.2851 passes and is stored as 17.29, so no cap under 17.29 can be put in force while bread is under the trigger.
- **Replay (run).**
  - New code: the 14.00 filings were refused 34 of 36 times (seed 1700) and 35 of 35 (seed 42).
  - Bread was never capped under 17.29, against 26 and 11 turns on origin/main.
  - Past the trigger he can still file 14.00: once naturally at turn 16 on seed 1700 (quote 28.8), and once at turn 8 in the spike variant. Neither was carried by the rule councillors. The council's own 18.2 followed.
  - While a cap at 14 was in force on origin/main, the quote stayed between 8.8 and 16.0, so refiling past the trigger cannot keep a low cap alive.
  - Unexplained money was at most 0.000 in every run.
- **The council's renewal (run).** `cabildo_step` refiles a held cap of 18.2, 18.19, 17.30 and 17.29 through the gate. It leaves 17.28 alone, as before: a cap under the council's own is left to its mover.
- **Rule runs (run).** No refusal by the new gate in any of the four runs.
  - The rule houses filed 4, 2, 3 and 9 TASA motions, all allowed.
  - On seed 42 with the 1586 start the council moved and renewed bread at 18.2 four times, so bread was capped for 25 turns.
  - No house in either roster uses bread as an input, so the input tasa at 1.10 times the usual price never reaches this gate.
- **The menu (run).** No house in either roster is offered a TASA on bread. Read: the menu's example is the first good a house buys, at 1.10 times the usual price. If a house ever bought bread, the menu would offer 15.40, which this gate refuses under the trigger. Today that is latent only.
- **Documents.** The figures in A27, `POLITICS_DESIGN.md` and the journal entry agree with the code (17.29, 0.95, 28.00, no new constant). "Golden unchanged" holds. The journal entry's "38 or 39 turns of 40" is my fourth pass's figure, from a probe that kept the councillor seated by hand. "Held bread there for a run" in `POLITICS_DESIGN.md` and in the code comment describes that probe, not a live game.
- The gate adds no state outside the engine. It reads only the last quote and config, and draws no random number.

## Not checked
- The full suite (the caller's instruction), and seeds other than 1700 and 42.
- The scorecard `scriptoutputs/eval_econ_bread-brake.md` (six seeds, 200 turns) was not re-run. Its "does not move" follows by reading, since no rule house files under 17.29, and from the four rule runs above.
- A live or paid run, and how a model reads the new refusal message.

## Asks
- None new.

## Next
- None.

## State I left
- `_crew_scratch/tomas/` (probes, the export of origin/main, the mutant plugin, run output) is deleted. `_crew_scratch/` itself was created by me with `mkdir -p` and is left empty (git-ignored).
- My containers (`tomas-*`) ran with `--rm` and have exited. Seen and left: `condescending_lamarr`, a container I did not start.
- `git status` in the worktree shows only this note.

## About my brief
- Nothing wrong.
