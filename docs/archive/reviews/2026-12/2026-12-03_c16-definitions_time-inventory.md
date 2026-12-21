# c16-definitions — inventory of time in the code — 2026-12-03
**Status:** AMBER — the turn has four different lengths in the code and its texts; nothing is broken in a run, but 15 figures give an implausible year at 4 turns or contradict another figure, and ruling E4 ("what a turn is") is still open.
**Looked at:** commit 4106348 on `crew`; working tree clean.

## Bottom line
At 4 turns a year the **offices and families are right** (cabildo yearly, residencia every 3 years, ages and deaths yearly) and **loan interest becomes plausible** (2% a turn = 8.2% a year), but **everything physical was tuned for a turn of about a week**: spoilage, sailing times, the Governor's reserve rules, the cash-runway words in the agents' briefing, and the random "calendar" events. The pairs in the last section matter more than the calendar: the merchant and player voyage tables disagree with each other at any turn length, and two rules judge the Governor's chest by opposite standards. Nothing was changed; no value is proposed.

Counts: 65 rows. (a) already a season: 12. (b) label only, wrong word: 9. (c) real mismatch: 15. (d) no clock stated, cannot be judged without a benchmark or a unit: 29.

## What I ran
- The interpreter the caller named, `PYTHONUTF8=1`, through `tools/golden.clean_room` (decisions file to nowhere). `logs/` listing identical before and after.
- Rule-driven city, every house on its rules: `cartagena_1600` seeds 1700 and 42 for 40 turns, seed 1700 for 100 turns and for 48 turns; `default` seed 1700 for 40 turns. About 3 minutes in all.
- Per-year figures: compounding `(1+r)^4 − 1`, loss `1 − (1−r)^4`; "week" = 52 turns, "month" = 12.
- Six web searches on generic historical terms only. I read search summaries, not the documents; each benchmark says so.
- Search of the listed files for week, month, day, year, annual, season, quarter, harvest (English and Spanish) and for every `_TURNS`, TTL, cooldown, rate and "per turn". `config.py` read whole.

## The table
Kind: RATE scales with turn length; DURATION is a count of turns; LABEL is text or a name with no arithmetic. "Seen by": A = agents' briefing, P = player's page, L = log only, N = nobody. Grp = group below.

### Anchors of the year
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `config.py:1427` `TURNS_PER_YEAR` | 4 | Divides turns into years for people, the yearly marriage round (`engine.py:1739`) and the residencia | season: "a turn is a season" | 4 turns | same | ALREADY SEASON | A | a |
| 2 | `people.py:159-162`, `people.py:225` | — | Ages everyone, rolls deaths and births once every 4 turns; tells each house "a year is 4 turns" | year: "Once a year"; "a year is {} turns" | once | same | ALREADY SEASON | A | a |
| 3 | `config.py:1432` `MORTALITY_BY_AGE` | 1.5 / 1 / 2 / 5 / 12 % | Chance of death at the yearly roll, by age band | year: "Yearly chance of death" | as stated | same | ALREADY SEASON | A (deaths), L | a |
| 4 | `config.py:1434` `BIRTH_CHANCE_PER_YEAR` | 0.22 | Chance of a birth per wife of 40 or under at the yearly roll | year (name) | 0.22 | same | ALREADY SEASON | A, L | a |
| 5 | `config.py:1428-1430` `MAJORITY_AGE`, `MARRIAGE_AGE_*` | 20 / 18 / 15 | Ages in years for succession and marriage | year | — | same | ALREADY SEASON | A | a |
| 6 | `config.py:1439` `MARRIAGE_RULE_PROPOSE_CHANCE`; `engine.py:1739-1741` | 0.35 | Rule house with a son of age seeks a bride, tested every 4th turn | year: "yearly chance"; "once a year" | 0.35 | same | ALREADY SEASON | A (offers) | a |
| 7 | `config.py:1443` `RESIDENCIA_EVERY_YEARS`; `residencia.py:51` | 3 | Audit of the Governor every 3 × `TURNS_PER_YEAR` = 12 turns (run: audit turn 48 after turn 36) | year: "with 4 turns a year: an audit every 12 turns" | every 3 years | same | ALREADY SEASON | A (Governor) | a |
| 8 | `cabildo.py:27` `CABILDO_TERM` | 4 | Turns between elections; a literal, not derived from row 1 | year: "turns between elections (a year)" | 1 election | same | ALREADY SEASON | A | a |
| 9 | `cabildo.py:28` `CABILDO_FIRST_ELECTION` | 5 | First election on turn 5, then 9, 13…: the turn after the people's year turns (4, 8, 12) | none | yearly | — | DURATION | A | a |
| 10 | `config.py:1402` `SKILL_LEARN` (off: `SKILLS_ENABLED` False) | 0.03 / 0.05 / 0.04 | Skill levels a building gains in a turn of work | season: "(a year is 4 turns)" | 0.12 / 0.20 / 0.16 levels; level 2 to 5 in 25 / 15 / 19 years | same | ALREADY SEASON | N | a |
| 11 | `events.py:209` text "doubles the sales tax this quarter" | 1 turn | News text of a one-turn event | quarter = a season | — | same | LABEL | A, P | a |
| 12 | `buildings/farm.py:8,14,86,113,150,173,251`; `config.py:594` "seasonal rainfall", "seasonal workers", "growing season", "surplus seasons" | — | Comments and one log line | season | — | same | LABEL | L | a |

