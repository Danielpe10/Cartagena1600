# c16-qa — branch `class-purses` (each class buys from its own purse, E39) — 2026-12-09
**Status:** AMBER. The claims hold in every case I tried and the gate passes. Four things are weak: the guild test no longer tests sharing; the off switch, the guild cap and most of the class split have no test of their own; a negative class purse is refunded from nothing; two magic numbers are new.
**Looked at:** commit f1747c0 on `class-purses` (one commit on 22d75db, PR #58); working tree clean.

## Bottom line
Money balances in every run I made (4 rosters, both starts, eras 1600/1650/1780, purses on and off, a player added, save and load in the middle, two engines in one process). No class purse went negative in any natural run. The journal's scoreboard reproduces exactly on all three builds.

Before merging:
- Put a real sharing check back in the guild test (finding 1).
- Add tests for the off switch and the guild cap (finding 2).
- Stop a negative purse being refunded (finding 3).
- Move the 0.6/0.3/0.1 into config (finding 5).

Finding 4 (the middle class's money sits idle) is not a bug in the code. It belongs in the journal's Open list, and it may be why the early failures happen.

## What I ran
All runs used the interpreter the caller named (python3, 3.13), on scenario `cartagena_1600` unless I name another. Exported trees of 22d75db and b47e923 went into my scratch subfolder (`git archive`).
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: unchanged.
- Full suite: 530 passed in 232 s. The same files in reverse order: 530 passed in 258 s. `tests/test_class_purses.py` alone: 5 passed.
- Matrix with purses on, 80 turns, seeds 1700 and 7: rosters `default`, `frontier`, `ciudad` and `cartagena_1600`, plus `cartagena_1600` with era 1650 and 1780. Each at the 1600 and the 1586 start, 24 runs in all. Worst unexplained 0.0; no purse below 0 in any turn.
- Purses off against 22d75db, seeds 1700 and 42, 40 turns, and seed 1700 over 200 turns (finding 6).
- Mutants put in memory through a pytest plugin (`-p mutant`). Each was run on `test_class_purses`, `test_substitution`, `test_contentment_and_interest` and `test_sim` without the slow tests, and then on the golden test (results in findings 1 and 2).
- `tools/econ_scorecard.py` on f1747c0, and copied into the 22d75db and b47e923 trees. Six seeds, 200 turns, about 16 s each.
- 1600-start check on three rosters (`default`, `ciudad`, `cartagena_1600`): seeds 1700 and 42, 100 turns, new code against `main`.
- Probes:
  - all three purses set to 0 at turn 5; the poor's purse set to -500;
  - the guild test's six turns, logged offer by offer;
  - each class's purse over 200 turns;
  - the merchants that failed;
  - save at turn 15 then load and run 8 turns;
  - a save with `CLASS_PURSES=False` loaded under True;
  - PYTHONHASHSEED 1 against 99;
  - `default` with a player added, 30 turns.

## Findings
1. **The guild test passes with sharing removed** (run). `tests/test_sim.py:479`. With `GremioBook.shares` patched to return `{}`, `test_gremio_forms_holds_the_floor_and_shares_the_market` still passes. The reason given for the change is true. On turn 10, Compañía de Algodón asks 24.27, above the band's top of 24.12 (24 × 1.005), so `shares` stands down and Casa Aguirre, at 24.0, takes all 6.4 units. On 22d75db Algodón asked 23.95 and the two split 2.9/2.9. On turns 5 to 9 the offer is short of demand, so no member is ever capped. In this run, then, sharing never acts on any of the six turns. Summing over the turns turned "shared, not cheapest-first" into "both sold at some point". This hides no regression: `gremios.shares` did not change. What it loses is the only test that sharing happens. Reproduce: `MUTANT=noshare PYTHONPATH=_crew_scratch/tomas python3 -m pytest -p mutant tests/test_sim.py -k gremio_forms`, with the plugin patching `c1600.systems.gremios.GremioBook.shares`. Direction: test sharing on a constructed market where both members sit inside the band, as `test_class_purses` does.
2. **The new behaviour is mostly untested** (run). These mutants passed every non-slow test in the four files:
   - the guild cap reckoned on full want instead of `_can` (`market.py:1027`);
   - the price spill all given to the poor (`market.py:1170`);
   - the back path not credited to `class_bought`;
   - `class_shares` without headcount weighting (`town.py:942-943`);
   - kitchen demand shared like the rest (`town.py:1223`).

   The golden test catches four of these, but only as "figures moved", which `--update` clears. The guild-cap mutant survives the golden test too.

   No test sets `config.CLASS_PURSES = False`. The off switch is claimed to restore the pooled path, and the earlier re-check had already asked for tests on switches (`2026-12-09_c16-qa_economy-demand-review-recheck.md`).

   Direction: one small test per rule. Cover the guild cap with one class short of money, the off switch, the headcount weighting after a change to `strata_fracs`, the kitchen being the class's own, and the per-class spill.
3. **A negative class purse is refunded from nothing** (run, with state forced). `market.py:1254`: `pay = min(spent[c], town.strata_gold[c])`. When a class's gold is below 0, its purse counts as 0 (`max(0.0, …)`), so it spends 0. `pay` is then the negative balance, and `strata_gold[c] -= pay` brings it back to 0.
   - Poor set to -500 after turn 5 (seed 1700): turn 6 has unexplained 500.0 and `strata_spent.poor` = -500.
   - Only the `unlimited` path (all three purses at or below 0) drives a purse below 0. All three set to 0 after turn 5: turn 6 leaves high at -27.7, and turn 7 has unexplained 27.7.

   No natural run reached this state (the 24-run matrix, 6×200 turns of scorecard, the 30-turn player run).

   Old code was worse in that state: its unlimited turn deducted nothing and showed unexplained 1,079. Breaks E9 once reached. Direction: clamp the pay at 0 from below, and in the unlimited case decide on purpose whether a purse may go negative.
4. **The middle class's money piles up unspent** (run). With purses on, the middle purse peaks at 6,978 to 27,666 on every seed (1700: 8,612; 42: 6,978; 7: 27,666; 11: 9,490; 99: 8,869; 123: 9,347). It peaks between turns 30 and 150. With purses off it stays near 1,300 to 2,700.

   Seed 7, turn 80:
   - The middle holds 14,924 against an income of 1,441 a turn, and wants 2,450 at the day's prices.
   - What it does not buy is short goods, not goods it cannot afford: bread 3.7 bought of 24.3, sausages 17.7 of 27.8.
   - The high class wants 7,288 and earns 879.

   On seed 7 the middle still holds 23,659 at turn 200, about 10% of the money stock. This explains the houses' share of 0.856 on that seed. `STRATA_SAVINGS_CAP_MIDDLE` (10,000) is not applied (`town.py`, "No cap"). The journal does not mention any of this. Direction: add it to the journal's Open list, and treat each class's income against its demand as part of E39's evidence.
5. **Magic numbers** (read). `town.py:938` `{"poor": 0.60, "middle": 0.30, "high": 0.10}` and `town.py:963` repeat `config.STRATA_POOR_SHARE` / `STRATA_MIDDLE_SHARE` / `STRATA_HIGH_SHARE` (config.py:1324-1326). Bends the config invariant. Direction: read them from config.
6. **The off switch is close to 22d75db but not identical** (run). With `CLASS_PURSES=False`, seed 1700 differs from 22d75db from turn 2:
   - a merchant's `salted_fish: 0` key;
   - trade quantities written as `9.0` against `9`;
   - one zero-quantity STOCK trade on turn 3.

   Money and contentment first differ at turn 108 (128,501.80 against 128,501.81). By turn 200 seed 1700's scorecard moves: contentment 0.763 against 0.772, spending ÷ asked 0.295 against 0.309. Failures are the same, and the other five seeds match exactly. The likely source is `share()` with one class: `q * w / w` is not always `q` in floating point (`market.py:996`). The guild cap change (`_can`) also reaches the off path, though it did not move this run. Nothing claims the two are identical, but "restores the pooled path" will be read that way. Direction: when only one class is live, take `q` itself.
7. **Document details** (run/read), all in `docs/core/ECONOMY_JOURNAL.md`:
   - "Two tests changed" leaves out `tests/test_substitution.py`, where two tests changed. One of them, `test_substitutes_after_the_luxuries_when_asked`, now draws on the high class's purse instead of the poor's.
   - "Bread … about 0.26 to 0.30 for the poor (seeds 1700 and 42)" reproduces only for turns 150-200 (0.26 / 0.30). Over turns 1-200 it is 0.38 / 0.40, and the window is not given. In those runs the middle and the high have the same fill as the poor, or nearly.
   - The "1600 start … two seeds" figures reproduce exactly with seeds 1700 and 42, which the entry does not name.

   Direction: name the window and the seeds, and list the third test file.

## Acknowledged
- K3: an older save is refused by code version (a 22d75db save loaded under f1747c0).
- K5: the golden run does not reach the other scenarios, failed houses or later eras. I ran those by hand above.

## Checked and sound
- Money: unexplained 0.0 in every natural run listed. `strata_spent` matches the town's trade value within the rounding of trade records (3,582.84 against 3,586.79 in one turn).
- The class split: `_class_frac` and `class_shares` sum to 1 for every good on every turn (seed 42, 60 turns). The shares follow `strata_fracs`: bread goes from 0.597/0.299/0.104 to 0.498/0.398/0.104 when the poor's share is moved to 0.5. Promotion never fired in 60 turns, so that path is unexercised in runs. Every `CLASS_BUYER` good has no row (no dead entry). Goods shared by headcount in `cartagena_1600`: cured_tobacco and molasses.
- An empty class purse buys nothing while the others buy their part. A poor class with no money does not pay for chocolate.
- Contentment: no double count found. Substitute purchases credit the replaced good, not the substitute. The back path and the substitute's need are disjoint. Everything is capped at the basket.
- Determinism: PYTHONHASHSEED 1 and 99 give identical logs. Two engines interleaved give the same log as one alone. A save at turn 15 reloaded gives the same 8 turns. A save made with purses off refuses to load under on (config check).
- The guild test's stated reason (finding 1) is true.
- Scorecards: main 25, PR #58 31, class purses 21 reproduce exactly, as do every journal figure in the scoreboard. In the 1600-start check, failures went 16 → 13 and population fell 4 to 8%: reproduced.
- The early failures:
  - seed 42: La Casa Flamenca, turn 78;
  - seed 7: La Casa Flamenca, turn 80;
  - seed 123: El Armador Criollo, turn 65.

  Both are `Merchant` houses that sell nothing to the town. With purses off, Flamenca on seed 42 recovers to 913 by turn 30 and ends turn 80 at 1,481. With purses on it never gets above about 280 after turn 10 and ends at -171. It also buys about a third of the chocolate (216 against 841). Why: CANNOT TELL. It falls in the same window as finding 4.
- `engine.run_turn`, `play_server.py` and `export_html.build_html` were not touched.

## Not checked
- What `econ_scorecard`'s "spending ÷ asked" measures. From reading: the numerator includes substitute purchases, which the denominator (`_last_demand`) leaves out, and the asked quantities are priced after clearing. I did not measure how much this moves the figure.
- Agent casts beyond the golden scripted run.
- A promotion actually firing during a run.

## Asks
- When all three purses are empty (the `unlimited` path), should households buy on credit, so a purse can go negative and be repaid from the next wages? Or should they buy nothing, or buy as today and the sellers be paid from nothing?
- Should a class's surplus be able to buy another class's unmet wants (for example, the middle buying for the high)? Or is the middle's idle purse the intended result of E39?

## Next
- Next: Bruno - the middle purse (finding 4) against `money_stock` and the houses' share, seed 7, turns 30-150, purses on and off.
- Next: Bruno - La Casa Flamenca's export revenue and purchases, seed 42, turns 10-80, purses on and off: why it fails with class purses.

## State I left
`_crew_scratch/tomas/` deleted when finished. It held the scripts, the two exported trees and the saves. The runs ran in clean rooms with the decisions file sent nowhere. The test suite runs appended to `logs/` as usual. I saw no files of others.

## About my brief
The caller asked for `python3 -m pytest -q`. I added `-p no:cacheprovider`, as the guide asks. Neither the brief nor the guide says the scorecard takes about 16 s for six seeds of 200 turns here, so re-running whole scorecards is cheap and worth doing.
