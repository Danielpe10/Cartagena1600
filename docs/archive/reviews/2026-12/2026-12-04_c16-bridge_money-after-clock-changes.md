# c16-bridge — the money before and after five changes (rounding, the chest, sailing, the calendar) — 2026-12-04
**Status:** AMBER — money is conserved exactly and the garrison is always paid, but the chest claim holds only for the first 50 to 90 turns (after that he hoards more than before), and the houses' failures are later, not cured.
**Looked at:** commit cc2ef08 on `clocks-calendar` against e8d70d2; working tree clean apart from one untracked note by another agent. Every figure below was produced by running (free rule runs, no cast, decisions file sent to nowhere). A re-check of `2026-12-03_c16-bridge_money-stock.md`.

## Bottom line
1. **The bridge closes.** Opening stock plus named outside flows equals the closing stock to 1e-10 on every turn of every run tried (11 worlds of 160 turns, 3 of 320). No money moves without a name. Both rounding leaks of my earlier note are gone.
2. **The Governor spends the chest only while his revenue is small.** From about turn 49 his budget is pinned at 890 a turn, the most his caps allow, while tax and donations keep growing. On `cartagena_1600` the chest at turn 160 is 18,545 at head against 15,955 before (8 seeds), and at turn 320 it is 115,923 against 61,092 (3 seeds). The residencia fails him on the treasury count at 85 of 104 audits, against 87 before.
3. **Houses fail about 80 turns later and fewer of them, by the same route.** No house fails before turn 158 at head (before: turn 76). But loans start at about turn 90 and are almost never repaid, and by turn 240 three or four houses have failed on each seed. The delay comes from the calendar change, not from the chest: the chest change alone gives more failures at turn 160 than the old code.

## Earlier findings (2026-12-03 note)
| # | Earlier finding | Now |
|---|---|---|
| 1 | 0.10 destroyed by a merchant's donation ending in .5 | **Fixed** (`engine.py:1269`, `engine.py:1303`). 4,000 forced donations, fund at and near its cap: worst move 3e-9 |
| 2 | Households pay the rounded cent | **Fixed** (`town.py:385-393`). 0 turns of 1,760 above 1e-6 |
| 3 | The checks cannot see a leak under 1.0 | Unchanged by design (ruling E9). Golden `largest_unexplained_money_move` is now 0.0 and reproduces |
| 4 | CLAUDE.md "original diagnosis" misleads | Not re-checked |

## Bridge — money stock, new code, no cast (run)
| | `cartagena_1600` seed 1700, 40 turns | `cartagena_1600` seed 42, 40 turns | `default` seed 1700, 100 turns |
|---|---:|---:|---:|
| Opening stock (houses + treasury 200 + households 60) | 51,654.4350 | 51,435.9074 | 78,387.8542 |
| CORONA: situado | +24,000.0000 | | |
| CORONA: gold bought by the Crown | +14,000.0000 | | |
| CORONA: land purchase | -1,040.0000 | | |
| CORONA: tax collection bonus | +37.9612 | | |
| CORONA, all | +36,997.9612 | +36,832.8477 | +91,477.8973 |
| EXTERIOR: exports | +21,600.0092 | | |
| EXTERIOR: imports | -22,882.8600 | | |
| EXTERIOR: imports sold by foreign merchants | -60.5344 | | |
| EXTERIOR: cargo insurance | -1,418.1776 | | |
| EXTERIOR: event losses | -1,804.5000 | | |
| EXTERIOR: pirate ransom | -586.6173 | | |
| EXTERIOR, all | -5,152.6800 | -4,771.0306 | -11,904.9649 |
| CAMPO: subsistence income | +5,464.7000 | | |
| CAMPO: reserve stock bought by houses | -4,973.4918 | | |
| CAMPO: reserve stock bought by households | -3,784.9211 | | |
| CAMPO, all | -3,293.7129 | -4,201.8702 | -25,003.4145 |
| Net outside | +28,551.5683 | +27,859.9469 | +54,569.5179 |
| Closing stock | 80,206.0032 | 79,295.8542 | 132,957.3721 |
| **Residual** | **-1.5e-11** | **0.0** | **8.0e-11** |
| Largest unexplained move on any turn | 2.4e-11 | 3.2e-11 | 3.3e-11 |
| Same run on the old code: residual / largest move | -0.0876 / 0.1000 | +0.0266 / 0.0097 | -0.0049 / 0.0083 |

Closing stock for seed 1700 = houses 74,373.1071 + treasury 1,983.6677 + housing fund 613.8010 + households 2,932.1519 + pay not yet credited 303.2756; the golden file holds the same figures. Over 160 turns, 8 seeds of `cartagena_1600` and 3 of `default`: largest move 1.1e-10. Old code, same runs: 0.1000 on every `cartagena_1600` seed, sum up to -0.77 over 160 turns.

