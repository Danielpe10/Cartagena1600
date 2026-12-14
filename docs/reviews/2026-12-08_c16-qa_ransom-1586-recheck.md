# c16-qa — re-check of branch `ransom-1586` after the fix — 2026-12-08
**Status:** AMBER — every earlier finding but the builder's limit is fixed, and no house fails because of the ransom on `cartagena_1600` over 27 seeds. But the defect of my finding 2, put back in `due()`, passes all 17 tests: nothing tests that a payment respects the new floor.
**Looked at:** commit 545ada2 on `ransom-1586` (on top of a15bb4a; earlier note `2026-12-08_c16-qa_ransom-1586.md`); working tree clean apart from ignored files.

## Bottom line
The fix works: 0 houses bankrupt with the ransom and 0 without over 27 seeds, against 16 and 5 before. No term of ruling N10 or money invariant broke in 12 runs over all four rosters. The full suite passes (482). One test is still missing before the pull request: put the first cut's floor back into `RansomBook.due` and every test passes. The unit test calls `working_cash` directly, and the slow test passes either way, because the sea purse alone keeps all 27 seeds clean. A `due()` test with a house whose `gold_history` holds a large fall would close it.

## Earlier findings
1. The ransom fails houses at default terms; the documents said not. **Fixed** (run).
   - Same 27 seeds (1700, 42, 1-25), `cartagena_1600`, 40 turns: 0 bankrupt with the ransom, 0 without (before: 16 and 5).
   - The new statements in `PROLOGUE_1585.md` §9 and `config.py` match the code and my runs.
2. The working-cash floor left out input purchases. **Fixed** (run).
   - `rescate.working_cash` takes the worst fall in `gold_history`. It is read before `end_turn_accounting` (`engine.py:2578` before `2684`), so it sees finished turns only.
   - The probe checked every payment against `working_cash` at the moment of collection: no violations.
   - What each change does alone, over the same 27 seeds:
     - the new floor with one purse (`START_1586_SEA_PURSE=1200`): 4 bankrupt with the ransom, 5 without, and the mint never fails; La Casa Flamenca fails only with it on seeds 42 and 22;
     - the sea purse with the old floor: 0 and 0.
3. Defects the tests missed. **Fixed** (run).
   - A bankrupt house paying, put back in `due()`: caught.
   - The order of the collection before the owners' draw: tested by a spy on `ledger.turn_home` (read; I could not move the call without an edit).
   - The new test's guard on forgiveness and the merchants' stock test: both catch their defects.
4. `rescate` is missing from the ontology's `turn_log_keys` and `engine_holds`. **Still open**, as you said: the builder's limit, which was there before this change.
5. Wrong figures in the documents. **Fixed** (run).
   - The rewritten P1 table row "As built" matches: 0/0 bankrupt, 27/28 grew, median 1.10/1.12, rebuilt 1.00/0.98.
   - Repaid 8,479-9,705 of 13,800 over 20 seeds (the document says 8,500-9,700).
   - Merchants before the raid: 1,052-2,258 (seed 1700); 1,020-2,034 (seed 42).
   - Roster top 3,724 / 3,420.

## What I ran
Interpreter: the one the caller named. `PYTHONUTF8=1`. The probes cleared the cast and the order table by hand.
- Gate: `tools/build_ontology.py --check` (up to date), `tools/golden.py` (unchanged). Full suite `-p no:cacheprovider`: **482 passed** in 15 min. `tests/test_rescate.py` in reverse order: 17 passed.
- Off path: today's 1586 start, 40 turns, `cartagena_1600` and `default`, seeds 1700 and 42. The log hashes are identical to those I took from the base (a0d89d5) in the first review.
- Invariant probe (a spy on `rescate.collect`): `cartagena_1600`, `default`, `frontier`, `ciudad`, seeds 1700, 42 and 7, 45 turns each. It checked:
  - each house's purse (by `purse_for`) and empty stock at the start;
  - each payment ≤ 25% of the gain, gold after ≥ `working_cash`, ≤ what was owed, never from a bankrupt house, nothing in the grace or after forgiveness;
  - the treasury change equal to what was paid, `money_stock` unchanged, and `flows.unexplained` (|max| 0.0).

  Violations: 0 in 12 runs.
