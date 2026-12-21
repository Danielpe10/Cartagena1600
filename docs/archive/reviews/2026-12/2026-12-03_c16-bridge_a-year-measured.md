# c16-bridge — what one year of the simulated city amounts to, at 4 turns a year — 2026-12-03
**Status:** AMBER — no single turn length fits the figures: prices, wages and voyages read as a week, interest and the families as a season, and the quantities of food fit neither; two comments in `config.py` state a turn length that contradicts `TURNS_PER_YEAR = 4`. Nothing is broken by it today; it is a measurement, and a baseline.
**Looked at:** commit 4106348 on `crew`; working tree clean. Everything under "measured" was run (rule-driven city, no model calls, no cast); benchmarks are from web searches and are marked one by one.

## Bottom line
1. **At 4 turns a year the city is a money economy thirteen times too thin.** A hand earns **6.8 PoE a year** (1.69 a turn); the one sourced wage I found for 1600 is 1 real a day in Mexico City, about 31 to 38 PoE a year. Households spend **1.06 PoE a head a year**. Voyages to Portobelo take **6 months**. Read as weeks, the same figures give 88 PoE a year, 13.7 PoE a head, and 2 weeks.
2. **Read as weeks, three things break instead:** interest becomes 180% a year (it is 8.2% at 4 turns, against a sourced 5%), the town can grow 117% a year, and the money stock grows 59% a year. The families (`people.py`) are already written per year and are right only at the turn length `TURNS_PER_YEAR` states.
3. **Quantities fit neither.** 8,863 people buy 610 units of food a year: 0.07 of a unit each (0.9 at a week-turn). 3.2% of the population holds a job in a house. A weaver's hand makes 5 units of cloth a year. No file says what a unit weighs or feeds, so these cannot be judged against a ration; they say the market stands for a small slice of the city, or a unit is very large.

## What I ran
- Interpreter: the one the caller named, `PYTHONUTF8=1`. Three runs of 44 turns: `cartagena_1600` seeds 1700 and 42 (39 houses), `default` seed 1700 (56 houses). `tools/golden.py` `clean_room()` (no cast, order table cleared), `agent_actions.DECISIONS_FILE = os.devnull`. About 1.5 seconds a run. `logs/` was not touched (newest file there is older than my runs).
- Turns 1 to 4 dropped as warm-up. Years are turns 5-8, 9-12, ... 41-44: **10 years a run**. Unless a line says otherwise, a figure is the **mean of 20 years of `cartagena_1600`** (10 years × 2 seeds) with **[lowest year .. highest year]**; "default" is 10 years of seed 1700.
- How each figure was taken (log = the turn log returned by `run_turn()`; object = read from the engine after the turn):

