# c16-qa — branch `abasto-brake`: re-check of the bread brake after the RED — 2026-12-14
**Status:** RED — a cast councillor, the baker himself included, can pass a "cap" on bread at its ceiling (49) while bread is dear. The rule council then renews that cap every term while the baker sells at 49, and the real brake is never moved. That is the case the brake was built for (a baker at 49), and ruling A27 asks for the opposite.
**Looked at:** commit ef405a0 on `abasto-brake` (7 commits over `origin/main` e978236). Working tree clean apart from this note and my scratch folder.

## Bottom line
The rework fixes most of what the first note found. The ransom test passes, the gate is green, the golden run holds, the scorecard figures match their files, and the baker trial reproduces. Six of the eight mutants I tried are caught by the new tests.

Three things before the PR:
1. The brake can be pre-empted. A cast house moves a cap at the ceiling, or at any figure, and the council renews whatever cap is in force (`cap = book.tasas.get(good, ...)`). It should renew only its own brake.
2. A cast councillor who keeps one motion open at every step keeps the brake away for good.
3. A model Governor is not told of a renewal, and the renewal is enacted at the next step. He cannot veto it "when he next decides", though the journal and the code comment say he can.

The documents need four corrections (findings 6-9).

## What I ran
Interpreter: Python 3.12 in the Docker image the caller named, for everything that imports the game. Old code: `origin/main` (e978236), exported with `git archive` into my scratch folder and run on the same interpreter.
- Gate: `tools/build_ontology.py --check` up to date; `ruff check .` clean; `tools/golden.py` "golden run unchanged".
- Full suite as CI runs it (`pytest tests -q`, slow tests included): **589 passed, 1 skipped** in 40 min 05 s. That is the author's figure.
- The four changed test files (63 tests) with node ids in reverse order and `PYTHONHASHSEED=123`: 63 passed in 129 s.
- Mutants (each loaded in memory as a `-p` plugin, against the three new or changed tests):
  - Caught: `tried` counting any mover; `_abasto` without `cap <= held`; the brake at `CABILDO_RULE_TASA_TRIGGER` instead of `CABILDO_ABASTO_TRIGGER`; the PRICE gate's old `abs(pct) >= 0.5`; the wake on a `price_bound` refusal; the Governor woken by a renewal.
  - **Survive:** `_abasto` judging "binds" by the last quote instead of `_peak_price`; the renewal (`gouged`) by the last quote. See finding 5.
- Rule city, 100 turns, `cartagena_1600`, seeds 1700, 42, 7 and 123, head against main, with the 1586 start off (as the golden run) and on (as the scorecard): 16 runs.
- Probes in a world of seed 1700 after 3 turns (the fixture of `test_cabildo.py`), with seats set by hand. Covered: a sham cap at the ceiling and at the usual price, the baker as mover, the baker as most honoured councillor, an open motion at every step, a cast Governor and a renewal, and an election in the renewal window.
- Bread trades against the quote under a cap: seed 123, 1586 start, 24 turns.
- Determinism with the cap in force: seed 123, 1586 start, 30 turns. Whole turn-log hashes under `PYTHONHASHSEED` 0 and 123, and with a save and load at turn 14.
- A scripted cast of three (Casa Aguirre, Compañía de Algodón, Taller Moreau) that orders `PRICE <main good> -10%` at every decision. Seed 1700, 40 turns, through `Cerebro.submit` with a scripted provider. Head against main.
- The baker trial (the caller's script, re-typed in my scratch folder to print the journal's columns), brake on and off.
- The worst-case briefing (`test_sim.py::test_the_briefing_with_every_list_full_stays_inside_its_budget`), measured by setting the budget to 1 so the test prints its figure: ~8,961 tokens of 9,000 as the test stands, and ~8,988 with `price_bound` forced to the floor for every house and a good's name longer than any real one. It fits, with 12 tokens left. The constant's comment (`cerebro_cartagena.py:1240`) still says 8,911.