## The claims, re-measured (run)
Seeds: the maker's are not recorded. Mine: 1700, 42, 7 for the chest; 1700, 42, 7, 99 (and 1, 2, 3, 4 as a second set) for sailing and the calendar. Each change is measured against the commit just before it.

| Claim | Maker | Mine | Agrees |
|---|---|---|---|
| 1. Largest unexplained move, golden city | 0 | 2.4e-11 | yes |
| 1. My earlier bridge closes with no gap | yes | residual -1.5e-11 (was -0.0876) | yes |
| 2. Austerity, 48 turns (e8d70d2 → f2b90fb) | 36 → 12-17 | 36, 36, 37 → 12, 17, 16 | yes |
| 2. Turns counted idle | 11 → 2-5 | 11, 11, 12 → 2, 5, 4 | yes on these seeds; on five more seeds 13-22 → 5-14 |
| 2. Idle while in austerity | none | 1-4 → 0 on all 8 seeds, and 0 at head | yes |
| 2. Chest at turn 48 | about 5,100 → 2,400-2,900 | 5,138 / 5,868 / 5,142 → 2,381 / 2,765 / 2,924 | yes at turn 48; **no later**: see finding 1 |
| 2. `default`: he still ends idle | yes | idle 19-24 → 14-19 of 48 turns; treasury count failed at 33 of 39 audits over 160 turns | yes |
| 3. Contentment, 60 turns, mean of all turns (eaea839 → b802421) | 0.625 → 0.619 | 0.627 → 0.618 (second set 0.625 → 0.622) | yes |
| 3. Exports | +20% | +39% (25,925 → 36,063); second set +24%; 8 seeds +31% | direction yes, **size no** |
| 3. Merchants' cash at turn 60 | +44% | +55% (2,749 → 4,261); second set +44%; 8 seeds +49% | roughly |
| 3. Havana legs | 2.5 times | outbound 35.1 → 88.8 = 2.5 times; both directions 65.1 → 130.8 = 2.0 times | yes, if outbound only |
| 4. Contentment (df51cda → cc2ef08) | 0.619 → 0.643 | 0.618 → 0.644 (second set 0.622 → 0.635) | yes |
| 4. Workers, mean of all turns | 313 → 318 | 309 → 319 (8 seeds 312 → 320) | yes |
| 4. Holy Week in 60 turns; the fleet | 15 (was 1-8); 8-11 (was 3-6) | 15 on every seed (was 0-8); 8-12 (was 0-6) | yes |
| 4. No house fails in 60 turns | none | 0 on 8 seeds | yes |
| "No house fails with a debt before turn 80 now" | true | 0 failures and 0 write-offs by turn 80 on 8 seeds (old: 2 seeds of 8, first at turn 76) | yes |

Contentment at the last turn, which the maker did not quote, falls more with the sailing change: 0.717 → 0.690 (8 seeds).

## Findings
1. **The chest is spent for 50 to 90 turns, then grows faster than before (run). AMBER.** `governor.py:527-540` picks the mode from turns of spending in hand; in "stimulus" every cap doubles (`governor.py:596-603`, caps at `config.py:740-743`, `config.py:895`). That ceiling is 890 a turn: 600 garrison + 290 works. `cartagena_1600`, seeds 1700/42/7, per turn:

| Turns | Tax | Donations | Budget paid | Food bought outside | Net to chest | Chest at end |
|---|---:|---:|---:|---:|---:|---:|
| 1-48, old → new | 209 → 240 | 5 → 10 | 716 → 769 | 0 → 20 | +108 → +60 | 5,383 → 3,066 |
| 49-96 | 409 → 489 | 10 → 23 | 833 → 890 | 23 → 173 | +163 → +59 | 13,184 → 5,884 |
| 97-160 | 404 → 531 | 38 → 166 | 872 → 890 | 144 → 195 | +37 → +248 | 15,563 → 21,737 |
| at turn 240 / 320 | | | | | | 38,120 → 63,773 / 61,092 → 115,923 |

   At the commit that made the change (f2b90fb) the chest stays near 3,000-4,400 to turn 160, because trade was smaller; the sailing change raised tax and donations past the cap. He is in the top spending mode on 981 of 1,280 turns (8 seeds, 160 turns; before 445) and still counted idle on 903 (before 945). What it breaks: `docs/core/UNITS_AND_TIME.md:50` says only `default` ends idle; `cartagena_1600` does too from turn 48. Direction: the caps, not the yardstick, now bind; row 2's "raise the caps, or leave" applies to both cities. The tax rate also sits at its 12% ceiling from turn 49 with the chest full (0.07 before turn 48); that is older than these changes.
   Reproduce: 160 turns, record `e.governor.treasury`, `ratchet_mode` and `e.residencia.standing()["turns_of_spending"]` each turn.
