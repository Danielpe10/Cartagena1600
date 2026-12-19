# Economy review — findings, session 2 (2026-12-01)

Follows `WORKSTREAM_ECONOMY_REVIEW.md`. No simulation code was changed. New file: `tools/econ_ledger.py`.
All numbers: seed 1700, default roster (56 houses), unless stated. Experiments ran on a patched copy outside the repo.

## 1. The instrument

`python tools/econ_ledger.py [turns] [seed] [CONFIG=value ...]` traces every write to `agent.gold`,
`governor.treasury`, `governor.housing_build_fund` and `town.strata_gold` and attributes it to the
`file:function:line` that made it. Net of all sites equals the change in the money stock (checked: −35,173 over 30 turns
both ways), so nothing is unexplained at the level of call sites.

## 2. Corrections to the brief's diagnosis

The brief's "where the money goes" table missed the three largest flows.

| Flow, 30 turns | PoE | In the brief? |
|---|---|---|
| Idle-gold levy, houses → treasury (`c1600/sim/engine.py` ~2437-2447, `_IDLE_MULT`/`_IDLE_RATE` hard-coded) | 23,522 | No |
| Governor "stimulus food" (`c1600/systems/governor.py:734`) — destroyed | 18,987 | No |
| Storage costs (`c1600/houses/base.py:204`) — destroyed | 16,027 | No |
| Merchants' export purchases from `MERCADO` (`c1600/systems/market.py:507`) — destroyed | 12,351 | Yes (10,797) |
| Governor budget lines (`c1600/systems/governor.py:595`) — destroyed | 8,514 | Yes (as ~8,700, described as the whole of Governor spending) |
| Stratum overflow → treasury (`c1600/sim/engine.py:2345`) | 8,264 | Yes |

Governor outflow is ~917 PoE/turn, not ~290. The pipeline is: levy sweeps house gold into the treasury, the treasury burns it.

Money is also *created* in places the brief did not list:

| Source, 30 turns | PoE |
|---|---|
| High stratum receives 25% of house profits; houses are not debited (`town.allocate_strata_income`) | ~11,250 |
| Exports delivered abroad (`merchant._deliver`) — a genuine external inflow | 16,221 |
| Import resale value credited to the consignee when cargo is *posted*, sold or not (`c1600/sim/engine.py:2003`, `_deliver_pending_imports:844`) | 5,778 |
| Subsistence floor + Crown endowment to strata | ~4,800 |

## 3. Bugs (reproduced; safe to fix without a design decision)

| # | Where | What | Evidence |
|---|---|---|---|
| B1 | `c1600/systems/market.py` Stage 2.5 (470-520) | Merchants pay for export cargo but **no seller is paid and no seller inventory is reduced**. Goods are conjured; money vanishes. Producers never see export demand, which is the natural outlet for the glut. | 12,351 PoE debited from merchants in 30 turns, no matching credit |
| B2 | `market._fill_consumer_demand` (~820) | `offer.quantity` is never reduced after a consumer fill, so `_merchant_surplus` counts goods already sold. | read |
| B3 | `c1600/systems/governor.py:726-734` | Stimulus food charges 10% of the *whole treasury* for at most 25 grain + 12 bread (~200 PoE of goods). | 18,987 PoE in 30 turns |
| B4 | `c1600/systems/market.py:735/740` | B2B alcabala charged twice (buyer pays cost+tax, seller gets cost−tax), credited once. | buyers −19,048, sellers +17,986, tax ≈ 531 |
| B5 | `c1600/sim/engine.py` (`import random as _rnd`; `random.random()` in disease) | Global RNG: same seed gives different runs. | 3 runs of 40 turns: 6 / 7 / 8 bankrupt |
| B6 | `c1600/sim/engine.py` `_wages_paid` | Poor income is computed from head-count × `WORKER_UPKEEP`, not from gold actually paid. | read |
| B7 | `c1600/houses/casa.py:382` | Buildings' `production_this_turn` is cleared in `end_turn_accounting`, before `snapshot()`. Confirms the brief's note. | read |
| B8 | `market._fill_consumer_demand` | One pooled budget for all strata, spent in dict order of goods; strata are debited pro-rata to balance, not by who bought. Strata do not constrain purchases. | read |
| B9 | `server.py` | Imported nowhere. Dead. | grep |

## 4. Experiments (100 turns)

| Variant | Town spend/turn @30 | Workers @100 | Bankrupt @100 | Happiness @100 | Pop @100 | Money stock @100 |
|---|---|---|---|---|---|---|
| Today | ~770 | 159 | 21 | 0.46 | 7,837 | 25,027 |
| B1-B5 fixed | — | 259 | 13 | 0.42 | 8,876 | 83,204 |
| + Governor spend, storage, overheads paid to households | — | 261 | 16 | 0.44 | 9,996 | 152,448 |
| + savings caps 20,000 / 10,000 / 15,000 | 4,176 | 557 | 10 | 0.63 | 17,898 | 257,121 |
| + idle levy off | 4,161 | 552 | 6 | 0.67 | 19,532 | — |

Seeds 1701 and 1702 with the fourth variant: 10 bankrupt, 527-535 workers, happiness 0.59-0.75 (today: 22-24 bankrupt, ~146 workers).

Readings:
- The savings caps are the binding constraint. Until they go, anything routed to households overflows into the treasury.
- After the fixes the problem flips: the treasury hoards (~188,000 by turn 100) and the money stock triples. Income ~2,000/turn against spending capped near 290.
- The houses still bankrupt are the same on every seed: gold chain (Minas del Chocó, Casa de Moneda, Real Casa de la Moneda), indigo, quina extract, and the integrated tobacco/cacao/rum houses. They sell to nobody local.

## 5. Recommended shape of the fix

One function for every movement of money, `pay(src, dst, amount, label)`, with two explicit outside accounts: `EXTERIOR` (abroad) and `CORONA` (Spain). Then conservation is a one-line test, and the scenario decides how large the outside flows are.

## 6. Period check — is this 1600?

