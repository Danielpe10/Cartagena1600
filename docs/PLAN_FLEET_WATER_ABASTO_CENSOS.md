# Cartagena 1600 — the fleet's people, water, the abasto and censos: a plan

**Status:** plan, 2026-12-16. Daniel's answers of the same day are rulings E41-E44 (§6). **Step 1 merged** (pull request 95, with promotion per head, E45-E47). **Step 3 built** on branch `abasto-obligado` (Daniel asked for it before step 2, 2026-12-17; it did not need water's inspection, since the Fiel Ejecutor is not built yet); E48. Steps 2 and 4 not started; handoff in `HANDOFF_2026-12-17_abasto.md`. · **Owner:** Workstream A (simulation) · **Read with:** `ECONOMY_REVIEW_2026-12-09.md` §8b (the obligado), `SOCIETY_FAITH_INQUISITION.md` S4 (censos, capellanías), `NEEDS_DESIGN.md` (needs satisfied by goods), `UNITS_AND_TIME.md` (a turn is a week of market and a season of calendar, E13).

**Where it came from.** A review of a world-building bible for Cartagena c. 1600 (2026-12-16, in session). Of its ideas Daniel chose four: the convents as the city's bank (*censos*), the city that doubles when the galleons are in (*tiempo de galeones*), the meat supply and its price-fixing (*abasto*), and water from cisterns (*aljibes*).

## 1. What each step builds on

| Step | Already built | Missing |
|---|---|---|
| 1 Fleet's people | The fleet comes in season 3, two years in three (`events.calendar_events`, E14), as a flat `demand_mult=1.8` on all consumer demand for 2 turns; a fever year triples deaths (`MORTALITY_FEVER_MULT`); class purses (E39) | Bodies: people who land, eat, lodge, spend money they brought, and leave |
| 2 Water | Seasons; the Cabildo's tasa, read by the market | Water as a good, the cistern as a building, a dry season |
| 3 Abasto | Tasas voted in the Cabildo (`cabildo.py`), the Cabildo's brake on a necessity's price (A27), voters who lean by their own goods; livestock → cured meat; the obligado designed in `ECONOMY_REVIEW_2026-12-09.md` §8b | The auction, the contract and its duty, the Fiel Ejecutor |
| 4 Censos | The debt book (`politics.DebtBook`), loans between houses, the quiebra path that writes loans off | A convent lender, loans on a building, seizure of the building |

Order: **1 → 2 → 3 → 4.** The fleet makes the demand water and meat must meet; water uses the season clock step 1 leans on; the abasto reuses the inspection water needs. Each step is its own branch, conserves money (every peso through `ledger`), updates the golden run with a reason, and has c16-qa before its pull request. New terms go to c16-definitions; new verbs follow `AGENT_SYSTEM_DESIGN.md` and are listed in `studio/ontology.json`.

## 2. Step 1 — the fleet's people (*tiempo de galeones*)

The city of c. 1600 had 4,000-6,000 settled people and swelled to 10,000-15,000 while the galleons were in. The game's town is 8,000; the fleet brings **4,000** (E42).

- **Who.** `config.FLEET_PEOPLE` = 4,000, split by `FLEET_PEOPLE_SHARE` into the three classes (mostly poor: sailors and soldiers; some middle: officers and passengers; a few high: fleet merchants). They are not `town.population`: they are not born, do not die, do not work and do not vote. They stay while the fleet's event lasts.
- **What they buy.** While their class's stake lasts (once it is spent they stay ashore but buy nothing from the next turn; on the turn it runs out they may spend past it; QA 2026-12-16, F2 and R2), they count as consumers of their class: the class's headcount in demand (`needs.headcount_ratio`, `Town.consumer_demand`) is its residents plus its visitors. This replaces the flat 1.8 on everyone.
- **Their money.** On landing each class's visitors bring a stake from abroad into the class's purse (`ledger.outside(EXTERIOR, …)`). Each turn their share of the class's spending is taken from the stake. When the fleet sails, what is left of the stake leaves with it, through the same outside account. No peso is made or lost.
- **Contentment.** Theirs is not counted: a class's contentment is its residents' share of what the class bought (QA 2026-12-16, F1).
- **Lodging.** A share of them sleep ashore (`FLEET_LODGED_SHARE`); they press on housing, so rents rise (`rent_pressure`) and the slum index with them.
- **Fever.** While the fleet is in, a yellow-fever outbreak may start (`FLEET_FEVER_CHANCE`, more with crowding). Later, with `character.py`: a newcomer head (*chapetón*) dies of it more often than one born here.
- **Agents.** The calendar line of the briefing says when the fleet comes, how many land, and what follows: more buyers and dearer rents while it stays, and that they sail with it. Houses already are not woken by the fall they have lived through (E15).
- **Stream.** The turn log's town section carries the visitors; `/spectate` can thicken the waterfront crowd from it (art workstream).

## 3. Step 2 — water and cisterns (*aljibes*)