| Figure | Source |
|---|---|
| Population, labour pool | object `e.town.population`, `e.town.labour_pool`, mean of the 4 turns |
| Workers employed | object: sum of `b.workers` over the buildings of houses not bankrupt (the golden run's "workers"); mean of 4 turns. Ships' crews (`crew_size`, 30) are not in it |
| Output | object: `b.production_this_turn` per building, summed over the year; "hands" = `b.workers` of the buildings that made the good that turn, mean of 4 turns |
| Wages | log `flows.households`, every key ending `:wages` (farm, mill, workshop, dock and clerk wages) |
| Sales | log `trades`: sum of `qty × price` over every record. By party: a seller or buyer that is a house's name is "house"; the others are `TOWN`, `IMPORT`, `MERCADO`, `ENDOWMENT`, `STOCK`, `CORONA` |
| Household spending, food | log `trades` with `buyer == "TOWN"` (ties to `town.strata_spent` within 3 PoE a year); food = grain, flour, bread, livestock, cured meat, sausages, fresh, salted and smoked fish |
| Prices | log `market`, mean of 4 turns |
| Interest | `e.politics.accrue` wrapped in memory to add up what it returns; debt = sum of `balance` over `e.politics.open_loans()` before each turn |
| Rent | log `town.monthly_rent` |
| Governor | log `governor` (`situado_received`, `customs_revenue`, the `*_spend` fields), log `town.tax_this_turn`, the Governor's labels in `flows`, and `e.governor.treasury` before and after each turn |
| Population change | `e.town.population` before and after each turn; families from log `people.events` and `e.people.households` |
| Trade | log `fleets`: an id seen for the first time is a departure, an id gone is an arrival (or a loss); `turns_initial`; log `exports_by_good`; `EXTERIOR:*` in `flows.outside`; import units from `trades` with `seller == "IMPORT"` and from the events "Retorno flete: ... entregó N×good" |
| Money stock | `e.money_stock()` before and after each turn; `flows.outside` by label |
| Failures | the set of names with `a.bankrupt` before and after each turn |

A short script that reproduces the head figures is at the end.

## Measured: a year at 4 turns (`cartagena_1600`, 20 years)

**1. People and work.** Population 8,863 [8,000 .. 10,412]. Employed in houses' buildings **282 [227 .. 370] = 3.2% of the population** [2.8% .. 3.7%], and 10.3% of the labour pool (2,857; `LABOUR_FRACTION` 0.35, `config.py:218`). Default: 500 employed, 6.1%.

**2. Output per hand per year** (game units; total made per year in brackets after it).

| Good | Per hand, per year | Made per year | Hands |
|---|---:|---:|---:|
| raw cotton | 6.8 [5.8 .. 8.8] | 194 | 29 |
| cloth | 5.0 [3.7 .. 7.0] | 179 | 38 |
| clothing | 3.5 [2.7 .. 5.0] | 126 | 37 |
| sugar cane | 9.1 [7.3 .. 10.4] | 118 | 13 |
| grain | 9.8 [8.3 .. 11.7] | 98 | 10 |
| flour | 9.0 [8.0 .. 15.4] | 76 | 8.5 |
| bread | 10.5 [8.0 .. 15.3] | 61 | about 6 |
| salted fish | 13.2 | 74 | about 6 |
| fresh fish | 8.3 | 78 | 9.5 |

The first five rows are the top five by volume. There is no maize and no sugar in the goods list: the staple is "grain", and the cane chain ends in molasses and rum (rum is not made in `cartagena_1600`: its price never moves from 28). **What a unit is:** the comments give a name to some (cloth "vara of woven cloth", `resources.py:137`; bread "loaves", clothing "garments", rum "flagons", cigars "boxes", `config.py:258-269`) and nothing to grain, flour, fish, cane or cotton. No file gives a weight or says how many people a unit feeds. The output includes `NPC_PRODUCTIVITY_MULT = 2.0` (`config.py:1100`).

**3. Wages.** Wage bill 1,907 PoE a year [1,569 .. 2,433]; **6.78 PoE per hand per year [6.58 .. 6.92]**, 1.69 a turn (`WORKER_UPKEEP` 1.5 plus the skill premium, `config.py:518`, `1401`). Dock and clerk wages are in the bill and their people are not in the head count, so the figure is slightly high. Total sales 16,273 a year [12,288 .. 21,299]; **wage bill = 11.8% of sales** [8.9% .. 14.6%]. Default: 6.43 per hand, 16.3% of sales.

**4. Households.** They spend 9,353 PoE a year = **1.06 PoE a head** [0.85 .. 1.29]; food is 3,630 = **0.41 PoE a head** [0.28 .. 0.54], 39% of spending. Food bought: 610 units a year = **0.069 units a head** [0.047 .. 0.083]. Largest lines by units: grain 148, fresh fish 113, salted fish 85, bread 82, cured meat 49. By value the first line of the household budget is clothing (2,510 PoE), then chocolate (1,310), then bread (1,211). Household income 9,416 a year: house profits 2,630, the situado 2,400, wages 1,907, storage fees 658, subsistence 555, guards and patrols 357, the rest small.

**5. Prices** (mean of the year, PoE a unit): grain 1.28, flour 3.37, bread 15.39 [9.60 .. 18.71], fresh fish 3.19, salted fish 6.15, cured meat 6.12, sausages 12.58, cloth 7.34, clothing 21.85. A year's food for one person, as the city actually buys it, costs 0.41 PoE; **a year's wage buys 16.5 person-years of that food** (17.6 and 15.4 by seed). The ratio does not depend on the turn length. Seen from the other side: the whole wage bill is 53% of the city's food bill, because 3% of the people earn a wage.

**6. Interest.** `CREDIT_INTEREST_RATE = 0.02` a turn (`config.py:1235`), added to the balance each turn (`politics.py:106-109`): **8.24% a year at 4 turns**. In `cartagena_1600` no loan was made in 44 turns on either seed: interest paid 0, debt 0. In `default` 13 of 40 turns had debt: 8.4 PoE of interest a year on a mean debt of 105; interest over opening debt is 2.0% a turn, as configured.

**7. Rent.** `town.monthly_rent` is 0.0705 PoE a person a turn [0.062 .. 0.081] = **0.28 PoE a year, 4.2% of a hand's wage** per person housed. It is a displayed figure only: nothing charges it (the name is read in `town.py:1091` for the snapshot and nowhere else).

**8. The Governor**, PoE a year:

| Revenue | | Spending | |
|---|---:|---|---:|
| Situado (`CORONA:situado`) | 2,400 | Garrison, works and officials (the situado, paid on) | 2,400 |
| Sales tax (`town.tax_this_turn`) | 806 [352 .. 1,742] | Guards, patrols and escort | 357 |
| Customs (`customs_revenue`) | 90 | Sanitation | 47 |
| Tax collection bonus | 3 | Housing (into the building fund) | 47 |
| | | Pirate ransom | 48 |
| **Total** | **3,299** | **Total** | **2,899** |

Treasury change +417 a year [-374 .. +1,211]; the 17 not in the table is the net of gifts and overflow paid in. The treasury ends the ten years at 4,245 and 4,578. **Sales tax = 5.0% of sales** (5.5% with customs); the rate the Governor sets averaged 6.3% and 6.9% by seed against a base of 4% (`config.py:34`). Default: tax 1,438, 7.3% of sales.

**9. Population.** +166 a year, **+1.9%** [0 .. +6.1%]; the town grows 1.5% in a turn when it is content and housed (`GROWTH_RATE_BY_TIER`, `config.py:1298`), which happened in 25 of 80 turns, and never shrank. The town has no births or deaths: only this step. The families do (`people.py:158`, once every `TURNS_PER_YEAR` turns): about 134 people in 39 households, **2.8 births, 1.45 announced deaths and 1.3 successions a year** (deaths of small children are not announced, so deaths are at least that). Ageing: **one year of age per 4 turns**, by construction; the people module's year stood at 11 after 44 turns. "New Settlers Arrive" fired 0.25 times a year.

**10. Trade.** Shipments in the log's `fleets` (each is one ship of a local merchant): 27 departures a year, **17 arrivals at Cartagena** [10 .. 28] and 10 abroad. Exports 106 units, **1,713 PoE** [651 .. 2,623]; imports 96 units on return freight plus 46 sold by foreign merchants, **1,799 PoE**. The "Spanish Treasure Fleet" event fired 0.35 times a year. Voyage legs (`world.py:198-206`): Portobelo 2 turns (79% of outbound legs), Maracaibo 3, Havana 4; ordered imports take 4 (`IMPORT_TRAVEL_TURNS`, `config.py:123`). **At 4 turns a year that is 6, 9 and 12 months one way.**

**11. Money stock.** +2,923 PoE a year, **+4.5%** [+0.3% .. +7.9%]; 52,668 → 81,627 (seed 1700) and 53,143 → 82,644 (seed 42) over the ten years. All of it is named outside flows, as in the money-stock note: situado +2,400, gold bought by the Crown +1,400, exports +1,713, subsistence income +555, bonus +3; imports -1,734, foreign merchants -65, reserve stock bought by houses -504 and by households -383, event losses -146, land -136, insurance -130, ransom -48. The Crown's two lines (3,800) exceed the whole growth: without them the stock would fall by about 880 a year.

**12. Houses failed.** None in 44 turns, either seed, either scenario. (The money-stock note found 13 of 56 failed by turn 100 on `default`, none by turn 40.)

## The table
`cartagena_1600`, mean of 20 years. "Week" is the per-turn figure × 52. Benchmark figures are in pesos of eight reales unless said; arithmetic on them is mine.

| Measure | Per turn | Per year at 4 turns | Per year if a turn were a week | Historical benchmark | Benchmark status |
|---|---:|---:|---:|---|---|
| Wage of one hand, PoE | 1.69 | 6.78 | 88 | Day labourers ("peones"), Mexico City: 1 real a day in 1600, about 1.75 by 1650. At 250 to 300 days: 31 to 38 PoE a year in 1600, 55 to 66 by 1650 | sourced, another city, and from the search summary of the document, not the document itself: supplementary appendix to a Journal of Economic History article, https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0022050712000629/resource/name/S0022050712000629sup001.pdf |
| Years of food one year's wage buys | 16.5 | 16.5 | 16.5 | Real wages in Colombia "only increased above subsistence during the first half of the 18th century": a wage bought about one family's bare subsistence | sourced: "Between conquest and independence: Real wages and demographic change in Spanish America, 1530-1820", abstract, https://ideas.repec.org/p/ucg/wpaper/0020.html. That a subsistence ratio of 1 means a family of four: from memory, to verify |
| Household spending per head, PoE | 0.26 | 1.06 | 13.7 | none found | to verify |
| Food bought per head, units | 0.017 | 0.069 | 0.89 | Grain in a bare subsistence basket: of the order of 150 to 200 kg a person a year | from memory, to verify; and the game unit has no stated weight |
| Bread made per hand, units | 2.6 | 10.5 | 136 | none found | to verify |
| Cloth made per hand, units ("varas") | 1.25 | 5.0 | 65 | none found | to verify |
| Interest on a loan | 2.0% | 8.24% | 180% (compound; 104% simple) | Redeemable censo in colonial Chile: 5% a year | sourced, from the search summary: a study held by the national digital library of Chile, https://www.bibliotecanacionaldigital.gob.cl/pywb/all/20191109020514mp_/http://www.memoriachilena.cl/archivos2/pdfs/MC0039081.pdf |
| Rent per person, PoE (not charged) | 0.07 | 0.28 | 3.7 | none found | to verify |
| Situado, PoE | 600 | 2,400 | 31,200 | Cartagena's garrison cost 165,789 pesos a year in 1700; 86,310 under the 1721 regulation | sourced, a century later, from the search summary of a study of the Cartagena garrison's pay in a Banco de la República volume, https://repositorio.banrep.gov.co/bitstreams/4bcfaf5b-dbcd-4116-b67f-6814a477e5ef/download |
| Sales tax taken, share of sales | 5.0% | 5.0% | 5.0% | Alcabala in the Indies: 2% of the sale price at first, 2% more from 1632; in force in Peru from 1591 | sourced: "Alcabalas", https://encyclopedia.com/humanities/encyclopedias-almanacs-transcripts-and-maps/alcabalas and https://en.wikipedia.org/wiki/Alcabala |
| Governor's own revenue (tax + customs), PoE | 224 | 896 | 11,650 | none found | to verify |
| Population | 8,863 (stock) | | | Cartagena: about 1,000 in 1565, 6,000 in 1630, 7,341 in 1684 | sourced: table in a Banco de la República demographic history of Cartagena, as returned by the search; the same figures, uncited, in https://en.wikipedia.org/wiki/Timeline_of_Cartagena,_Colombia |
| Population growth | 0.47% (1.5% in a turn that grows) | 1.9% (6.1% if all four turns grow) | 28% (117% if every turn grows) | 1565 to 1630: 2.8% a year; 1630 to 1684: 0.4% a year | computed from the row above |
| Families: births per 1,000 people | | 21 | 21 if `TURNS_PER_YEAR` were 52; 272 if it stayed 4 | Crude birth rates before 1800: 30 to 45 per 1,000 | from memory, to verify |
| One year of age | | 4 turns | 4 weeks if `TURNS_PER_YEAR` stayed 4 | 1 year | by definition |
| Voyage Cartagena to Portobelo, one way | 2 turns | 6 months | 2 weeks | Spain to Cartagena or Portobelo, the whole ocean: "at least six weeks". A leg inside the Caribbean: days to a few weeks | first figure sourced, from the search summary of a Banco de la República document, https://repositorio.banrep.gov.co/bitstreams/f76cf57a-7ab8-47cb-a9fb-5ea611467849/download; second from memory, to verify |
| Voyage Cartagena to Havana, one way | 4 turns | 12 months | 4 weeks | as above | as above |
| Shipments arriving at Cartagena | 4.3 | 17 | 222 | none found for local shipping | to verify |
| "Spanish Treasure Fleet" event | 0.09 | 0.35 | 4.6 | "Every year, two fleets left Spain", one of them for Tierra Firme: at most 1 a year at Cartagena | sourced: https://en.wikipedia.org/wiki/Spanish_treasure_fleet |
| Exports, PoE | 428 | 1,713 | 22,270 | none found | to verify |
| Imports, PoE | 450 | 1,799 | 23,390 | none found | to verify |
| Money stock growth | 1.1% | 4.5% | 59% simple, 77% compound | none found | to verify |
| Houses failed | 0 | 0 | 0 | none found | to verify |

## Which turn length each measure fits
**Plausible for a season-turn (4 a year):**
- Interest: 8.24% a year against a sourced 5%. As weeks it is 180%.
- The families: ageing, births (21 per 1,000), deaths and the yearly chance of a marriage are written per year and applied every `TURNS_PER_YEAR` turns, so they are right at whatever that constant says, and only then.
- Population growth: 1.9% a year measured, inside the 0.4% to 2.8% computed from the sourced head counts. As weeks it is 28%, up to 117%.
- Money stock growth: 4.5% a year. As weeks, 59%. No benchmark; a stock that grows by half in a year would show in prices.

**Plausible only for a week-turn:**
- Wages: 6.78 PoE a year at 4 turns against 31 to 38 sourced; 88 as weeks (above the benchmark, same order). A month-turn would give 20.
- Voyages: 6 to 12 months for a Caribbean leg at 4 turns, longer than the sourced six weeks for the Atlantic; 2 to 4 weeks as weeks.
- Household spending: 1.06 PoE a head a year at 4 turns; 13.7 as weeks. No benchmark, but 1 PoE is eight days of the sourced wage.

**Fit neither:**
- Food bought: 0.069 units a head a year; 0.89 as weeks. Whatever a unit is, under one "loaf" or one unnamed unit of grain a person a year is not a diet.
- Employment: 3.2% of the population works for a house (6.1% on `default`). It does not depend on the turn length.
- Output per hand: 5 units of cloth and 10.5 of bread a year at 4 turns; 65 and 136 as weeks. Not judged: no benchmark found and the unit is undefined.
- Years of food a wage buys: 16.5 at any turn length, against "about subsistence" sourced. The game's hand is far richer in food than the benchmark's, because food bought per head is so small.
- The situado: 2,400 a year at 4 turns, 31,200 as weeks, against a garrison cost of 165,789 (a century later). Too small either way, by 69 times and by 5 times.
- The treasure fleet event: 0.35 a year at 4 turns, 4.6 as weeks, against at most 1.
- Sales tax: the take is 5.0% of sales at any turn length, against a sourced 2% rate for the Indies around 1600.

## Findings
1. **`config.py:1235` states a turn length that contradicts `config.py:1427` (read; AMBER).** The comment on `CREDIT_INTEREST_RATE` says "2%/turn ≈ 100%/yr": that is 52 turns a year. `TURNS_PER_YEAR = 4` makes it 8.24%. A reader of either line alone is misled about the other. Reproduce: `1.02**4`, `1.02**52`.
2. **Three turn lengths are named in the code (read; AMBER, already open as question 1 in `docs/project/DECISIONS.md:118`).** A season: `config.py:1427`. A week: `weekly_yield` in `buildings/farm.py:133`, "3 × weekly yield" at `config.py:1027`. A month: `monthly_rent`, `town.py:197` and `config.py:799`. This note adds the measured size of the choice: the table above.
3. **Rent is computed and never charged (read).** `town.monthly_rent` appears only in its definition and in the snapshot (`town.py:197`, `town.py:1091`). Reproduce: search the `.py` files for `monthly_rent`. It breaks nothing; a document or screen that shows it as a cost households bear would be wrong.
4. **The market is a slice of the city, and nothing says how thin (run).** 282 employed of 8,863; 610 units of food a year. `BASE_BREAD_DEMAND = 40` "loaves of bread per turn" for a town of 8,000 (`config.py:257`, `267`). Either a unit feeds many people for a turn or most of the city lives outside the market; subsistence is modelled only as 555 PoE a year of income and a little grain, fish and livestock (`config.py:1085-1089`). Until a unit is defined, no quantity in the game can be set against a historical one.
5. **The Crown carries the money stock (run).** Situado 2,400 and gold purchases 1,400 a year come in; everything else nets to about -880. The +4.5% a year is a policy figure (`CROWN_ENDOWMENT_*`, `config.py:1061-1063`; `CROWN_GOLD_BUDGET_PER_TURN`, `config.py:484`), fixed per turn, so it scales directly with the turn length.
6. **No loans and no failures in ten years on `cartagena_1600` (run).** Interest and failures could be measured only on `default` (interest) and not at all (failures) inside 44 turns.

## Acknowledged
- K4: the cast and order table live in modules; the runs used `clean_room()`.
- K5: the golden run does not reach failed houses; nor did these runs.

## Checked and sound
- Money: the year's change in `money_stock()` equals the year's named outside flows (2,923 both ways).
- Household spending from `trades` ties to `town.strata_spent` (9,355 against 9,353 a year; the log rounds).
- `town.tax_this_turn` equals the sum of `tax` on the trade records (806 both ways).
- Guards, patrols and escort spending in the Governor's log equals the `middle:guards and patrols` flow (357).
- Interest on `default` is 2.0% of opening debt a turn, as configured.

## Not checked
- Benchmarks marked "from the search summary" were not read in the source document: two fetches of the wage working paper failed and the demographic history came back as an unreadable PDF. Treat them as leads with an address, one step short of verified.
- No benchmark found for: Cartagena wages and prices around 1600, soldiers' pay, the situado before 1645, sailing days inside the Caribbean, output per worker in weaving, milling or cane, rations, rent, local shipping counts, money stock.
- Births and deaths of the town's 8,000: the model has none to measure. Deaths in the families: only announced ones counted.
- Houses failed per year beyond turn 44; the other scenarios; later eras; a run with a cast.
- Whether a unit is meant to be a household's or a neighbourhood's supply: no file says.

## Asks
- Is a unit of a good to be given a size (a weight, or people fed for a turn)? Without it, quantities cannot be benchmarked: yes, and someone proposes one per good; or no, quantities stay abstract and only money and time are calibrated.
- Is the market meant to be the whole city's economy or its traded slice? The answer decides whether 3.2% employed and 1 PoE a head are defects or design.

## Next
- Next: Danilo - "turn" has three lengths in the code (season, week, month) and "unit" has none; `config.py:1235` and `town.py:197` are the two places a reader meets the wrong one.
- Next: Laura - `config.py:1235` comment ("≈ 100%/yr") against `TURNS_PER_YEAR = 4`.
- Next: Bruno - the same measures over 100 turns on `default`, where houses fail and loans exist.

## State I left
- `_crew_scratch/bruno/` deleted; `_crew_scratch/danilo/` seen and left. Nothing written to `logs/`. No tracked file touched; this note is the only new file.
- One web fetch saved a copy of a PDF in the calling session's own tool-results folder, outside the repository; the tool wrote it, I did not open it.
- Network: web searches on generic historical terms and five page fetches, on the caller's instruction; nothing about this project was sent.

## About my brief
- The brief is written for gaps between two figures; this job had one side only. "Reproduce before you reconcile" still applied: every figure above is rebuilt from the log or the objects, and five were tied to a second source.
- The guide allows no host but GitHub; the caller allowed web search for benchmarks. The guide should say whether a caller may widen that.
- The guide bars personal names in a note, and a citation normally carries its authors. I cited by title and address only.
- The turn log has no key for interest charged, for which houses failed this turn, or for the Governor's receipts by name: interest needed a wrapper on `politics.accrue`, failures a before-and-after set, and the treasury a residual line.
- `studio/ontology.json` lists goods but not units; a `unit` field per good would have answered item 2.

## The script
Run from the repository root with the interpreter the caller names and `PYTHONUTF8=1`. It prints, per run, the pooled ten-year figures (ratio of sums; the note's figures are means of the yearly ratios, so the last digit can differ): for `cartagena_1600` seed 1700 it gives 289.1 workers, 6.74 PoE a hand, sales 16,389, 0.119, 1.039, 0.383 PoE and 0.0657 units of food a head, money +2,896.

```python
import os, sys, collections
sys.path.insert(0, os.getcwd())
from tools.golden import clean_room
FOOD = {'grain','flour','bread','livestock','cured_meat','sausages','fresh_fish','salted_fish','smoked_fish'}
def run(scenario, seed, turns=44, warm=4):
    years = []
    with clean_room() as aa:
        aa.DECISIONS_FILE = os.devnull
        from engine import SimEngine
        e = SimEngine(seed=seed, verbose=False, scenario=scenario)
        interest = [0.0]; real = e.politics.accrue
        def accrue(loan):
            v = real(loan); interest[0] += v; return v
        e.politics.accrue = accrue                      # in memory only: adds up interest charged
        for _ in range(turns):
            m0, pop0 = e.money_stock(), e.town.population
            log = e.run_turn()
            if log['turn'] <= warm: interest[0] = 0.0; continue
            if (log['turn'] - warm) % 4 == 1: years.append(collections.Counter())
            y = years[-1]
            live = [a for a in e.agents if not a.bankrupt]
            y['workers'] += sum((b.workers or 0) for a in live for b in (getattr(a, 'buildings', None) or [])) / 4
            y['pop'] += e.town.population / 4
            y['pop_delta'] += e.town.population - pop0
            y['money_delta'] += e.money_stock() - m0
            for a in live:
                for b in (getattr(a, 'buildings', None) or []):
                    for g, q in (b.production_this_turn or {}).items():
                        if q > 0: y['made:' + g] += q; y['hands:' + g] += (b.workers or 0) / 4
            for t in log['trades']:
                v = t['qty'] * t['price']; y['sales'] += v
                if t['buyer'] == 'TOWN':
                    y['bought'] += v
                    if t['resource'] in FOOD: y['food_poe'] += v; y['food_units'] += t['qty']
            for k, v in log['flows']['households'].items():
                if k.endswith(':wages'): y['wages'] += v
            for k, v in log['flows']['outside'].items(): y['out:' + k] += v
            y['tax'] += log['town']['tax_this_turn']; y['rent'] += log['town']['monthly_rent']
            y['interest'] += interest[0]; interest[0] = 0.0
    return years
for sc, sd in (('cartagena_1600', 1700), ('cartagena_1600', 42), ('default', 1700)):
    ys = run(sc, sd); n = len(ys)
    f = lambda k: sum(y[k] for y in ys) / n
    print(sc, sd, n, 'years | workers %.1f of %.0f | wage/hand/yr %.2f | sales %.0f | wages/sales %.3f | spend/head %.3f'
          ' | food/head %.3f PoE, %.4f units | money +%.0f | bread/hand %.2f'
          % (f('workers'), f('pop'), f('wages') / f('workers'), f('sales'), f('wages') / f('sales'), f('bought') / f('pop'),
             f('food_poe') / f('pop'), f('food_units') / f('pop'), f('money_delta'), f('made:bread') / f('hands:bread')))
```
