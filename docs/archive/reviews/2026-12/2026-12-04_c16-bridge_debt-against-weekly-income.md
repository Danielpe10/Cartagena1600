# c16-bridge — debt against a week's income (`docs/core/UNITS_AND_TIME.md`, row 1) — 2026-12-04
**Status:** AMBER — against a week's income the interest is 13 times a season's by arithmetic (14.6 times the legal censo), and on `cartagena_1600` it costs about one house in 39 between turns 160 and 320; before turn 160 it changes nothing, and most failures happen with no interest at all.
**Looked at:** commit 09d10a8, exported with `git archive` into my scratch subfolder and run there. The working tree it came from had uncommitted changes by another session (`config.py`, `governor.py`, `tests/test_governor_chest.py`); I did not run or read them. Every figure marked "run" was produced by a free rule run (no cast, decisions file sent to nowhere).

## Bottom line
1. **Yes, heavier, by 13 times against income; by 14.6 times against the censo.** A 275 loan accrues 5.50 a turn. A real house at 7.14% a year would owe 19.6 a year, 0.38 for each week of its income. The yearly rate is right (8.2%); the income it is set against is a week's, not a season's.
2. **It does not matter before turn 160 and matters a little after.** 12 seeds, `cartagena_1600`, houses failed of 39: at turn 160, 0.17 whatever the interest; at turn 240, 2.00 as built against 0.83 with a week's interest; at turn 320, 3.67 against 2.58 (fewer on 9 seeds, more on none). On `default` the difference (21.6 against 20.4 of 56) is inside the spread between seeds (15 to 27).
3. **Interest is not what sinks most of them.** With no interest at all 2.92 of 39 still fail by turn 320 (`default`: 19.7 of 56). Borrowers borrow because they are losing about 29 a turn (median), and after the loan their cash flow before credit is still below zero for 35 of 61. What takes their cash is the repayment (22 a turn at first), four times the interest. Repayment terms 13 times longer change no outcome and leave a debt that can never be cleared.

## Earlier findings (2026-12-04 note, "money after the clock changes")
| Earlier | Now, at 09d10a8 |
|---|---|
| Loans begin in turns 81-100 and are almost never repaid | Still so. First loan by seed, `cartagena_1600`, 12 seeds: turn 74 to 142. By turn 160, of 45 loans on four seeds none is paid off by instalments (3 closed by seizure when the borrower failed) |
| `docs/core/UNITS_AND_TIME.md` row 1: "No loan was made in 44 turns" | True on all 12 seeds of `cartagena_1600`. On `default` the first loan is at turn 19 to 118 |
| Next: Bruno - why houses borrow and almost never repay | Answered in part: findings 2 to 4. Why those farms and mills lose money in the first place is not walked |

## The rules, as the code has them (read)
1. **Who borrows:** any house with cash at or below `CREDIT_GOLD_TRIGGER` = 0, not failed, whose rule debt is at or below 550 (`engine.py:1420-1428`). Each loan is 275 (`config.py:1243`, `engine.py:1436-1439`). No term: `due` is `None`.
2. **Who lends:** the single richest merchant or house with a bodega holding at least 500; it stops when it would fall under 775 (`engine.py:1377-1387`, `engine.py:1433`).
3. **Interest:** 2% of the balance each turn, added to the balance, not taken in cash (`politics.py:106-109`, `engine.py:1346`, `config.py:1244`). It stops when the borrower fails (`engine.py:1344-1345`).
4. **Repayment:** each turn 8% of the balance (`config.py:1245`, `engine.py:1350`), only if the house holds more than 20, and never taking it below 20 (`engine.py:1349`, `engine.py:1356`). Loans are served in the order they were made, each from what the one before left.
5. **Write-off:** a house fails when its cash is under -150 (`config.py:88`, `agents/casa.py:325`). Its cash and goods then go to its creditors, largest debt first, and the rest is written off (`agent_actions.py:2076-2094`, called at `engine.py:1341`).

So a debt payment can never push a house to failure by itself: it stops at 20, and failure is at -150. What a loan can do is keep a house at 20 with nothing to work with, and close the door on more credit once the balance passes 550.

One loan paid on time every turn (arithmetic on the rule above, same rounding):

