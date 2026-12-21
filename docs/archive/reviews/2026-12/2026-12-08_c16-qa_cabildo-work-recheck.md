# c16-qa — re-check of branch `cabildo-work` after the fix — 2026-12-08
**Status:** AMBER — the gate passes and the three faults of the first note are fixed where I tried them, but with every new line shown the worst-case briefing is now over its budget (9,062 of 9,000 tokens), and two tests still pass with their feature broken.
**Looked at:** commit a8ab2cc on `cabildo-work`, rebased on `origin/main` 8dac81d (PR #54). During the review the branch moved to f986a5f (docs only: decisions A25 and A26, and one line of `POLITICS_DESIGN.md`). I read that commit too. The suite runs used the f986a5f tree, which has the same code as a8ab2cc. Working tree clean except the untracked `scriptoutputs/`, which is not part of the change. The local `main` is 20 commits behind `origin/main`, so I compared against `origin/main`.

## Bottom line
The blocking test passes. The end of a grant now leaves a later order in place, does not answer the city's own petition, and is no longer applied to a tariff. Saves load and runs repeat. Before the pull request, do two things:
- Put a seated cast house with its want into the worst-case briefing test. Then raise the budget on purpose or trim the new lines: on today's code, with every new line shown, the briefing is 62 tokens over.
- Correct the §14 row that says the Governor "raised the alcabala instead". He cut it at the city's request.

Two tests are still weak. The debt-wake test hides any wake on the canvass turn. The new councillor test gives the Honra to a house that sorts first by name anyway, so it passes when the Honra is ignored.

## What I ran
Interpreter: the one the caller named (Python 3.9.13), `PYTHONUTF8=1`, `-p no:cacheprovider`.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged (6 s). `ruff check .`: clean.
- Full suite, file order: 510 passed, 2 failed (12 min 19 s). Full suite, test files in reverse order: 511 passed, 1 failed (12 min 39 s). The two ran at the same time, and every failure was in `tests/test_seat.py`: the two runs replaced the same file under `runs/_test_seat/` (WinError 32, file in use). `tests/test_seat.py` run alone afterwards: 2 passed (51 s). So 512 tests pass in either order; the clash was mine. `test_cabildo.py` and `test_laurels_and_wants.py` alone: 26 passed (9 s). (A first full run stopped its summary line behind `-qq`; I reran both orders and count only those.)
- Rule runs with no cast, using `clean_room`, 100 turns each: `cartagena_1600` seeds 1700 and 42, and `default` seed 1700. Each run printed a hash of the whole turn log, every city petition, every `grant_ended` event and the alcabala every 10 turns. I repeated the two `cartagena_1600` runs under `PYTHONHASHSEED` 999 and 3 and got the same hashes.
- Saves:
  - Turn 56 (`cartagena_1600` seed 1700: a city grant of TAX 10% runs until turn 60, and the city's TAX 9% is open). Loaded in a new process under another hash seed, turns 57-75 hash the same as the straight run.
  - Turn 47 of the same run, with a RESOLVE motion open: turns 48-62 hash the same after loading.
- Finding 2 of the first note, rerun from the turn-56 save: a rule house files `PETITION TAX 9%` and gives the Governor a large gift.
- Finding 3 of the first note, rerun: three seated houses carry `RESOLVE TARIFF cloth 10%`, and the run goes on for 14 turns. The same with `RESOLVE SPEND sanitation 60`, once alone and once with a later `SPEND sanitation 70` from the Governor at turn 8.
- Defect injection: a pytest plugin in scratch put back 11 defects one at a time over `test_cabildo.py` and 2 defects over the debt-wake test.
- Briefing and schema tokens: the worst case of `test_the_briefing_with_every_list_full_stays_inside_its_budget`, measured as the test builds it and with the new lines added. Measured on `origin/main`, on 4780b72 (the rebased branch before the fix) and on a8ab2cc, using `git archive` copies in scratch.

## Earlier findings
1. **Fixed (run).** `test_a_debt_falling_due_wakes_a_resting_cast_house` passes alone and in both suite orders. It is now weaker, though: see new finding 2.
2. **Fixed (run).**
   - From the turn-56 save with the house's petition: the Governor grants TAX 9% at turn 57. At turn 60 `grant_ended` carries `lifted: False`, the rate stays at 9% through turn 66, and no "vuelve a su regla" line appears.
   - Without the probe: the city's own TAX 9% stays open at turn 60 and lapses at turn 64. On the first review it was closed "denied, now rule" at turn 60. On `default` seed 1700 the petition that was held aside at turn 53 is answered by the Governor at turn 57.
   - With a later `SPEND sanitation 70`, the city's SPEND grant ends at turn 12 with `lifted: False`, and the order of 70 stands.
3. **Fixed (run).** A TARIFF grant to the city puts nothing on the grant books. No `grant_ended` event comes, and the cloth tariff stays at 0.1 from turn 4 to turn 17. The verb table (`agent_actions.py:144`), `ontology.json` and §14 now say "a tariff stays".
4. **Changed (run): most of it fixed, one test still weak.** The 11 defects put back, with what caught each:
   - a term of one turn (`granted` stores turn+1): two tests failed;
   - the city last on the docket: the heard-first test failed;
   - the city ordered by favour like any house: the heard-first test failed;
   - the old `city_grants_step`: the new end-of-grant test failed;
   - the value check removed: the same test failed;
   - holding aside removed: the same test failed;
   - the chronicle written even when nothing was lifted: the same test failed;
   - a TARIFF grant put on the term books: the same test failed;
   - the RESOLVE trigger ignored: the new councillor test failed;
   - Honra ignored when choosing the mover: **the new councillor test passed** (new finding 3).
5. **Still open, and now over the budget** (new finding 1).
6. **Changed.** `max(0.5, ...)` is gone. `laurels.POINTS` and the `/ 10.0` divisor are still in `laurels.py`, and §14 "After QA" now says so. This is a recorded gap.
7. **Still open, recorded in §14.** The Governor's menu still offers "El Cabildo" for GRANT, REVOKE, FINE and SEIZE.
8. **Fixed (run).** "Ten of 46" matches my earlier count. §12's turnout line now points to §14. The §14 table matches my runs at turn 60:
   - seed 1700: the city filed at turns 38, 49 and 55; its petition was denied at 45, granted at 52, and is open at 60; the alcabala is 10.5%;
   - seed 42: the first lapsed at 54, the second was granted at 57, and the third was carried by turn 60 and filed at 61; the alcabala is 11%.

   One row's wording is wrong: see new finding 4.
- My Ask on "heard first" is answered: `DECISIONS.md` A26 (f986a5f) records "keep", and §14 point 3 now says so.

## Findings
1. **AMBER, run. With every new line shown, the worst-case briefing is over its budget, and the test still cannot see it.** `c1600/brain/cerebro_cartagena.py:1219` (`BRIEFING_TOKEN_BUDGET` 9000; `SCHEMA_TOKEN_BUDGET` 1450 at `:1220`). The worst case of `tests/test_sim.py:1307`:

   | Code | As the test builds it | With the new lines |
   |---|---|---|
   | `origin/main` 8dac81d | 8519 / 1359 | — |
   | 4780b72 (rebased, before the fix) | 8855 / 1435 | 9075 / 1442 |
   | a8ab2cc | 8842 / 1435 | **9062** / 1442 |

   Each cell is briefing / schema tokens. "With the new lines" adds the following to `_fill_every_list` each turn:
   - two cast houses holding seats in the engine's council: the seat sentence, plus TASA, NOMINATE and RESOLVE in the menu and the schema;
   - a "ruina" want naming the longest rival;
   - a "Last election" line;
   - laurels that show "(Honra N)" beside every candidate and mover, and "Remembered" with a long leader name.

   I set the motions' text to the RESOLVE text, which is shorter than the test's own, so this case is not inflated by that. The shortened page saved 13 tokens. The rebase brought about 75 from `main` (#52 and #54). The schema has 8 tokens to spare.

   Two texts are out of date:
   - The comment at `:1219` still says "measures 8271 ... a margin of 729".
   - `POLITICS_DESIGN.md:306` gives the schema as "1,425 to 1,432" and the briefing as near its budget. It is over.

   Reproduce: run the test's own body with a seated cast and the character, last-result and laurels keys filled. My script was `_crew_scratch/tomas/test_measure.py`, deleted with the scratch folder, so it would have to be rebuilt. It patched nothing in the repository and wrapped `_fill_every_list`.

   Direction: put a seated cast house and its want into the worst case. Then raise the budget with a reason, or trim the new lines.

2. **AMBER, run. The debt-wake test now hides any wake on the canvass turn.** `tests/test_options_and_wake.py:150` drops every turn whose prompt contains "have declared for the Cabildo". With the debt wake moved to two turns early (a plugin wraps `politics_news` and adds "falls due" when `due == turn + 2`), the house is woken at turn 3. Turn 3 is the canvass turn, so the filter drops it, and the test passes. With the debt wake switched off, the test fails as it should.

   Reproduce: `MUT=debt_wake_early` with the plugin, over `tests/test_options_and_wake.py::test_a_debt_falling_due_wakes_a_resting_cast_house`.

   Direction: switch the canvass wake off in this test (monkeypatch), or count only the turns whose wake reasons include "falls due".

3. **AMBER, run (small). The new rule-councillor test passes with Honra ignored when choosing the mover.** `tests/test_cabildo.py:404-416`. The test gives the marriage to `rule[2]`, which is "Cacao del Orinoco". Of the four seated houses, "Cacao del Orinoco" also comes first alphabetically. The code sorts by Honra and then by name (`agent_actions.py:3439`), so with Honra at zero for everyone it still picks that house. The test also leaves out every house whose head wants the Governor's favour, so the rule that such a councillor does not move a cut is not tested.

   Reproduce: wrap `_honra` so that it returns 0 when called from `cabildo_step`. The test passes. (Two older tests in the file fail, because the wrapper also reaches the votes.)

   Direction: give the Honra to a seated house that does not sort first by name, and seat one courtier.

4. **AMBER, run. A row of the §14 table describes the Governor's answer wrongly.** `docs/core/POLITICS_DESIGN.md:288`: "1 denied (he raised the alcabala instead)". On `cartagena_1600` seed 1700:
   - The city filed TAX 7% at turn 38, when the rate was 9.5%.
   - By his rule the Governor raised the rate to 12% by turn 43.
   - At turn 45 he answered the city by cutting it to 11%: the chronicle says "La alcabala pasa del 12 al 11 por ciento". `petitions.resolve` calls this "denied", because 11% is further from 7% than the 9.5% at filing was.
   - `rule_governor` (`agent_actions.py:3019`) records it as a city grant with a term (`_granted` = {TAX: [53, 0.11]}).

   The same happens on `default` seed 1700 at turn 57 ("denied, now 0.095", term to 65). A "denied" answer that carries a term can end with "Cumplido el plazo de lo concedido a la ciudad". In these runs a later grant always replaced the term first. I did not build a case where that line follows a "denied".

   Direction: correct the row ("cut one point after his rule had raised it; the book calls it denied"), and decide whether a "denied" answer should start a term.

## Acknowledged
- K4: the cast and the order table are still module state. Every probe used `clean_room`, and the measurement set them by hand.
- K10: `engine.run_turn` is not touched by the fix.
- K11: the save at turn 56 is 7.0 MB on `cartagena_1600` seed 1700.

## Checked and sound
- **Money and determinism.** Unexplained money was at most 0.0 per turn in all three 100-turn runs and in every probe. The same seed gave the same hash under three hash seeds. The two saves give the same turns after loading in a new process.
- **The old `_granted` shape cannot reach `main`.**
  - `origin/main` has no `_granted` (`git show origin/main:c1600/systems/cabildo.py`).
  - `git log --all -S_granted` finds it only in abc279f, on this branch.
  - No remote branch contains any of the branch's commits, before the rebase (5662bf1) or after.
  - No file under `logs/` contains `_granted`, so no local save holds a grant book of either shape.
  - A save from older code is refused unless `force=True` (`worldstate.py:200`). With `force=True`, an old entry would fail with a TypeError at the end of its term, not at load, but no such save exists.
- **Where the rebase meets #52 and #54.** In the worst-case prompt, the HouseMemory page (the orders tab with "HIRE 4 sastrería" and "FIRE 4 sastrería" rows), the menu with HIRE and FIRE by building name (`"where":"algodonal"`, `"sastrería"`), "Who:" with the want, "Remembered:" after "Standing:" and the Cabildo tab with RESOLVE all appear once each, in order. The suite, including #54's slow test for the options table, passes. The `persona` sentence is added once per turn and does not grow.
- **City SPEND grant.** Granted at turn 4 for a term to turn 12. It ends there with `lifted: True` and the order removed. Unexplained money 0.0.
- **Docs:** `DECISIONS.md` A25 and A26 match §14 and the code (`politics.docket` sorts "El Cabildo" first; the test exists).

## Not checked
- No model and no provider call (house rule). A model Governor that joins or leaves the cast during a city grant's term is not tried: `city_grants_step` does nothing while he is in the cast, and an old term would be lifted when he leaves.
- Whether the measured worst case can arise in play: every element of it is reachable, but I did not see them all at once in a run.
- The player's routes, and the options table with worker processes.

## Asks
- Should a city petition that `petitions.resolve` calls "denied" still start a term when the rule Governor moved the rate toward it? Options: yes, and the chronicle line says so; or no term unless the outcome is "granted" or "granted in part".

## Next
- Next: Danilo - "denied" in the petition book against "lo concedido a la ciudad" in the chronicle for the same answer (seed 1700 turn 45; `default` turn 57).

## State I left
- My scratch folder (`_crew_scratch/tomas/`, with two `git archive` trees, probe scripts, the plugin and three saves) is deleted. No other agent's folder was touched.
- The suite runs wrote to `logs/` as the tests do. My probes sent decisions to nowhere through `clean_room`, and the measurement wrote its brain journal to scratch.
- `scriptoutputs/` (untracked) was there before me and is untouched. Commit f986a5f arrived during the review, from another session; I only read it.
- git: read-only commands and `git archive` (twice) into scratch.

## About my brief
- The brief asks for both suite orders. Run at the same time to save half an hour, they clash on `runs/_test_seat/`: two seat tests failed on file locks and had to be rerun alone. The brief could say: run the two orders one after the other.
- `-q -q` hides pytest's count line. My first full run therefore gave an exit code and no count, and I had to run it again.
