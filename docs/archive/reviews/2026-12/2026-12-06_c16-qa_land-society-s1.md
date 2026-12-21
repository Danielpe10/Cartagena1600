# c16-qa — is `land-society-s1` fit to merge into `main` — 2026-12-06
**Status:** AMBER — the gate is green, money and determinism hold, and nothing from main was lost, but a found-out proof can be bought back clean two turns later, three S1 paths have no test, and §10 of the society doc describes the branch before the merge.
**Looked at:** commit 2397ec9 on `land-society-s1` (merge of `society-s1` 6c73a7e with `main` 46c6f94); working tree clean apart from this note.

## Bottom line
Fit to merge after small fixes; nothing here corrupts a run. Before or soon after merging: decide whether a house whose proof was exposed or failed may order another one (today it can, and the exposure disappears), add tests for exposure by spying, the PROBANZA menu and schema, and the rule houses' fama weighting, and re-measure §10 of `docs/core/SOCIETY_FAITH_INQUISITION.md`. The happiness drop in the golden run is not an effect of S1 and not a defect. It is a reading at one turn (turn 40) of a city that took a different path. Over 9 seeds and 100 turns, mean happiness moves by -0.002.

## What I ran
Interpreter: the only one on this machine (Python 3.13). The caller named none.
- Gate: `build_ontology.py --check` ("up to date", which includes the layer rule); full suite 410 passed in 2m33s; same suite with the files in reverse order: 410 passed in 3m07s; `tests/test_calidad.py` + `tests/test_mvp_acceptance.py` alone: 21 passed; `tools/golden.py`: unchanged (exit 0), also under `PYTHONHASHSEED` 0, 1, 12345; `ruff check .`: clean.
- What the merge kept: compared S1's own diff (6c73a7e against its parent) with `git diff main..HEAD` line by line. The 424 changed lines are identical except four import lines, which were rewritten to the package. `tests/test_politics.py` is main's. `VERBS` has 43 verbs on main and 44 here (PROBANZA added). `player_gates.py`, REPAIR/REBUILD/BID, `run_record.py` and the run report are not in the diff.
- Money (free rule runs, 100 turns, `clean_room` done by hand). Scenarios `default` and `cartagena_1600`, seeds 1700 and 42, `START_1586_THIRDS` off and on: 8 runs on the branch and the same 8 on main, exported with `git archive` into scratch. Worst `flows.unexplained` was 0.0 in every run on both. Failed houses at turn 100: `cartagena_1600` 0 everywhere; `default` 3-10 on the branch and 3-9 on main.
- Happiness trace: golden rule run (`cartagena_1600`, seed 1700, 40 turns) with each S1 piece switched off in memory. Then mean happiness on `cartagena_1600` over 100 turns, seeds 1-7, 42 and 1700, for main, the branch, and the branch without rule probanzas (27 runs).
- Edge cases: parse and JSON forms, inf/NaN/negative amounts, the Governor, an unknown house, preview, the menu, the schema. Save in the middle of a probanza: the turn logs match a run that never stopped. A main save loaded here with `force=True`.
- Tests of the tests: put defects back with pytest plugins (`-p`). Note: `tests/test_sim.py:266` reloads `agent_actions`, which undoes a plugin's patch of that module for every later test file. So for patches of `agent_actions` I reran with only the files that come before or do not load it.
- Briefing: the worst-case budget test (`test_the_briefing_with_every_list_full...`) with the budget set to 0 so it prints its figure. Main 8,424 tokens; branch 8,427; branch with every house doubted, New Christian, in secret, with a proof under way and kin to every house: 8,439. Budget 9,000.

