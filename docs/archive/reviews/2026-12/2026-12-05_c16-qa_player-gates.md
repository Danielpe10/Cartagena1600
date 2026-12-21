# c16-qa — ruling A4, the player's routes pass the gates (bounds only) — 2026-12-05
**Status:** RED — two claims are false in ways that change a run without an error: the head-count cut freezes a player's mill or workshop at today's size, and NaN quantities pass the claimed shape gate on contract, route and dispatch and turn the player's gold or stock into NaN.
**Looked at:** commit 7c3e2c8 on `player-gates` (base 6177c13); working tree clean apart from git-ignored files.

## Bottom line
Do not merge yet. The gate module is clean: it changes no state, it records every decision, and the price bound, legality, means and the refused `/directives` all work. Two things need changing first. (1) `player_gates.workers` cuts the target to the building's room *today*. Before this change, a target above the room was a standing order that took effect as the room grew. In the server's own city a player who orders 40 hands on a flour mill now keeps 9 for 40 turns while the room grows to 40. (2) The gates check the good and the price but not the quantities on contract, route and dispatch. NaN gets through, is recorded as passed ("ok") and corrupts money or stock, the same as before the change.

## What I ran
Interpreter: Python 3.13, the only one on the machine (the caller named none). Flask 3.1, pytest 9.1. Every probe set `agent_actions.DECISIONS_FILE` to `os.devnull`.
- `tools/build_ontology.py --check`: up to date (0.6 s).
- Full suite `-p no:cacheprovider`: 250 passed (57 s). Reverse file order: 250 passed (52 s). New file alone: 7 passed (0.5 s).
- `tools/golden.py`: golden run unchanged (1.3 s).
- Mutation plugin (`-p`, scratch module that rewrites one line of `player_gates` in memory) over `tests/test_player_gates.py`, 9 defects. Bounds off, legality off, means off, room cut off, record off, standing off, directives allowed and negative workers allowed each fail 1 test. NaN/inf accepted by `_number`: **7 passed** (not caught).
- Route probe through Flask's test client, about 40 garbage bodies (strings, NaN, 1e309, negatives, lists, nulls, non-object JSON, unknown and out-of-era goods, missing building), on the new tree and on the parent exported with `git archive`. Scenarios `cartagena_1600` and `default`, seed 1700, player "hacendado" with a grain farm, 6 turns.
- Head-count growth: the parent and the new tree, `default`, seed 1700, five mill/workshop keys, workers ordered to 40, 40 turns.
- Corruption probes: NaN quantities on contract, route and dispatch. Building purchase with a NaN or negative budget, and an out-of-era building. A buy order of 1e308 units. State before and after calling every gate function directly. No player at all; a player with no buildings.
- `GET /` renders (200, 288,054 bytes, the same on the parent). `GET /directives` gives 200.

