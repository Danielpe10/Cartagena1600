# c16-tracer — which player routes change the city without passing the gates (ruling A4) — 2026-12-07
**Status:** AMBER — A4 is built for the routes that set a number or buy something, but eight routes still go straight to the objects, and the options cache cannot see four of them.
**Looked at:** commit 5942d41 on `skill-floors-config`; working tree not clean (`c1600/buildings/base.py`, `c1600/sim/config.py` modified, `scriptoutputs/` untracked; none of them on these paths). All of it read, nothing run (Flask not needed for a read; no server started).

## Bottom line
`player_gates` (`c1600/orders/player_gates.py`) now covers price, workers, buy order, sell floor, contract (add), building purchase, dispatch and route (add), and `/directives` is refused at the `standing` gate. What is left open are the undo routes and the ship purchase: cancel contract, cancel route, cancel buy order, cancel sell floor, reset workers, buy ship. Of these, `_fingerprint` (`agent_actions.py:2082`) sees cancel contract, reset workers and buy ship; it does not see cancel buy order, cancel/add sell floor, add/cancel route, or the buy-order post (it reads gold, stock, hands, price targets, input orders, contracts, treasury only).

## Table (all in `c1600/server/play_server.py`; the player is not in `sim.agents`, so the fingerprint adds it and its contracts; player-owned buildings are real agents in `sim.agents`, so their hands and targets are read)

| Route | Changes | Gate | Seen by fingerprint |
|---|---|---|---|
| POST `/end_run` :5158 | writes files, a checkpoint; no city state | n/a (not an order) | n/a |
| POST `/turn` :5220, POST `/api/spectate/step` (spectate.py:938) | runs a turn | n/a (the turn itself); `agent_actions.expire` runs only in spectate step | yes (turn, log length are in the key) |
| POST `/directives` :5246 | nothing: `player_gates.directives` always refuses (`standing`, :218) | yes, refuses everything, recorded | n/a (no change) |
| POST `/api/player/buy_order` :5343 | player's standing buy + live order in `market.buy_orders`, `_standing_buys` | yes: shape, legality, bounds, means (`player_gates.buy_order` :130) | NO (no gold or stock moves until the turn runs; market orders and `_standing_buys` are not read) |
| DELETE `/api/player/buy_order` :5357 | removes that order from `_standing_buys` and `market.buy_orders` | NO | NO |
| POST `/api/player/sell_floor` :5368 | `_standing_sells` | yes (`sell_floor` :146) | NO |
| DELETE `/api/player/sell_floor` :5382 | removes a standing sell | NO | NO |
| PATCH `/building/<i>/workers` :5443 | `player_worker_target` on every building of that house | yes: shape, standing, bounds (`workers` :110) | yes |
| POST `/building/<i>/workers/reset` :5460 | sets `player_worker_target = None` | NO (not even the idx range is shared with the gate; it has its own 404) | yes |
| PATCH `/building/<i>/price` :5474 | `player_price_targets[good]` | yes: shape, legality, standing, bounds (`price` :93) | yes |
| POST `/api/player/building` :5494 | player gold down, a new house joins `sim.agents` (work paid to it) | yes: shape, legality, means (`building` :190) | yes (gold, new house) |
| POST `/api/player/ship` :5512 | `player.gold -= SHIP_DEED_PRICE`, a ship in `player.ships` (`player.py:346`) | NO; only the method's own cash check; no decision record | gold yes, the ship itself no |
| POST `/api/player/dispatch` :5525 | stock out of inventory, ship at sea, proceeds come later in `run_turn` | partly: `good_order` (shape, legality, :164); free ship, stock on hand, capacity, destination are checked in `player.py:375` and not recorded | stock yes, ship status no |
| POST `/api/player/contract` :5591 | a contract the seller must honour (`engine.py:1743` moves goods and gold) | yes (`contract` :177); the agent id is not part of the gate and is looked up after the verdict is recorded as passed (a missing agent gives 404 with a "passed" record) | yes (contracts row) |
| DELETE `/api/player/contract/<cid>` :5616 | removes the contract | NO | yes |
| POST `/api/player/route` :5628 | a standing transfer between almacén and a building | partly: `place` (shape of source/dest) and `good_order` (:164); no check that the building exists or is the player's | NO |
| DELETE `/api/player/route/<rid>` :5666 | removes the route | NO | NO |
| GET routes (state, market, pnl, inventory, ports, fleets, log, snapshot, agents_by_good, directives) | nothing | n/a | n/a |

