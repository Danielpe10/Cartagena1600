# c16-qa — re-check of `economy-demand-review` (PR #58) — 2026-12-09
**Status:** AMBER. Four of the six earlier findings are fixed and two are partly fixed. The code is sound in every case I tried. But the new §10 and §11 tables do not reproduce on this commit (they are first-sweep figures), §2 and §1.6 make statements the code and the runs contradict, and the new switches have no tests.
**Looked at:** commit 2063653 on `economy-demand-review`, working tree clean. The earlier note is `2026-12-09_c16-qa_economy-demand-review.md` (on 1ac9689).

## Bottom line
- **Code:** the staple multiplier now reaches stocking and hiring, the depth-0 switch works, and the probe stays out of `logs/`. Money is conserved with `SUBST_AFTER_ALL` on as well. Every figure in §1, §5 and §6 reproduces.
- **Before merging, fix the document:**
  - re-run §10 and §11 (and probably §9's table) on this commit, or label them as figures from 1ac9689;
  - correct §2's divisor;
  - correct §1.6's "one more house fails in each run".
- **Tests:** about half the mechanism is still guarded only by the golden run.

## What I ran
All runs used the interpreter the caller named (python3, 3.13), with no model.
- **Gate:**
  - `build_ontology.py --check`: up to date.
  - Full suite `-p no:cacheprovider`: 522 passed in 4 min 38 s.
  - The same suite in reverse order: 522 passed in 3 min 47 s.
  - `tests/test_substitution.py` alone: 10 passed.
  - `tools/golden.py`: unchanged. Its history has a reason for the move, and all three runs record 0.0 unexplained.
- **The earlier repros:**
  - the input-starvation count, seed 1700, 1586 start, 60 turns;
  - full turn-log hashes against `main` b47e923 (exported with `git archive` into my scratch folder), seed 1700, 100 turns, with everything off and with `SUBST_DEPTH=0` alone;
  - the size of `logs/decisions.jsonl` before and after `staples_probe.py --seeds 1700 --turns 5`.
- **Defects put back in memory:** 22, through a pytest plugin that rewrites method source in memory, each run against `tests/test_substitution.py`.
- **The document's figures:**
  - `staples_probe.py` for every column of §5 and §6 (six seeds, 100 and 200 turns), and `staples_probe.one` with `SUBST_AFTER_ALL=True` for the 200-turn "after the luxuries" column;
  - my own probe, six seeds × 200 turns × {main, branch, after-all}, for who failed, the bakery's best turn, the last 50 turns of bread demand, money by holder at turns 20, 100 and 200, and the town's imports;
  - the same probe on the 1600 start (`cartagena_1600`, `default`, `ciudad`; seeds 1700 and 42; 100 turns; main against branch), and on `default`, seed 1700, 60 turns, for the spending figures.
  - To date the §10 and §11 figures, the same probe on an export of 1ac9689.
- **Money with `SUBST_AFTER_ALL`:** `cartagena_1600` seed 1700 and `default` seed 42, 100 turns each.

## Earlier findings
1. **The staple multiplier did not reach the plan behind production. Fixed (run).**
   - Bread was held by flour on 14 of 60 turns (22 before the fix) and made 487 of 515 batches (449 before). Salted fish made 398 batches (322 before).
   - With the multiplier empty, the run is identical to main.
2. **The tests missed most of the mechanism. Partly fixed (run).**
   - Now fail when the defect is put back: the contentment credit removed, the credit to the substitute's own basket in contentment, the `_subst_want` assignment removed, zero-quantity offers kept, the workshop's stocking and its output.
   - Still pass:
     - a substitute's purchase also lowering its own `unmet` (the new test's flour is fully sold, so the clamp hides it);
     - the feed removed in `clear()` at `market.py:643` (the test copies that loop instead of calling `clear`);
     - returning buyers starting a fresh demand curve;
     - the reserve selling at last turn's price;
     - the mill's stocking (`mill.py:135`), `staffing_cap`'s multiplier (`base.py:279`), and the mill's and farm's output multiplier;
     - and the two new switches: the early return when `SUBST_DEPTH < 1` (`town.py:899`) and `SUBST_AFTER_ALL` (`market.py:1200`).
   - The commit message says "each fails with its defect put back (… double count, price feed …)". That holds only for the forms the tests build.
