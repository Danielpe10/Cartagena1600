# c16-qa — branch `agent-run-fixes` (server brain wired for typed orders; HIRE/FIRE `where`; no hands into a ruin) — 2026-12-07
**Status:** RED — the fast suite fails on this commit and passes on `main`: `tests/test_seat.py::test_a_continued_game_is_the_game_played_straight_through`. `spectate.brain()` now wires *whatever* brain is installed, so the seat game's "plaza" brain, which `tools/seat_play.py` sets to give no orders, gives orders to rule houses from its own thread, and a seat game is no longer the same game for its seed.
**Looked at:** commit 1d89dc8 on `origin/agent-run-fixes` (one commit over `main` d971733), exported with `git archive`; main working tree not touched.

## Bottom line
Do not open the pull request as it stands. The three claims hold in every case I tried (the typed path runs end to end through the server with a scripted model; the redirect and the ruin gate behave as stated; golden unchanged), but `_wire` reaches a brain it should not: it must leave a host's own brain alone (the seat's plaza), or the seat must opt out. Before or with that fix: stop offering HIRE into a ruin in the order table and schema (it now buys a refusal and a paid repair call), make `CEREBRO_ACTIONS=0` keep the server on the text briefing, and add a test for the step lock and for the re-wire.

## What I ran
Interpreter: the one the caller named (Python 3.9, `PYTHONUTF8=1`), in an exported tree of 1d89dc8 and one of d971733, no `.env` in either, no key, no network.
- `tools/build_ontology.py --check`: up to date (6 s). `tools/golden.py`: unchanged (6 s).
- `tests/test_live_run_1207.py`: 4 passed (1.5 s).
- Fast suite (`-m "not slow"`), branch: **1 failed, 438 passed, 1 skipped**, 734 s. Failure: `test_seat.py::test_a_continued_game_is_the_game_played_straight_through` (`assert 6 == 7`, orders at the stop vs at the continue). Run again alone: fails again (37 s). Same test on `main` d971733: passes (64 s).
- Fast suite with the test files in reverse order: not completed (see the re-check note).
- Defects put back in memory with a pytest plugin (`-p tomas_defect`), against the 4 new tests: see Finding 4.
- Probes (scripts in my scratch folder, all scenario `cartagena_1600`, seed 1700, `START_1586_THIRDS`):
  - `seat_plaza.py`: `seat_play.main(["--new","--quiet-town","--turns","8"], serve=False)`, five sealed turns through the Flask test client.
  - `server_typed.py`: `play_server.app` test client, cast of eight from the live run (`CEREBRO_CAST`), a background brain with a scripted typed provider (no network), 2 to 6 `POST /api/spectate/step`; variants `CEREBRO_FORMAT=text` and `CEREBRO_ACTIONS=0`.
  - `gate_cases.py`: HIRE/FIRE cases on the 1586 start after 3 turns, `preview`, `orders_open`, `options`.
- Read-only: the live run's record (`decisions.jsonl`, `turns.jsonl`, `run.json`, `brain_journal.txt`) to re-count the document's figures.

## Findings

**1. RED (run). `spectate.brain()` wires the seat's plaza brain, which is meant to give no orders; a seat game changes and the suite fails.**
`c1600/server/spectate.py:67` (`_wire(_brain)` on every `brain()` call) and `:74-93`; `tools/seat_play.py:372-374` installs `plaza = Cerebro(provider="offline")  # the plaza talks; it gives no orders to anyone`, `plaza.on_action = None`, `spectate._brain = plaza`, and `seat_play.step()` (`:119`) then calls `spectate.brain()`, which now sets `on_action = _apply_action` and the four typed hooks on it.
Seen: on the branch, five sealed seat turns: the plaza applied 21 orders and had 2 refused (HIRE 3 at Rancho del Norte and Minas del Chocó, FIRE 2 at Cacao del Orinoco, PRICE cuts at Cantera de Tierrabomba, Madereros del Río, Arcillares del Pueblo, FIRE to 0 at Horno de Ladrillo...); `status()["typed_orders"]` is true. On `main`, same script: `on_action None`, 0 applied. The plaza works on a background thread, so which turn an order lands on depends on timing: the continued game no longer equals the straight one. Nothing in the speaker choice keeps the plaza off the person's own house (`cerebro_cartagena.py:1706-1731` scores every house); I did not see it pick Casa Aguirre in five turns (CANNOT TELL over a longer game), and a cast house's order there would stand for the whole game (`agent_actions.py:639`, expiry 10^9).
Reproduce: `python -m pytest tests/test_seat.py -k continued -p no:cacheprovider` (branch: fails; `main`: passes). Or the probe: run `seat_play.main([...], serve=False)`, seal and step five turns, then read `spectate._brain.stats["actions_applied"]`.
Breaks: the same seed gives the same run (seat game); a seat game is changed without an error.
Direction: wire only the brain `spectate` made itself (or one a host marks as wanting it), and leave an installed brain's hooks as the host set them.

