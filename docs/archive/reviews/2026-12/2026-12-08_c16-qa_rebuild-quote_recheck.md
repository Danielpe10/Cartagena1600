# c16-qa — re-check of `rebuild-quote` after the RED note — 2026-12-08
**Status:** AMBER — the six findings of the RED note are closed or no longer apply, and the new line is true in the 1586 city from turn 1 until the line clears; what is left is wording ("ahead of yours", "esperará su turno" describe a queue the market does not keep), one case where the town reserve makes the note wrong, an untested and doubtful exclusion of the house's own works, and an untranslated good name in the Spanish answer.
**Looked at:** commit 9f2f73c on `rebuild-quote` (parent 733e6e1, after b3c6d25 `main`). Worktree clean apart from this note and my ignored scratch folder.

## Bottom line
The fix can merge as far as harm goes: the quote no longer promises a count of turns, it says nothing in a city that did not burn at the turns I tried, it speaks from turn 1, and it stops when the line clears (turn 32 in the 1586 city). Before or soon after merging: reword the note so it does not promise a place in a queue (building materials are shared among bidders, `market.py:845-854`, and a work ordered at turn 8 finished at turn 33 with the works opened at turn 1); decide whether the house's own open works belong in the line; and pass the Spanish names into `_works`.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, the decisions file sent to `os.devnull`, seed 1700. Scenario `cartagena_1600` unless said. "1586" means `START_1586_THIRDS=True`.
- Gate: `tools/build_ontology.py --check`: up to date (11 s). `tools/golden.py`: unchanged (13 s). `ruff check` on the two changed code files: clean.
- `tests/test_live_run_1208.py`: 6 passed (2.3 s), in reverse order 6 passed, `PYTHONHASHSEED=7` 6 passed. With `test_obras.py` and `test_live_run_1207.py`, both orders: 82 passed (66 s, 64 s). Not the whole suite (caller's word).
- The earlier note's reproductions: Obraje, `REBUILD workshop stone` at turns 4, 8 and 12 in the unburned city, and Casa del Caribe at turn 4 in `default`.
- The 1586 city, the same order at turns 1, 2, 3, 8, 16, 20, 25 and 30, run until the work leaves the book.
- A per-turn survey for 40 turns in three cities (unburned `cartagena_1600`, unburned `default`, 1586): what open works owe of each material, what makers hold, what other houses hold, what the town reserve offers, and whether `materials_queue` speaks for each material of a workshop.
- At each `default` turn where it spoke (29, 30, 31, 37, 40), the order given and run until done.
- Two works of one house (Compañía de Algodón: mill then workshop, both stone) in the unburned city at turn 4 and the 1586 city at turn 34.
- Nine defects put back by a pytest plugin (`-p`, scratch on `PYTHONPATH`): see finding 3.
- The live run record `logs/runs/20261208_095054_s1700_1586/decisions.jsonl` in the main checkout (read only): works orders by turn.

## The earlier findings
1. **Idle maker read as no maker, "over 40" in an unburned city: fixed.** No count of turns is given. Unburned city, turns 4, 8, 12: `materials_queue` is None and the answer has no note; the work takes 4 turns each time. `default` turn 4: no note (the work takes 8, see finding 2 below).
2. **No note at turn 2: fixed.** The note is said from turn 1 (the rules open 23 works during turn 1; at turn 0 there are none, and silence is right). The brain applies orders at `sim.turn` after the turn has run (`agent_actions.py:1877`), so the live run's 21 works orders at turn 1 would have seen it.
3. **Wait 2-3 times too long in the 1586 city: no longer applies** (no figure). What the line says now, ordered at turn t, work's own time 4:

   | t | note | done after |
   |---|---|---|
   | 1, 2, 3 | piedra: 558 / 532 / 499 wait, makers hold 0 | 32, 31, 30 |
   | 8, 16 | piedra: 363 / 162 wait, 0 held | 25, 20 |
   | 20, 25, 30 | cal: 128 / 85 / 21 wait, 3 held | 14, 10, 6 |

   Said every turn from 1 to 31, silent from 32, when the books hold no material owed. The town reserve is still not counted (finding 2 below).
4. **The house's own store ignored: fixed** (test `test_what_the_house_holds_itself_is_not_waited_for`, and the mutant that counts it fails that test). See finding 3 below for the house's own works.
5. **Tests did not reach the cases: mostly fixed.** Unburned city, turn 1, REPAIR and `act["queue"]` are now tested. One claim is still untested (finding 3 below).
6. **Five statements in `docs/agents/AGENTS_AND_WORLD.md`: fixed.** Six cuts, cloth to 5.0, the six refusals' reasons (four cloth, one unsold stock, one idle hands), done at turn 32, 3.1 per 100 live turns and 2.6 per 100 played all match the counts in the earlier note. The new paragraph (`:433-441`) matches the code.

## Findings
**1. The note promises a turn in a queue that the market does not keep (run + read). AMBER.** The briefing says "open works ahead of yours" and the answer says "la obra esperará su turno" (`agent_actions.py:569`, `:3406`). Building materials are not served in order of age: equal bids share a short offer in proportion to what each asks (`market.py:845-854`, `config.MARKET_TIE_SHARE_GOODS`), and a higher bid is served first. In the 1586 city, Obraje's stone workshop ordered at turn 8 left the book at turn 33, the same turn as the works opened at turn 1 (Secadero Bermúdez, Charcutería La Salchicha, Ahumadero El Humo, Compañía de Algodón, Tahona Espinoza, all 33). The new work did not wait behind them; it shared the lime with them. An agent told it must "wait its turn" is told something false about how it could get its materials sooner. Reproduce: 1586 city, cast {Obraje}, 8 turns, `apply(sim, "Obraje de Getsemaní", "REBUILD workshop stone", sim.turn)`, then 45 turns, and note when each work with piedra or cal leaves `sim.obras.works`. Direction: say what is true ("other open works want N of it and its makers hold M; materials are shared among the works").

**2. The town reserve is not counted, and in one case the note was wrong (run). AMBER.** `materials_queue` (`agent_actions.py:556-558`) counts only the makers' stores. The reserve (`town.for_sale`) holds 12 cal and 24 piedra from about turn 31 in `default`. At `default` turn 40 the note said "otras obras abiertas esperan 15 y sus hacedores tienen 4: la obra esperará su turno", and the work was done in its own 4 turns. In the other five turns where it spoke in `default` (29, 30, 31, 37) and in every 1586 case, the work was late (6-7 turns against 4; 5-7 against 1 for thatch), so the note held there. In the 1586 city the reserve is empty from turn 1, so it does not matter there. Reproduce: `default`, cast {Casa del Caribe}, 40 turns, `REBUILD workshop stone`. Direction: add `sim.town.for_sale(g)` to what is held, or name it in the note.

**3. The house's own open works are left out of the line, and no test checks it (run). AMBER.** `:546-547` skips works whose `_owner` is the asking house. The earlier note called it right that they count, and the fix reverses that without a test: the mutant that counts them passes all six tests. A house's own earlier work competes for the same material. The house's own store, taken off its need at `:552`, is also what `advance` draws into that earlier work (`obras.py:271`), so the same units cover both. Run: Compañía de Algodón in the unburned city at turn 4 orders its mill in stone, then its workshop in stone. The workshop's quote gets no note, says 4 turns, and takes 6. Direction: count the house's own works as waiting (or say why not) and add a test either way.

**4. The Spanish answer names the good by its code (run). AMBER.** `_works` has no `good_aliases`, so the answer reads "pero de cut_timber otras obras abiertas esperan 14" (`default`, turn 29) and would say `fired_brick` the same way, where other answers use `label()` (`agent_actions.py:711`) and `GOOD_ES` gives "madera", "ladrillo". This was already so in 733e6e1. Direction: pass the aliases into `_works`.

## Tests against defects put back
On `tests/test_live_run_1208.py` (6 tests). Each defect was put in by a plugin that replaces `materials_queue` or `_queue_note` in memory:
- `ahead > held` flipped: 5 fail. Note removed everywhere: 4 fail. Briefing note removed: 3 fail. Answer note removed: 3 fail. REPAIR line's note removed: 1 fails. Own store counted: 1 fails. Makers' store not counted: 1 fails. Choose the last short good rather than the longest line: 1 fails.
- **House's own works counted: 0 fail** (finding 3).

## Acknowledged
K4: the cast and the order table live in module state, and the fixture sets the cast by monkeypatch. Within the limit.

## Checked and sound
- `materials_wait`, `_wait_note`, `AGENT_WORKS_WAIT_MAX` and `act["wait"]` are gone everywhere outside `docs/archive/reviews/`. The ontology is current.
- No money moves. No random draw. `act["queue"]` goes only to the decisions record, as `act["wait"]` did. Golden figures do not move. `engine.run_turn`, `play_server.py` and `build_html` are untouched.
- Deterministic: on equal lines, the strict `>` at `:559` keeps the first good in the plan's order, and the plan's order is fixed.
- No home path, user name, e-mail address or key in the commit. The author is `Daniel <daniel@local>`.

## Not checked
- Bodegas and merchants as holders: none held a building material in any city surveyed ("other" holders were only works' owners, at most 16 piedra).
- `need` uses the house's whole store, while works draw only what is above `obras.input_reserve`. This matters only for a house whose own buildings burn the same material as an input. Read, not run.
- Cost: `_queue_note` is still reckoned twice per material line (`:3446`, `:3459`). Not measured again.
- The whole suite (caller's word).

## Next
Next: Danilo - "esperar su turno" / "ahead of yours" in the works quote, against the market's pro-rata sharing of `MARKET_TIE_SHARE_GOODS` (`market.py:845`).

## State I left
Scratch was `_crew_scratch/tomas/` in the `rq` worktree (plugin, probes, survey outputs); deleted. Nothing else was written apart from this note, which is uncommitted. The run record in the main checkout was only read.
