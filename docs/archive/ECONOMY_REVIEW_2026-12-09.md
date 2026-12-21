# Cartagena 1600 — the economy's demand side: substitution, staples, monopoly, licences

**Status:** written 2026-12-09 on branch `economy-demand-review`, from `main` at `b47e923` · **For:** Daniel, and any session working on the economy · **Kind:** a review with two changes built (§4, §5), one ruling recorded for later work (§8), encomiendas and the other grants (§8b), and a review of demand by class, money and the fleet (§9-§11)

The run review of 2026-12-08 (`RUN_REVIEW_2026-12-08.md`, on PR #57) found one baker holding 49,206 pesos after 100 turns by raising bread to its ceiling. Daniel asked for the economy to be the project's strongest part: substitution that works for every good, a full look at demand, staple works that make more, and licences to open a business (§8). All figures are rule-only runs (no model, free), seed 1700 unless six seeds are named (1700, 42, 7, 11, 99, 123), scenario `cartagena_1600`, the 1586 start unless the 1600 start is named. `python tools/staples_probe.py` reproduces §4 to §6.

---

## 1. The short version

1. **Substitution never moved anything.** `town._apply_food_substitution` looked for a per-class table in the town's demand, which is `{good: qty}`. Tomas found this on 2026-12-04 (`docs/archive/reviews/2026-12/2026-12-04_c16-qa_rulings-1204b.md`); it was still so on `main`.
2. **The city is short of staples at every price.** Over 200 turns, households got 42% of the grain they asked for, 28% of the fresh fish, 35% of the bread, 53% of the flour. Almost every short turn is a want of sellers, not of money or of a fair price. Salted fish, cured meat and livestock were in surplus at the same time.
3. **Supply is held at the root.** Grain and fresh fish come from fields and boats that grow slowly, and everything else in the chain waits on them. A building is not the limit:
   - The one bakery made at most 36 loaves in a turn, with 6 hands.
   - Its ceiling is 40 hands at about 6 loaves a hand (`NPC_PRODUCTIVITY_MULT` 2.0 × 1.5 × skill and tools).
   - The city asks for about 146 loaves a turn in the last 50 of 200 turns.
   
   What stops the bakery is flour, and what stops the mill is grain. No house opens a second building of any trade after the start, so a monopoly stays a monopoly (§6, §8).
4. **Built: substitution for every good with a substitute**, on price and for want of sellers, the substitute's own buyers first, and counted toward contentment (§4).
5. **Built: the staple works make 1.5 times a hand** (grain, fresh fish, flour, bread, salted fish; §5).
6. **Together**, six seeds, 200 turns:
   - contentment 0.658 → 0.732;
   - bread's basket 33% → 44%, fresh fish 54% → 88%, flour 60% → 82%;
   - **six more houses fail over the six runs** (25 → 31; by seed 7→5, 3→7, 3→4, 3→4, 3→4, 6→7), mostly makers of luxuries and of sugar, tobacco and timber. Food now comes before chocolate in the one shared purse, so the sellers of luxuries sell less (§5).
7. **Neither breaks the bakery.** A lone baker at 3.5 times base still ends 100 turns with about 67,000 pesos against about 8,000 under its rules (§6). Bread's demand is inelastic (−0.25) and nobody can open a second bakery. That needs entry (§8) and the Cabildo's price on bread.

---

## 2. How demand works (as the code stands)

| Step | Where | What it does |
|---|---|---|
| How much | `town.consumer_demand` | Each good: base × population ÷ 8,000 (`DEMAND_SCALE_POP`) × (last price ÷ base) ^ elasticity, with a floor. Staples −0.10 to −0.30; luxuries −1.0 to −1.5 (ruling E7). A good bought mostly by one class gets up to +20/30/40% when that class's purse is full (`STRATA_GOODS`). Households also buy grain, flour and fish to cook at home (`STRATA_DIRECT_DEMAND`, 30% floor) |
| On price | `town._apply_food_substitution` | **New (§4).** Part of a dear good's demand turns to its substitute |
| Who sells | `market._fill_consumer_demand` | One pooled purse for all classes (the sum of the three). Goods in a fixed order, staples first. Each good: cheapest offers for their quality, along the demand curve at each offer's price (E7), then the town's reserve. The purse stops buying when spent |
| For want of sellers | same | **New (§4).** What was still wanted turns to the substitute |
| What it does next | `market.clear`, `engine` | Unmet demand raises the price (`_universal_price_nudge`) and calls in bodega imports |
| Contentment | `town.update_happiness` | Each class: what it got of each good in its basket, averaged with **every good weighing the same** (chocolate counts as much as bread). Growth needs contentment over 0.65 **and** housing (`_city_growth_check`); emigration under 0.35 |

---

## 3. What the city lacked, and why (before this change, 200 turns)

| Good | Wanted a turn | Offered | Bought | Short turns: no sellers / no money / price |
|---|---|---|---|---|
| grain | 124 | 21 | 52 | 198 / 0 / 0 |
| fresh fish | 95 | 8 | 26 | 191 / 1 / 0 |
| clothing | 89 | 112 | 49 | 40 / 70 / 21 |
| bread | 88 | 35 | 31 | 159 / 1 / 13 |
| flour | 62 | 34 | 33 | 158 / 1 / 3 |
| smoked fish | 49 | 23 | 20 | 149 / 2 / 1 |
| salted fish | 48 | 105 | 48 | 5 / 1 / 0 |
| sausages | 38 | 21 | 18 | 144 / 1 / 3 |
| cured meat | 23 | 62 | 23 | 9 / 1 / 1 |
| livestock | 8 | 41 | 8 | 0 / 1 / 0 |
| molasses, cured tobacco, chocolate, paper, wine, fine linen | | | | mostly no money: they come last in the order |

"Offered" counts the houses' and importers' offers; "bought" also counts the town's reserve, which is why grain bought is more than offered. The first five rows are what the city eats.

What the makers made (six seeds, 200 turns, a turn's output in the first 50 turns and the last 50): grain 19 → 66, flour 15 → 70, bread 11 → 26, fresh fish 15 → 52, salted fish 16 → 84. They grow (capacity expands on sold-out turns), and in the last 50 turns grain, fresh fish and bread were still each about 100 short a turn. The bakery is held by its flour, not its hands (§1.3).

---

## 4. Substitution (built)

`config.SUBSTITUTES`: good → (substitute, units of the substitute for one of the good, share of the need it meets).

| Good | Substitute | Units | Meets |
|---|---|---|---|
| bread | flour (baked at home) | 2 | 0.9 |
| flour | grain (ground at home) | 1 | 0.9 |
| fresh fish | salted fish | 1 | 0.8 |
| smoked fish | salted fish | 1 | 0.8 |
| sausages | cured meat | 1 | 0.8 |
| cured meat | salted fish | 1 | 0.8 |
| clothing | cloth (sewn at home) | 2 | 0.7 |

How it works:
- **On price.** The gap is the good's price against its base, divided by the substitute's price against its base. Bread at 3.5× with flour at 0.7× is a gap of 5; both at 3× is no gap. Over 1.25, 0.25 of the demand per unit of gap moves, at most half (`SUBST_PRICE_GAP`, `SUBST_SHIFT_RATE`, `SUBST_SHIFT_MAX`).
- **For want of sellers.** 0.8 of what is still wanted after the sellers and the reserve seeks the substitute (`SUBST_AVAIL_SHARE`).
- **Only what is for sale.** A substitute is bought only from offers and the reserve. Those who turned away on price and found no substitute come back and pay the good's price, along the same demand curve.
- **Own buyers first.** The substitute is bought once the good and every substitute down its chain have served their own buyers, and still before the luxuries.
- **A chain of two.** A short substitute passes on: bread → flour → grain (`SUBST_DEPTH`).
- **It counts.** What the substitute buys counts toward the original good's basket in contentment, at the "meets" share. Households buying a substitute also move its price: flour wanted for home baking and not found raises the price of flour.
- **The turn log.** It shows `town.substituted` (need met, in units of the good) and `town.moved_on_price`.

With substitution off, the new code gives the same run as before on seed 1700 (baker 8,411, population 17,477 at turn 100).

---

## 5. The staple works make more a hand (built)

`config.STAPLE_LABOUR_MULT`. In a mill or a workshop it is batches a hand; the building also stocks its inputs, caps its back-pressure and sizes its hiring by it, so a busier bakery buys more flour. On a farm or a fishery it multiplies the harvest.

| Six seeds, 100 turns | Before | 1.5 a hand only | Substitution | + 1.5 a hand | + 2.0 |
|---|---|---|---|---|---|
| Population | 16,254 | 16,201 | 17,304 | **17,747** | 17,743 |
| Contentment, mean | 0.634 | 0.651 | 0.659 | **0.700** | 0.704 |
| Houses failed | 0 | 0 | 0 | 0 | 0.17 |
| Bread's basket got | 0.41 | 0.47 | 0.44 | 0.54 | 0.59 |
| Fresh fish | 0.61 | 0.69 | 0.78 | 0.89 | 0.92 |
| Flour | 0.46 | 0.56 | 0.54 | 0.65 | 0.64 |
| Grain | 0.83 | 0.77 | 0.79 | 0.79 | 0.82 |

**1.5 is set.** 2.0 feeds the city a little better and grows it no more, and a house failed on one seed of six. A first sweep, before the stocking and hiring were scaled (QA, `docs/archive/reviews/2026-12/2026-12-09_c16-qa_economy-demand-review.md` finding 1), gave the same choice.

| Six seeds, 200 turns | Before | This branch | Substitutes bought after the luxuries |
|---|---|---|---|
| Population | 24,141 | 25,000 (the cap) | 25,000 |
| Contentment, mean | 0.658 | 0.732 | 0.688 |
| Houses failed, all six seeds | 25 | 31 | 27 |
| Houses' cash | 237,638 | 242,788 | 236,098 |
| Bread / fresh fish / flour / grain basket | 0.33 / 0.54 / 0.60 / 0.81 | 0.44 / 0.88 / 0.82 / 0.84 | 0.36 / 0.66 / 0.71 / 0.86 |

**Who fails.**
- **On `main`:** the makers of building materials, in most seeds (the tejar in all six, the brick kiln in five). This is the construction economy's open problem, not this change.
- **The six more on this branch:**
  - the sawmill, twice;
  - one each: sugar mill, trapiche, tobacco house, El Armador Criollo.

  The cause, found by Tomas: the town's one shared purse now buys food substitutes before the luxuries, so households' total spending stays the same while rum, cigars and chocolate sell less (on `default`, 60 turns: rum −25%, cigars −29%, chocolate −16%).
- **Option for Daniel.** `config.SUBST_AFTER_ALL` buys substitutes after the luxuries, from what the purse has left. It is off. The cure for both is each class buying from its own purse (§9).

**On the 1600 start**, and on the other rosters (two seeds of 100 turns each, this branch against `main`):
- **Houses failed:** the same on every run (`default` 5 / 5, 4 / 4; `ciudad` 3 / 3, 4 / 4; `cartagena_1600` 0 / 0, 0 / 0).
- **Contentment:** rises on `cartagena_1600` (0.682 → 0.749, 0.714 → 0.764); about level on the others.
- **Population:** ends 4 to 7% lower on `cartagena_1600` and on `default` seed 1700 (−6.9%), 1 to 3% lower on `ciudad`, level on `default` seed 42.
  - Growth there is held by housing, not contentment: on `cartagena_1600` seed 1700 the treasury ended lower (1,682 → 1,272), the Governor built less housing (19,662 → 18,956), and the city was short of housing on 52 turns against 44. These are first-sweep figures, before the stocking fix.
  - Cheaper food carries less sales tax. Not traced further.

---

## 6. Why one seller of a staple always wins

With demand at the offer price, a seller of a good whose elasticity is above −1 takes more money at a higher price. At −0.25, bread at 3.5× base still sells about 73% of the loaves. A lone baker can raise the price to the ceiling (`PRICE_CEIL_BREAD`, 3.5) and lose nothing that matters. Its input is the substitute households turn to, flour, and it can outbid them for it.

| Six seeds, 100 turns | Baker's cash | Population | Contentment |
|---|---|---|---|
| Baker by its rules, before | 7,582 | 16,254 | 0.634 |
| Baker at 3.5×, before | 74,542 | 13,136 | 0.596 |
| Baker at 3.5×, substitution | 71,272 | 13,570 | 0.609 |
| Baker at 3.5×, substitution + 1.5 a hand | 67,243 | 14,421 | 0.627 |

Substitution and productivity shield the town somewhat. They do not make overpricing bread a mistake. A Spanish town had two answers to this, and the game needs both:
- **Entry:** a second bakery. No house can open one today.
- **The Cabildo's price on bread:** the *postura* or *tasa*. The `TASA` order exists, but no rule house moves a price ruling on a staple (run review §6, item 1).

---

## 7. Other findings

1. **No new businesses.** Rule houses never add a building: `Casa.add_building` is called at setup and by rebuilding only. Capacity inside a building is not the limit (§1.3), but a trade with one seller stays with one seller, and idle money has nowhere to go (§10). See §8.
2. **Goods with no seller are pushed to their ceiling.** Paper sat at its ceiling 42 of 200 turns with no seller in the scenario; molasses and cured tobacco reached it too. The price nudge raises a price on unmet demand whether or not anyone could sell. Those prices feed the agents' books and the demand curve. Proposal: hold the price of a good no one offers.
3. **Contentment weighs every good the same.** A class short of chocolate is as unhappy as one short of bread. Proposal: weight staples (a need-based basket, as in option C of `AGENT_SYSTEM_DESIGN.md` §24).
4. **One purse for three classes** (option C, not built). When it runs out, the goods late in the order go unbought for everyone, rich and poor alike. Clothing was short on 70 turns for want of money.
5. **Growth is housing-bound** once contentment passes 0.65, and housing follows the treasury. Housing is still a stub (CLAUDE.md, Open problems).
6. **Grain is the root staple.** Flour, bread and home baking all draw on it, and its basket barely moves with any setting here. Grain farms are the first place to look next (fields, yields, the reserve).

---

## 8. Licences to open a business (Daniel's ruling, 2026-12-09; not built)

Daniel, in session: a licence is needed to operate each building or shop; what it costs goes to the Governor's treasury; it costs the same as building the business; and it also needs a good relation with the Governor.

**What exists today.**
- A house holds `licenses` (`trade`, `industry`, `farm`).
- The Governor can `GRANT` and `REVOKE` them; the Cabildo can `NOMINATE`.
- `favour` (gifts to the Governor, halving in 8 turns) already decides a rule Governor's grants (`GOV_RULE_FAVOUR_LICENCE`, 60).
- There is no order to open a new business. The player buys buildings through the server; the houses cannot.

**Proposed shape**, for Daniel to confirm or change:
1. A verb (say `FOUND <building> <good>`) for every house, and the same gate for the player. It opens a building of a trade at the price of its work (`player.new_building_work_cost`).
2. The licence for that building is paid at the same price again, to the Real Caja (the Governor's treasury), as a named flow.
3. The Governor must grant it. A rule Governor grants at or above a favour threshold; a model Governor decides. "Good relation" could be favour (gifts), Honra, or both: this is Daniel's to choose.
4. An *estanco* is an exclusive licence the Governor may sell for a good: no second licence while it stands. The Cabildo's postura still caps its price.
5. Rule houses ask for a licence when a trade's margin is fat and its demand unmet (bread in §6 is the test case). This joins the "rule houses act on their wants" work in another session.

**Questions for Daniel:**
- Is "good relation" favour, Honra, or both?
- Can a licence be revoked, and does a revoked building close or pass to the Crown?
- Is the estanco in the first build?
- Does the player pay the same, or does the player's archetype carry licences (`player.py` archetypes list them)?

### 8b. Encomiendas, and the other grants that go with licences (Daniel's question, 2026-12-09; nothing ruled or built)

An encomienda is not a licence to make a product. It was a grant of the **tribute of an indigenous town** (a *pueblo de indios*) to a Spanish vecino, the *encomendero*, for a set number of lives. The holder had duties in return: to protect the town and to pay for its religious teaching (the *doctrina*).
- **Tribute was paid in kind.** `LORE_1586.md` has the towns round Cartagena (Turbaco and others) paying in maize and cassava, and the encomienda estates as what fed the city.
- **Personal service was forbidden and went on anyway.** The bogas of Mompox are one example (`LORE_1586.md`).
- **The towns' people died in great numbers.** `LORE_1586.md` notes many deaths in a smallpox of 1587, a LIKELY fact, not a confirmed one. Borrego Plá's study of the province's encomienda and indigenous population, 1586 to 1612, is the source to read before building.

The product grants of the time were different institutions:
- **Licencia.** The right to open a trade (ruling E38).
- **Obligado del abasto.** The Cabildo auctioned, for a term, the exclusive right **and the duty** to supply the city with a staple (meat above all; `LORE_1586.md` names the *obligado de la carne*) at a price it fixed. The obligado was fined when the city went short.
- **Estanco.** A Crown monopoly on a good. The tobacco estanco belongs to a later era.

**How they could enter the game:**

| Grant | Who grants | What the house gets | What it owes | What it fixes |
|---|---|---|---|---|
| **Encomienda** of a named town | The Governor, for the Crown; for two lives (the head, then one heir; then it returns to the Crown) | Tribute in kind each turn at the Crown's *tasa*: maize and cassava as grain, some cotton cloth | The doctrinero's stipend; the town's protection; visits by the Crown's inspector | Grain, the root staple (§7.6), from a source the city historically had; the Governor's patronage |
| **Obligado del abasto** of a staple | The Cabildo, by auction, for a term | The only right to sell the staple to the town | To keep the city supplied at the auctioned price; a fine for each short turn | The bakery (§6): a monopoly with a price and a duty, which is what a Spanish town did |
| **Licencia** per building | The Governor (E38) | The right to open and run it | Its price, to the Real Caja | Entry and idle money (§8, §10) |

**The people of the encomienda town must have agency, not be a resource.** This follows the line Daniel took for bondage (option A of B9) and the guardrails S0-S5 of `SOCIETY_FAITH_INQUISITION.md`. The town:
- shrinks with disease;
- can flee or petition the *protector de naturales*;
- and a holder who takes more than the tasa, or demands personal service, gains in the short run and risks the inspector's fine, the residencia, and losing the grant.

That is history, and it is also a choice for a model-played house to weigh, which suits the telenovela.

**Questions for Daniel:**
- Encomiendas in the first build, or the obligado first?
- The tribute is grain only, or grain and cloth?
- How visible should abuse be in the stream view?

---

## 9. Demand by class: what the code does, and how other games do it

**What the code does.**
- The three classes (poor 60%, middle 30%, high 10%) are three purses. They do not each buy their own basket.
  - The town's demand is reckoned for the whole town.
  - It is bought from one pooled purse.
  - The bill is then drawn from the three purses in proportion to what each holds (`town.deduct_consumer_spend`).
- The poor pay a share of the chocolate. When the purse runs out, the goods late in the order go unbought for everyone.
- A class's contentment is its basket filled, averaged over goods that all weigh the same.

What each class earns (this branch, seed 1700, 1586 start, a turn, the last 50 of 200 turns; each person's share is figured from 25,000 people):

| Class | Income | A person | Where from | Spent |
|---|---|---|---|---|
| Poor (60%) | 1,299 | 0.09 | wages 234, the situado 200, storage 147, crews 112, sanitation, rent; plus subsistence 410 | 1,275 |
| Middle (30%) | 1,265 | 0.17 | wages 596, guards 310, the situado 300, building | 1,240 |
| High (10%) | 1,096 | 0.44 | house profits 996, the situado 100 | 1,139 |

Every class spends what it earns each turn and holds about one turn's income.

**How other games do it.**
- **Victoria 3** gives each pop a wealth level, and each level a set of needs with a value to spend on them. The poorest have only a few needs (simple clothing, heating, basic food, intoxicants). One need can be met by several goods: heating by wood, fabric, coal, oil or electricity. Pops gain wealth while income exceeds expenses, so consumption follows income.
- **Patrician III** gives each class its own daily consumption per 100 citizens and its own weight for each ware: grain weighs 8 for the poor and 2 for the rich. A short ware makes that class unhappy.
- **Anno 1800** splits needs into basic needs, which bring people in, and luxury needs, which bring happiness and taxes. Anno 117 groups needs into categories such as food and fashion.

Common to all three, and missing here:
1. Each class buys from its own purse.
2. Needs are grouped (food, clothing, drink), and a group is met by any of its goods. Substitution belongs inside the need, not as a separate rule.
3. Staples weigh more than luxuries for the poor.

§4 is a step toward point 2 and stays useful as the goods inside a need.

**Ruled and built (E39, 2026-12-09, branch `class-purses`):** each class buys its own part of each good from its own purse, and is content by what it got. Weighting staples in contentment is not yet built. The evidence is in `ECONOMY_JOURNAL.md`.

**Proposed** (option C of `AGENT_SYSTEM_DESIGN.md` §24, made concrete):
- Each class buys its own basket of needs with its own purse, staples first.
- A need is met by its goods, cheapest for the need, within the substitution table.
- Contentment is weighted by need for each class: the poor's food counts most.
- The order "staples first, luxuries last" then holds inside each class, not across the town.

---

## 10. Is money circulating?

Not well. This branch, seed 1700, 1586 start, a rule run; seed 42 ends higher (272,940 at turn 200) with the same shares:

| Turn | Money in the city | Houses | Merchants | Households | Treasury | Population |
|---|---|---|---|---|---|---|
| 20 | 56,826 | 49,568 (87%) | 4,231 | 1,912 | 416 | 8,000 |
| 100 | 119,815 | 110,808 (92%) | 3,410 | 3,667 | 1,436 | 17,756 |
| 200 | 221,684 | 208,952 (94%) | 3,369 | 3,655 | 3,130 | 25,000 |

- **Money enters and does not leave the houses.** Net, about 1,000 a turn comes into the city from outside in the last 50 turns:
  - in: exports 643 (989 on seed 42), the situado 600, the Crown's gold 350, subsistence 410;
  - out: imports 491, the countryside's reserve 356, insurance and losses about 90.

  Almost all of it ends in the houses' chests. By turn 200 the houses hold about 57 turns of what the whole town spends.
- **The houses have nothing to spend it on.** They cannot open a building (§7.1). Their profits paid out to the high class (996 a turn) are less than what they gain. The idle-gold levy is off (ruling E5).
- **Households live hand to mouth.** All three classes spend each turn about what they earn. Wages are a small part of it (the poor 234 a turn, the middle 596).
- **What would make it circulate:**
  - Investment: licences and new buildings (§8). The licence fee and the building's work go to the Real Caja and to the builders' wages.
  - Owners drawing their profit when the chest is idle.
  - The Church's censo, already proposed in `PROLOGUE_1585.md` K4 (on PR #53).

  Licences are the one Daniel has already ruled on, and they fix entry and circulation together.

---

## 11. The fleet

This branch, seed 1700, last 50 of 200 turns, a turn:
- **The five merchant houses** buy about 300 a turn of local goods to sell abroad: clothing 96, chocolate 83, cloth 40, cacao paste 33, cured meat 10, and small amounts of others.
  - Exports pay the city 643 a turn (989 on seed 42), with the situado its largest inflow.
  - The merchants' own cash falls from 4,231 together at turn 20 to 3,410 at turn 100 and 3,369 at turn 200. Two end near nothing or below it (La Casa Flamenca 4, La Compañía Sevillana −156). They do not grow with the city.
- **Routes** (ship-turns over 50 turns): Portobelo → Cartagena 276, Cartagena → Havana 169, Cartagena → Portobelo 134, a few to Havana and Maracaibo. Cargo by value: tools, clothing, chocolate, bread, cured meat, cloth, salted fish, cacao paste.
- **What the town buys from ships** (imports sold in the market, a turn): bread 137, salted fish 36, cured meat 13, wine 10, smoked fish 9, molasses 8. Bread is the largest: the fleet already covers part of the bread shortage, and the city pays foreign bakers for it. Grain, the root staple (§7.6), barely comes by sea.

What is missing:
1. **Staples by sea.** Grain and flour from abroad when the city is short, as Cartagena drew flour from Spain and the interior. The bodega import queue answers unmet demand; grain and flour need to be in it at a price that pays.
2. **The houses in the fleet.** Only the five merchants sail. A house could take a share in a voyage, or charter one. That is a use for idle money (§10), and a story the agents can tell.
3. **Merchants that grow or fail** with their trade: today they slowly lose money while the city grows.
4. **The fleet's season** (ruling E14) moving prices: the fleet's arrival should be when imported goods are cheap and exports are bought.

---

## 12. Next, in order

1. Licences and opening a business (§8). This is what breaks a one-seller trade and makes money circulate (§10). With it, or right after, the obligado del abasto for staples (§8b), which answers the bakery directly.
2. The Cabildo's price on staples, moved by rule houses (run review §6.1).
3. Grain (§7.6).
4. Hold the price of goods no one sells (§7.2).
5. Each class buys its own needs from its own purse, contentment weighted by need (§9; replaces §7.3 and §7.4).
6. Staples by sea, and the houses' shares in voyages (§11).