## Findings
1. **A proof that was found out, or that failed, can be bought again, and the exposure is erased** (run). `c1600/orders/agent_actions.py:2154-2156` refuses only a proof that is still pending. `c1600/systems/people.py:131` (`start_probanza`) overwrites the house's probanza record. Reproduce (`cartagena_1600`, seed 1700, 2 turns): make `Compañía de Algodón` New Christian with fama `se murmura` and 2,000 gold; `apply(e, B, "PROBANZA 150")`; run 3 turns → `limpio`, proved; `e.people.expose(B, ...)` → `nuevo`; `apply(e, B, "PROBANZA 150")` passes; 3 turns later → `limpio`, record `{"status": "proved", "forged": True}`, and the record no longer shows the exposure. For 210 pesos, the consequence S1 claims for an exposure ("the city believes the worst") lasts two turns. The menu even offers the verb, because fama `nuevo` qualifies. Direction: a standing rule for exposed and failed houses (see Asks), and keep past proofs instead of overwriting them.
2. **Three S1 paths pass their tests with the feature removed** (run). (a) Exposure by spying (`agent_actions.py:1183-1186`): `config.PROBANZA_EXPOSE_ON_SPY = 0` leaves all 410 tests passing; `test_a_bought_proof_can_be_found_out` calls `people.expose` directly. (b) The menu and schema entry (`agent_actions.py:2639-2645`): with PROBANZA filtered out of `_house_open`, `test_calidad` and the files before `test_sim` all pass. (c) The rule houses' fama weighting in dowries and answers (`agent_actions.py:1996-2000`, `2218-2219`) and `rule_house_probanzas` (`2173`): only the golden figures notice. `test_rule_houses_weigh_...` asserts only the config dict for dowries. Also, the legality gate (no people book) has no test, and `test_the_gates_on_a_probanza` checks that `preview` returns a non-empty list, not that its gate is "passed". House invariant: a new verb has a test for each gate. Direction: one direct test each for a spy that exposes, PROBANZA in `orders_open`/`decision_schema` for a doubted house and not for a clean one, and a doubted bride's dowry.
3. **The text form drops the sign and reads any number as the bribe** (run). `agent_actions.py:292`: `parse_action("PROBANZA -150")` gives `{"amount": 150.0}`, and `"PROBANZA con 2 testigos"` gives 2 pesos. The JSON form quietly turns -50 into 0 instead of refusing it at shape. `{"amount": inf}` passes shape and is refused at means with the message "no tiene inf pesos". Breaks the shape gate as the player gates define it (a finite number, refused otherwise). Direction: anchor the regex and refuse a negative or non-finite amount at shape.
4. **§10 of `docs/core/SOCIETY_FAITH_INQUISITION.md` describes the branch before the merge** (read and run). (a) It says `tests/test_politics.py` was loosened; the merge kept main's stricter test, unchanged. (b) "The briefing budget did not move (5,820)": the budget is 9,000 (`cerebro_cartagena.py:1120`). (c) "no house failed", "3-5 New Christian houses, 1-2 in secret, 4-5 proofs" (80 turns, seeds 1700/7/42): today `cartagena_1600` gives 5-6, 1-3 and 2-6 with no failures; `default` gives 6-10, 1-6 and 6-7, with 1-3 houses failed (main also fails houses on `default`). A false statement in a document. Direction: re-measure and date §10 at landing.
5. **The kin list in the "blood and name" lines has no cap** (read and run). `people.py:361` lists every kin house with its nación and fama; the kin line just above it is capped by `BRIEFING_MAX_NAMES`. Ruling A18 (the bound is a bound because every list is capped) is bent. Measured: the whole household block is 708 tokens on turn 1 with every house as kin. The worst-case test moves only 8,427 → 8,439, because repeated lines are folded. In real runs a house reaches at most 3-4 kin in 100 turns. Direction: cap the list with `BRIEFING_MAX_NAMES`.
6. **A forced load of an older save fails when a new house is founded** (run). An old save has a `PeopleBook` without `lrng`. Loaded with `force=True`, it runs, but the first new household (`add_player_building`, or a subsidised finisher) raises `AttributeError: 'PeopleBook' object has no attribute 'lrng'` at `people.py:96`, in the next turn. Reproduce: save at turn 3 with main's code, `SimEngine.load(path, force=True)` here, `add_player("Don Diego","hacendado")`, `add_player_building("grain","farm",500)`, `run_turn()`. Old houses get no nación or fama; the briefing and the gates read the defaults, so nothing else fails. Saves are tied to their code (K3) and only a forced load reaches this. Direction: a fallback for `lrng` when it is missing.
7. **A number outside config** (read). `agent_actions.py:2184`: `float(a.gold) >= 3 * config.PROBANZA_COST`. The 3 is a rule house's threshold. House invariant: constants live in config. Direction: a named constant.