### Money and credit
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 13 | `config.py:1231,1235` `CREDIT_INTEREST_RATE` (`politics.py:107`, `engine.py:1346,1444`) | 0.02 | Interest added to a rule loan's balance each turn | week: "2%/turn ≈ 100%/yr"; "5%/turn = ~260%/yr" (52 × the rate) | 8.2% | 104% simple, 180% compounded | RATE | A ("2% a turn", `politics.py:254`), L | b |
| 14 | `config.py:1236` `CREDIT_REPAY_RATE` | 0.08 | Share of the balance a solvent borrower repays each turn | none | balance × 0.938 a turn: half gone in 11 turns (2.7 years), nine tenths in 36 turns (9 years) | — | RATE | L | d |
| 15 | `politics.py:26` `LOAN_MAX_RATE`; `agent_actions.py:1482` | 0.10 | Cap on the rate of an offered loan; agents read "<=10%/turn" | none: "interest per turn" | 46% | — (week: 14,100%) | RATE | A | d |
| 16 | `politics.py:27` `LOAN_MAX_TURNS`; `agent_actions.py:2030` | 24 | Longest term of an offered loan | none | 6 years | — (week: 5.5 months) | DURATION | A | d |
| 17 | `politics.py:48-49` `RULE_LEND_RATE_MIN`, `RULE_BORROW_RATE_MAX`; `politics.py:46-47` `DEMAND_GRACE`, `DEMAND_RETRY` | 0.02, 0.06; 1, 4 | Rates a rule house lends or borrows at; turns before a creditor demands, and may demand again | none | 8.2% to 26%; 3 months, 1 year | — | RATE, DURATION | A | d |
| 18 | `config.py:1052` comment on the wage lag (`town.py:233`) | 1 turn | Wages paid this turn are spent next turn | week: "earn Friday, spend Saturday" | lag of 3 months | 1 day | LABEL | N | b |
| 19 | `config.py:518` `WORKER_UPKEEP`; copy at `play_server.py:4468` | 1.5 | Pay per worker each turn (`agents/base.py:234`, `buildings/base.py:200`) | none: "per worker per turn" | 6 PoE a worker | — (week 78; day 548) | RATE | A, P | c |
| 20 | `config.py:1061-1063` `CROWN_ENDOWMENT_*`; comment `config.py:1054-1055` | 200 + 300 + 100 | The situado: 600 PoE enter every turn, through the treasury | year: "added every turn … Spain's annual silver remittance" | 2,400 | 600 if paid once a year | RATE | A (Governor), P | c |
| 21 | `config.py:484` `CROWN_GOLD_BUDGET_PER_TURN` | 500 | Most the Crown spends on gold bars each turn | none: "(~800/turn)" | 2,000 | — | RATE | L | d |
| 22 | `config.py:916-919` `*_OVERHEAD_PER_TURN`; `buildings/housing.py:72-92` maintenance | 0 / 2 / 3 / 1.5; 1 / 2 / 3.5 | Fixed cost of a building each turn | none | 8 / 12 / 6; 4 / 8 / 14 PoE | — | RATE | A, P ("PoE/t") | d |
| 23 | `config.py:645-647` `MERCHANT_CREW_UPKEEP`, `_OFFICE_OVERHEAD`, `_CARGO_INSURANCE`; `config.py:1205-1207` ship upkeep | 2.0, 8.0, 1.5%; 8 / 10 / 14 | Merchant's costs each turn; insurance is on cargo at sea each turn | none | insurance 6% of cargo on a 4-turn leg (tied to row 47) | — | RATE | A | d |
| 24 | `config.py:733-736`, `828`, `888-890` `GOV_*_MAX`, `GUARD_COST_PER_ESCORT`, `ESCOLTA_REAL_*` | 30 / 40 / 20 / 20; 10; 60, 15 | Full-effect spending levels of the Governor, PoE a turn | none: "PoE/turn" | × 4 | — | RATE | A (Governor), P | d |
| 25 | `config.py:1176,1180` `BODEGA_INVEST_RATE`, `MERCHANT_INVEST_RATE`; `config.py:1190` `IDLE_GOLD_LEVY_RATE` (0, off) | 8%, 6%; 0 | Share of surplus cash given to the housing fund each turn | none: "each turn" | 28%, 22% of a constant surplus | — | RATE | L | d |
| 26 | `config.py:1085-1089` `SUBSISTENCE_*` | 0.05 PoE; 0.002-0.004 units | Income and food an unemployed person makes each turn | none: "per turn" | 0.20 PoE | — | RATE | N | d |
| 27 | `config.py:798-799`; `town.py:197` `monthly_rent` | 0.08 | Computed and written to the town snapshot (`town.py:1091`); nothing charges it | month by name; its docstring says "per turn" | 0.32 a person | 0.96 if a month | LABEL | L | b |
| 28 | `governor.py:521-522` `monthly_revenue`; `config.py:508` `GOV_TAX_HISTORY_TURNS` | 4 | Sum of four turns of tax, the yardstick for the Governor's spending mode | month by name (four weeks) | it is a year of revenue | a month | DURATION | N | c |
| 29 | `config.py:504-506` `GOV_RATCHET_*`; `governor.py:527-534` | 2 / 4 / 8 | Chest under 2 × row 28 halves spending ("austerity"); over 8 doubles it | none (multiples of row 28) | austerity until the chest holds 2 years of tax | 2 months | DURATION | L (mode) | c |
| 30 | `config.py:1449-1450` `RESIDENCIA_MIN/MAX_TURNS_IN_HAND`; `residencia.py:71,155` | 0.25 / 3.0 | The residencia passes a chest worth between a quarter-turn and 3 turns of spending | none: "more than three turns of spending lying in the chest is idle money" | reserve allowed: 3 weeks to 9 months | — (week: 2 days to 3 weeks) | DURATION | A (Governor) | c |
| 31 | `cerebro/cerebro_cartagena.py:253-260, 526-531` runway words | 40 / 15 / 6 | Puts a word on cash ÷ cost per turn: "comfortable", "adequate", "tight", "CRITICAL"; flag "EMERGENCY: about N turns of money left" under 6 | none | "comfortable" needs 10 years of costs; "emergency" starts under 18 months | — (week: 40 weeks; 6 weeks) | DURATION | A | c |

