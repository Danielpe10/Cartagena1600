# Cartagena 1600 — the economy's demand side: substitution, staples, monopoly, licences

**Status:** written 2026-12-09 on branch `economy-demand-review`, from `main` at `b47e923` · **For:** Daniel, and any session working on the economy · **Kind:** a review with two changes built (§4, §5) and one ruling recorded for later work (§8)

The run review of 2026-12-08 (`RUN_REVIEW_2026-12-08.md`, on PR #57) found one baker holding 49,206 pesos after 100 turns by raising bread to its ceiling. Daniel asked for the economy to be the project's strongest part: substitution that works for every good, a full look at demand, staple works that make more, and licences to open a business (§8). All figures are rule-only runs (no model, free), seed 1700 unless six seeds are named (1700, 42, 7, 11, 99, 123), scenario `cartagena_1600`, the 1586 start unless the 1600 start is named. `python tools/staples_probe.py` reproduces §4 to §6.

---

## 1. The short version

1. **Substitution never moved anything.** `town._apply_food_substitution` looked for a per-class table in the town's demand, which is `{good: qty}`. Tomas found this on 2026-12-04 (`reviews/2026-12-04_c16-qa_rulings-1204b.md`); it was still so on `main`.
2. **The city is short of staples at every price.** Over 200 turns, households got 42% of the grain they asked for, 28% of the fresh fish, 35% of the bread, 53% of the flour. Almost every short turn is a want of sellers, not of money or of a fair price. Salted fish, cured meat and livestock were in surplus at the same time.
3. **Supply cannot follow the city.** No house opens a building after the start (only the player can, and rebuilding restores what burned). A building tops out at 40 hands (`MAX_ABSOLUTE_WORKERS`). One bakery makes at most about 40 loaves a turn; a city of 25,000 asks for about 120.
4. **Built: substitution for every good with a substitute**, on price and for want of sellers, the substitute's own buyers first, and counted toward contentment (§4).
5. **Built: the staple works make 1.5 times a hand** (grain, fresh fish, flour, bread, salted fish; §5).
6. Together, six seeds, 200 turns: contentment 0.658 → 0.732; bread's basket 33% → 45%, fresh fish 54% → 89%, flour 60% → 80%. No more houses fail.
7. **Neither breaks the bakery.** A lone baker at 3.5 times base still ends 100 turns with about 65,000 pesos against about 8,000 under its rules (§6). Bread's demand is inelastic (−0.25) and nobody can open a second bakery. That needs entry (§8) and the Cabildo's price on bread.

---

## 2. How demand works (as the code stands)

| Step | Where | What it does |
|---|---|---|
| How much | `town.consumer_demand` | Each good: base × population ÷ 5,000 × (last price ÷ base) ^ elasticity, with a floor. Staples −0.10 to −0.30; luxuries −1.0 to −1.5 (ruling E7). A good bought mostly by one class gets up to +20/30/40% when that class's purse is full (`STRATA_GOODS`). Households also buy grain, flour and fish to cook at home (`STRATA_DIRECT_DEMAND`, 30% floor) |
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

What the makers made (six seeds, 200 turns, a turn's output in the first 50 turns and the last 50): grain 19 → 66, flour 15 → 70, bread 11 → 26, fresh fish 15 → 52, salted fish 16 → 84. They grow (capacity expands on sold-out turns), and in the last 50 turns grain, fresh fish and bread were still each about 100 short a turn.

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

`config.STAPLE_LABOUR_MULT`. In a mill or a workshop it is batches a hand, with inputs used in step (a busier bakery buys more flour). On a farm or a fishery it multiplies the harvest.

| Six seeds, 100 turns | Before | Substitution | + 1.5 a hand | + 2.0 | + 3.0 |
|---|---|---|---|---|---|
| Population | 16,254 | 17,304 | **17,777** | 17,350 | 16,593 |
| Contentment, mean | 0.634 | 0.659 | **0.698** | 0.685 | 0.697 |
| Houses failed | 0 | 0 | 0 | 0.17 | 0.17 |
| Bread's basket got | 0.41 | 0.44 | 0.52 | 0.60 | 0.59 |
| Fresh fish | 0.61 | 0.78 | 0.89 | 0.88 | 0.93 |
| Flour | 0.46 | 0.54 | 0.68 | 0.52 | 0.56 |
| Grain | 0.83 | 0.79 | 0.79 | 0.79 | 0.86 |

**1.5 is set.** Beyond it the city is fed no better (grain holds the chain) and grows less.

| Six seeds, 200 turns | Before | Substitution | + 1.5 a hand |
|---|---|---|---|
| Population | 24,141 | 25,000 (the cap) | 25,000 |
| Contentment, mean | 0.658 | 0.683 | 0.732 |
| Houses failed | 4.2 | 4.2 | 4.3 |
| Houses' cash | 237,638 | 246,552 | 253,189 |
| Bread / fresh fish / flour / grain basket | 0.33 / 0.54 / 0.60 / 0.81 | 0.36 / 0.71 / 0.66 / 0.78 | 0.45 / 0.89 / 0.80 / 0.84 |

**On the 1600 start**, and on the other rosters, it is mixed. These are two seeds of 100 turns each.
- **`cartagena_1600`:** contentment rises (0.682 → 0.737, 0.714 → 0.750) and the population ends 2 to 3% lower. Growth is held by housing, not contentment. The treasury ends lower (1,682 → 1,272 on seed 1700), the Governor builds less housing (19,662 → 18,956), and the city is short of housing on 52 turns, against 44. Cheaper food carries less sales tax; this was not traced further.
- **`default` and `ciudad`:** one or two more houses fail on two seeds of four (`default` 5 → 7 and 4 → 4; `ciudad` 3 → 4 and 4 → 5).

---

## 6. Why one seller of a staple always wins

With demand at the offer price, a seller of a good whose elasticity is above −1 takes more money at a higher price. At −0.25, bread at 3.5× base still sells about 73% of the loaves. A lone baker can raise the price to the ceiling (`PRICE_CEIL_BREAD`, 3.5) and lose nothing that matters. Its input is the substitute households turn to, flour, and it can outbid them for it.

| Six seeds, 100 turns | Baker's cash | Population | Contentment |
|---|---|---|---|
| Baker by its rules, before | 7,582 | 16,254 | 0.634 |
| Baker at 3.5×, before | 74,542 | 13,136 | 0.596 |
| Baker at 3.5×, substitution | 71,272 | 13,570 | 0.609 |
| Baker at 3.5×, substitution + 1.5 a hand | 64,995 | 14,174 | 0.636 |

Substitution and productivity shield the town somewhat. They do not make overpricing bread a mistake. A Spanish town had two answers to this, and the game needs both:
- **Entry:** a second bakery. No house can open one today.
- **The Cabildo's price on bread:** the *postura* or *tasa*. The `TASA` order exists, but no rule house moves a price ruling on a staple (run review §6, item 1).

---

## 7. Other findings

1. **The supply ceiling.** Rule houses never add a building. `Casa.add_building` is called at setup and by rebuilding only; `MAX_ABSOLUTE_WORKERS` is 40. This, not the price model, is why staples run short as the city grows. See §8.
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

---

## 9. Next, in order

1. Licences and opening a business (§8). This is what lets supply follow the city.
2. The Cabildo's price on staples, moved by rule houses (run review §6.1).
3. Grain (§7.6).
4. Hold the price of goods no one sells (§7.2).
5. Weight staples in contentment, then the three purses (§7.3, §7.4).