| | First turn: interest / repayment | Paid after 13 turns | Turns to clear | Interest in all |
|---|---:|---:|---:|---:|
| As built (2%, 8%) | 5.50 / 22.44 | 204.9 | 89 | 89.0 |
| A week's interest (0.154%, 8%) | 0.42 / 22.03 | 183.6 | 69 | 5.3 |
| Terms 13 times longer (2%, 0.615%) | 5.50 / 1.73 | 24.4 | never: the balance grows | - |

## What was run
- Scripts in my scratch subfolder, with the interpreter the caller named and `PYTHONUTF8=1`: `golden.clean_room()`, `SimEngine(seed, verbose=False, scenario)`, 320 turns; each turn every house's cash, revenue, cost, workers and failed flag, and every loan's balance and amount paid. Figures "at turn 160" are read from the same runs. Interest per turn is rebuilt as the change in balance plus what was paid.
- Six rule sets, changed in memory before the engine is built: as built; `CREDIT_INTEREST_RATE / 13` ("a week's interest"); `CREDIT_REPAY_RATE / 13` ("long"); both; interest 0; `CREDIT_ENABLED = False`.
- Seeds 1700, 42, 7, 2024 for the tables of loans and borrowers; those four and 1, 2, 3, 4, 99, 11, 13, 17 for the counts of failed houses. Both cities: `cartagena_1600` (39 houses) and `default` (56). 144 runs of 320 turns, about 10 seconds each.
- Money bridge on every run: largest unexplained move on any turn 2.6e-10.
- `tools/golden.py` compare with a week's interest and with long terms set in memory: "golden run unchanged" both times (no loan is made inside its 40 turns).
- "Cash flow before credit" is the change in a house's cash in a turn, less loans received, plus repayments made (and the reverse for a lender). It is the nearest figure to "revenue minus wages and inputs": the house's own `revenue - cost` leaves out what it buys for stock. Both are given.

## Findings
1. **The interest is a season's, the income a week's: 13 times, by arithmetic (read). AMBER.** `config.py:1244` says "2% a turn is 8.2% a year at 4 turns", which is right as a rate. But a house's flows are a week's (ruling E13), so in a game year it earns four weeks and owes a year's interest. Per week of income: 5.50 in the game; 0.38 at the censo's 7.14% (275 x 0.0714 / 52); 0.26 at 5%. That is 14.6 and 20.8 times. Nothing has to be run to see it. What it breaks: the anchor table's "Interest: a season" holds for the rate and not for the burden.
2. **Borrowers have no income to pay it from (run).** Four seeds, 320 turns, medians per turn:

| | `cartagena_1600` (61 borrowers) | `default` (47 borrowers) |
|---|---:|---:|
| 12 turns before the first loan: revenue / cost / hands | 33.4 / 48.6 / 13.5 | 3.7 / 7.5 / 2.0 |
| ... cash flow | -29.3 (quartiles -47.1, -12.7) | -6.5 (-14.9, -4.0) |
| Turns 1-12 after: `revenue - cost` | +17.3 | -2.7 |
| ... cash flow before credit | -3.2 (-8.5, +8.6); above zero for 26 of 61 | -11.8 (-14.8, -5.7); above zero for 2 of 47 |
| ... interest added / due with the 8% / actually repaid | 4.0 / 18.9 / 16.2 | 4.3 / 21.7 / 13.2 |
| Turns 13-52 after: cash flow before credit / interest / debt | -1.6 / 6.5 / 338 | -3.3 / 8.2 / 412 |
| Loans per borrower (median) / largest debt of one house | 4 / 16,189 | 2 / 1,767 |

   For the 26 borrowers of `cartagena_1600` with cash flow above zero after the loan, interest is 31% of it and the whole amount due is 146%. So "interest paid from a week's income" describes fewer than half of borrowers on one city and almost none on the other: the rest pay out of the loan itself. The 275 covers nine turns of the median loss, as `config.py:1243` says.
   Who borrows, `cartagena_1600`, four seeds (house-runs): farms 32 of 48 (126 loans), mills 28 of 48 (109), a bodega house 1 of 8, workshops 0 of 28, merchants 0 of 20. `default`: mills 18 of 60, workshops 13 of 60, farms 12 of 60, merchants 2 of 20, bodega houses 2 of 8. The lender is a bodega house for 224 of 237 loans on `cartagena_1600`.
   Reproduce: `_bruno_an2.py`, table H.
