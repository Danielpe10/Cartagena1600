# Cartagena 1600 — the economy as the recent runs show it: money, classes, merchants, growth

**Status:** written 2026-12-28 on branch `econ-review-1228`, from `main` at `1d40c30` · **For:** Daniel, and any session working on the economy · **Kind:** a review of runs. No rule of the game is changed; two measuring tools are added (`tools/run_review.py`, `tools/outlet_probe.py`)

Daniel asked for a full review of the recent 100-turn runs, to understand how the economy behaves. This page reads two runs played by a model cast, two long rule-only runs, and rule-only runs made for it on the same seeds. Every run is the 1586 start of `cartagena_1600` with 50 houses. A turn is a week of the market and a season of the calendar (E13): 100 turns are the years 1586 to 1610.

---

## 1. The short version

1. **The economy is not failing.** Read as what it is meant to be, a static mercantilist port (Daniel, 2026-12-28), it is solid: the books balance to the cent, prices stay inside their bounds, houses survive and people eat, and the same shape repeats on every seed and out to 598 turns.
2. **Money only comes in.** The city gains 1,200 to 1,900 pesos a turn from outside. The stock triples in 100 turns and is sixteen times its start at turn 598. Prices do not follow it.
3. **The houses keep it.** They hold 84 to 88% of the money at turn 100 and 96% at turn 598. Owners draw a quarter of a house's gain; the rest stays in the chest.
4. **The classes are uneven.** The middle class has every need met and 16,000 to 29,000 pesos unspent. The high class, who own the houses, hold about 1,000 pesos between them and get almost none of their drink, tobacco and fine goods. The poor are fed and little else once the town is large.
5. **Trading is the worst business in town.** The five merchants end 100 turns where they began; in the runs measured no merchant ever held more than 1,575 pesos.
6. **The town outgrows its economy.** It triples in 200 turns; the houses' hands go from about 200 to about 640. Income a head falls from 0.29 to 0.21 pesos a turn by turn 100. The run where the town did not grow has the best figures of all.
7. **One supplier can stall the city.** In the seed 42 model run the only sawmill, a cast house, cut its hands; the Governor could neither build nor repair dwellings, and the town stood at 9,281 people for 65 turns. It did not happen on seed 7.
8. **The model cast earns about what the rules earn** (the same on seed 42, a fifth more on seed 7), and it never gives an order that spends money: FOUND was on its menu about 220 times in 100 turns on seed 42 and 270 on seed 7, and was never taken. A new order would not move the idle money.
9. **Rules that need no order do move it.** With the owners' draw at 0.50 the city imports 43% more, the high class's fine clothing goes from 0.27 to 0.60 and no house fails (three seeds, 150 turns; §7).
10. **What is left to fix, in the static frame:** the town's growth first; then whether treasure leaves with the fleet; the merchants, piracy and smuggling as design work (§8, §9).

## 2. The runs

| Run | Brain | Turns | Where it is |
|---|---|---|---|
| Seed 42, 2026-12-27 | model cast: `claude-haiku-5-5`, seven houses and the Governor | 100 | folder `20261227_210446_s42_1586`, branch `l5-sitting` at `1a1d2c5` |
| Seed 7, 2026-12-28 | the same cast | 100 | folder `20261228_100325_s7_1586`, same commit |
| Seed 1700, 2026-12-23 | rules only | 344 | folder `20261223_084922_s1700_1586`, branch `vista-3d-p` at `4c295ad` |
| Seed 1700, 2026-12-22 | rules only | 598 | folder `20261222_210442_s1700_1586`, an older soak build (`212c99c`, 23 core files from `main`): its long tail is a guide, not a measure |
| Seeds 42, 7 and 1700 | rules only | 100, 100, 200 | made for this page: `python tools/run_review.py --control <seed> <turns>` |