Institutions are c. 1600-1650; several goods and the demand model are 1750-1810.

| Fits c. 1600 | Later, or not Cartagena |
|---|---|
| Alcabala and almojarifazgo, the flota event, Portobelo fair, Flemish/Genoese/Portuguese merchants, Inquisition, yellow fever | Rum as a distilled trade good (mid-17th c. onward) |
| Imports: wine, fine linen, paper, iron and tools from Spain | Rolled cigars as a manufactured export (18th-19th c.) |
| Wheat flour from the interior, maize, fish, cattle, hides | Quina extract (bark trade late 18th c.) and New Granada indigo (18th c.) |
| Gold from the interior passing through; cacao and tobacco leaf beginning | A mint in Cartagena (1620s) and Chocó gold (late 17th c.) |
| Population ~8,000 | Port Royal as English (1655); Havana as sugar entrepôt (after 1760) |
| | "Compañía Real" chartered houses (18th c.) |
| | Private ships sailing at will to Sevilla, Veracruz, Lima (outside the fleet system until the 18th c.) |
| | Cartagena as a cloth-manufacturing hub; iron ore from the Andes |
| | Population cap 25,000 (c. 1800 scale) |

The demand model (wage-earning households in three strata driving sales) describes a late-colonial town. In 1600 the port lived on outside money: the galleons and the Portobelo fair, the slave trade (Cartagena was the main licensed entry port), the garrison and fortification budget. Enslaved labour, a large share of the workforce, earned no wage.

## 7. Decisions for Daniel

1. Era: keep one blended setting, or tag goods/buildings/ports by era and ship two scenarios (c. 1600 "Llave de las Indias", c. 1790 "Comercio Libre").
2. Open or closed economy: the brief's target "total money within ±10%" assumes closed. A port wants named outside flows instead.
3. What the treasury does with a surplus: spend into the city, or remit to Spain with the fleet.
4. What a turn is. Loan comments imply a week; population growth of 2%/turn then means the city doubles in under a year.
5. Whether the idle-gold levy stays.

---

# Session 3 (2026-12-01) — decisions and first fixes

## Decisions (Daniel)

| # | Question | Decision |
|---|---|---|
| 1 | Era | Era-tagged content; scenarios pick an era. |
| 2 | Economy | Open, with named outside flows. The "total money ±10%" target is replaced by: every outside flow is named, and unexplained movement is 0. |
| 3 | Treasury surplus | Left as is for now. |
| 4 | What a turn is | Undecided. Keep the code time-agnostic: no new constant or comment may assume a week, month or year. |
| 5 | Idle-gold levy | Open. Constants moved to `c1600/sim/config.py` (`IDLE_GOLD_LEVY_*`), values unchanged. |

## Applied (pure bugs, working tree, not committed)

| Bug | File | Change |
|---|---|---|
| B1 | `c1600/systems/market.py` Stage 2.5 | Merchants buy export cargo from real sell orders; the seller is paid and gives up the goods. |
| B2 | `c1600/systems/market.py` consumer fill | A filled sell order is reduced by the quantity sold. |
| B3 | `c1600/systems/governor.py` | Stimulus food charges the cost of the food added, not 10% of the treasury. |
| B4 | `c1600/systems/market.py` B2B settle | Alcabala charged once (seller receives the full price). |
| B5 | `c1600/sim/engine.py` | Agent shuffle and disease rolls use `self.rng`. Same seed, same run. |
| B7 | `c1600/houses/casa.py` | Building `production_this_turn` survives to the snapshot; cleared at the start of the next `decide_turn`. |

Not applied: B6 (wages by head-count), B8 (pooled household budget), B9 (`server.py` removal) — B6 and B8 belong with the outside-flow work; B9 needs file deletion.

`tests/whole/test_sim.py`: 7 tests, ~9 s. Determinism, 60-turn smoke on three seeds, turn-log contract, no goods conjured in clearing, buildings report production. Three of them fail on the pre-fix code.

## New baseline (100 turns, bug fixes only)

| Seed | Bankrupt (was) | Workers (was) | Happiness | Town spend/turn @100 | Treasury @100 |
|---|---|---|---|---|---|
| 1700 | 13 (21) | 259 (159) | 0.42 | 1,046 | 53,162 |
| 1701 | 16 (24) | 199 (148) | 0.51 | 1,045 | 57,412 |
| 1702 | 14 (22) | 229 (144) | 0.48 | 929 | 51,999 |

Household spending is still pinned near 1,000-1,300 PoE/turn by the savings caps, and the treasury now accumulates instead of burning.

## Proposal A — outside flows (needs sign-off before code)

A `ledger.pay(src, dst, amount, label)` used for every transfer, with three accounts that are not houses:

| Account | Money in to the city | Money out of the city |
|---|---|---|
| `EXTERIOR` (foreign ports) | Export sales | Import purchases by houses and households |
| `CORONA` (Spain) | Garrison/endowment payments to strata | (remittance of treasury surplus — decision 3, parked) |
| `CAMPO` (hinterland and informal economy) | — | Purchases from the town reserve (`ENDOWMENT`/`STOCK`), subsistence income |

Inside the city, to be confirmed line by line:

| Today | Proposed recipient |
|---|---|
| Governor guards, patrols, escort | middle stratum (soldiers) |
| Governor sanitation, housing works | poor stratum (labourers) |
| Storage costs, building overheads | poor stratum (porters, watchmen) |
| Wages | actual gold paid; mill and workshop wages to middle |
| Elite 25% profit share | debited from the house that earned it |
| Import resale | credited to the consignee when households buy, not when cargo is posted |
| Savings caps | removed as a skim; overflow stays with the stratum |

## Proposal B — era tags (needs sign-off before code)

One field per good, building type and port: `era_from` (earliest scenario that includes it).