**2. AMBER (run). The order table and the schema still offer HIRE into a ruin; the gate now refuses it, which costs a repair call.**
`c1600/orders/agent_actions.py:1536` (`where` enum from every building kind, razed or not) and `:1564-1566` (a HIRE line for every row of the buildings table). For Obraje de Getsemaní (one razed workshop) `orders_open` still lists `{"verb":"HIRE","n":4,"where":"workshop"}  0 of 6 hands`, and the `where` enum is `["workshop"]`; Secadero Bermúdez and Compañía de Algodón's razed mill likewise. The preview agrees with the gate (refused, "en ruinas"), so a model that takes the offered line gets a repair prompt, one more paid call; the options table already says "HIRE 4 workshop  not possible: workshop en ruinas". In the server probe, 4 repair calls on 8 decisions (my scripted model always hires).
Reproduce: `orders_open(sim, "Obraje de Getsemaní")["help"]` on the 1586 start, any turn before its rebuild ends.
Breaks: the claim that the house is not offered what the gates refuse (briefing and gate disagree); token cost.
Direction: leave razed buildings out of the HIRE lines (keep FIRE, which the gate still allows) and out of the `where` enum when every building of that kind is razed.

**3. AMBER (run). `CEREBRO_ACTIONS=0` on the server no longer means the text briefing.**
`c1600/brain/cerebro_cartagena.py:1768` (`typed` does not look at `actions_enabled`) and `:1676` (`status()["typed_orders"]` likewise); reached from the server since `_wire`. With `CEREBRO_ACTIONS=0`: every house answered HOLD and nothing was applied (the switch still stops the orders), but each cast house's prompt was the typed one, 16,900-20,400 characters against 12,500-14,000 for the text briefing of the same house, with the options projection run under the step lock (`order_help` mean 1.24 s, max 1.77 s), and `status()` says `typed_orders: true, actions: false`. Before this commit the server's brain had no `order_help`, so `ACTIONS=0` gave the text prompt.
Reproduce: `server_typed.py` with `CEREBRO_ACTIONS=0`, two steps.
Breaks: "CEREBRO_ACTIONS=0 turns this off" (CLAUDE.md) in spirit: the model is briefed on orders that never happen, at about 40% more input.
Direction: the typed path should require `actions_enabled` (brain), or `_wire` should not wire when actions are off.

**4. AMBER (run). The new tests do not hold two of the claims.**
Defects put back over `tests/test_live_run_1207.py` (plugin, in memory):
| defect | result |
|---|---|
| `_wire` does nothing (the old server) | 1 failed — caught |
| redirect to the only kind removed | 1 failed — caught |
| ruin gate removed (ruins kept in the list) | 1 failed — caught |
| hooks not wrapped in `_step_lock` | **4 passed** |
| re-wire moves `_wired_sim` but leaves the hooks on the first simulation | **4 passed** |
| prompt line back to "one workshop" | **4 passed** |
Also untested: FIRE from a ruin that still has hands (allowed: "4 → 0"), HIRE with no `where` in a house with one ruin and one sound building of the same kind (goes to the sound one), and the seat case of Finding 1.
Direction: a test that a hook waits while another thread holds `_step_lock`; after the re-wire, `order_help` must describe the new simulation (a house only it has, or its turn).

**5. AMBER (run). A count in `docs/agents/AGENTS_AND_WORLD.md:397`.** "23 of the 38 refusals were one word ... 15 and 8 times; the sawmill's FIRE was refused the same way." The record has 24 refusals "la casa no tiene workshop": Taller Moreau 15 HIRE, Aserradero del Río 8 HIRE + 1 FIRE (turn 36). Every other figure in the new section I re-counted holds: 142 calls, 0 errors, 0.592 USD, 80 applied, 38 refused; Obraje HIRE 6 eight times "0 → 6"; sawmill 419 boards, cash 1,103 → 79; Compañía de Algodón's cloth ceiling under the market 12 times; Governor 800 cut to 750; Taller Moreau 3 → 21 hands. "Each cloth lost about 2 pesos": not re-counted.
Direction: "24 of the 38".

**6. Low (read + run). What the record and the refusal say.**
- The decisions record keeps the kind asked for, not the kind used: a redirected order is recorded as `text "FIRE 1 farm"`, `order.where "farm"`, and only the `message` ("despide brazos en mill") names the building used (`agent_actions.py:713-722`, `_decide` at `:203`). A reader counting orders by `where` miscounts.
- The redirect also sends a "workshop" order to a farm (Cañaveral de Ríos, one farm: "HIRE 2 workshop" → "contrata brazos en farm"). That is what the claim says; it is worth knowing it is not only mills.
- The ruin refusal tells the house to REBUILD (`:725`) also when a rebuild is already open and REBUILD is not among its verbs (Obraje, Secadero at turn 3: "works: rebuild, 4 turns left").

**7. Low (read). `_wire` is not guarded.** Two threads calling `brain()` while `_get_sim()` changes can both call `agent_actions.wire` and then wrap a hook that is already wrapped; a hook wrapped twice takes the non-reentrant `_step_lock` twice and the brain thread hangs for good. No route replaces the simulation while serving today (`play_server` and `seat_play` set it before the first `brain()`), so this is latent. Direction: a lock around `_wire`, or wrap the raw functions `wire` returns.

