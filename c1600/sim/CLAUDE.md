# c1600/sim and the core area: rules for a coding session

Read `docs/core/STATE.md` first: what is built, open and next in the simulation. This file holds the rules and contracts that hold while you change code in `c1600/sim`, `c1600/systems`, `c1600/houses`, `c1600/buildings` and `c1600/orders`. Moved here from the root `CLAUDE.md` on 2026-12-21.

## Rules
- **Config is the source of truth** for numeric constants (`c1600/sim/config.py`). Never hardcode a number elsewhere; read config before adding one. Four systems keep a `DEFAULTS` table of their own, read through config: `cabildo.py`, `intel.py`, `politics.py`, `residencia.py`; a number of theirs is changed there.
- **The engine only orchestrates** (`c1600/sim/engine.py`). Business logic lives in domain modules. Check the turn order there before adding a side effect.
- Turn sequence: `hiring → production → pricing → market clearing → taxation`.
- **Every payment goes to someone:** a household stratum or a named outside account (`ledger.household` / `ledger.outside` in `c1600/sim/ledger.py`), never a bare `gold -=` to nobody. Outside accounts: `EXTERIOR`, `CORONA`, `CAMPO`. The ledger fills `turn_log["flows"]`.
- **Every order passes `c1600/orders`** (ruling A4): `agent_actions.py` for the agents, `player_gates.py` for the player.
- A production chain change in `c1600/sim/resources.py` must be reflected in `c1600/buildings/` and `c1600/sim/config.py`.
- State that lives in a module is saved only if `_collect_module_state` in `c1600/sim/worldstate.py` lists it: add any new one there.
- Era tags live in `c1600/sim/resources.py` (`GOOD_ERA_FROM`, `house_era`); they are not yet used to filter.
- A change to the economy gets an entry in `docs/core/ECONOMY_JOURNAL.md` with a scorecard: `python tools/econ_scorecard.py --label <name> --write`. Read the journal's last entries before changing the economy.
- A change that moves the golden run on purpose: `python tools/golden.py --update "why"`, and commit `tests/golden/rule_city.json`.

## The turn log is the contract
`turn_log` (returned by `engine.run_turn()`, appended to `engine.log`) is what everything downstream reads: the brain, the server, the views, the run record. Keys `turn, events, agent_actions, trades, market, town, governor, agents, world, fleets, …`. `market[good]` is a float price. Each agent dict carries `archetype, agent_type, gold, true_cash_flow, inventory, sold_last_turn, stm, buildings[…]`. A change to its shape can break the view: `tests/whole/test_view_drift.py` says so.

## Key files
| File | Role |
|------|------|
| `c1600/sim/engine.py` | Turn orchestrator |
| `c1600/sim/config.py` | All numeric constants |
| `c1600/sim/resources.py` | Goods, chains, `BASE_PRICES` |
| `c1600/sim/ledger.py` | Named money flows |
| `c1600/sim/worldstate.py` | Save and load a world: `sim.save(path)`, `SimEngine.load(path)` |
| `c1600/systems/market.py` / `town.py` / `governor.py` | Clearing and prices / population and tax / NPC governor |
| `c1600/systems/gremios.py` | Guilds of one trade: floor price, shared market, fined breaches (`docs/agents/AGENT_SYSTEM_DESIGN.md` §21) |
| `c1600/systems/petitions.py` | What houses ask of the Governor; scored against the order he gives (`docs/agents/AGENT_SYSTEM_DESIGN.md` §22) |
| `c1600/systems/character.py` / `laurels.py` | Each head's two traits and want; the ledgers of deeds (Mando, Honra, Sombra) counted for every house into `turn_log["laurels"]` (`docs/world/GAME_CONCEPT.md` §19) |
| `c1600/systems/messages.py` | Letters between agents: offers (guild, sale, purchase), answers, words (`docs/agents/AGENT_ARCHITECTURE_REVIEW.md` §8) |
| `c1600/systems/fleet.py` | Fleets on the Caribbean map, pirate risk |
| `c1600/houses/player.py` | `PlayerCasa`, archetypes, building catalogue, ships (its own rules: `c1600/houses/CLAUDE.md`) |
| `c1600/houses/`, `c1600/buildings/` | NPC houses and merchants; farm, mill, workshop, bodega, housing |
| `c1600/orders/agent_actions.py` | Applies the brain's orders through the player override hooks; expiry |

## Instruments
`python -m pytest tests/core -m "not slow"` (the quick check); `tools/golden.py` (the golden run); `python tools/econ_ledger.py` (call-site money tracer); `tools/econ_scorecard.py`; `tools/failure_probe.py` (why a house fails). A core change runs all four test suites in CI (ruling C17) and needs a `c16-qa` review before the pull request is marked ready.