Water is **a good** (E43), not a gauge.
- **Supply.** An *aljibe* is a building whose stock the rains fill in seasons 3-4 and that is drawn down in seasons 1-2 (the dry season, December to April). Convents and some high houses own them. Water-carriers (*aguadores*) bring dearer water from outside the island; their pay goes to a household stratum.
- **Demand.** Every class needs it (in `NEEDS_DESIGN.md` terms, a need with one good and almost no elasticity), the fleet's visitors too, and each ship takes water before it sails (*aguada*).
- **The story.** In a dry year prices climb and owners can hold water back. The Cabildo can set a tasa; a cap without supply makes a shortage.
- **Agents.** No new verb: PRICE, STOCK, DUMP and BUILD apply. One briefing line: how full the cisterns are, turns to the rains.

## 4. Step 3 — the abasto, for any staple (meat first)

Built on the obligado of `ECONOMY_REVIEW_2026-12-09.md` §8b, which comes after licences (E38). **Meat first, but the machinery is written for any staple** (E44): one table in config lists the goods under an abasto, each with its term, its duty per turn and its fine. Meat (`cured_meat`) is the first row; bread, water and others are rows added later, not new code.
- **The auction.** Each term the Cabildo auctions each listed good. Houses bid the price they will sell at; the lowest wins. The winner alone sells that good to the town, at that price, and must put the duty on sale each turn or pay the fine (to the Cabildo's account).
- **The conflict of interest.** A seated councillor who owns the herds votes on the tasa and on the auction; holding cattle back before an auction is open to any house and shows in its books.
- **The Fiel Ejecutor.** An office that rotates among the seated houses. Each turn it inspects one seller of a listed good; a sale above the contract or the tasa is fined. Catching a breach earns Honra; a gift that buys a blind eye earns Sombra (gifts and favour as in `politics`).
- **Verbs.** `BID_ABASTO <good> <price>`; for the officer, `INSPECT <house>`.

**Built (branch `abasto-obligado`, 2026-12-17): the auction, the contract and the duty; the Fiel Ejecutor and `INSPECT` are not built yet.** `c1600/systems/abasto.py`; the table is `config.ABASTO_GOODS`, with meat its one row. The builder's readings, for Daniel to confirm:
- **The verb is `BID`, not `BID_ABASTO`.** The wall's verb takes a staple's name in place of `muralla` (`BID carne 7`). One verb for every auction.
- **Only a house that makes the good may bid.**
- **The contract price is a cap, not a fixed price, and the obligado is first among equals, not alone.** He asks no more than his bid; the town buys his meat before any offer at the same price. A rival cheaper than his cap sells first, and what it sells is off his duty (QA 2026-12-17, F3/F4: put first even when dearer, he sold dear while a cheaper rival sold nothing, and the clearing stopped before the cheaper offers). **Ruled E48 (Daniel, 2026-12-17): "first among equals is fine".** Pinned to his price and alone in the plaza, the 1600 butcher (the town's only maker of meat) sold dearer than the free plaza and left the town short (probes in the journal, 2026-12-17).
- **The duty.** It is 40% of the town's usual demand for meat, counted on a running balance: a short turn is one more than a turn's duty behind. The fine goes to the Governor's treasury, as a guild's fine does. Three short turns forfeit the contract and bar the house for 8 turns.
- **Rule-driven makers bid only if they already sell the town the duty, and only while the plaza's price is under the ceiling.** Without these two gates the butcher took contracts he could not fill, and the fines took the gold he needed for livestock.
- **The ceiling is 1.05 of the usual price and the floor 0.75.**

## 5. Step 4 — censos, the convent as lender

Built **now, before S4 and the tribunal** (E41), with a lender of 1600: a convent (the tribunal comes in 1610). S4's capellanías later feed the same fund.
- **On a building.** A house borrows against one of its buildings; it cannot sell that building while the censo is open.
- **Interest without end.** About 7.14% a year (the legal rate until 1608; 1.785% a turn at 4 turns a year) until the house redeems the principal (`REDIMIR`). No due date.
- **Default takes the building.** After `CENSO_ARREARS_TURNS` turns of unpaid interest the convent takes the pledged building; the quiebra path seizes it instead of writing the censo off.
- **Where the money goes.** The convent's fund counts in the money stock. Its interest pays the clergy (middle stratum) and church works (the cathedral). Sinks pay someone.
- **Why it matters.** A long, cheap loan for houses short of cash but holding buildings; a failure with a visible cause. `tools/agent_eval.py` measures houses bankrupt by turn 100 before and after.
- **Verbs.** `CENSO <building> <amount>`, `REDIMIR <censo>`; rule houses take one when short of cash with an unpledged building.

## 6. Daniel's answers, 2026-12-16 (in session)

| Ruling | Question | Answer |
|---|---|---|
| E41 | Censos now, or after S4's capellanías and the tribunal? | Now ("1. now"), with a convent lender |
| E42 | How many people does the fleet bring? | 4,000 to start ("4000+ok") |
| E43 | Water a traded good or a city gauge? | A good ("good") |
| E44 | The abasto for meat only, or meat and bread? | Meat, "but we need to scope to be for more goods": the machinery serves any staple |

## 7. Facts to check from the bible before they enter the game

The Convento de Santa Clara was founded c. 1617-1621, not by 1600. "The walled core" contradicts "no walls yet". The *currulao* is a Pacific-coast dance and a later name. The Hospital de San Sebastián passed to the Juaninos a few years after 1600 (check the site). Benkos Biohó's escape is dated 1599-1603 by different sources.