3. **The repayment takes the cash; the interest goes on the book and compounds (run). AMBER.** `cartagena_1600`, four seeds, 320 turns: 65,175 lent, 66,409 paid back in cash, 114,122 of interest added. Borrower-turns with an open debt: the full 8% paid on 50%, part on 6.5%, nothing on 43% (`default`: 27%, 6%, 67%). At turn 320 the 155 open loans carry 42,625 of principal and 97,959 owed. One spirits farm (Cañaveral de Ríos, seed 42) sold nothing from turn 80, borrowed 1,100 in four loans from turn 110, has paid 1,185, and owes 16,189: its first loan is served first each turn and the later three get nothing (`engine.py:1342`). The lender is never paid these sums and nothing in the game reads them except the 550 test, so today they are a number on the book. What it breaks: any screen or briefing that shows a house's debt, and the lender's standing if debts are ever counted as wealth.
   Reproduce: `_bruno_an2.py`, tables F and G; the house, from `base_cartagena_1600_42_320.json`.
4. **How loans end (run).** Four seeds, rule loans:

| | Made | Paid off by instalments (median life) | Closed by seizure at failure | Written off (median life; amount) | Open |
|---|---:|---:|---:|---:|---:|
| `cartagena_1600`, turn 160 | 45 | 0 | 3 | 0 | 42 |
| `cartagena_1600`, turn 320 | 237 | 20 (93 turns) | 8 | 54 (68 turns; 16,105) | 155 (median age 78 turns) |
| `default`, turn 160 | 27 | 0 | 12 | 1 (328) | 14 |
| `default`, turn 320 | 110 | 0 | 15 | 51 (53 turns; 19,154) | 44 |

   On `cartagena_1600` every house that fails had borrowed (12 seeds: 3.67 failed a seed, 3.67 of them borrowers). By kind, four seeds: mills that borrowed, 13 of 28 failed; mills that did not, 0 of 20; farms 1 of 32 against 0 of 16. That is who was already losing money, not what the loan did: the same 28 mills with credit switched off fail 16 times, the same 32 farms once. On `default` houses fail from turn 34 with or without a loan: mills 15 of 18 borrowers against 12 of 42 others; workshops 12 of 13 against 16 of 47; merchants 2 of 2 against 13 of 18.
5. **The counterfactual (run).** Houses of the opening roster that have failed, mean of 12 seeds; in brackets, seeds with fewer / more failures than as built.

| `cartagena_1600` (39 houses) | Turn 160 | Turn 240 | Turn 320 |
|---|---:|---:|---:|
| As built | 0.17 | 2.00 | 3.67 |
| A week's interest (one thirteenth) | 0.17 | 0.83 (9 / 0) | 2.58 (9 / 0) |
| No interest | 0.17 | 1.00 (7 / 1) | 2.92 (6 / 0) |
| Repayment 13 times slower | 0.17 | 2.42 (2 / 4) | 3.75 (4 / 4) |
| Both a week's interest and slower repayment | 0.17 | 1.17 (8 / 0) | 3.08 (5 / 1) |
| No credit at all | 0.58 | 2.92 (1 / 9) | 4.50 (1 / 7) |

| `default` (56 houses) | Turn 160 | Turn 240 | Turn 320 |
|---|---:|---:|---:|
| As built | 13.17 | 18.33 | 21.58 |
| A week's interest | 12.25 (7 / 2) | 18.50 (5 / 4) | 20.42 (7 / 4) |
| No interest | 12.42 | 18.17 | 19.67 (9 / 1) |
| Repayment 13 times slower | 12.92 | 18.83 | 21.75 (5 / 5) |
| Both | 11.92 | 17.83 | 19.75 (9 / 2) |
| No credit at all | 13.25 | 18.83 | 21.42 (5 / 6) |

   The book and the lenders, per seed at turn 320 (12 seeds):

