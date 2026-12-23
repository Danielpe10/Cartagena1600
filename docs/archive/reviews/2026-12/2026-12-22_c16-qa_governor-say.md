# c16-qa — a model Governor's own say on licences (branch `governor-say`) — 2026-12-22
**Status:** RED — when a model Governor leaves requests unanswered, the rule decides them, and it turns down every request a rule-driven house files. The favour the house gave to reach 60 has faded to about 56 by the turn the rule reads it. Rule-driven houses then stop founding in a model-Governor run, and nothing reports it.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 20 min (16:43 to 17:03).
**Looked at:** commit 6af8edf on `governor-say` (one commit on origin/main 12a1371); working tree clean.

## Bottom line
The gate passes. Money balances through a grant, through a failed grant and through the rule's grant. A save and load in the middle replays the same log, and so do three `PYTHONHASHSEED` values. The briefings stay inside their budgets. Fix findings 1 and 2 before the pull request. They are one problem seen from two sides: under a model Governor, the rule's answer and the rule houses' gifts do not fit together. Today every request a rule house files is refused when the Governor does not answer, and the house keeps giving gifts while it waits. Findings 3 to 8 are tests and documents.

## What I ran
All runs used the interpreter the caller named, with `PYTHONUTF8=1`, and scratch files in `_crew_scratch/tomas/`.
- `tools/build_ontology.py --check`: up to date. `tools/golden.py`: "golden run unchanged". ruff is not installed here (see Not checked).
- `tools/test_fast.py --all` (Docker, 6 processes): 1364 passed, 4 skipped, 1 failed in 123 s. The failure is `test_run_log::test_the_git_state_names_new_files_and_is_one_hash`, the known Docker-only failure (no `.git`).
- The whole suite in one process with the test files in reverse order (a pytest plugin in scratch): 1263 passed, 42 skipped, 8 failed in 800 s. Seven are the known local failures (flask missing, and `test_bake_off` with basetemp inside the repository). The eighth is finding 8, which also fails on main.
- The three new test files in Docker, where flask is installed: 52 passed, none skipped (the build-route test ran).
- 16 defects put back in memory through a pytest plugin (`TOMAS_DEFECT`), run against `tests/core/test_governor_say.py` and `tests/agents/test_governor_say_wake.py`. Results are in finding 3.
- Probes. "Rule" means the rule Governor holds the office. "Silent model" means `governor_is_agent=True` and nobody answers:
  - `cartagena_1600` seed 1700, 60 turns, rule and silent model; `default` seed 42, the same.
  - A stand-in Governor who GRANTs every request on each 4th turn, 40 turns, on `cartagena_1600` seed 1700 and on `default` seed 42 with one grant starved of cash. Each run is repeated with `worldstate.save` and `load` at turn 10, with a request open.
  - A save written by main's code (`git archive 12a1371`) and loaded on the branch.
  - The player: a direct build with favour 500, gold spent before the grant, the rule's answer at favour 0 and at 500, the player gone, the switch turned off with a request open.
  - The Governor's briefing with 44 requests and 8 houses with a cause.
  - The briefing bound with a per-name size recorder.
  - An offline cast run, `["Casa Aguirre", "El Gobernador"]` with `agent_eval.scripted` as provider, 40 turns, on the branch and on main.

## Findings

**1. RED (run). When the Governor does not answer, the rule turns down every request a rule-driven house files.** `c1600/orders/agent_actions.py:3231` reads the favour at `decide_by`. That is 4 turns after filing, and the step runs at `c1600/sim/engine.py:2169`, before `_obras.rule_turn` (2170), where the rule houses give their gifts. The rule house gives just enough to reach the favour, plus `RULE_FOUND_GIFT_MARGIN` (1 peso, `config.py:722`), so it stands at 61. With `FAVOUR_HALF_LIFE` at 8 turns, one turn of fading takes it under 60 by the time the rule reads it.
- Favour when the rule decided, every time: 55.5 to 56.4 (`cartagena_1600` seeds 1700 and 42).
- Silent model Governor, `cartagena_1600` seed 1700, 60 turns: 15 refused, 1 open, **0 foundings**. Under the rule Governor: 3.
- `default` seed 42: 13 refused, **0 foundings**, against 5.
- In the scripted cast run the Governor never answers a request, and 10 are refused in 40 turns.

