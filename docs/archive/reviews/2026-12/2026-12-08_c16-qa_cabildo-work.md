# c16-qa — branch `cabildo-work` before its pull request — 2026-12-08
**Status:** RED — a test fails on the branch and passes on `main`, and CI runs it (`pytest tests -q` includes the slow tests).
**Looked at:** commits 935118d, 0bc7d5a, b123050, 5662bf1 on `cabildo-work` (head 5662bf1, base `main` b3c6d25); working tree clean except the untracked `scriptoutputs/` (not part of the change).

## Bottom line
One slow test, `test_a_debt_falling_due_wakes_a_resting_cast_house`, fails because the new "candidates have declared" wake now wakes the house at turn 3. Fix that test (or the wake) before the pull request. The rest holds where I tried it: the same seed gives the same run, a world saved and loaded mid-grant gives the same turns, and no money goes unexplained. The city's grant has three faults: when its term ends the rate goes back to the rule even if a house was granted a different rate later, that reset files the city's own newer petition as "denied", and a TARIFF grant gets a false chronicle line. The tests for the grant term and for "heard first" pass with those features removed, and the briefing now sits 21 tokens under its budget when a cast house holds a seat.

## What I ran
Interpreter: the one the caller named (Python 3.9.13), `PYTHONUTF8=1`, `-p no:cacheprovider`.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged (15 s). `ruff check .`: clean.
- Full suite in file order: **1 failed, 479 passed** in 25 min 53 s. Full suite with the test files in reverse order: the same 1 failed, 479 passed (17 min 19 s), so no result depends on the order. `tests/test_cabildo.py` + `tests/test_laurels_and_wants.py` alone: 23 passed.
- The failing test alone: fails on the branch (5.7 s) and passes on `main` (run from a `git archive` of `main` in my scratch folder).
- Rule runs with no cast, each printing a hash of the whole turn log and a count of events: `cartagena_1600` seeds 1700 and 42, `default` seed 1700, 40 and 100 turns. The same three runs on `main` for size and time.
- Determinism: seed 1700 at 40 turns under `PYTHONHASHSEED` 1 and 12345 (same hash). Three engines in one process (1700, 42, 1700), with a `preview` of STAND run on the third at turn 21: same hash as the run alone.
- Save and load: saved at turn 56 (`cartagena_1600` seed 1700: a city grant running until turn 60, the city's TAX 9% petition open, a carried TASA waiting) and at turn 98 (seed 42, a grant running until turn 106). Loaded each in a new process with another `PYTHONHASHSEED`. Turns 57-75 and 99-104 hash the same as the straight runs. `_granted`, `_canvassed`, the characters, the wants and the laurels came back equal.
- Gate probes on `cartagena_1600` seed 1700, turn 3, with three seated cast houses: RESOLVE and PETITION with values out of range, a second city petition, a model Governor with DENY and FINE against "El Cabildo", a city petition left open for longer than its TTL.
- Test mutations: a pytest plugin in scratch put 16 defects back one at a time over `test_cabildo.py`, `test_laurels_and_wants.py` and `test_politics.py` (about 40-80 s each). For the defects those three files missed, I also ran the golden test.
- Briefing budget: the worst case from `test_the_briefing_with_every_list_full_stays_inside_its_budget`, measured on `main`, on the branch as the test builds it, and on the branch with the new lines added (about 2.5 min each).

## Findings
1. **RED, run. A test fails on the branch: `tests/test_options_and_wake.py:152`.** `AssertionError: [3, 4]`: the resting cast house is woken at turn 3 as well as at turn 4, the turn before the debt falls due. The turn-3 reason is the new wake at `c1600/brain/cerebro_cartagena.py:842`, "candidates have declared for the Cabildo: the election is turn 5 and you have not voted". Reproduce: `python -m pytest "tests/test_options_and_wake.py::test_a_debt_falling_due_wakes_a_resting_cast_house" -p no:cacheprovider`. It is marked slow, so the quick suite the author ran did not reach it. `.github/workflows/tests.yml:48` runs the whole suite. `tests/test_sim.py` was changed for the same wake; this test was not. Direction: decide whether a canvass wake belongs in a test that wants only the debt to wake the house, and make the test say so.

2. **AMBER, run. When a city grant's term ends, the rate goes back to the rule even if a later order changed it, and the city's own newer petition is filed as "denied".** `c1600/orders/agent_actions.py:2843` (`city_grants_step`) issues `TAX auto` / `SPEND <line> auto`. `petitions.resolve` then closes every open petition on that matter.
   - *A house's grant is undone.* I loaded the turn-56 save (city grant of TAX 10% running until 60) and had a rule house file `PETITION TAX 9%` with the Governor's favour forced to 100. The rule Governor granted it at turn 57 (rate 9%). At turn 60 the city's term ended and the override went to `None`: the rate was 9.5% that turn, then 10% and 10.5%.
   - *The city's own petition is denied by the reset.* Seed 1700 `cartagena_1600`: the city's TAX 9% was filed at turn 55 and closed "denied, now rule" at turn 60, the turn the earlier grant ended. `default` seed 1700: the same at turn 53.
   - The table in `docs/core/POLITICS_DESIGN.md` §14 counts that turn-60 close as the Governor's second denial.
   - Direction: at the end of the term, put the rate back only if it is still the one that was granted, and leave the city's own open petition alone.

3. **AMBER, run. A TARIFF grant is put on the term books, and its end tells the viewer something false.** `agent_actions.py:2883` records every city grant, TARIFF included. At the end of the term `city_grants_step` changes nothing (its docstring: "A tariff stays"), but `cabildo.py:178` and `:312` write "Cumplido el plazo de lo concedido a la ciudad, el Gobernador vuelve a su regla (el gasto en cloth)". Reproduce: seat three houses, move `RESOLVE TARIFF cloth 10%`, carry it and run 12 turns. Granted at turn 4, the line appears at turn 12, and the cloth tariff is still 0.1 at turns 12-15. The same false statement is in the verb table (`agent_actions.py:143`, limit: "granted, it holds CABILDO_ASK_TURNS turns") and in §14 ("A grant by a rule Governor holds `CABILDO_ASK_TURNS` = 8 turns, then he goes back to his rule"). Direction: do not record a tariff grant, or give it a rule to return to; then correct the three texts.

4. **AMBER, run. Tests that pass with the feature broken.** Defects put back by the plugin:
   - `CABILDO_ASK_TURNS` = 0 or 1: all 36 tests and the golden test pass. `test_the_city_asks_..._for_a_term` checks that the override is `None` after the term, never that it held during the term.
   - The docket sorted with the city last: all pass, golden included. Nothing tests "heard first".
   - The rule councillor's own RESOLVE switched off (`CABILDO_RULE_TAX_TRIGGER` = 99): only the golden test fails.
   - Finding 2 is untested.

   The other 12 defects were each caught by a test written for them: Honra to zero, the grant step off, the grant left unrecorded, `MSG_RULE_HONRA_STEP` = 0, the canvass to zero, every motion lapsing at an election, `_abasto` off, `_interest` to zero, wants to none, the chest always enough, a constant vote die, the city never granted. Direction: assert the rate on a turn inside the term, put a house petition before the city on one docket, and test a rule RESOLVE in a unit test.

5. **AMBER, run. Little room is left in the briefing and the schema, and the worst-case test does not reach the new lines.** The worst case of `tests/test_sim.py:1307`, measured three ways (`BRIEFING_TOKEN_BUDGET` 9000, `SCHEMA_TOKEN_BUDGET` 1450):

   | Case | Briefing (tokens) | Schema (tokens) |
   |---|---|---|
   | `main`, as the test builds it | 8444 | 1349 |
   | branch, as the test builds it | 8765 | 1425 |
   | branch, with the new lines added (below) | 8979 | 1432 |

   The test never shows the new lines: `_fill_every_list` replaces the cast's people entry, which removes the `character` the want line reads, and the cast never holds a seat. The last row adds the cast holding seats in the real council (menu with TASA, BREAK, NOMINATE, RESOLVE), the want line with the longest rival name, the "Last election" line and "Remembered" with long leader names. That leaves 21 tokens of briefing and 18 of schema. The note on the budget at `cerebro_cartagena.py:1216` ("measures 8271 ... a margin of 729 (8%)") was already wrong on `main`. Direction: put a seated cast house and its character into the worst case, then either raise the budget on purpose or trim the new lines.

6. **AMBER, read. Numbers outside config now drive decisions in play.** `c1600/systems/laurels.py:28` `POINTS` (20 point values) and the favour divisor `/ 10.0` at `:132` and `:156` now feed rule votes, ayes and the terms of offers through `_honra`. They live in a systems module, not in `config.py` and not in a `DEFAULTS` table read through config, so a save's config check cannot see them. The same applies to `max(0.5, ...)` at `agent_actions.py:2105`, which can never bind, because the factor stays between 0.85 and 1.15. Before this branch the table was only in a tool. Direction: move `POINTS` and the divisor into config (or a `DEFAULTS` table read through config) before the "points are proposals" tuning starts.

7. **AMBER, run (small). The Governor is offered "El Cabildo" as a house for every verb that takes one.** `agent_actions.py:1588` builds the Governor's `houses` list from the open petitions, so his menu and schema list "El Cabildo" for GRANT, REVOKE, FINE and SEIZE. The gate refuses it (`FINE El Cabildo` → "casa desconocida: El Cabildo"). DENY of the city works. Direction: keep the city in the DENY list only.

8. **AMBER, run. Two statements in `docs/core/POLITICS_DESIGN.md` do not match the code.**
   - §13 says "nine of 46 want an office on seed 1700". I count 10 of 46 heads on turns 1-5, and 8 among rule houses with works.
   - §12's "What this leaves" still says "Turnout is low ... about 16 votes". Since b123050, 45-46 of 46 houses vote from the second election on; §14 says so, but §12 is not marked as superseded.

## Acknowledged
- K4: the cast and the order table are still module state; every probe used `clean_room`.
- K10: `engine.run_turn` grows by 2 lines; the work went into `_draw_characters` and `_count_laurels`. Within the limit.
- K11: the save at turn 100 grows from 11.9 MB to 13.2 MB on `cartagena_1600` and from 16.2 to 18.0 MB on `default` (seed 1700), about 11%.

## Checked and sound
- **Money and determinism.** Unexplained money was at most 0.0 per turn in every run and probe. The vote die `_roll(sim, "voto", ...)` is a hash of seed and facts and leaves no state behind. A dry run and the options table copy the city (`preview` restores the books; `_clone` pickles), and the twin-engine run with a preview gave the same hash.
- **Save and load** carry `_granted`, `_canvassed`, motions' `closed`, `people.characters` and `wants`, `engine.laurels` and the city petition. Turns after a load are identical, also in a new process.
- **RESOLVE gates.**
  - Refused: a house without a seat (gate `standing`), a tariff out of the era (`legality`), a second city motion while one is open or carried (`rate`), a rate already in force (`rate`).
  - Accepted at filing, as PETITION already accepts them: TAX -20%, TAX 95%, SPEND 1e9, TARIFF 500%. The Governor's own gate clamps them when he grants: SPEND guards 1e9 was "granted in part, now 90".
  - Accepted, and allowed by the verb's wording: a RESOLVE while a city grant runs.
  - Nothing breaks on the city as a petitioner. `petitions.sweep` lets it lapse after the TTL with a model Governor. Laurels give its grants to "El Cabildo" (7 on seed 42 by turn 98), which nobody reads. The relations record holds a pair for it, and favour reads 0.
- **The figures in §14 match my runs:** 4 moved, 3 carried, 1 open; answers denied, granted, denied; alcabala 10.5% on seed 1700; 3 moved, 3 carried; lapsed, granted, not yet answered; 11% on seed 42. Every motion carried 8-0, and the tasas are as listed. The golden headline moves (79,554 → 79,610; 2,952 → 2,950; 0.733 → 0.735) match the file.
- **Seats.** 8 at every election in all three 100-turn runs. With a silent cast of 29 or 33, 8 seats. With only 5 rule houses left, 5 seats: only candidates sit, so "8 seats always" needs 8 rule houses.
- **Commit 4** (`rule_house_answers`): I read the direction of each term (lend, borrow, dowry both ways, guild floor, buy, sell). An honoured offerer gets easier terms in every case.
- **Size and time.** The relations snapshot at turn 100 is 1.6× `main` on `cartagena_1600` and 1.8× on `default`. Turn time is unchanged (13.2 s against 13.8 s, and 21.2 s against 20.3 s, for 100 turns).

## Not checked
- No live model and no provider call (house rule). Whether a model Governor answers the city sensibly is untested; I checked only that DENY works.
- The player's routes, and the options table with worker processes (`CEREBRO_OPTIONS_WORKERS > 1`).
- Save and load on the `default` roster, and a save taken while a RESOLVE motion is still open. The motion is in the pickled book, but I did not run that case.
- Whether the grant ratchet (a new RESOLVE every `CABILDO_TERM` turns, each one starting the term again; seen on seed 42 at turns 57-98) is what Daniel wants.

## Asks
- The city's petition is heard first on the docket. `POLITICS_DESIGN.md` §13 point 2 held back "heard first" for a councillor because ruling 4 orders the docket by the Governor's liking, and §14 calls this the one exception. Did Daniel approve it? Options: record it in `docs/project/DECISIONS.md`, or put the city in the docket by favour like any house.
- At the end of a grant, should the rate go back to the rule always, or only if it is still the granted rate (finding 2)?

## Next
- Next: Walter - trace the chronicle line "vuelve a su regla" against `directives.trade_policy` for a city TARIFF grant (finding 3).
- Next: Danilo - "a grant holds CABILDO_ASK_TURNS turns": the verb table, `POLITICS_DESIGN.md` §14 and `city_grants_step` disagree for TARIFF.

## State I left
- My scratch folder (`_crew_scratch/tomas/`, with a `git archive` of `main`, probe scripts and two saves) is deleted. No other agent's folder was touched.
- The test runs wrote to `logs/` as the tests do. My probes sent decisions to nowhere through `clean_room`.
- `scriptoutputs/` (untracked) was there before me and is untouched.
- git: read-only commands and one `git archive` into scratch.
- One slip: a stray `python -` with empty input went to the system interpreter and ran nothing.

## About my brief
- The brief says to run the suite in reverse file order. On this laptop the full suite takes 26 minutes, so the two orders take about an hour; a quick-suite option for the reverse run would help.
- Monitor (named in the tool's advice) was not available to me.
- The caller's statement "the quick suite takes about 20 minutes" fits. CLAUDE.md's "about a minute" and "about six" do not fit this laptop.
