# c16-qa — staples by sea (E80, S1 and S2), branch `staples-maize` — 2026-12-21
**Status:** RED — two tests fail on the branch and pass on `main` (one of them in the quick suite), so the gate fails; the money and the households-first claims hold in every case tried.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (first command 19:48, last 20:08).
**Looked at:** commit 2098fd0 on `staples-maize` (base 702d21d; 4 commits, not 5: 5c9814e, 5c40da3, 176feda, 2098fd0); working tree clean. `main` for comparison: worktree `c16-grain` at 96a9328 (its `c1600/` is the same as 702d21d's; checked with `git diff --stat`).

## Bottom line
Not ready for a pull request: `tests/core/test_sim.py::test_rule_houses_answer_offers_and_offers_lapse` and `tests/agents/test_brain.py::test_house_memory_tabs_reach_the_prompt` fail (F1). They are the same kind as the three tests the branch already set apart: a seed's draws. No peso is unexplained on any path tried, the households' part of the fleet's wheat never reaches a works, and the journal's scorecard figures re-count exactly. Fix F1, then look at F2 (Stage 1.5 now sells every foreign cargo to the works, not only the wheat) and the false sentence in the journal (F4).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, the cast cleared (`golden.clean_room`). City named for every figure.
- Gate: `tools/build_ontology.py --check` (up to date); `ruff check .` in the game's Docker image (clean); `tools/golden.py` ("golden run unchanged"); `tools/test_fast.py --all --workers 12`: **3 failed, 1175 passed, 4 skipped** in 168 s. The third failure (`test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`) passes locally on both sides: the container has no git history.
- `tests/core/test_staples_by_sea.py` alone: 15 passed. The quick suite with the test files in reverse order, one process: 8 failed, 1052 passed in 209 s. Seven are the known flask tests, `test_seat.py` and `test_structure.py::test_a_run_imports_nothing_by_an_old_name`. The eighth (`test_bake_off.py::test_a_sheet_carries_no_folder_of_this_machine`) came from my own `--basetemp` inside the repository. The offers test of F1 fails in both orders.
- The scorecard's per-seed runs (`econ_scorecard.py --one`) on both worktrees: 24 seeds at the 1586 start (200 turns) and six seeds on the default roster at the 1600 start (150 turns).
- Probes (scratch scripts):
  - money, the households-only orders around Stage 1.5, foreign sales in Stage 1.5 by good, inventory: `cartagena_1600` at 1600 (seed 1700) and 1586 (42), `default` (1700, 42), `frontier` (7), `ciudad` (7), 80 to 120 turns;
  - the Governor forced into stimulus, a 40% tariff on grain and flour, the towns' takings sent home (`ENCOMIENDA_TOWNS_SPEND` with `campo`);
  - a save at turns 13 and 17 and a load; two engines run turn by turn in one process; `PYTHONHASHSEED` 1 against 987 and 5 against 77;
  - the Governor's chest and his spending modes on 24 seeds on both sides, and again on the branch with `ENCOMIENDA_DOCTRINA=0`;
  - customs and alcabala by good; the fleet's wheat landed, sold and spoiled; La Casa Flamenca and Casa Cubillana followed on the default roster, seed 1700.
- Defects put back in memory through a pytest plugin, against `test_staples_by_sea.py`, `test_cabildo.py` and the golden test (F6).

## Findings
1. **RED (run): two tests fail on the branch, pass on `main`.**
   - `tests/core/test_sim.py:325`, quick suite: at turn 8 the rule house Aserradero del Río writes a MARRY offer to the cast house Compañía de Algodón. It is still open at turn 10, so `assert not e.messages.open` fails. The test's own GREMIO offer does lapse.
   - `tests/agents/test_brain.py:84`, slow: Casa Aguirre's head dies, so `m.plan` is None. It passes with `MORTALITY_BY_AGE = [(200, 0.0)]`, the same fix the branch gave `test_memory_persistence.py`.
   - So five tests hang on the seed's draws, not the three the journal names (`ECONOMY_JOURNAL.md:1395`).
   - Repro: `python -m pytest -p no:cacheprovider "tests/core/test_sim.py::test_rule_houses_answer_offers_and_offers_lapse" "tests/agents/test_brain.py::test_house_memory_tabs_reach_the_prompt"` in each worktree.
   - Direction: set both apart as the other three were (check that the test's own offer lapsed; no deaths), and count them in the journal.
2. **AMBER (run): Stage 1.5 now sells every foreign cargo to the works, not only the fleet's wheat** (`c1600/systems/market.py:853`). The new branch takes any order with `agent_id == -1` and `is_import`:
   - the galera's cargo (`events.py:523`), the Governor's imports (`engine.py:1004`) and a failed importer's consignments (`engine.py:1054`) go to the works first;
   - in the runs: fresh fish 48, salted fish 3, cloth 17, tools 131, cacao paste 7 (1586 start, seed 42, 120 turns); raw cotton 12 (1600, seed 1700); indigo cake 4 (`ciudad`, seed 7). Before the branch, only households could buy these (Stage 2);
   - for the fish this is the opposite of E80's "imported staples are sold to the households before the works", in small amounts. `STAPLES_DESIGN.md` §8 does say the change is general;
   - Direction: limit the branch to the fleet's own orders (a flag on them), or ask Daniel whether the works may buy the galera's cargo.
3. **AMBER (run): such a sale pays the alcabala at the fixed rate, not the Governor's** (`market.py:859-860`).
   - It reads `PRODUCT_ALCABALA`/`ALCABALA_ORDINARIA` directly, where Stage 2 and `_alcabala_rate` scale it by his rate and apply the player's overrides.
   - Repro (scratch `taxrate.py`): after `set_alcabala_rate(0.12)`, a foreign cargo of molasses sold in Stage 1.5 pays 0.04; `_alcabala_rate(None, "molasses")` gives 0.12.
   - The wheat pays nothing either way (exempt), so only F2's goods are affected. The money is still explained.
   - Direction: call `_alcabala_rate(None, resource)`.
4. **AMBER (run): the journal's explanation of the smaller town is false** (`ECONOMY_JOURNAL.md:1404`).
   - "Maize pays no alcabala where bread did": bread is 0.00 in `PRODUCT_ALCABALA` (`config.py:54`), and on `main` it paid 0.0 in tax over 200 turns (1586 start, seed 1700).
   - **Answer to the first question.** The mechanism is E79's, confirmed. On 24 seeds at the 1586 start the Governor is in his investment mode on 124.5 turns on `main` and 100.6 on the branch (−23.9 ± 4.9). Across the 48 runs those turns go with the final town (correlation 0.95, about 103 people a turn), and 23.9 × 103 ≈ 2,460 covers the whole gap of 2,384.
   - What moves the chest is not settled. The doctrina is not it (`ENCOMIENDA_DOCTRINA=0`: +130 ± 395 people, investment turns unchanged). The customs fall from 1,117 to 570 over the run, about 2.7 a turn: bread is the only good that pays them, on both sides. The city's money is smaller too, over the run: 32,080 pesos (160 a turn) leave for the fleet's wheat, middle wages −16,838, house profits −13,317, exports −12,760.
   - Nothing I ran shows the branch doing something wrong here.
   - Direction: strike the alcabala sentence; Walter to trace the chest (Next).
5. **AMBER (run): the second question; the failures are half merchants, half works** (`ECONOMY_JOURNAL.md:1382`, `:1405`).
   - Of the 10 more failures over six seeds on the default roster, 5 are merchants (La Casa Flamenca +3, El Armador Criollo +2) and 5 are works: Casa Cubillana (cigars) +3, Botica de Extractos +1, Secadero de Quina Mora +1. Real Casa de la Moneda fails on all six seeds on both sides. So "mostly trading houses" is not borne out.
   - On seed 1700 Flamenca shipped the city's bread *out* on `main` (turns 11, 18, 22). On the branch it shipped maize and little bread, and its purse fell from turn 4. "No longer carry bread from the ships" reads the wrong way round, and it says nothing of the works.
   - I found no defect behind the failures. Whether it is the design working is CANNOT TELL from what I ran.
6. **AMBER (run): weak tests.** No test fails with any of these put back; at most the golden figures move:
   - the Governor's stimulus gives nothing (`GOV_STIMULUS_MAIZE_MAX=0`, `governor.py:828`): all pass. Stimulus mode is reached in none of the 48 runs at the 1586 start;
   - a holder's sold tribute never comes off its book (`encomienda.sell_tribute`): golden only;
   - the milpa's three knobs off (`farm.py:143-152`): golden only;
   - the council judging wheat against its base (`agent_actions.py:3651`): only `usual_price`'s own unit test and golden. The bread-cap test now pins flour to base, so it cannot see this.

   The other defects tried are caught by the new tests: the households-only flag ignored, the doctrina unledgered, the towns never pricing down, the customs of a Stage 1.5 sale sent out of the city.
   - Direction: one test each for the stimulus's maize and the Crown's share of it, for the tribute book over two turns, and for a miller councillor not moving a tasa on flour at its landed price.
7. **AMBER (run): two of the edits for the seed's draws are not needed.** On the branch's code, `main`'s own versions of `test_marriage_by_letter_moves_the_dowry...` and `test_the_council_moves_a_cap_on_dear_bread...` pass, alone and in their files. The cleared kin book and the flour pinned to base narrow them with no failure to answer.
   - The tax-cut edit is needed: on turn 3 Ahumadero El Humo moves a tasa on salted fish, at 10.34 against a base of 6.0, seed 1700, 1600 start. It is a one-turn spike: over 100 turns the six seeds' salted fish averages 4.43 to 4.77 against 4.67 to 4.91 on `main`. The edit hides no lasting regression.
   - The memory test's "no deaths" is needed and keeps its claim. The `test_needs.py` and `test_needs_n3.py` edits keep their claims: `main`'s versions fail only because the poor no longer eat bread.
   - Direction: put the two unneeded edits back, or say what they guard against.
8. **AMBER (read): numbers outside config.** `encomienda.py:102` and `:105` (0.5, "mostly unsold"; 0.5, "halfway"), `:119` and `:154` (0.5), `trigo.py:88` and `:93` (0.01). House invariant: constants live in `config.py`.
9. **AMBER (read): `docs/core/STAPLES_DESIGN.md:85`, "Taken home instead, the town ended 6,000 people smaller (the table below)".** §8 has no table. The journal gives 18,175 taken home, against 21,700 half and half (3,525 smaller) and 24,624 on `main` (6,449). Direction: say against what, and point at the journal.
10. **AMBER (run): the `frontier` scenario gets the full encomiendas.**
    - None of the three holders is on its roster, so all 1,500 tributaries go to the Crown. In an aldea of 650 the towns offer 1,200 maize a turn, and the Crown pays 8 a turn of doctrina from a chest of 3 to 35.
    - After 80 turns (seeds 7 and 42) the chest ends at 3 to 13 against 24 to 35 on `main`; the town is the same (887 to 922 against 887).
    - Direction: scale the towns to the scenario or switch them off there (Ask).
11. **AMBER (read): `tests/core/test_staples_by_sea.py:19`** says "the default city"; the fixture runs `cartagena_1600`.

## Acknowledged
- K4 (module state shared in a process): two engines interleaved gave the same logs; the new modules hold no module state.
- K10: `engine.run_turn` does not grow; the hooks are in `_town_regenerates`, `_houses_decide` and `_market_clears`.

## Checked and sound
- **Claim 1, money.** Worst unexplained 0.0 on every turn of every run:
  - the scorecards (24 + 24 seeds at 1586; 6 + 6 on the default roster) and the 72 chest runs;
  - the six probes, `frontier` and `ciudad` included;
  - the Governor in stimulus for 100 turns, a 40% tariff on wheat (customs 2,693 and 2,416 collected), and the takings sent home in part and in full.

  The doctrina appears as `middle:doctrina` (1,600 over 200 turns), the towns' takings as `the Indian towns' purchases`, and the fleet's wheat as `imports sold by foreign merchants`.
- **Claim 2.** No households-only order lost a unit in Stage 1.5 in six runs (checked around every call). The open part went to the works: grain 994 to 3,823 and flour 288 to 881 over 120 turns.
- **Claim 4.** Re-counted exactly. 1586 start, six seeds: `main` 0.724 / 0.652 / 24,624; branch 0.744 / 0.665 / 22,572. Default roster: `main` 2.67 failures and 21,309; branch 4.33 and 20,554. 24 seeds: 0.709 against 0.752, 23,977 against 21,593, 0.25 against 0.42 (0.417), 0.936 against 0.896. Every other cell of both tables matches.
- **Determinism.** A save and load mid-run gave turn logs equal to a straight run (1586 start, seed 42; default, seed 7; `frontier`, seed 7). So did two engines in one process and two hash seeds.
- **The design page's numbers against the code:** the towns and sizes, the 0.2 tasa (300 a turn), six turns of granary, 2 a turn of doctrina, 0.8 a tributary of the towns' own maize, 3% and 5%, a yield of 9 against 1.5, 88 fields, 2 turns, the line at 1.0, 25 and 20 a turn for 6 turns at 8,000, FOB × 2.2 = 1.54 × base. The fever event exists ("Yellow Fever Outbreak") and the towns do shrink (404 of 500 at turn 120).
- The holders' tribute is never offered twice, and no maize stock goes negative. The only negatives seen are tiny ones on La Casa Flamenca (livestock, cotton and gold dust, under 0.001), which this change does not touch; I did not check whether `main` has them too.

## Not checked
- The journal's probe figures from intermediate settings (tasa alone 0.591 / 18,986; tasa 1.0; the spend splits): those states are not in the code now.
- GitHub's check: there is no pull request yet.
- Which part of the chest's loss moves the line (F4): not traced.

## Asks
- F2: may the works buy the galera's and the Governor's imported cargo in the wholesale stage (as the branch now does), or only the fleet's wheat?
- The standing order lands far more wheat than sells. At the 1586 start (seed 1700, 200 turns, 32 fleets) 20% of the flour sells and 49% spoils in store; on the default roster 28% and 41%. Should Sevilla's next order shrink while unsold wheat is in store, or is the glut intended?
- F10: should the encomiendas scale with the scenario's town, or stay off outside the Cartagena starts?

## Next
- Next: Walter - trace the Governor's chest ratio (the investment-mode turns, `governor.py` near line 541) on the branch against `main`, 1586 start: which income or spending line moves it across 1.5.
- Next: Bruno - the default roster's failure counts (`eval_econ_staples-by-sea-default.json` against `-capacity-default.json`) and the journal's "mostly trading houses".

## State I left
- Scratch subfolder `_crew_scratch/tomas/` in the `c16-maize` worktree: deleted at the end. Nothing written in `scriptoutputs/` or `logs/`.
- The `c16-grain` worktree: runs only, with `PYTHONDONTWRITEBYTECODE`; nothing written.
- The Docker container of `test_fast.py` removed itself.
- My first four local pytest runs had no `--basetemp`, so pytest made folders under the user's temp folder (pytest-of-<user>); later runs used the scratch folder. Those temp folders are left.
- This note is not committed.

## About my brief
- The brief's level 1 and 2 flow says "read GitHub's check"; at level 3 with no pull request, running `tools/test_fast.py --all` (about 3 minutes here) was the quickest gate, and worth saying.
- The guide's `-p no:cacheprovider` line could add `--basetemp` inside the scratch folder: without it, pytest writes to the system temp folder, which this machine forbids.
- `--basetemp` inside the repository then breaks `test_bake_off.py::test_a_sheet_carries_no_folder_of_this_machine`, so the scratch folder is not a neutral place for it either.