The recorded runs are in `logs/runs/` of the worktree that played them, on the machine that played them; `logs/` is not in the repository. `python tools/run_review.py <folder>/turns.jsonl` reads one. The rule-only runs are the same on `main` at `1d40c30` as on the model runs' commit: the seed 42 table of §3 was made on both and agrees to the peso.

One seed is one story. Where a figure is from one run, the run is named.

## 3. What holds

| Measure | Seed 42, model | Seed 42, rules | Seed 7, model | Seed 7, rules | Seed 1700, rules |
|---|---|---|---|---|---|
| Unexplained money, worst turn | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Houses failed at turn 100 | 0 | 0 | 1 (a merchant) | 0 | 1 (2 at turn 200) |
| Contentment from turn 50 (target 0.55) | 0.806 | 0.754 | 0.789 | 0.736 | 0.707 (200 turns) |
| Poor / middle / high | 0.74 / 0.96 / 0.70 | 0.72 / 0.92 / 0.63 | 0.76 / 0.94 / 0.66 | 0.69 / 0.89 / 0.63 | 0.68 / 0.92 / 0.59 |
| Basic needs met at turn 100 | 0.97 | 0.88 | 0.96 | 0.89 | 0.88 |
| The town at turn 100 | 9,281 | 17,477 | 14,703 | 16,797 | 16,401 |

Goods held at a bound for 10 turns or more in all: grain (seed 42, model); grain and paper (seed 42, rules); none (seed 7, rules); grain, flour and paper (seed 1700, rules).

Grain at its ceiling is by design: no farm grows wheat and it comes only by sea (E80). Most made goods sell well under their base price over the whole run: cloth and clothing at 0.55 to 0.67 of base, casabe 0.6, smoked fish 0.65, cured tobacco 0.6. The imported goods sit above theirs: tools 1.54, wine 1.5 to 1.7, linen 1.6, paper 1.6 to 2.0.

## 4. What the runs show

### 4.1 Money only comes in

| Seed, brain | Turn 1 | Turn 100 | Later |
|---|---|---|---|
| 42, model | 63,733 | 198,702 | |
| 42, rules | 63,733 | 211,152 | |
| 7, model | 64,098 | 205,013 | |
| 7, rules | 64,098 | 214,092 | |
| 1700, rules | 64,076 | 192,104 | 348,473 at turn 200 |
| 1700, the older soak | 64,076 | 184,168 | 1,036,004 at turn 598 |

The flows that crossed the city's edge in the seed 42 model run, a turn, over 100 turns:

| Into the city | A turn | Out of the city | A turn |
|---|---|---|---|
| The situado | 600 | Imports | 407 |
| Exports | 539 | Reserve stock bought from the country | 189 |
| Gold bought by the Crown (a fixed sum) | 478 | Imports sold by foreign merchants | 68 |
| The fleet's people land | 314 | The fleet's people sail | 60 |
| Subsistence income | 138 | Event losses | 42 |
| Goods taken by the fleet (retornos) | 117 | Land bought of the Crown | 31 |
| | | Cargo insurance | 29 |
| | | Pirate ransom | 10 |
| **In** | **2,192** | **Out** | **837** |

Net 1,355 a turn. Of that, 1,095 a turn ended in the houses' chests.

The money stock was measured growing on 2026-12-03 (`docs/core/STATE.md`, "Money stock grows"); this is the same finding on today's build, with its sources named.

### 4.2 The houses keep it

Houses' share of the money: 0.91 at turn 1; 0.84 to 0.88 at turn 100; 0.91 at turn 200 and 0.96 at turn 598 (seed 1700). The houses' gain was about 1,550 pesos a turn before the owners' draw in the seed 42 model run; the owners drew 499 of it. `AGENT_PROFIT_HIGH_FRAC` is 0.25, and losing turns are carried against later gains (E64), so the draw on what the houses kept is about a third.

Within the houses the money gathers too: the Gini of the houses' gold goes from 0.33 to 0.51 in 100 turns and 0.55 to 0.61 later; the five richest hold 32 to 41%. The two richest on every seed are Casa de Moneda and Minas del Chocó, on seven hands each: the Crown buys their gold for 478 pesos every turn (E65).

