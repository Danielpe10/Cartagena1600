# c16-qa — re-check of branch building-names after the fix — 2026-12-08
**Status:** AMBER — the eight earlier findings are fixed or nearly so and the gate is green, but the F7 fix stops counting reversals for unnamed HIRE/FIRE orders (main counted them), the new means-gate row lookup has no test, and a text FIRE with a plural or a typo still cuts another building.
**Looked at:** commit 1a0c835 on `building-names` (fix over 412c55b and b9f4c92; base main 068f670). Working tree clean apart from this note.

## Bottom line
Before merge: (1) `behaviour.score` must give an unnamed `HIRE 4` / `FIRE 2` one key again (N1); (2) add a test that reaches the hiring gate's row for the second works of a stage (N2). Decide N3, the text-order leniency: for FIRE I think it is wrong. N4 (one prompt line) and N5 (a latent assumption) can wait if they are written down.

## What I ran
The interpreter the caller named, `PYTHONUTF8=1`, scenario `cartagena_1600` seed 1700 unless said.
- `tools/build_ontology.py --check`: up to date (14 s). `tools/golden.py`: unchanged (13 s).
- `test_building_names, test_live_run_1207, test_obras, test_agent_behaviour` (`-m "not slow"`): 98 passed (113 s). The same in reverse order (a plugin that reverses the items): 98 passed (105 s). Full suite not run (the caller's).
- Defects put back in memory, plugins loaded with `-p`, against `test_building_names.py` (8 tests, about 10 s each): `_of_place` ignores the name: 1 fails. Own names all masculine: 2 fail. main's `hands_used`: 1 fails. Accent folding removed: 2 fail. Unknown typed `where` dropped again: 1 fails. Answer without article: 2 fail. Old sort (`key=len`), put in through a `sitecustomize` so the test's subprocesses get it too: the hash-seed test fails. Hiring gate takes the first row of the stage again: **8 pass**. The same over six files (`test_building_names, test_live_run_1207, test_defects_1204, test_player_gates, test_live_run_1208, test_obras`): **127 pass** (125 s).
- Probes (scratch, deleted): the parser under 12 hash seeds; folded-name collisions; typed and text `where` words; the log order against `agent.buildings` over 30 turns in both scenarios and across a save and load at turn 5; a second workshop (herrería) added at turn 2 and logged for 4 turns; main's `behaviour.score` from `git archive 068f670`.

## Earlier findings
- **F1 fixed (run).** 12 hash seeds give one reading of 8 two-name orders. The test fails when the old sort is put back.
- **F2 fixed (run).** With a herrería logged beside the sastrería, `hands_used` gives each building its own rows (sastrería 8/8, herrería 4/4, checked by hand against the log by chain). The gate reads the herrería's own row: with no iron ingots it is refused with "un lote pide 2 iron_ingots y hay 0.0", where the old row (the sastrería's cloth) let it through. The assumption that the log lists a house's buildings in `agent.buildings` order holds: 0 mismatches over 30 turns in `cartagena_1600` and `default`, and after a save and load. A works added inside the window is not judged (`None`), as claimed. On removal, see N5. Test gap: N2.
- **F3 fixed** (run by its new test; read at `agent_actions.py:846`).
- **F4 fixed for typed orders and for accents (run).** All 40 names are distinct once folded. `sastreria`, `obraje de anil`, `  Sastrería ` and `Añilar` read right. An unknown typed `where` is refused at the shape gate. `""` and `None` mean "no building". For text orders, see N3.
- **F5 half fixed.** The args are fixed and the ontology is current. The prompt line is still there (N4).
- **F6 fixed (run).** Both tests now fail with their defect put back.
- **F7 changed.** Named orders are fixed; unnamed orders regress (N1).
- **F8 fixed (read and run).** The doc sentence holds in the cases I tried. The `PLACE_ES` comment is right. Answers read "en la herrería", "en el algodonal".

## New findings
**N1 (AMBER, run): unnamed HIRE/FIRE orders no longer count as reversals.** `c1600/brain/behaviour.py:126`: `order_kind("HIRE 4").split(" ", 1)[-1]` is `"HIRE"`, and for `FIRE 2` it is `"FIRE"`, so the two never share a key. Reproduce: `behaviour.score({"rows": [], "orders": [{"turn":1,"action":"HIRE 4","applied":True},{"turn":2,"action":"FIRE 2","applied":True}]})["reversals"]` gives 0 on the branch and 1 on main. This is the common case. A typed order with no `where` is kept as `"HIRE 2"` / `"FIRE 2"` (seen with `preview`), and so is a text order. The score sheet in `tools/agent_eval.py` (`score_cast`) undercounts against a target of 0. No test covers it. Direction: take the words after the verb, so that "no building" is the empty key: `(order_kind(a).split(" ", 1) + [""])[1]`.