2. **The residencia's verdicts barely move (run). AMBER.** `cartagena_1600`, 8 audits, seeds 1700/42/7: treasury count failed at 5, 6, 6 audits before and 5, 5, 5 at head (3, 5, 4 at f2b90fb). Turns in hand at the turn-96 audit: 14.9 / 16.4 / 15.3 before, 7.2 / 7.0 / 5.7 at head, limit 3.0. No Governor removed either way on these seeds. Over 13 audits and 8 seeds: removed 3 → 0. `default`, 13 audits, 3 seeds: removed 9 → 2, treasury count failed 35 → 33 of 39.
3. **Failures are later and fewer, not cured (run). AMBER.** `cartagena_1600`, old → new:

| 160 turns | Seed 1700 | Seed 42 | Seed 7 | 8-seed mean |
|---|---|---|---|---|
| Money stock | 180,797 → 200,861 | 199,313 → 208,257 | 187,496 → 188,374 | 192,394 → 200,921 |
| Houses failed (of 39) | 3 → 0 | 5 → 1 | 3 → 0 | 3.88 → 0.12 |
| Loans made / paid off / written off | 26/7/5 → 22/0/0 | 22/9/10 → 15/0/4 | 24/1/11 → 12/0/0 | 23.4/4.0/10.8 → 14.6/0/0.5 |
| Population | 16,014 → 23,079 | 18,771 → 22,004 | 20,003 → 22,357 | 18,902 → 22,072 |
| Contentment, last 20 turns | | | | 0.640 → 0.648 |
| Workers | 508 → 651 | 546 → 680 | 435 → 653 | 514 → 647 |

   Beyond 160 (seeds 1700/42/7): failed at turn 240: 5, 5, 6 → 3, 3, 4; at turn 320: 7, 7, 8 → 4, 3, 7. First failure: turns 125, 76, 132 → 218, 158, 183. Loans at head begin in turns 81-100 (before: 41-60); of 117 made by turn 160 on 8 seeds, 113 are still open and none is paid off. By turn 320, 61-80 loans a seed, 8-13 paid off. Written off by turn 320: 9,917 → 4,149. Workers peak at 661 at turn 160 and fall to 582 by 240. So: healthier for about 150 turns, then the same slope.
   Which change did it, 8 seeds at turn 160, houses failed: old 3.88; rounding alone 3.88; chest alone 4.38; with sailing 3.12; with the calendar 0.12. **The chest change alone delays the first failure past turn 80 and ends with more failures, not fewer.**
   `default` (56 houses, 3 seeds): failed at turn 80: 10.3 → 7.3; at 160: 16.0 → 12.3; money stock at 160: 185,491 → 175,874; contentment last 20 turns 0.565 → 0.569.
4. **The long-run debt test now rests on two turns (run). AMBER.** `tests/test_politics.py:231` runs seed 42 for 160 turns and its last line needs a loan written off or paid. At head the first house fails at turn 158 and the first write-off is at turn 159. Any change that delays that by two turns fails the test for the wrong reason. Direction: a longer run, or a failure made to happen.
5. **"Turns of his own spending" leaves out a tenth of what he pays (run for sizes, read for lines). AMBER, a definition.** `governor.py:513-515` and `residencia.py:108-109` sum the garrison and five works lines. Not in it: the food he buys outside in stimulus mode (`governor.py:784-798`), 137 a turn at head on `cartagena_1600` (72 before), and housing upkeep, 9 a turn. In it although it comes back: housing money returned to the treasury when the fund is full (`governor.py:820-825`); the fund is at its cap on 333 of 1,280 turns. Both sides use the same sum, so the ratchet and the audit agree with each other.
6. **What the extra spending bought (run).** `cartagena_1600`, 96 turns, seeds 1700/42/7, per turn, old → new. Garrison 600 → 600, never short. Guards 32.0 → 46.1 (effect 0.81 → 0.92), patrols 42.9 → 61.6 (0.81 → 0.92), sanitation 21.5 → 30.8 (0.81 → 0.92), housing 25.0 → 37.2 (0.81 → 0.92), escort 53.9 → 54.0 (0.90 → 0.90). Housing structures built: 9, 9, 11 → 12, 12, 10. Modes over the 288 turns: austerity 109 → 43, normal 45 → 56, investment 116 → 23, stimulus 18 → 166. Of 258 a turn of works (160 turns, 8 seeds), 96 is above the amount that gives full effect (before 63 of 219): effect is clamped at 1.0 (`governor.py:713-718`), so that part is pay to households; raw spending is also read at `agents/merchant.py:440` and `engine.py:2267`, which I did not measure. The largest single new outlay leaves the city: food bought from CAMPO, named `stimulus food`.
7. **Sailing: exports rose more than the commit says (run).** See the table: +24% to +39% by seed set against "+20%". Not a defect; the commit message and the golden history understate it.