On 2026-12-22 Daniel left the houses' share as it is, as "the merchants' capital" (E82). In these runs the five merchants hold about 5,200 of 186,000 pesos at turn 100, under 3%. The money is with the producers.

### 4.3 The classes

Needs met, the game's own measure, mean over the turns named:

| Class | Seed 42 model, turns 51-100 (town 9,281) | Seed 42 rules, turns 51-100 (town 12,000 to 17,500) | Seed 1700 rules, turns 151-200 (town 21,000 to 25,000) |
|---|---|---|---|
| Poor: basic food | 1.00 | 0.99 | 0.88 |
| Poor: simple clothing | 0.89 | 0.45 | 0.27 |
| Poor: drink / tobacco | 0.41 / 0.35 | 0.17 / 0.16 | 0.01 / 0.00 |
| Middle: every need | 0.88 to 1.00 | 0.84 to 1.00 | 0.85 to 1.00 |
| High: good food | 0.80 | 0.69 | 0.43 |
| High: fine clothing | 0.84 | 0.45 | 0.04 |
| High: fine drink / fine goods | 0.22 / 0.10 | 0.11 / 0.05 | 0.00 / 0.00 |
| High: drink / tobacco | 0.02 / 0.01 | 0.01 / 0.01 | 0.00 / 0.00 |

Purses at turn 100, seed 42, rules: poor 1,329, middle 16,425, high 925. The middle class's unspent money is known (`docs/core/STATE.md`, "The middle class's money sits unspent"). Two things about the high class are new:

- **It grows while its income does not.** Promotion moves people from the middle class to the high class whenever the middle class's money a head is high: the high class is about a tenth of the town at turn 30 and 0.215 at turn 99 (seed 42, rules); it reaches the cap of 0.25 at turn 138 on seed 1700. Its income stays between 500 and 900 pesos a turn.
- **Its drink and tobacco are not made.** No rum and no cigars were made in turns 51 to 100 of either seed 42 run. Wine and linen are in the bodegas and not bought (§5.1).

### 4.4 The merchants

| | Gold at turn 1 | Gold at the end |
|---|---|---|
| Five merchants, seed 42 model, 100 turns | 4,663 | 5,254 |
| Five merchants, seed 42 rules, 100 turns | 4,663 | 5,199 |
| Five merchants, seed 7 model, 100 turns | 3,231 | 5,429 (one failed) |
| Five merchants, the older soak, 598 turns | 3,852 | 4,123 (one failed) |
| All other houses, seed 42 rules, 100 turns | 53,276 | 180,701 |

Both bodegas end where they began (1,217 to 1,115 pesos on seed 42, rules) with 3,700 to 3,800 pesos of stock each.

### 4.5 The town outgrows its economy

| Seed 1700, rules | Turn 1 | Turn 100 | Turn 200 |
|---|---|---|---|
| The town | 8,000 | 16,401 | 25,000 (the cap) |
| Hands at work in the houses | 197 | 412 | 642 |
| Hands at work against room for them | 0.23 | 0.25 | 0.38 |

Seed 42, rules: household income is 2,471 pesos a turn over turns 1 to 25 and 3,389 over turns 76 to 100, while the town doubles: 0.29 pesos a head a turn, then 0.21. Wages from the houses are about 630 pesos a turn, a quarter of household income; the situado is as much.

### 4.6 One supplier can stall the city

Seed 42, the model run against its rule-only twin:

| | Model cast | Rules |
|---|---|---|
| The town at turn 100 | 9,281 (from turn 35) | 17,477 |
| Dwellings, places, at turn 100 | 7,374 (9,219 at turn 65) | 17,454 |
| Slum index at turn 100 | 0.35 | 0.10 |
| Wall stretches built | 8 | 17 |
| The alcabala | 4 to 5% | 10 to 12% from turn 40 |
| The royal depot's budget, a turn | about 30, later 55 to 80 | 55 to 95 |
| The sawmill's hands | 11, then 5 at turn 50, 3 from turn 70 | 10 to 14 |
| The sawmill's gold, turn 1 to 100 | 654 to 398 | 654 to 1,779 |

