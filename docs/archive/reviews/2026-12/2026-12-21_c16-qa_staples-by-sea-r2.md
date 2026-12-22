# c16-qa — staples by sea (E80, S1 and S2), branch `staples-maize`, re-check — 2026-12-21
**Status:** AMBER — the gate passes and the fixes hold in every case tried (F1, F2, F7, F8, F10 and F11 fixed; no peso unexplained; only the fleet's wheat reaches a works). What is left is in the journal, where the current branch is described with round 1's figures, one rate rule that now differs between two stages of the market, and two small test gaps.
**Level:** 3 (asked: 3). **Round:** 2 on this topic. **Took:** about 15 min (first command 20:18, last 20:33).
**Looked at:** commit b269df0 on `staples-maize` (since 2098fd0: c564d14, 3e607d1, b269df0); working tree clean. `main` for comparison: 702d21d and 2098fd0 exported into the scratch folder with `git archive`.

## Bottom line
It can go to a pull request after the journal is brought up to date: its "Why the town is smaller" paragraph and its default-roster failures are round 1's figures, measured on code the branch no longer has (R2-3). The conclusion still holds on today's code. Two more things, both small: with a per-good alcabala set, the mill pays it on the fleet's wheat and the households do not (R2-1), and two of the fixes have no test that fails when they are undone (R2-2).

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, `golden.clean_room`, pytest with `--basetemp` under `logs/` and `-p no:cacheprovider`. City named for every figure.
- **Gate:**
  - `tools/build_ontology.py --check`: up to date. `ruff check --no-cache .` in the game's Docker image: clean. `tools/golden.py`: "golden run unchanged".
  - `tools/test_fast.py --all --workers 12`: 1 failed, 1182 passed, 4 skipped in 103 s. The failure is `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash` (the container has no git history); it passes locally.
- **Round 1's reproductions:** the two F1 tests, the new and changed test files, and `main`'s two tests that F7 put back: 56 passed.
- **The quick suite in reverse file order, one process:** 7 failed, 1058 passed in 332 s. These are the same seven as in round 1 (flask, `test_seat.py`, `test_structure.py`, and `test_bake_off.py` because of a basetemp inside the repository). None of them comes from this change.
- **Defects put back in memory** through a pytest plugin, run against `test_staples_by_sea.py`, the elasticity test and the offers test (R2-2, F6).
- **Probes** (scratch scripts). The first three record Stage 1.5's foreign sales by good, the households-only orders around Stage 1.5, the fleet's wheat landed and sold, unexplained money, and the Governor's modes:
  - `cartagena_1600` at the 1586 start: seeds 1700 and 42, 120 turns; 24 seeds, 200 turns.
  - `cartagena_1600` at the 1600 start, seed 1700, 120 turns. `default`, seeds 1700 and 42, 120 turns, and six seeds, 150 turns.
  - `frontier`, seeds 7 and 42, 80 turns. `ciudad`, seed 7, 80 turns.
  - The Governor held in stimulus for 100 turns (the three ratchet lines at 0), 1586 start, seed 1700.
  - Per-good alcabala of 0.10 on grain and flour, 30 turns, 1600 start, seed 1700.
  - On `main`: 24 seeds at the 1586 start, with the investment-mode turns counted.
  - At 2098fd0: six seeds with the towns' takings sent home.
  - Bread and cured meat bought at elasticity 0 against −8, on the branch and on `main`, seeds 1700, 42, 7 and 3.
- **Determinism:**
  - A save and a load in mid-run: 1586 start, seed 42, saved at turn 13; `default`, seed 7, at 17; `frontier`, seed 7, at 13.
  - Two engines interleaved in one process.
  - Two `PYTHONHASHSEED` values on 60-turn runs.

## Round 1's findings
| | Was | Now |
|---|---|---|
| F1 | two tests failed on the seed's draws | **Fixed** (run). Both pass. With offers made never to lapse by age (plugin), the narrowed lapse test still fails. |
| F2 | Stage 1.5 sold every foreign cargo to the works | **Fixed** (run). In 13 runs over five scenarios and both starts, Stage 1.5 sold only grain and flour from abroad. No foreign order other than the fleet's carried `to_works`. With `to_works` defaulting to True, the new test fails. |
| F3 | that sale paid a fixed alcabala | **Changed** → R2-1, R2-2. The rate now follows the Governor's level and the player's overrides, as asked. Stage 2 still uses the old rule for the same cargo, and no test pins the rate. |
| F4 | false alcabala sentence | **Fixed** (read). The sentence is struck. The paragraph that replaced it carries stale figures → R2-3. |
| F5 | who fails | **Changed** → R2-3. The 1586 list re-counts exactly on 24 seeds. The default roster's list is round 1's. |
| F6 | weak tests | **Mostly fixed** (run). The stimulus (maize in place of grain, no Crown stock, unledgered), the tribute book, each of the milpa's three knobs, the council against base, and the fleet's flag left unset are each caught. One part is still open → R2-2. |
| F7 | two needless edits | **Fixed** (run). `main`'s versions are back and pass. |
| F8 | numbers outside config | **Fixed** (read). No literal is left in `encomienda.py` or `trigo.py` but 0 and 1. |
| F9 | "the table below" | **Fixed** (read). The figures are now named, but the "six seeds" attached to them cannot be checked (Not checked). |
| F10 | the frontier's Crown towns | **Fixed** (run). There are no towns on `frontier`. After 80 turns the chest is 40.9 and 8.8, against 24.5 and 35.3 on `main`; the town is 853, against 887. |
| F11 | fixture docstring | **Fixed** (read). |

## Findings
1. **AMBER (run): with a per-good alcabala set, the works and the households pay different rates for the same fleet cargo.**
   - Where: `c1600/systems/market.py:862` against `:1111-1114`.
   - Stage 1.5 now calls `_alcabala_rate(None, resource)`, which applies the player's per-good rates. Stage 2 prices a seller-less sale as `PRODUCT_ALCABALA × the Governor's ratio` and ignores them.
   - Repro (scratch `taxrate.py`): set `e.directives.alcabala_rates = {"grain": 0.10, "flour": 0.10}` (`cartagena_1600`, seed 1700, 30 turns). The fleet's grain and flour sold to a works pay 0.10; the same goods sold to the town pay 0.0. Unexplained money: 0.0.
   - The rates are reachable through the server's directives route (`play_server.py:269`). This is the change I asked for in round 1; the other stage was not changed with it.
   - `STAPLES_DESIGN.md` §8 calls Stage 1.5's rule "the market's rule for a sale", but the market has two.
   - Direction: one rate function for a sale with no house on the selling side, used by both stages.
2. **AMBER (run): two fixes no test sees.**
   - **The tribute test's "no more than was offered" case cannot fail.** `tests/core/test_staples_by_sea.py:245`: the book (70) equals what was posted (70), so taking off all that was sold, uncapped, also ends at 0. The test passes with the cap removed from `sell_tribute` (plugin `tribute_nocap`).
   - **No test pins Stage 1.5's rate.** Every test passes with the old fixed rate put back in for a seller-less sale (`rate_fixed`): `test_staples_by_sea.py`, `test_market_households.py`, and a grep of `tests/` for `_alcabala_rate` and `set_alcabala_rate`. The wholesale test checks `mill.gold` against `rec.tax_paid`, which is the same figure (`:187`), and wheat is exempt.
   - Direction: post less than the book (inventory under it) before selling more than was posted; for the rate, use a taxed good, or a per-good rate on grain.
3. **AMBER (run): the journal describes today's branch with round 1's figures** (`docs/core/ECONOMY_JOURNAL.md`).
   - **`:1397`.** "100.6 on the branch (−23.9 ± 4.9) … correlation 0.95, about 103 people a turn". Those were measured at 2098fd0. At b269df0 (24 seeds, 1586 start, 200 turns): **106.9** turns in investment mode against 124.5 on `main` (−17.6 ± 4.4); correlation **0.91** over the 48 runs; **105** people a turn. The conclusion stands: 17.6 × 105 ≈ 1,850, which covers the gap of 1,650.
   - **`:1403`.** "About 160 pesos a turn leave the city for the fleet's wheat" was round 1's figure, with 20 flour. Now it is **87** a turn (17,392 over 200 turns, 1586 start, seed 1700, customs 0).
   - **`:1385`.** The default roster's extra failures name Botica de Extractos, which fails on 3 of 6 seeds on both sides now. Against `eval_econ_staples-capacity-default.md` the branch adds La Casa Flamenca +2, Casa Cubillana +1 and Secadero de Quina Mora +1, and loses La Compañía Sevillana −1: 19 against 16.
   - **`:1426`.** "Bread … no longer shows the curve in eight turns" holds for seed 1700 only. In eight turns on seeds 42, 7 and 3, bread at 0 against −8 is 146.6 / 111.4, 103.6 / 97.0 and 135.9 / 126.8. On seed 1700 over 30 turns it is 572.8 against 404.6. The test's own docstring scopes it to seed 1700 correctly.
   - **`STAPLES_DESIGN.md:98`.** "Four fifths of it went unsold and spoiled" merges two figures: 80% went unsold, and 49% spoiled in store.
   - Direction: re-measure the paragraph on today's code, or say it is round 1's; fix the three lines.
4. **AMBER (run): the scorecards name a commit whose code does not give their figures.** `scriptoutputs/eval_econ_staples-by-sea.md:3` and `-default.md:3` say commit `2098fd0`. At 2098fd0 the six seeds give 22,572 (round 1). The figures written (22,678, and 20,520 on the default roster) are the fixed code's: I re-ran them at b269df0 and every seed matched exactly. So did the 24-seed `logs/sc_branch24b.txt` (22,327, failures 17).
   - Direction: re-run after the commit, or have `econ_scorecard.py` mark a dirty tree.

## Checked and sound
- **Every scorecard figure in the journal**, against `eval_econ_staples-by-sea.md`, `-default.md` and the 24-seed output. All 18 cells of the branch's six-seed tables match. The 24-seed poor food 0.746, contentment 0.654, population 22,327, failures 0.71 (17 in 24 runs; 6 on `main`) and share 0.892 match. The 1586 list of who fails re-counts exactly: Flamenca +3, Sevillana +2, Contrabandista +2, Dulcería de Ibarra +2, Armador +1, Genoveses +1. The open gap of 1,650 = 23,977 − 22,327.
- **Money:**
  - worst unexplained 0.0 on every turn of every probe: the 24 + 24 seeds, the six default-roster seeds, `frontier`, `ciudad`, the forced stimulus (100 turns in stimulus) and the per-good rate run;
  - no households-only order lost a unit in Stage 1.5 on any of these runs.
- **The resized standing order:** at the 1586 start, seed 1700, 200 turns, 1,108.8 of 1,472.4 flour sold (75%), so "about three quarters" holds for the seed it names. On 24 seeds the mean is 0.60 (lowest 0.28); see Asks.
- **The elasticity test (the caller's question).**
  - The swap keeps the claim, "the market reads OFFER_ELASTICITY". The test fails with the elasticity ignored (`.get` returning the default) and with `DEMAND_AT_OFFER_PRICE` off. Cured meat at 0 buys more than at −8 on all four seeds tried on the branch, by 14 to 24 units. On `main`, one seed gave 68.1 against 68.1.
  - It hides no regression in how bread is sold. On seed 1700 the curve binds on bread: turn 2 sells 0.4 at −8 against 5.7 at 0, and turn 6 sells 2.4 against 5.7. The bakery's small stock is then bought out a turn or two later at either slope, because the reference price follows last turn's price. Over eight turns supply caps the total. Bread is dearer on the branch (14.5 to 23.7, against 10 to 18.7 on `main`), as the design intends.
- **The refactor of `_stimulus_food`** is the old block line for line, plus the return value.
- **`found()`** returns [] only when no holder is in the roster; a partial roster still gives the Crown its towns (test and run).
- **Determinism:** the save and load runs gave turn logs equal to a straight run on all three scenarios. Two engines interleaved gave equal logs, and so did hash seeds 1 and 77 (two scenarios, 60 turns).
- **The golden file** has a reason line for the re-baseline (`rule_city.json:429`).

## Not checked
- The design page's "18,175 against 21,700 (six seeds)". The journal does not mark these probes as six seeds. At 2098fd0, with the takings sent home, six seeds give 18,552 and seed 1700 gives 17,066. The probe's other settings are not in any commit. CANNOT TELL.
- GitHub's check: there is no pull request yet.
- Whether the `to_works` flag survives a save made at 2098fd0 and loaded now. The class default is False, so the works would not buy the open part for one turn. Saves of that commit were not shipped.

## Asks
- The fleet's grain on the default roster (1600 start, seed 1700, 200 turns): 31% of what landed sold and 4,153 were in store at the end, against 75% at the 1586 start. Size the grain to the roster too, or leave the glut as the first guess?

## Next
- Next: Bruno - the journal's investment-mode turns and fleet outflow (`ECONOMY_JOURNAL.md:1397`, `:1403`) against a fresh 24-seed run at the branch's head, once R2-3 is done.

## State I left
- Scratch in the worktree's `logs/tomas_r2/` (scripts, the exports of 702d21d and 2098fd0, run outputs) and `logs/pt2/`: deleted at the end. `logs/pt/` (the basetemp the caller named) is left; pytest clears it on its next run.
- The test runs wrote `logs/_test_decisions.jsonl` and `logs/_test_runs/` (git-ignored); left.
- No temp folder was used. The Docker container of `test_fast.py` removed itself. Working tree clean; this note is not committed.

## About my brief
- The caller asked for a "Round 2" section added to round 1's note. The guide says "one round, one note", and `tools/review_rounds.py` counts notes by name, so this round is filed as `-r2` and the first note is unchanged.
- `econ_scorecard.py` stamps HEAD's hash on figures from a dirty tree (R2-4). The guide's "numbers in a document are claims" would be easier to keep if the tool said so.
- Two of my own pytest runs, run at once, shared one `--basetemp`. pytest clears that folder at start, so a concurrent run fails at setup. Parallel runs need one folder each, and the guide could say so.