## Findings
1. **RED (run): the head-count cut freezes the building's size.** `player_gates.py:102-104` cuts the target to `max(_capacity_top)` at the time of the order. `buildings/mill.py:157-171` and `buildings/workshop.py:153-167` deliberately let the room grow under a player order ("a fixed head-count must not freeze the building's size") and apply `min(target, room)` each turn. A target above today's room was therefore valid and meaningful before. Repro (`default`, seed 1700): build `processor:grain` with a budget of 3000, wait until it is built, `PATCH /api/player/building/0/workers {"workers":40}`, run 40 turns, and read (room, workers) every 8 turns. Parent: (40,40) ×5. This commit: target stored 9, then (40,9) ×5. The same happened on `finisher:grain`, `processor:fish`, `finisher:spirits` and `finisher:textiles`. Breaks claim 6 (no behaviour change for valid input) and claim 2 (a valid number is "cut"). Direction: bound the target by the ceiling the room can grow to (`config.MAX_ABSOLUTE_WORKERS`), not by today's room, or report without cutting (see Asks).
2. **RED (run): quantities pass the "shape" gate as NaN and corrupt the player.** `good_order` and `contract_price` look only at the good and the price. The routes still read quantities with a bare `float()`: `play_server.py:5552` (contract `qty_per_turn`), `:5588` (route `qty_per_turn`), `:5486` (dispatch `qty`). NaN is not `<= 0`, so it passes. Repro (`cartagena_1600`, seed 1700): `POST /api/player/contract` with `qty_per_turn: NaN, max_price: 2` and a live agent id gives 200; 3 turns later the player's gold is NaN and `flows.unexplained` is NaN. `POST /api/player/route` with `qty_per_turn: NaN` gives 200, and the player's grain is NaN after 3 turns. `POST /api/player/dispatch` with `qty: NaN` on a bought ship gives 200, and the grain is NaN at once. The parent behaves the same, so this is not a regression. But the change says these routes now pass shape, and it records each of these orders as passed (`gate: "ok"`). Breaks claim 1 and the money invariant. Direction: put every quantity through `_number` with a `> 0` check inside the gate.
3. **AMBER (run): garbage strings still raise a 500 on the gated routes.** `play_server.py:5552-5553` (contract `qty_per_turn` / `max_price` = `"abc"`) and `:5588` (route `qty_per_turn` = `"abc"`) call `float()` before the gate. On every route, a JSON body that is not an object (`"grain"`, `[1,2]`) raises a 500 at `body.get` (already so on the parent). Direction: parse in the gate, not before it.
4. **AMBER (run and read): the cut is not shown to the player.** The contract route discards the gate's message (`play_server.py:5565` returns no `message`). The UI success lines print the number the player typed, not the number applied: `play_server.py:4229` (buy order), `:4274` (sell floor), `:4910` (price). Repro: a buy order of grain at `max_price` 1e9 returns "recortado … 2.50", and the panel still says "@ 1000000000 PoE". Claim 2 holds in the API only.
5. **AMBER (read and run): the decision record is not the agents'.** Agents record `gate: "passed"` on success (`agent_actions.py:511, 521, 530`). The player's record says `"ok"` or `"bounds"`, and `"bounds"` is not in `agent_actions.GATES`. A count of passed orders by gate (for example in `tools/politics_count.py`) treats them differently. Dispatch, contract and route also record a passed decision before their own checks run, so `dispatch` to ship 999 is recorded as passed and then refused with a 400. Bears on claim 3 ("same trace").
6. **AMBER (run): buying a building takes a good and money and passes no gate.** `play_server.py:5454`. A budget of −4000 takes a player from 300 to 4,150 PoE at purchase. A NaN budget makes gold NaN and `unexplained` NaN every turn. In `cartagena_1600` the player can buy `finisher:spirits` (rum, outside the era). Once it is built, its price order is refused with `legality`. `DECISIONS.md` A4 discloses "not gated beyond their own checks" and the parent behaves the same, but the route sits outside claim 1 and undercuts the legality gate.
7. **AMBER (run): test gaps.** No test touches the dispatch, contract or route gates. The NaN/inf mutation survives the file. Run alone, `tests/test_player_gates.py` writes into the owner's `logs/decisions.jsonl` (815 → 1,190 lines) because the fixture never redirects `DECISIONS_FILE`; it stays quiet in the full suite only because an earlier test file left the redirect set.
8. **AMBER (read and run): the `DECISIONS.md` A4 row says more than the code does.** It says shape, standing, legality, bounds and means are checked "on the price, head-count, buy order, sell floor, dispatch, contract and route routes". Dispatch and route get shape and legality of the good only. Contract gets the price bound but no means and no quantity check. Sell floor has no means (none is needed). The row also says the cut is reported, which is not so for the contract (finding 4). Legality is checked but has no effect in the server as shipped: `play_server.py:5653` boots `SimEngine(seed=…)`, scenario `default`, where `goods_allowed` is None. The row's other statements hold: `server.py:43` still has an open `/directives`, and nothing imports `server.py`.
9. **Minor (run):** a price order on a missing building now returns 422 (`standing`); it was 404 before, and workers still returns 404. The building panel offers price rows for every good in stock, inputs included. Those are now refused with `standing`, which is more honest, but the UI still offers them.

