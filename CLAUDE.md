# Cartagena 1600 — Claude Code Guide

## Project Summary
Pixel-art colonial economy sim set in Cartagena de Indias, c. 1600. Turn-based, pure-Python simulation served by Flask.

**Direction (since April 2026):** no longer a top-down Governor game. The player is a *hacendado-comerciante* running a trading house (`PlayerCasa`), the Governor is an NPC, and the long-term target is a multiplayer world populated by LLM-driven houses. **New features target the entrepreneur player and the agents, not the Governor.**

**Current focus (Dec 2026):** agents that play and can be watched — a stream-ready spectator view plus an LLM "brain" that gives each house a plan and a voice.

## Studio (art, map picture, spectator view)
**Read `studio/README.md` first for any visual work.** It is the source of truth: the parts, the hard rules, the gates `tools/art/art.py` enforces, how to see the game, and what the image model is known to do. The city's look is data in `studio/world.json`; the art's look is data in `tools/art/style.json`.

## Active workstreams (Dec 2026)
**Document map:** `docs/README.md` lists every document, its status and what to read first.

**Where a new file goes:** `docs/project/STRUCTURE.md`. The game is one package, `c1600/` (since 2026-12-05): `sim/` (engine, config, ledger, resources, worldstate), `systems/` (market, town, governor, guilds, Cabildo, intel, works ...), `houses/` (rule-driven houses, merchants, the player's), `buildings/`, `orders/` (every order passes here), `brain/`, `map/`, `server/`. Imports are absolute (`from c1600.sim import config`); the repository root must be on `sys.path`, as it is for `python play_server.py`, the tools and the tests. The root's `play_server.py` only starts `c1600/server/play_server.py`. The root is closed to new modules (a test checks it); each code folder has a `README.md` saying what it owns. A module imports its own layer or a lower one (`c1600.LAYERS`: foundations, world, orders, run, brain, view); the ontology check fails otherwise, and `studio/ontology.json` → `code_layout` maps every module to its layer. Older documents name files by their old place: `STRUCTURE.md` has the table.

Two briefs, meant to be worked in parallel on separate branches. Read the one you are working on before anything else.
- `docs/core/WORKSTREAM_ECONOMY_REVIEW.md` — mechanics, economy and full code review (branch `economy-review`; owns simulation modules)
- `docs/view/WORKSTREAM_ART.md` — renderer, map and art pipeline (branch `art-pipeline`; owns `static/`, `c1600/server/spectate.py`, `c1600/map/city_map.py`, asset builders)

## Tech Stack
- **Simulation:** pure Python, discrete turns — `c1600/sim/engine.py` orchestrates
- **Server:** Flask — `c1600/server/play_server.py` (game UI, an f-string HTML page) + `c1600/server/spectate.py` (spectator routes)
- **Spectator client:** `static/spectate.html` — plain HTML/JS/canvas, *not* an f-string, edit freely
- **Agent brain:** `c1600/brain/cerebro_cartagena.py` — stdlib only, provider-agnostic
- **State:** in memory; JSON/TXT/HTML logs in `logs/` (git-ignored)
- **Version control:** git; trunk is `main`. Since 2026-12-03 work reaches `main` by pull request from a branch. `logs/`, `__pycache__/`, `.env` are ignored. The repository is public: no home path, Windows user name, e-mail address or key in anything committed.
- **The crew:** seven on-call review agents in `.claude/agents/` (QA, versions, bridge, tracer, librarian, definitions, security). They report and never fix; who to call for what is in `docs/project/CREW.md`; their shared rules are in `crew/GUIDE.md`. Daniel's rulings and open questions are indexed in `docs/project/DECISIONS.md`. Before marking a pull request ready for simulation or agent code, have `c16-qa` review the branch (a draft may be opened first, so GitHub's check is the gate the review reads; Daniel, 2026-12-16).
- **Setup and gate:** `requirements.txt` (Python 3.12; the file says how to make a `.venv` in the project root, and none is checked in, so use the interpreter your machine allows). `.github/workflows/tests.yml` runs the lint, the ontology check and the tests on every pull request to `main`; since 2026-12-19 it runs the test suites the change needs (`python tools/ci_areas.py` says which), and everything on a push to `main`. The order of the groundwork is in `docs/project/FOUNDATION_PLAN.md`.