- Determinism: `PYTHONHASHSEED` 0, 777 and random give the same hashes. A save and load at turns 8, 9, 13 and 40 resumes identically (seed 42, 44 turns).
- Bankruptcies with share 300 against share 0: 27 seeds on `cartagena_1600`, three ways (as built, one purse, old floor); 10 seeds each on `default` and `ciudad`.
- Mutations: a pytest plugin over `tests/test_rescate.py` (17 tests, slow included).
  - Caught: the old floor through `working_cash` (1 fails); one purse for all (3, the slow test on seed 42 among them); a bankrupt house paying (1).
  - Not caught: the old floor inside `due()` (0 fail); the look-back window removed (0 fail).

## Findings
1. **No test sees `due()` ignore the bad turn's fall** (run). AMBER, weak test.
   - Where: `tests/test_rescate.py`. `test_the_working_cash_counts_a_bad_turns_inputs_not_only_wages` calls `working_cash` alone. `test_a_house_pays_only_from_its_gain_and_keeps_its_working_cash` uses a house with no `gold_history`, so both floors give the same figure. `test_no_house_fails_because_of_the_ransom` passes with the old floor: 27 seeds give 0 and 0 with the sea purse and the old floor.
   - Repro: a plugin that sets `rescate.RansomBook.due` back to the first cut's (`keep = KEEP_TURNS * obras.running_cost(agent)`), then `pytest tests/test_rescate.py -p <plugin>`: 17 passed.
   - Direction: one `due()` test with a house whose `gold_history` holds a fall larger than its running costs.
2. **The look-back window is not tested** (run). Minor.
   - The second assertion of `test_the_working_cash_counts...` uses a history with no fall at all, so it passes whatever the window. With `working_cash` reading the whole history, the non-slow tests pass (15).
   - Direction: put the large fall just outside the last `RANSOM_1586_LOOKBACK_TURNS` turns.
3. **On the `default` and `ciudad` rosters the ransom still changes who fails** (run). Minor; not a false statement, because every claim and the slow test name `cartagena_1600`.
   - 10 seeds, 40 turns:
     - `default`: 28 bankrupt with the ransom, 24 without. On 7 seeds some house fails only with it.
     - `ciudad`: 38 and 35.
   - Partly this is not the floor. On `default`, seed 3, Real Casa de la Moneda fails only with the ransom, yet paid nothing. Cía. Real del Cacao paid 108, never below its working cash, and failed 17 turns later. The ransom moves money into the treasury and changes the run's path.
   - On these rosters many houses fail without the ransom too (Casa del Caribe, Cía. Real del Cacao): the purse is too small for them.
   - Direction: before P1 is switched on for any other roster, measure there. Say in §9 that "Survive holds" is for `cartagena_1600`.
4. **`PROLOGUE_1585.md` Q10: "As built it [the mint] survives on the working-cash rule"** (run). Minor.
   - The mint also survives all 27 seeds with the old floor, once the merchants hold the sea purse. Either change alone keeps it alive.
   - Direction: "survives" without "on the working-cash rule", or name both.
5. **`DECISIONS.md` N7 still reads "Not built (steps P1, P2)"** (read). Minor. "Survive" is built and measured in P1, and "thrive" waits for P2.

## Acknowledged
- K3/K11 (saves are pickles of the whole world), K4 (cast and order table as module state; cleared by hand in the probes), K10 (`engine.run_turn` unchanged by this fix).

## Checked and sound
- `due()` refuses a bankrupt house and anything after `forgiven_turn`. `purse_for` gives 2,400 to the five `Merchant` instances only, and `gold_history` is reset to each house's own purse.
- `rescate` (world) now imports `c1600.houses.merchant`; the layer check passes.
- Payments and the owners' draw still never draw twice; money stays inside the city.

## Not checked
- Moving the collection after the owners' draw: I could not do it without an edit, so I only read the new spy test.
- Runs past 45 turns.

## Asks
- Is P1's "survive" to hold on every roster (then `default` and `ciudad` need their own purse measurement), or only on `cartagena_1600`, which the 1586 start uses?

## Next
- Next: Danilo - N7's status line in `DECISIONS.md` against §9 of `PROLOGUE_1585.md`.

## State I left
- Scratch subfolder `_crew_scratch/tomas/`: deleted.
- `logs/` in this worktree (git-ignored) was written again by the full suite and the author's measuring script; left in place.
- Committed nothing. This note is new and untracked.

## About my brief
- Nothing new.