## Is he ever unable to pay the garrison?
No (run). Garrison paid in full on every turn of every run: 1,280 turns of `cartagena_1600` and 480 of `default` at 160 turns, 960 more at 320. The situado enters the chest (`governor.py:355`) and is paid out first (`governor.py:499-503`), before the ratchet is read. Lowest chest after any turn at head: 68.9.

## Money with no named flow in the five changes
None found (run). The donation is a transfer inside the city. The calendar moves demand and labour, not money. The Governor's extra food buying is named. Rounding sites the maker did not touch, tested at head: the scripted golden run with its orders (gift, private offer, tax, petitions), worst move 1.5e-11; `agent_actions._take` and `_crown_fine`, 3,000 calls each with awkward cash amounts, worst 9e-10. Both round the cash once and move the same figure on both sides, so a house can be left at -0.005 (`agent_actions.py:2051`, `agent_actions.py:2735`). Read only, same pattern (one rounded figure, both sides): `engine.py:1350`, `engine.py:2589` (also exercised by every run), `agent_actions.py:1013`, `agent_actions.py:1729`, `gremios.py:182`. `politics.py:107-115` rounds the debt book, which is not money.

## What I ran
- `git archive` of seven commits (e8d70d2, 8ddde75, f2b90fb, eaea839, b802421, df51cda, cc2ef08) into my scratch subfolder, without `static/` and `docs/`.
- One script per run, with the interpreter the caller named and `PYTHONUTF8=1`: `golden.clean_room()`, `SimEngine(seed, verbose=False, scenario)`, and each turn `e.money_stock()` before and after `e.run_turn()` less `e.ledger.net_outside`; treasury writes attributed to the function that made them.
- 77 runs of 160 turns (7 commits × 8 seeds of `cartagena_1600` and 3 of `default`), 9 runs of 320 turns. About 40 seconds for the 77.
- b802421 and df51cda give identical figures, as a commit of words should.

## Acknowledged
- K4: the cast and order table live in modules; every run used `clean_room`.
- K5: the golden run does not reach failed houses; the failures above are outside it.

## Checked and sound
- Golden figures for seed 1700 at head reproduce (money stock 80,206.0032).
- Claim 2's three seeds are evidently 1700, 42, 7: all nine figures match.

## Not checked
- The maker's seeds for claims 3 and 4: not recorded, so "agrees" there means within the spread of my two seed sets.
- Why the calendar change delays failures so much (more fleet demand is the likely route; not walked).
- Whether spending above full effect buys anything through the raw-spend readers.
- Runs with a cast or a Governor run by the model; the player's paths; the test suite itself (another agent's job today).
- `default` beyond 160 turns.

## Asks
- Should the Governor's caps rise with the city (or his tax fall when the chest is idle), or is a chest of 20,000 to 100,000 acceptable after turn 100? Options: raise caps, lower tax when idle, leave.
- Should "turns of spending" count the food he buys and the upkeep he pays? Options: add both, or leave and say so in the briefing.

## Next
- Next: Tomas - `tests/test_politics.py:231` passes at head by a margin of two turns (first failure turn 158 of 160).
- Next: Danilo - "spending" in the chest yardstick against what the Governor pays out (finding 5); "idle" in `docs/core/UNITS_AND_TIME.md:50`.
- Next: Laura - `docs/core/UNITS_AND_TIME.md:50` says only `default` ends idle; the sailing commit's "+20% exports".
- Next: Bruno - walk why houses borrow from turn 90 and almost never repay, at head.

## State I left
- `_crew_scratch/bruno/` deleted. The subfolders of Danilo, Tomas and Vera seen and left.
- One untracked note by another agent in `docs/archive/reviews/` seen and left.
- My runs wrote their logs inside my scratch trees, not in `logs/`; `logs/` was being written by another session while I worked.
- git: `archive`, `log`, `show`, `diff`, `status`, `ls-tree` only.

## About my brief
- The brief's tracer advice was not needed: with exact per-turn residuals at 1e-11 there was nothing to place.
- Counting objects by `id()` across turns under-counts badly (freed shipments reuse addresses): my first Havana count was half the true one. Worth a line in the brief: hold a reference to anything you count by identity.
- Commit messages give "four seeds" without naming them; a claim cannot be tied without its seeds.
