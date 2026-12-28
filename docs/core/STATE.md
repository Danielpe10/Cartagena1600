# Core: the state of the simulation

*State page of the core area. Written 2026-12-21 from the documents and the code named below; nothing here was measured again for this page. Filled the same day with what the first session to start from it had to search for (the phase 3 trial, `docs/project/PARTITION_PLAN.md`). Update it when a change lands: `tests/whole/test_state_pages.py` fails when a switch in `config.py` is not named here.*

## What this area is

The core is the simulation: no view, no model. Its folders:

| Folder | Holds |
|---|---|
| `c1600/sim` | the engine (with seven base classes of `SimEngine` moved out of it: the sea trade, `sea_trade.py`; the printing and text log, `reporter.py`; the player's house, `player_steps.py`; the bodegas, `bodega_steps.py`; credit, `credit_steps.py`; the season's money, `income_steps.py`; the town's own turn, `town_steps.py`), `config.py`, the ledger, resources, events, saves (`worldstate.py`), the prologue's reset |
| `c1600/systems` | market, town, Governor, guilds, Cabildo, politics, intel, people, works, the wall, water, abasto, Fiel Ejecutor, censos, fleets, shops, return cargo; one line for each file in `c1600/systems/CLAUDE.md` |
| `c1600/houses` | rule-driven houses (`casa.py`), merchants, the player's house (`player.py`) |
| `c1600/buildings` | farm, mill, workshop, bodega, cistern (`aljibe.py`), the Governor's housing tiers |
| `c1600/orders` | every order, from an agent or the player (`agent_actions.py`, `player_gates.py`) |
| `tests/core` | this area's tests (`tests/README.md`) |

**The turn:** its named steps are in `c1600/sim/CLAUDE.md` (in short: hiring, production, pricing, market clearing, taxation). `engine.run_turn()` returns the `turn_log`, the contract for everything downstream.

**Rules that hold** (`c1600/sim/CLAUDE.md` and the root `CLAUDE.md`, unless another source is named):
- Config is the source of numbers. Read `c1600/sim/config.py` before adding a constant. Four modules keep defaults of their own, read through `config` first (`DEFAULTS` in `cabildo.py`, `politics.py`, `intel.py`, `residencia.py`).
- The engine orchestrates only; the logic lives in the domain modules. `tests/whole/test_guardrails.py` fails if `run_turn` grows: put a new step in a named method or a module.
- Every payment goes to a household stratum or a named outside account (`EXTERIOR`, `CORONA`, `CAMPO`) through `c1600/sim/ledger.py` (`ledger.household`, `ledger.outside`). Never a bare `gold -=` to nobody. Unexplained money stays under 1.0 a turn (ruling E9).
- Every order passes `c1600/orders`. The player's routes pass `player_gates.py` too (ruling A4).
- Every economy change gets an entry in `docs/core/ECONOMY_JOURNAL.md`, with a scorecard before and after.
- The golden run must not move by accident. A change that moves it on purpose: `python tools/golden.py --update "why"`, and commit the file.
- A new switch can be turned off, and off must give the previous build's run exactly (`docs/archive/HANDOFF_2026-12-10_economy.md` §2).
- State kept in a module goes into `worldstate._collect_module_state`. A new module needs `python tools/build_ontology.py`. Read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding a verb.
- `c16-qa` reviews a core branch before its pull request is marked ready (root `CLAUDE.md`; ruling C18).
- **Two clocks** (E13): a turn is a week of the market and a season of the calendar; a duration or a rate says which clock it runs on. A system with draws that must not move the economy's keeps its own dice, as `people.py` does (`c1600/sim/CLAUDE.md`).
- What a cast house should see fits the briefing's token budget: about 72 tokens were left on 2026-12-21 (`c1600/sim/CLAUDE.md`).
- A new line of work starts as a design page in `docs/core/`, named `<TOPIC>_DESIGN.md` with no date; `docs/core/NEEDS_DESIGN.md` is the model (status, questions for Daniel, sources). It goes into "Read for a task" when written, into "What is next" once Daniel has ruled.

## What is built

Switches are in `c1600/sim/config.py` unless named; each default below was read in the code on 2026-12-21. The golden run uses the 1600 start; the scorecard uses the 1586 start.

**On by default**

| System | Switch (default) | Described in |
|---|---|---|
| Demand judged at each offer's price (E7) | `DEMAND_AT_OFFER_PRICE` (True) | `docs/agents/AGENT_SYSTEM_DESIGN.md` §24 |
| Each class buys from its own purse (E39) | `CLASS_PURSES` (True) | `docs/archive/ECONOMY_REVIEW_2026-12-09.md` §9 |
| The needs are the town's demand (E40; on since N6, E77; the old tables and the switch retired, E78) | no switch; `NEEDS_FILL_ORDER`, `NEEDS_OTHER`, `OFFER_ELASTICITY` | `docs/core/NEEDS_DESIGN.md` |
| Staple works make 1.5 a hand (E37; the substitution chain beside it retired in N6, E78) | `STAPLE_LABOUR_MULT` | `docs/archive/ECONOMY_REVIEW_2026-12-09.md` §4-5 |
| Licences: the order `FOUND` (E38) | `LICENCES_ON` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-10 |
| Named money flows, open economy (E2) | no switch | `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md` |
| The situado through the treasury (E8) | `SITUADO_VIA_TREASURY` (True) | `docs/agents/AGENT_SYSTEM_DESIGN.md` §26 |
| Loans to houses in distress | `CREDIT_ENABLED` (True) | design document not checked |
| Debt book, favour, Cabildo, contraband, residencia | no switch found | `docs/core/POLITICS_DESIGN.md` |
| The Cabildo's brake on the poor's loaf (A27): casabe since E80, S3; bread before | `CABILDO_ABASTO_GOODS` (`("casabe",)`, default in `cabildo.py`) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-13; `docs/core/STAPLES_DESIGN.md` §9 |
| Guilds, petitions, letters | no switch found | `docs/agents/AGENT_SYSTEM_DESIGN.md` §21, §22 |
| Intel and lies | no switch found | `docs/core/INTEL_AND_LIES.md` |
| People, families, calidad (S0, S1) | no switch found | `docs/core/SOCIETY_FAITH_INQUISITION.md` §9-10 |
| Heads' traits and wants; the ledgers of deeds | no switch found | `docs/world/GAME_CONCEPT.md` §19 |
| Works (repair, rebuild) and wear | `WEAR_ENABLED` (True) | `docs/core/REBUILDING_SYSTEM.md`, `docs/core/CONSTRUCTION_ECONOMY_REVIEW.md` |
| The wall by auction | `MURALLA_ENABLED` (True) | `docs/core/CONSTRUCTION_ECONOMY_REVIEW.md` §5a |
| The fleet's people (E42) | no own switch; `FLEET_PEOPLE` (4,000) | `docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md` §2 |
| Water and cisterns (E43) | `WATER_ON`, `ALJIBE_GROWS` (True) | same plan, §3 |
| The abasto: meat, and water with two prices (E44, E60) | `ABASTO_ON`, `ABASTO_WATER_ON` (True) | same plan, §4 |
| The Fiel Ejecutor (E54-E58) | `FIEL_ON`, `FIEL_RESERVE_AT_TASA` (True) | same plan, §4 |
| The ships' water (E61) | `AGUADA_ON` (True) | same plan, §3 |
| Censos from the convent (E41, E52) | `CENSOS_ON` (True) | same plan, §5 |
| The owner's draw carries losses (E64) | `OWNER_DRAW_CARRIES_LOSSES` (True) | `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md` §5 |
| The Crown buys unsold gold dust (E65) | `CROWN_BUYS["gold_dust"]` (0.8) | same study, §7 |
| No ship, no trade (E66) | no switch; `MERCHANT_SHIP_REPLACE_COST` (300) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 |
| Idle hands go at once (E67) | `IDLE_HANDS_GO_AT_ONCE` (True) | same study, §6 |
| A processor or finisher makes what it sells: hands held to what leaves its store while stock (bodegas too) piles up (N6, 2026-12-21) | `STAFF_MAKE_WHAT_SELLS` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (N6) |
| A works grows when it sells all it offers, its kept shelf aside; the mill and the bakery may grow to 80 hands (E79) | `SOLD_OUT_SHELF_MIN` (2), `MAX_WORKERS_BY_GOOD` (flour, bread: 80) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (the staple works) |
| The estates and the bodegas: hiring counts the stock in store (E68), a bodega keeps what it seizes (E69), an owner's goods in its own bodega pay no storage | `FARM_COUNTS_STORED_STOCK`, `BODEGA_KEEPS_SEIZED`, `BODEGA_OWNER_STORAGE_EXEMPT` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (the estates) |
| The fleet's return cargo (E70) | `RETORNO_ON` (True) | same entry |
| Shops built to rent (E73) | `TIENDAS_ON` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (building demand) |
| The player's licence: a new building off the archetype's own trade pays the licence and needs the Governor's favour; gifts to the Governor (E83) | `PLAYER_LICENCE_ON` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-22 (the player's licence) |
| A model Governor's own say: while a model holds the office, FOUND and the player's new building file a licence request he grants or refuses; unanswered in 4 turns, the rule decides on favour; his briefing lists 3 requests and 3 houses he may revoke from (E83) | `LICENCE_REQUESTS_ON` (True), `LICENCE_REQUEST_TURNS` (4), `GOV_BRIEF_REQUESTS` (3), `GOV_BRIEF_CAUSES` (3) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-22 (the Governor's say) |
| Revocation for cause: REVOKE needs a conviction within 8 turns or a fine unpaid 6; a revoked building goes to the Crown's remate, which keeps the price; the rule-driven Governor revokes for a fine unpaid 6 turns (E83) | `CROWN_REVOKE_ON` (True), `REVOKE_CONVICTION_TURNS` (8), `REVOKE_DEBT_TURNS` (6) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-22 (revocation) |
| Rule houses found new works where a good stays dear: 6 turns dear, 12 before a trade again (E82) | `RULE_FOUND_ON` (True), `RULE_FOUND_TURNS` (6), `RULE_FOUND_COOLDOWN` (12) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-22 (idle money) |
| Maize, the poor's staple, from the encomiendas: a tasa to the holders and the Crown, the towns' own maize sold in the city, milpas that grow (E80, S1) | `ENCOMIENDA_ON` (True) | `docs/core/STAPLES_DESIGN.md` §8 |
| Wheat only by sea: Sevilla's standing order with each fleet, the households first (E80, S2) | `SEA_WHEAT_ON` (True) | `docs/core/STAPLES_DESIGN.md` §8 |
| Casabe, a third of the poor's starch: a yuca farm and a casabe-maker, part of the towns' tribute and surplus in casabe (E80, S3) | no own switch: the two houses in the roster; `ENCOMIENDA_TASA`, `ENCOMIENDA_SURPLUS` | `docs/core/STAPLES_DESIGN.md` §9 |
| A maker's input is served first: of a bid for a building material, what its buyer's standing works burn in one turn's run, less what it holds, comes before the equal bids, so the lime works gets its stone beside the works that wait on its lime (the stone review, 2026-12-28) | `INPUT_BID_FIRST` (True) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-28 (the stone review) |
| Storage decay (slower in a bodega) | `STORAGE_DECAY_ENABLED` (True) | design document not checked |
| The cotton farm's first sale pays no alcabala | `ALCABALA_EXEMPT_FIRST_SALE` (True) | design document not checked |
| The Crown's endowment shrinks with a small town | `CROWN_ENDOWMENT_SCALES_DOWN` (True) | design document not checked |

**On by default, older than the rulings.** Health, as the Governor-era code left it: four mechanics, none ruled on, none aware of the others. Their numbers are in `config.py`; what each file does is in `c1600/systems/CLAUDE.md`.

| System | Switch, numbers | Where |
|---|---|---|
| The slum sickness: only above 20% of the town in slums; its chance each turn falls with the Governor's sanitation (15% at none, 0.1% at the most); 3 to 8 turns, 15% of the labour pool away. No one dies of it | no switch; `DISEASE_RISK_*`, `DISEASE_DURATION_*`, `DISEASE_WORKER_PENALTY` | `engine._slums_and_sickness` (step 10a-bis, in `c1600/sim/town_steps.py`); `town.py` |
| Yellow fever: a world event (weight 0.05), and a fleet's landing may bring it (0.15, more with crowding); half the labour pool for 3 turns | no switch; `FLEET_FEVER_CHANCE` | `c1600/sim/events.py` |
| The Governor's sanitation: lowers the sickness's chance, up to 20% more labour, slower slum decay. His lever alone | no switch; `GOV_SANITATION_*`, `SLUM_DECAY_*` | `governor.py` |
| The families' deaths: a yearly roll by age, three times as likely while an event with "Fever" in its name is active | no switch; `MORTALITY_BY_AGE`, `MORTALITY_FEVER_MULT` | `people.py`; `engine._age_the_people` |

**Built, switched off**

| System | Switch (default) | Described in |
|---|---|---|
| Skill of the hands (open question O1) | `SKILLS_ENABLED` (False) | `docs/project/DECISIONS.md` O1 |
| The 1586 start by thirds (E23) | `START_1586_THIRDS` (False); set by `--start 1586` and by the scorecard | `docs/core/REBUILDING_SYSTEM.md` §3 |
| One purse and one ransom share for every house | `START_1586_SAME_FOR_ALL` (False) | `docs/world/PROLOGUE_1585.md` §6-7 |
| The prologue of 1585 (P1, P3) | `SimEngine(prologue=True)`; no host opens one (ruling N1) | `docs/world/PROLOGUE_1585.md` |

## What is open

| Problem or question | Where it is recorded |
|---|---|
| **Houses still fail, now few.** After E68-E74 (six seeds, 1586 start): 0.17 a seed at turn 100 and 0.33 at turn 200, merchants; by turn 300, 0.5 a seed (merchants and a bodega), and no tile, brick, lime or timber house. The tile works still loses money: its price does not pay its crew | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (building demand) |
| **Building demand, built (E72-E74).** Left for Daniel: the rates (wear, shops, wall repairs); whether the shops' purchases pay the alcabala; the shops escape a guild's floor (QA F7); the player's leftovers bought by no one (F8); the view counts the wall's stretches from config (F6) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (building demand); `docs/archive/reviews/2026-12/2026-12-21_c16-qa_building-demand.md` |
| **The estates and the bodegas, built (E68-E70).** Left for Daniel: the asking price for seized goods (0.9 of the market's); the fleet paying a seller's ask up to the ceiling, not the market's price (QA F6); seized goods nobody buys staying with the bodega's owner (F7); whether the game page shows the player its bodega stock | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (the estates); `docs/archive/reviews/2026-12/2026-12-21_c16-qa_estates-demand.md` |
| **The builder's readings, not yet ruled:** the dust's price, order and budget (E65); the ship's price and cargo already at sea (E66); a player's building with no head count set losing its idle hands (QA F4); whether `farm.decide_hiring` should see unsold stock (§8.3, not ruled) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21; `docs/archive/reviews/2026-12/2026-12-21_c16-qa_house-fixes.md` |
| **Stone after the fire.** On the 1586 start the works owe 42 turns of the one quarry's full output on turn 1 (518 stone and 176 lime, six seeds); the last razed building is rebuilt on turn 38 to 66. Stone's price never moves (2.12 against a ceiling of 4.4), so the quarry never opens a face. The lime works' stone is served first since 2026-12-28, which makes the lime and does not shorten the rebuilding. Left for Daniel: more stone or not, and by which lever (each ends with a smaller town, the wall taking the Crown's money sooner) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-28 (the stone review) |
| **Money stock grows.** Measured 2026-12-03 (seed 1700, 56 houses, no cast): `money_stock()` 78,388 at the start, 101,945 at turn 30, 151,291 at turn 100. The older balance bullets were not measured again | `docs/archive/BALANCE_DIAGNOSIS_2026-12.md` (the root `CLAUDE.md`'s "Open problems" until 2026-12-21); `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_money-stock.md` |
| **Two targets fail on every build, with no owner:** households' spending against what they ask (0.352 on 2026-12-21, target 0.6); hands at work against room (0.462, target 0.6) | `docs/core/ECONOMY_JOURNAL.md`, scoreboard and 2026-12-21 |
| **The middle class's money sits unspent** under class purses; the goods it wants are short | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-09; `docs/core/NEEDS_DESIGN.md` N4 |
| **Housing capacity.** The root `CLAUDE.md` called it a stub until 2026-12-21 (`docs/archive/BALANCE_DIAGNOSIS_2026-12.md`). In the code the Governor's housing tiers wait for timber, brick, stone, lime and tile in the royal depot, and are then built at once, not as a work (E27). Measured 2026-12-21 on the default roster (24 seeds, 150 turns, QA): unhoused on about 100 turns of 150; the Governor's tiers add about 6,500 places, the slum term that follows his sanitation about 11,000, and ruin takes about 4,000 | `docs/archive/BALANCE_DIAGNOSIS_2026-12.md`; `c1600/systems/governor.py`; `docs/project/DECISIONS.md` E21, E27 |
| **The needs are the town's demand** since N6 (E77); the old tables are retired (E78). The poor get 0.71 of their basic food since the staple works grow (E79, 24 seeds; 0.58 before), and the town ends about 800 to 900 smaller: the town's growth hangs on the Governor's chest at a sharp line (the slum term), left for the health design. The growth bar does not bind (the city reaches 25,000 on three seeds of six) | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-21 (N6; the staple works) |
| **Idle money:** the houses keep about 90% of the money with founding on (92% off); Daniel, 2026-12-22: left as the merchants' capital for now (E82). The rule's foundings bunch after the fire and repeat trades | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-22 (idle money) |
| **Licences:** the three pieces of E83 built 2026-12-22. The player can be neither fined nor convicted, so the player's buildings are never revoked; the estanco is not built | `docs/project/DECISIONS.md` E38, E83 |
| **Water:** the builder's defaults (one cistern a house; a player's cistern keeps the 25% draw) | `docs/project/DECISIONS.md` E49 |
| **Bread:** may a cast councillor move a cap on bread while the council's stands? | `docs/core/ECONOMY_JOURNAL.md`, 2026-12-14 |
| **Seed 123 grows more slowly** with water's abasto row; left untraced | `docs/project/DECISIONS.md` E62 |
| **Health.** No town health figure. Sickness takes hands for a while and kills no one in the town, which loses people only by emigration when happiness stays low; the families die by their own roll. A design (one health figure, named sicknesses; yellow fever likely 50 years early for 1600) waits for Daniel | branch `health-design` (its page `HEALTH_DESIGN.md`), not merged on 2026-12-21 |
| **One demography or two:** the town grows by a rule, the 39 families have births and deaths (E13's table, row 9, open) | `docs/core/UNITS_AND_TIME.md`, last table |
| **Other open questions:** O1 (skills), O15 (treasury surplus), O18 (does worth subtract debts?), O20, O21 (era dates); E12's table of units per good, not built | `docs/project/DECISIONS.md`, "Open, waiting for Daniel" |

## What is next

No one document orders all of these. Items 1 and 2 come from the newest journal entry; the rest keep the order of their own documents.

1. **Demand for building materials:** built 2026-12-21 (E72-E74: dwellings wear, shops, a longer wall with repairs). Left: the questions above.
2. **The plantations:** built 2026-12-21 (E68-E70: hiring sees the stock in the bodegas, a bodega keeps what it seizes, the fleet's return cargo). Left: the questions above.
3. **Needs, N6:** done 2026-12-21 (the switch on, E77; the old tables and the switch retired, E78). Left: the questions above (the poor's food and the growth bar; the works whose buyers come in bursts). 2026-12-22: most of the poor's short food was Holy Week counted as hunger; Holy Week now halts work, not eating (E81), and basic food met reads about 0.91 (journal, 2026-12-22).
4. **Left from the 2026-12-10 list:** grain, staples by sea, investment of idle profit. The tasa and the obligado on that list are built (`docs/archive/HANDOFF_2026-12-10_economy.md` §5). Started 2026-12-21: the staple works grow (E79). Grain probed and left as it is (Daniel: more grain fills the town but does not feed the poor more). Staples by sea became E80: wheat only by trade, maize and casabe for the poor (`docs/core/STAPLES_DESIGN.md`, steps S1-S4, built by 2026-12-22; the art and casabe as the ships' provision left for later; the river measured and not built, Sevilla's grain trimmed). Idle money done 2026-12-22: the rule houses found again (E82); the houses' share of the money left as it is. Left: the art for maize, yuca and casabe; casabe as the ships' provision.
5. **The licence pieces** (`docs/project/DECISIONS.md` E38, E83), all three built 2026-12-22, in Daniel's order: the player's licence (the fee and the favour, the archetype's own trade licensed, gifts to the Governor), revocation (for cause only, the building to the Crown's remate), and a model Governor's own say (licence requests he grants or refuses; the rule decides those he leaves). Left: the estanco (not in the first build, E38).
6. **Cut `run_turn` into named phases**, each a pure move proved by `tools/turn_fingerprint.py` (ruling C20): done 2026-12-21, `run_turn` is 91 lines, one call a step. Since 2026-12-22 groups of the steps move out of `engine.py` into base classes of `SimEngine`, a few a pull request (Daniel: "move groups out"): the sea trade (`sea_trade.py`) and the printing and text log (`reporter.py`) first, then the player's house (`player_steps.py`), the bodegas (`bodega_steps.py`), credit (`credit_steps.py`), the season's money (`income_steps.py`) and the town's own turn (`town_steps.py`). Done 2026-12-23: `engine.py` from 3,748 lines to 1,493, what is left the orchestration itself (`docs/project/PARTITION_PLAN.md`, phase 5).

## Read for a task

| If you work on | Read |
|---|---|
| Wheat by trade, maize and casabe for the poor (E80) | `docs/core/STAPLES_DESIGN.md` |
| Any change to the economy | `docs/core/ECONOMY_JOURNAL.md` (how to write an entry, the scoreboard, the last three entries) |
| Why houses fail | `docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md`, then the journal's 2026-12-21 entry |
| A money flow or a number in the economy | `docs/archive/ECON_REVIEW_FINDINGS_2026-12-01.md` |
| What households buy, substitutes, staples, licences | `docs/archive/ECONOMY_REVIEW_2026-12-09.md` |
| Needs | `docs/core/NEEDS_DESIGN.md` |
| The fleet's people, water, the abasto, the Fiel Ejecutor, censos | `docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md`; `docs/archive/HANDOFF_2026-12-17_abasto.md` (its traps) |
| Politics, favour, the Cabildo, debt | `docs/core/POLITICS_DESIGN.md` |
| Faith, the Holy Office, bondage | `docs/core/SOCIETY_FAITH_INQUISITION.md` |
| Spying, reports, lies | `docs/core/INTEL_AND_LIES.md` |
| Health, sickness, deaths | the four rows above; `c1600/systems/CLAUDE.md` (`town.py`, `governor.py`, `people.py`); `c1600/sim/CLAUDE.md` (`events.py`) |
| Works, rebuilding, construction goods, the wall | `docs/core/REBUILDING_SYSTEM.md`, `docs/core/CONSTRUCTION_ECONOMY_REVIEW.md` |
| What a turn, a worker or a unit stands for | `docs/core/UNITS_AND_TIME.md` |
| What Daniel has ruled, and what waits for him | `docs/project/DECISIONS.md` |
| Where a new file goes; the layers | `docs/project/STRUCTURE.md`, `docs/project/ARCHITECTURE.md` |

## Instruments

| Tool | Use it to |
|---|---|
| `python -m pytest tests/core -m "not slow"` | The quick check for core work. A core change runs all four suites in CI; `python tools/ci_areas.py` says which to run before a pull request (`tests/README.md`) |
| `python tools/golden.py` | Compare a fresh run with `tests/golden/rule_city.json`; `--update "why"` when the change is meant |
| `python tools/econ_scorecard.py --label <name> --write` | Score a change: six seeds, 200 turns, 1586 start, `cartagena_1600`, written to `scriptoutputs/eval_econ_<name>.md` (kept in git). `--set NAME=False` gives the baseline with a switch off |
| `python tools/econ_ledger.py [turns] [seed] [NAME=value]` | Trace every write to gold by call site; a site whose net is not zero makes or destroys money |
| `python tools/turn_fingerprint.py --write before` / `--compare before` | Prove a change to the engine is a pure move: every turn log and saved world of nine worlds hashed before and after (ruling C20) |
| `python tools/failure_probe.py --pin-rain` | Put each failure's money down to the function that moved it; `--pin-rain` gives two runs the same rains |
| `tools/water_probe.py`, `tools/censo_probe.py`, `tools/staples_probe.py` | Probes of one system each, named in the journal's entries |
| `c16-qa` | Review a core branch before its pull request is marked ready; hand it the claims to break. Who else to call: `docs/project/CREW.md` |