The chain of it, read turn by turn (`tools/run_review.py` prints the city; the sawmill and the Governor's lines are in the run's `turns.jsonl`):

1. The model Governor kept the alcabala low, so the depot bought little timber.
2. The only sawmill, Aserradero del Río, a cast house, held 41 to 48 unsold timber at turns 30 to 40. It cut its hands and its price.
3. From turn 60 it made one or two timber a turn, and the houses' own works took them.
4. At the turns read from 75 on, the depot had a budget and spent nothing (one purchase at turn 90); the Governor's lines read "madera insuficiente (0.0/8 cut_timber en depósito)" and "Viviendas sin reparar por falta de materiales".

Each seat chose sensibly on what it saw. It is one seed's story: in the seed 7 model run the sawmill kept its hands (1,054 pesos to 1,577) and the town reached 14,703 at turn 100, against 16,797 under the rules. A smaller town under the cast on both seeds; a stall on one.

### 4.7 The model cast against the rules

The same seven houses over 100 turns:

| | Under the model | Under the rules |
|---|---|---|
| Seed 42 | 8,817 to 47,109 pesos | 8,760 to 46,967 |
| Seed 7 | 9,913 to 52,888 | 9,856 to 44,465 |

On seed 42, house by house, the model does better on two (Obraje de Getsemaní, Taller Moreau) and worse on two (Compañía de Algodón 4,122 against 8,648; Aserradero del Río 398 against 1,779). The other 43 houses do a little worse in the model runs (× 2.45 against × 2.83 on seed 42, × 2.61 against × 2.96 on seed 7), in a smaller town.

## 5. Why: the rules behind it

### 5.1 Goods from Sevilla

- The fleet lands 19 times in 100 turns (seed 42, rules). It brings its people's purses (`FLEET_PURSE_PER_HEAD`), Sevilla's standing order of wheat (30 to 59 flour and 108 to 211 grain a landing, E80), and buys return cargo (E70). All three bring money in or goods the households buy. It sells no cargo of its own.
- Wine, linen, paper and tools come another way: a bodega orders them from Portobelo or Havana and a merchant carries them, at most 7 units an order (`MERCHANT_IMPORT_MAX_QTY`).
- Over 100 turns: tools 597 units for 36,751 pesos, linen 73 for 6,726, wine 54 for 4,120. Tools are about three quarters of all imports.
- At turn 100 the two bodegas hold 31 casks of wine and 12 of linen unsold. Wine is 80 to 90 pesos a cask and the high class holds 925. The buyers are missing, not the ships.

No design page was searched for a Sevilla fleet that sells cargo; in the code there is none.

### 5.2 What a house can spend its chest on

| Outlet | In the game | What it takes |
|---|---|---|
| A new works (FOUND, E38, E82) | yes; the rule founds when a good is 1.5 × base over 6 turns | 47 buildings to 59 in 100 turns (seed 42, rules), to 66 in 200 (seed 1700); 13 foundings for 4,752 pesos in the seed 42 model run |
| Repairs and rebuilding | yes | 3,940 and 4,500 pesos in 100 turns, the 43 rule houses of the seed 42 model run |
| Dwellings to rent | no: the Governor alone builds them, from a fund capped at 2,100 (`GOV_HOUSING_FUND_MAX`) | rent is 12 to 60 pesos a turn, from the poor and the middle class to the high purse |
| Shops to rent (E73) | yes, paid from the high purse, not from a house's chest | about 20 pesos a turn |
| A loan | to a house in distress, 275 pesos at 2% a turn; the convent's censos | loans to one house, Tejar de Turbaco (seed 42, rules); 3 censos in the seed 42 model run |
| A share in a voyage or a ship | no | |
| The owners' draw | 0.25 of a turn's gain | 499 to 549 pesos a turn |

