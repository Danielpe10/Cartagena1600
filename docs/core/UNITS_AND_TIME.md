# Units and time: what a worker, a unit and a turn stand for

**Status:** ruled by Daniel on 2026-12-03 (E11 men, E12 grain, E13 two clocks) and 2026-12-04 (E14 to E21). Of the nine places in the last table, rows 1 to 6 and 8 are built, row 7 is left as a balance choice (E19), row 9 is open. Reviewed by the crew on 2026-12-04 (six notes in `reviews/`); the corrections are in the rows below · **Owner:** Daniel · **Evidence:** `docs/archive/reviews/2026-12/2026-12-03_c16-definitions_time-inventory.md` (every clock in the code), `docs/archive/reviews/2026-12/2026-12-03_c16-bridge_a-year-measured.md` (a year of the city, measured), `docs/archive/reviews/2026-12/2026-12-03_sources_benchmarks-read.md` (figures read in the documents, with page and quote).

**Since E80 (2026-12-21, `STAPLES_DESIGN.md`):** the price anchor below is maize's. In the game `grain` is now wheat, which comes only by sea; maize took grain's base price (1.0), so a unit of maize is the fanega of the anchor, and a unit of grain a fanega of wheat. Maize's yield is its own: 9.0 a field against wheat's 1.5 (`resources.MAIZE_CHAIN`).

## The finding in one paragraph

The physical economy already agrees with itself and with the sources, **if a turn is about a week**: a unit of grain is a fanega, a worker is one waged person, a piece of eight is a piece of eight, and the market is the paid layer of the town, about one person in seven. What does not fit a week is the slow layer: the people module, the offices and credit, which count 4 turns to a year. So the code holds two clocks, and each is right for its own layer. The cheapest honest rule is to say so.

## The anchors, and how the game sits against them

| Anchor | Read in the sources | In the game today | Verdict |
|---|---|---|---|
| Price of grain | Maize at Cartagena, 1587-90: 10 to 20 reales a fanega, so 1.25 to 2.5 pieces of eight | 1.28 a unit | **A unit of grain is a fanega** (81 to 90 pounds) |
| A day's hire | 4 reales at Cartagena in 1610 (enslaved hands, paid to the owner); 1 real inland (Bogotá 1635, Mexico City 1600) | 1.69 a turn = 13.5 reales | **A week's pay** at about 2.25 reales a day over six days, between the inland and the port rate. As a season's pay it would be 0.15 reales a day |
| A person's food | A 1607 ration: a fanega of maize among 62 daily rations, so 5.9 fanegas a year, 0.11 a week | The market sells 0.017 units a head a turn | As a week, the market feeds about 15% of the town. As a season, about 1% |
| Who is paid | 4 persons to a householder | 282 waged hands | 282 hands keep about 1,100 people: the same 13 to 15% of the town the food market feeds |
| Voyages | Cartagena to Havana about two weeks | Portobelo 2 turns; Havana was 4 for merchant houses and is 2 since row 4 below | Weeks, roughly. As seasons: six months and a year |
| Crown money | The galleys' situado alone: 55,147 pieces of eight a year, 1580-1608 | 600 a turn | As weeks, 31,200 a year: the same order of size (the two are not the same payment). As seasons, 2,400 |
| Interest | Censo 7.14% a year by law until 1608, 5% after | 2% a turn | **A season**: 8% a year (simple interest, E18). As a week, 104% |
| Offices | Alcaldes elected each year (from a search summary; not read in a document) | Cabildo term 4 turns | **A season** |
| Families | A year of age each year | A year of age every 4 turns | **A season** |
| Town growth | 300 householders in 1579, about 1,500 in the early 1600s | 0.47% a turn | **A season**: 1.9% a year. As a week, 28% |

Not found in any document read, so not anchored: a free labourer's wage at Cartagena in 1600, maize yield per hand, a weaver's output, the sailing time to Portobelo, the garrison's cost in 1600.

## The proposal