**N2 (AMBER, run): the hiring gate's new per-building row has no test.** `agent_actions.py:879-881`. The fix is live (F2 above), but with the old reading put back (each row replaced by the first row of its stage) 127 tests across six files pass. `test_a_name_picks_the_building_among_two_of_one_stage` adds iron and sets the herrería to 0 hands, then asserts only `hands_used`. Direction: preview `HIRE 4 herrería` with no iron ingots while the sastrería has cloth, and assert it is refused for its input.

**N3 (AMBER, run): a text FIRE whose building word is a plural or misspelt cuts another building.** At Compañía de Algodón, turn 4: `apply(..., "FIRE 2 telares")` and `"FIRE 2 sastreira"` both give "despide brazos en el algodonal: 7 → 5". This is the harm F4 fixed for typed orders. A model can easily write `trapiches` or `telares`. The caller asked whether the leniency is wrong. For HIRE it does little harm: the hands go where there is most room and the answer names the place. For FIRE it is wrong, and text and typed now disagree on the same words. One small related point: typed `"where": "el telar"` is refused, while the answers now say "en el telar". Direction: for text HIRE/FIRE with words left after the number that name no building, refuse as typed does (FIRE at least), or fold a final -s/-es. Folding a leading article in `_fold` would cover "el telar".

**N4 (AMBER, read): the text-format prompt still says "as your table names it (HIRE 6 telar)".** `c1600/brain/cerebro_cartagena.py:1001` is printed in the text branch, which has no buildings table (`_orders_help` is added only when `fmt == "json"`, `:961`). The text context names buildings by role (`BUILDING_ROLE`, `:506`), not by name. Direction: print that line only with the table, or list the house's own names in the text context.

**N5 (low, run, latent): `hands_used` by place among a stage holds only while nothing removes a building.** Nothing removes one in play today (`Casa.remove_building` has no caller outside `tests/test_contracts.py`). Reproduce: from the herrería case, `a.remove_building(a.workshops[0])`. Then `hands_used(herrería)` goes from (4.0, 4.0, 3) to (0.0, 16.0, 3): it reads the removed sastrería's rows, which would refuse a HIRE. Direction: match the log row by `chain` as well (the snapshot carries it), or write the assumption next to `remove_building`.

## Acknowledged
K4 (the cast and the order table shared per process): my probes cleared them by hand.

## Checked and sound
- Names: `alambique` (m), `chacinería` (f) and `ceca` (f) carry the right gender, as the gender tests confirm. The ontology lists all three. Old names are left only in house names (Destilería La Aurora, Destilería Pedraza), the player catalogue label, the art ids and a docstring. Those are outside the briefing and outside this branch's scope.
- `telar` is both an own name and a `_BUILDING_WORDS` entry, mapping to `mill` either way.
- REPAIR/REBUILD with an accentless name parse right (`REPAIR sastreria`, `REPAIR obraje de anil`).
- No new constants, no randomness, no money paths, no growth in `engine.run_turn`. The briefing changes by a few characters of grammar.

## Not checked
The full suite (the caller's). A live or long cast run. Period sources for the new names (CANNOT TELL). `ceca` is a mint, and its own comment says "no mint in Cartagena".

## Asks
1. Text HIRE/FIRE with a word that names no building: refuse it as typed does, refuse only FIRE, or keep it lenient?

## Next
Next: Danilo - `ceca` (a mint) for the gold-coin works against the comment "no mint in Cartagena"; `tasajería` against the good "cecina".

## State I left
Scratch `_crew_scratch/tomas/` (probes, plugins, main's `c1600` exported with `git archive`, one save file) deleted. Test runs append to the worktree's `logs/` (git-ignored). This note is the only file I leave.

## About my brief
Nothing wrong. Putting a defect back into a test that starts subprocesses needs a `sitecustomize` on `PYTHONPATH`, because a `-p` plugin does not reach the subprocesses. The brief could say so.