Building, works labour and land together took about 205 pesos a turn in the seed 42 model run, against 1,095 kept.

More works is the wrong outlet in any case. The works that stand run at a quarter to 0.38 of their room, and what they make sells under its base price: the city is short of buyers, not of workshops.

### 5.3 The merchants' limits

Seed 42, rules, 100 turns:

| Merchant | Ships | Voyages delivered | Trading gain | Fixed costs and storage | Gold, turn 1 to 100 |
|---|---|---|---|---|---|
| El Contrabandista | 2 | 55 | 3,220 | 4,397 | 1,082 to 899 |
| La Casa Flamenca | 2 | 51 | 2,456 | 3,695 | 1,002 to 759 |
| El Armador Criollo | 1 | 66 | 4,067 | 2,279 | 872 to 1,125 |
| La Compañía Sevillana | 1 | 78 | 5,840 | 2,323 | 720 to 1,063 |
| Casa de los Genoveses | 1 | 101 | 7,268 | 2,598 | 986 to 1,354 |

- **A ship carries 15 units of anything** (`SHIP_CAPACITY_TABLE`, `MERCHANT_BUY_CAP_PER_RESOURCE`). Cloth and clothing earn about 200 pesos a voyage; 54 of the 351 voyages carried maize for 1 peso each, and raw cotton, cane and leaf lose money.
- **The second ship costs more than it earns**: the two merchants with two ships are the two that lost.
- **A merchant's gold has a ceiling.** Above 1,300 pesos it gives 6% a turn of what it holds over 1,200 to the Governor (`MERCHANT_INVEST_RATE`), and at 1,600 it hires one more crew for 400 (`MERCHANT_CREW_UPGRADE_COST`; `c1600/sim/credit_steps.py`). No merchant held more than 1,575 pesos in the rule-only runs of seeds 42 and 1700.
- **A bodega gives away 8% a turn of what it holds above 600** (`BODEGA_INVEST_RATE`): Almacén del Barrio gave 5,154 pesos in 100 turns and 12,899 in 200.

The gap between Casa de los Genoveses' gain less costs (4,670) and what it kept (368) was not itemised: the owners' draw, crew hired and loans made are in it.

### 5.4 The town's growth

The town grows by 1.5% a turn (0.8% above 15,000 people, `GROWTH_RATE_BY_TIER`) whenever its basic needs are met above 0.65 (`NEEDS_GROWTH_MET`) and there is a dwelling. Work and income are not in the rule. The labour pool is 0.35 of the people; the houses hire for what sells (`STAFF_MAKE_WHAT_SELLS`). The situado and the Crown's purchase of gold are fixed sums, so income a head falls as the town grows.

## 6. The orders the houses give

The orders that passed the gates, from each run's `decisions.jsonl`:

| | Seed 42 model run, 100 turns | Seed 7 model run, 100 turns |
|---|---|---|
| The seven cast houses, orders | 354 | 436 |
| Of them PRICE, HIRE, FIRE, STOCK, DUMP | 172 | 210 |
| Votes and standing for the Cabildo | 142 | 162 |
| Offers and their answers | 30 | 48 |
| REPAIR and REBUILD | 9, for 781 pesos | 7, for 1,060 pesos |
| FOUND, CENSO, BID, SMUGGLE | 0 | 0 |
| GIFT, GREMIO, JOIN, LEAVE, SAY | 0 | 6 |
| HOLD | 1 | 3 |

The cast's briefings listed FOUND 446 times in the seed 42 run and 544 in the seed 7 run, two lines a briefing, while its gold grew fivefold. The rule houses in the same run founded 13 works, repaired 54 times and bid 67 times, because a rule does it for them.