| Tag | Goods | Ports and houses |
|---|---|---|
| `1600` | grain, flour, bread, livestock, cured_meat, sausages, fresh/salted/smoked fish, raw_cotton, cloth, clothing, sugar_cane, molasses, tobacco_leaf, cured_tobacco, cacao_beans, cacao_paste, chocolate, gold_dust, gold_bar, timber, brick, clay, fine_linen, wine_cask, paper_bundle, tools and iron_ingots as imports | Portobelo, Havana (fleet port), Maracaibo; Flemish, Genoese, Sevillian merchant houses |
| `1650` | rum, gold_coin (mint), local iron working | Port Royal |
| `1780` | cigars, raw_indigo, indigo_cake, indigo_dye, quinine_bark, dried_quina, quina_extract | free dispatch to Sevilla, Veracruz, Lima; "Compañía Real" houses; Havana as sugar market |

Dates are from general knowledge and should be checked before they ship.

---

# Session 4 (2026-12-01) — outside flows, levy off, era tags

Decisions: idle-gold levy **off**; Proposal A **approved**; Proposal B **approved** (tags only, nothing removed).

## What was built

- `c1600/sim/ledger.py` — three outside accounts (`EXTERIOR`, `CORONA`, `CAMPO`) and one path for household income. The engine owns a `Ledger`; `turn_log["flows"]` now carries `outside`, `households`, `net_outside`, `money_stock`, `unexplained`.
- Who gets paid lives in `c1600/sim/config.py`: `WAGE_STRATUM_BY_BUILDING`, `PAY_STRATUM`.
- Savings caps no longer skim. `STRATA_SAVINGS_CAP_*` are now reference levels (20,000 / 10,000 / 15,000) used only for the demand boost and promotion trigger.
- `IDLE_GOLD_LEVY_RATE = 0.0`.
- Owner households' 25% profit share is debited from the house, and profit is the gold actually gained in the turn.
- Imports are consigned: the importer is paid as households buy; unsold cargo goes to the importer's stockroom. The up-front credit (and, on the charter path, a second payment at sale) is gone.
- Governor: soldiers and labourers are paid; if the treasury is short, everyone is paid pro rata (the shortfall used to be minted).
- Era tags in `c1600/sim/resources.py`: `ERAS`, `GOOD_ERA_FROM`, `PORT_ERA_FROM`, `HOUSE_ERA_OVERRIDES`, helpers `good_era`, `goods_in_era`, `chain_era`, `house_era`. Each casa snapshot has `era_from`. Scenarios have an `era` key (`None` = blended). **No roster, port or good is filtered yet.**

Calls made beyond the approved table (easy to reverse, all in `c1600/sim/config.py` or one line):

| Payment | Recipient |
|---|---|
| Capital investment, bodega expansion, ship purchase | middle (masons, carpenters, shipwrights) |
| Merchant crew and crew hire / merchant office | poor / middle |
| Land purchase, event losses, pirate ransom, cargo insurance | `CORONA` / `EXTERIOR` |
| Respawned house's starting capital | from `EXTERIOR` ("new investor capital") |
| `BODEGA_OWNER_STORAGE_EXEMPT = True`, `BODEGA_UPGRADE_MIN_RESERVE = 400` | Both bodega houses went bankrupt once imports stopped being paid twice; these two keep them alive. |

## Result (100 turns, no player)

| Seed | Bankrupt | of which 1600-era houses | Workers | Happiness | Household spend/turn | Population | Houses' gold |
|---|---|---|---|---|---|---|---|
| 1700 | 14 | 1 of 23 | 339 | 0.54 | 1,618 | 13,450 | 99,106 |
| 1701 | 14 | 1 of 23 | 357 | 0.75 | 1,689 | 12,488 | 100,328 |
| 1702 | 12 | 1 of 23 | 394 | 0.63 | 2,271 | 13,252 | 101,443 |

Against the session-3 baseline (bug fixes only): bankruptcies about the same (13-16), workers up from 199-259, household spending up from ~1,000, happiness up from 0.42-0.51, houses' gold up from ~25,000, the city grows.

Seed 1700 outside flows over 100 turns (earlier build of this session, same order of magnitude): exports +56,510; subsistence +16,419; Crown +3,000; reserve stock −19,511; imports −6,204; event losses −6,257; land −2,320; insurance −1,176.

Unexplained money: at most ~4 PoE in any turn, 4-13 PoE summed over 100 turns (rounding plus one small leak near turn 39, not yet traced).

## Readings

- **Bankruptcy is now an era story.** Of 23 houses tagged 1600, one fails. The other 11-13 failures are among the 28 houses tagged 1650 or 1780 (gold coin, indigo, quina, cigars, the "Real" companies).
- **Money now pools in the houses.** Exports bring ~565 PoE/turn in; houses hold ~100,000 and households ~2,000. Household spending equals household income (~1,700-2,300/turn) and is still under half of what the city wants (~4,760). The lever is how much of house wealth reaches people: wage level, profit share, or hiring.
- The session-2 experiment looked better (10 bankrupt, ~550 workers) because it still included the import double payment and the undebited profit share — about 2,900 PoE/turn of created money.

## Open

1. Wire the `era` key: filter roster, stock goods, ports and events for a 1600 scenario.
2. B8: households still buy from one pooled budget in list order.
3. Demand side: wage level / profit share / what the houses do with idle gold.
4. Treasury surplus (parked) — the treasury is now small (~900-6,600), so this is no longer urgent.
5. Trace the residual leak near turn 39.
6. `server.py` is dead; remove.

---

# Session 5 (2026-12-01) — era key wired; first 1600 run

`python -c "from engine import SimEngine; SimEngine(scenario='cartagena_1600')"` — the default city with `era=1600`.

What the key does (`engine.__init__`, `c1600/sim/resources.py`):
- Houses whose buildings make a later good are not spawned (56 → 37). A building's era is the era its output is first made locally (`building_era`), so a molasses mill stays and a rum distillery goes.
- Later goods are not demanded by households, not held in the town reserve, not stocked or imported.
- Tools are import-only before 1650: the smithy and foundry are dropped and the bodegas stock tools from Portobelo.
- Not wired yet: the player's export-port list in `c1600/server/play_server.py`, world events, and `Port Royal` (NPC merchants only sail the three 1600 routes already).

## 1600 scenario, 100 turns

