# Cartagena 1600 — needs satisfied by goods: the scope

**Status:** scope, written 2026-12-09 on branch `needs-scope`, on top of `class-purses` (PR #59). Nothing here is built. Daniel answered the five questions of §7 and the three points of §7b on 2026-12-10: N0 is done. · **Ruling:** E40 (Daniel, 2026-12-09): "this goes with the Victoria 3 rework — I want needs satisfied by goods, not goods". · **Read with:** `ECONOMY_JOURNAL.md`, `ECONOMY_REVIEW_2026-12-09.md` §4 and §9, `DECISIONS.md` E7, E20, E37, E39

Today each class asks for goods: so many loaves, so much fish, so much rum. Substitution is a patch on top (`config.SUBSTITUTES`), and contentment weighs chocolate like bread. The rework makes each class ask for **needs**: food, clothing, drink. Each need is met by any of several goods, and its own buyers choose among them by price and by what is for sale. A good is worth what it does for a need. This is how Victoria 3 works (§1), and it replaces four tables we keep by hand today with one.

---

## 1. What Victoria 3 does, in brief

- **A need is a value, not a list of goods.** Each wealth level has a set of needs, each with an amount of value to spend on it, priced in base prices. A need is met by several goods. Basic Food takes grain, fish, meat, fruit or groceries. Heating takes wood, fabric, coal, oil or electricity.
- **Goods are weighted inside a need.** Grain and fish count 1.0 toward basic food, meat and fruit 0.5, groceries 0.75 (as players have read the game files). Meat, fruit and groceries also count toward luxury food; grain and fish do not.
- **Buyers mix goods by what is cheap and available.** A pop buys a mix, or only one good if that is all there is. Dear goods cost the need more, so cheap goods mean wealthier, happier pops.
- **Wealth follows income.** A pop gains wealth while it earns more than it spends, and loses it otherwise. Its consumption drifts to what it can afford, and richer levels add more refined needs.
- **Standard of living drives births, deaths and loyalty.** Since version 1.8, a shortage of basic food is weighed by how much of the need each good carried: if 90% of the food was grain, a grain shortage bites far harder than a fish shortage. The penalty is starvation.

Sources are at the end. What Victoria 3 has and this game does not: wealth levels 1 to 99 per pop, and many markets. What this game has and Victoria 3 does not: three named classes with their own purses (E39), and houses played by models who will read the needs.

---

## 2. What changes, and what does not

| Today | After the rework |
|---|---|
| `STRATA_BASE_DEMAND`: goods per class | `NEEDS`: needs per class, each a value at base prices for each 8,000 people |
| `STRATA_DIRECT_DEMAND`: home cooking added on top | Grain and flour are goods of the food need, bought for the class's own kitchen |
| `ERA_STANDIN_DEMAND`: molasses and cured tobacco standing in for rum and cigars | Molasses and rum are goods of one drink need; the era decides which exist |
| `SUBSTITUTES`: bread to flour to grain, fish to salted fish, clothing to cloth | Goods inside one need, each with a weight; no chain |
| Elasticity per good (E7) | Elasticity per need: food inelastic, luxuries elastic. Inside a need, buyers move between goods on price |
| Contentment: each good of the basket, every good weighing the same (E20) | Contentment: each need met, weighted by need and class; basic food weighs most |
| Growth: average contentment over 0.65, and housing | Growth: basic needs met, and housing (E40, to confirm in §7) |

**What stays:** the class purses (E39); clearing by offer (cheapest for its quality first, the demand curve at the offer's price, E7); the countryside's reserve for raw food; the guilds; prices and their bounds; the ledger. Houses still sell goods. The needs decide which goods the town buys.

---

## 3. A first needs table (draft, for Daniel to change)

Goods are those of the 1600 era. Later eras add goods to a need without changing the need. Weights are how much of the need one unit meets, in base-price value: grain at base 1.0 meets 1.0 of food value, bread at base 14 meets 14 × its weight. The figures are drafts to be measured (§5, N1), not proposals of balance. **Since N2 the table in force is `config.NEEDS`:** paper and livestock are in it, the elasticities are the value-weighted mean of each need's goods' own (−0.20, −0.65, −1.05, −1.25, −0.80, −1.35, −0.35, −0.95 in the order below), and the weights are not read when buying: a class starts from the mix it buys today (`config.NEEDS_MIX`). Each class's shares do not reach 100% (poor 85%, middle 75%, high 70%): the rest is rent (Daniel, 2026-12-10). Paper and livestock were left out at N1 on a wrong statement that no class asks for them today; Daniel put them back on 2026-12-10 (pull request 63).

| Need | Classes (share of their spending, draft) | Goods (weight) | Elasticity (E7) |
|---|---|---|---|
| **Basic food** | poor 55%, middle 30%, high 10% | grain 1.0, flour 1.0, bread 0.9, fresh fish 1.0, salted fish 1.0, cured meat 0.8, livestock 0.8 | −0.2 |
| **Good food** | middle 15%, high 15% | bread 1.0, smoked fish 1.0, sausages 1.0, cured meat 1.0 | −0.8 |
| **Simple clothing** | poor 15%, middle 10% | cloth 1.0, clothing 0.8 | −0.3 |
| **Fine clothing** | middle 5%, high 15% | clothing 1.0, fine linen 1.0 | −1.2 |
| **Drink** | poor 10%, middle 10%, high 5% | molasses (as guarapo) 1.0, rum 1.0 (from 1650), wine 0.6 | −0.6 |
| **Fine drink** | high 10% | wine 1.0, chocolate 1.0 | −1.3 |
| **Tobacco** | poor 5%, middle 5%, high 5% | cured tobacco 1.0, cigars 1.0 (from 1780) | −0.8 |
| **Letters and fine goods** | high 10% | paper 1.0, chocolate 0.5, fine linen 0.5 | −1.5 |
| *(Housing)* | all | rent, as today (E18) | — |
| *(Faith)* | all | later: the Church's tithe and alms (`SOCIETY_FAITH_INQUISITION.md`) | — |

Bread counts in both food needs, as meat does in Victoria 3. Flour and grain carry the food need for the poor, as they did in Cartagena (the maize and cassava of `LORE_1586.md`). *Since E80 (2026-12-21): maize and casabe carry it; wheat comes only by sea and is the middle's and the high's (`STAPLES_DESIGN.md`; the table in force is `config.NEEDS`).*

---

## 4. How it would work, turn by turn

1. **The need's amount.** Each class's need = its amount per 8,000 people × the class's headcount ÷ 8,000. For needs other than basic food, it is scaled by the class's purse against its usual spending (a class with money asks for more; Victoria 3's wealth drift, in the simplest form). Then it is scaled by the need's elasticity against the need's price index: the weighted price of its goods against their base prices.
2. **The buying.** Each class buys its needs in order: basic food first, then clothing, drink, the rest. Inside a need, each offer of any of its goods is ranked by price per unit of need met (price ÷ (base × weight)), adjusted for quality. The class splits the need across its goods by how cheap each is, so a dearer good still sells, less of it; it does not give the whole need to the cheapest (Daniel, 2026-12-10, §7b: with cheapest first, grain at weight 1.0 would always be bought before bread at 0.9). How steeply the split follows price is a figure to set and measure at N2. The buying stays along the need's demand curve and within the class's purse, as the class purses do today. The reserve sells raw food at the end of the food need's offers.
3. **What it met.** Each need's value met, in base-price units, per class. That is the whole substitution: no chain and no "back" path. As built at N2 there is one second pass the same turn: a class with money left asks the need's goods still on sale for part of what it went short of in goods that sold out.
4. **Contentment.** Each class: the needs met, weighted (basic food most), against the needs asked at usual prices. A basic food shortage is weighted by the share each good carried last turn, as Victoria 3's 1.8 does.
5. **Growth and leaving.** Growth needs basic food and simple clothing met over a threshold, and housing. People leave on a long basic food shortage. Luxuries feed contentment and, through it, the Cabildo's and the Governor's standing: not growth.
6. **The signals the houses see.** Demand per good is what the needs bought of it, plus what was unmet, allotted to its goods by last turn's mix. Today's turn log keeps its keys (`town.demand`, `market.unmet_demand`), so the brain's briefing and the stream view do not change. The log gains `town.needs`: each class, each need, asked, met, and the goods that met it.

---

## 5. Work, in order

Each step on its own branch, with a QA review, a journal entry and a before-and-after scorecard (`tools/econ_scorecard.py`). `config.NEEDS_DEMAND` switched between the old demand and the needs, so every step was measured against the other (it went with the old tables in N6, E78).

| Step | What | Done when |
|---|---|---|
| **N0** | Daniel's rulings on §3 and §7 | The table and the open questions answered. **Done, 2026-12-10:** §7 and §7b are answered |
| **N1** | `config.NEEDS`, and the need amounts per class, calibrated so the town spends what it spends today, need by need, at base prices | With the switch on, total asked value within 5% of today's on six seeds; nothing else changes yet. **Built 2026-12-10 (branch `needs-n1`, `ECONOMY_JOURNAL.md`):** at base prices, in the `cartagena_1600` scenario, every need is within 5% of today's (other rosters: 0.72 to 0.91 in all, QA). Along six 200-turn runs the needs ask 0.77 of today's, because prices sit far from base and a need's elasticity is not its goods': the 5% does not hold there |
| **N2** | Buying by need: a need split among its goods by price, within each class's purse. **Built 2026-12-10 (branch `needs-n2`, `ECONOMY_JOURNAL.md`); the switch is off on `main`.** Measured with it on: 13 houses failed on six seeds against 18 for today's demand (on other seeds the two are level, QA), unexplained money 0. Paper and livestock are back and the elasticities are nearer the goods' (Daniel, 2026-12-10) | Unexplained money 0; houses failed no worse than `class-purses`; tests for weights, mixing, purses and the era |
| **N3** | Contentment and growth by need; the basic food shortage weighted by mix | Scorecard: basic food met by class; growth by basic needs. **Built 2026-12-21 (branch `needs-n3`, `ECONOMY_JOURNAL.md`); the switch stays off.** With it on: contentment by needs met, growth on the basic needs over 0.65, leaving on basic food under 0.40; basic food met 0.60 / 0.77 / 0.64 by class, population 21,347 against 24,345 off; the growth bar sets the city's size. The Cabildo's petition is not built |
| **N4** | Need amounts that follow each class's purse (wealth drift) | The middle class's idle money (QA finding 4 of 9 Dec) is spent when goods exist. **Built 2026-12-21 (branch `needs-n4`, `ECONOMY_JOURNAL.md`); the switch stays off.** A class holding more than its reserve (four turns of its usual spending, or what promotion reads) asks up to twice as much of its needs that are not basic; the middle's purse at turn 200 falls from about 55,000 to 22,500–41,400, bounded by the goods for sale. Water joined the basic needs (E75), weighed within a class as in contentment |
| **N5** | `town.needs` in the turn log, the run report and the scorecard; the brain's briefing shows needs as a table (the standing rule: numbers in tables, not prose) | A cast house can see why bread sells. **Built 2026-12-21 (branch `needs-n5`, `ECONOMY_JOURNAL.md`); the switch stays off.** With it on, the turn log's `town` carries `needs` (asked), `needs_met` and `needs_goods` (the three goods that met the most of each class's need, as parts of its usual amount), and so does the run record's `turns.jsonl`; the scorecard has had basic needs met since N3. In a cast house's briefing a good it makes has one line of numbers after its output, `Usual need met: bread: basic food poor 58% middle 74% high 63%; good food ...` (at most `BRIEFING_MAX_NEEDS` needs a line and `BRIEFING_MAX_NEED_LINES` lines a briefing). The "run report" is the brain's cost table, so the needs are not there. The briefing's worst case is 9,979 tokens of 10,000 with them on |
| **N6** | Tune with the scorecard; retire `SUBSTITUTES`, `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND` and the per-good elasticities | The old tables gone; golden run updated with the reason. **The switch on 2026-12-21 (branch `needs-n6`, E77, `ECONOMY_JOURNAL.md`):** with the needs, a processor's sales swung and Saladero El Ancla failed on four seeds of seven, so the works now make what they sell (`STAFF_MAKE_WHAT_SELLS`); then no house failed on six seeds (0.17 a seed with the needs off) and contentment was 0.625. **The rest, 2026-12-21 (branch `needs-n6-retire`, E78):** `SUBSTITUTES`, `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND`, the per-class elasticities and the switch retired; the goods no need of a class lists in a small table of their own (`NEEDS_OTHER`), the fill order in `NEEDS_FILL_ORDER` and `NEEDS_FILL_STANDINS`, each good's offer elasticity in `OFFER_ELASTICITY`. Every turn log the same before and after, on every roster and era tried |

**What it should move** (the targets of `WORKSTREAM_ECONOMY_REVIEW.md` §5):
- Households' spending against what they ask, today 0.33: needs ask for value the class can afford, so the gap should close.
- The middle class's idle money (N4).
- Contentment that means food first.

**What it will not fix:**
- Short staples. That needs supply: licences (E38) and grain.
- A lone baker. That needs entry and the Cabildo's price. With bread one good of several in the food need, though, its price will draw the poor to flour and grain as far as those are for sale.

---

## 6. Risks

- **The houses' rules read goods' demand.** Pricing, hiring and stocking react to what sold and what went unmet. If the needs move demand between goods each turn, rule houses may chase it and prices may swing. The clothing swings already seen (journal, 9 Dec) are a warning. Measure the price swing per good before and after.
- **Calibration.** Twenty goods' baskets become eight needs; N1 must hold today's spending before anything else moves.
- **The golden run moves at N2.** Expected; the update names the reason.
- **Model-played houses** read the briefing. N5 must keep it short: needs as a small table, within the token budget of `TOKEN_ECONOMY.md`.

---

## 7. Questions for Daniel, and his answers (2026-12-10, in session)

1. **The needs and their goods (§3):** are these the needs of a 1600 Caribbean port? Is anything missing (candles and oil for light, soap, medicine, faith)? **Answer: keep the eight.** A need is added only when a good exists to meet it; faith waits for the Church work.
2. **Wealth:** keep three classes with purses, or move toward Victoria 3's wealth levels within each class? **Answer: keep three classes.** Step N4 lets a class with money ask for more.
3. **Growth:** do basic food and simple clothing alone decide growth, with luxuries feeding contentment and politics only? **Answer: yes,** with housing.
4. **Starvation:** what does a long basic food shortage do (people leave, die, unrest, a petition to the Governor)? **Answer: people leave, as they do today, and the Cabildo petitions the Governor.** Deaths can come later.
5. **Bread in two needs:** bread meets basic food for all and good food for the middle and high. Keep that? **Answer: keep it** (the recommendation, returned by Daniel without a change).

### 7b. Three points found in the review of 2026-12-10, and Daniel's answers (the same day, in session)

1. **"Cheapest first" (§4, step 2) could leave the bakeries without buyers.** Bread weighs 0.9 and grain 1.0, so at base prices grain always ranks ahead of bread, and the poor would buy bread only when grain and fish run out. Today the poor ask for 40 bread against 30 grain (`STRATA_BASE_DEMAND`). Clothing against cloth (0.8 against 1.0) is the same. Proposed: a class splits a need across its goods by how cheap each is, as §1 says Victoria 3 does, and does not give the whole need to the cheapest. **Answer: ok.** §4 step 2 is changed.
2. **The shares of §3 do not reach 100%.** The poor's needs sum to 85%, the middle's to 75%, the high's to 70%. The table does not say whether the rest is rent or money not spent. **Answer: rent.**
3. **Paper and livestock are new demand.** They are in §3 and in no class's basket today, so N1 ("the town spends what it spends today") cannot hold for them without a choice: leave them out until N6, or let N1 differ by them. **Answer: leave them out for now.** *Correction, the same day:* the statement above is wrong. No row of `STRATA_BASE_DEMAND` names them, but the town asks for both through `BASE_PAPER_BUNDLE_DEMAND`, `BASE_LIVESTOCK_DEMAND` and `CLASS_BUYER`. The question is back with Daniel.

---

## Sources

- Victoria 3 dev diary 13, Standard of Living (Paradox): needs and their value, goods satisfying a need, heating's goods, wealth drift, standard of living.
- Victoria 3 dev diary 131, Famines and starvation (Paradox): basic food shortage weighted by the goods' shares.
- Steam discussions on Victoria 3: the basic food weights as read by players (grain and fish 1.0, meat and fruit 0.5, groceries 0.75).
- This repository: `config.STRATA_BASE_DEMAND`, `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND`, `SUBSTITUTES`; `ECONOMY_REVIEW_2026-12-09.md`; `ECONOMY_JOURNAL.md`.
