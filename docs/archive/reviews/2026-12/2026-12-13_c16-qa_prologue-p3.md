# c16-qa — branch prologue-p3 (the prologue of 1585 and the reset to 1586) — 2026-12-13
**Status:** AMBER — every claim held in every case tried, but one guard in the slow clock has no test, the turn log's `prologue.stores` shows a price the market never closed at, and nothing in the engine stops a prologue world at the eve.
**Looked at:** commit 0e3600e on `prologue-p3` (one commit on main d768dd9), in its worktree; working tree clean.

## Bottom line
The reset (ruling N4) is exact. It held in separate processes, on both rosters, on five seeds, with a cast giving 20 orders in the prologue, with `n_merchants`, with other `PYTHONHASHSEED`s, after a skip at P8 and with the prologue world garbage-collected. A normal run is the same as on main, turn log for turn log. Before the pull request, add a test for the marriage and probanza guard, then decide what `turn_log["prologue"]["stores"]` should report (finding 2) and where turns past P10 are refused (finding 3). The three suite failures also happen on main and come from this laptop's Python 3.9, not from the branch.

## What I ran
Interpreter: the one the caller named (Python 3.9.13). `PYTHONUTF8=1`. Probes ran under `clean_room`-style setup (cast set by hand, order table cleared, decisions file sent to `os.devnull`). Main was exported with `git archive d768dd9` into my scratch folder.
- `tools/build_ontology.py --check`: up to date (10 s).
- Full suite: **3 failed, 594 passed** in 18 min 39 s. The failures are `test_substitution.py` ×2 and `test_worldstate.py::test_golden_run_has_not_moved`.
- `tests/test_prologue.py` alone: 12 passed (10 s).
- `tools/golden.py` on the branch and on main d768dd9: the same 9 figures moved, the same output byte for byte. The two substitution tests fail on main too, with the same values (3.55e-15 and 4.44e-15 where 0.0 is expected).
- Why these three fail here (hypothesis tested): Python 3.12 changed `sum()` of floats to a compensated sum. On main I loaded a plugin that swaps `builtins.sum` for `math.fsum` on floats. Both substitution tests then pass, and the golden run moves only 2 figures instead of 9 (scripted run, `log.agents` +74 chars, +1 leaf). This supports "an environment difference, not the branch". It is not proof: I did not run 3.12.
- Normal run, branch against main: 14 turns each, with a hash of every turn log, in 5 configurations. The configurations: default/1700; cartagena_1600/42 with THIRDS; cartagena_1600/42 with THIRDS+SAME; cartagena_1600/1700 with a cast and orders; default/3 with THIRDS+SAME, a cast, orders and `n_merchants=2`. All identical. I checked that the probe really imported main's tree.
- Reset identity, each world in its own process: a direct 1586 start against `Prologue` → `finish()`, 6 to 12 turns after. Cases: cartagena_1600 seeds 1700, 42, 5 and 99; default seed 7; 5,000 added to every house; cast (A, B) with 20 orders through the gates (all accepted: guilds, PRICE, HIRE, STOCK, SPY, GIFT, STAND, TAX, TARIFF); a skip at P8; `del p; gc.collect()`; `n_merchants=3`; `PYTHONHASHSEED` 0 and 123. All identical. Also a prologue followed by a direct world in one process: identical.
- A prologue world and a normal world advanced turn by turn in turns, in one process: each is identical to its run alone.
- Prologue determinism: 10 turns × 3 seeds under `PYTHONHASHSEED` 0, 1 and 4242: identical.
- Save at P5, load, run 5 turns: identical to the uninterrupted prologue.
- Price rise: 5 seeds × 2 rosters (200 rises). None lowered a price or left it flat. The highest price before a rise was 0.68 of the ceiling. Largest unexplained money in any prologue turn: 0.0 (seeds 1700 and 42).
- Defects put back in memory with a pytest plugin (`-p mutplug`), against `tests/test_prologue.py`. The suite failed when each of these was put back: the calendar guard, the growth guard, ageing, interest, the price clamp, the 1586 start applied in a prologue, cash surviving `finish()`, no refusal at start, a rise on every turn, and `finish()` handing back the old world. It did **not** fail with the marriage/probanza guard removed (finding 1).
- The suite with the test files in reverse order (finished after the note was first filed): **3 failed, 594 passed** in 30 min 23 s, the same three tests. Nothing depends on order.

