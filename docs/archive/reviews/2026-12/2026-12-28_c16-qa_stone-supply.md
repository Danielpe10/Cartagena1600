# c16-qa — the lime works' stone served first (`INPUT_BID_FIRST`) — 2026-12-28
**Status:** AMBER — the claims hold in the cases tried, but a model-driven lime works can use the rule to shut every other work out of stone for many turns running, and one reason given in the journal is false.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 15 min.
**Looked at:** commit 6a4f6a9 on `stone-supply` (pull request 220), base `origin/main` 1d40c30; working tree clean.

## Bottom line
Nothing found corrupts a run: money and goods balance through the new matching, switch off equals `main`, a save in the middle continues the same. Before merging, correct the journal sentence (F2) and decide whether F1 is accepted or bounded; F1 is a design choice, not a crash. The extra failed houses on the `default` roster are noise.

## What I ran
Interpreter: the one the caller named. All city runs with no model and a clean room (`tools/golden.py`).
- GitHub's check on 6a4f6a9: lint and ontology, core, agents, view, whole all green. Locally: ontology check up to date; `tools/golden.py` unchanged.
- The whole suite, test files in reverse order within each area: core 950 passed; agents 282 passed, 1 failed (the known temp-folder test, not counted); view 401 passed, 1 skipped; whole 93 passed, 1 skipped.
- Switch off against an export of `main`: a hash of the full turn log every turn, 80 turns, both rosters, 1586 and 1600 starts, seeds 1700, 42, 5, with and without a player holding a standing bid for 20 stone, different `PYTHONHASHSEED`: 24 of 24 identical.
- Conservation around `_fill_raw_agent_trades`: 24 runs of 80 turns, player present, switch on and off.
- Save and load at turns 2, 3, 7, 15, both rosters, 15 turns on: 8 of 8 identical. A save from `main` forced into this code: loads, and with the switch off gives `main`'s totals.
- Failed houses: 200 turns, 1586 start, switch off, on, and a placebo; 66 seeds on `default`; 36 seeds (off and on) on `cartagena_1600`.
- `tests/core/test_input_first.py` alone (10 passed) and with ten defects put in by plugin.
- Both scorecards run again.

## Findings
**F1. AMBER (run). A model-driven lime works can take the whole quarry, turn after turn.** `c1600/houses/casa.py:232`, `c1600/systems/market.py:162`. "One turn's run" is counted by hands, and nothing ties it to the stone there is. With `STOCK piedra 500` (cut to 6 turns of use) and `HIRE 10` given each turn through the normal gates, the works reaches 23 hands, asks 20 to 21 stone first against 11 to 15 offered, and all other works get none. `cartagena_1600`, 1586 start, 60 turns, the same orders both ways:

| Seed | Others' stone, off / on | Turns others asked and got none, off / on | Longest run of such turns, on |
|---|---|---|---|
| 1700 | 611 / 503 | 0 / 26 | 22 |
| 42 | 458 / 358 | 0 / 23 | 9 |
| 7 | 329 / 274 | 0 / 26 | 16 |
| 11 | 466 / 73 | 0 / 47 | 44 |
| 99 | 456 / 44 | 0 / 45 | 11 |
| 123 | 460 / 392 | 0 / 30 | 18 |

It never exceeds one run in a turn (checked every turn), so the claim holds as worded; but it repeats every turn. Under the house rules it is mild: 0 to 3 such turns in 60 on `cartagena_1600`, 0 to 7 on `default` (seeds 1700, 42, 7, 11). No test gives the works an order.
Reproduce: cast the lime works, `aa.apply` the two orders before each `run_turn`, sum `_filled` of the other `piedra` bids. Direction: accept it in the journal, or cap the first part at a share of the offer; add a test with orders.

**F2. AMBER (run). The journal's reason for the unchanged golden run is false.** `docs/core/ECONOMY_JOURNAL.md`, this entry, "on the 1600 start every bid is filled" (and "On the 1600 start nothing is short"). Inside the golden runs stone bids do go short: seed 1700 turn 40 (24 asked, 21.2 got), seed 42 turn 36 (30 asked, 14.5 got). The figures do not move because the lime works is then the only bidder and holds its run already (`first` is 0). Beyond the golden window the 1600 start does change: `default` seed 42 at turn 7, `cartagena_1600` seed 1700 at turn 58. So "unchanged" is believable, and it says nothing about this rule: only `test_input_first.py` guards it. Direction: correct the sentence.

