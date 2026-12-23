# Where things live — and where a new file goes

**Status:** written 2026-12-05 · **Owner:** Daniel · **Phases 0 and 1 done (2026-12-05); phase 2 after the MVP**

The code is about 40 modules at the repository root plus four folders (`agents/`, `buildings/`, `cerebro/`, `tools/`). That worked for one person and one session. With several sessions, the crew and soon players, it costs: nobody can see the boundaries, `engine.py` imports about 25 root modules, and every new system lands at the root. This document fixes where things go now, and plans the move to packages.

## Today (after phase 1, 2026-12-05)

The game is one importable package, `c1600/`. Imports are absolute (`from c1600.sim import config`); the repository root must be on `sys.path`, as it is for `python play_server.py`, the tools and the tests.

```
c1600/
  sim/        engine (and sea_trade, reporter, player_steps, bodega_steps, credit_steps, income_steps, town_steps:
              base classes of SimEngine),
              config, ledger, resources, glossary, events,
              chronicle, worldstate
  systems/    market, town, governor, gremios, politics, cabildo, residencia, intel, messages, character, laurels,
              petitions, relations, people, obras, muralla, fleet, world, trade_policy
  houses/     the rule-driven houses and merchants (was agents/), and player.py (a player's house is a house)
  buildings/  farm, mill, workshop, bodega, housing
  orders/     agent_actions, player_gates   (every order passes here: ruling A4)
  brain/      cerebro_cartagena, house_memory   (was cerebro/)
  map/        city_map, real_map, plan_lots, maps, ashes_layer, ashes_view
  server/     play_server, spectate, run_record, replay (a recorded run in the view: no simulation)
play_server.py   the command everyone knows: it runs c1600/server/play_server.py as the program
runs/main.py     the old console entry point
tools/  tests/  static/  studio/  docs/  crew/  .claude/
```