3. **The document understated failures. Changed (run).** §5 now reproduces exactly:
   - 25 / 31 / 27 failures over six seeds × 200 turns;
   - the tejar in all six seeds and the brick kiln in five on main;
   - the net six more: the sawmill 3 → 5, Ingenio Balboa 1 → 2, Trapiche Hernández 2 → 3, Tabaquería Valverde 1 → 2, El Armador Criollo 0 → 1;
   - on the 1600 start, the same failures on all six roster runs, and contentment 0.682 → 0.749 and 0.714 → 0.764.

   One statement is new and false: see finding 2 below.
4. **"One bakery makes at most about 40 loaves" was false. Fixed (run).**
   - On seed 1700 the best turn is 36 loaves with 6 hands.
   - Bread demand in the last 50 of 200 turns is 145.6 before the turn to substitutes (128.9 after it), so "about 146" holds.
   - On other seeds a bakery reaches 119 loaves with 20 hands, which confirms "about 6 a hand".
5. **`SUBST_DEPTH=0` lost the demand moved on price. Fixed (run).** With `SUBST_DEPTH=0` alone, the hash equals main's.
6. **The probe wrote to `logs/`. Fixed (run).** `logs/decisions.jsonl` stays at 158,742,715 bytes before and after a probe run.

## New findings
1. **AMBER (run): §10 and §11 describe commit 1ac9689, not this one.**
   - The money table and the imports reproduce to the unit on an export of 1ac9689. They do not reproduce on 2063653 (seed 1700, 1586 start).

     | Figure | §10 / §11 says | 2063653 gives |
     |---|---|---|
     | Money at turn 20 | 57,266 | 56,826 |
     | Money at turn 100 | 131,063 | 119,815 |
     | Money at turn 200 | 266,517 | 221,684 |
     | Houses at turn 200 | 252,102 | 208,952 |
     | Population at turn 100 | 16,931 | 17,756 |
     | Merchants' cash, turns 20 / 100 / 200 | "near 5,000" (4,193 / 4,720 / 4,829) | 4,231 / 3,410 / 3,369 |
     | Town's imports a turn: bread | 68 | 137 |
     | Town's imports a turn: cured meat | 30 | 13 |
     | Town's imports a turn: grain | 6 | none in the top eight |

   - The conclusions still stand: the houses hold 92% and 94%, and bread is the largest import. The figures and the merchants' "stays flat" do not.
   - §9's class-income table uses the same seed and window. I did not re-count it; it is probably from the same run.
   - Direction: re-run §9-§11 on the merged code, or label them "1ac9689, before the stocking fix", as §5 does for the treasury line.
2. **AMBER (run): §1.6 says "one more house fails in each run (25 → 31)".** By seed, main against branch:

   | Seed | 1700 | 7 | 11 | 42 | 99 | 123 |
   |---|---|---|---|---|---|---|
   | Main | 7 | 3 | 3 | 3 | 3 | 6 |
   | Branch | 5 | 7 | 4 | 4 | 4 | 7 |

   That is six more on net, not one in each run. Seed 7 has four more and seed 1700 two fewer.
   - Smaller, in §5: "Population … 4 to 6% lower … on `default` seed 1700". The run gives 19,532 → 18,185, which is −6.9%.
   - Direction: say "six more over six seeds, unevenly", and widen the range.
3. **AMBER (read): §2 says demand scales by "population ÷ 5,000".** The code divides by `config.DEMAND_SCALE_POP`, which is 8,000 (`town.py:947`, `config.py:283`). The line was already there in 1ac9689, and I missed it in the first note.
   - Direction: write 8,000 and name the constant.
