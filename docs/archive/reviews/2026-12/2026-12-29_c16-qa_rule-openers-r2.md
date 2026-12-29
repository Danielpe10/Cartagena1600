# c16-qa — is `rule-openers` (pull request #222) mended after round 1? — 2026-12-29
**Status:** AMBER — a paid debt's case now closes and the full jam is gone, but the same refused SEIZE goes on when the debtor has nothing to take, and no test notices if the fix is taken out of the turn.
**Level:** 3 (asked: re-check; the fix is in `c1600/orders` and `c1600/sim`). **Round:** 2 on this topic. **Took:** about 35 min.
**Looked at:** commit 9ae4e9b on `rule-openers`, against 1d40c30 (`main`); working tree clean.

## Bottom line
Nothing here corrupts a run or its money, and with the switches off the city is `main`'s, hash for hash. Before merging, add one test that plays a turn with a paid case (R2), and correct the journal, which calls the jam mended (R1): seed 216, one of the three that jammed, still has one of the Governor's two places held to the end. Whether to close that second route now or list it as open is the author's choice; it is older court code, as F1 was.

## Round 1's findings
| | Now |
|---|---|
| F1 | **Changed.** Paid and written-off debts: fixed. A debtor with nothing to take: open (R1) |
| F2 | Fixed: guilds off by default |
| F3, F4 | Stated in the journal as costs; the briefing line is unchanged |
| F5 | Fixed: worded for a rule-only city |
| F6 | Changed: the player as lender, stock, cash kept, a good's own turn and the docket's condition are now caught. Still passing: asking while an offer is open, asking while in debt, the guild ban. Not run again: more than one guild a turn |
| F7 | Fixed (player as lender, golden reason once, scorecards stamped e711829) |

## What I ran
The interpreter the caller named, `PYTHONUTF8=1`. "1586" is `cartagena_1600` with the 1586 start; "merged" is guilds off, the other four on.
- GitHub's check on 9ae4e9b: every job green. Locally: `tools/golden.py` unchanged, ontology check, `ruff`; `tests/core` with its files in reverse order, slow tests included (954 passed).
- 30 seeds (the journal's six and 201-224), 1586, 200 turns, merged and all five; seeds 11, 209, 216 to 300 turns; default roster, 3 worlds to 300 turns and 12 seeds to 200, guilds on and off. The old jam with `settle_cases` switched off, as a control.
- Hash of every turn log against an export of `main`, switches off, 8 worlds.
- Save on the very turn a paid case was waiting to be closed, load under another `PYTHONHASHSEED`, and a second engine interleaved: 4 worlds.
- The three scorecards again; the same measures on 30 seeds, one process a run.
- 15 defects put back in memory over the new test file, four of them over the whole of `tests/core`.

## Findings

**R1. AMBER (run). SEIZE is still refused every turn when the debtor has no cash and no goods but has not failed.** `c1600/orders/agent_actions.py`, SEIZE in `_gov_politics` ("no tiene caja ni géneros que embargar") and `rule_governor`. The debt is overdue, so `settle_cases` rightly leaves the case; nothing else closes it, and it keeps one of the two hearing places.
- 1586, merged, seed 216: SEIZE on Dulcería de Ibarra (cash -40, empty store) refused on 149 of 200 turns, between turns 43 and 200; the case filed on turn 127 is open at the end. On 55 turns both places were held (usually with a petition of the Cabildo) while others waited. Seed 217: 29 refusals. The other 28 seeds: none. With guilds on, 216: 132 refusals.
- Harm: a denunciation waited up to 25 turns, and an inquiry reaches back 8. On 216 five houses that accused truly were fined for a false denunciation (60 pesos). Closing such cases in memory brought that to none and the longest wait to 6. It did not help seed 217, so waiting petitions play a part too.
- Default roster, merged, seed 7: 54 refusals, a wait of 44 turns. With guilds on, seed 7: 106 refusals, a wait of 127 turns.
- No run had both places held by refused SEIZEs in the same turn. Built by hand, two such debtors stop the docket: 12 turns, all three cases still open.
- Against the control the gain is real: seed 11 goes from 19 inquiries to 29, seed 209 from 12 to 25, and both still hear cases at turn 197 or later.
- Breaks: the journal's Review, "3 of 30 seeds jammed ... Mended the same day".
- Direction: let the rule Governor set aside a case he cannot execute, with a wait before it is filed again; or say in the journal that this route is open.

**R2. AMBER (run). The fix can be taken out of the turn and every core test passes.** `c1600/sim/engine.py:990`; `tests/core/test_rule_openers.py` calls `settle_cases` itself.
- With the engine's call removed: 14 of 14 in the new file and 954 of 954 in `tests/core`. The golden run does not reach it either.
- Two more defects pass all 954: closing by the creditor's debts with anyone (not the pair's), and keeping a case open for a loan not yet due.
- Caught: `settle_cases` doing nothing, closing every debt case, closing denunciations too (only by the slow test).
- Direction: one test through `run_turn`; add a second debtor of the same creditor and a loan not yet due.

