# c16-qa — branch `abasto-obligado` (the obligado del abasto, E44) before its pull request — 2026-12-17
**Status:** AMBER — every claim held in the cases I ran (money, off = `main`, save and load, hash seed), but two of the branch's own wirings have no test that fails when they break, and the "town buys his first" rule, never exercised by the rule city, has a clearing-loop gap once a second maker exists.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 75 min.
**Looked at:** commit 3f9b3af on `abasto-obligado` (code diff against 00b070f, the merge base; `origin/main` has moved only in art files); working tree clean apart from this note and my scratch folder.

## Bottom line
The machinery does what the commits say for the rule city: no unexplained money in any run, `ABASTO_ON=False` gives `main`'s turn logs hash for hash, a save in the middle of a contract resumes identically, and the result does not depend on `PYTHONHASHSEED`. Before the pull request: add a test for the market's `offers` hook and one for the bankrupt holder (F1, F2); both can be removed today with every test and the golden run still passing. F3 (the clearing loop's early `break` assumes offers sorted by price) and F4 (the obligado's priority makes the town pay his dearer price over a cheaper rival) do not show in 1600, which has one maker of meat in both scenarios, but they are what this machinery is for "the next staple" (bread, water), so they belong to Daniel's open readings now.

## What I ran
All in the Docker image `cartagena-game:latest` (Python 3.12.16), repository mounted writable, `PYTHONUTF8=1`, decisions file to `os.devnull` (`golden.clean_room`).
- Gate: `python tools/build_ontology.py --check` (up to date); `ruff check` on the six changed Python files (passed); `python -m pytest tests/test_abasto.py -q -p no:cacheprovider` (21 passed, 11 s); `python tools/golden.py` ("golden run unchanged", 25 s).
- Targeted suite forward and reversed, `-m "not slow"`: `test_worldstate, test_politics, test_licences, test_guardrails, test_contracts, test_cabildo, test_abasto` — 137 passed, 1 deselected (6 min), and the same seven files in reverse order — 137 passed, 1 deselected (4 min). No order dependence in these files. I did not run the whole suite (the caller's container was running the quick suite; the machine was loaded).
- Claim 2, old against new: `git archive 00b070f` into my scratch folder; a probe hashing every turn log (JSON, sorted keys, the new key `abasto` left out). `cartagena_1600` seed 1700, 40 turns, and `default` seed 42, 30 turns, 1600 start: `main`, branch with `ABASTO_ON=False`, branch as built.
- A probe on the branch, wrapping `AbastoBook.prepare/offers` to count asks lowered and offers taken out of price order: `cartagena_1600` seed 1700 40 turns with `PYTHONHASHSEED=0` and `=1`, and a save at turn 12, load, 28 more turns compared with the run without it; `default` seed 42 40 turns with the same save and load; `cartagena_1600` seed 42 100 turns 1586 start; `default` seed 1700 80 turns 1586 start.
- Mutations (a pytest plugin in my scratch folder that rewrites one function's source in memory; `-p mutplug`): 15 defects against `tests/test_abasto.py`, and 4 of them against `tools/golden.py`.
- A synthetic clearing (`Market._fill_consumer_demand`, as `tests/test_sim.py::test_the_clearing_fills_the_better_good_first_though_it_asks_more` builds it): two sellers of `cured_meat`, demand 10, with and without a contract.
- The briefing's worst case (`tests/test_sim.py::test_the_briefing_with_every_list_full_stays_inside_its_budget`, `found=True`) copied into my scratch folder, run once as written and once with the butcher (Carnicería El Cuchillo) in the cast, holding the meat contract and with a meat auction open all run (8 min).

## Findings

**F1 (run). The market's `offers` hook has no test: remove it and every test and the golden run pass.** `c1600/systems/market.py:1034`. `test_the_obligado_asks_no_more_than_his_price_and_the_town_buys_his_first` calls `AbastoBook.offers` directly; nothing checks that the clearing calls it. With the line replaced by `pass` in memory: `tests/test_abasto.py` 21 passed, `tools/golden.py` "golden run unchanged". The rule city cannot see it: in every run above the obligado's offer was never dearer than another offer of meat (counted 0 times), because there is one maker. Breaks: "a new verb has a test for each gate" in spirit, and claim 3 for the market as a whole. Direction: a clearing test with two makers where the obligado asks more and sells first (the synthetic under F4 is one).
(The `prepare` hook, `market.py:470`, is covered only by the golden run: removed, `tests/test_abasto.py` passes and the golden run moves 111 figures.)

**F2 (run). A bankrupt holder's contract ending has no test.** `c1600/systems/abasto.py:137` (`c["holder"] not in live`). With that condition removed in memory, `tests/test_abasto.py` 21 passed and the golden run is unchanged. The behaviour is right: my check (holder set bankrupt, `step(e, 5, ev)`) gives `ABASTO_ENDED` "…: la casa quebró." and `ABASTO_CRIED` the same turn. Breaks: claim 5 has no guard. Direction: that check as a test.

**F3 (read; latent with one maker). Putting the obligado first breaks the clearing loop's assumption that offers rise in price.** `c1600/systems/market.py:1063`: `if _wanted - curve_done - volume_sum <= 0: break  # every later offer is dearer still`. After `offers()` (line 1034) the first offer may be the dearest. In the buyers' return pass (`market.py:1228`, `curve_done > 0`), the obligado's dearer ask can make `_wanted` fall under what was already bought, and the loop stops before the cheaper rivals and imports after him; without a contract it would have reached them. `_p0` at line 1040, the price the gremio shares are reckoned at, is also read from `offers[0]`, now his. Not seen in any run: 1600 has one maker of meat in `cartagena_1600` and in `default`. Breaks: the docstring's "others sell to the town after his stock is gone" once there are rivals. Direction: when a contract reorders the offers, `continue` past him rather than `break`, or test the curve against the cheapest offer left.

**F4 (run; a design reading for Daniel). With a cheaper rival, the town pays the obligado's price and the rival sells nothing.** Synthetic clearing, `cured_meat` usual price 7.00, demand 10, 50 units each:

| obligado asks | rival asks | no contract | contract at the ceiling (7.35) |
|---|---|---|---|
| 1.0 × (7.00) | 0.8 × (5.60) | rival 10 at 5.60 | obligado 10 at 7.00 |
| 1.3 × (capped to 7.35) | 0.8 × (5.60) | rival 10 at 5.60 | obligado 9.85 at 7.35, rival 0.15 at 5.60 |
| 0.8 × (5.60) | 1.0 × | obligado 10 at 5.60 | obligado 10 at 5.60 |

This is claim 3 as written ("the town buys his offers first"), so it holds; but the config comment (`config.py`, "the contract is a brake") and the plan's reading hold only while he is the cheapest or alone. With a second maker the contract raises what the town pays. Direction: Daniel's choice (see Asks); the plan §4 paragraph should say which.

**F5 (run). The rule bid's ceiling gate is not tested apart from the bid's own gate.** `c1600/orders/agent_actions.py:3596`. With `if bid > a["ceiling"]` made `if False`, `tests/test_abasto.py` passes and the golden run is unchanged: the rule house then sends `BID … <over the ceiling>` and `AbastoBook.bid` refuses it at the legality gate, so the outcome is the same but each turn adds a refused decision to the log. Breaks nothing in the run; the test named "…the plaza is under the ceiling" does not test that gate. Direction: assert no BID decision was recorded, or drop the duplicate gate.

**F6 (run). `ABASTO_ON=False` is `main` except for one turn-log key.** `c1600/systems/abasto.py:253` writes `turn_log["abasto"]` (an empty snapshot) every turn, and every world gets a book, with the abasto off. Turn logs without that key: identical to `main` every turn (`cartagena_1600` 1700 × 40, `default` 42 × 30). Also read: with the switch turned off while a contract runs, `settle`, `prepare` and `offers` still enforce it (they read `self.contracts`, not `table()`), and `step` never ends it (it walks `table()`). A save refuses to load under other config without `force=True`, so this needs a forced load or an in-memory switch. Direction: say "behaviour equals `main`'s, plus an empty `abasto` key", or skip the key and the contracts when off.

**F7 (read). The ontology's `engine_holds` and `turn_log_keys` do not list `sim.abasto` or `turn_log["abasto"]`.** `tools/build_ontology.py` reads `SimEngine.__init__` and the turn-log writes in `engine.py`; the book is made lazily (`abasto.book`) and the key is written in `abasto.py`. The same is true of `muralla` before this branch, so the gap is the generator's, not new here, but the crew's map of a turn now misses one more book and key. Direction: Danilo to judge (Next).

## Acknowledged
- K4: the cast and the order table live in `agent_actions`; my runs used `clean_room`.
- K5: the golden run does not reach a second maker of a staple (now relevant to F1, F3, F4; I propose it be added to K5's list or tested, see Asks).
- K10: `engine.run_turn` grows by two lines, each with a comment saying why.

## Checked and sound
- **Claim 1, money.** Worst `turn_log["flows"]["unexplained"]` 0.0 in every run (six runs, 30 to 100 turns, both scenarios, both starts); `test_a_run_awards_the_abasto_and_keeps_every_peso` fails when the fine is not credited to the treasury. The fine moves house → `governor.treasury`, the same pattern as `gremios.settle`; `ledger` has no internal-transfer call, so this is not a bypass.
- **Claim 2.** As F6.
- **Claim 3.** The cap: `prepare` lowers only the holder's own non-import asks of that good to `min(ask, price)` (unit test fails when `prepare` is a no-op; asks lowered 2 to 8 times in 40 to 100 turns). Order: F4's table.
- **Claim 4.** Balance, the cap at what the town wanted, the cap at his gold: each mutation (`short = due - sold`; `due = duty`; no `min(gold)`) fails a test.
- **Claim 5.** Forfeit, bar, re-cry next turn: mutations of the bar and of `next_cry` fail tests; the bankrupt holder as F2.
- **Claim 6.** The rule bid goes through `apply()` (text `BID cured_meat <price>`, parsed by `abasto.word`); the `supplied_by` gate's mutation fails a test; the ceiling as F5. `_bid` refuses a non-maker (mutation fails a test).
- **Claim 7.** A world without `.abasto` and a book without `.supplied`: covered by `test_a_world_saved_before_the_abasto_gets_a_book`; a real save at turn 12 (contract cycle running) and load: the next 28 turn logs equal the uninterrupted run's, hash for hash, on `cartagena_1600` 1700 and `default` 42; after load `sim.market.abasto is sim.abasto`.
- **Claim 8.** `c1600/systems/abasto.py` imports only `c1600.sim.config` and `c1600.sim.resources` (foundations); the ontology check passes and lists it as `world`.
- **Determinism.** `cartagena_1600` 1700, 40 turns: the same full-log hash under `PYTHONHASHSEED=0` and `=1` (the `set` iteration in `settle` updates each house independently).
- **Gremios.** One maker, so no guild of meat can form in 1600 (read). If one did, `abasto.prepare` runs after `gremios.prepare` (`market.py:466-470`) and can put the obligado under the guild's floor with no breach recorded, since a breach is only an ordered `PRICE` under it (`gremios.py:141-148`): the contract wins over the floor silently. **Tasas:** the Cabildo's cap is applied after (`market.py:471-476`), so the lower of the two holds; the fine is reckoned at the contract price either way. Neither is wrong; neither is written down.
- **Token budget.** The worst case as written on this branch: 8,995 tokens (Compañía de Algodón), budget 9,000; schema 1,442 of 1,450. With the butcher in the cast, holding the contract, its auction open: worst 8,254 (Casa Aguirre), the butcher's own 7,800 with both abasto lines; schema 1,321. Inside the budget. The base case has 5 tokens of room; I did not measure it on `main`, so I cannot say whether this branch used any of it.
- **Documents.** Plan §4 "Built", E44's row and the journal entry: 40%, 0.75 to 1.05, three strikes, 8 turns, one verb `BID`, match `config.py`. The scorecard figures quoted (3.83 → 3.33, 0.683 → 0.684, 0.390 → 0.387, 0.468 → 0.457) match the two scorecard files. My seed 42 1586 run (100 turns) gave 9 awards, 4 short turns, 0 forfeits, as the probes table's row.
- **Evidence for "neutral for the rule city".** Enough for the rule city, in my judgement, for the reason the probes give: one maker, and the contract rarely binds (asks lowered 2 to 8 times a run, by 1.4 to 5.0 pesos in all). The scorecard's means move within noise, but which houses fail changes per seed (seed 1700: La Casa Flamenca fails only on the branch; Calera de la Bahía only off), which says the runs diverge, not that the abasto harms or helps. It says nothing about agents or rival makers (F3, F4).
- The golden update is in its own commit (e680187) with a reason in the file; at e808c3b alone the golden test would fail. Same pull request, so within the rule.

## Not checked
- The whole suite and `tools/test_fast.py` (machine loaded; the caller's container was running the quick suite). The slow tests not at all.
- A live agent bidding for the abasto (no model calls); the player: `c1600/server/play_server.py` has no route that sends `BID`, so the player cannot bid for an abasto (read; the same as the wall).
- The 1600-start rows of the probes table, and seeds other than 42 and 1700 of the 1586 table.

## Asks
- F4: with rival makers, should the obligado be first even when dearer (as built: the contract raises what the town pays), or first only at an ask no higher than the cheapest rival's, or simply capped and sorted by price like everyone else?
- Should "a second maker of a staple" join K5's list of what the golden run does not reach, or get its own scripted case, before bread or water gets an abasto row?

## Next
- Next: Danilo - `engine_holds` / `turn_log_keys` in `studio/ontology.json` omit books made lazily and keys written outside `engine.py` (`abasto`, `muralla`).
- Next: Bruno - meat volume and mean price per turn, `main` against the branch, on the 1600 start (the probes table says unmet 0.136 → 0.150, a rise the journal calls level).

## State I left
- Scratch folder `_crew_scratch/tomas/` (an export of 00b070f, probes, outputs, one save file per probe run) deleted at the end.
- Runs inside the container wrote nothing outside the scratch folder that I know of (decisions file to `os.devnull`; the brain's journal pointed into the scratch folder).
- Other containers of the image were running (the caller's); I left them.

## About my brief
- Nothing wrong. The suite-time guidance (targeted single-process runs, `tools/test_fast.py` for the rest) fit a loaded machine.