**Outside this change (run, same on the parent):** with a player farm, `cartagena_1600` seed 1700 shows `flows.unexplained` of −89, −5.5, −38.7, 5.0, 10.4 … 3.3 PoE in turns 1-12. With no player, or a player with no building, it is 0.0. That is over the E9 limit of 1.0. It is not acknowledged, and the golden run does not reach it (K5).

## Acknowledged
- K1: the open `/directives` in `play_server.py` is now closed by this change. `server.py`'s copy is still open (B9, delete or keep).
- K5: the golden run does not reach the player's paths, which is why finding 1 and the unexplained money above pass `golden.py`.
- K10: `play_server.py` grows by +5 lines net, and the commit says why (36 added, 31 removed).

## Checked and sound
- The gates change nothing: player dict, directives, buy book, every building's targets, log length and RNG state are identical before and after calling all seven gate functions.
- Price floor and ceiling equal the market's own clamp for all 43 goods (`agent_actions._price_bounds` against `Market._clamp_price`). The market trades at the clamped ask, so a bid cut to the ceiling still fills. Only its place in the bid queue among equal bids can change.
- The step limits are not applied (claim 7): a price of 1000 goes straight to the ceiling of 2.50, workers go straight to the room, and a buy order is not held to half the cash.
- Means: cash of 2 with a bid of 100 (cut to 2.50) gives 422 `means`; the parent accepted it. A buy order of 1e308 units is accepted and harmless (gold falls about 35 per turn, unexplained the same as without it).
- `POST /directives` gives 403 `standing` with or without a player and leaves the directives as they were. `GET` works, and the UI prints `Error: <message>` (`play_server.py:3416-3418`).
- String, NaN, inf, negative and list values on price, workers, buy order and sell floor give 422 with the gate's name. The parent gave 500s, or accepted a price of −5, NaN or 1e309, and accepted rum in 1600.
- A player with no buildings: workers gives 404 `standing`, price gives 422 `standing`. No player: the player routes give 404, and `/directives` gives 403.
- `/turn`, `/end_run`, the DELETE routes (cancel buy order, sell floor, contract, route) and the workers reset only advance the turn, write the export files or remove the player's own orders. None takes a price, a count or a good to apply, so leaving them ungated is consistent with the ruling.
- `GET /` renders the same page as on the parent, so the f-string `GAME_HTML` is untouched.

## Not checked
- Two requests at once. Flask serves on threads, and `agent_actions.last_decision` and `_DRY` are module globals. A player order during `preview()`, or between an agent's `_decide` and `apply_order`'s read of `last_decision` (`agent_actions.py:1320`), could swap records. Read only, not run.
- Save and load in the middle, and a second `PYTHONHASHSEED`: the gates keep no state, so I judged these low-yield.
- A 1586 scenario: none exists (`SCENARIO_CONFIGS`: default, frontier, ciudad, cartagena_1600). Only cartagena_1600 has an era.

## Asks
- Head-count bound: should a player's target be cut to today's room (as built), to the room's ceiling (`MAX_ABSOLUTE_WORKERS`) so it still grows, or reported but not cut?
- Should buying a building pass the legality and shape gates too, or stay outside A4 as the row now says?
- Should the player's record use the agents' `"passed"` gate word, with the cut shown only in the message as for agents?

## Next
- Next: Bruno - `flows.unexplained` in a `cartagena_1600` world with a player farm, against the same world without one (1–10 PoE a turn, from turn 1).
- Next: Sofia - `POST /api/player/building` with a negative budget mints money, and NaN quantities on contract, route and dispatch. All are local-only (K1 limit) but reachable by a hand-made request.
- Next: Danilo - `DECISIONS.md` A4 "checks … on … dispatch, contract and route" against what `player_gates.good_order` and `contract_price` check.

