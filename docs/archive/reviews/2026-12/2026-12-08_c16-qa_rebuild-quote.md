# c16-qa — branch `rebuild-quote` (the materials wait in a REBUILD/REPAIR quote) — 2026-12-08
**Status:** RED — the new figure is wrong by an order of magnitude in the common case: in a city not burned, every stone REBUILD line and answer says "over 40 turns" for lime while the work is done in 4 to 8; and the case that motivated it (an order at turn 2) still gets no note.
**Looked at:** commit 733e6e1 on `rebuild-quote` (parent b3c6d25, `main`); worktree clean apart from this note and my ignored scratch folder.

## Bottom line
The note is information only and moves no money, no golden figure and no saved state, and its two tests do fail when it is removed. But `materials_wait` reads "what the makers made over the last 3 turns" as "what they can make": a lime kiln that is idle because nobody is buying counts as no kiln, and the quote says "más de 40 vueltas". Agents choose their material on this line, so a merge would steer them away from stone on a false figure. In the 1586 start the figure is 2-3 times too long from turn 3 to 20, and missing at turns 1-2, when 23 of the 32 works orders of the live run were given. Fix the rate (capacity, the town's reserve, the house's own stock) and the short-log case before merging; the document needs five figures corrected.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, decisions file sent to `os.devnull`; scenario `cartagena_1600` and seed 1700 unless said.
- `tools/build_ontology.py --check`: up to date (7 s). `tools/golden.py`: unchanged (11 s).
- `tests/test_live_run_1208.py`: 2 passed (0.7 s); in reverse order: 2 passed; `PYTHONHASHSEED=7`: 2 passed. With `test_obras.py` and `test_live_run_1207.py`, both orders: 78 passed (54 s, 71 s). Not the whole suite (caller's word).
- Five defects put back by pytest plugins (`-p`, scratch on `PYTHONPATH`): no briefing note, no answer note, open works not counted, makers' store not counted, always the cap. Each fails one of the two tests.
- Honesty probe: the 1586 city (`START_1586_THIRDS=True`), Obraje de Getsemaní the only cast house, `REBUILD workshop stone` at turn t, then run until the work leaves the book (70-turn horizon); t = 2, 3, 5, 8, 12, 16, 20, 25, 30. The same probe on the unburned city (`cartagena_1600` and `default`, turn 4). A per-turn trace of lime and stone: production, what open works owe, and trades by seller.
- Cost: `orders_open` and `options` for Obraje at turns 3 and 20, b3c6d25 (`git archive` into scratch) against 733e6e1. Briefing size: the `help` lines of every house, all of them cast, turn 5 of the 1586 city, old against new.
- Document figures: `run.json`, `run_report.md`, `summary.md`, `turns.jsonl`, `decisions.jsonl` of `logs/runs/20261208_095054_s1700_1586` and `20261207_160801_s1700_1586` (read only). Wall figures: the 1586 city with no cast, 60 turns, seeds 1700 and 42.

## Findings
**1. An idle maker counts as no maker, so every stone quote in a city not burned says "over 40" (run). RED.** `c1600/orders/agent_actions.py:554` takes `made` from `production_this_turn` over the last `AGENT_HIRE_USE_TURNS` turns, and `:560` turns `made <= 0` into the cap. The Calera de la Bahía makes no lime while nobody buys it (it holds 10, 8, 8 at turns 4, 8, 12). Result in `cartagena_1600` with no 1586 start: Obraje's briefing reads `stone ~1000/4t (but over 40t for cal: open works wait for 0, 10 in store, 0 made a turn)` at turns 4, 8 and 12. The order's answer says `pero de cal hay 10 en la ciudad, se hacen 0 por vuelta y otras obras esperan 0: más de 40 vueltas`, and the work is **done in 4 turns**. In `default` (Casa del Caribe, turn 4) the same answer is given and the work is done in 8. Reproduce: `SimEngine(seed=1700, scenario="cartagena_1600")`, cast = {Obraje de Getsemaní}, four turns, `agent_actions.apply(sim, "Obraje de Getsemaní", "REBUILD workshop stone", sim.turn)`, then run until the work leaves `sim.obras.works`. This breaks the commit's claim ("say how long the materials will take"), and the agent sees the false figure and acts on it. Direction: count what the makers can make (hands, recipe, inputs) rather than what they made while idle. Where that cannot be known, say there is no estimate instead of giving a number.

**2. The case that motivated the change gets no note (run + record). AMBER.** `:545` returns None while the log has fewer than 3 turns, and then nothing is said. Obraje's live order came at turn 2 (`decisions.jsonl` line 29). In the probe, the same order at turn 2 still answers "4 vueltas" with no wait, and the work takes 31 turns. In that run 23 of the 32 REBUILD/REPAIR orders that passed came at turns 1-2. The test asserts this None as intended (`tests/test_live_run_1208.py:31`). Direction: reckon on the turns the log has, at least one, or name the missing estimate in the quote.

**3. In the 1586 start the wait is 2-3 times too long from turn 3 to 20 (run). AMBER.** REBUILD workshop stone for Obraje, quoted 4 turns:

| ordered at turn | note says | done after |
|---|---|---|
| 2 | (none) | 31 |
| 3, 5, 8, 12, 16 | over 40 (cal) | 30, 28, 25, 23, 20 |
| 20 | over 40 (cal) | 14 |
| 25 | ~13 (cal) | 10 |
| 30 | (none) | 6 |

There are two causes, both missed by the count of makers alone. (a) The town's reserve (`TOWN_SUPPLIES` includes `cal`, `piedra`, `teja`, `cut_timber`, `fired_brick`; `market.py:694`) sells about 2 lime a turn (2 stone after turn 1), seller `TOWN`. Through turns 3-7 that is the only lime there is. (b) The kilns' output climbs from 0 to 12-16 a turn as the line is worked, while the estimate holds the last three turns' pace for the whole wait. Merchants and bodegas held no lime in this city, so I could not test whether their stock is missed. Direction: add the reserve's sales to the rate. Then decide with Daniel whether a figure this rough should be a number or a band ("long", "very long").

**4. The asking house's own stock is ignored (run). AMBER.** `:556` counts only the stores of houses with a building that makes the good. At turn 3 I gave Obraje the whole bill of a stone workshop in its own store. `materials_wait` still returns `(40, 'cal', 25, 180, 0, 0)` and the answer says "más de 40 vueltas"; the work is done in 6 turns. The same holds for any house that bought ahead, or holds material from an abandoned work. Direction: take the asking house's `obras.held_for_works` off its own need first.

**5. The tests do not reach findings 1-4, the REPAIR line or `act["wait"]` (run + read). AMBER.** Both tests run only the 1586 city at turn 3, the one setting where "over 40" happens to be the right answer. Nothing tests a city with an idle maker, the short log at the turn agents rebuild most, the REPAIR branch (`:3451`), or the value of `act["wait"]`. `test_no_wait_is_named...` checks only the first `;` segment of the line (`:50`). The mutants that do fail: no briefing note, no answer note, open works ignored, makers' store ignored, always the cap. Direction: add a test on the unburned city that compares the quote with the turns the work actually takes.

**6. Five statements in `docs/agents/AGENTS_AND_WORLD.md` do not match the run record (read + run). AMBER.**
- `:432-433` and `:444` say "Taller Moreau cut its cloth price eight times". There are eight PRICE orders, and two of them are `+0%` (turns 29 and 35), so it cut six times.
- `:433` says "cloth fell from 16 to 5.9". The market's cloth price is 16.1 at turn 1 and **5.04** at turn 40; 5.93 is turn 37, Moreau's own ask after its turn-36 cut. It was already 6.97 at turn 2.
- `:443-444` says Casa Aguirre's six "HIRE 1 workshop" orders were "each refused for want of cloth". Four were (turns 32-38). Turn 30 was refused as a glut ("hay 115 de ropa sin vender") and turn 40 on use ("hicieron 26 de las 78").
- `:436` says the workshop "stood in ruins until turn 33". `WORK_DONE` is in turn 32's log. The test's docstring says "for 31".
- `:429` says "3.1 USD per 100 turns". `run_report.md` gives it per 100 *live* turns (1.028 / 33); per 100 turns played it is 2.6.

Direction: correct the five.

## Acknowledged
K4 (cast and order table in module state; the test fixture sets the cast by monkeypatch and does not clear `_overrides`, within the limit). K10 (`engine.run_turn` and the others did not grow; this change touches none of them).

## Checked and sound
- Gate: ontology current, golden unchanged, new tests pass in either order and under another hash seed.
- No double count of the work being quoted: `_works` reckons before `book.open` (`:3409`). The house's other open works are in the line, which is right.
- `act["wait"]` goes only into the `order` field of the decisions record (`_decide`, through `last_decision`). It is not in `turn_log`, not in a save (no `act` is kept on the engine), and not in `order_text` or `_effect`. The rule houses' REBUILDs also run `materials_wait` (dry and applied), but their answer is thrown away (`obras.py:493`), so golden does not move.
- New constant in `config.py:1674` (`AGENT_WORKS_WAIT_MAX`), read through config; no new random draw, no money moved.
- Cost: `orders_open` went from 0.5-0.7 ms to 3.2-3.6 ms (the note is reckoned twice per material, `:3451`, `:3464`); `options` is about 1.0 s before and after, so the change is lost in it. Turn time did not change measurably. Briefing size: all houses' help lines together 73,953 to 76,211 characters (+3%); the largest single house 2,798 to 3,034.
- (e) The human seat (`tools/seat_desk.py`) reads the same `orders_open` help, so it gets the same text. The player has no REBUILD/REPAIR route, and the quote for a new building (`engine.add_player_building`) carries no wait. That gap is old (A3/A4) and this change does not widen it.
- (f) Confirmed in the run record: 214 applied, 21 refused, 6 turns skipped (13 in the third run), 1.03 USD, cast gold 22,393 against 18,363, Casa Aguirre 10,354/7,096, Moreau 2,634/5,396, cane estate 3,014/690 with hands 20 → 12, sawmill 178/-145, wall 0 of 24, treasury 96.4 at turn 20. The rule-only 1586 city has 535.7 at turn 20 and first cries the wall at turn 58 (seed 1700) and 53 (seed 42). The document's line "at turn 3 the lime makers hold nothing and make none while open works wait for 180 units" is true.
- (g) No home path, Windows user name, e-mail address or key in the commit; the author is `Daniel <daniel@local>`.

## Not checked
- Whether the cane estate was "offered no HIRE" in its briefing: I did not search the brain journal.
- Whether the note keeps a briefing inside its token budget: I found no per-briefing budget in config to test against; the size growth is above.
- Merchants' and bodegas' stocks as a source of materials (none held lime in the probe city).
- The whole suite (caller's word: it passed locally).

## Asks
- Should a materials wait be a number of turns, or a band ("long" / "very long")? The probe shows the number is rough even when the method is right.

## Next
Next: Bruno - `materials_wait`'s rate (last three turns' output) against what the lime kiln can make and what the town's reserve sells; in the 1586 city they differ by a factor of 2-3, and in a city not burned they differ entirely.
Next: Walter - trace "PRICE cloth +0%" answered "baja tela: 7.75 → 7.75" (`decisions.jsonl`, 2026-12-08 run, turns 29 and 35; also sugar cane), an older message fault seen while counting.
Next: Walter - `orders_open` raises AttributeError in `partners` (`agent_actions.py:2187`) for a Merchant named in the cast, on b3c6d25 too; find out whether a merchant can be cast.

## State I left
Scratch was `_crew_scratch/tomas/` in the `rq` worktree (plugins, probes, an export of b3c6d25); deleted. No other files written apart from this note, uncommitted. The run records under `logs/runs/` in the main checkout were only read. I saw no other session's files in `rq`.

## About my brief
The guide puts scratch inside the repository, while the caller named the `rq` worktree as my scratch copy. I used `rq/_crew_scratch/tomas/`, which satisfies both.