**R3. AMBER (run). A model Governor is still shown a debt already paid.** Cases are settled as the turn opens; loans are paid later in the same turn. The log his briefing reads then lists the case as "overdue" with SEIZE offered; the order is refused, and the case closes on the next turn. One wasted order, not a jam. Older than this branch. Direction: settle again after the credit step.

**R4. AMBER (read, and run where marked). Small untruths in the records.**
- `ECONOMY_JOURNAL.md`, Open: `tools/seat_town.py` does not exist; it is `c1600/server/seat_town.py`.
- The docstring of `settle_cases` says a case closes when "one of the houses failed". Only when the debtor fails: with the creditor failed, loan and case stay open (run).
- A written-off debt's case is recorded as "paid" (run). Only the turn log shows it.
- The calls of a model Governor (31 to 47, 30 to 53) were counted with guilds on; the entry does not say so.

## The caller's five questions
1. F1: gone for paid and written-off debts on all seeds; not for a debtor with nothing (R1). `settle_cases` closed nothing it should not: a denunciation stays, a case with another overdue loan between the two stays, a loan due this very turn is not yet overdue and no demand can be filed on it. SEIZE closes its own case in the same step, so there is no "mid-seizure". Switches off: 8 of 8 worlds equal `main`.
2. Yes, 4 of 4 worlds, hash for hash.
3. Every figure in the table matches the three files, and all three files reproduce. The golden file fits the merged defaults, and fails if the guild switch is turned on. "Without them the scorecard is the one of the switches off" holds on 30 seeds after the fix:

| 30 seeds, 1586 | Off | Merged | All five |
|---|---|---|---|
| Failed at the end | 0.97 | 0.97 (±0.17) | 1.57 (+0.60 ± 0.24) |
| Contentment | 0.701 | 0.699 (−0.002 ± 0.002) | 0.684 (−0.018 ± 0.002) |
| Hands ÷ room | 0.217 | 0.211 (−0.005 ± 0.008) | 0.191 (−0.026 ± 0.009) |

   These can replace the journal's 30-seed line, which is from before the fix.
4. Mostly (R2, and F6 above).
5. Nothing new found broken.

## Acknowledged
K4, K5.

## Checked and sound
Unexplained money 0 in every run where I measured it. No case with nothing overdue outlived the next turn's opening.

## Not checked
- A live model run; the seat with its town. `tests/agents`, `tests/view` and `tests/whole` locally (GitHub ran them).
- The model Governor's calls and the cast's contraband with guilds off.

## Asks
None new; the two of round 1 stand in the journal.

## Next
None.

## State I left
My scratch subfolder and `logs/_pt` deleted. Test runs added to `logs/`. The author's files in `logs/` seen and left. This note is the only new file.

## About my brief
Nothing wrong.