## State I left
- Scratch `_crew_scratch/tomas/` (probes and the parent tree exported with `git archive`) is deleted. No other agent's folder was there.
- My runs appended to the git-ignored `logs/`. `logs/decisions.jsonl` went from 815 to 11,712 lines: about 375 from running the new test file alone, about 3,400 from the mutation runs, and about 7,150 from the reverse-order suite, which were other test files writing before any redirect. `logs/_test_decisions.jsonl` and `logs/cerebro_journal.txt` grew from the full-suite runs. `__pycache__/` folders exist (git-ignored).
- No git writes. I did not use `merge-tree`.

## About my brief
- The brief says to ask if no interpreter is named. As a subagent I could not ask, so I used the only Python on the machine.
- The guide's tip to point `DECISIONS_FILE` at `os.devnull` covers my own scripts but not pytest. The suite itself writes into `logs/decisions.jsonl` depending on file order, so test runs land in the owner's log anyway.
- The session's primary folder changed several times during the review to sibling worktrees. I worked only in the `player-gates` worktree.

---

# Re-check 2026-12-05 — fix commit b09433b
**Status:** AMBER — all nine earlier findings are fixed or disclosed, and no run is corrupted. Left over: the dispatch quantity test passes when the dispatch gate is switched off, the head-count message and A4 promise growth a farm never gets, and a pre-existing route field that stops every later turn.
**Looked at:** commit b09433b on `player-gates` (parent of the first gates commit: 6177c13; first gates commit: 7c3e2c8); working tree clean apart from git-ignored files, and this section.

## Bottom line
The two RED findings are fixed. A target above today's room is kept, and the turn log of a valid session is byte-identical to the parent's. NaN, inf, text, 0 and negatives are refused on every quantity. Mergeable once Daniel accepts the AMBER items. Two need work before or soon after merge: give the dispatch test a ship (finding R1), and say in the message and in A4 that a farm's room does not grow (R2).

## What I ran
Interpreter: the only one on the machine (Python 3.13); the caller named none. Every probe set `agent_actions.DECISIONS_FILE` to `os.devnull`.
- `tools/build_ontology.py --check`: up to date (0.5 s). `tools/golden.py`: golden run unchanged (1.4 s).
- Full suite: 260 passed (54 s). Reverse file order: 260 passed (54 s). `tests/test_player_gates.py` alone: 17 passed (1.1 s), and `logs/decisions.jsonl` did not grow (11,712 lines before and after).
- Earlier reproductions on 6177c13, 7c3e2c8 and b09433b, exported with `git archive`: the head-count run (`default`, seed 1700, five mill/workshop keys, 40 hands, 40 turns); NaN and text quantities on contract, route and dispatch; building budgets of −4000 and NaN; rum in `cartagena_1600`; the contract cut; the record's gate words; five non-object bodies (`"grain"`, `[1,2]`, `3`, `null`, bad JSON) on 12 routes.
- Garbage probe (`cartagena_1600`, seed 1700, player farm and a ship): 15 values (NaN, ±inf, −1, 0, "abc", "nan", "inf", "1e309", None, a list, a dict, true, 1e308, −0.0) on 17 fields, then 3 turns, checking for status codes, gold moved, non-finite figures and crashes.
- Equivalence: the same valid session (two buildings, a ship, workers, price, buy, sell, contract, route, dispatch, 35 turns) on the parent and on HEAD, `cartagena_1600` and `default`, plus `PYTHONHASHSEED=7` on HEAD.
- Mutation plugin (scratch module loaded with `-p`) over `tests/test_player_gates.py`, 20 defects.
- `GET /` renders (200); its script passes `node --check`; the three new message lines are in the page.