| Folder | Rule |
|---|---|
| repository root | **Closed:** no new module here (`tests/whole/test_guardrails.py`). A new module goes in the `c1600` package its layer belongs to |
| `c1600/*` | A module imports its own layer or a lower one (`c1600.LAYERS`; houses, buildings and systems are one layer, `world`); the three imports that go up today are listed with their reason in `c1600.LAYER_EXCEPTIONS`, and the ontology check fails on any other. `c1600.ROOT` is the repository root, for files in `static/`, `studio/`, `logs/` |
| `tools/` | Scripts people run; the game imports none, except `tools/art/ashes.py` (the 1586 stage pictures and the 3D view's stage tables, two routes of `c1600/server/spectate.py`; the stages route falls back to an empty answer, the sprite route has no fallback and needs numpy and Pillow) and `tools/maps/build_map.py` (loaded by `c1600/map/real_map.py`). `build_characters.py` and `build_tileset.py` moved to `tools/art/` |
| `tests/` | pytest, filed by area: `tests/core/`, `tests/agents/`, `tests/view/`, `tests/whole/` (`tests/README.md`; `tests/whole/test_areas.py` holds what each may import). `tests/whole/test_structure.py` keeps the package one (no module under its old name, no second copy of a module's state) |
| `static/`, `studio/` | What the browser loads; the art studio. The server serves `static/` from the root |
| `docs/` | **By area** (since 2026-12-21, ruling C19): `core/`, `agents/`, `view/`, `world/`, `project/`, and `archive/` for every dated page; only `README.md`, the map, sits in `docs/` itself. File names did not change, and `tests/whole/test_doc_links.py` fails on a cited path that leads to no file. Older documents name code files by their old place: the table below translates |
| `docs/archive/reviews/YYYY-MM/`, `docs/archive/` | Crew notes, one folder a month; dated pages and write-ups kept for the record. Screenshots (`docs/shots/`) and art previews are records: see the last row |
| `crew/`, `.claude/agents/` | The crew's rules and briefs |
| `logs/`, `scriptoutputs/`, `art_raw/`, `runs/saves/`, `_crew_scratch/` | Output; git-ignored (the score sheets excepted) |
| `../Cartagena1600-records/` | Not in this repository: the records (bake-off folders, `docs/shots/`, `docs/archive/claude-outputs/`), in a private sibling repository, each at the path it had here (ruling C16; `PARTITION_PLAN.md`, phase 4b) |

**Layers, in the ontology:** the layers are data in `c1600/__init__.py` (`LAYERS`, lowest first: foundations, world, orders, run, brain, view) with the imports that go up today and why (`LAYER_EXCEPTIONS`: three). `python tools/build_ontology.py` writes them into `studio/ontology.json` under `code_layout`: every package and module with its layer and the first line of its docstring, the import counts between layers, and the folders outside the package. Its check, run by the tests and CI, fails on a new import that goes up a layer, and on an exception that no longer happens. A new module needs no registration: its folder gives its layer.

**Saves:** a world saved before the move names its classes by their old modules. `worldstate.load` maps them (`new_module_name`), so a forced load (K3) still works; checked on a save written by `main` before the move. A save's code version now hashes `c1600/` but `c1600/brain/`.

**Behaviour:** unchanged. The full turn log of 40 turns (seed 1700: `cartagena_1600`, `default`, and the 1586 start, each with a player) is byte-identical before and after the move; the golden run is unchanged.

### Old name → new place

| Was | Now |
|---|---|
| `agent_actions.py` | `c1600/orders/agent_actions.py` |
| `ashes_layer.py` | `c1600/map/ashes_layer.py` |
| `ashes_view.py` | `c1600/map/ashes_view.py` |
| `cabildo.py` | `c1600/systems/cabildo.py` |
| `chronicle.py` | `c1600/sim/chronicle.py` |
| `city_map.py` | `c1600/map/city_map.py` |
| `config.py` | `c1600/sim/config.py` |
| `engine.py` | `c1600/sim/engine.py` |
| `events.py` | `c1600/sim/events.py` |
| `export_html.py` | `c1600/server/export_html.py`, retired 2026-12-21 (V20) |
| `fleet.py` | `c1600/systems/fleet.py` |
| `glossary.py` | `c1600/sim/glossary.py` |
| `governor.py` | `c1600/systems/governor.py` |
| `gremios.py` | `c1600/systems/gremios.py` |
| `intel.py` | `c1600/systems/intel.py` |
| `ledger.py` | `c1600/sim/ledger.py` |
| `maps.py` | `c1600/map/maps.py` |
| `market.py` | `c1600/systems/market.py` |
| `messages.py` | `c1600/systems/messages.py` |
| `muralla.py` | `c1600/systems/muralla.py` |
| `obras.py` | `c1600/systems/obras.py` |
| `people.py` | `c1600/systems/people.py` |
| `petitions.py` | `c1600/systems/petitions.py` |
| `plan_lots.py` | `c1600/map/plan_lots.py` |
| `play_server.py` | `c1600/server/play_server.py` |
| `player.py` | `c1600/houses/player.py` |
| `player_gates.py` | `c1600/orders/player_gates.py` |
| `politics.py` | `c1600/systems/politics.py` |
| `real_map.py` | `c1600/map/real_map.py` |
| `relations.py` | `c1600/systems/relations.py` |
| `residencia.py` | `c1600/systems/residencia.py` |
| `resources.py` | `c1600/sim/resources.py` |
| `run_record.py` | `c1600/server/run_record.py` |
| `spectate.py` | `c1600/server/spectate.py` |
| `town.py` | `c1600/systems/town.py` |
| `trade_policy.py` | `c1600/systems/trade_policy.py` |
| `world.py` | `c1600/systems/world.py` |
| `worldstate.py` | `c1600/sim/worldstate.py` |
| `agents/*.py` | `c1600/houses/*.py` |
| `buildings/*.py` | `c1600/buildings/*.py` |
| `cerebro/cerebro_cartagena.py`, `cerebro/house_memory.py` | `c1600/brain/` |
| `build_characters.py`, `build_tileset.py` | `tools/art/` |
| `python cerebro/cerebro_cartagena.py ...` | `python -m c1600.brain.cerebro_cartagena ...` |

## Phase 2 — after the MVP

- Step 2 of `FOUNDATION_PLAN.md` (the system registry) fills `c1600/systems/` one system at a time; saves become JSON.
- `play_server.py`'s page leaves the f-string for `static/` (done 2026-12-21: `static/game.html`); the player API becomes its own module under `server/`.
- The long documents split as `docs/README.md` proposes (for example `AGENTS_AND_WORLD.md`'s dated log).

## Known after the move (QA, 2026-12-05)

- ~~`runs/main.py --play` / `--live` import a `start_server` that never existed~~: fixed 2026-12-06; it hands over to the game server with its seed, port and scenario.
- `human-seat` and `society-s1` were ported to the package on 2026-12-06 (`land-human-seat`, `land-society-s1`).