## The happiness drop (asked)
Not an intended effect of S1 and not a defect. Golden rule run, seed 1700, happiness at turn 40: main 0.768; branch 0.733. Same branch with rule probanzas off: 0.778. With the fama dowry weights off: 0.725. With the Cabildo penalty off: 0.733. With the old surname kin test back: 0.733. With every fama `limpio` from the start: 0.768, identical to main. With dowry weights, Cabildo penalty and rule probanzas all off: 0.768, identical. So the lineage draw does not disturb the city (its own dice, as claimed). The move comes from rule probanzas paying 60 pesos to the middle households, and from the fama dowry weights, which change which matches are made. After that the city takes another path. The labour pool at turn 40 flips between about 2,200 and 4,600 from seed to seed on main and on the branch alike (4,657 → 2,294 at seed 1700). Mean happiness over 100 turns across 9 seeds: main 0.6949, branch 0.6925, branch without rule probanzas 0.6928. The per-seed gap ranges from -0.017 to +0.022 (branch lower on 7 of 9 seeds).

## Acknowledged
- K3, K11: a save is a pickle tied to its code; finding 6 is reached only by a forced load.
- K4: the cast and the order table live in modules; the probes cleared them by hand.
- K5: the golden run does not reach the player's paths; it does reach rule probanzas.
- K10: `engine.run_turn` grows by two lines (the probanza read and the yearly rule call), both orchestration.

## Checked and sound
- Calidad fields on every household (nación, fama, lineage, secret); nación from the house name; the private truth reaches only the house's own briefing (`household_lines`), and a clean house gets no lines.
- Probanza: pays `PROBANZA_COST` to the middle households and the bribe to the poor ones through `ledger.household`; read after `PROBANZA_TURNS`; the truth decides unless the bribe reaches `PROBANZA_BRIBE_MIN`; refused when one is pending or the house cannot pay; the dry run leaves nothing; the Governor and unknown houses are refused at standing.
- Rule probanzas run once a year, only for a clean-blooded house the city doubts, only once per house, and never with a bribe.
- Spy exposure uses `_roll` (a hash of the seed and the facts), not the simulation's random stream.
- PROBANZA in `VERBS`, in the ontology's `order_verbs`, and `people.resolve_probanzas` in `turn_order`; in `orders_open` and in the schema enum for a doubted house, and not offered to a clean one (a clean house that orders it anyway pays and gets proved).
- Save in the middle of a probanza and load: the turn logs match a run that never stopped. Same seed under three hash seeds: golden unchanged. Two worlds in one process: the existing test passes.
- A4: the player is not in `sim.agents` and has no household, so the player has no route to PROBANZA; this does not widen the gap A4 rules on.
- Money: worst unexplained 0.0 per turn in all 16 runs (100 turns).

## Not checked
- A live brain choosing PROBANZA (no model calls allowed); only the menu, the schema and the order forms.
- The 1586 start with a cast; the spectator and the game UI showing fama.
- Whether `turn_log["people"]`, which carries every house's private lineage, secret and bought proof, reaches anything a viewer or a human seat can read. On main it goes to the log, the run record and each house's own briefing; the human-seat branch was not looked at.

## Asks
- May a house whose proof failed or was exposed order another one: never; only after N years; or yes, as now?
- Decision 5 (60% / 30%) is still open; S1 runs on the proposed values. The golden history line cites rulings 1-2 and 6-7, which do not cover them. Keep the proposed values as they are, or rule on them now?
- A rule house asks 4 × the dowry of a bride's house the city holds `nuevo`, which is above what the bride's house will pay (0.40 of its cash against at most 0.20). So a `nuevo` house never marries a daughter to a rule house. Intended, or should the bride's house's own fama raise what it will pay?

## Next
- Next: Sofia - `turn_log["people"]["households"][*]["private"]` (lineage, secret practice, bought proof of every house) in the run record and any route that serves the turn log, including the human seat when it lands.
- Next: Danilo - `fama` and `linaje` of a house held by a son-in-law: `people.linaje` reads the head, so the house takes his lineage while its `secreto` and fama stay with the house.