| Seed | Houses | Bankrupt | Workers | Happiness | Household spend/turn | Exports | Imports |
|---|---|---|---|---|---|---|---|
| 1700 | 37 | 2 | 355 | 0.68 | 2,033 | 80,217 | 28,634 |
| 1701 | 37 | 5 | 322 | 0.64 | 1,582 | 58,172 | 24,531 |
| 1702 | 37 | 4 | 332 | 0.65 | 1,570 | 68,704 | 25,844 |

Against the brief's targets: bankruptcies (≤5) and happiness (≥0.55) pass. Employment (~42% of building capacity, target 60%) and household budget ÷ want (~0.27, target 0.6) fail.

## Are the flows sensible? (seed 1700, per turn, 1600 scenario)

| Flow | PoE/turn | Verdict |
|---|---|---|
| Exports in | ~800 | Right direction and the largest flow, as a port should be. |
| Imports out | ~285 | Plausible. Trade surplus ~+500/turn has no offsetting drain (remittance is parked), so money accumulates in houses. |
| Wages to all workers | ~480 | Too small. 355 employed of a labour pool of ~4,500. |
| House profits to owner households | ~585 | Larger than the whole wage bill: the city's demand is mostly the elite's. |
| Storage paid to porters | ~145 | About equal to all farm wages; an artefact of storage rates, not a designed flow. |
| Hinterland: subsistence in / reserve purchases out | +155 / −205 | Roughly a wash. Fine. |
| Crown endowment | 30 | Token. A garrison town's main outside income is nearly absent. |
| Governor pay to soldiers and works | ~130 | Small; treasury is small. |

Root issue for the demand side: a worker costs 1.5 PoE per turn while bread is 14 and clothing 40. Households want ~6,400 PoE of goods per turn at base prices and earn ~2,000. Clothing shows 1,500 PoE of unmet demand while its price sits at the floor — people cannot pay, there is no shortage.

---

# Session 6 (2026-12-01) — wage-versus-prices tests (in memory, nothing changed)

Scenario `cartagena_1600`, 100 turns, mean of seeds 1700/1701/1702. "Fill" = share of what households want (valued at base prices) that they actually get, averaged over the last 20 turns.

| Variant | Fill | Bankrupt (per seed) | Workers | Happiness | Household spend/turn | Wage bill/turn | Houses' gold |
|---|---|---|---|---|---|---|---|
| Today | 0.47 | 3.7 (2/5/4) | 336 | 0.66 | 1,832 | 542 | 79k |
| All wages ×2 | 0.47 | 6.0 (5/7/6) | 306 | 0.60 | 1,998 | 969 | 64k |
| All wages ×3 | — | 11.7 (14/9/12) | 250 | 0.55 | 1,857 | 1,106 | 49k |
| Mill and workshop wages ×3 | 0.52 | 7.3 (8/7/7) | 298 | 0.69 | 2,088 | 1,023 | 54k |
| Mill and workshop wages ×5 | — | 10.7 (10/11/11) | 237 | 0.58 | 2,076 | 1,149 | 31k |
| Profit share 50% (from 25%) | — | 9.3 (10/8/10) | 262 | 0.57 | 1,325 | 423 | 38k |
| Mill and workshop capacity ×2 | 0.48 | 3.3 (2/4/4) | 409 | 0.67 | 1,950 | 654 | 78k |
| Crown pay 300/turn (from 30) | 0.53 | 3.0 (2/4/3) | 386 | 0.65 | 2,291 | 631 | 90k |
| Crown pay 600/turn | 0.57 | 2.7 (2/3/3) | 486 | 0.69 | 2,978 | 776 | 87k |
| Crown pay 1,000/turn | 0.66 | 1.7 (1/2/2) | 498 | 0.70 | 3,572 | 775 | 90k |
| Crown 600 + capacity ×2 | 0.59 | 3.3 (3/3/4) | 520 | 0.72 | 3,052 | 837 | 94k |
| Artisan wages ×2 + Crown 300 | 0.59 | 5.7 (6/5/6) | 373 | 0.66 | 2,634 | 1,054 | 65k |
| Artisan wages ×2 + Crown 600 | 0.66 | 5.7 (6/6/5) | 361 | 0.68 | 3,254 | 1,022 | 65k |
| Artisan wages ×3 + Crown 300 | 0.63 | 6.7 (6/7/7) | 324 | 0.70 | 2,866 | 1,222 | 55k |

Crown pay was split poor / middle / high as 1 : 1.5 : 0.5. "—" = fill not measured in that batch.

## Readings

- **Raising wages does not raise demand much.** The wage bill doubles and household spending moves ~10%, because the houses' profits, and so the owners' 25% share, fall by nearly as much. Bankruptcies double.
- **Raising the profit share is the worst lever.** Elite money buys imports, which leave the city.
- **Outside money is the clean lever.** Crown pay of 600/turn lifts fill from 0.47 to 0.57 and workers from 336 to 486 with fewer bankruptcies. It is also the period's real engine (garrison and fortification pay).
- **The city is in a low-level balance, not leaking.** Households spend what they earn (~1,800); houses neither gain nor lose on flows and sit on a static ~79k.

## Corrections and side findings

- Session 5 said employment was ~42% of capacity. That counted each large hacienda's ceiling of 90 workers; they use about one per field. Mills are at 140 of 166 and workshops at 118 of 118. Real jobs are ~470 and ~75% are filled. The binding fact is that the city has jobs for under a tenth of its ~4,500 labour pool.
- The houses that fail in the 1600 scenario are orphans of the era filter: tobacco curers and molasses mills whose only buyers (cigar and rum makers) were dropped, and the gold mine. In 1600 cured tobacco and molasses/panela were consumer goods; `Town.consumer_demand` hard-codes the goods households buy, so adding them is a code change, not a config change.
- Labour share differs hugely by building: a 40-worker clothing workshop pays 60 PoE in wages for ~1,500 PoE of output (4%); a 27-worker cotton hacienda pays 40 PoE for ~90 PoE of output (44%). Any uniform wage rise hits farms first.