## Key Files
| File | Role |
|------|------|
| `c1600/server/play_server.py` | Flask app, game UI (`GAME_HTML`), player REST API |
| `c1600/server/spectate.py` | `/spectate`, `/api/spectate/{map,state,step,thoughts}`; assigns homes and per-turn errands |
| `static/spectate.html` | Full-screen stream view: walking sprites, speech bubbles, thought feed, price ticker |
| `c1600/brain/cerebro_cartagena.py` | Agent brain: context builders, unified prompt, parser, providers, offline writer |
| `c1600/orders/agent_actions.py` | Applies the brain's ACTION through the player override hooks; expiry |
| `tools/art/build_characters.py` | Generates placeholder `static/characters.png` + `characters.json` |
| `tools/art/build_tileset.py` | Generates `static/tileset.png` (5×4 tiles, 16 px) |
| `c1600/map/city_map.py` | 80×48 tile city, zones, walkability, landmarks |
| `c1600/sim/engine.py` | Turn orchestrator (hire → produce → price → market → tax) |
| `c1600/sim/config.py` | All numeric constants |
| `c1600/systems/market.py` / `c1600/systems/town.py` / `c1600/systems/governor.py` | Clearing and prices / population and tax / NPC governor |
| `c1600/houses/player.py` | `PlayerCasa`, archetypes, building catalogue, ships |
| `c1600/houses/`, `c1600/buildings/` | NPC houses and merchants; farm, mill, workshop, bodega, housing |
| `c1600/sim/resources.py` | Goods, chains, `BASE_PRICES` |
| `c1600/systems/gremios.py` | Guilds of one trade: floor price, shared market, fined breaches (design doc §21) |
| `c1600/systems/petitions.py` | What houses ask of the Governor; scored against the order he gives (design doc §22) |
| `c1600/systems/character.py` / `c1600/systems/laurels.py` | Each head's two traits and want; the ledgers of deeds (Mando, Honra, Sombra) counted for every house into `turn_log["laurels"]` (`docs/world/GAME_CONCEPT.md` §19) |
| `c1600/systems/messages.py` | Letters between agents: offers (guild, sale, purchase), answers, words (architecture review §8) |
| `tools/agent_eval.py` | Score sheet over several seeds against the rule-driven city → `scriptoutputs/latest_eval.md` |
| `c1600/systems/fleet.py` | Fleets on the Caribbean map, pirate risk |
| `c1600/sim/ledger.py` | Named money flows: outside accounts `EXTERIOR` / `CORONA` / `CAMPO`, household pay; fills `turn_log["flows"]` |
| `c1600/sim/worldstate.py` | Save and load a world: `sim.save(path)`, `SimEngine.load(path)`. State that lives in modules is listed in `_collect_module_state`; add any new one there |
| `tools/golden.py`, `tests/golden/rule_city.json` | The golden run, checked by the tests: three runs. Two are the rule-driven city (`cartagena_1600`, seeds 1700 and 42, 40 turns). One is a scripted run (seed 1700, 30 turns) with a cast of two and 15 orders put through the gates. Each run is kept as nine headline figures plus the size of every turn-log key. A change that moves them on purpose: `python tools/golden.py --update "why"` and commit the file |
| `tools/econ_ledger.py`, `tests/` | Call-site money tracer; pytest safety net (`python -m pytest tests -q`), filed by area since 2026-12-18: `tests/core`, `tests/agents`, `tests/view`, `tests/whole` (`tests/README.md`). A new test goes in its area's folder |

