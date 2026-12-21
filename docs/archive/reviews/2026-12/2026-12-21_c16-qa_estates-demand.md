# c16-qa — branch `estates-demand` (rulings E68-E70) before merge — 2026-12-21
**Status:** AMBER — the gate passes, money balances in every run tried and saves resume; but the stored stock a briefing and the turn log show is a turn stale, three mutants pass the tests, the briefing's worst-case test does not reach the new line, and the journal's reason for the fall in hands is not what the runs show.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** commits c4cd1c6 (code) and e10e67a (docs) on `estates-demand`, base ae2f619; working tree clean.

## Bottom line
E68-E70 do what the rulings say, and the journal's tables reproduce to the digit. Merge-worthy after F1 (refresh `stored` when the turn log is written) and F2 (three tests); F3 and F4 are one-line document fixes. F5 is a latent defect, reached only in a case I built. F6 and F7 are for Daniel.

## What I ran
Interpreter: the one the caller named; `PYTHONUTF8=1`; scratch in the worktree's `logs/tomas/`.
- Gate: `tools/test_fast.py --all`: 1000 passed, 4 skipped, 1 failed (the known container-only `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`), 79 s. The same in reverse file order, one process (`--workers 1`, 70 files): the same result, 268 s. `build_ontology.py --check`: up to date. Ruff (Docker): all checks passed. `tools/golden.py`: unchanged, also under `PYTHONHASHSEED` 0, 1 and 12345.
- New tests alone: `tests/core/test_estates.py`, `test_aguada.py` and the golden test: 28 passed.
- Money: `cartagena_1600` seed 1700 and `default` seed 1700, 120 turns each; `frontier` and `ciudad` seed 7, 80 turns; `frontier` seed 7, 160 turns (107 natural seizures). Worst `flows.unexplained` 0.0 in every run. 23 and 21 fleet loadings; the budget never went over 1,500.
- A one-turn fee spike (`BODEGA_STORAGE_FEE_RATE` 1000 for one turn) to force seizures in mid-run: unexplained 0.0 on that turn and after.
- Save and load at turn 18, with seized books and stored stock in the world, then 22 more turns (five and four fleet loadings): identical turn logs to a run that never stopped, on `cartagena_1600` seed 1700 and `default` seed 42. A world with `stored` and `seized_stock` removed from every house (an older save) runs 22 turns without error.
- Mutants, as a pytest plugin (monkeypatch, no edit): 10 run against the three files above; results under F2.
- Journal figures: `failure_probe.py` at 200 turns, on this branch and on ae2f619 (exported with `git archive`); `econ_scorecard.py`; `failure_probe.py --turns 300`. All three tables match the committed files line for line (except for the label and commit). The estates' medians match: +5,153 / +6,129 / +1,459, before −2,282 / −2,114 / −2,571.

## Findings
**F1 (AMBER, run). The `stored` a briefing and the turn log show is from before the turn's deposits, fleet purchases and seizures.** `engine.py:2165` calls `note_stored` before the houses decide; `Casa.snapshot` (`casa.py:432`) writes it at the end of the turn. On `cartagena_1600` seed 1700, 60 turns: in 57 turns some house's logged `stored` is more than 5 units off what the bodegas hold at the end of that turn. Examples: Vega de Torquemada, turn 4: 207 tobacco logged, 0 held (the fleet bought it that turn); turn 1: 0 logged, 225 held; after a seizure, 156 raw cotton logged for Hacienda San Marcos and 0 held. Repro: `logs/tomas/p9_stale.py` (sum `tenant_inventory` per house after `run_turn` and compare with `tl["agents"][i]["stored"]`). Breaks E68's "a cast agent's briefing shows it": the briefing shows last turn's figure. The farm's hiring is right: it reads `stored` at the start of the next turn. Direction: call `note_stored` again just before the snapshots, or have the snapshot compute it.

