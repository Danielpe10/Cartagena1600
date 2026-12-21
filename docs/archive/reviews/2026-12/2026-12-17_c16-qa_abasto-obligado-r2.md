# c16-qa — branch `abasto-obligado`, re-check after the fixes (round 2) — 2026-12-17
**Status:** AMBER — F1, F2, F3, F5 and F6 are fixed and hold. The new `cheaper` rule in `settle` also excuses a shortfall that others fill after the obligado has run out, the city's reserve included. An obligado who brings no meat can then keep the contract unfined.
**Level:** 3 (asked: re-check of a level 3 change; the fix touches `c1600/systems/`). **Round:** 2 on this topic. **Took:** about 25 min.
**Looked at:** commit 4e8b1e9 on `abasto-obligado`; working tree clean apart from this note and my scratch folder.

## Bottom line
The new ordering is right: offers are sorted by the market's own key and the obligado goes first only among equal prices, so the clearing's `break` holds again. Every fix has a test that fails when the fix is undone. One thing is left before the pull request. `cheaper` (`c1600/systems/abasto.py:230`) takes off the duty every unit any other seller sold the town below the contract price. That includes sales made after the obligado's own stock was gone, and the city's reserve, which by the market's code only ever sells after every offer. In the rule city every unit it took off came from the reserve and none from a rival that sold before him. It changed no outcome in the runs I made, but it leaves the duty open to an agent's play (R1).

## Earlier findings
| | Was | Now |
|---|---|---|
| F1 | the market's `offers` hook had no test | **Fixed.** With the hook line removed in memory, `test_the_market_asks_the_book_for_the_order_of_a_staple_under_contract` fails (1 failed, 25 passed). |
| F2 | a bankrupt holder's contract ending had no test | **Fixed.** With `c["holder"] not in live` removed, `test_a_bankrupt_holders_contract_ends_and_is_cried_again` fails. |
| F3 | the obligado put first broke the clearing's "every later offer is dearer" `break` | **Fixed.** `AbastoBook.offers` sorts by `(round(key, 6), not his)`, with the key the market's `ask ÷ quality`. Putting back the old "his first" order fails 2 tests. `_p0` (`market.py:1040`) is again the cheapest offer by the market's key, as on `main`. The gremio shares are reckoned over the same list, so the order does not change them. |
| F4 | with a cheaper rival the town paid the obligado's price | **Changed**, by the builder's choice "first among equal prices"; it waits for Daniel. The town now buys the cheaper rival first. The duty side of this choice is R1. |
| F5 | the rule bid's ceiling gate was not tested apart | **Fixed.** With the gate removed, the test fails (it now checks that `apply` is never called over the ceiling). |
| F6 | off, the branch wrote an empty `abasto` key, and a running contract outlived the switch | **Fixed.** `cartagena_1600` seed 1700, 30 turns, 1600 start: `main` (00b070f) and the branch with `ABASTO_ON=False` give the same hash over the whole turn logs, all keys included, and no `abasto` key. With `step`'s `contracts.clear()` removed, the new test fails. |
| F7 | the ontology omits lazy books and keys written outside `engine.py` | **Still open**, left for Danilo as the builder says. |

## What I ran
All in the Docker image `cartagena-game:latest` (Python 3.12), repository mounted writable, `PYTHONUTF8=1`, `golden.clean_room`.
- Gate: `python tools/build_ontology.py --check` (up to date); `ruff check` on `abasto.py`, `market.py`, `tests/test_abasto.py` (clean); `tests/test_abasto.py` 26 passed (8 s); `python tools/golden.py`: "golden run unchanged".
- Mutations, one defect in memory each, against `tests/test_abasto.py`: hook removed, the quality key ignored, the old order, `cheaper` removed, the bankrupt check removed, the ceiling gate removed, `contracts.clear()` removed when off. Six fail a test. One passes, the key ignored (R2).
- Off against `main`: `git archive 00b070f`, full-log hash as above.
- `cheaper` in the rule city: I wrapped `settle` to count the units it takes off and who sold them. Runs: `cartagena_1600` seeds 42 and 2024 (100 turns, 1586 start), `default` seed 1700 (60 turns, 1600 start). I ran seed 2024 and `default` 1700 a second time with `cheaper` removed in memory.
- An obligado with empty stalls in a real world: `cartagena_1600` seed 1700, contract at the ceiling (7.35) from turn 4, his meat offers taken out of the book before each clearing, 12 turns, with and without `cheaper`.
- `settle` alone (duty 4, contract 7.35, five turns) in three cases, with and without `cheaper`.