## The earlier findings (docs/archive/reviews/2026-12/2026-12-13_c16-qa_abasto-brake-and-recheck.md, job 2)
1. **Fixed (run).** `test_rescate.py::test_no_house_fails_because_of_the_ransom` passes for both seeds in the full suite. Why La Casa Flamenca's path moved under the grain cap was not traced; with grain off the brake, that no longer matters.
2. **Fixed as asked; see new finding 1 (run).** While a cap is held and binds, a neutral councillor no longer agrees to a higher one. The test checks it (`test_cabildo.py:589-592`), and the mutant that removes the guard fails it. The direction also asked for "cap < plaza price" when no cap is held. That half was not built, and new finding 1 goes through it.
3. **Fixed (run).** A cast councillor's failed bread motion no longer stays the council, and the mutant fails the test. A sibling route remains: an open motion. See new finding 2.
4. **Fixed for the wake (run); the cost moved to the repair, as the journal says.** In the scripted cast that cuts at every decision, decisions were 47 on main and 47 on the head, with the same wake reasons. The head adds 15 same-turn repair calls (62 calls against 47, +32%): every one of the 15 refusals at the floor bought one. The journal states that the repair remains. Direction, if wanted: treat a `price_bound` refusal as `_warned` does a warning, so that it is shown once and buys no second repair.
5. **Fixed for the call (run); but see new finding 3.** `politics_news` no longer wakes the Governor for a renewal at the same cap. It still wakes him for a new cap, for a different amount and for a BREAK, and the mutant fails the test.
6. **Changed, open; Daniel's to rule (run).** The brake is now on bread alone, and "binds" is judged by the dearest quote of the last four turns. The quote is not a trade price. Under a cap of 18.20 on seed 123 (1586 start), the quote read 49.00 at turns 11, 12, 19 and 20, with **no bread traded**. Every bread trade in turns 13-24 was at 18.20. So the cap is renewed while supply is short, as the journal puts it to Daniel. A renewal can also stand on a peak four turns old. On seed 7 (1586 start) the renewal filed at turn 48 stood on turn 44's 21, after bread had read 11, 9 and 8, and kept a non-binding cap to turn 57. That cap is harmless while the price is under it.

   | 100 turns, head | bread capped (turns) | bread maker's cash, head / main | hands | houses failed, head / main |
   |---|---|---|---|---|
   | 1700, start off | 8 (19-26) | 6,732 / 6,756 | 6 / 6 | 1 / 1 |
   | 42, start off | 0 | 8,183 / 8,183 | 6 / 6 | 0 / 0 |
   | 7, start off | 0 | 7,876 / 7,876 | 6 / 6 | 0 / 0 |
   | 123, start off | 8 (59-66) | 7,324 / 8,014 | 6 / 6 | 1 / 1 |
   | 1700, 1586 start | 0 | 7,035 / 7,035 | 6 / 6 | 0 / 0 |
   | 42, 1586 start | 45 (three spells) | 10,891 / 6,779 | 20 / 6 | 0 / 1 |
   | 7, 1586 start | 43 (15-57) | 9,575 / 8,775 | 13 / 13 | 1 / 1 |
   | 123, 1586 start | 30 (11-40) | 15,889 / 14,520 | 27 / 27 | 1 / 1 |

   There is one bread maker (Panadería La Hogaza) in every run. No renewal ran without end: the longest spell was 43 turns. The baker is not hurt in the rule city; he is better off on three of the four seeds where the cap ran. All hands in the city at turn 100 move more than the bread maker's: 1700 start off 486 against 542, 123 on the 1586 start 506 against 605, 42 on the 1586 start 678 against 670. That is one turn's figure in diverged runs, and I do not draw a cause from it.
