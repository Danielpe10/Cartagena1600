# Cartagena 1600 — architecture map

*Written 2026-12-05 from the code on `main` (commit `6177c13`). A map of the layers as they stand, the rules between them, and the known gaps. It changes no code. The target shape and the order of work are in `FOUNDATION_PLAN.md`; the gaps are tracked in the MVP plan's architecture backlog.*

## The layers

Since 2026-12-05 the layers are folders of the `c1600` package (`STRUCTURE.md`): `server`, `brain`, `orders`, `sim` (the orchestrator and foundations), `systems`, `houses` and `buildings`, `map`. The table keeps the module names.

```mermaid
flowchart TD
    UI["UI and API<br/>play_server.py · spectate.py · static/"]
    BRAIN["Agent brain<br/>cerebro/cerebro_cartagena.py · cerebro/house_memory.py"]
    GATES["Gates<br/>agent_actions.py (40 verbs) · player_gates.py (A4)"]
    ENGINE["Turn orchestrator<br/>engine.py (run_turn)"]
    SYSTEMS["Systems<br/>market · town · governor · gremios · politics · cabildo · residencia · intel · messages · petitions · relations · people · obras · chronicle · events · fleet · world"]
    MODEL["Domain model<br/>agents/ · buildings/ · player.py · resources.py"]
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
| UI and API | `play_server.py`, `spectate.py`, `static/` | Flask routes; the game page (`GAME_HTML`, an f-string); the stream view | `play_server.py` 5,668 |
| Agent brain | `cerebro/` | Prompts, providers, parsing, house memory, spend and the run report | `cerebro_cartagena.py` 2,050 |
| Gates | `agent_actions.py`; `player_gates.py` on branch `player-gates` | Every order an agent, a rule house, the Governor or the player gives: parse, check, apply, record | `agent_actions.py` 3,000 |
| Turn orchestrator | `engine.py` | The turn sequence; `run_turn` alone runs about 1,000 lines | `engine.py` 3,417 |
| Systems | `market.py`, `town.py`, `governor.py`, `gremios.py`, `politics.py`, `cabildo.py`, `residencia.py`, `intel.py`, `messages.py`, `petitions.py`, `relations.py`, `people.py`, `obras.py`, `chronicle.py`, `events.py`, `fleet.py`, `world.py` | One area of the world each | `town.py` 1,162 |
| Domain model | `agents/`, `buildings/`, `player.py`, `resources.py` | Houses, buildings, the player's house, goods and chains | `resources.py` 1,066 |
| Foundations | `config.py`, `ledger.py`, `worldstate.py`, `glossary.py` | Constants, named money flows, save and load, period words | `config.py` 1,656 |
| Off the path | `export_html.py`, `city_map.py`, `real_map.py`, `plan_lots.py`, `maps.py`, `build_*.py`, `tools/` | Reports, maps, art, measurement | `export_html.py` 2,535 |

## Rules between the layers

These hold today and are checked by tests or reviews.

1. **One gate for every order.** Agents, rule houses and the Governor change the world only through `agent_actions`. The player's routes join them with `player_gates.py` (ruling A4, branch `player-gates`, not yet on `main`), which writes to the same decision record.
2. **Money moves only through `ledger`** (`ledger.household`, `ledger.outside`); unexplained money stays under 1.0 piece of eight a turn (ruling E9).
3. **Constants live in `config.py`.** `cabildo.py` and `politics.py` keep a `DEFAULTS` table read through config.
4. **The engine orchestrates; systems hold the logic** (CLAUDE.md). Each system is called from `run_turn` in a fixed order.
5. **The brain never touches the world directly.** It returns orders; the host wires it to the gates with `agent_actions.wire`.
6. **`turn_log` is the contract** for everything downstream: the brain, the UI, the reports, the golden run.

## Known gaps

| Gap | Where it shows | Planned fix |
|---|---|---|
| State lives in modules | `global` statements and module-level tables; `worldstate.py` lists them by hand (`_collect_module_state`) | System registry, `FOUNDATION_PLAN.md` step 2 |
| No packages | About 65 files at the root; `engine.py` imports about 25 modules | Packages per layer, after the registry and JSON saves (a move breaks pickle saves) |
| `run_turn` is long | About 1,000 lines in one method | Split by system once the registry exists |
| Config is mutable | Tests and runs set `config` values at runtime; saves store every constant | Config passed in as an object |
| UI and API in one file | `play_server.py` holds the page as an f-string and the player API | Page in `static/`, API in its own module, versioned |
| Saves are pickles | `worldstate.py`: tied to the code that wrote them, unsafe to load from elsewhere | JSON with a schema version, step 2 |
| Dead server | `server.py` is imported nowhere (`ECON_REVIEW_FINDINGS` B9) and still has an open `/directives` | Delete, pending Daniel |
