# c1600/systems: what each file holds

The domain modules the engine calls each turn. The rules that hold here are in `c1600/sim/CLAUDE.md`; what is built, open and next is in `docs/core/STATE.md`. Every file in this folder has its line below, and `tests/whole/test_state_pages.py` fails when one is missing or a line names a file that is gone: a new module gets its line in the same pull request. Switches are in `c1600/sim/config.py`.

| File | Holds |
|---|---|
| `abasto.py` | The obligado del abasto: the Cabildo auctions, for a term, the duty to supply the town with a staple (meat; water, with two prices) at no more than the price bid (E44, E60; `ABASTO_ON`, `ABASTO_WATER_ON`) |
| `agua.py` | The city's water: the year's rain, the cisterns (aljibes) and the water-carriers. Water is a good, not a gauge (E43; `WATER_ON`) |
| `cabildo.py` | The city council: seats, elections, motions, tasas, the Governor's veto (P3). Keeps a `DEFAULTS` table of its own |
| `cards.py` | Each house's public card (A29 (2)): what it makes, its works take and it holds, from its buildings, never cash or stock (A32); and the line it writes with SEEK, never checked against the books, each house's latest `BOOK_MAX_ENTRIES` kept. In the turn log as `cards`; not on the single-pass page (A31 (1)) |
| `censos.py` | The convent lends against a building, and auctions what it seizes (E41, E52; `CENSOS_ON`) |
| `character.py` | Who the head of a house is: two traits and one want |
| `encomienda.py` | The Indian towns round the city: their tasa in maize and casabe to the landed houses and the Crown that hold them, the doctrinero's stipend, the towns' own maize and casabe sold in the city (the takings spent there), and their people lost to fever and regained (E80; `ENCOMIENDA_ON`, `ENCOMIENDA_TASA`, `ENCOMIENDA_SURPLUS`) |
| `fiel.py` | The Fiel Ejecutor, the council's officer of the market: overcharges, inspections, the acta's bribe (E54-E58; `FIEL_ON`) |
| `fleet.py` | Fleets on the Caribbean map that shadow the cargo shipments, and the pirate attacks on them |
| `governor.py` | The NPC Governor: the treasury, the housing tiers (built when the royal depot has the materials, E27), and his spending. `health_check()` and `HealthReport` measure the *economy's* health, not illness. His **sanitation** spending (sewers, cisterns, physicians) sets the slum sickness's chance each turn, adds up to `GOV_SANITATION_LABOUR_BOOST` (0.20) to the labour pool, and slows slum decay (`DISEASE_RISK_*`, `SLUM_DECAY_*`). It is his lever alone: no house or player order touches it |
| `gremios.py` | Guilds of one trade: a floor price, a shared market, fined breaches |
| `intel.py` | What agents know of one another, what they sell, and whether it was true. Keeps a `DEFAULTS` table of its own |
| `laurels.py` | The four ledgers a house is remembered by (Caudal, Mando, Honra, Sombra), counted into `turn_log["laurels"]` |
| `market.py` | The single-city clearing market: offers, demand at each offer's price, prices |
| `messages.py` | What agents say to one another: offers, answers, words |
| `muralla.py` | The wall by auction (remate) and its repairs (`MURALLA_ENABLED`) |
| `needs.py` | What each class asks for, as needs: the town's demand since N6 (E40, E77, E78) |
| `obras.py` | The book of works: every building takes materials and time; wear and repair (`WEAR_ENABLED`) |
| `people.py` | The families behind the houses: once a year (`TURNS_PER_YEAR`) people age, may die, are born and come of age; succession; marriages; calidad. **Its own dice**, seeded from the world's seed (`rng`, and `lrng` for lineage), so drawing them never moves the economy's draws. The **death roll** is `MORTALITY_BY_AGE`, times `MORTALITY_FEVER_MULT` (3.0) when an event with "Fever" in its name is active on the year's tick (`engine._age_the_people`) |
| `petitions.py` | What houses ask of the Governor, scored against the order he gives |
| `politics.py` | Debts, gifts, cases before the Governor, and what he grants. Keeps a `DEFAULTS` table of its own |
| `prologo.py` | The prologue of 1585: its calendar and its news (N1, N2, N12, N13) |
| `relations.py` | What has passed between each pair of agents |
| `rescate.py` | The ransom of 1586: the same start for every house, and its debt (N3-N10; `START_1586_SAME_FOR_ALL`) |
| `residencia.py` | The Crown's audit of the Governor. Keeps a `DEFAULTS` table of its own |
| `retornos.py` | The fleet's return cargo: in port, its merchants buy export goods for the run home, paid from abroad (E70; `RETORNO_ON`) |
| `tiendas.py` | Shops: the well-off build them to rent as the town grows (E73; `TIENDAS_ON`) |
| `town.py` | Population, strata, demand, happiness, the labour pool, housing and slums. Holds the **slum sickness**'s state: `disease_outbreak_turns`, and `disease_penalty`, which takes `DISEASE_WORKER_PENALTY` (0.15) of the labour pool while an outbreak runs. The outbreak is drawn in the engine (step 10a-bis, `SimEngine._slums_and_sickness`), only above `SLUM_THRESHOLD_MED` (0.20) of the town in slums, for `DISEASE_DURATION_MIN` to `_MAX` turns. It kills no one: it takes hands away for a while |
| `trigo.py` | Wheat by sea: Sevilla's standing order of grain and flour lands with each fleet and is offered to the households first, the rest to the mill and the bakery (E80; `SEA_WHEAT_ON`); no farm grows grain while it is on (`grown_here`, S4) |
| `trade_policy.py` | Two dataclasses for the player's say over the outer policy levers (the Crown's) |
| `world.py` | The other cities: trade routes, external prices, arbitrage |