**1. Men.** One worker is one waged person. The houses' payroll is one layer of the town, about a seventh of it. Everyone else lives on their own account: own work, household labour, day work, bondage, the Crown's pay. Full employment is not an aim of the game (ruling E10). Enslaved labour and the garrison are not modelled yet (S5); until they are, they sit inside "own account".

**2. Goods.** A unit of grain is a fanega. Each other staple gets its unit stated from its price and recipe against grain, in one table in `c1600/sim/config.py`: flour, bread, fish, meat, cloth, clothing. Bread at 15 pieces of eight a unit cannot be a loaf (a 1.5 pound cassava loaf cost half a real): it is closer to a load of 360 pounds. To be worked out good by good, with no price moved.

**3. Money.** A piece of eight is a piece of eight: 8 reales.

**4. Time: two clocks, declared.** *A turn shows one week of the market and moves the calendar one season.*
- **Flows are a week's worth:** wages, yields, sales, spoilage, voyages, the situado, taxes collected.
- **The calendar is a season's worth:** ages, births and deaths, terms of office, the residencia, interest, the town's growth.
- A game year is therefore four market weeks. Per-year totals of flows are compressed 13 times on purpose, and are never compared with a source. Per-turn flows are compared with a week; calendar rates with a season.

This is what the code already does. The alternatives move far more:
- **A week everywhere** (52 turns a year): the economy stays, but a 400-turn game is under eight years, so marriages, heirs and successions all but leave the game.
- **A season everywhere:** the calendar stays, but every wage, yield, voyage and spoilage rate is wrong by about 13 times and must be re-tuned against sources we mostly do not have.

## What still has to be fixed under the two-clock rule

These are the places where the two clocks touch, or where the code contradicts itself at any turn length. Each is its own small change with its own golden update.