**F2 (AMBER, run). Three mutants pass every test.** The new tests, `test_aguada.py` and the golden test all pass with each of these defects put back:
- the engine never calls `sell_seized` (`engine.py:2191`): seized goods would sit with the owner unsold. The golden run has no seizure, so nothing reaches it.
- `retornos` pays bankrupt sellers and tenants (`retornos.py:70`, `:94`).
- 9a stops skipping seized goods (`engine.py:2197`), so a seized import good is offered twice, once by `sell_seized` and once at the import price.

Repro: `logs/tomas/mutplug.py`, `MUT=<name> pytest -p mutplug tests/core/test_estates.py tests/core/test_aguada.py tests/core/test_worldstate.py::test_golden_run_has_not_moved`, with `logs/tomas` and the root on `PYTHONPATH`. Seven other mutants were caught: four by the golden test only (no `note_stored` call, `note_stored` reading only the first bodega, `retornos` without the clamp to the seller's stock, without the era filter). Direction: one engine-level test that forces a default and sees the owner's sell order; one test with a bankrupt tenant; one test of 9a with a seized import good.

**F3 (AMBER, run). The briefing's worst-case test does not reach the new line, and `BRIEFING_TOKEN_BUDGET`'s comment is now out of date.** I recorded every briefing `test_the_briefing_with_every_list_full_stays_inside_its_budget` builds (`test_brain.py:854`). The worst is 9,905 tokens, and none of the 160 briefings carries "in the bodegas, at a fee". When I forced every house's `stored` to the three longest good names at 99,999 units, the worst was 9,927 of 10,000. It still fits, but the comment at `config.py:1272` says 95 tokens are left; there are 73. The test is meant as a bound, and for this line it is now a sample. Direction: fill `stored` in the worst case, and update the comment's figure.

**F4 (AMBER, run). The journal's "The cost is hands. The estates shed the hands that grew the unsold crop, and hands at work fall to 0.392" is not what the runs show.** The 0.392 (before 0.462) is the scorecard's one reading at turn 200 (`econ_scorecard.py:81-82`). Averaged over the 200 turns, under the scorecard's own settings (1586 start, `cartagena_1600`), hands over room fall from about 0.363 to 0.340 (five seeds old, six new). The three estates' farms employ more on average, not fewer: 35.2 hands against 33.5 over seeds 1700, 42, 7, 11 and 99. Seed 123 on the old code lost an estate's farm, so it is left out. Repro: `logs/tomas/p7_hands.py <seed>`, run from the worktree and from the export of ae2f619. Direction: correct the sentence and name it as an end-of-run reading. Where the fall comes from is not traced here.

**F5 (AMBER, run, a case I built). The seized book never drains while the owner keeps any of the good, and while it lasts 9a stops selling the owner's own import stock of that good.** In `bodega.sell_seized` (`bodega.py:448-461`), `book[g] = min(book[g], inventory[g])`, and a sale never reduces it. The book goes only when the stock falls under 0.5. Both bodega owners restock `salted_fish` and `cured_meat`, which tenants also deposit. I put 50 salted fish in a tenant's slot, forced the default, and added 8 units a turn to the owner's stock to stand for its restock. The book stayed at 7.9 for 25 turns. The owner's stock grew to 32, and none of it was offered at the import ask: only 7.9 a turn, at 0.9 of the market. Repro: `logs/tomas/p3_book.py`. With the natural restock (`p8_restock.py`, seeds 1700 and 42) the seized fish sold out within a turn and the book cleared, so I did not see this in a free run. Direction: reduce the book by what the owner's seized orders sold, or carry the seized goods in their own pile.

**F6 (low, run; for Daniel). The fleet pays any ask up to the price ceiling.** An unsold tobacco order at 999 was bought at the clamped 4.84, against a market of 2.2: 77.5 units took the whole 1,500 budget. Under E70 ("at the sellers' asks") this is as ruled. But a cast house could price above the town's reach and let the fleet buy it at 2.2 times the market. See Asks.

**F7 (low, run). Seized building materials pile up with the bodega owners.** `frontier` seed 7, 160 turns: 107 seizures, almost all timber, clay and stone, from failing material houses. At the end the owners hold books of 273 timber, 444 clay and 212 stone, and 89, 130 and 93. `sell_seized` offers them every turn at 0.9 of the market, under the producers who are still trading. This comes from the thin demand for building materials (E67, the next piece of work), not from a fault in E69. Gold dust seized from tenants (229.6 in my fee-spike run) also stays put: the Crown buys dust only from holders of the "farm" licence (`config.CROWN_BUYS_LICENCE`).

**F8 (note, run; not claimed by the change).** The one-turn swing from a skeleton crew to a full crew, the tracer's "Next: Tomas", still happens. Counting jumps from 2 hands or fewer to within 2 of a full crew, three estates, 200 turns, seeds 1700, 42 and 7: 61 against 47 before (1600 start), and 63 against 59 (1586 start). The hiring rule still goes back to the full crew once the stock in hand plus the stock stored falls to two weeks' yield. On `default` seed 42, Cañaveral sat at one hand for 62 turns running and then came back, so a farm does not starve for good.

## Acknowledged
- K5: the golden run does not reach failed houses. That is why the seizure path (F2) shows up only in the mutants.
- K10: `engine.run_turn` grows by three calls, each with a reason given in its comment.

## Checked and sound
- Money: `retornos._pay` credits the seller and books `ledger.EXTERIOR`; a seizure moves goods, not money. Unexplained is 0 in every run above, forced seizures included.
- `retornos`: it never takes more than a seller holds (the clamp binds in the golden run, see F2), never goes over the budget (q ≤ room ≤ left), skips bankrupt tenants and sellers, and buys only goods of the scenario's era (`cartagena_1600` drops `indigo_cake`). Aguada on the same turn takes water only, and both add to `fleet_trades`. Only purchases from the market's leftovers go to the guilds' `settle`: a sale out of a bodega is at the market's price, not at an ask the member chose. Gremio breaches, the Fiel's tasa and the abasto caps apply to the asks before the fleet buys.
- `note_stored` counts bodegas whose owner failed. Those goods can still be withdrawn, so that is right; a razed bodega holds nothing.
- Seized goods cannot loop: the two bodega owners have no farm or mill, so they have no deposit threshold. No owner deposits into a bodega or defaults on a fee.
- The player: a player's building is a `Casa` in `engine.agents`, so its farm counts its stored stock. That comes after `player_worker_target` (`farm.py:180-183`), so a head count the player sets is untouched, as E71 rules. `PlayerCasa` itself owns no bodega.
- Saves (above). No new module state; nothing new for `_collect_module_state`.
- The golden file is updated with a reason; the ontology diff is generated.
- No home path, user name or e-mail address in the diff. Commit metadata carries the GitHub noreply address.
- DECISIONS E68-E71 against the code: accurate.

## Not checked
- Where the fall in hands at turn 200 comes from (F4): not traced.
- A live cast run with the brain: briefings were built only by the scripted provider in the budget test.
- The tracer's `2026-12-21_c16-tracer_building-demand.md` (in the docs commit): checked for personal data only, not its figures.

## Asks
- F6: should the fleet pay at most the market price (or a multiple of it) for leftovers, or the seller's ask up to the ceiling as built?
- F7: should a bodega's owner keep seized goods that nobody buys (as built), or should they go back to the market at a lower price?
- If a cast house sees its stored stock in its briefing, should a player see it too on the game page?

## Next
Next: Bruno - the scorecard's "Hands at work ÷ room" at turn 200 (0.392) against its mean over the run (about 0.340), and where the difference from 0.462 comes from.

## State I left
`logs/tomas/` (scripts, an export of ae2f619, probe outputs) deleted when done. The tracked file I wrote is this note, not committed. No tracked file was changed. The runs wrote nothing else to `logs/`: decisions went to `os.devnull` through `golden.clean_room`.

## About my brief
- The guide says to put scratch in `_crew_scratch/tomas/`; the caller named `logs/tomas`, and I followed the caller.
- The guide gives the quick suite 14 to 23 minutes in one process. On this machine the full suite took 4.5 minutes in one process (79 s across six), so a reverse-order run is cheap.