---

# Session 7 (2026-12-01) — Crown pay 600, era stand-in demand, two leaks closed

Applied:
- `CROWN_ENDOWMENT_POOR / MIDDLE / HIGH` = 200 / 300 / 100 (was 15 / 10 / 5). With `CROWN_ENDOWMENT_SCALES_DOWN`, a town below `DEMAND_SCALE_POP` gets a proportional share (frontier: ~49/turn, was 30); it never scales up.
- `config.ERA_STANDIN_DEMAND`: when a scenario's era lacks rum, households buy molasses; when it lacks cigars, cured tobacco. Blended game unchanged.
- `governor.fund_treasury`: the paperwork bonus on tax is now a named `CORONA` flow. This was the residual leak noted in session 4.
- `c1600/buildings/bodega.py collect_fees`: a defaulting tenant with negative gold was reset to zero, wiping the debt and creating money. Fixed.
- Test for unnamed money tightened to under 1 PoE in any turn and under 5 over 60 turns. 13 tests green.

## Result, 100 turns

| Scenario | Seed | Bankrupt | Workers | Happiness | Household spend/turn | Unnamed money, total |
|---|---|---|---|---|---|---|
| `cartagena_1600` (37 houses) | 1700 | 1 | 422 | 0.62 | 2,776 | 1 |
| | 1701 | 3 | 395 | 0.68 | 2,783 | 0 |
| | 1702 | 1 | 436 | 0.68 | 2,739 | 0 |
| blended default (56 houses) | 1700 | 11 | 386 | 0.66 | 2,644 | 0 |
| | 1701 | 11 | 400 | 0.63 | 2,524 | 0 |
| | 1702 | 13 | 405 | 0.56 | 2,582 | 0 |

1600 scenario before this session: 2-5 bankrupt, 322-355 workers, spend 1,570-2,033. Share of household wants met (last 20 turns, three-seed mean) is 0.51; the basket now includes molasses and cured tobacco, so it is not directly comparable with the 0.47 measured before.

## Open

1. `Minas del Chocó` fails on every 1600 seed: gold dust has no buyer once the smelter and mint are dropped, and the export price is below the local one. Needs a Crown or export outlet (and "Casa de Moneda", which smelts bars, is arguably a 1600 `casa de fundición`).
2. On seed 1701 one molasses mill and one tobacco curer still fail: two producers each may be one too many for the stand-in demand.
3. Prices at the ceiling rose (about 3 goods): imports are now short of demand.
4. B8 pooled household budget; ontology file (brief §8b); player-facing port list; treasury surplus.

---

# Session 8 (2026-12-01) — the Crown buys gold; one ontology file

## Gold

- `market.crown_purchases` (called by the engine after clearing): the Crown buys smelted gold that houses still hold, neediest seller first, at base price, up to `config.CROWN_GOLD_BUDGET_PER_TURN` (500 PoE; in practice 2 bars = 350 PoE/turn). Goods bought: `config.CROWN_BUYS` (`gold_bar`, `gold_coin`). Dust is not bought: it must pass through the smelter. The money is a named `CORONA` inflow; the trade is logged with buyer `CORONA`.
- "Casa de Moneda" (smelts dust into bars) is no longer tagged 1650; only the coin mint is. The 1600 scenario has 38 houses.
- The royal fifth is not modelled.

## Result, `cartagena_1600`, 100 turns

| Seed | Bankrupt of 38 | Workers | Happiness | Household spend/turn |
|---|---|---|---|---|
| 1700 | 0 | 470 | 0.65 | 3,046 |
| 1701 | 0 | 562 | 0.58 | 3,426 |
| 1702 | 0 | 529 | 0.63 | 3,212 |

Blended default: 11 / 11 / 8 bankrupt of 56 (was 11 / 11 / 13).

Seed 1700 outside flows over 100 turns: Crown pay +60,000; exports +62,131; gold +35,000; subsistence +17,456; imports −55,389; town-reserve purchases −23,144; event losses, ransoms, insurance −12,373; land −3,520.

Notes: molasses and cured tobacco now sit at their price ceiling (stand-in demand exceeds what two small mills each can make). The mine still holds ~310 dust it cannot sell faster than the smelter takes it. The treasury reaches ~14,000 (the Governor raises the alcabala to 12% as the city prospers). In the blended game the coin mint still fails: the Crown's budget is spent on bars first.

## Ontology (brief §8b)

- `tools/build_ontology.py` writes `studio/ontology.json` from the code: eras, goods (UI name, spoken name, base price, chain, stage, era), chains, building kinds, archetypes, strata, outside accounts, who gets paid, trade parties, ports, order verbs, moods, zones, errands, scenarios. Each section names the file that defines it.
- `--check` and a test fail when the file is stale or when the lists disagree (goods without a name, an archetype without persona or sprite, sprite kinds missing from `characters.json`, parser verbs vs prompt verbs, building kinds in `studio/world.json` unknown to the simulation).
- Label policy: `label_es` = the game UI's name (`play_server.GOOD_NAMES`); `spoken_es` = the agent brain's short form. `c1600/server/export_html.py` still has four tables of its own with different wording; not touched.
- The one real gap found was fixed: the "Indigo Specialist" preset had no persona or sprite kind.

# 2026-12-03 — construction goods: piedra, cal, teja (branch `construction-goods`)