## Earlier findings
1. Head-count cut freezes the building: **fixed** (run). The stored target is 40 on HEAD and on the parent, 9-16 on 7c3e2c8. On `finisher:spirits` and `finisher:textiles` 7c3e2c8 held 13 hands while the room was 20; HEAD and the parent both reach (20, 20). The rooms did not reach 40 in this run, so I could not see the full growth the first note reported, but HEAD matches the parent at every step.
2. NaN quantities: **fixed** (run). Contract, route and dispatch with NaN give 422 `shape`; no figure turns NaN.
3. 500s on text and non-object bodies: **fixed** (run) for text fields and for all five non-object bodies on every route. **Changed:** a 500 remains for an overflowing id (R4).
4. The cut not shown: **fixed** for buy, sell and price on the page and for the contract's API answer. **Changed:** the contract form still prints only "Contrato firmado con …". The contract list shows the applied price (`play_server.py:4742`), so the cut value is visible but the cut message is not (part of R5).
5. Record words: **fixed** (run). A pass is recorded as `passed`; every refusal gate is one of `agent_actions.GATES`. A decision is still recorded as passed before player.py's own checks run (dispatch to ship 999: `passed`, then 400). A4 now says so.
6. Building purchase ungated: **fixed** (run). −4000 and NaN give 422 `shape`, gold unchanged; `finisher:spirits` in `cartagena_1600` gives 422 `legality`.
7. Test gaps: **mostly fixed**. The test file no longer writes to `logs/` and catches 19 of 20 defects. **Still open** for dispatch: R1.
8. A4 says more than the code does: **mostly fixed**. Smaller gaps remain: R2, R5.
9. Price on a missing building 404: **fixed** (run). That refusal now happens before the gate and is not recorded (part of R5).

## Findings
- **R1. AMBER (run): the dispatch quantity test passes with the dispatch gate off.** `tests/test_player_gates.py:106` dispatches to `ship_id: 1`, but the fixture buys no ship. Every bad quantity therefore gets a 400 "Barco ID 1 no encontrado" from player.py, whatever the gate does. Repro: a plugin that makes `good_order` accept any number for `DISPATCH` only gives 17 passed. The same defect on `ROUTE` fails 7 tests, and on the contract quantity 7. On the parent, a NaN dispatch on a real ship made the grain NaN at once. Direction: buy a ship in the fixture, or POST `/api/player/ship` in the test, and assert `gate == "shape"`.
- **R2. AMBER (run): the head-count promise is false for farms and for targets above 40.** `player_gates.py:114` answers "el resto entra a medida que crezca" for any target above today's room, and A4 says such a target "takes effect as the room grows". `buildings/farm.py:182-185` has no growth path under a player order. Mill and workshop rooms stop at `config.MAX_ABSOLUTE_WORKERS` (40). Repro (`default`, seed 1700): buy `farm:grain` with a budget of 2000, wait 8 turns, then PATCH workers 40 and then 1000. Both get the promise; (room, workers) stays (7, 7) for 40 turns. The behaviour is the parent's, so it is not a regression; the new message and the A4 text are what is false. Direction: say "cupo hoy N" without the promise when the building cannot grow or the target exceeds the ceiling.
- **R3. AMBER (read): a magic number.** `player_gates.py:108` refuses more than `10 ** 6` hands. The house rule puts constants in `config.py`, and `config.MAX_ABSOLUTE_WORKERS` already exists. Direction: read the ceiling from config.
- **R4. AMBER (run): a 500 on an overflowing id.** `{"ship_id": 1e309}` on dispatch (`play_server.py:5503`) and `{"agent_id": 1e309}` on contract (`:5569`) raise `OverflowError` from `int(inf)`, which `except (TypeError, ValueError)` does not catch. `1e309` is a valid JSON literal. Claim 3 ("not a 500") holds for text, not here. Local only. Direction: catch `OverflowError`, or parse ids in the gate. (Also: `agent_id: 1.7` becomes agent 1, and JSON `true` is taken as 1 in every number field.)
- **R5. AMBER (read and run): the A4 row is still wider than the code in three places.** (a) "Each decision goes to the agents' decision record": the refusals the routes make before the gate are not recorded. These are price on a missing building (404, while workers on a missing building is recorded as `standing`), a missing `ship_id` or `agent_id`, and source equal to dest. The row names only player.py's checks as unrecorded. (b) "A cut is reported in the answer's message, which the game page shows": not on the contract form (earlier finding 4). (c) Buying a ship has dropped out of the row; the old text said it was not gated, and it still is not (`POST /api/player/ship` with a body of `[1,2]` or `null` buys a ship with an empty name, 200). Direction: one clause each.
- **R6. AMBER (run, pre-existing, outside the claims): a route's source or dest can stop the game.** `play_server.py:5596-5597` takes `source` and `dest` unchecked. The gate checks only good and quantity, and records the route as `passed`. With `"source": [1]` (or a dict) the POST gives 200, and every later `run_turn` raises `TypeError: unhashable type` at `engine.py:1730` (via `:1740`) until the route is deleted. NaN in source, dest or the dispatch `destination` is stored and shown as `nan`, with no money effect. The parent behaves the same. Direction: source and dest must be "almacen" or one of the player's building labels, checked at shape.
- **Minor (run):** a cut of a huge number prints every digit ("recortado de 1000000000000000010979…", about 300 characters) in the message the page now shows (`player_gates.py:64`).