## Findings
1. **The yearly marriage and probanza guard has no test** (run). `c1600/sim/engine.py:1867` (`... == 0 and not self.slow_clock_held`). With the guard removed in memory (`MUT=marriages`), all 12 tests in `tests/test_prologue.py` pass. The guard does change the run: on cartagena_1600, seeds 1700, 42 and 7, the prologue's turn logs differ from P4 on (P4 and P8 are year ends). This breaks the house rule that a held clock is tested for each part, and the brief's claim 2 is covered for four of its five parts. Direction: in `test_the_slow_clock_is_held`, check that no rule-house marriage offer or probanza starts in the prologue.
2. **`turn_log["prologue"]["stores"]` reports the raised price before the market, not the price the turn closed at** (run). `c1600/systems/prologo.py:87-92`. Cartagena_1600, seed 1700, P4: `stores.salted_fish` = 11.23, while `market.salted_fish` for the same turn = 7.44. At P8: 6.50 against 7.81. At P9, grain: 1.87 against 1.67. A view or a briefing that reads `stores` as the price of the day shows a price nobody traded at, sometimes above the real one and sometimes below. The PROLOGUE doc says the key holds "stores raised" and does not say which price. Direction: report the turn's closing price for the stores (or the factor applied), or name the field as the posted price before the market. Next: Walter.
3. **Nothing in the engine stops a prologue world at the eve, and a saved prologue cannot be turned back into a `Prologue`** (run). The P10 limit is only in `Prologue.run_turn` (`c1600/sim/prologue.py:62-66`). A world from `SimEngine.load` of a prologue save, or a direct `SimEngine(prologue=True)`, runs turns 11 to 16 and beyond with `prologue.date` = "", the slow clock held, `people.year` 0 and no error. `Prologue` has no load path either, so a host that resumes from a save has only the bare world, and the guard is gone. `RECORD_SAVE_EVERY` is 10, so the run record would save exactly at P10. No host opens with a prologue yet (stated), so nothing is corrupted today; it becomes real in P4/P5. Reproduction: `p = Prologue(seed=1700)`, 5 turns, `p.sim.save(f)`, `q = SimEngine.load(f)`, then 11 calls to `q.run_turn()`. Direction: refuse past `PROLOGUE_TURNS` in the engine (or in `prologo.step`), or give `Prologue` a way to wrap a loaded world. Next: Sofia (save file).
4. **N12's "carried out" cell names one exception; there are more** (read and run). `docs/project/DECISIONS.md` N12 says the slow clock is "built ... except Cabildo elections". Ruling 12 names office terms. In the prologue the Governor's residencia term also counts on: `sim.residencia.rows` is 10 of its 12-turn term after P10 (seed 1700). Cabildo grants with a term also lapse. Neither reaches Act I, because of the reset, so this is a wording point. Also read, not run: `events.calendar_outlook` would still tell a briefing written in the prologue that Holy Week is coming, which it is not. The brain does not run in a prologue yet (stated). Direction: write the exception as "office terms (Cabildo elections, the residencia term, grants)", or hold them.

## Acknowledged
- K4: after a prologue with a cast, 7 to 11 entries stay in `agent_actions._overrides`, keyed by `id()` of the old world's buildings. In every case tried (including after `gc.collect()`), the 1586 world was identical to a direct start. The two worlds of a prologue are two worlds with a cast in one process, which is the edge of K4's limit.
- K10: `engine.run_turn` grows by about one line net (the people tick moved out into `_age_the_people`, three inline guards, one call to `prologo.step`). The reason is given.
- Stated by the author and not raised again: Q11 (two elections, at P5 and P9: confirmed by run), Q12 (58,937 → 61,200: confirmed), Q13 (salted fish 6.71 → 10.70 at P3 with no news: confirmed), no host, the brain not reading `lived_through_fire`, rumours not in the intel book.

## Checked and sound
- Claim 1: on main and the branch, the turn logs are identical in 5 configurations, there is no `prologue` key, and the golden output is identical.
- Claim 2: no rescate is set and no building is burned in a prologue. The ageing, Holy Week and fleet, growth and interest guards each work and each has a test that fails without it.
- Claim 3: dates, news, the certain flags and the rise through the clamp are correct. Unexplained money stays at 0.0.
- Claim 4: it refuses to start without both 1586 flags and refuses turns past P10 or after `finish()`. `finish()` is idempotent, may be called early and sets both attributes. The reset is exact (see above).
- Claim 5: a saved prologue stays a prologue, and a resumed prologue matches an uninterrupted one.
- Layers: `c1600.sim.prologue` falls to "run" through the `c1600.sim` prefix and imports the engine (run) and `prologo` (world). The ontology check passes.
- Documents: the PROLOGUE §9 figures (58,937; 61,200; purses of 1,200 and 2,400; 6.7 → 10.7; elections at P5 and P9) and the dates match the code.

## Not checked
- Python 3.12. CI's interpreter was not run, so the 3.9 explanation is supported, not proven. A Docker image with 3.12 may exist on this machine; the caller did not name it.
- Rosters with a player added (`add_player`). `Prologue` has no player concept yet.

## Asks
- Should `prologue.stores` carry the posted price before the market (as now) or the turn's closing price?
- Should the residencia term and the Cabildo's grant terms be held in the prologue (ruling 12, "office terms"), or is the reset enough?

## Next
- Next: Walter - trace `turn_log["prologue"]["stores"]` against `turn_log["market"]` for the same goods and turn.
- Next: Sofia - a prologue save loaded by a host: the P10 limit is lost (finding 3).
- Next: Danilo - `turn_log_keys` in `studio/ontology.json` lists only keys written in `engine.py`, so `prologue` (like `rescate` and `muralla`) is missing.

## State I left
- Scratch folder `_crew_scratch/tomas/` deleted once the reverse-order run ended.
- The test runs wrote to the worktree's `logs/` (git-ignored). Probes sent decisions to `os.devnull`.
- A stray background shell from a mistyped command may still be waiting; it writes nothing.
- No files of others seen.

## About my brief
- The brief's interpreter rule and the memory note disagree: the memory says to use the 3.12 Docker image for tests and the golden run. When the golden run is known to differ on 3.9, the brief should name the interpreter that CI uses.