### Goods, land and stock
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 32 | `resources.py:779-826` `RESOURCE_DECAY_RATES`; `config.py:1023` bodega × 0.40 | 0 to 8% a turn | Share of every open-air stock lost each turn (`agents/base.py:177`, `buildings/base.py:232`) | week: "Calibrated for a 1-week turn"; cane "ferments within days" | fresh fish loses 28%, bread 19%, cane 10%, grain 4% | 99%, 93%, 73%, 41% | RATE | A (flag "Stock is rotting in the yard") | c |
| 33 | `config.py:941` `BODEGA_STORAGE_FEE_RATE`; `resources.py:830-875` `RESOURCE_STORAGE_VALUE_RATE`; `config.py:932` `STORAGE_FREE_TIER_TURNS` | 0.8%; 0.6-1.5%; 2 | Storage charge on stock each turn, free for the first 2 turns | none: "per turn" | 3.2% of value; free for 6 months | — (week: 42%; 2 weeks) | RATE, DURATION | A (costs) | d |
| 34 | `buildings/farm.py:133,195-213`; `engine.py:1965,2746`; `config.py:1027` `weekly_yield` | — | A variable holding land × yield per turn | week (name; "3 × weekly yield") | per turn | — | LABEL | N | b |
| 35 | `resources.py:65, 559-759` `yield_per_field`; `config.py:581-588` rainfall | 0.4 to 3.0 | Raw units harvested per field every turn, with a fresh rainfall draw each turn (`farm.py:270-298`) | none: "per field per turn" | four harvests a year, every turn alike (no wet or dry season) | — (week: 52) | RATE | A | d |
| 36 | `config.py:618-622` `FARMER_COMMIT_TURNS`; `farm.py:150-151` | 6 | Turns before a farm may reconsider buying land; it does not gate the harvest | month: "a colonial crop cycle takes months"; "growing season" | 18 months | 6 months if a month | DURATION | N | c |
| 37 | `config.py:626,629,639` `FARMER_OVERSTOCK_TURNS`, `_NOSALE_CUTBACK`, `_MAX_HOLD_TURNS` | 4 / 3 / 4 | Backlog, no-sale and holding limits of a farm | none ("storage costs") | 1 year / 9 months / 1 year | — | DURATION | A (flag "nothing sold for N turns") | d |
| 38 | `config.py:511-512` inventory turns; `mill.py:69`, `workshop.py:68` `_BACKPRESSURE_TURNS` (literal, not in config); `config.py:1471` `AGENT_BUY_MAX_TURNS_OF_USE`; `config.py:707-708`; `config.py:1027` | 4; 4; 6; 3 / 2; 3 | Stock a house aims to hold, in turns of use | none | a year of input in store; a BUY order may reach 18 months | — | DURATION | A ("a few turns of input ahead") | d |
| 39 | `config.py:223-256` `TOWN_*_REGEN`, `TOWN_ENDOWMENT_CAP_TURNS`, `_START_TURNS` | 1 to 10; 6; 2 | Goods that flow in from outside each turn, capped at 6 turns' worth | none: "per turn" | × 4 | — | RATE | N | d |
| 40 | `config.py:258-287, 320-323, 343-398, 459-474, 493-494, 559, 974` demand tables | e.g. bread 40 | What households and buildings want each turn | none: "per turn" | bread 160 units for 8,000 people (the unit is not defined) | — | RATE | A (sales) | d |
| 41 | `config.py:531` `CAPITAL_DEPRECIATION`; `buildings/base.py:362` | 0.03 | Share of a building's capital lost each turn | none: "full replacement ~33 turns" | 11.5%; "33 turns" is 8 years | — (week: 80% a year) | RATE | N | d |
| 42 | `config.py:555` `TOOLS_CONSUMPTION_RATE` | 0.10 | Tools used up per batch | none: "~10 productive turns" | 0.4 a batch line | — | RATE | A (stock) | d |
| 43 | `config.py:176-178` `PRICE_NUDGE_*`; `market.py:1118` (15% a turn, literal); windows `market.py:1132` (5), `governor.py:185` (10); `world.py:337-366` (±1.5%, 12%, −8%, literals) | 15%; 5, 10 | How far a price may move in a turn; averaging windows | none | a price can move 15% a season | — | RATE | A | d |
| 44 | `resources.py:704` "per worker-day"; `cerebro_cartagena.py:166` "not in market days"; `house_memory.py:537` "daily orders" | — | A comment, a persona line, a reflection prompt | day | — | — | LABEL | A (two of them) | b |

