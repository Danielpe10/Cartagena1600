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
| Idle-gold levy, houses → treasury (`engine.py` ~2437-2447, `_IDLE_MULT`/`_IDLE_RATE` hard-coded) | 23,522 | No |
| Governor "stimulus food" (`governor.py:734`) — destroyed | 18,987 | No |
| Storage costs (`agents/base.py:204`) — destroyed | 16,027 | No |
| Merchants' export purchases from `MERCADO` (`market.py:507`) — destroyed | 12,351 | Yes (10,797) |
| Governor budget lines (`governor.py:595`) — destroyed | 8,514 | Yes (as ~8,700, described as the whole of Governor spending) |
| Stratum overflow → treasury (`engine.py:2345`) | 8,264 | Yes |

Governor outflow is ~917 PoE/turn, not ~290. The pipeline is: levy sweeps house gold into the treasury, the treasury burns it.

Money is also *created* in places the brief did not list:

| Source, 30 turns | PoE |
|---|---|
| High stratum receives 25% of house profits; houses are not debited (`town.allocate_strata_income`) | ~11,250 |
| Exports delivered abroad (`merchant._deliver`) — a genuine external inflow | 16,221 |
| Import resale value credited to the consignee when cargo is *posted*, sold or not (`engine.py:2003`, `_deliver_pending_imports:844`) | 5,778 |
| Subsistence floor + Crown endowment to strata | ~4,800 |

## 3. Bugs (reproduced; safe to fix without a design decision)

| # | Where | What | Evidence |
|---|---|---|---|
| B1 | `market.py` Stage 2.5 (470-520) | Merchants pay for export cargo but **no seller is paid and no seller inventory is reduced**. Goods are conjured; money vanishes. Producers never see export demand, which is the natural outlet for the glut. | 12,351 PoE debited from merchants in 30 turns, no matching credit |
| B2 | `market._fill_consumer_demand` (~820) | `offer.quantity` is never reduced after a consumer fill, so `_merchant_surplus` counts goods already sold. | read |
| B3 | `governor.py:726-734` | Stimulus food charges 10% of the *whole treasury* for at most 25 grain + 12 bread (~200 PoE of goods). | 18,987 PoE in 30 turns |
| B4 | `market.py:735/740` | B2B alcabala charged twice (buyer pays cost+tax, seller gets cost−tax), credited once. | buyers −19,048, sellers +17,986, tax ≈ 531 |
| B5 | `engine.py` (`import random as _rnd`; `random.random()` in disease) | Global RNG: same seed gives different runs. | 3 runs of 40 turns: 6 / 7 / 8 bankrupt |
| B6 | `engine.py` `_wages_paid` | Poor income is computed from head-count × `WORKER_UPKEEP`, not from gold actually paid. | read |
| B7 | `agents/casa.py:382` | Buildings' `production_this_turn` is cleared in `end_turn_accounting`, before `snapshot()`. Confirms the brief's note. | read |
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