## Running
```bash
python play_server.py --player "Don Diego" --archetype hacendado   # play
python play_server.py --spectate                                   # watch (opens /spectate)
python play_server.py --spectate --start 1586                      # watch the city after Drake's fire on the real map's 1586 layer (scenario cartagena_1600; --scenario to change)
```
A recorded run in the spectator view, with no simulation and no brain (for work on the view): `python play_server.py --replay <run folder>`; a 20-turn one is committed, `tests/view/fixtures/view_1586_s1700.jsonl.gz` (`c1600/server/replay.py`; `python tools/record_view.py` records it again when `tests/whole/test_view_drift.py` says the view's answers changed).

A full live run to leave alone (100 turns, the model cast, a spend ceiling): `.\tools\full_run.ps1` from PowerShell; it steps the run itself, so the browser tab need not be on screen. What the first one showed: `docs/archive/RUN_REVIEW_2026-12-08.md`.

Every run is recorded in `logs/runs/<stamp>_s<seed>_<start>/` (`c1600/server/run_record.py`): each turn's log as it ends, the world every `RECORD_SAVE_EVERY` turns (config.py, 10), and at the end (Ctrl+C or `--turns` reached) the final world, `run.txt`, `report.html`, the brain's thoughts and journal, the agents' decisions and `summary.md`. The game page's "Guardar Log" (`/end_run`) writes the same files as a checkpoint and the run goes on. `--turns N` ends the run at turn N for the game page and the spectator alike (both answer 409 after it). Stop with Ctrl+C once, not by closing the window, and wait for "Partida guardada" (a long run's run.txt and report.html take minutes; the reason, summary.md and the final world are written first). The server refuses to start if something already answers on its port.
```bash
python -m c1600.brain.cerebro_cartagena --turns 5 --show-prompt   # brain only, in the console
```
See `requirements.txt`: `flask` and `flask-cors` for the server, `pillow` and `numpy` for the art tools and asset builders, `matplotlib` for the Caribbean map. The simulation, the brain and the tests need only `pytest`.

**Tests:** `python -m pytest -m "not slow"` (about a minute); `python -m pytest` runs the long simulations too (about six).

**Streaming:** add `http://localhost:5000/spectate?speed=12` as an OBS browser source at 1920×1080.
URL params: `speed` (seconds per turn), `auto=0` (start paused), `panel=0`, `crowd=N`. Keys: space, →, +/−.
The spectate view advances the simulation itself — do not also click "next turn" in the game UI while streaming.

## Agent brain (cerebro)
**Start here:** `docs/agents/AGENTS_AND_WORLD.md` — what the agent system and the economy are today, the evidence from live runs, open problems, and the two lines of work ahead (agent system; world and telenovela).

Starting point was El Cid's `cerebro_cid.py` v7 (`Games/el-cid-source/cerebro/`). Kept: one unified call for strategy + voice, numbers decoded into meaning before they reach the model, active flags, anti-repeat memory, prompt journal, graceful fallback. Changed: many speakers per call, fed in-process on a background thread, stdlib HTTP, several providers.

- Provider is chosen by `CEREBRO_PROVIDER` or the first key found: `GOOGLE_API_KEY` (gemini), `XAI_API_KEY` (xai), `ANTHROPIC_API_KEY` (anthropic). No key → `offline` (rule-written Spanish lines, free). `CEREBRO_PROVIDER=local` (or `--provider local`) uses a model served on this machine through the OpenAI chat format, at `CEREBRO_LOCAL_URL` (default `http://127.0.0.1:8090/v1`): no key, no cost, never picked unasked. First run 2026-12-04 with llama.cpp's server and Llama 3.1 8B: typed answers, schema held by the server.
- Keys can live in a `.env` file in the project root (git-ignored).
- One model call per turn covers `CEREBRO_SPEAKERS` houses (default 4); the Governor speaks every 4th turn.
- Output per speaker: `PLAN / AVOID / ACTION / EXPECT / MOOD / VOICE` (`EXPECT` = cast houses' CUT/HOLD/RAISE forecast of their cheapest rival, scored after 3 turns). A cast house is judged by four ledgers and by its head's want, not by worth alone (since 2026-12-08).
- `ACTION` is real: `c1600/orders/agent_actions.py` validates it (`HOLD | PRICE <good> ±N% | DUMP <good> | HIRE n | FIRE n | STOCK <input> <units to keep> [max <price>] | GREMIO <good> <floor> | JOIN <good> | LEAVE <good> | PETITION <order>`; the Governor, when in the cast: `TAX | TARIFF | SPEND | DENY`. These are examples: the full table has 46 verbs (2026-12-10: `FOUND`, a new business by licence, ruling E38), defined once in `agent_actions.VERBS` and listed in `studio/ontology.json` under `order_verbs`) and applies it through the player override hooks (`player_price_targets`, `player_worker_target`). Overrides lift after `config.AGENT_ACTION_TTL` turns. Player-owned buildings are never touched. `CEREBRO_ACTIONS=0` turns this off.
- **Typed orders (Dec 2026):** a cast agent answers with one JSON object carrying up to 3 orders; `agent_actions.wire(brain, sim, GOOD_ES)` connects a brain to a sim (text orders, typed orders, preview, per-agent schema). See `docs/agents/AGENT_ARCHITECTURE_REVIEW.md` for the architecture review and the order of work.
- Every prompt and raw answer is appended to `logs/cerebro_journal.txt`.
- Live runs with xAI are recorded in `docs/agents/AGENT_SYSTEM_DESIGN.md` (§14, §23, §25, §27-29). Which other providers have been run live is not recorded.

**Next step:** follow `docs/agents/AGENT_SYSTEM_DESIGN.md` (orders from the ontology, gates in code, per-house context, deals, memory). Read it before adding any verb.

## Art pipeline
- `static/characters.json` describes the sprite sheet (frame size, frames, directions, kinds). The client reads it, so art at any frame size drops in: replace `characters.png`, edit the JSON.
- Kinds: hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador, vecino.
- `tileset.png` tile → sprite mapping lives in `TILE_SPRITES` / `ZONE_BUILDING_SPRITE` in `c1600/server/play_server.py` (game UI only). The stream view does not use them: it takes its sprites from `studio/world.json` and `static/buildings.json`; see `studio/README.md`.

## Architecture Notes
- **Config is the source of truth** for numeric constants — never hardcode magic numbers elsewhere.
- **Engine is orchestrator-only** — business logic lives in domain modules.
- Turn sequence: `hiring → production → pricing → market clearing → taxation`
- `turn_log` (returned by `engine.run_turn()`, appended to `engine.log`) is the contract for everything downstream: keys `turn, events, agent_actions, trades, market, town, governor, agents, world, fleets, …`. `market[good]` is a float price. Each agent dict carries `archetype, agent_type, gold, true_cash_flow, inventory, sold_last_turn, stm, buildings[…]`.

## Player Building Accounting (player.py)
- `PlayerBuilding._last_income` = actual net gold delta (revenue − costs − input buys)
- `PlayerBuilding.working_balance` = the float its house keeps (operating budget + `fund_building` top-ups); `building_income` pays the player only the house's cash above it (`_last_paid_out`), and nothing while the building's work is open (Daniel, E33)
- `agent._last_revenue` = sales income; `agent._last_cost` = wages + storage
- **Input purchases are NOT in `_last_cost`** — implied input spend = `_last_revenue − _last_cost − _last_income`

## Known UI/API Contracts (play_server.py)
- `/api/player/inventory` → `{"items": [...], "total_value": N, "standing_sells": [...]}`; frontend reads `d.items`
- `/end_run` POST saves `.txt` + `.html` to `logs/` and a checkpoint of the run's record; the run goes on ("Guardar Log")
- Player-owned mills and workshops do NOT auto-buy tools; supply them via Almacén (`is_player_owned` gate)
- `/api/map` serves `city_map.snapshot()`

## Gotchas
- `GAME_HTML` in `c1600/server/play_server.py` is an f-string: JS braces must be `{{` / `}}`. Put new front-end work in `static/` instead.
- Large edits to `c1600/server/play_server.py` / `c1600/houses/player.py` have truncated the file before — make small targeted replacements and check the file still parses.
- `Casa.workers` is a read-only aggregate — set `agent.buildings[i].workers`.
- Server needs `--player "Name"` for player mode; the player is added in the `__main__` block of `c1600/server/play_server.py` (`_sim.add_player`).
- Python ≤3.11: no backslashes inside f-string `{}`.

## Open problems
- **The economy's journal is `docs/core/ECONOMY_JOURNAL.md`** (since 2026-12-09): read its last entries before changing the economy, and write an entry with a scorecard (`python tools/econ_scorecard.py --label <name> --write`) for every change.
- **Balance — read `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md` first; it supersedes the bullets below.** Bug fixes B1-B5/B7 are applied (exports now pay sellers, runs are deterministic per seed); `python tools/econ_ledger.py` and `python -m pytest tests -q` are the instruments. Decided: open economy with named outside flows, era-tagged content, a turn is one week of market and one season of calendar (ruling E13, `docs/core/UNITS_AND_TIME.md`). Since session 4: every payment goes to a household stratum or a named outside account (use `ledger.household` / `ledger.outside`, never a bare `gold -=` to nobody); era tags live in `c1600/sim/resources.py` (`GOOD_ERA_FROM`, `house_era`), not yet used to filter.
- **Balance, original diagnosis (measured Dec 2026, seed 1700, before the fixes):**
  - The city wants ~4,760 PoE of goods per turn at usual prices and can pay ~750.
  - Then, as recorded and not re-run since: total money (firms + treasury + households) fell 75k → 42k in 30 turns; 21 of 56 houses were bankrupt by turn 100.
  - **Today the direction is the opposite.** Measured by Bruno on 2026-12-03 (`docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md`; default scenario of 56 houses, seed 1700, no cast, a free rule run): the same total rises from 78,388 at the start to 101,378 after turn 30. `money_stock()`, which also counts the housing fund and pay not yet credited, goes 78,388 → 101,945 at turn 30 → 151,291 at turn 100. 13 of 56 houses are bankrupt at turn 100, none at turn 30. Money no longer drains; houses still fail. Why: `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md` (the owner's draw on gains only; the building-material houses' thin demand; stock nobody buys). The other bullets here were not re-measured.
  - Wages are skimmed: `STRATA_SAVINGS_CAP_POOR = 400` (400 then; 20,000 since the fixes) while the wage bill is ~470/turn (1,770 at full employment); the excess goes to the treasury, so hiring never raises demand.
  - The middle stratum (30% of people) earns ~45 PoE/turn — all wages go to "poor".
  - Money leaves the loop: firm purchases from `MERCADO` (~360/turn), governor spending (~290/turn, only 25% of guards/patrols returns), overheads, bodega expansion, household purchases from `IMPORT`/`ENDOWMENT`.
  - Tried in memory, not applied: raising the three savings caps (4000/2000/2500) lifts town spending ~30% and saves 3 houses by turn 100; adding a 35% wage share to the middle stratum on top changes little. Neither fixes the leak — the sinks have to pay someone.
- **Housing capacity** is still a stub (timber/brick chains are the fix).
- Agents in the game UI's own city canvas are still static dots; only `/spectate` animates them.

## Good practices
- Read `c1600/sim/config.py` before adding any numeric constant
- Check `c1600/sim/engine.py` turn order before adding side effects
- Production chain changes in `c1600/sim/resources.py` must be reflected in `c1600/buildings/` and `c1600/sim/config.py`
- Commit after each working change