7. **Partly fixed, still open (read).** `house_memory.py:568-574` now names the good. The memory still follows the main good only, so `lesson_support` (`:457-461`) judges a CUT lesson by the main good's bound, whatever good the lesson is about. A house refused on another good learns it from its orders tab, which carries the refusal whole, at its next decision. The house is not left unknowing.
8. **Fixed for PRICE (run).** `PRICE clothing -0.4%` at the floor is refused, and the mutant fails the test. A cut at the ceiling and a raise at the floor still pass. DUMP is left alone, as the journal says (the aside of the first note, Walter's to trace).
9. **Changed (read): the new docstring is false.** See new finding 7.

## New findings (most serious first)
1. **RED, run. The council renews a cast house's cap at the ceiling, and the brake never moves.**
   - The cause is in `agent_actions.py`:
     - `:3401`: with no cap held, `_abasto` agrees to any cap >= the usual price once bread is above 1.3x, the ceiling included.
     - `:3523`: the brake is moved only if `g not in book.tasas or ending(g)`.
     - `:3525`: the renewal is moved at `book.tasas.get(good, ...)`, whatever cap is in force.
   - Probe (seed 1700 after 3 turns; seats: the baker, cast, plus six rule houses that neither make nor use bread; bread quoted at 1.4x):
     - The baker moves `TASA bread 49.00`. It is carried and enacted, `{'bread': 49.0}`.
     - With bread quoted at 49, the rule councillor Cacao del Orinoco moves `TASA bread 49.0` at turns 26, 33 and 40. Each is enacted, and at turn 44 the tasa is still 49.0.
     - No 18.20 motion is ever moved.
     - The same happens when the sham is moved by another cast councillor (Casa Aguirre), and with bread at 2.5x during the sham's first term.
   - Reproduce:
     - `e.cabildo.seats = {...}`, `aa.PERSISTENT_HOUSES = {baker}`.
     - Set `e.log[-4:]` bread to `14*1.4`, then `aa.apply(e, baker, "TASA bread 49.00", 20)`.
     - Run `aa.cabildo_step(e, t)` for t = 20, 21.
     - Set the four logs' bread to 49 and run `cabildo_step` for t = 22..44.
   - The same route renews a cap at the usual price (14.00) without end while bread sells at 14, so a rival of the baker can fix bread at its usual price.
   - Ruling A27 asks for a brake on a necessity's price. Here the council's own renewal keeps the gouger's shield in force. On the branch before the rework, the renewal would have replaced such a cap with the council's own (read, 2a79bd7: it was moved at `base x CABILDO_RULE_TASA_AT`).
   - Direction: the council renews only its own brake (renew at `min(held, base x CABILDO_ABASTO_AT)`, or move the brake when the held cap is above it), and agrees to a new cap only below the plaza's price.
2. **AMBER, run. A cast councillor with a motion open at every step keeps the brake away.**
   - `agent_actions.py:3509`: the abasto runs only `if not book.open_motions()`.
   - Probe: the same seats, Casa Aguirre cast, bread at the ceiling, elections switched off in the probe. Casa Aguirre files `NOMINATE <baker>` each turn, and the motion fails at the same step.
   - Result: 16 turns, no bread motion, no tasa.
   - This needs a decision each turn, so it costs the councillor calls. It is the same hole as finding 3 of the first note, by another door.
   - Direction: let the council's abasto be moved whatever a cast councillor has open (one open motion per councillor already holds), or let only rule motions stand in its way.
3. **AMBER, run. A renewal is enacted before a model Governor can veto it; two documents say otherwise.**
   - `cerebro_cartagena.py:833-838` (no wake) and `agent_actions.py:3431-3435`: a passed motion is enacted at the next step unless a rule Governor vetoes it.
   - Probe, Governor cast: renewal #2 was carried at turn 28 and `politics_news` gave him nothing. At turn 29 it was enacted. His `VETO 2` then answered "el Cabildo no ha aprobado una moción #2 pendiente".
   - These say he can still veto: the code comment at `:834`, `ECONOMY_JOURNAL.md:346` ("It takes effect unless he vetoes it when he next decides") and `POLITICS_DESIGN.md:213`.
   - Today a model Governor can never refuse a renewal unless something else wakes him that turn.
   - Direction: keep a renewal "passed" until his next decision, or say in the documents that a renewal is his only to refuse when it is first carried.
4. **AMBER, run. An election in the renewal window lets the cap lapse for a term.**
   - `cabildo.py:132-135`: an open motion falls when its mover loses his seat.
   - `agent_actions.py:3527`: the fallen motion is still "tried" for `CABILDO_TERM` turns.
   - Probe: the renewal was moved at turn 24, and the election at 25 unseated its mover. The motion lapsed. The tasa ended at 27, and bread was uncapped at 27, 28 and 29 with the baker at the ceiling. The brake was moved again at 28 and was in force at 30.
   - Elections fall every 4 turns and a renewal every 7, so the eve of an election meets the renewal turn about one renewal in four. The lapse needs the mover to lose his seat as well.
   - Direction: do not count a lapsed motion as tried.
5. **AMBER, run. `_peak_price`, the fix for the dip, has no test.**
   - Both mutants that judge "binds" by the last quote (`_abasto` at `:3400`, `gouged` at `:3520`) pass every new test.
   - The bread test writes only `e.log[-1]`, so the peak over four logs is never exercised.
   - Direction: a test where the last quote dips under 0.95 of the cap and an earlier one does not.
6. **AMBER, read plus run. The journal's golden-run sentence is reversed.**
   - `ECONOMY_JOURNAL.md:381` says "seed 42 moves; seed 1700 does not".
   - Against main (`git show origin/main:tests/golden/rule_city.json`), seed 42's figures on the head are identical to main's: workers 352, money 83,923.80. Seed 1700's moved: workers 327 → 344, money stock 90,136.86 → 90,932.03.
   - The golden run has the 1586 start off. There bread passes twice its usual price at turn 17 on seed 1700 and is capped turns 19-26.
   - "Seed 1700 is untouched" (`:363`) is true of the scorecard's 1586 start only.
   - Direction: correct the sentence and say which start each statement is about.
7. **AMBER, read. The corrected `price_bounds` docstring names a test that does not exist.**
   - `resources.py:1099-1100` says "a test holds the two equal". No test compares `Market._PRICE_CEIL_MULT` or `_clamp_price` with `price_bounds`: I grepped `tests/` for `clamp`, `PRICE_CEIL` and `price_bounds`.
   - `test_agent_behaviour.py:242` compares `price_bounds` with `aa._price_bounds`, which calls it.
   - Direction: write that test, or drop the clause.
8. **AMBER, read plus run. "The plaza sold" is the quote, not a sale.**
   - These say "sold": the `_peak_price` docstring (`agent_actions.py:3380`, "The dearest the plaza sold a good"), `ECONOMY_JOURNAL.md:343` ("if the plaza sold at 0.95 of the cap") and `POLITICS_DESIGN.md:213`.
   - All three are the quote, which reads 49 under a cap of 18.20 with no trade (earlier finding 6).
   - Direction: say "quoted". Whether the quote is the right figure is in Asks.
9. **AMBER (small), read. The comments name the wrong constant for the cap.**
   - `cabildo.py:52` says "The cap is the usual price x CABILDO_RULE_TASA_TRIGGER", and `agent_actions.py:3515-3516` says the same.
   - The code uses `CABILDO_ABASTO_AT` (`:3525`). Both are 1.3 today, so the comments go false as soon as either moves.
   - `:3515`'s "which the rule-driven city seldom reaches" holds for the 1600 start: 2 of 4 seeds, 8 turns each. With the 1586 start, bread is capped 30-45 turns of 100 on 3 of 4 seeds.

## Acknowledged
K4 (the cast and the order table are module state; I reset them in every probe). K5 (the golden run does not reach the 1586 start or the `default` roster; I ran the 1586 start by hand).

## Checked and sound
- **Money:** the largest unexplained figure was 0.0 in all 16 rule runs, the baker trials and the determinism runs.
- **Determinism with a cap in force:** seed 123, 1586 start, 30 turns. The turn-log hashes were identical under `PYTHONHASHSEED` 0 and 123, and with a save and load at turn 14. `_peak_price` reads `sim.log`, and the save keeps it.
- **The baker as the most honoured councillor:** the mover is the next councillor, Cacao del Orinoco, never the baker.
- **The baker trial reproduces the journal's figures.**
  - Brake on: mean 19.4 from turn 20, dearest 33.0, 45 turns capped, the baker's cash 9,780, people 8,489.
  - Brake off: 43.9 (the journal has 44.0; I averaged turns 20-60, which may differ by one turn), 49.0, 0 turns capped, 22,674, 8,120.
  - Emptying `CABILDO_ABASTO_GOODS` does turn the brake off.
- **The scorecard table** (`ECONOMY_JOURNAL.md:365-376`, and evidence 4) matches `eval_econ_bread-brake.md`, `eval_econ_bread-brake-2.0.md` and `eval_econ_main-d768dd9.md` on every figure. That includes the failures at 200 turns, summed from the per-seed rows: 19, 18 and 18.
  - Main's bread peaks on the 1586 start within 100 turns are 46.92, 47.56 and 49.00 on seeds 42, 7 and 123, as the journal says.
- **The typed path records `lack`, so the no-wake works through `submit`.** A cast answer in the text format (`cerebro_cartagena.py:2152`) records no `lack`, and its refusal at a bound still wakes. That path is not the live default.
- **The briefing budget** holds with the new line forced (above). The next line added to a briefing has almost no room.
- **Cast votes:** `_rule_aye` still lets a councillor who makes bread vote nay, and lets users vote aye.

## Not checked
- The first version's "raising the trigger to 2.0 for all five still capped grain 58 turns" (journal evidence 3): no file holds it, and I did not rebuild that variant.
- A live or paid run (not allowed). The page-driven stream's timing for finding 3: whether a Governor's background call can land between the carry and the next step depends on latency.
- The `default` roster: I ran only `cartagena_1600`.

## Asks
- Should the council's renewal keep any cap in force, or only its own brake at 1.3x? The options are to renew its own only (my reading of A27), or to renew whatever binds.
- Should a renewal stay before a model Governor until he decides? The options are to hold it in "passed" until he next decides (it costs no call), or to let renewals pass him by.
- Should "binds" read trades, or the quote? Trades show whether the cap holds the price. The quote also shows unmet demand at the cap.

## Next
- Next: Bruno - bread under a tasa: the trade price (18.20) against `market["bread"]` (up to 49.00, with no trade), seed 123, 1586 start, turns 11-20. These are two figures a briefing and the renewal both read as one.
- Next: Walter - trace `DUMP` from `_execute` to the ask (still open from the first note).

## State I left
- `_crew_scratch/tomas/` is deleted. It held the export of main, the scripts, the plugins, the run output and one saved world.
- I also deleted `.ruff_cache/`, which my `ruff check .` created at 22:11.
- My probes sent their decisions to `os.devnull`, and the scripted brain's journals to the scratch folder.
- The full suite and the test runs wrote to `logs/` (`_test_runs/`, `_test_decisions.jsonl`; `cerebro_journal.txt` and `decisions.jsonl` at 22:26, which came from the suite or from my budget-test run). All are git-ignored, and I left them.
- These were there before my session and I left them: `.pytest_cache/` (19:15), `studio/maps/cartagena_real.grid.json` (19:20), and the `*.cpython-39.pyc` files.
- No container of mine is left running.
- This note is uncommitted, as asked.

## About my brief
- The caller's list was clear and covered what mattered. One gap: "Seed 1700 is untouched" and the golden run use different starts, and the brief did not say which start the questions were about. I ran both.