## Findings

**R1 (run). `cheaper` excuses what others sell after the obligado has run out, the city's reserve included.** `c1600/systems/abasto.py:230` counts every sale to the town by another seller at a price under `c["price"]`, the contract's cap. It does not compare with what he actually asked, or ask whether that sale came before his. Two kinds of sale come after him:
- **The city's reserve (`ENDOWMENT`).** It sells only once every offer is gone (`market.py:1142`), at the turn's price so far, which under his cap is under his cap.
- **A rival after he ran out.** He may ask less than his cap, sell what he has, and then a rival priced between his ask and his cap sells the rest.

`settle` alone (duty 4, cap 7.35, five turns):

| case | with `cheaper` | without |
|---|---|---|
| he sells 0; the reserve sells the town 6 at 7.00; nothing unmet | held, 0 short turns, 0 fines | forfeited |
| he asks 5.00 and sells 1; a rival at 6.00 sells 5 after him | held, 0 short turns, 0 fines | forfeited |
| he sells 0; an import at 7.00 (under the cap) sells 6; 0.5 unmet | forfeited | forfeited |

In the third case `cheaper` cuts the duty to 0.5, which is under the half unit that counts as a short turn. The running balance still builds up, though, and the contract is lost by the end, so imports that undercut him do not yet hide a shortfall in that case.

In the rule city every unit `cheaper` took off came from the reserve: 12.3 units over 4 turns (`cartagena_1600` 42), 3.82 over 1 turn (2024), 47.19 over 17 turns (`default` 1700). It took none from a rival that sold before him, the case it was written for. It changed no event count in the two runs I made both ways: the same awards, short turns and forfeits on `cartagena_1600` 2024 and on `default` 1700. The empty-stalls world was fined and forfeited in the same turns with and without it, because unmet meat (7 to 16 units) kept what the town wanted far above the duty.

So the rule city is safe today. An agent, though, can bid the ceiling, bring little or nothing, and go unfined whenever the reserve and rivals cover the town below the ceiling, while the contract keeps everyone else out of the auction for its term. The new test `test_what_a_cheaper_rival_sold_the_town_is_off_his_duty` has the rival selling while the obligado had no offer, so it cannot tell "sold before him" from "sold after he ran out".

Breaks: claim 4 (the duty) and the config comment's "a rival cheaper than his cap sells first, and what it sells is off his duty": what is taken off is not limited to what sold first. Direction: count only sales by a house or an import priced under his own lowest ask that turn (and so sold before him by the market's key), and never `ENDOWMENT`; add a test with him short and the gap filled after him.

**R2 (run, small). Nothing checks that the market's quality key reaches the order.** `abasto.py:205`. With `key` ignored (sorted by bare ask), all 26 tests pass. The hook test checks only `key is not None`, and quality is off by default (`SKILLS_ENABLED`). There is a related gap: `cheaper` compares the bare trade price, while the order uses ask ÷ quality, so with skills on the two disagree. Direction: one assertion with two offers of different quality.

## Acknowledged
- K4: the cast and the order table live in `agent_actions`; runs used `clean_room`.
- K5: the golden run does not reach a second maker of a staple. R1 and R2 live there.

## Checked and sound
- No double count: `cheaper` is never more than what others sold the town, so `wanted` stays at or above `unmet` and the duty is never negative.
- Money: worst unexplained 0.0 in all four rule runs.
- `_p0` and the gremio shares: see F3 above. The abasto still overrides a guild's floor without a breach (round 1, read). No guild of meat forms in 1600.
- Documents: the config comment, the plan §4 paragraph, E44's row and the journal's QA entry all say "first among equal prices", which matches `offers`. The journal's "the golden run is unchanged by these fixes" matches my run. The config comment's "what it sells is off his duty" is wider in the code (R1).

## Not checked
- The whole suite and `tools/test_fast.py`; the builder reports the quick suite passed before these fixes, not after.
- A live agent gaming the duty (no model calls); R1 is shown on `settle` and the market's order of sale.

## Asks
- F4/R1 together: with rivals, the obligado's privilege is now near nothing (first among exactly equal prices). Should what others sell be off his duty at all? If so, only what sold under his own ask, or also what filled his gap after he ran out?

## Next
- Next: Danilo - F7 (`engine_holds` / `turn_log_keys` omit `sim.abasto`, `turn_log["abasto"]`, and `muralla`'s).

## State I left
- Scratch folder `_crew_scratch/tomas/` deleted at the end.
- Nothing else written; decisions file to `os.devnull` in every run.

## About my brief
- Nothing wrong.