## Checked and sound
- Valid input changes nothing: the turn log of a scripted valid session is byte-identical between the parent and HEAD in `cartagena_1600` and `default` (SHA-256 prefixes c9efbfe9…, 0a38305e…). It is the same with `PYTHONHASHSEED=7`. The only status that differs is a buy of `fish`, refused on both (400 on the parent, 422 on HEAD).
- 19 of 20 mutations fail at least one test: NaN/inf accepted, quantity ≤ 0 accepted, loose parsing, workers cut to room, record word `ok`, building gate open, building legality off, negative budget, bounds off, legality off, means off, raw `get_json`, contract message dropped, price 404 turned to 422, directives allowed, standing off, route quantity only, contract quantity only. The one that survives is R1.
- No route gives a 500 on any of the 15 garbage values in any quantity, price, budget or workers field, and no gold rises on any refused call.
- The gate module still keeps no state; `play_server.py` grows by 11 lines net over the branch, with the reason given (K10).

## Not checked
- Two requests at once (as before: read only).
- Save and load in the middle: the gates keep no state.
- The unexplained money with a player farm, handed to Bruno earlier; left as asked. Seen in passing: a valid price order at the ceiling on the player's farm gives 16-27 PoE a turn of `flows.unexplained` in `cartagena_1600`, the same on the parent.

## Asks
- R2: should a farm's room grow under a player's head-count order as a mill's does, or should the message just say it will not?
- R6: should a route accept only the almacén and the player's own building labels?

## Next
- Next: Sofia - `POST /api/player/route` with a list as `source` stops every later turn (local only, K1 limit).
- Next: Danilo - A4 "a target above today's room … takes effect as the room grows" against `buildings/farm.py:182-185` and `config.MAX_ABSOLUTE_WORKERS`.

## State I left
- Scratch `_crew_scratch/tomas/` (probes, the mutation plugin, and the trees of 6177c13 and 7c3e2c8 exported with `git archive`) is deleted; `_crew_scratch/` itself is left, and no other agent's folder was there.
- `logs/decisions.jsonl` went from 11,712 to 18,869 lines. All of the growth came from the reverse-order suite, where other test files write before any redirect; the new test file alone and the mutation runs wrote nothing there. `logs/_test_decisions.jsonl` (20,988 → 31,482) and `logs/cerebro_journal.txt` grew from the suite runs.
- No git writes; no `merge-tree`. This section is uncommitted in the working copy, as asked.

## About my brief
- The session's primary folder changed twice during the re-check to other worktrees. I worked only in the `player-gates` worktree.