### Sea, ports and news
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 45 | `world.py:198-212` `TRADE_ROUTES` (docstring 20-25) | Havana 4, Portobelo 2, Maracaibo 3 | Turns a merchant house's cargo is at sea one way (`merchant.py:397,434`) | none: "turns at sea" | Havana a year each way; Portobelo 6 months | — (week: 4 and 2 weeks) | DURATION | A, P | c |
| 46 | `config.py:1259-1267` `EXPORT_PORTS`, `config.py:1254` `SHIP_TRANSIT_TURNS`; `player.py:354` | Havana 4, Portobelo 3, Veracruz 6, Lima 10, Sevilla 14; 5 | Turns a player's ship is away, there and back | none: "(round trip)" | Seville and back 3.5 years; Havana 1 year | — (week: 14 and 4 weeks) | DURATION | P (`play_server.py:4995`) | c |
| 47 | `config.py:123` `IMPORT_TRAVEL_TURNS`; `engine.py:1030,2200` | 4 | An ordered import lands 4 turns later, whatever the port | none | 1 year | — | DURATION | L | c |
| 48 | `config.py:101` `IMPORT_FREQUENCY_TURNS`; `events.py:429`; `config.py:1004` charter fallback | 10; 3 | A foreign cargo of three goods lands every 10th turn | none | one every 2.5 years | — (week: every 10 weeks) | DURATION | A, P | d |
| 49 | `config.py:856` `PIRATE_BASE_RISK`; `world.py:133-134, 165-166` piracy and storm | 5%; 2-6%, 1-2% | Risk per turn at sea, compounded over the leg | none: "5%/turn"; "per turn at sea" | per voyage, not per year: Havana leg 15% | — | RATE | A, P | d |
| 50 | `world.py:17` "Silver fair (feria), only 3 months/year" | — | Docstring; no code opens or closes a fair | month, year | — | — | LABEL | N | b |
| 51 | `agents/dye_importer.py:10-19, 198` "Port day N", "8%/turn" | — | Module imported by no code; its `IMPORTER_*` constants are not in `config.py` | day | — | — | LABEL | N | b |
| 52 | `config.py:1458` `INTEL_REVEAL_TURNS` (`engine.py:1738` "as it did by ship"); `config.py:1464` `SPY_COOLDOWN`; `politics.py:44` `SMUGGLE_MEMORY` | 3; 3; 8 | Turns before a house learns what the books held; before it may spy again; an inquiry's reach | none | 9 months; 9 months; 2 years | — | DURATION | A | d |

