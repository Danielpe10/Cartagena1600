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
