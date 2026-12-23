# Cartagena 1600 — architecture map

*Written 2026-12-05 from the code on `main` (commit `6177c13`). A map of the layers as they stand, the rules between them, and the known gaps. It changes no code. The target shape and the order of work are in `FOUNDATION_PLAN.md`; the gaps are tracked in the MVP plan's architecture backlog.*

## The layers

Since 2026-12-05 the layers are folders of the `c1600` package (`STRUCTURE.md`): `server`, `brain`, `orders`, `sim` (the orchestrator and foundations), `systems`, `houses` and `buildings`, `map`. The table keeps the module names.

```mermaid
flowchart TD
    UI["UI and API<br/>play_server.py · spectate.py · static/"]
    BRAIN["Agent brain<br/>cerebro/cerebro_cartagena.py · cerebro/house_memory.py"]
    GATES["Gates<br/>agent_actions.py (46 verbs) · player_gates.py (A4)"]
    ENGINE["Turn orchestrator<br/>engine.py (run_turn)"]
    SYSTEMS["Systems<br/>market · town · governor · gremios · politics · cabildo · residencia · intel · messages · petitions · relations · people · obras · chronicle · events · fleet · world"]
    MODEL["Domain model<br/>houses/ · buildings/ · player.py · resources.py"]
    BASE["Foundations<br/>config.py · ledger.py · worldstate.py · glossary.py"]
    UI --> BRAIN
    UI --> GATES
    UI --> ENGINE
    BRAIN -->|orders, via hooks set by agent_actions.wire| GATES
    GATES --> MODEL
    GATES --> SYSTEMS
    ENGINE --> SYSTEMS
    ENGINE --> MODEL
    SYSTEMS --> MODEL
    MODEL --> BASE
    SYSTEMS --> BASE
```

| Layer | Modules | Owns | Lines (largest) |
|---|---|---|---|
| UI and API | `c1600/server/play_server.py`, `c1600/server/spectate.py`, `static/` | Flask routes; the game page (`static/game.html`, `game.css`, `game.js` since 2026-12-21, reading its values from config at `/api/game/page-values`; before, an f-string in `play_server.py`); the stream view | `c1600/server/play_server.py` 5,668 |
| Agent brain | `c1600/brain/` | Prompts, providers, parsing, house memory, spend and the run report | `c1600/brain/cerebro_cartagena.py` 2,050 |
| Gates | `c1600/orders/agent_actions.py`; `c1600/orders/player_gates.py` on branch `player-gates` | Every order an agent, a rule house, the Governor or the player gives: parse, check, apply, record | `c1600/orders/agent_actions.py` 3,000 |
| Turn orchestrator | `c1600/sim/engine.py`; `c1600/sim/sea_trade.py`, `reporter.py`, `player_steps.py`, `bodega_steps.py`, `credit_steps.py`, `income_steps.py`, `town_steps.py` (base classes of `SimEngine`, 2026-12-22 and 23) | The turn sequence; `run_turn` ran about 1,000 lines, 91 since 2026-12-21, one call a step | `c1600/sim/engine.py` 1,493 (2026-12-23) |
| Systems | `c1600/systems/market.py`, `c1600/systems/town.py`, `c1600/systems/governor.py`, `c1600/systems/gremios.py`, `c1600/systems/politics.py`, `c1600/systems/cabildo.py`, `c1600/systems/residencia.py`, `c1600/systems/intel.py`, `c1600/systems/messages.py`, `c1600/systems/petitions.py`, `c1600/systems/relations.py`, `c1600/systems/people.py`, `c1600/systems/obras.py`, `c1600/sim/chronicle.py`, `c1600/sim/events.py`, `c1600/systems/fleet.py`, `c1600/systems/world.py` | One area of the world each | `c1600/systems/town.py` 1,162 |
| Domain model | `c1600/houses/`, `c1600/buildings/`, `c1600/houses/player.py`, `c1600/sim/resources.py` | Houses, buildings, the player's house, goods and chains | `c1600/sim/resources.py` 1,066 |
| Foundations | `c1600/sim/config.py`, `c1600/sim/ledger.py`, `c1600/sim/worldstate.py`, `c1600/sim/glossary.py` | Constants, named money flows, save and load, period words | `c1600/sim/config.py` 1,656 |
| Off the path | `c1600/map/city_map.py`, `c1600/map/real_map.py`, `c1600/map/plan_lots.py`, `c1600/map/maps.py`, `tools/` | Maps, art, measurement (the HTML report, `export_html.py`, 1,102 lines when it went, retired 2026-12-21: V20) | `tools/art/art.py` 761 |

## Rules between the layers

The layer rule itself is checked: `c1600.LAYERS` names the layers (foundations, world, orders, run, brain, view), `studio/ontology.json` (`code_layout`) records them, and the ontology check fails on an import that goes up a layer unless `c1600.LAYER_EXCEPTIONS` lists it with its reason.

These hold today and are checked by tests or reviews.

1. **One gate for every order.** Agents, rule houses and the Governor change the world only through `agent_actions`. The player's routes join them with `c1600/orders/player_gates.py` (ruling A4, branch `player-gates`, not yet on `main`), which writes to the same decision record.
2. **Money moves only through `ledger`** (`ledger.household`, `ledger.outside`); unexplained money stays under 1.0 piece of eight a turn (ruling E9).
3. **Constants live in `c1600/sim/config.py`.** `c1600/systems/cabildo.py` and `c1600/systems/politics.py` keep a `DEFAULTS` table read through config.
4. **The engine orchestrates; systems hold the logic** (CLAUDE.md). Each system is called from `run_turn` in a fixed order.
5. **The brain never touches the world directly.** It returns orders; the host wires it to the gates with `agent_actions.wire`.
6. **`turn_log` is the contract** for everything downstream: the brain, the UI, the reports, the golden run.

## Known gaps

| Gap | Where it shows | Planned fix |
|---|---|---|
| State lives in modules | `global` statements and module-level tables; `c1600/sim/worldstate.py` lists them by hand (`_collect_module_state`) | System registry, `FOUNDATION_PLAN.md` step 2 |
| ~~No packages~~ | Done 2026-12-05: the game is the `c1600` package, by layer (`STRUCTURE.md`); the layer rule is checked by the ontology | — |
| `run_turn` is long | About 1,000 lines in one method | Split by system once the registry exists |
| Config is mutable | Tests and runs set `config` values at runtime; saves store every constant | Config passed in as an object |
| UI and API in one file | `c1600/server/play_server.py` holds the page as an f-string and the player API. *2026-12-21: the page is in `static/game.html`; the API is still in `play_server.py`* | Page in `static/`, API in its own module, versioned |
| Saves are pickles | `c1600/sim/worldstate.py`: tied to the code that wrote them, unsafe to load from elsewhere | JSON with a schema version, step 2 |
| Dead server | `server.py` is imported nowhere (`ECON_REVIEW_FINDINGS` B9) and still has an open `/directives` | Delete, pending Daniel |