**F3. AMBER, small (run). A docstring is false under a STOCK order.** `c1600/houses/casa.py:235-236` says none is asked first while the works' own output is unsold. `Mill.desired_purchase` (`c1600/buildings/mill.py:128`) returns before that guard when an order is in force: with 500 lime unsold and 6 hands, `input_first` is 0 under the house rule and 6 after `STOCK piedra 40`.

**F4. AMBER, small (read). The agents' text still describes the old sharing.** `c1600/orders/agent_actions.py:731-733` and the briefing line at 762 ("it is shared among them") do not say that a maker's run comes first.

**F5. Not from this change, on `main` too (run). The quarry sells stone it no longer holds.** Its offer is posted, then its overflow moves to a bodega (`c1600/systems/bodega.py:202`), and the offer is not cut; the market floors its store at zero, so the buyer gets stone made from nothing. `main`, seed 1700, turn 62: 42.9 offered, 31.5 held, 36.0 sold. Over 200 turns: 33, 72 and 91 stone (seeds 1700, 42, 7). Money is not affected. Worth its own fix; it also touches the stone figures here, both ways.

## The questions asked
- **Money and goods:** cash plus alcabala through the matching balances to 1e-10; units taken from offers, units recorded in trades and units filled on bids agree to 1e-13; no bid filled past its quantity; one trade per buyer and seller; unexplained money 0.0. The only goods created are sales past what the seller holds (F5; also offers rounded up by under one unit), at most 3.4 units in a turn, with the switch off as well.
- **Save with a first part outstanding:** the split bid exists only inside the matching and is never saved; the saved bid carries `first`, and the book is rebuilt next turn.
- **Queue jumping:** never more than one run a turn; every turn, and as large as its hands (F1). A player's standing bid has no first part, and the catalogue sells no lime works to the player.
- **6.67 against 5.83 failed on `default`: noise.** I get the same six-seed counts. Over 66 seeds: 7.88 off, 7.76 on; paired difference -0.12, standard error 0.32. A placebo (`TOWN_DEPOT_TREASURY_SHARE` 0.05 to 0.0501) moves the same six seeds to 8, 6, 7, 4, 6, 7, mean 6.33. On `cartagena_1600`, 36 seeds: 0.94 off, 1.08 on, difference 0.14, standard error 0.17. By the same measure the journal's 0.83 against 0.67 there is not an improvement either.
- **Would the tests catch the defect:** yes. First parts removed: 4 fail. Whole bid first: 5. Stock kept ahead put first: 3. Held stock ignored: 1. Fill not told to the bid: 2. First parts ahead of higher bids: 1. Switch ignored when posting: 1. Three others pass (the first part not cut to what is left, the bankrupt check removed, `first` not cut to the quantity), each covered by a second guard in the code.
- **Journal against scorecards:** every figure in the table matches the files, and both files reproduce. Also reproduced: lime 140 against 232, 0.7 against 3.4 a turn, the last rebuild by seed, 7.7 against 7.5 not sound, 18 cold turns, price 2.12, faces 4 to 7, the test's 40/200 and 48/172 with 0.74 and 0.78.

## Acknowledged
K5: the golden run does not reach this rule (F2).

## Checked and sound
Old saves without the field; a higher bid first; stone into lime is the only recipe with a building material as input; no change to `engine.run_turn`, the server or the page builder; the number is a switch in config.

## Not checked
- The probe's stone figures (102 against 157 to the lime works, 558 against 510 to the works): CANNOT TELL. The probe was not kept and does not define them. My wholesale count gives 90 against 164 and 451 against 386: the same direction, but the works lose 14%, not 9%.
- The trials table, the asked-and-got table, and the maker-repair figures.
- A live model run (costs money); how this sits with `repair-queue-c`.

## Asks
- May a lime works with many hands take the whole quarry's stone first, turn after turn (accept), or should its first part be capped at a share of each offer (cap)?

## Next
None.

## State I left
Scratch subfolder deleted. Test runs appended to `logs/` (git-ignored). This note is the only new file; not committed.

## About my brief
Nothing to correct.