| # | Where the clocks meet | Today | To decide |
|---|---|---|---|
| 1 | Debt against income | **Measured 2026-12-04, then ruled (E18): the rate stays a season's, interest is simple, on the principal still owed.** Built on branch `rulings-1204b`. Alone, four seeds, 320 turns: open debt 11,020 to 4,505 a seed, failed houses unchanged, the city's figures do not move before turn 160 (Tomas's note of 2026-12-04). With E20 as well: open debt 5,444 a seed, failed houses 2.0 to 2.5 of 39. The measurement (`docs/archive/reviews/2026-12/2026-12-04_c16-bridge_debt-against-weekly-income.md`). A loan is about 13 times heavier against income than a season's interest means (14.6 times against the censo). In play it changes nothing before turn 160 and about one house in 39 after. Interest is not what sinks borrowers: they are losing money when they borrow, and the 8% repayment takes four times the cash the interest does. Loans are rarely repaid, and unpaid interest piles up on the book | Built. The 8% repayment is untouched |
| 2 | The Governor's chest | **Built 2026-12-03 and 2026-12-04.** One yardstick: he and the residencia both measure the chest in turns of his own spending (the garrison and his works). Caps raised on Daniel's ruling (E16): what he holds above 1.5 turns of spending (the ratchet's existing threshold) is spent on works over 4 turns (the builder's number). A work's effect still stops at its base: more pay buys more paid hands, not more effect. Housing is paid only what its build fund can hold. Four seeds, 160 turns: chest 16,659 to 4,504; turns the residencia counts idle 113 to 36 of 160 | Built. A Governor agent may order what the rule may spend (A14, 2026-12-04). Open: the residencia's count leaves out the food he buys outside |
| 3 | Agents' cash words | **Built 2026-12-04 (branch `clocks-words`).** The warnings count turns of costs, which are weeks of costs under the two clocks, so they stand. The briefing's world rules now state the two clocks in three lines, so "a year is 4 turns" no longer contradicts them | Done |
| 4 | Voyage tables | **Built 2026-12-04 (branch `clocks-voyages`).** One table, `config.SAILING_TURNS`, one way in turns: merchants' routes and the player's ports both read it. Havana is 2 for both, as sourced (it was 4 one way for merchants). The player's Portobelo round trip is 4 (was 3). Over 60 turns: contentment unchanged; exports up 20% to 39% and outbound Havana legs 2 to 2.5 times as many, by set of seeds. A house run by the model is asked more often (see row 5). Left: Portobelo, Maracaibo, Veracruz and Lima have no source; ordered imports still take 4 turns from any port (`IMPORT_TRAVEL_TURNS`) | Source the four; decide on imports |
| 5 | Calendar events | **Built 2026-12-04, ruled by Daniel (E14): scheduled by the year.** Holy Week every year in season 2 (since E81, 2026-12-22, it halts work and trade, not eating); the fleet in season 3 in 65% of years, one draw a year (it left Spain April-May and Cartagena June-August). The briefing tells agents what is coming. **E15, ruled the same day: an event wakes a house the first time only**, counted from the first one the house has three turns of books for (Holy Week of turn 2 does not count). Casa Aguirre, cadence 3, four seeds, 60 turns: asked 32.25 times before E15, 30.75 after; in 15 turns, 11 before and 10 after | Done. The fleet's season can be moved |
| 6 | Words | **Built 2026-12-04 (branch `clocks-words`).** `weekly_yield` and "calibrated for a 1-week turn" are right under the two clocks and stay. `monthly_rent` is `rent_per_turn` (the log key too); `monthly_revenue` went with row 2; the situado comment says a turn's share; the interest comment says 8.2% a year. No figure moved | Done |
| 7 | Sales tax | The Governor's rule sets 6 to 7% on average. The one source read for Cartagena is a single clause: after the town took the alcabala for a fixed yearly sum in 1602, "aunque la ciudad siguiera cobrando el 2 %" (Ruiz Rivera 2007, PDF p. 13). The clause has no date of its own; the same author records a separate 2% on imports for the Turbaco water works, and a governor after 1645 argued to lower the alcabala "to 4% only". Daniel asked where the 2% comes from; on hearing it, **he ruled to leave it (E19, 2026-12-04)**: 6 to 7% is a balance choice, not a historical claim | Done. The rate is not sourced |
| 8 | Rent | **Built 2026-12-04 (branch `rulings-1204`), ruled by Daniel (E17): charge it.** One rent a turn per waged person; under E11 a waged person keeps a household, so it is one rent per household. Paid from the pooled purses of the poor and the middle stratum (so people on their own account and soldiers pay a share), received by the high stratum, never more than a quarter of the payers' purse in a turn. 0.08 against a wage of 1.69 is 4.7% (5.3% against the upkeep of 1.5); the family budget in the sources allows 5%. About 25 pieces of eight a turn. It moves money between strata outside the ledger's named flows and shows in the turn log as `town.rent_paid`; the stock does not move | Built. Who pays and who receives stand as built (Daniel, 2026-12-04, "keep it as is") |
| 9 | Town and families | The town grows by a rule; the 39 families have births and deaths | One demography or two, stated |

## Rulings (Daniel, 2026-12-03 and 2026-12-04)

1. One worker is one waged person, and the market is the paid layer of the town: **yes** (E11).
2. A unit of grain is a fanega, and the other staples are stated against it: **yes** (E12).
3. **Two clocks, declared** (E13).
4. First of the nine: the Governor's chest (row 2).
5. Calendar events are scheduled by the year (E14, 2026-12-04).
6. A calendar event wakes a house the first time only (E15, 2026-12-04).
7. The Governor's caps are raised (E16), rent is charged (E17, row 8), the employment gauge and the farm surge rule are removed (E10), debt is measured before it is ruled (E18, row 1). All 2026-12-04.
8. The sales tax is left at the rule's 6 to 7% as a balance choice (E19, row 7); interest is simple (E18, row 1); contentment is what a class got against its basket (E20); a work's effect stops at its base (E21); rent stays paid from the pool and received by the high stratum (E17, row 8); a Governor agent may order what the rule may spend (A14, row 2). All 2026-12-04.