## State I left
- Scratch `_crew_scratch/tomas/` (probes, main's export, a test save) deleted.
- The test runs appended to `logs/_test_decisions.jsonl` and `logs/_test_runs/` (the suite writes there itself; `logs/` is git-ignored).
- No other agent's files were seen in this worktree.

## About my brief
- The brief says to run full-suite mutations with a plugin. Here `tests/test_sim.py:266` reloads `agent_actions`, which silently undoes any patch of that module for every later file. A plugin that patches `agent_actions` then shows a false "passed". The brief could say so.
- No interpreter was named; the machine has one.

## Re-check after the fixes (2026-12-06)
**Status:** AMBER — every finding is fixed and each new test fails when its defect is put back; what is left is two small wording slips in §10 and one quiet conversion in the JSON form. None of it blocks the merge.
**Looked at:** cde4669 on `land-society-s1` (42e9714 plus the merge of main, human-seat); working tree clean apart from this note.

**What I ran** (the machine's one interpreter, Python 3.13): `build_ontology.py --check` up to date; full suite 421 passed in 3m03s; reverse file order 421 passed in 3m01s; `tests/test_calidad.py` alone 21 passed; `tools/golden.py` unchanged. My finding 1 reproduction run again on `cartagena_1600` seed 1700 and `default` seed 42: the bought proof is found out, then a text order and a JSON order to redo it are both refused at standing, the menu no longer offers it, and the worst unexplained is 0.0. Mutations: a plugin in scratch put back the pre-fix version of each function (taken from 42e9714^ with `git show`), and I ran `test_calidad.py` alone (to avoid the `test_sim` reload).

**Earlier findings**
1. Redo after a failed or exposed proof: **fixed** (`agent_actions.py:2164`, the menu at 2659). Test fails with the old `_probanza` and also with only the old menu. Past proofs are still overwritten in principle, but nothing can reach that now. The rule stays provisional until Daniel answers.
2. Untested paths: **fixed** for spy exposure (fails with `expose` made a no-op), menu and schema (fails with PROBANZA filtered out), rule probanzas (fails with a no-op), legality. **Still open, minor:** the fama dowry weighting is still checked only through the config dict (`test_calidad.py:178`), and `test_the_gates_on_a_probanza` still asserts only that `preview` returns something.
3. Parser and shape: **fixed**. `-150`, `+150`, `10 20`, `mucho`, `1e3`, `150 ducados` give None; `150`, `150.5`, `150 PoE`, `150pesos` are read. JSON -50, inf and nan are refused at shape. The test fails with the old parser and with the old `order_from_json`.
4. §10: **fixed** in substance (test_politics, the budget of 9,000 and about 8,440, the measured figures, dated). Two slips remain, see new findings.
5. Kin cap: **fixed** (`people.py:364`, `config.BRIEFING_KIN_MAX` = 6). Test fails with the old `calidad_lines` (shows 10).
6. `lrng` on an old book: **fixed** (`people.py:96`). Test fails with the old `_calidad` (AttributeError). Read: the fallback seeds itself from `self.rng`, the book's seeded stream, so it is deterministic. It also moves that stream by one draw, which is reached only by a forced load.
7. Magic 3: **fixed** (`config.PROBANZA_RULE_CASH_TIMES`).

**New findings**
- (run) `agent_actions.py:1293`: a JSON `amount` that is not a number (`"200"`, `true`) quietly becomes 0. The proof goes ahead with no witnesses paid, so a New Christian house that meant to bribe gets a failed proof and fama `nuevo`, with no error. A negative sum is now refused, but this one is not. Direction: refuse at shape when `amount` is present and is not a number.
- (read) `docs/core/SOCIETY_FAITH_INQUISITION.md:230` says "a … missing sum is refused at shape". A missing sum is read as 0 and passes, by design (`PROBANZA` alone). `:218` still says `tests/test_calidad.py` has 13 tests; it has 21. A false statement in a document. Direction: correct both lines.

**State I left:** scratch `_crew_scratch/tomas/` deleted; the suite appended to `logs/` as usual.