Spectate's other write path, `_apply_action` (spectate.py:70), calls `agent_actions.apply`, i.e. the gates.

## Findings
1. **AMBER (read).** Six player routes skip the gates: DELETE contract, DELETE route, DELETE buy_order, DELETE sell_floor, POST workers/reset, POST ship. Cancelling and resetting are undo verbs; the agents' table has `LEAVE`, `HOLD`, and similar, so an agent's equivalent passes the gates and leaves a record, the player's does not. Buy ship is the only one that spends money without a gate and without a record in `logs/decisions.jsonl`.
2. **AMBER (read).** Dispatch and route add are gated only for shape and legality; their own checks (ship free, stock, capacity, destination, building exists) are in `player.py` and are not recorded (the `good_order` docstring says so on purpose). The destination is not checked against `config.EXPORT_PORTS` at the gate; `dispatch_ship` falls back to `{}` for an unknown port and uses the default transit and mark-up (`player.py:389-392`).
3. **AMBER (read).** The fingerprint is blind to the player's standing buys and sells, routes, ships and the live `market.buy_orders`. If `options()` projects forward from a pickled clone (it does: `_snapshot`), a cancel or a new floor/route made between two calls leaves a clone that still holds the old standing order. Effect: the projection for a house that trades against the player's orders can be one change stale. I did not run an options call to show a figure; CANNOT TELL how large the effect is. The docstring at :2088 says "Not seen: the tax rate and ask prices" and does not list these.
4. **AMBER (read).** `docs/project/DECISIONS.md:177` and `crew/ACKNOWLEDGED.md` K1 still say `/directives` and "every `/api/player/*` route" bypass the gates. For `/directives` and eight of the routes this is no longer true (`play_server.py:5251`). K1's text should be narrowed.
5. **AMBER (read).** The docstring of `_fingerprint` (`agent_actions.py:2083`) says the player's routes that skip the gates are "cancelling a contract or setting a building's hands or prices". Setting hands and prices now pass the gate; the ones that still skip it are listed above.

## Routes that break A4 today (put through the gates first, suggested order)
1. POST `/api/player/ship` (money leaves with no gate, no record).
2. POST `/api/player/dispatch` and `/api/player/route` (move stock and create standing flows; checks live outside the gate and are unrecorded).
3. DELETE `/api/player/contract/<cid>` (breaks a promise a seller made; the one named in the review).
4. DELETE `/api/player/route/<rid>`, DELETE `/buy_order`, DELETE `/sell_floor`, POST `/workers/reset` (undo verbs; low harm, but no record).
And add to `_fingerprint`: the player's `_standing_buys`, `_standing_sells`, `routes`, `ships`.

## What a change would take (not done)
Files: `c1600/orders/player_gates.py` (new verdicts `cancel_*`, `reset_workers`, `ship`), `c1600/server/play_server.py` routes above, `c1600/orders/agent_actions.py` `_fingerprint`. Tests: `tests/test_player_gates.py` (26 mentions today), `tests/test_options_and_wake.py` (fingerprint). Invariant touched: A4 (one path for everyone) and the options cache key (a stale clone otherwise); golden run is unaffected (it never calls the routes).

## Acknowledged
K1 (`crew/ACKNOWLEDGED.md`): no sign-in, local only; still within limit and date (2027-01-15). The part of its text that says `/directives` is open is stale (finding 4).

## Checked and sound
`/directives` POST refuses with a recorded `standing` verdict before reading the body. Workers, price, buy order, sell floor, building, contract each call their gate before touching the object and apply the value the gate returns. The player's gold, stock, contracts, hands, price targets and input orders are in the fingerprint.

## Not checked
No server and no run: Flask not used; the fingerprint blind spots (finding 3) are read from the code, not shown on a seed. Whether `options()` reads `market.buy_orders` of the player in a way that changes any figure was not traced.

## Asks
Daniel: should cancel and reset verbs be gated at all (they only lift what the player set), or only recorded? Options: record only (no refusal possible) or a `standing` gate that refuses when nothing exists to cancel.

## Next
Next: Tomas - ship purchase has no gate and no decision record, and the dispatch destination is not checked at the gate.
Next: Bruno - `_fingerprint` docstring and K1 / DECISIONS.md:177 say the routes are open that are now gated; narrow the text.

## State I left
No scratch folder created. Nothing written to `logs/`. Files of others seen and left: the modified `c1600/buildings/base.py`, `c1600/sim/config.py`, untracked `scriptoutputs/`.

## About my brief
Nothing missing; the brief names the right files.