| | Loans made | Paid off | Written off (amount) | Open | Owed on the book | Lenders' cash, paid back less lent |
|---|---:|---:|---:|---:|---:|---:|
| `cartagena_1600`, as built | 64.3 | 8.4 | 16.0 (3,921) | 39.9 | 27,805 | +520 |
| ... a week's interest | 103.1 | 22.3 | 16.1 (1,112) | 64.7 | 4,356 | -4,564 |
| ... no interest | 103.1 | 24.8 | 19.2 (1,226) | 59.1 | 3,641 | -4,888 |
| ... repayment 13 times slower | 26.2 | 0.6 | 6.2 (5,594) | 19.4 | 58,413 | -581 |
| `default`, as built | 32.2 | 4.8 | 15.5 (5,591) | 11.9 | 4,496 | -1,764 |
| ... a week's interest | 39.8 | 6.0 | 11.8 (1,321) | 22.1 | 2,114 | -3,073 |

   Read together: with a week's interest about one more house in 39 is standing at turn 320 on `cartagena_1600`, a loan paid on time clears in 69 turns instead of 89 (median measured life 81 against 93), and the borrowers take 60% more loans, because their balance falls back under 550 and the door reopens. The lenders pay for it: about 5,000 a seed over 200 turns. A week's interest and no interest give the same outcome within the spread, so what is left of the interest at one thirteenth no longer decides anything. Workers and contentment at the end of `cartagena_1600` do not move with any rule (597 to 627 hands; 0.622 to 0.624); on `default`, 435 to 462 hands and 0.537 to 0.551.
   Reproduce: `_bruno_run.py <base|week|zero|long|weeklong|nocredit> <scenario> <seed> 320 _bruno_out`, then `_bruno_an2.py`, tables J and K.
6. **Longer terms alone cannot work (arithmetic and run). AMBER for the option, not for the code.** At one thirteenth the repayment is 0.615% of the balance a turn, under the 2% interest: a loan paid on time every turn grows. Measured: on four seeds no loan is ever paid off by instalments, the book at turn 320 holds 209,260 on 20,625 of principal, and failures do not change (table above). The code has no term to lengthen; the 8% is the only schedule.
7. **The cut-off is three loans, not two (read and run). AMBER, a comment against the code.** `config.py:1248-1249` says "Max outstanding debt = CREDIT_LOAN_AMOUNT * CREDIT_MAX_TRANCHES ... two tranches before cut-off". The test at `engine.py:1426-1427` lends again while the balance is at or below 550, so a third 275 is granted on top of 550. With no interest the largest debt of one house is 824. With interest as built a house can be over 550 for good and still have had four loans (finding 3).
8. **Against the sources (`2026-12-03_sources_benchmarks-read.md`).** What they give: the legal censo rate, 7.14% from 1563 to 1608 and 5% after, read for Castile, Lima, Santa Fe and Chile; and a few wages.

| A loan of 275 pieces of eight | At 7.14% | At 5% | In the game |
|---|---:|---:|---:|
| Interest a year | 19.6 | 13.75 | 22.7 (four turns, compounding) |
| Interest for each week of the debtor's income | 0.38 | 0.26 | 5.50 |
| ... in days' hire at Cartagena (4 reales, 1610) | 0.76 | 0.53 | - |
| ... in weeks' pay of one hand in the game (1.69) | 0.22 | 0.16 | 3.3 |
| ... against the median borrower's revenue of 33.4 a turn | 1.1% | 0.8% | 16% |

   The principal, 275, is 550 days' hire at the port rate, or 55 months of a sailor's pay at 5 pesos a month; a year's interest at 7.14% is 39 days' hire. Where the sources do not reach: the income of a farm, a mill or a shop at Cartagena, so no real "interest against income" can be set beside the game's; the rate written into censos at Cartagena in 1600 (NOT FOUND in that note); any sea-loan or short commercial rate (NOT FOUND); any schedule for repaying principal. The censo in those documents is a long charge on property at a legal rate. The game's loan is a rescue for a house with no cash, repaid at 8% a week: the sources read say nothing about the price or the terms of that kind of loan, so the 8% has no anchor either way.

