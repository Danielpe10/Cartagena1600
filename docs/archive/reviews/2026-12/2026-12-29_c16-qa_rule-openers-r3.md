# c16-qa — is `rule-openers` (pull request #222) mended after round 2? — 2026-12-29
**Status:** AMBER — the jam is gone on every seed tried and the new tests hold, but a cast or seat creditor can now demand from an empty debtor every turn, and nobody tells him the case was void. This is round 3, so the guide puts the approach in question: my answer is to go on as it is (see Asks).
**Level:** 3 (asked: re-check; the fix is in `c1600/orders`). **Round:** 3 on this topic. **Took:** about 12 min.
**Looked at:** commit 6bf05f1 on `rule-openers`, against 1d40c30 (`main`); working tree clean.

## Bottom line
In a rule-only city the fix does what it says: no SEIZE was refused in 84 runs of 200 turns. Nothing found corrupts a run or its money. Before a cast run, close S1, which is a gate and one line of briefing. The rest can be listed in the journal.

## Round 2's findings
| | Now |
|---|---|
| R1 | Fixed. A smaller remainder: S2 |
| R2 | Fixed. The three defects that passed then are each caught now |
| R3 | Still open, older than the branch; the journal says so |
| R4 | Fixed, all four |

## What I ran
The interpreter the caller named, `PYTHONUTF8=1`. "1586" is `cartagena_1600` with the 1586 start; "default" is the default roster, 1586 start; "merged" is guilds off, the other four on.
- GitHub's check on 6bf05f1: every job green. Locally: `tools/golden.py` unchanged, ontology check, `ruff`; `tests/core` with its files in reverse order, slow tests included (957 passed).
- 200 turns each: 1586, the same 30 seeds as round 2, merged and all five; default, 12 seeds, merged and all five. Controls with `_nothing_to_take` forced False.
- Hash of every turn log against an export of `main`, switches off, 8 worlds (6 of `cartagena_1600`, 2 of default; 1586 and 1600 starts; 60 to 120 turns).
- A cast creditor (Casa Aguirre) with an overdue loan to a house kept empty, 12 turns, under a rule Governor and with the Governor in the cast (no model called), with the void rule and without it.
- Save with such a case open and about to be void, load in another process under another `PYTHONHASHSEED`, 25 turns more, a second engine run in between: 3 worlds.
- Ten defects put back in memory over the new test file; two of them over all of `tests/core`. Both scorecards made again.

## Findings

**S1. AMBER (run). A cast or seat creditor can file, be voided and file again every turn, and is never told.** `settle_cases` and the DEMAND gate in `_house_politics`, `c1600/orders/agent_actions.py`; `lines_for` and `chronicle_lines`, `c1600/systems/politics.py`.
- With the void rule: DEMAND accepted on 12 of 12 turns, 12 void cases, 12 lines in the public chronicle ("reclama ante el Gobernador"). Without it: accepted once, one case, one chronicle line.
- The case is closed as the next turn opens, before the Governor sits, so neither a rule Governor nor a cast one ever hears it.
- The creditor's briefing then says only "OVERDUE ...: you may DEMAND it". No text reads the `case_void` event, so a model house has no reason to stop. DEMAND_RETRY (4 turns) holds after a dismissal only.
- Only `rule_house_debts` skips an empty debtor; the verb's gate does not. A rule house therefore knows something an agent is not told.
- Breaks: the invariant that everyone passes the same gates (bent, not broken). No money moves.
- Direction: apply the same measure in the DEMAND gate, or the retry wait after "void"; and tell the creditor.

**S2. AMBER (run). A debtor worth a peso or two still takes a hearing place almost every turn.** `rule_house_debts`; `_nothing_to_take` stops at 0.5.
- Default, all five, seed 207: Minas del Chocó against Bosque de Quina Andina, 38 cases between turns 140 and 200, most of them seizures of 1 to 5 pesos. Seed 206, same setting: 14 cases in 20 turns.
- Merged: at most 2 seizures under 5 pesos in any run. On 1586 with either setting: at most 1. So this matters mainly if the guilds go on, on the default roster.
- It is far better than before. Longest wait of a denunciation on default 207: 133 turns without the fix and 39 with it (merged); 130 and 26 (all five). What waits remain on default are mostly behind petitions.
- Direction: a floor in config for what is worth a demand, or a wait after a seizure. Or one line under Open in the journal.

**S3. AMBER (run). Two defects still pass all 957 core tests.** Closing a denunciation as void when the accused has nothing; and raising the 0.5 measure to 50 pesos. Direction: add an empty accused house, and a debtor worth a few pesos, to the void test.

**S4. Small (run and read). Which half of the fix does the work.** No case was closed as "void" in any of the 84 runs: in a rule-only city the whole gain comes from the rule creditor not demanding. The journal's "Mended: such a case is void; seed 216 then has no refused SEIZE" gives the credit to the other half. The comment above the call in `engine.py` also still names only the "nothing overdue" case.

## The caller's four questions
1. **The void rule.** It closed nothing it should not: a denunciation stays, and a debtor with cash or goods stays. The loan stays open at its full balance. It loops for a cast creditor (S1), not for a rule one. Save and load: 3 of 3 worlds equal, hash for hash. Goods a debtor keeps in a warehouse are not counted, as in the SEIZE gate; no empty debtor had any in the 9 runs where I looked. Seed 217: 29 refusals in the control, none now, longest wait of a denunciation 2 turns. No new jam:

| 200 turns | Refused SEIZE | Longest wait of a denunciation | Failed at the end | Contentment |
|---|---|---|---|---|
| 1586, merged, 30 seeds | 0 | 7 | 0.97 | 0.699 |
| 1586, all five, 30 seeds | 0 | 6 | 1.60 | 0.684 |
| Default, merged, 12 seeds | 0 | 39 | 8.42 | 0.713 |
| Default, all five, 12 seeds | 0 | 28 | 9.25 | 0.678 |

2. **The tests.** Yes. The call taken out of the engine, the creditor's debts with anyone, a loan not yet due, the void rule removed, and demanding again from an empty debtor: each fails exactly one test, the one written for it. Also caught: counting goods only, and forgiving the debt with the case. Counting cash only passes the new file but fails in `tests/core/test_politics.py`. For the two not caught, see S3.
3. **Switches off.** 8 of 8 worlds equal `main`.
4. **The journal.** True where I checked it, but for S4 and for not mentioning S1. Both scorecards reproduce figure for figure. The 30-seed line is marked as round 2's; the figure for all five is now 1.60 failed, not 1.57.

## Acknowledged
K4, K5.

## Checked and sound
Unexplained money 0 in all 84 runs.

## Not checked
- A live model run, and what a model does when S1 happens to it. The seat's own screens (read only: its DEMAND card promises the Governor will decide).
- `tests/agents`, `tests/view` and `tests/whole` locally (GitHub ran them).
- Round 1's gaps not named above (asking while an offer is open or while in debt, the guild ban).
- The model Governor's calls and the cast's contraband with guilds off.

## Asks
- Round 3: go on as it is, cut down, or do it another way? I would go on: each round's fault was smaller than the last, and what is left is one gate and some text. The other options are to merge with S1 and S2 listed as open, or to take the loans (`RULE_BORROW_ON`) out until the court is reworked.

## Next
None.

## State I left
My scratch subfolder and the `logs/_pt*` folders deleted. Test runs added to `logs/`. This note is the only new file.

## About my brief
Nothing wrong.