### City, events and health
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 53 | `config.py:1298-1304` `GROWTH_RATE_BY_TIER`; `engine.py:2804-2808` | 4 / 3 / 2 / 1.5 / 0.8 % | Population added each turn the city is content and housed | none: "per-turn fractional population gain" | up to 17 / 12.6 / 8.2 / 6.1 / 3.2 %. Run: 8,000 to 10,145 in 40 turns (seed 1700), to 8,876 (seed 42) | — (week: 669% to 51%) | RATE | A, P | c |
| 54 | `config.py:1294-1295` `EMIGRATION_RATE`; `engine.py:2827-2833` (every 2nd crisis turn, literal) | 2% | People who leave after two unhappy turns | none | up to 4% | — (week: 41%) | RATE | P, L | d |
| 55 | `config.py:1282` `HAPPINESS_ROLL_TURNS`; `config.py:1162-1164` promotion streak and rate; `config.py:789-794` slum penalty | 3; 3, 2%; 5% | Smoothing of contentment; turns of full savings before 2% of a stratum moves up | none | a shock keeps 20% of its weight after a year | — | RATE | A (mood) | d |
| 56 | `config.py:819-822` `SLUM_DECAY_*`; `engine.py:2309-2332` | +2% to −1% | Housing capacity lost or gained each turn by sanitation spending | none: "per turn" | 8% to −4% | — (week: 104%) | RATE | P | d |
| 57 | `config.py:806-812` `DISEASE_RISK_*`, `DISEASE_DURATION_*`; `engine.py:2266-2294` | 15 / 5 / 1 / 0.1 %; 3 to 8 | Chance each turn of an outbreak, and how long it cuts labour by 15% | none: "risk/turn" | 48 / 19 / 3.9 / 0.4 % a year; lasts 9 months to 2 years | — (week: 100 / 93 / 41 / 5 %; 3 to 8 weeks) | RATE, DURATION | P | d |
| 58 | `events.py:95-236` `EVENT_TABLE` (one draw a turn, `engine.py:1830`) | weights 0.02-0.08; null 0.46 of 0.96; durations 1-3 | Chance each turn of each shock | none: "roughly 46% of turns pass without a notable event" | about 2 events a year; pirate raid every 3 years, fever every 5, earthquake every 8 | — (week: 27 events, 2.7 fevers, 1.6 earthquakes a year) | RATE | A, P | d |
| 59 | `events.py:144-152` "Holy Week" | weight 0.04; 1 turn; demand × 0.3, labour × 0.4 | A random turn in which the city buys 30% and works 40% | day: "no trading for three days" | once every 6 years; costs 70% of a season's trade | once a year, three days | RATE, DURATION | A, P | c |
| 60 | `events.py:89` comment; `events.py:168-176` "Spanish Treasure Fleet" | weight 0.06; 2 turns | A random draw that raises demand for two turns | year: "flotas de Tierra Firme, annual cycle" | one fleet every 4 years, in port 6 months | one a year | RATE | A, P | c |
| 61 | `config.py:1433` `MORTALITY_FEVER_MULT`; `engine.py:1734`; `events.py:136-144` (fever lasts 3 turns) | 3.0 | Triples deaths if a fever event is active on the one turn in four when deaths are rolled | year: "in a year of yellow fever" | an outbreak of 3 turns counts as a fever year 3 times in 4. Run: fever active 1 turn of 40 (seed 1700), 7 (seed 42) | — | DURATION | L | c |

