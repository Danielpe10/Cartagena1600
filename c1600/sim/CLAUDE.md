# c1600/sim and the core area: rules for a coding session

Read `docs/core/STATE.md` first: what is built, open and next in the simulation. This file holds the rules and contracts that hold while you change code in `c1600/sim`, `c1600/systems`, `c1600/houses`, `c1600/buildings` and `c1600/orders`. Moved here from the root `CLAUDE.md` on 2026-12-21.

## Rules
- **Config is the source of truth** for numeric constants (`c1600/sim/config.py`). Never hardcode a number elsewhere; read config before adding one. Four systems keep a `DEFAULTS` table of their own, read through config: `cabildo.py`, `intel.py`, `politics.py`, `residencia.py`; a number of theirs is changed there.
- **The engine only orchestrates** (`c1600/sim/engine.py`). Business logic lives in domain modules. Check the turn order there before adding a side effect.
- **The turn** (`engine.run_turn`, about 90 lines since 2026-12-21: one call a step, each step a method right after it, in the same order and under the same numbers): the families' year (`_age_the_people`, start of the turn, once a year) → 0b the royal depot buys materials → 1 the Governor observes and acts → 2 a world event is drawn, 3 its modifiers → 4 the town regenerates → 5 the labour pool, 5b storage decay → 6-9 the houses' decisions, bodegas, merchants' imports → 10 the market clears (with the player's tick, supply contracts, the Crown's gold, cargo embarked, fleets and pirates, imports ordered) → 10 works (`obras.step`) → 10a happiness → 10a-bis slums, the slum sickness, sanitation decay → 10b the Governor's treasury → 11 wages and strata income, 11a-11f storage, bodega fees, reinvestment, credit, recovery → 12 bankruptcy, 12a re-spawn → 13 accounting, city growth and tier → 14 event durations tick → 15 snapshots and the turn log. Shorthand: hiring, production, pricing, market clearing, taxation.
- **Two clocks** (ruling E13): a turn is one week of the market and one season of the calendar. Flows (wages, yields, sales, spoilage, voyages, the situado, taxes) are a week's worth; the calendar (ages, deaths, births, offices, the residencia, interest, the town's growth) a season's. A duration or a death rate says which clock it runs on (`docs/core/UNITS_AND_TIME.md`).
- **Dice:** the engine's draws are `self.rng`, from the seed. A system that must not move them keeps its own `random.Random`, seeded from the world's seed, as `people.py` does; a new draw on `self.rng` moves every later draw and the golden run.
- **What a cast house is told** fits the briefing's budget (`BRIEFING_TOKEN_BUDGET` in `c1600/brain/cerebro_cartagena.py`; `tests/agents/test_briefing_bound.py`). On 2026-12-21 about 72 tokens were left: a core feature the agents should see takes its line's room from another, or asks Daniel to raise the budget.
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
| `c1600/sim/sea_trade.py` | The sea trade's steps (imports delivered, import orders, charters' cargo, merchants sailing, pirates): `SeaTradeSteps`, a base class of `SimEngine`, moved out of `engine.py` with its lines as they were |
| `c1600/sim/reporter.py` | What the engine prints when verbose, the final report and `export_txt`: `Reporter`, a base class of `SimEngine`, moved the same way |
| `c1600/sim/player_steps.py` | The player's house: buildings bought or asked for under licence, gifts, contracts, routes, ships (`PlayerSteps`, the same way) |
| `c1600/sim/bodega_steps.py` | The bodegas' deposits, withdrawals, headcounts and fees (`BodegaSteps`, the same way) |
| `c1600/sim/credit_steps.py` | Loans between houses, gold put back to work, dead chains begun again (`CreditSteps`, the same way) |
| `c1600/sim/income_steps.py` | The taxes into the treasury, the wages, the strata's income, the owners' draws (`IncomeSteps`, the same way) |
| `c1600/sim/town_steps.py` | The town's reserve, labour pool and rain; the slums and the slum sickness; the city's growth (`TownSteps`, the same way) |
| `c1600/sim/config.py` | All numeric constants |
| `c1600/sim/resources.py` | Goods, chains, `BASE_PRICES` |
| `c1600/sim/ledger.py` | Named money flows |
| `c1600/sim/worldstate.py` | Save and load a world: `sim.save(path)`, `SimEngine.load(path)` |
| `c1600/sim/events.py` | World events, drawn each turn from `EVENT_TABLE` (step 2), each with its modifiers and duration. `YELLOW_FEVER` halves the labour pool for 3 turns (weight 0.05); `fleet_fever`: a fleet's landing may start it (`FLEET_FEVER_CHANCE` 0.15, times one plus the slum index) |
| `c1600/sim/chronicle.py` | The city's chronicle, read from the turn log (`turn_log["chronicle"]`) |
| `c1600/sim/glossary.py` | Period terms and the guardrails on speech (S0) |
| `c1600/sim/prologue.py` | A season's opening: the prologue of 1585, then the reset to 1586 |
| `c1600/systems/` | Every file's line, the older mechanics too (the slum sickness, sanitation, the families' deaths): `c1600/systems/CLAUDE.md` |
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