So an order to build dwellings or to fund a voyage would most likely stand unused by the cast, and the rule houses would need a rule written beside it. What moves the money is a rule that holds for every house.

## 7. Outlets for the idle money, measured

`python tools/outlet_probe.py --label 2026-12-28 --write` (`scriptoutputs/eval_outlets_2026-12-28.md`): ten variants of the rules, seeds 42, 7 and 1700, 150 turns, rule-only, measured over turns 51 to 150, the mean of the three seeds. A variant sets a number of `config.py` for its run or wraps the owners' draw in memory; the game is not changed. "Idle gold" is what a house holds above 12 turns of its running costs, and above 500 pesos. "The household" pays half to the poor (servants), 0.3 to the middle class and 0.2 to the owners.

| | Today | Owners draw 0.50 | Owners draw 0.75 | 2% of idle gold a turn to the owners | 2% of idle gold to the household | The household and the 0.50 draw | Wages × 1.5 | The rule founds sooner |
|---|---|---|---|---|---|---|---|---|
| Houses' share of the money | 0.89 | 0.84 | 0.74 | 0.75 | 0.55 | 0.54 | 0.85 | 0.86 |
| Net money from outside, a turn | 1,602 | 1,328 | 962 | 1,128 | 1,357 | 1,136 | 1,552 | 1,644 |
| Imports, a turn | 440 | 628 | 997 | 916 | 507 | 815 | 399 | 442 |
| Household income, a turn | 3,345 | 4,384 | 6,128 | 6,410 | 5,276 | 6,616 | 3,591 | 3,865 |
| Trade value, a turn | 6,227 | 7,570 | 9,605 | 10,156 | 8,126 | 10,056 | 6,486 | 6,986 |
| Hands employed | 488 | 552 | 649 | 697 | 622 | 711 | 480 | 636 |
| Contentment, town | 0.720 | 0.745 | 0.775 | 0.741 | 0.840 | 0.860 | 0.737 | 0.737 |
| Contentment, poor / high | 0.69 / 0.60 | 0.71 / 0.67 | 0.71 / 0.80 | 0.69 / 0.72 | 0.87 / 0.65 | 0.89 / 0.71 | 0.72 / 0.59 | 0.71 / 0.61 |
| Poor: simple clothing met | 0.41 | 0.44 | 0.49 | 0.36 | 0.82 | 0.81 | 0.52 | 0.48 |
| High: fine clothing met | 0.27 | 0.60 | 0.77 | 0.72 | 0.54 | 0.63 | 0.23 | 0.25 |
| High: fine goods met | 0.04 | 0.13 | 0.41 | 0.27 | 0.11 | 0.27 | 0.03 | 0.04 |
| Houses failed at turn 150 | 0.67 | 0 | 0.33 | 0 | 1.00 | 0 | 1.33 | 1.00 |
| Buildings at turn 150 | 60 | 63 | 59 | 62 | 61 | 62 | 64 | 97 |
| The town at turn 150 | 20,831 | 22,851 | 22,906 | 25,000 | 21,808 | 23,666 | 19,337 | 24,538 |
| Purse at the end: poor / middle / high, thousands | 1.2 / 22 / 0.5 | 1.5 / 28 / 1.7 | 1.5 / 39 / 2.6 | 1.6 / 40 / 4.5 | 40 / 64 / 1.3 | 10 / 79 / 2.6 | 1.5 / 34 / 0.5 | 1.6 / 31 / 0.5 |

The 5% forms of the two idle-gold variants are in the file. Unexplained money is 0 in all 30 runs.

What it says:

- **A larger owners' draw works, and it is one number.** At 0.50 nothing fails and the high class buys; at 0.75 imports more than double.
- **It does nothing for the poor.** Their clothing stays near 0.4 at any draw. Only the household reaches them.
- **The household alone is lopsided:** the poor end with 40,000 pesos unspent and a house a run fails. With the 0.50 draw beside it, it is the best of the ten.
- **Wages × 1.5 is the worst:** most failures, little moved.
- **Founding sooner adds 37 buildings and changes little else**, as §5.2 expects.
- **Money still piles up in every variant.** The net inflow stays above 960 pesos a turn, and the middle class's purse grows to 28,000 to 79,000: it is the next place the money stops.