### Agents, offices and runs
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 62 | TTLs: `config.py:1390, 1453, 1422, 1410, 1413`; `cabildo.py:29-30`; `config.py:95, 1247, 700`; `politics.py:31` half-life; `politics.py:225-226` (12, literal) | order 3; offer 4; petition 8; gremio 6, ban 12; motion 2, tasa 8; recovery 5; respawn 8; hire lock 4; favour 8 | Turns an order, offer, petition, proposal, price cap, ban or lock lasts; turns for a gift to count half | none | 9 months; 1 year; 2 years; 18 months, 3 years; 6 months, 2 years; 15 months; 2 years; 1 year; half-life 2 years | — (week: a gift is worth 1% after a year) | DURATION | A | d |
| 63 | Cadence and run length: `cerebro_cartagena.py:1444,1447` (reflect 10, decide 3); `house_memory.py:26-27,128-129`; briefing lines 888, 908, 928, 960; quotas `politics.py:30,32,33`, `config.py:1455,1460`; `config.py:1319,1338-1377` turns 50 / 80 / 150; `tools/golden.py:8-9` | see left | How often a house is asked, how far it plans, how many acts a turn, how long a run is | none (`house_memory.py:19`: "Nothing here assumes how long a turn is") | a house decides every 9 months and reflects every 2.5 years; the Governor hears 8 cases a year; runs of 12.5 / 20 / 37.5 years; the golden run is 10 years | — (week: runs of 1 to 3 years) | DURATION | A, P | d |

### Texts with a week in them
| # | Where and name | Value | What it does | Clock it assumes (words) | Per year at 4 turns | Under its own clock | Kind | Seen | Grp |
|---|---|---|---|---|---|---|---|---|---|
| 64 | `cerebro/cerebro_cartagena.py:1235-1269` offline writer | — | Lines a house speaks when no model is called | week: "semanas de plata, no meses", "Tres semanas con existencias", "¡Buena semana!", "La semana cierra" | — | — | LABEL | P, spectator, journal | b |
| 65 | `play_server.py:3906` petition text | — | A petition shown to the player | week: "Llevamos semanas sin trabajo estable" | — | — | LABEL | P | b |

The player's page otherwise says only "turno" (`play_server.py:721, 805, 1048, 1092, 4801`): it never tells the player how long a turn is. Agents are told the length in one line only (`people.py:225`).

## Groups
**(a) Already a season — 12 rows:** 1-12. Everything that reads `TURNS_PER_YEAR`, plus the cabildo's literal 4 and two texts.

**(b) Label only, wrong word, no figure affected — 9 rows:** 13 (the interest comment says a week; the figure itself reads well at a season), 18, 27, 34, 44, 50, 51, 64, 65.