The ruling (E83) is that the rule decides what he leaves "at favour 60". The rule Governor licenses these same houses at once, so here the fallback does the opposite. Rule-house founding (E82) stops in any model-Governor run whose Governor does not grant each request himself.
- Reproduce: in a clean room (`aa.PERSISTENT_HOUSES = set()`, `aa.DECISIONS_FILE = os.devnull`), build `e = SimEngine(seed=1700, scenario="cartagena_1600")` and set `e.governor_is_agent = True`. Wrap `aa._decide_request` to print `sim.politics.favour(r["house"], turn)`, then run 60 turns. Count `e.politics._requests()` by status, and the entries of `e.politics.grants` whose `what` starts "negocio". For the comparison, run again with `governor_is_agent = False`.
- Direction: decide on the favour the house had when it filed, or make the rule houses give against the fading up to `decide_by`. Then measure foundings with a silent model Governor against the rule Governor, and put the figures in the journal's scorecard.

**2. AMBER (run). Under a model Governor, the rule houses give gifts every turn while a request waits, and their FOUND is refused at the rate gate every turn.** `agent_actions.py:4403`: the filter in `rule_house_founds` skips a house with a new work under way, but not one with an open request. The same richest house is chosen each turn. It gives (line 4416), then `FOUND` fails with "ya pide una licencia al Gobernador". It also takes the dearest good from every other house.
- `cartagena_1600` seed 1700, 60 turns: 39 gifts worth 553 pesos (3 gifts, 183 pesos under the rule), and 23 refused FOUNDs. Minas del Chocó gave on 20 turns.
- `default` seed 42: 40 gifts, 31 refused FOUNDs.

The money stays in the city (unexplained 0.0), but the run changes. Each refusal followed by a new filing also wakes the Governor again (finding 7).
- Reproduce: the same run, with `aa.apply` wrapped to record every "GIFT" and "FOUND" text, its result and its message.
- Direction: skip a house with `pol.open_request(a.name)` in the filter, and do not give a gift when FOUND would only file a request.

**3. AMBER (run). Six of the 16 defects I put back pass every new test:**
- (a) the favour line shown again under a model Governor (`_found_open`, line 4359);
- (b) `GOV_BRIEF_CAUSES` uncapped: only `test_the_switch_and_its_numbers` fails, on the config value; the briefing test has one cause;
- (c) the grant skipping `FOUND_MAX_OPEN` (only means is tried at grant);
- (d) the new refusal in `add_player_building` removed (`engine.py:887`): the test's `pytest.raises(ValueError)` is met by the favour gate, because the player has favour 0. With favour 500 the real code refuses (I ran it), and a defect would build;
- (e) the bankrupt check in `_decide_request` (3188) removed;
- (f) `DENY <house> request` answering the first open request, whoever is named (the test has one request).

The legality gate of `_answer_request` (the switch off) has no test (read).

The other ten were caught: the schema enum, means at grant, the act used, `decide_by`, the favour rule, the player's rate gate, the player's favour at grant, the wake lines, keeping the answers, the fee.
- Reproduce: a plugin module, loaded with `-p`, that patches at import. (a) wraps `aa._model_licences` to return False when called from `_found_open`. (b) sets `config.GOV_BRIEF_CAUSES = 10**6`. (c) wraps `aa._found` to raise `config.FOUND_MAX_OPEN` while `granted=True`. (d) wraps `SimEngine.player_licence_asks` to return False when called from `add_player_building`. (e) wraps `aa._find_agent` to clear `bankrupt` for `_decide_request`. (f) wraps `aa._answer_request` to put the first open request's house into the act. Then run the two test files.
- Direction: one assertion each: favour 0 with cash shows FOUND lines and no favour line; more than 3 causes; the player's direct build with favour at or above 60; two requests and a DENY naming the second; DENY or GRANT `request` with the switch off.

**4. AMBER (read). Two numbers outside config.** `c1600/systems/politics.py:315` keeps the last 30 answered requests (`[:-30]`). `c1600/sim/engine.py:1015` gives the page the last 3 answers (`[-3:]`). The house invariant is that constants live in `config.py` (or in `politics.DEFAULTS`).
- Direction: name both in config.

**5. AMBER (run). The journal says "A house's briefing does not grow" (`docs/core/ECONOMY_JOURNAL.md:1786`). It does grow for a house with cash and no favour.** Under the rule it shows one favour line; under a model Governor it shows two FOUND lines. On `cartagena_1600` seed 1700, turn 3, the help grew from 2709 to 2888 characters (about 45 tokens). The worst case still holds, because the bound already carries two FOUND lines: 9863 tokens against the budget of 10000 (the no-FOUND variant measures 8955; the Governor 5510).
- Direction: write "the worst case does not grow", with the measure.

