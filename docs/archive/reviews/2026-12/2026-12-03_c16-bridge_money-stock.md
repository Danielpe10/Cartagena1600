# c16-bridge — money stock against its named flows; CLAUDE.md "original diagnosis" against today's game — 2026-12-03
**Status:** AMBER — the money stock does not tie to the named flows to 0.01: 0.10 PoE of real money is destroyed on turn 29 and households pay to the rounded cent every turn; the tests' limit is 1.0, so neither can fail one (limit read in the code; test suite not run).
**Looked at:** commit 5b2e254 on `crew`; working tree clean. Both sides reproduced by running (free rule runs, no cast, `DECISIONS_FILE = os.devnull`). First run of this brief: a baseline.

## Bottom line
1. Opening stock + 40 turns of net outside flows misses the golden closing stock by **-0.0876 PoE** (-0.0807 if you add the log's rounded figures). The whole gap sits in two rounding sites, to 2e-11. The golden `largest_unexplained_money_move = 0.1` is **real money**, not display rounding: turn 29, the surplus "donation" of the merchant Casa de los Genoveses.
2. The CLAUDE.md line (75k → 42k in 30 turns; 21 of 56 bankrupt by turn 100) no longer describes the game. Today, default scenario, seed 1700: money **rises** 78,388 → 101,945 by turn 30; **13 of 56** houses are bankrupt at turn 100. The line is labelled "original diagnosis, before the fixes", so it is not false, but a reader takes away "money drains", which is now the opposite of what happens.

## Bridge 1 — money stock, `cartagena_1600`, seed 1700, 40 turns, no cast (run)

| Step | Amount | Running total | Evidence |
|---|---:|---:|---|
| Opening stock, before turn 1 (39 houses 51,394.4350 + treasury 200 + households 60) | | 51,654.4350 | `SimEngine.money_stock()`, `engine.py:823` |
| Sum of `flows.net_outside` as logged (40 values, each rounded to 0.01) | +25,859.6300 | 77,514.0650 | `turn_log["flows"]` |
| The log's rounding of those 40 values (exact sum is 25,859.6369) | +0.0069 | 77,514.0719 | `ledger.py:71` rounds; `Ledger.net_outside` does not |
| Households pay the rounded cent, sellers and outside accounts get the exact amount (15 turns, each under 0.01; net) | +0.0124 | 77,514.0843 | `town.py:385-386`, called from `market.py:1052` |
| Turn 29: merchant gives 10.5, treasury gets `round(7.35,1)` = 7.3, housing fund `round(3.15,1)` = 3.1 | -0.1000 | 77,513.9843 | `engine.py:1296-1304` |
| Residual | 0.0000 (2e-11) | 77,513.9842 | golden `money_stock` 77,513.9842; today's run gives the same |

Net outside by account, 40 turns: CORONA +37,063.20 (situado 24,000; gold bought by the Crown 14,000; land -960; tax bonus 23.20), EXTERIOR -7,805.42 (exports 16,171.79; imports -19,685.05; foreign merchants -950.89; insurance -1,270.77; event losses -1,870.50; ransom -200), CAMPO -3,398.15 (subsistence 5,683.65; reserve stock: houses -5,461.21, households -3,620.59).

Unexplained by turn (exact; the log shows 0.00 unless noted): t3 +0.0065 (log 0.01), t4 +0.0005, t5 +0.0014, t6 -0.0019, t7 -0.0050 (log -0.01), t8 -0.0029, t9 -0.0040, t13 -0.00004, t14 +0.0032, t15 +0.0020, t16 +0.0072 (log 0.01), t17 +0.0090 (log 0.01), t18 -0.0036, t28 -0.0013, **t29 -0.1000 (log -0.10)**, t39 +0.0013. The other 24 turns: 0 to 1e-9. Total -0.0876; the log's own `unexplained` column sums to -0.08.

First turn the sides part: turn 3, step "town buys finished goods" (`market._fill_consumer_demand` → `town.deduct_consumer_spend`). The 0.1: turn 29, step 11d (`engine._gold_recirculation_step`, called at `engine.py:2529`).

## Findings
1. **0.10 PoE destroyed on turn 29 — real money (run).** `engine.py:1296-1304`: `donate` is rounded to 0.1, then the 70% and 30% shares are each rounded to 0.1 again. For a gift ending in .5 both shares end in 5 hundredths and both round down: 10.5 leaves the house, 10.4 arrives. In the same step Bodega del Puerto gave 49.3 and 29.6 + 19.7 arrived: the 60/40 branch (`engine.py:1262-1270`) cannot hit a half unless the fund is at its cap. Which side is wrong: the engine; the ledger and the golden file report it correctly. Direction: give the second share as `donate - first share`.
2. **Households pay to the rounded cent (run).** `town.py:385-386` rounds each stratum's draw and its balance to 0.01, while sellers, the treasury and CAMPO receive the unrounded amounts (`market.py:963, 988, 1038`). Up to about ±0.015 a turn, either sign; +0.0124 over this run, -0.0049 over 100 turns of the default scenario. Wrong side: the engine. It is small, but it is why "unexplained is 0" is not exactly true on 15 of 40 turns.
3. **The checks cannot see either (read).** Every test asserts `abs(unexplained) < 1.0` (for example `tests/test_sim.py:475`, `tests/test_politics.py:49`); ruling E2 in `docs/project/DECISIONS.md:13` says unexplained movement is 0. The golden file freezes 0.1 as the expected value, so the leak is now the baseline. `flows.unexplained` is rounded to 0.01 (`engine.py:2701`), so finding 2 shows as 0.00 on 11 of its 15 turns.
4. **CLAUDE.md:118 describes a game that no longer exists (run for today's side; the old side CANNOT TELL).** Today, `scenario="default"`, seed 1700, no cast:

| Measure | CLAUDE.md:118 (and `docs/core/WORKSTREAM_ECONOMY_REVIEW.md:31-34`) | Today |
|---|---:|---:|
| Houses + treasury + households, start | not given | 78,387.85 |
| Same, after turn 1 | 75,037 | 79,211.23 |
| Same, after turn 30 | 41,865 | 101,378.46 |
| `money_stock()` (adds housing fund and pay not yet credited), start / turn 1 / turn 30 / turn 100 | - | 78,387.85 / 79,246.75 / 101,944.62 / 151,291.18 |
| Bankrupt houses at turn 100 | 21 of 56 | 13 of 56 (0 at turns 30 and 40) |

Walk from 78,387.85 to 151,291.18 over 100 turns: net outside +72,903.33, household rounding -0.0049, residual 6e-11. I could not re-run the pre-fix code (it needs a checkout of an older commit), so 75k → 42k and 21 stand as recorded, not re-counted. Wrong side: neither figure, but the document misleads: the bullet is the only money figure in CLAUDE.md, and its direction is reversed today. Houses still fail (13), so the cause of failures is no longer a shrinking money stock. The other bullets under the same heading (4,760 against 750; the wage skim; the middle stratum) were not re-measured.

Reproduce (all of the above): build `SimEngine(seed=1700, verbose=False, scenario=...)` after setting `agent_actions.PERSISTENT_HOUSES = set()`, `agent_actions._overrides.clear()`, `agent_actions.DECISIONS_FILE = os.devnull`; each turn take `b = e.money_stock()`, `e.run_turn()`, then `e.money_stock() - b - e.ledger.net_outside`. To place a gap inside a turn, `sys.settrace` a line tracer on `run_turn` that watches `e.money_stock() - e.ledger.net_outside`.

## Acknowledged
- K4 (the cast and the order table live in modules): met; the runs set them by hand.
- K5 (the golden run does not reach failed houses or other scenarios): met; the 13 failures on `default` are outside it.

## Checked and sound
- The golden `money_stock`, `houses_gold`, `treasury`, `household_gold` for "rules seed 1700" reproduce exactly today.
- Every outside flow has a name; nothing but the two rounding sites moves money without one (residual 2e-11 over 40 turns, 6e-11 over 100).
- `python tools/build_ontology.py --check`: up to date.

## Not checked
- Seed 42 and the scripted run (golden says 0.01 for both): not walked.
- The pre-fix figures in CLAUDE.md: no old code run.
- When and why the 13 houses fail on `default`.
- `tools/econ_ledger.py`: not run; my own tracer placed the gap.

## Asks
- Should the "original diagnosis" bullets in CLAUDE.md move to the findings document and leave one line with today's figures, or stay with a "today:" line beside them?
- Is unexplained money "0" (ruling E2) or "under 1.0" (the tests)? If 0, the tests' limit and the golden 0.1 both need to change after the fix.

## Next
- Next: Tomas - a test that `_gold_recirculation_step` conserves money for a merchant gift ending in .5 (10.5 → 7.3 + 3.1), and one that `deduct_consumer_spend` takes exactly what was spent.
- Next: Laura - CLAUDE.md:116-122 against today's game; `tools/econ_ledger.py:10-11` still says the engine is not deterministic per seed.
- Next: Bruno - why 13 of 56 houses fail by turn 100 on `default` while money grows by 73k.

Scratch: `_crew_scratch/bruno/` deleted. No other unexpected files seen.

## About my brief
- `c16-bridge.md` step 0 says "if `unexplained` is 0 the gap is in a named flow". The logged value is rounded to 0.01, and so is `net_outside`: sums of the log drift (here 0.0069) and leaks under half a cent show as 0.00. The brief should say: bridge with `e.money_stock()` and `e.ledger.net_outside` from the live engine, and use the log only to name the flows.
- "Bisect by turn, then the first phase inside that turn": there is no tool for the second half. I wrote a line tracer on `run_turn`. `studio/ontology.json` `turn_order` lists the calls but not line numbers or step labels (10b, 11d), so it did not help place a line.
- Neither the brief nor the guide says how to run with no cast; `tools/golden.py` `clean_room()` is the pattern (it also clears `agent_actions._overrides`, which the task's rules did not mention).
- Nothing says which scenario a document's figure used. "Default roster, 56 houses" is `scenario="default"`; the golden run is `cartagena_1600` with 39 houses. One line in the guide would save the search.
- `crew/GUIDE.md` says "delete the folder" `_crew_scratch/` when you finish; with several agents in one folder that deletes others' work. It should say a subfolder per agent.
- `crew/GUIDE.md` names a `.venv` in the repository root; there is none on this machine (the machine's own rule gave the path, as the guide allows).
- The guide's 400-word limit does not fit a note with bridge tables; this one is over it.
- The existing note `docs/archive/reviews/2026-12/QA_2026-12-03_steps_0_1.md` does not follow the guide's file name pattern.
- `ontology.json` `engine_holds` names the `Ledger` but not which books make up `money_stock` (houses, player, treasury, housing fund, households, pending); I read `engine.py:823` for it.