## Options for Daniel, with what each moves
| Option | Moves | Does not move |
|---|---|---|
| **Leave** | Nothing. Debts on the book keep compounding (27,805 a seed at turn 320, one loan of 8,862) | - |
| **Charge a week's interest** (`CREDIT_INTEREST_RATE` 0.02 / 13) | `cartagena_1600`: failed houses 2.00 to 0.83 at turn 240, 3.67 to 2.58 at turn 320. Loans made 64 to 103 a seed; lenders' cash from lending +520 to -4,564 a seed; book debt 27,805 to 4,356; written off 3,921 to 1,112. The yearly rate becomes 0.6%, far under the censo's 7.14% | Nothing before turn 160. `default` within the spread. The golden file. Workers, contentment |
| **Terms 13 times longer** (`CREDIT_REPAY_RATE` 0.08 / 13) | Debts never clear; book debt doubles; fewer loans (26 a seed) | Failures |
| **Both** | Close to a week's interest alone at turn 240 (1.17), less at turn 320 (3.08); lenders -6,859 a seed | Same as above |
| **Something else the numbers point at** | (a) The repayment is four fifths of what is due, and has no source. (b) Interest on a house that pays nothing is what makes the 16,189 debts: simple interest, or none while unpaid, would bound the book without touching the rate. (c) The 550 test counts interest, so interest alone shuts a house out of more credit; counted on principal it would not. None of these three was run | - |

No credit at all, for scale: 4.50 failed of 39 at turn 320, and the first failure about 50 turns earlier (median turn 156 against 204).

## Acknowledged
- K4: the cast and order table live in modules; every run used `clean_room`, one process per run.
- K5: the golden run does not reach loans or failed houses; everything above is outside it.

## Checked and sound
- Money is conserved on all 144 runs (largest move 2.6e-10): lending, repayment, seizure and write-off make and destroy nothing.
- No open loan is owed at turn 320 by a house that failed before that turn, on any of the 144 runs.
- `config.py:1244`: 2% a turn is 8.24% over four turns, as it says.

## Not checked
- By which route a week's interest saves the house: less cash taken each turn, or the 550 door staying open. The two were not separated; option (c) would do it.
- Why the borrowing farms and mills lose money to begin with (a spirits farm with no sales from turn 80; mills whose `revenue - cost` is positive while their cash falls).
- Loans offered between houses by agents (`LOAN`, `politics.py:24-28`, up to 10% a turn and 24 turns) and fines: no rule run makes one. The same question applies to them and is unmeasured.
- Runs with a cast, a Governor run by the model, or the player.
- The test suite under any of the options. Past turn 320. Seeds beyond the twelve.
- Options (a), (b) and (c).

## Asks
- Is the loan meant as a censo (a yearly charge on property, principal not due) or as a short rescue loan? Options: censo, rescue, both kinds. The sources price only the first.
- Should interest on a house that pays nothing keep compounding? Options: yes as today, simple interest, none while unpaid.
- Is the cut-off meant to be two loans or three? Options: fix the test, or fix the comment.

## Next
- Next: Danilo - "interest follows the calendar" (`config.py:1244`, `docs/core/UNITS_AND_TIME.md` anchors): true of the rate, not of the burden; and "two tranches" (`config.py:1248-1249`) against `engine.py:1426-1427`.
- Next: Tomas - no test holds the cut-off at 550 or the order in which a house's loans are served.
- Next: Bruno - why farms and mills on `cartagena_1600` start losing 29 a turn after turn 80.

## State I left
- `_crew_scratch/bruno_debt/` left in place, as the caller asked: the exported tree of 09d10a8, three scripts (`_bruno_run.py`, `_bruno_an.py`, `_bruno_an2.py`) and `_bruno_out/` with 145 run records and two table files.
- This note is the only file written outside it. A background run's console output was kept by the session's own tooling outside the repository; I did not choose the place and wrote nothing there myself.
- Uncommitted changes by another session in the working tree, seen and left. git: `archive` and `status` only.

## About my brief
- The guide says to delete the scratch subfolder; the caller said to leave it. I followed the caller.
- The question was a measurement of play, not a bridge between two figures; the brief's steps 0 to 2 did not apply beyond "reproduce first" and the money check.
- Worth a line in the brief: a loan's `status` "paid" also covers a debt closed by seizure when the borrower fails (`agent_actions.py:2087-2090`). Counting "paid" as "repaid" overstates repayment; at turn 160 it is the whole count.