- Step 2 of `CONSTRUCTION_ECONOMY_REVIEW.md` (art-ashes branch): `STONE_CHAIN` (piedra 2.0 → cal 8.0, 2:1) and `TILE_CHAIN` (clay → teja 5.0, 2:1), era 1600; Cantera de Tierrabomba, Calera de la Bahía, Tejar de Turbaco; Governor housing tiers also draw teja / cal / piedra (`config.GOV_HOUSING_MATERIAL_COSTS`).
- Found: `DEFAULT_COMPANIES` was 49 while the roster held 54, so the timber and brick houses (and the Herrería) had never spawned. Now 57 = the whole roster.
- Found: the royal depot (engine step 0b) buys up to regen × 18 units of each construction good, but `Town.regenerate` caps the reserve at regen × 6 every turn, so most of what the treasury buys is discarded. `cartagena_1600`, 100 turns: the depot spends ~22,000 PoE, housing uses ~5% of the goods. That spending is what keeps the seven construction houses solvent (true at 0aed41e; **2026-12-04:** after G3, one budget a turn, the depot spent 12,126 / 14,090 PoE and the treasury ended 7,808 / 6,447 on seeds 1700 / 42; after the contracts slice it spends 1,731-2,213 and is one buyer among several: see the entry of 2026-12-04 below). Tried in memory, not applied: with the reserve not cut back, the depot spends ~2,800, the treasury ends ~13,000 instead of ~2,000-3,900, and the construction houses end near zero (the Calera fails at turn 82 on seed 1700). Housing alone is too small a buyer; rebuilding and the wall are the real one.

# 2026-12-03 — the book of works; the depot keeps what it buys (branch `construction-works`)

> **2026-12-04:** several statements below were overtaken by the fixes of PRs #11 and #12 and of the contracts slice: the player now pays the work's cost plus the budget (W4), the 1586 start spares only the producers of building materials, houses buy the countryside's reserve units again and pay CAMPO only for those, the briefing budget is 7,000, and the figures in the table are before all of it. The entry of 2026-12-04 below gives the state and the figures now.

Built (W1 + R1/R2 of `REBUILDING_SYSTEM.md`, "por administración" only): `c1600/systems/obras.py`, a book of works on the engine (saved with the world). Every building has `condition` (razed / damaged / sound) and `material` (thatch / timber / stone); razed makes nothing, damaged makes `REBUILD_DAMAGED_OUTPUT` (0.6). New buildings (the player's, the Crown's chain respawn), rebuilds and repairs are works: the owner buys the materials on the market, pays the hands to the construction stratum each turn through the ledger, and the building comes into service when the materials are in and the turns are done. Verbs `REBUILD <building> <material>` and `REPAIR <building>`, same gates for agents and rule-driven houses. The 1586 start by thirds is `config.START_1586_THIRDS`, off.

**Calibration.** Materials at base prices + labour = 0.5 / 1 / 2 × the old `*_CONSTRUCTION_COST` for thatch / timber / stone (workshop: 250 / 500 / 1,000). Per 100 PoE: thatch 3 cut_timber + 32 labour; timber 6 cut_timber, 4 teja + 44; stone 15 piedra, 5 cal, 3 fired_brick, 4 teja, 3 cut_timber + 74; scaled by kind and rounded, labour takes the rounding. A repair is 25% in one turn. Turns 1 / 2 / 4.

**The depot.** `Town.depot_cap` is now the one cap for the depot and the reserve: nothing bought is discarded. The golden run moved for this alone (the works with the start off move nothing). What it costs the construction houses, `cartagena_1600`, 100 turns (`python tools/works_solvency.py`, and `--old-depot` for the old behaviour); cash at turn 100, F = failed at that turn:

| | Cantera | Calera | Tejar | Aserradero | Horno | Madereros | Arcillares | Depot spent | Treasury |
|---|---|---|---|---|---|---|---|---|---|
| 1700, start off, old depot | 2,080 | 1,555 | 808 | 1,438 | 1,975 | 906 | 969 | 21,931 | 2,106 |
| 1700, start off | 105 | F82 | 119 | 20 | 125 | 85 | 316 | 2,788 | 13,248 |
| 1700, start on | 947 | F52 | 9 | 29 | 502 | 14 | 202 | 1,929 | 13,508 |
| 42, start off, old depot | 1,766 | 2,035 | 1,481 | 1,119 | 1,081 | 501 | 667 | 21,950 | 3,886 |
| 42, start off | 53 | −148 | 31 | 20 | 20 | 17 | 161 | 2,830 | 13,680 |
| 42, start on | 838 | F68 | 173 | F61 | F57 | 31 | 72 | 2,812 | 9,043 |

Readings:
- **The depot's discard was the construction houses' living.** Without it they sit near zero and the Calera fails on seed 1700 (and is at −148 on 42); the treasury keeps ~10,000 more. The previous entry's guess holds: Governor housing is too small a buyer.
- **The 1586 start is a shock, not a market.** 28 works are finished by turn 90 (1700) and 70 (42); after that no one builds. Labour paid ~3,250 over the whole rebuilding. It helps the Cantera (stone sells) but not the others, and it razes the construction houses themselves: on seed 1700 the Aserradero, Horno and Tejar start razed, so the goods that rebuild the city come from the town backstop (2 a turn) until they are rebuilt. With the old depot on top, the producers end solvent.
- A steady buyer is still missing: recurring fire and hurricanes (R3), the wall (step 4 of the construction review), or houses that build new buildings by rule.

Found on the way, not fixed:
- A house that buys from the town reserve pays `CAMPO` (money leaves the city), even when the reserve's stock was bought by the depot from a house in the city with treasury money. Works buy from producers first (higher bids clear first), so it is small here, but it is a leak.
- The player's building: the deed price used to be paid to nobody; now only the operating budget is paid and the work is paid by the building's house. `PlayerBuilding` mirrors each turn's loss of its house onto the player while the house also keeps the loss: the works' costs are counted twice for a player. Pre-existing accounting, more visible now.
- `Casa.remove_building` still refunds `DEMOLISH_RETURN_RATE` from nowhere (no caller today).
- The briefing budget was raised 5,820 → 5,850 for the works lines (worst case: every building of a cast house razed or damaged).

# 2026-12-04 — the contracts slice: review fixes and the state now (branch `construction-contracts`)