**6. AMBER (read). `docs/project/DECISIONS.md:53` (E38).** The row this change edits now says all three pieces were built, but it still opens with "Ruled, not yet built."
- Direction: change the opening words.

**7. AMBER (run). Requests wake the model Governor, and the journal does not say what that costs.** In the scripted cast run (`cartagena_1600` seed 1700, 40 turns, cast Casa Aguirre and the Governor), the Governor made 19 calls on the branch against 15 on main. "a house asks you for a new business's licence" woke him 11 times. Finding 1 makes this worse: every refusal leads to a new filing, and so to a new wake. The ruling's words ("by about his next turn") read as the docket waiting for his own turn.
- Reproduce: `Cerebro(provider="spy", background=False, cast=cast, governor_every=0)` with `PROVIDER_CALLS["spy"] = agent_eval.scripted` and `aa.wire(brain, e, GOOD_ES)`. Run `brain.submit(e.run_turn())` 40 times, then count `brain.thoughts_since(0)` by name. Repeat on main (`git archive 12a1371`).
- Direction: make the request riding news (`RIDING_NEWS`), or state and measure the extra calls.

**8. AMBER (run). Outside this change, on main too: `tests/view/test_seat_cards.py::test_an_order_sent_is_told_in_the_cards_words` depends on the order the tests run in.** It fails when run alone, and in the reverse-order suite, on the branch and on main 12a1371: it gets 'Precio del raw cotton' where 'Precio del algodón crudo' is expected. It passes in the usual order only because an earlier file loads the Spanish names of the goods.
- Reproduce: `pytest tests/view/test_seat_cards.py`.
- Direction: the test, or `seat_cards`, should load the names it reads.

Small, read: `SimEngine.player_request_licence` (`engine.py:981`) does not refuse a second open request itself. Two engine-level calls opened two requests, and two GRANTs built two buildings. Only the route's gate stops this, although `add_player_building` was given its own guard.

## Acknowledged
- K10: `c1600/server/play_server.py` grows by 3 lines, with the reason in a comment. `engine.run_turn` does not grow: the call is in `_open_the_turn`.
- K4: `_model_licences` reads `PERSISTENT_HOUSES`, a module value shared by every world in the process.

## Checked and sound
- **Money:** `flows.unexplained` was 0.0 on every turn of every probe. That includes a grant by the Governor (the fee moves from the house to the Caja, and the money stock does not move), a starved grant ("failed", nothing moves), the rule's grant inside a turn on both scenarios, and the player's grant, failed grant and rule grant.
- **Requests:** a request cannot be filed twice through FOUND, nor granted twice (the second GRANT meets the standing gate). It is not left open forever: a bankrupt house or a missing player is answered within 4 turns, and so is every open request once the switch is turned off (refused by the rule).
- **Saves and determinism:** a save and load mid-run with a request open replays an identical log (`default` 42). A main-code save loads on the branch and files requests afterwards. `PYTHONHASHSEED` 0, 1 and 12345 give the same log hash.
- **The Governor's briefing:** past both caps (44 requests, 8 houses with a cause), help grows by about 310 tokens and the schema by 69 (to 1230). It lists 3 requests and "41 more", and 3 causes.
- **Forms and gates:** a `DENY` with a null licence still answers a petition (the enum allows null). The rule Governor changes nothing (golden unchanged, no requests in rule runs). The build route answers `pending` and then `rate` (Docker).

## Not checked
- ruff: not installed for the interpreter named. GitHub's check has not run, because there is no pull request yet.
- A live model Governor (it costs money). Whether he grants requests is CANNOT TELL, and so is whether a background brain's lag lets the rule decide before his answer lands.
- `static/game.js`: read only, not run.

## Asks
- When nobody answers a request, should the rule read the favour the house had when it filed, or the favour on the day it decides (which needs the rule houses to give against the fading)?
- Should a licence request wake the model Governor, or wait for his own turn?

## Next
- Next: Bruno - rule-house foundings with a silent model Governor against the rule Governor (finding 1), once it is fixed.

## State I left
`_crew_scratch/tomas/` is deleted, with the archived main trees and the saves in it. `logs/pt_tomas`, `pt_tomas2`, `pt_tomas3` and `pt_tomas4` (my basetemps) are deleted. The test runs may have appended to `logs/` as usual. Nothing was committed and no file outside this note was changed.

## About my brief
The brief asks for "the suite in reverse order". On this machine that takes 13 minutes in one process, and `tools/test_fast.py` cannot load a scratch plugin, because it packs only the files git knows. The caller's list of known local failures did not include `test_seat_cards` (finding 8).