Three seeds show a direction. A change would need the six-seed scorecard and `c16-qa`.

Not measured:

- **Houses paying for shops and dwellings**, by a rule like the shops'. It would help the housing of §4.6; it takes little money, and the rent comes back to the high purse.
- **A smaller inflow.** The Crown's purchase of gold is 478 pesos a turn, about 30% of the net inflow (E65).
- **A Sevilla fleet that sells cargo.** At the 0.75 draw the high class has money and its fine goods are still met at 0.41, so the supply of imports is probably the next limit. Not shown.

## 8. Daniel's frame, and the verdict in it

Daniel, 2026-12-28, on reading the above: the game simulates a real, static system, a mercantilist one; not much should change in it. The growth of the town, piracy and smuggling may need fixing; the whole may be solid. He also asked why a house should be given more orders when it does not use those it has (§6 is the answer).

In that frame:

- **Solid:** the stability, the books, the survival of the houses, the fed town (§3). Treasure in a great house's chest is of the period, and the high purse is the owners' spending money, not their wealth. A larger owners' draw (§7) is then an improvement that could be made, not a repair.
- **Still wrong:**
  1. **The town's growth.** It is the one thing that erodes the people's living over a run (§4.5). The evidence is the stalled run: at 9,281 people its poor had clothing met at 0.89 and the town's contentment was 0.81, against 0.45 and 0.75 in its growing twin (§4.3).
  2. **Money is the one figure that is not static** (§4.1). The real Cartagena was a port of passage: silver went on to Sevilla. Here the Crown pays for gold and nothing leaves with the fleet. It does no harm while the chests never move a price. It will matter where gold buys power: a house with 15,000 pesos in a town priced for purses of 1,000 can pay any licence, gift or bribe.
  3. **The merchants** (§4.4, §5.3): a gap in the game more than a fault in the economy. In a mercantilist port they were the richest houses; here they are the poorest, and the player is meant to be one.

## 9. Piracy and smuggling, as far as the runs show

Not studied; what the runs read here hold:

- **Smuggling is all but absent.** SMUGGLE was on the cast's menu and was not ordered once in 790 orders over the two model runs; no rule house ordered it in the seed 42 run.
- **Piracy is a small cost.** In the seed 42 model run: 9 raids in 100 turns, ransom of 10 pesos a turn, cargo insurance of 29 and event losses of 42 (not all of them piracy), against trade of about 5,000 pesos a turn.

## 10. Open, for Daniel

1. **The town's growth:** should it follow work or income a head, or a lower rate, or the cap? Nothing is designed.
2. **Does treasure leave with the fleet,** and is the Crown's purchase of gold (E65) to stay a fixed payment?
3. **The owners' draw at 0.50,** as an improvement: it reopens the "Not now" of E82. If it is taken up, does it hold for the player's own house?
4. **The great house's household:** a new rule; the shares between the classes are a first guess.
5. **The merchants:** the 15 units a ship, the ceiling at 1,600 pesos and the bodegas' gift of 8% a turn.
6. **A single supplier of a building material** (§4.6): seen under one model cast, on one seed of two.
7. **The high class's share of the town** rising to a quarter by promotion while its income stands still (§4.3).

## 11. Not checked

- No run of a model cast was made for this page; the two read were already played. The seed 7 run's goods and flows were not read as closely as seed 42's.
- The 598-turn run is of an older build.
- §7 is three seeds and 150 turns, and its idle-gold variants are a wrap in the probe, not the game's code.
- The design pages were not searched for work already scoped on the fleet's cargo, piracy or smuggling.
- The rule houses' own use of money by trade (which works pay back a founding) was not traced.