Built on this branch before these fixes: wear by material (A), the three old money bugs (C: `Town.crown_stock`, the player's building income, demolition), the wall by auction (D: `c1600/systems/muralla.py`, verb `BID`). Then the crew's review notes (PR #11 N1-N2, PR #12 findings 1-5, definitions notes 4, 8-11) and Daniel's rulings, one commit each:

| What | Fixed how |
|---|---|
| The depot paid houses in roster order (PR #11 N1) | Daniel: a rotating start. `engine.depot_call_order` calls the holders of depot goods from a start that turns with the turn number |
| 1586 start spared every farm (definitions note 1) | Daniel: only the farms and mills of the timber, masonry, stone and tile chains are spared. Stone is razed most (Daniel, the 248 houses, two thirds stone and tile): weights thatch 1, timber 1, stone 4. A stone building is razed ~0.7 of the time, thatch or timber ~0.3; stone is 11-12% of the drawn stock, so 22-27% of the razed: two thirds cannot be reached with this stock |
| The sawmill failure with the start on | (a) Houses buy the countryside's regen units of the construction goods from the reserve again and pay CAMPO for them; the depot's units are the Crown's and never sold to houses (`Town.for_sale`, `draw_for_crown`). (b) Mills and workshops hired to their capacity ceiling whatever they held: `Building.staffing_cap` hires nobody with more unsold output than `STAFF_GLUT_TURNS` (4) turns of the target hands' output, or with inputs in hand that cannot work the hands already there, and sheds idle hands when both |
| A player's building abandoned under the start (PR #12 finding 1) | Equal bids take turns at being first (`market.rotate_ties`); for building materials they share a short offer pro rata (`market.tie_share`). An abandoned player work is wound up: the money and goods in its house go back to the player, the building leaves the list and the worth |
| The page showed the deed (finding 2, definitions note 9) | One figure: `player.new_building_work_cost`, charged by the engine, shown on the page, counted in the worth (`PlayerBuilding.cost_paid`) |
| Briefing budget at its sample maximum (finding 3) | Open offers listed are capped (`BRIEFING_MAX_OPEN_OFFERS` 3, letters and ACCEPT lines). Worst case measured 6,539 (start on, cast razed or damaged, the wall cried all run, 8-20 senders with the longest letters): budget 7,000 (7% margin); schema 1,352: budget 1,450 |
| Repeated abandoned repairs (finding 5) | `WORKS_ABANDON_COOLDOWN_TURNS` (4): no new work on the building; rule houses wait, an agent's order is refused with the turn |
| A damaged bodega stored at full (definitions note 4) | `Bodega.capacity_working` = capacity x `BUILD_CONDITION_OUTPUT` |
| Spanish agreement (definitions note 11) | `obras.kind_es`, `agree`, `turns_es` |
| Found on the way | `people.tick` aged and tried an heir in the year he took the house; one son-in-law died at once and left a dead head |

**Now** (`python tools/works_solvency.py`, `cartagena_1600`, 100 turns; cash at turn 100, F = failed; houses failed = all houses of the city):

| | Cantera | Calera | Tejar | Aserradero | Horno | Madereros | Arcillares | Houses failed | Sound share | Wall: remate / administración | Treasury | Depot spent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1700, start off | 1,352 | 43 | 215 | 57 | 272 | 153 | 293 | 1 | 1.00 | 9 / 11 (20 of 24) | 6,261 | 1,731 |
| 42, start off | 1,039 | 111 | 54 | 210 | 30 | 137 | 201 | 0 | 0.98 | 13 / 6 (19) | 10,402 | 2,213 |
| 1700, start on | 1,638 | 494 | 155 | 31 | 21 | 308 | 249 | 0 | 0.98 | 11 / 6 (17) | 7,655 | 1,875 |
| 42, start on | 1,473 | 274 | −8 | 176 | 259 | 237 | 49 | 0 | 0.95 | 8 / 5 (13) | 10,419 | 2,182 |

Before these fixes (91b23da) the start-on runs ended at sound share 0.65 / 0.67, the Aserradero failed at turns 92 / 79 (and the Horno at 97 on seed 42), 38 / 40 works were abandoned, and 2 / 3 houses failed. Now no producer fails, no work is abandoned on either start-on seed, and the wall goes mostly by remate. Largest unexplained money move in the golden run: 0.1 (seed 42).

**Still open:**
- The construction producers live near zero (Aserradero 31, Horno 21, Tejar −8 at turn 100 on some runs): solvent, not prosperous. The depot is a small buyer (1,700-2,200 over 100 turns); the steady buyers are the works and the wall.
- Casas Grandes is still never built: the build fund (200 a tier) does not reach 700 (PR #12 Ask).
- Tie-sharing is for building materials only; production inputs go whole to the rotating first bidder (pro rata on every good split lots below a batch and raised imports by ~2,800 over 40 turns).
- The player still has no REPAIR / REBUILD route (ruling A4, R4); player buildings do not wear.
- Works wages go to the construction stratum (middle) while `REBUILDING_SYSTEM.md` §5 says the poor; the clock of a work (weeks or seasons); the chain names `stone` / `timber` against the goods: Daniel's Asks 2, 4, 5 of the definitions note.
- The event names differ from `REBUILDING_SYSTEM.md` §7 (`work_done`, not `rebuilt`; no `fire`), and the code cites `REBUILDING_SYSTEM.md` and `CONSTRUCTION_ECONOMY_REVIEW.md`, which live only on `art-ashes` (definitions notes 8, 10): not edited here.

# 2026-12-04 (later) — the contracts QA note: fixes and Daniel's rulings (branch `construction-contracts`)

Tomas's QA note of 2026-12-04 (findings 1-11) and Daniel's rulings of the same day, one commit each:

| Item | Commit | What changed |
|---|---|---|
| Finding 6: equal bids rotated over the whole book | 9f8a656 | `market.rotate_ties` rotates within each group of equal bids, wherever other bids stand |
| Finding 8: a number outside config | d0a24f2 | `MURALLA_BRIEFING_BID_MARKUP` (1.15) |
| Finding 5: no test for "late" or the retention | cd8d9c1 | Two tests; each fails when its value is mutated |
| Finding 2: a failed builder won the same stretch again | 1b2e77a | A builder whose contract fails never gets that stretch again and bids for none for `MURALLA_FAILED_BAR_TURNS` (8) turns |
| Findings 1 and 10 (Daniel E33) | 09c0a19 | A player's building keeps its operating budget as a float (`PlayerBuilding.working_balance`); only cash above it goes to the player; losses draw it down, profits refill it first. A player's work abandoned for any reason (stalled or bankrupt) is wound up |
| Finding 7a (Daniel E32) | acc176b | The houses' own town buildings start mostly stone: mills 0.65, workshops 0.6, bodegas 0.8 stone; farms and the spared producers keep theirs |
| Finding 9: `run_turn` grew | 418b113 | Back to 1,005 lines (1,016 at 48a3ef4): `obras.rule_turn`, `muralla.rule_turn`, `obras.step`, `Town.pay_crown_sales`, `Town.depot_receive`, the depot's comment into `depot_call_order` |
| Finding 4: the briefing's bound was a sample | 79eefdd | Every list that can grow is capped (`BRIEFING_MAX_DEBTS` 3, `_CASES` 2, `_RECORDS` 3, `_NAMES` 6); every list filled past its cap measures 8,271 tokens; budget 9,000 (8% margin) |
| Definitions note 10 | eaf254c | Code citing documents on other branches names the branch |
| Finding 7b (the wall by the years) | none | Dropped by Daniel (2026-12-04): the wall has no year gate and no timber line; stretches go up when the treasury can pay and a bid wins |

**The 1586 start's stone (E32).** Seeds 1-40: stone is 42% / 43% of the drawn buildings and 64% / 71% of the razed (`cartagena_1600` / `default`); it was 11-12% and 22-27%. A stone building is razed about half the time. Side effect, measured: more stone to rebuild competes with the wall for piedra and cal. With the start on, `cartagena_1600` builds 12 / 12 stretches in 100 turns (seeds 1700 / 42; was 17 / 13), and `default` (seeds 7 / 2024) builds 5 / 6 with 9 / 8 contracts failed, against 15 / 11 built and 5 / 6 failed with the old odds and the same code. The bar (finding 2) is not the cause: with the old odds it leaves no repeated failure and as many stretches built as before (old code: 14 / 9 built, 5 / 7 failed, three stretches failed twice or three times by one house).

**Now** (`python tools/works_solvency.py`, `cartagena_1600`, 100 turns; cash at turn 100; the start-off runs are unchanged from the table above):

| | Cantera | Calera | Tejar | Aserradero | Horno | Madereros | Arcillares | Houses failed | Sound share | Wall first cried (turn) | Wall: remate / administración | Contracts failed | Treasury | Depot spent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1700, start off | 1,352 | 43 | 215 | 57 | 272 | 153 | 293 | 1 | 1.00 | 33 | 9 / 11 (20 of 24) | 0 | 6,261 | 1,731 |
| 42, start off | 1,039 | 111 | 54 | 210 | 30 | 137 | 201 | 0 | 0.98 | 39 | 13 / 6 (19) | 0 | 10,402 | 2,213 |
| 1700, start on | 1,878 | 70 | 10 | 207 | −125 | 32 | 240 | 2 | 1.00 | 35 | 7 / 5 (12) | 0 | 7,845 | 1,839 |
| 42, start on | 1,351 | 513 | 7 | 2 | 13 | 144 | 75 | 0 | 1.00 | 59 | 6 / 6 (12) | 0 | 9,755 | 1,993 |

**A player's building (E33).** 8 buildings (seeds 1700 and 42; grain farm, mill and finisher, textiles finisher; budget 200), 100 turns: start off, 1 fails (textiles finisher, seed 42, turn 71: a net loser, 233 paid out against 362 of float lost); start on, 1 fails (the same building, turn 100). The old rule (every profit out, every loss in) failed 4 of 8 with the start off.

**Finding 3: the hiring cap (731a1f4) moves every processing chain, not only the sawmill.** `Building.staffing_cap` hires nobody when a mill or workshop holds more unsold output than `STAFF_GLUT_TURNS` turns, or holds inputs that cannot work the hands it has ("starved"), and sheds hands when both. Re-measured on this branch's head against the same head with the cap removed: 8 runs of 100 turns (both scenarios, seeds 1700 and 42, start off and on), output by chain and stage, geometric mean of the ratio:

| Stage | Ratio (cap / no cap) | Down 25% or more |
|---|---|---|
| gold mill | 0.76 | 6 of 8 |
| indigo mill / workshop | 0.74 / 0.71 | 2 of 4 each |
| gold workshop | 0.71 | 2 of 4 |
| quina workshop | 0.77 | 2 of 4 |
| spirits mill | 0.77 | 2 of 8 |
| meat mill / workshop | 0.80 / 0.86 | 4 / 2 of 8 |
| cacao workshop / mill | 0.81 / 0.89 | 3 / 3 of 8 |
| tobacco farm / mill / workshop | 0.85 / 0.84 / 0.83 | 2 each |
| iron mill, fish workshop | 0.82, 0.84 | 1 each |
| every other stage | 0.89-1.08 | 0-2 |

(The gold farm reads 0.16 because two runs make almost no gold dust without the mill's demand; the geometric mean is dominated by them.) Houses failed over the 8 runs: 43 with the cap, 68 without (Tomas measured 38 / 61 before the later fixes). Imports are 1-26% lower with the cap in 6 of 8 runs and 1-7% higher in 2. The cause, as Tomas found: the cap binds mostly as "starved", and a mill buys inputs in proportion to its hands, so under a shortage it cannot grow its share of the input. Nothing is ruled on it; the golden file's history now says that the hiring cap moved every chain.

**Still open:**
- Finding 11: `BID` has no player route. Ruling A4 (the player's routes pass the gates) is not built; `c1600/server/play_server.py` never calls `agent_actions` and nothing on the page shows the wall. Not built here. *(2026-12-05: A4 is now built for the player's other routes, `c1600/orders/player_gates.py`, PR #19; BID still has no player route and the page still does not show the wall.)*
- The construction producers still live near zero (Horno −125 at turn 100 on seed 1700 with the start on, not failed: the line is −150).
- With the start on, seed 1700 now ends with 2 houses failed (0 before the stone odds).