**(c) Real mismatch — 15 rows** (28 and 29 share a line):

| Row | Why | It contradicts | Evidence that would settle it |
|---|---|---|---|
| 32 spoilage | Fresh fish keeps 72% after a year; cut cane loses 2.5% a season | Its own comment (one week) and row 1 | A ruling on E4; then keeping times per good from a cited source |
| 45 routes | A year to Havana, six months to Portobelo | Row 46 and the benchmark below | Sailing times between the named ports from a cited source |
| 46 player ports | Havana and back in 4 turns for the player, 8 for a merchant house; Portobelo 3 against 4 | Row 45, at any turn length | Which table is meant to hold; one source for both |
| 47 import travel | Portobelo is 2 turns by route and 4 as an import | Row 45 | Same |
| 31 runway words | "Emergency" below 18 months of costs; "comfortable" at 10 years | Row 2 in the same briefing; row 30 | How many turns of costs houses hold when they fail: a count from the golden run |
| 28-29 Governor's yardstick | "Monthly" revenue is a year's; austerity until two years of tax are in the chest. Run: austerity in 36 of 48 turns | Row 30 | The same run with the mode and the residencia count side by side for more seeds |
| 30 residencia reserve | Above 9 months of spending the chest is "idle" | Rows 28-29. Run: 11 turns counted idle, 3 of them while in austerity | Same |
| 20 situado | Called an annual remittance, paid every turn: 2,400 a year | Its own comment | A cited figure for the plaza's situado and how often it came |
| 19 wage | 6 PoE a worker a year beside one-off prices that do not scale with the turn: a workshop 500, a field 80, a spy 40 | Rows of fixed prices (`config.py:614, 906-909, 1462`) | What one "worker" and one unit of a good stand for; a cited day wage |
| 53 growth | Up to 6-17% a year, on a clock of its own | Rows 3-4 (families die and are born yearly; the city grows per turn, and the two are not linked) | A cited population series; a ruling on whether families and the city share one demography |
| 36 crop cycle | "Months" is 18 months, and the lock does not gate the harvest | Row 35 (a harvest every turn) | Crop cycles per good from a cited source |
| 59 Holy Week | Once every 6 years, and three days cost most of a season | The calendar (yearly) and its own text | A ruling on whether calendar events are drawn or scheduled |
| 60 fleet | "Annual cycle" drawn at 6% a turn: one every 4 years | Its own comment | Same; how often the galeones came c. 1600, cited |
| 61 fever year | "A year of fever" is tested on one turn in four | Row 58 (the event lasts 3 turns) | A ruling on what a fever year is |

**(d) No clock stated; not judged — 29 rows:** 14-17, 21-26, 33, 35, 37-43, 48, 49, 52, 54-58, 62, 63. Each is a count of turns or a rate per turn with no word for its length. Several read sensibly at a season (41 capital wear, 58 event frequency); none can be called right or wrong without a benchmark or a definition of the unit.

## Historical benchmarks
- Alcaldes ordinarios elected each 1 January for one year. **sourced:** en.wikipedia.org/wiki/Alcalde_ordinario; britannica.com/topic/cabildo-local-government (search summaries). Agrees with row 8.
- The residencia was held when an official's term ended. **sourced:** britannica.com/topic/residencia (search summary). Length of a governor's term: **to verify**.
- Censo credit at about 5% a year. **sourced:** search summary of a Cambridge University Press article on Mexican church lending ("usual interest rate of 5 per cent per annum") and a Chilean legal-history page; I did not open them. Compare row 13: 8.2% a year at 4 turns.
- Seville to Cartagena or Portobelo took no less than six weeks; the Tierra Firme ships left around August-September and wintered at Cartagena. **sourced:** repositorio.banrep.gov.co document and worldhistory.org/Spanish_Treasure_Fleets (search summaries). Compare rows 45-46.
- Cartagena about 6,000 people in 1630. **sourced, weakly:** en.wikipedia.org/wiki/Timeline_of_Cartagena,_Colombia (secondary; origin not confirmed). `TOWN_POPULATION` is 8,000.
- **To verify** (no source found or none sought): a labourer's day wage; the size and timing of the situado; the length of the Portobelo fair; sailing times inside the Caribbean; how often the fleets came c. 1600; keeping times of goods; crop cycles; yellow fever at Cartagena as early as 1600.