4. **AMBER (run): the new switches and half the substitution guards have no test of their own.** These are the defects that survive in earlier finding 2. `SUBST_AFTER_ALL` is offered to Daniel as an option, yet nothing checks that it does what it says.
   - Direction: add tests for the mill's stocking and output, `staffing_cap`, the depth-0 return, `SUBST_AFTER_ALL`, the feed in `clear()`, and an unmet-side double count where the substitute's own buyers go short.
5. **AMBER (read), minor: §8b states two things its source does not.**
   - It says "There was smallpox in 1587" as a fact. `LORE_1586.md` marks it LIKELY, and for New Granada, not Cartagena alone (lines 95, 122).
   - "By the 1600s, Cartagena's encomenderos were a declining class living on rents" has no source in `LORE_1586.md`.
   - Direction: mark the first as likely and source or soften the second. Next: Danilo.

## Acknowledged
- K3: saves are tied to the code version (unchanged since the first note).
- K5: the golden run is the only guard for the untested paths in new finding 4.

## Checked and sound
- **Same as main when off (run).** With substitution and the multiplier off, the hash is identical to main (baker 8,411, population 17,477). It is also identical with `SUBST_DEPTH=0` alone.
- **Money (run).** Unexplained was 0.0 on every turn with `SUBST_AFTER_ALL` on and off, and in the golden runs.
- **`SUBST_AFTER_ALL` (read and run).** It schedules every substitute call at the last index, so each substitute's own buyers are still served first. Its 200-turn column reproduces: houses' cash 236,098, contentment 0.688, 27 failures, baskets 0.36 / 0.66 / 0.71 / 0.86.
- **Tables (run).** Every row of the §5 100-turn table reproduces, including "1.5 a hand only" (16,201 / 0.651) and "+ 2.0". So does the 200-turn table, and §6's last row (67,243 / 14,421 / 0.627).
- **The cause named in §5 (run).** On `default`, seed 1700, 60 turns, the branch now gives rum −24%, cigars −31% and chocolate −21% (§5 quotes the first sweep: −25 / −29 / −16). The direction and the cause hold.
- **§8 (read).** `FAVOUR_HALF_LIFE` is 8, `GOV_RULE_FAVOUR_LICENCE` is 60, and houses carry `licenses`. In §9, `deduct_consumer_spend` draws in proportion to holdings, and ruling E5 has the idle-gold levy off (`IDLE_GOLD_LEVY_RATE` 0.0).
- **§8b's other lore claims (read):** Turbaco, maize and cassava tribute, the bogas of Mompox, and the *obligado de la carne* are all in `LORE_1586.md`.
- **§11 (run).** "Grain barely comes by sea" and "bread is the largest import" hold on 2063653.

## Not checked
- §9's class-income table, §11's merchant purchases (about 520 a turn), its routes, and "between 370 and 1,500 each".
- §8b's history beyond what `LORE_1586.md` holds.
- A run with a cast and a brain.

## Asks
None new. The earlier question (substitutes before or after the luxuries) now has a switch, `SUBST_AFTER_ALL`, for Daniel to choose with.

## Next
- Next: Bruno - re-count §9's class incomes and §10's money by holder on the merged commit, against `flows.money_stock`.
- Next: Danilo - §8b's smallpox and encomendero statements against `LORE_1586.md`.

## State I left
- My scratch folder `_crew_scratch/tomas/` is deleted. It held exports of b47e923 and 1ac9689, the probes and the plugins.
- My runs used `clean_room`, or `staples_probe.py`, which now uses it. `logs/decisions.jsonl` did not grow during my check of it; it had grown from about 125 MB to 158.7 MB since my first note, from runs that were not mine.
- The test suite wrote `logs/_test_*` as usual. I saw no other session's files.

## About my brief
- Nothing new.