**Taller Moreau's hands (not changed by this commit, read and traced).** Its mill's `player_worker_target` stayed `None` all 40 turns (`turns.jsonl`), because every HIRE of its own was refused; so the building's own rule, `Mill.decide_hiring` (`c1600/buildings/mill.py:152`), hired for it: room grows by `CAPACITY_EXPAND_STEP` after `CAPACITY_EXPAND_STREAK` sold-out turns (7 and 1, `config.py:603-604`) and the rule fills it. Its own PRICE cuts (cloth to 4.84, later 5.01) made it sell out, which the rule read as demand: 3 → 6 → 9 → 12 → 15 → 18 → 21 hands, cash 1,374 → 720. For a cast house, the rules stand aside only for works (`obras.py:468`) and wall bids (`muralla.py:456`); hiring and pricing stay the rule's until an order of the house's own passes. Whether a model-run house's hiring should ever be the rule's is a definition question, not covered by A3 (A3 gives rule houses the agents' verbs, not the reverse): Daniel's to rule, Danilo to write down.

## Acknowledged
- K4: the cast and order table live in modules (the probes reset them by hand).
- K10: no growth of `engine.run_turn`, `play_server.py` or `build_html` in this commit.

## Checked and sound
- Typed path end to end on the server (run): 8 cast houses and the Governor answered in JSON through `spectate.brain()`; `order_help` ran (prompt carries "Buildings:" and the options table), preview, one repair, `on_orders`, letters (`messages_sent` 10); 0 errors; steps 200 throughout.
- Lock order (read + run): the step holds `_step_lock` then takes the brain's `_lock` (`thoughts_since`, `memory_state`); the brain thread never holds its `_lock` while calling a hook, and the hooks never take the brain's lock. No hang in any probe. `/turn`, `/end_run` and the recorder's finish take `_step_lock` but never call a hook. `order_help` holds the lock about 1.0 s on average, 1.45-1.77 s at most, per house; a step that meets it waited 1.26-1.4 s.
- A foreground brain on the server would hang the step (a hook takes `_step_lock` inside `submit`), but so did the old text path (`_apply_action` takes it too); the server always builds a background brain. Not new.
- `governor_is_agent` (read + run): set by the Governor's first typed order, but the typed path only runs for cast names, and with the Governor in the cast `_rule_governor_active` is already false (`agent_actions.py:2723`); the tools set it the same way. No change in behaviour.
- The player: `_npc_buildings` leaves player-owned buildings out; an order in the player's name is refused "no dirige una casa" (run).
- `CEREBRO_FORMAT=text`: `typed_orders` false, text prompts (run).
- Gate cases (run): mill + bodega, asked "workshop" → the mill (bodega is not a kind of works); "HIRE 2 bodega" still refused; a bodega-only house asked "workshop" → "tiene ninguna obra que tome brazos"; three kinds with a razed mill: "HIRE 2 mill" → ruin refusal, no `where` → the workshop; FIRE from a ruin with hands passes; two mills, one razed, no `where` → the sound one; preview agrees with the gate in each.
- Rule houses' own hiring is untouched (`casa.py:276` zeroes a razed building's hands each turn, separately); golden unchanged.
- House invariants on the changed lines: no money moved, no new constant, no random draw, ontology not hand-edited.

## Not checked
- A real model on the server (not allowed: costs money).
- A seat game long enough to see whether the plaza ever orders the person's own house.
- The slow tests (`-m slow`).
- Pre-existing, outside this change: a bodega-only house's "HIRE 2" passes ("contrata brazos en bodega: 0 → 2"); whether a bodega uses hands I did not trace.

## Asks
- Should a cast house's hiring fall to the building's rule when none of its own HIRE/FIRE orders has passed (as now), or should the rule stand aside for the cast as it does for works and bids?

## Next
- Next: Danilo - "model-driven house" (design doc decision 2) against what the code does: the building rules still hire and price for a cast house until one of its orders passes.
- Next: Walter - trace the seat game's plaza orders after this commit (`seat_play.step` → `spectate.brain()` → `_apply_action`) over a full 96-turn game, and whether one lands on the seat's own house.

## State I left
Scratch: my exported trees, probes, plugin and outputs in the caller's scratch folder (outside the repository, as the caller asked); kept for the re-check. Older subfolders there from earlier work (`plug`, `re47`, `notes`) left as they were. The seat test run on the exported trees wrote and removed its own `runs/_test_seat/` there; decisions went to `os.devnull` or my scratch. Nothing written to the main working tree, its branch or `logs/`; no server started on a port (the server was driven in process through Flask's test client).

## About my brief
The caller moved scratch out of the repository (`_crew_scratch/` in the guide) to a temp folder, and the note there too; I followed the caller. The guide's "one test process at a time" and a 12-minute fast suite on this machine made the reverse-order run the longest step.