## Pairs that must agree in time
1. **Loans:** interest (13) with repayment (14), longest term (16), rate cap (15), rule rates and grace (17).
2. **The year:** `TURNS_PER_YEAR` (1) with the cabildo's literal 4 (8), the first election (9), the residencia (7), the yearly rolls (2, 6) and the skill comment (10).
3. **Voyages:** routes (45) with player ports (46), import travel (47), import frequency (48), risk and insurance per turn at sea (23, 49), ship upkeep (23), news "by ship" (52). Whether cargo spoils at sea: not checked.
4. **Stock:** spoilage (32) with storage fees and the free tier (33) and the stock targets (37, 38, 39).
5. **The Governor's chest:** the four-turn yardstick and its thresholds (28, 29) with the residencia's reserve band (30) and the situado (20).
6. **People:** city growth and emigration per turn (53, 54) with deaths and births per year (3, 4), outbreaks (57), the fever event and the fever year (58, 61).
7. **Flows against one-off prices:** wages, overheads, situado and demand per turn (19-22, 40) with prices that do not scale: buildings, land, ships, the spy's fee, the largest fine (500), the rule loan (275), the residencia's gift limit (300 a term).
8. **Offices:** cabildo term 4 with tasa 8 and motion 2; residencia 12 with the gifts window 12 and the favour half-life 8 (62).
9. **How often a house speaks:** asked every 3 turns with orders that lapse after 3, offers after 4, petitions after 8, forecasts scored at 3 (62, 63).
10. **Cash words:** the runway bands (31) with the recovery cooldown and the hire lock (62).
11. **Calendar events:** weights per turn (58) with their own texts: "annual cycle" (60), "three days" (59), "this quarter" (11).
12. **One figure in two places:** `WORKER_UPKEEP` in `config.py:518` and the literal in `play_server.py:4468`.

## Acknowledged
None met.

## Checked and sound
Everything that reads `TURNS_PER_YEAR` agrees with it. The run shows 10 people-years in 40 turns and 25 in 100; the residencia falls every 12 turns and elections every 4.

## Not checked
- `play_server.py` was searched, not read: whether "por 3 turnos" (l.3356) and "por 10 turnos" (l.3868) drive arithmetic.
- Files outside the list (`gremios.py`, `intel.py`, `messages.py`, `petitions.py`, `relations.py`, `trade_policy.py`, `player.py`, `export_html.py`, `spectate.py`) only where a listed file pointed to them.
- Units: nothing defines what one worker or one unit of a good stands for, so rows 19, 35 and 40 cannot be judged.
- Whether cargo at sea spoils; who reads each turn-log key on the player's page.
- No source document was opened; benchmarks rest on search summaries.

## Asks
1. Is a turn a season everywhere, or only for people and offices (E4)? Options: season everywhere; a shorter turn with offices rescaled; two clocks, stated.
2. Are calendar events (Holy Week, the fleet, the fair) to be scheduled by the year or drawn at random? Options: scheduled; random with yearly odds; left as they are.
3. Which voyage table holds, the merchants' or the player's? Options: one table for both; two on purpose, stated.
4. Do the families and the city share one demography? Options: linked; separate, stated.

## Next
Next: Bruno - the Governor's chest: spending mode against the residencia count, turn by turn, for several seeds.
Next: Laura - `docs/project/DECISIONS.md` "Still open" 1 lists four week sites and two month sites; this note finds more (rows 18, 28-31, 36, 59-61).

## State I left
Scratch subfolder `_crew_scratch/danilo/` deleted. `_crew_scratch/bruno/` and `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_a-year-measured.md` (another agent's, appeared while I worked; not read) seen and left. `logs/` unchanged by my runs. No tracked file edited; no git command that writes.

## About my brief
- The brief says the turn and the year "have no entry" in the ontology; an inventory like this one has no home there either.
- The three groups asked for do not cover a count of turns with no word for its length; I added (d) so as not to force 29 rows into (a) or (c).
