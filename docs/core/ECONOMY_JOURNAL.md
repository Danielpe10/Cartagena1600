# Cartagena 1600 — economy journal

**Status:** living; started 2026-12-09 · **Owner:** Daniel decides; every session that changes the economy writes here · **Read first:** this file's last three entries, then `ECONOMY_REVIEW_2026-12-09.md`

The simulation is the base of the game. Every change to it is judged by evidence, and the evidence is kept here. One entry per change or finding, newest last. Rulings are indexed in `DECISIONS.md`, and longer analysis goes in a dated review.

## How to write an entry

- **Question.** What was asked or found, and by whom.
- **Change.** What the code now does: the branch, the commit, and the setting that turns it off.
- **Evidence.**
  - The command that reproduces it, with seeds, turns, start and scenario.
  - The scorecard before and after (`python tools/econ_scorecard.py --label <name> --write`). It writes `scriptoutputs/eval_econ_<name>.md`, which is kept in git.
  - Any probe of the one thing changed.
  - Every figure must come from a run, never from memory.
- **Review.** The QA note (`docs/archive/reviews/`) and what it found.
- **Decision.** Daniel's ruling, or what waits for him.
- **Open.** What the evidence shows that is not yet fixed.

The scorecard measures the targets of `WORKSTREAM_ECONOMY_REVIEW.md` §5 on the `cartagena_1600` scenario, from the 1586 start, over 200 turns, on seeds 1700, 42, 7, 11, 99 and 123. Two cautions about the numbers:
- Rule-only runs: free, no model.
- One seed is one story; read the six together.

## Scoreboard

Each column is one scorecard. Its file is named in the header.

| Measure (target) | `main` b47e923 (`eval_econ_main-b47e923.md`) | PR #58 22d75db (`eval_econ_pr58-22d75db.md`) | Class purses (`eval_econ_class-purses.md`) | Needs buying, switch on (`eval_econ_needs-n2.md`) | Bread brake (`eval_econ_bread-brake.md`; `main` d768dd9 beside it: `eval_econ_main-d768dd9.md`) |
|---|---|---|---|---|---|
| Unexplained money, worst turn (< 1.0) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Houses failed at turn 100 (≈ ≤ 4) | 0 | 0 | 0.5 | 0.17 | 0.33 |
| Houses failed at turn 200, six seeds | 25 | 31 | 18 | 13 | 19 |
| Goods at a bound 10 turns running (≤ 3) | 0 | 0.17 | 0 | 0 | 0 |
| Contentment from turn 50 (≥ 0.55) | 0.687 | 0.775 | 0.701 * | 0.668 † | 0.695 |
| Poor / middle / high | 0.709 / 0.679 / 0.584 | 0.803 / 0.769 / 0.624 | 0.716 / 0.693 / 0.619 * | 0.699 / 0.627 / 0.580 † | 0.702 / 0.704 / 0.623 |
| Households' spending ÷ what they asked (≥ 0.6) | 0.343 | 0.323 | 0.333 | 0.349 | 0.343 |
| Hands at work ÷ room (≥ 0.6) | 0.460 | 0.441 | 0.467 | 0.506 | 0.476 |
| Houses' share of the money | 0.940 | 0.943 | 0.931 | 0.908 | 0.931 |
| Bread / fresh fish / flour / grain basket | 0.33 / 0.54 / 0.60 / 0.81 | 0.44 / 0.88 / 0.82 / 0.84 | 0.46 / 0.83 / 0.75 / 0.75 | 0.44 / 0.48 / 0.85 / 0.61 | 0.51 / 0.83 / 0.72 / 0.75 |

\* With class purses, contentment is what each class bought with its own purse. Before, it was the town's purchases shared among the classes by their baskets. The two are not the same measure: the class-purses figure is the stricter one, and the honest one.

† With the needs buying, contentment is still reckoned good by good against each class's old basket (step N3 changes it), so a class that moved from one good of a need to another reads as less content. The switch is off on `main`: this column is not what the game runs.

**Failing on every build:**
- **Households' spending against what they ask: about a third, against a target of 0.6.** The city asks for more than it can pay for. This was measured on 2026-12-01 and is still so.
- **Hands at work against room for them: under half, against 0.6.**

Neither has an owner yet.

---

## Entries

### 2026-12-09 — Substitution never worked; rebuilt (E37, PR #58)

**Question.** The run review of 2026-12-08 found one baker with 49,206 pesos. Daniel asked for substitution that works for every good and for the economy to be the game's strongest part.

**Found.** `town._apply_food_substitution` never moved anything. It read a per-class table the town's demand is not. Tomas had found this on 2026-12-04; it stayed on `main`.

**Change.** On branch `economy-demand-review`:
- `config.SUBSTITUTES`: households turn to a substitute on price and when sellers run out. They buy only what is for sale, after the substitute's own buyers, and it counts toward contentment.
- `SUBST_DEPTH = 0` turns it off.

**Evidence.**
- `python tools/staples_probe.py`. Six seeds, 100 turns: population 16,254 → 17,304; contentment 0.634 → 0.659; fresh fish basket 0.61 → 0.78.
- With it off, the turn log is identical to `main` (QA).

**Review.** `docs/archive/reviews/2026-12/2026-12-09_c16-qa_economy-demand-review.md` was AMBER: six findings, all fixed. The re-check (`…-recheck.md`) was AMBER again: the review's §9-§11 figures had been measured on an earlier commit, and two switches had no tests. These were fixed in 22d75db.

**Open.** A lone baker at 3.5× base still makes about 67,000 in 100 turns, against about 8,000 under its rules. Bread is inelastic, so substitution cannot break it.

### 2026-12-09 — The staple works make 1.5 a hand (E37, PR #58)

**Question.** Daniel: substitution is not enough if the substitutes are not there; make the staple works more productive.

**Change.** `config.STAPLE_LABOUR_MULT`: grain, fresh fish, flour, bread and salted fish make 1.5 a hand. It reaches output, input stocking, back-pressure and hiring.

**Evidence.**
- Six seeds, 100 turns:

  | Setting | Population | Contentment | Failures |
  |---|---|---|---|
  | 1.0 (substitution only) | 17,304 | 0.659 | 0 |
  | 1.5 | 17,747 | 0.700 | 0 |
  | 2.0 | 17,743 | 0.704 | 0.17 |

- 1.5 was chosen. Grain limits the chain beyond it.
- One bakery is held by flour, not by hands: at most 36 loaves in a turn with 6 hands, about 6 a hand, against about 146 asked.

**Open.**
- Grain is the root staple. Its basket barely moves with any setting.
- PR #58's 200-turn scorecard has 31 houses failing against 25 on `main`. The one shared purse bought food substitutes before luxuries.

### 2026-12-09 — Daniel's rulings: class purses, licence first, relation is gifts (E38, E39)

- **E39.** Each class buys from its own purse ("approved cure").
- **E38 completed.**
  - Of the three grants, the licence comes first (before the obligado del abasto and the encomienda).
  - The "good relation with the Governor" a licence needs is gifts: the favour the politics book counts (`politics.favour`, gifts halving in 8 turns).

### 2026-12-09 — Each class buys from its own purse (E39, branch `class-purses`)

**Change.**
- **Demand by class.** `town.class_shares` and `town.class_parts` split each good's demand among the poor, the middle and the high. What a class buys for its own kitchen is its own; the rest is shared by the classes' rows of `STRATA_BASE_DEMAND`, weighed by headcount. Goods no row names go by `config.CLASS_BUYER`.
- **Buying.** `market._fill_consumer_demand` buys each class's part with its own gold. A short offer is shared by what each class still wants, each class within its purse. Substitution works class by class.
- **Contentment.** Each class's contentment is what it bought, plus what its substitutes met.
- **Gremios.** A guild's members share what the classes can pay for.
- **Off switch.** `config.CLASS_PURSES = False` brings back the one pooled purse.

**Evidence.**
- The scoreboard above (after the QA fixes). 18 houses failed, against 25 on `main` and 31 on PR #58. That is the cure for PR #58's extra failures. The first scorecard, before the fixes, gave 21.
- On the 1600 start and the other rosters (seeds 1700 and 42, 100 turns, before the QA fixes): failures 16 → 13 against `main` (`default` 5 → 3 and 4 → 3; `ciudad` 3 → 2 and 4 → 4; `cartagena_1600` 0 → 1 and 0 → 0). Population ends 4 to 8% lower on `cartagena_1600` and `default`. Growth there is held by housing.
- Tests: `tests/core/test_class_purses.py`, five tests:
  - an empty purse buys nothing;
  - the poor do not pay for chocolate;
  - a short offer is shared within purses;
  - contentment is what each class got;
  - money balances in a rule run.
- Four tests changed:
  - The E20 contentment tests now clear the classes' purchases. They test the pooled reckoning, which is still used when `CLASS_PURSES` is off.
  - The guild test now has both members ask the floor each turn, as a member keeping it does. Before, it passed with sharing removed (QA finding 1).
  - In `tests/core/test_substitution.py`, the contentment test clears the class credit too, and the after-the-luxuries test gives the high class the purse and both goods.

**Open.**
- Half a house a seed fails before turn 100 (none on `main` or PR #58): La Casa Flamenca (turn 78 on seed 42, 80 on seed 7) and El Armador Criollo (turn 65 on seed 123), export merchants that sell nothing to the town. With purses off, Flamenca recovers. Why: not yet traced (QA, finding "early failures").
- **The middle class's money sits unspent** (QA finding 4). With purses on, the middle purse peaks at 7,000 to 28,000 between turns 30 and 150 on every seed (about 1,300 to 2,700 with purses off); on seed 7 it holds 23,659 at turn 200, about 10% of the money. The goods it wants are short (bread: 3.7 bought of 24.3 wanted). The cure is supply (licences), and money that waits for goods is idle money.
- The high class is the least content (0.62): its luxuries are not made in the 1586 scenario.
- Bread's basket is 0.46 for the town, and about 0.26 to 0.30 for the poor (seeds 1700 and 42, turns 150 to 200).
- Clothing demand swings from 9 to 61 a turn in the guild test's run, on both the pooled and the class purses. Not traced.

### 2026-12-09 — QA on the class purses: AMBER, fixed (branch `class-purses`)

**Review.** `docs/archive/reviews/2026-12/2026-12-09_c16-qa_class-purses.md`. The claims held in 24 runs: four rosters, both starts, three eras, purses on and off, a player, a save and load. Unexplained money stayed 0.0 and no purse went below 0. Seven findings:

| Finding | Status |
|---|---|
| 1. The guild test passed with sharing removed | **Fixed.** Members ask the floor each turn; the test fails with sharing removed |
| 2. Most of the new behaviour had no test | **Fixed.** Five tests: a class in debt, price-moved demand by class, headcount, the kitchen, the pooled purse when off. Each fails with its defect put back. Not covered: the guild cap reckoned on full want |
| 3. A negative class purse was refunded from nothing | **Fixed.** A class spends only what its purse holds and is never refunded. The old "no budget is no stop" rule now applies only to the pooled purse |
| 4. The middle class's money sits unspent | **Open.** Recorded above |
| 5. Hard-coded class shares | **Fixed** (`config.STRATA_*_SHARE`) |
| 6. `CLASS_PURSES = False` drifted from 22d75db on seed 1700 | **Fixed.** One buyer now takes the pooled purse's arithmetic exactly; seeds 1700 and 42 hash identical over 200 turns |
| 7. Journal wording | **Fixed** (this file) |

**Evidence.** Scorecard re-run after the fixes (`eval_econ_class-purses.md`): 18 houses failed, against 21 before the fixes. The house-builders are 12 of the 18 (tejar 4, lime kiln 3, sawmill 3, brick kiln 2). 535 tests pass.

### 2026-12-09 — Rulings: licences revoked to the Crown, the player pays the same; needs on Victoria 3's model (E38, E40)

- **E38.** The Governor can revoke a licence; the building passes to the Crown. The player pays the same as a house. Still open: the estanco in the first build.
- **E40.** Demand is to be rebuilt as needs satisfied by goods (Victoria 3). Scoped in `NEEDS_DESIGN.md`, not built. The first step (N1) must hold today's spending within 5% before anything moves.

### 2026-12-10 — Licences to open a business: the order FOUND (E38, branch `licences-e38`)

**Question.** Ruling E38: a house needs a licence for each new building, paid to the Governor's treasury at the cost of building it, and given only to a house in his favour. Daniel, 2026-12-10: build it without the estanco. Until now no house could open a business at all, so a lone seller of a staple had no rival (review §6).

**Change** (commits b93fbd7 and, after QA, 827c3a9).
- **The order.** `FOUND <the building's own name> [thatch|timber|stone]`, for example `FOUND panadería`. It is in `agent_actions.VERBS` (46 verbs) and the ontology, is read from words and from a typed order, and passes the same gates for every house.
- **The gates.**
  - Legality: licences are on, the trade belongs to the era, and the house's favour with the Governor is at least `GOV_RULE_FAVOUR_LICENCE` (60, from gifts).
  - Standing: a live house that runs buildings of its own.
  - Rate: `FOUND_MAX_OPEN` (1) new building under way per house.
  - Means: cash for the licence and the first turn of the work.
- **The money.** The licence costs `LICENCE_FEE_MULT` (1.0) × the building's work at base prices, the figure a player's new building is charged for its work. It goes at once from the house to the Real Caja (the Governor's treasury), inside the city, and is not returned if the work is abandoned.
- **The tax.** A founding sets the house's alcabala tier from its licences: a hacendado who founds a mill or a workshop stops being exempt. Only a founding does this. The Governor's `GRANT` and `REVOKE` and the Cabildo's trade licence change the licences and leave the tier as it was, as they did before this change (QA re-check, finding 2).
- **The building.** It is a work of the works book (`obras.py`, kind "new"): the house buys its materials and pays its labour, and it serves when the work is done. It carries its own licence (`building.licence`). The buildings a world starts with hold theirs.
- **The briefing.** A house that could pass the gates is offered at most `FOUND_OFFER_MAX` (2) trades, its own chains first and then the dearest goods. A house with the cash and not the favour gets one line saying what the Governor asks.
- **Rule houses** (ruling A3) found through the same gates: `agent_actions.rule_house_founds`, called from `obras.rule_turn`. When a good has averaged `RULE_FOUND_PRICE_MULT` (1.5) × its base over `RULE_FOUND_TURNS` (6) turns, the richest house that can carry it gives the Governor what his favour asks and founds the works that make it; one founding a turn, no second founding of a trade within `RULE_FOUND_COOLDOWN` (12) turns, and none while a new works of that trade is still being built anywhere in the city. **It is off** (`config.RULE_FOUND_ON = False`): see the evidence.
- **Off switches.** `config.LICENCES_ON = False` refuses every licence. With `RULE_FOUND_ON` off, a rule-only run is the run of `main` b4cedcf: the golden run is unchanged.

**Evidence.** All runs: `cartagena_1600`, 1586 start, seeds 1700, 42, 7, 11, 99 and 123, rule-only.

1. *Entry works, in the test case of review §6.* `python tools/staples_probe.py --baker 3.5 --turns 100`, then the same with `--found 10`. With `--found`, at turn 10 the richest house that bakes no bread gives the Governor what his favour asks and orders `FOUND panadería`, from its own cash and through the gates. Means over the six seeds; the second column is a run of 616597c (the first run, on b93fbd7, was before the tax fix: every entrant here is a farm-only house, which now pays alcabala on its bread, and bread ended at 9.35 then):

| The one baker asks 3.5× base, 100 turns | No entry | A second bakery by licence at turn 10 |
|---|---|---|
| The baker's cash at the end | 40,784 | 7,055 |
| Bread's price at the end | 43.74 | 12.15 |
| Bread's basket got | 0.52 | 0.69 |
| Flour's basket got / flour's price | 0.45 / 2.82 | 0.17 / 3.18 |
| Population at the end | 11,844 | 14,690 |
| Contentment | 0.581 | 0.611 |
| Houses failed, a seed | 0.83 | 0.17 |

   The second bakery came into service between turns 17 and 24 (the work is two turns; the rest is waiting for materials). It baked 2,785 to 4,828 loaves, and no founder failed: they ended with 16,548 to 36,003 pesos. Flour is now the limit: the two bakeries bid for the same mill's flour.

2. *With the rule off, nothing moves.* `python tools/econ_scorecard.py --label licences-found --write` (`scriptoutputs/eval_econ_licences-found.md`) is the class-purses scorecard figure for figure: 18 houses failed, contentment 0.701, unexplained money 0.

3. *The rule houses' founding makes the city worse.* `python tools/econ_scorecard.py --set RULE_FOUND_ON=True --label licences-rule-found-on --write` (`scriptoutputs/eval_econ_licences-rule-found-on.md`, on 827c3a9):

| Six seeds × 200 turns | Rule off | Rule on |
|---|---|---|
| Houses failed at the end | 18 | 39 |
| Houses failed at turn 100 | 3 | 7 |
| Contentment from turn 50 | 0.701 | 0.707 |
| Hands at work ÷ room | 0.467 | 0.365 |
| Houses' share of the city's money | 0.931 | 0.854 |
| Population at the end, mean | 25,000 | 22,937 |
| Bread / flour basket | 0.46 / 0.75 | 0.63 / 0.61 |
| Unexplained money | 0 | 0 |

   Before the QA fix (b93fbd7, the rule blind to works being built) 42 houses failed. More patient settings on b93fbd7, same six seeds: 24 turns dear with a 48-turn cooldown, 35 failed; 2.5× base, 33; 24 turns, 48 cooldown and 2.0× base, 24. None beats the rule off (18), and population ends lower in all of them (21,498 to 22,556 on average).

   **Why, traced on seeds 123 and 1700 (b93fbd7, 1586 start, 200 turns):**
   - *The foundings bunch after the fire.* Seed 123: 14 foundings, 13 of them between turns 7 and 37. Seed 1700: 10, all between turns 7 and 36. Prices are dear then because the city is burned.
   - *The same trade is entered again and again.* Seed 123: three bakeries, three smithies, three salting works. Seed 1700: smokehouses at turns 12, 24 and 36, the second founded before the first served (a founded works took 13 to 21 turns to serve; QA, finding 3 and the re-check). Buildings in the city go from 43 to 53.
   - *Staples are made in plenty and their prices fall.* Seed 123: bread baked 12,145 → 18,707, fresh fish 9,968 → 19,666; bread ends at 7.5 against 10.1, salted fish at 3.2 against 6.0. On seed 1700 smoked fish falls from 45 to 6 or 7, against 10 or 11 with the rule off (QA).
   - *Households then spend less in all.* Seed 123, 200 turns: the middle class spends 186,417 against 240,105, the poor 184,440 against 198,896, the high 178,081 against 200,832: about 91,000 less, 14%. The middle's income hardly moves (241,202 against 246,817) and its purse ends at 47,109 against 1,287. Cheaper food is not replaced by other buying: this is the idle money of the class-purses entry, much larger.
   - *More buildings share less revenue.* Seed 123: the houses hold 153,850 at the end against 214,623, and profits paid to owners fall by 24,591.
   - *Who fails.* Mostly houses that founded nothing: 9 of 13 on seed 123, 6 of 7 on seed 1700, among them the makers already in the trades entered (Tahona Espinoza, Molino del Río, Ahumadero El Humo, which ends with 13,256 when the rule is off) and the makers of building materials. Founders: 4 of 11 on seed 123, 1 of 9 on seed 1700.
   - *Not the cause:* the founders' cash (above); the fees and gifts (seed 1700: 4,150 and 574, against a fall of about 40,000 in the houses' gold; QA); hands drawn away (live buildings that were not founded are at 0.493 of room with the rule on and 0.492 off; the measure falls because failed houses and new buildings count as empty room; QA).
   - *A note on tools:* no house in this city makes tools, so their price always reads dear, and the smithies founded made little (463 and 705 tools in 170 turns; QA).

4. *Tests.* `tests/core/test_licences.py`, 20 tests (one slow): the order's shape in words and typed; no licence without favour, and nothing paid; the threshold is the rule Governor's; the fee equals the work's cost and reaches the Real Caja with no money made or lost; means and rate; a dry run changes nothing; the off switch; a trade outside the era; the founded bakery comes into service and bakes, with no unexplained money over 25 turns; a save carries the licence and the work; the briefing offers only what would pass; the rule founds what is dear, gives first, respects the cooldown, founds nothing it cannot carry, passes over a house that already runs those works and a trade still being built, and is off by default; the standing gate; the tax tier after a founding; an abandoned founded work counts its fee as lost, and a work without a licence reports as before. The worst-case briefing test now also runs with a cast that is rich and in favour: 8,961 tokens of 9,000 with its two FOUND lines (9,022 with three longer ones, before the fix). Full suite: 574 passed. Ruff clean. Ontology check clean.

**Review.** Re-check, `docs/archive/reviews/2026-12/2026-12-10_c16-qa_licences-e38_recheck.md`: AMBER on 616597c. Fixes 1, 4, 5, 6a and 6b hold and 3 holds in part; with the rule off six turn-log hashes equal `main`; his new findings were this entry's stale figures (corrected here) and the three items marked "re-check" under Open. First review, `docs/archive/reviews/2026-12/2026-12-10_c16-qa_licences-e38.md`: AMBER on 7ba036f. The off switch (five turn-log hashes equal to `main`), money, save and load, the gates and every figure above held. Findings:

| Finding | Status |
|---|---|
| 1. A briefing with three FOUND lines passed its budget (9,022 of 9,000) | **Fixed.** Two shorter lines; the worst-case test covers it |
| 2. This entry joined a 1600-start run to the 1586 runs | **Fixed** (evidence 3, rewritten from traced runs) |
| 3. The rule founds a trade again before the first works serves | **Fixed in part.** The rule now waits while one is being built; the rule still fails houses and stays off |
| 4. No test for the standing gate or for "already runs those works" | **Fixed.** Not covered: a fee taken on a dry run, which `preview` undoes |
| 5. A farm-only house that founds a workshop sold free of alcabala | **Fixed.** The tier follows the licences |
| 6a. The gift's margin written in the code | **Fixed** (`RULE_FOUND_GIFT_MARGIN`) |
| 6b. An abandoned founded work says "0 pesos perdidos" and keeps its grant | **Fixed** after Daniel's ruling (below): the notice counts the fee as lost. The grant stays on the book, as a record of what was paid for |
| 6c. FOUND's trade names join the `where` list other orders read | **Open** |

**Decision.** Daniel, 2026-12-10, in session, answering the three questions of pull request 61:
- **An abandoned founded work: no return.** The fee stays in the Real Caja. The notice of the abandoned work now counts it with what the house lost (`obras._abandon`).
- **The tax tier: good.** A hacendado who founds a workshop pays alcabala like any workshop.
- **A gift that reaches favour 60 also earns the old trade licence from a rule Governor: accepted.** Nothing is changed.

The rule houses' founding stays off.

**Open.**
- **Rule houses' founding fails houses** (evidence 3): entry into staples lowers what households spend in all. Slower entry helps and does not cure it. The cure is on the demand side: something else to buy with what is saved on food (the needs work, E40) and the goods the middle class lacks.
- **Not traced:** why population ends lower with the rule on though food is cheaper (seed 123: housing works paid to the poor fall from 9,900 to 2,500); why the city's money stock falls by about 26,000 on seed 1700 (QA).
- **The rule founds a trade again the turn after the first works serves** (re-check, finding 3; seed 1700: the smithy serves at turn 24 and is founded again at 25). The six-turn price average has not yet seen the new maker. The rule is off.
- **The alcabala tier after a `GRANT` or `REVOKE`** (re-check, finding 2): a hacendado given a trade licence stays exempt; a founder whose industry licence is revoked keeps paying. For Daniel: should the tier follow every licence change, or only a founding?
- **`RULE_FOUND_GIFT_MARGIN` below about 0.5** makes rule houses give and then be refused, because the gift is rounded to whole pesos (re-check, finding 5). The config line says so.
- **Tools** have no maker in this city: the rule should leave a good out while nobody makes it, or the roster needs a smith.
- **A model Governor has no say yet.** The favour threshold decides, whoever plays the Governor. His own grant or refusal needs a request on his docket.
- **Revocation.** The Governor's `REVOKE` still takes only the three old licences (trade, industry, farm). A building's licence revoked, and the building passing to the Crown, is not built.
- **The player** opens a building as before, without a licence or the favour; ruling E38 says the player pays the same.
- **A gift for a licence also earns the old trade licence** (accepted by Daniel, above). A rule Governor gives a trade licence to any house at favour 60 (`rule_governor`), so a house that gives for a FOUND receives one too.
- **The old three licences** (`Casa.licenses`) are now only categories: a founded building adds its category to the house.
- **An abandoned founded work** keeps its grant on the politics book and its category among the house's licences. Daniel ruled on the fee (no return), not on the grant.
- **The `where` list** of a typed order now carries the trades a house could found, so HIRE or REPAIR may name a building the house does not own; the gates' old fallback then acts on another of its buildings (QA 6c; the fallback is older than this change).
- **The schema** of a decision is at 1,442 of its 1,450 tokens (QA).

### 2026-12-10 — Needs, step N1: the table and the amounts (E40, branch `needs-n1`)

**Question.** Ruling E40 (needs satisfied by goods), step N1 of `NEEDS_DESIGN.md`: write the needs table and calibrate each class's amounts so that the needs ask what the town asks today, need by need, at base prices. Daniel's answers of 2026-12-10 (`NEEDS_DESIGN.md` §7, §7b) are the brief.

**Change.** Nothing is bought by need yet. The market clears today's demand for goods, as on `main`.
- **`config.NEEDS`**: the eight needs of `NEEDS_DESIGN.md` §3, each with its goods, their weights and the need's elasticity.
- **`config.NEEDS_AMOUNT`**: each class's amount of each need, in value at base prices a turn, for the class at its usual size.
- **`config.NEEDS_LEFT_OUT`**: paper and livestock (Daniel: "leave out for now").
- **`c1600/systems/needs.py`**: what each class asks of each need this turn (`asked`): its amount, by headcount, by the turn's events (`demand_mult`: Holy Week, the fleet), by the need's elasticity against the need's price index. Basic food keeps a floor of 0.30 of its amount (today's staples keep 0.15 to 0.30).
- **The weights of `config.NEEDS` are read by no code yet.** The amounts are plain value at base prices; N2 uses the weights when it buys.
- **`config.NEEDS_DEMAND`** is **off**. On, the turn log gains `town.needs` (what the needs would ask) and nothing else changes: a test holds prices, population and every house's money equal to the run with it off.
- **Two simplifications of N1**, to be replaced at N2:
  - A need's price index is the plain mean of its goods' price against base.
  - A good that meets two needs of a class (bread, cured meat, clothing, wine, chocolate, fine linen) is shared equally between them when today's demand is read as needs.

**Evidence.**

1. *At base prices the needs ask what the town asks today, in the `cartagena_1600` scenario.* `python tools/needs_calibrate.py` (a new 1586-start city, seed 1700, 8,000 people, no prices applied) prints the table `NEEDS_AMOUNT` holds. Value at base prices a turn:

| Need | Poor | Middle | High |
|---|---|---|---|
| Basic food | 581.0 | 262.8 | 76.7 |
| Good food | | 433.0 | 194.8 |
| Simple clothing | 558.9 | 170.3 | |
| Fine clothing | | 127.3 | 222.7 |
| Drink | 120.0 | 72.0 | 216.0 |
| Fine drink | | | 350.0 |
| Tobacco | 49.9 | 93.6 | 62.4 |
| Fine goods | | | 300.0 |
| Asked today for goods of no need | 20.0 | 0.0 | 310.8 |
| The class's total today | 1,329.8 | 1,159.0 | 1,733.4 |

   In other rosters the table does not hold (QA, finding 1): at base prices the needs ask 0.908 of today's demand in `default` (what the server runs for `--start 1600`) and `ciudad`, and 0.715 in `frontier`. There the poor and middle are asked for tobacco that today's demand does not ask for, and `indigo_dye` and `quina_extract` are in no need.

   The shares are not the draft's. The poor's basic food is 44% of what they ask (the draft said 55%) and their simple clothing 42% (15%): their part of today's demand is 11.8 garments at a base price of 40.

2. *Paper and livestock are in today's demand.* The review of `NEEDS_DESIGN.md` on 2026-12-10 said no class's basket holds them. That was wrong: they are in no row of `STRATA_BASE_DEMAND`, but the town asks for them through `BASE_PAPER_BUNDLE_DEMAND`, `BASE_LIVESTOCK_DEMAND` and `CLASS_BUYER` (paper to the high, livestock to the poor). At base prices the high ask for 300.0 of paper a turn, 17% of all they ask, and the poor for 20.0 of livestock. Daniel's "leave out for now" was given on the wrong statement. The 10.8 of cloth the high ask for has no need either: the draft gives them no simple clothing.

3. *Along a run the needs ask less than today's demand.* `python tools/needs_calibrate.py --runs`: six seeds × 200 turns of today's economy; each turn, today's demand valued at base prices against `needs.asked` at that turn's prices. Means a turn:

| Class | Need | Today asks | The needs ask | Needs ÷ today |
|---|---|---|---|---|
| Poor | Basic food | 1,389.2 | 1,298.1 | 0.93 |
| Poor | Simple clothing | 2,407.8 | 1,459.6 | 0.61 |
| Poor | Drink | 279.8 | 228.3 | 0.82 |
| Poor | Tobacco | 129.6 | 159.5 | 1.23 |
| Middle | Basic food | 642.1 | 587.2 | 0.91 |
| Middle | Good food | 1,113.1 | 1,032.9 | 0.93 |
| Middle | Simple clothing | 723.9 | 444.7 | 0.61 |
| Middle | Fine clothing | 560.0 | 244.8 | 0.44 |
| Middle | Drink | 167.9 | 137.0 | 0.82 |
| Middle | Tobacco | 243.0 | 299.2 | 1.23 |
| High | Basic food | 188.8 | 171.4 | 0.91 |
| High | Good food | 512.0 | 464.7 | 0.91 |
| High | Fine clothing | 487.3 | 428.2 | 0.88 |
| High | Drink | 274.6 | 410.9 | 1.50 |
| High | Fine drink | 1,085.2 | 659.9 | 0.61 |
| High | Tobacco | 162.0 | 199.4 | 1.23 |
| High | Fine goods | 1,015.3 | 576.2 | 0.57 |
| All | All needs | 11,381.8 | 8,801.9 | 0.773 |

   Paper and livestock, outside the needs, are another 643.0 a turn, 5.3% of today's asked value. **The step's own test, "within 5% on six seeds", does not hold along a run; it holds at base prices.** One cause is measured, on seed 1700 over 200 turns: prices sit far from base (clothing 0.59 of base, cloth 0.58, chocolate 0.54, cured tobacco 0.64; wine 1.71, fine linen 1.64, grain 1.37), and a need's elasticity is not its goods'. Clothing at −1.10 and cloth at −0.80 today make cheap clothing asked for much more; simple clothing at −0.30 does not. Fine drink averages cheap chocolate with dear wine, so its index is near base and it asks little more. QA took the gap apart at the same prices (`docs/archive/reviews/2026-12/2026-12-10_c16-qa_needs-n1.md`, finding 2): about 72% is prices against the needs' elasticities, about 18% the events' `demand_mult` that `needs.asked` did not read when this table was run, and about 10% the purses' boost on today's demand (×1.025; it touches bread, fish, sausages, clothing, tobacco and chocolate), which the needs do not have until N4. With no boost and no events the needs match today's demand exactly. `asked` now takes `demand_mult` and the town passes it; the tool's table above is as run, without it.

4. *Nothing moves with the switch off.* The golden run is unchanged. Full suite: 585 passed. `tests/core/test_needs.py`, 11 tests (four added after QA: what is recorded is this turn's needs at this turn's prices and events; each class counted by its own people; the price index reads only goods of the era and only basic food has a floor; the order of the needs): the table names real goods; the amounts are today's at base prices within 5%, need by need and in all; what no need asks for is only the goods left out and the high's cloth; a good of two needs is shared and one left out meets none; a need follows headcount and its price, and basic food keeps its floor; a need with no good in the era asks nothing; the switch on records and changes nothing in the run.

**Review.** `docs/archive/reviews/2026-12/2026-12-10_c16-qa_needs-n1.md`: AMBER on 44feca9. Held: the switch on against off (whole turn-log hashes without `town.needs`, on four runs and three scenarios, across saves), the golden run, every figure above. Findings and what was done:

| Finding | Status |
|---|---|
| 1. The calibration holds on `cartagena_1600` only | **Stated** (evidence 1). Open, for Daniel |
| 2. The explanation of the 0.773 left out the events and the boost | **Fixed:** his split is in evidence 3; `asked` now follows `demand_mult` |
| 3. The weights are read by no code; the amounts are unweighted value | **Stated** (Change). Open, for Daniel |
| 4. Six defects passed the tests | **Fixed:** four tests added, and the switch-on test compares the whole of the town's record |
| 5. `NEEDS_DESIGN.md` still said no class asks for paper or livestock | **Fixed** |
| 6. Wording: 13 garments, the floor "as today's staples", sausages | **Fixed** |
| 7. The tool compares demand at clearing prices with needs at end-of-turn prices (0.777 at the same prices) | **Open**, noted in the tool |

**Decision.** For Daniel:
- **Paper and livestock.** They are asked for today (evidence 2). Left out, the high stop asking for paper when the needs buy (N2), and the paper mill loses its buyers. Keep them out, or put paper back in fine goods and livestock in basic food?
- **The elasticities of §3** are the draft's. With them the town asks for less clothing and fewer luxuries than today when those are cheap (evidence 3). Keep the draft's, or set each need's elasticity nearer its goods' at N2?

**Open.**
- **For Daniel (QA):** should the table also hold for the `default` roster, with its own amounts, or is that left to N6? And is a need's amount plain value at base prices, as built, or value × weight, as §3 reads? Counted with weights, today's basket meets 0.50 of the high's fine goods, 0.63 of their drink and 0.83 of the poor's simple clothing.
- **The price index** is a plain mean (N1), over every good of the era whether it is on sale or not. At N2 it should be the mix the class bought, so a need with one cheap good and one dear good is priced by what is bought.
- **The high's cloth** (10.8 a turn at base) has no need.
- **The amounts are calibrated on the 1600 era**, where molasses stands in for rum and cured tobacco for cigars. Later eras are not measured.

### 2026-12-10 — Needs, step N2: each class buys its needs (E40, branch `needs-n2`)

**Question.** Step N2 of `NEEDS_DESIGN.md`: the classes buy by need. Daniel, 2026-12-10, in session, on the four questions of pull request 63: paper and livestock go back in their needs; each need's elasticity is set nearer its goods'; the table holding for other rosters is left to the last step; a need's amount is plain value at base prices.

**Change.** With `config.NEEDS_DEMAND` on, and it is **off**:
- **The town's demand for goods comes from the needs** (`needs.demand`, called from `Town.consumer_demand`). Each class's need is valued for the turn. Its value is split among the need's goods, and each good's part becomes a quantity at its base price.
- **The split** (`needs.mix`) starts from the mix the class buys today at base prices (`config.NEEDS_MIX`, printed by `tools/needs_calibrate.py`). A good's share is multiplied by (price ÷ base) to the power −`NEEDS_SPLIT_POWER` (2.0), and all shares are brought back to 1. A dear good loses part of its share, not all (Daniel, §7b). A good the class does not buy today stays at 0.
- **A good the class could not get** loses share the next turn: its share is also multiplied by the part of what was asked of it that was not short because it sold out (`Market.needs_short`; a good left on sale that a class could not pay for is not short), smoothed over turns (`NEEDS_AVAIL_SMOOTH` 0.5), never under `NEEDS_AVAIL_FLOOR` (0.25).
- **The same turn**, once every good has served its buyers, a class that still has money asks `NEEDS_SPILL_SHARE` (0.80) of the value it went short of, in goods of a need that sold out, of that need's goods still on sale that it was served in full (`needs.spill`, called from `Market._fill_consumer_demand`). What stood in is counted once, as a substitute (`town.substituted`), and not as bought.
- **The market sells as it does today:** each class from its own purse, cheapest offer for its quality first, the demand curve at the offer's price, the countryside's reserve, the guilds. The substitution chain (`SUBSTITUTES`) is not used with the switch on.
- **What a class asks for today that none of its needs lists** (the high's cloth; dyes and quina in other rosters) is asked for as today.
- **The need's price index** is the price against base of the mix the class buys, no longer a plain mean.
- **The elasticities** are the value-weighted mean of each need's goods' own in today's basket: basic food −0.20, good food −0.65, simple clothing −1.05, fine clothing −1.25, drink −0.80, fine drink −1.35, tobacco −0.35, fine goods −0.95.
- **Paper and livestock** are in fine goods and basic food. `NEEDS_AMOUNT` is calibrated again: the high's fine goods 600.0 (300.0 before), the poor's basic food 601.0 (581.0).
- **The weights of `config.NEEDS` are not read when buying.** A class starts from today's mix, which already holds what each good is worth to it. They wait for N3.
- **Not in this step:** contentment and growth by need (N3); amounts that follow the purse (N4); the briefing (N5).

**Evidence.** `cartagena_1600`, 1586 start, six seeds × 200 turns, rule-only.

1. *The scorecard with the needs buying.* `python tools/econ_scorecard.py --set NEEDS_DEMAND=True --label needs-n2 --write` (`scriptoutputs/eval_econ_needs-n2.md`, on 22086e1, after the QA fixes), against today's demand (`eval_econ_licences-found.md`, the same figures as class purses):

| | Today's demand | The needs buying |
|---|---|---|
| Unexplained money, worst turn | 0 | 0 |
| Houses failed at the end, six seeds | 18 | 13 |
| Houses failed at turn 100, a seed | 0.5 | 0.17 |
| Goods at a bound 10 turns running, a seed | 0 | 0 |
| Contentment from turn 50 | 0.701 | 0.668 |
| Poor / middle / high | 0.716 / 0.693 / 0.619 | 0.699 / 0.627 / 0.580 |
| Households' spending ÷ what they asked | 0.333 | 0.349 |
| Hands at work ÷ room | 0.467 | 0.506 |
| Houses' share of the city's money | 0.931 | 0.908 |
| Population at the end, mean | 25,000 | 24,255 |
| Bread / fresh fish / flour / grain / salted fish basket | 0.46 / 0.83 / 0.75 / 0.75 / 0.95 | 0.44 / 0.48 / 0.85 / 0.61 / 0.90 |

   The step's test holds: unexplained money 0, and houses failed no worse than class purses. **The houses failed are not evidence of better:** on the build before the fixes (b32dcdb, 17 against 18 here) QA found 41 against 38 on eight more seeds and 21 against 20 from the 1600 start, and 14 to 23 on changing one setting of the needs. The fixed build has not been run on other seeds.

   **Contentment and population are lower, and QA traced it to the measure** (b32dcdb): no run had a turn of emigration; growth stalls on more turns because contentment, still reckoned good by good against the old baskets, stays under 0.65. Read by value per need, the classes are as well or better served in basic food and simple clothing, and worse in drink, tobacco and luxuries. **Fresh fish is not shorter:** with the needs it is asked for less (51.8 a turn against 92.3) and bought slightly more (31.5 against 30.7); its basket falls because today's chain credits salted fish against the fresh-fish basket and the needs do not (QA, finding 3).

   **Other rosters do worse with the switch on** (QA, b32dcdb, six seeds, 1600 start): in `default` 94 houses failed against 82 and population ended at 17,080 against 21,249; population also ends lower in `ciudad` and `frontier`. The tables are calibrated on `cartagena_1600` only. The switch is one setting for every roster, the server's too.

2. *The second pass within a need is what holds the houses up.* Without any second pass (the first build, the same six seeds; QA reproduced it) 35 houses failed, population ended at 20,569 and the houses held 0.748 of the money: what a class could not get of one good was simply not spent that turn. The second pass as first built (b32dcdb) asked mostly with an empty purse: about 92% of what it asked went unfilled for lack of money and still pushed prices up (QA, finding 1); it now asks only with money left, and only for goods that sold out.

3. *At base prices the needs ask for the goods the town asks for today:* each good within 5%, the whole within 1% (`tests/core/test_needs.py`).

4. *With the switch off nothing moves.* The golden run is unchanged. Full suite: 595 passed. `tests/core/test_needs.py`, 21 tests; the ten new ones: at base prices the needs ask for today's goods in today's order; the mix is today's at base, and a dear good loses part of its share, not all; a good of a later era takes a share and one not in the era takes none; a good the class could not get loses share the next turn and never all of it, and the Governor's reckoning without a market moves nothing; what no need lists is asked for as today; each class buys from its own purse and no money goes unexplained over 30 turns; the second pass, exactly (which goods are short, how much is asked of which, and that what stands in is counted once at its value); in a run nothing is counted both as bought and as standing in; the town's demand turns from a dear good to the need's others, and a good the class does not buy does not move the need's price; a save carries the needs and the run goes on the same.

**Review.** `docs/archive/reviews/2026-12/2026-12-10_c16-qa_needs-n2.md`: AMBER on b0dfe77; not to be switched on yet. Held: with the switch off every turn log equals `main` in 14 runs; with it on, 76 runs with no unexplained money, no purse under zero, saves resuming the same. Findings:

| Finding | Status |
|---|---|
| 1. The second pass asked with an empty purse and pushed prices up; availability took "could not pay" for "could not get" | **Fixed** (22086e1): spent classes ask nothing; only sold-out goods are short |
| 2. A unit of the second pass was counted as bought and as standing in | **Fixed:** counted once, as standing in |
| 3. This entry's fresh-fish item was false | **Fixed** (evidence 1) |
| 4. The `default` roster does worse with the switch on | **Stated** (evidence 1). Open |
| 5. Five planted defects passed the tests | **Fixed:** tests added for each |
| 6. `NEEDS_DESIGN.md` contradicted itself on paper and livestock, labelled a switch-on figure "switch off", and said "no spill"; the tool's footer | **Fixed** |
| 7. The mix swings turn to turn; price swing up 4% over all goods (livestock much more, on b32dcdb) | **Open**; not measured again after the fixes |
| 8. The Governor's reckoning without a market is never called | **Open** (dead code, older than this change) |

The fixes have not had a re-check.

**Decision.** For Daniel: the switch stays off until N3, when contentment and growth read needs and the measure is fair to it.

**Open.**
- **Contentment and growth still read goods, not needs** (N3): that is why population ends lower with the switch on.
- **The switch is one setting for every roster.** It needs a table for `default`, or a setting by scenario, before it goes on.
- **The golden run** does not move: the switch is off. It moves when the switch goes on.
- **The split's steepness** (`NEEDS_SPLIT_POWER` 2.0), the smoothing and the floor are first figures, not tuned.
- **Other rosters** (`default`, `ciudad`, `frontier`): the tables are calibrated on `cartagena_1600` only (left to N6 by Daniel).
- **A class never turns to a good it does not buy today** (the poor to wine, the middle to fine linen): a share of 0 stays 0.
- **The comparison tool's `--runs`** gives 1.004 of today's demand on b32dcdb (QA), against 0.773 at N1: the elasticities and the price index changed.

### 2026-12-13 — The Cabildo's brake on the price of bread (A27, branch `abasto-brake`)

**Question.** In the first full live game (`RUN_REVIEW_2026-12-08.md`, seed 1700, 100 turns) the one baker, a model house, held bread at its ceiling of 49 for most of the run and ended with 49,206 pesos; under rules the same house ends near 8,400. No councillor moved a cap, because a rule councillor moved a tasa only on his own input. Daniel, 2026-12-13 (ruling A27): build a brake on a necessity's price through the Cabildo.

**Change.** Branch `abasto-brake`. Off switch: `CABILDO_ABASTO_GOODS = ()`.
- **The council moves a cap on bread.** When the plaza sells bread above `CABILDO_ABASTO_TRIGGER` (2.0) times its usual price and no rule councillor's motion is open, the most honoured rule councillor who does not make bread moves `TASA bread` at `CABILDO_ABASTO_AT` (1.3) times the usual price: 18.20. It is the council's last business of the turn, after a request to the Governor.
- **The cap is renewed while it binds.** Three turns before it lapses it is moved again at the same price, if the plaza quoted 0.95 of the cap or more (`CABILDO_ABASTO_BINDS`) in any of the last four turns. The council keeps its own cap and no other: a tasa in force above 18.20 counts as none (a baker could move one at the ceiling), and one under it is left to whoever moved it.
- **A cap in force is lowered or left to lapse, never raised.** The gate refuses a motion for a higher cap, and a higher cap carried beside a lower one has no effect. This holds for every good. As the council's business, a councillor with no stake agrees to a cap on a staple sold dear: one under the plaza's price when no cap is in force, and one no higher than the cap in force when there is one; otherwise he votes by the mover's name and record, as on any motion.
- **A cast councillor does not stay the council.** Only rule houses' own motions count as "already tried this term" (one that fell with its mover's seat does not), and only a rule house's open motion makes the brake wait.
- **A cap carried again at the same price does not wake a model Governor.** It takes effect the next turn; he can veto it only if he is deciding that turn for another reason. His veto was the first cap's.
- **The price bounds** (the third item of A27; agents, not the economy): a `PRICE` that cannot move a price standing on the plaza's floor or ceiling is refused with the bound named; the memory states it first and names the good; the refusal does not wake the house the next turn.

**Evidence.** All on Python 3.12 (the Docker image), `cartagena_1600`, the 1586 start.

1. *The case it was built for.* Seed 1700, 60 turns, the baker as the only cast house, raising bread 10% every turn from turn 6 (the live baker's habit; script in the session, not in the repository):

| | Bread, mean from turn 20 | Bread, dearest | Turns capped | Baker's cash at 60 | People at 60 |
|---|---|---|---|---|---|
| Brake off | 44.0 | 49.0 | 0 | 22,674 | 8,120 |
| Brake on | 19.4 | 33.0 | 45 | 9,780 | 8,489 |

   The cap takes four to five turns from the trigger to being in force (moved, voted, carried, enacted), so bread still reaches 33 once.

2. *The rule-driven city.* `python tools/econ_scorecard.py --label bread-brake --write`, six seeds × 200 turns, against `main` d768dd9 run the same day (`eval_econ_main-d768dd9.md`):

| Measure | `main` | Brake on |
|---|---|---|
| Unexplained money, worst turn | 0.0 | 0.0 |
| Houses failed at turn 100, mean | 0.50 | 0.33 |
| Houses failed at turn 200, six seeds | 18 | 19 |
| Contentment from turn 50 | 0.701 | 0.695 |
| Poor / middle / high | 0.716 / 0.693 / 0.619 | 0.702 / 0.704 / 0.623 |
| Spending ÷ asked | 0.333 | 0.343 |
| Hands ÷ room | 0.467 | 0.476 |
| Houses' share of the money | 0.931 | 0.931 |
| Bread basket got | 0.46 | 0.51 |
| People at the end, mean | 25,000 | 24,390 |

   Read together: no measure moves beyond what one seed's story moves it. With the 1586 start, seed 1700 is untouched (bread never passes twice its usual price there). In the rule city bread does pass it on other seeds without any house cornering it: with the brake off it peaks at 46.9, 47.6 and 49.0 on seeds 42, 7 and 123 within 100 turns.

3. *The first version was wrong, and QA showed it.* As first built the council capped any of five food staples (grain, flour, bread, fresh fish, salted fish) at 1.1 times the usual price once it passed 1.3. Tomas measured, on 100-turn rule runs: grain capped 92 and 89 turns of 100 (seeds 1700 and 42), fresh fish 74 and 46; grain makers with 17% to 28% less cash and two to three fewer hands; a model Governor's calls up from 38 to 55; `tests/core/test_rescate.py::test_no_house_fails_because_of_the_ransom[1700]` failing. In the rule city those staples sit near or above 1.3 for most of a run from scarcity after the fire, not from one seller's price. Raising the trigger to 2.0 for all five still capped grain 58 turns of 100 on seed 1700. So the brake is on bread alone, as ruled, and at twice the usual price.

4. *The cap level.* The same scorecard with the cap at 2.0 instead of 1.3 (`eval_econ_bread-brake-2.0.md`): 18 houses failed, contentment 0.700, spending ÷ asked 0.349, hands ÷ room 0.491, bread basket 0.46. In the baker trial bread averages 28.8 and the baker ends with 15,120. The rule city does not tell the two apart; the baker trial does, so 1.3 is kept.

5. *Tests.* The golden run was updated on Python 3.12. It is not the 1586 start: there seed 1700 moves (workers at turn 40, 327 to 344) and seed 42 does not. `tests/core/test_cabildo.py`: the council moves the cap past the brake and not under it, never the baker, renews it only while it binds, does not agree to lift it, is not stayed by a cast councillor's failed motion; a renewal does not wake the Governor. `tests/agents/test_agent_behaviour.py`: the refusal at a bound, the memory's line, no wake the next turn. Full suite with the slow tests: 589 passed, 1 skipped.

**Review.** `docs/archive/reviews/2026-12/2026-12-13_c16-qa_abasto-brake-and-recheck.md`: RED on the first version (2a79bd7).

| Finding | Status |
|---|---|
| 1. The slow ransom test fails (La Casa Flamenca) | **Fixed** by the narrowing: the test passes. Why that merchant's path moved under a grain cap was not traced |
| 2. A binding cap makes neutral councillors vote to lift it | **Fixed**, with a test |
| 3. A cast councillor's failing motion blocks the council's cap | **Fixed**, with a test |
| 4. A refused cut at the floor buys a model call the next turn | **Fixed**, with a test. The repair call in the same turn remains |
| 5. Each cap motion wakes a model Governor | **Fixed** for renewals, with a test. A new cap still wakes him: it is his to veto |
| 6. The cap never ends where it cannot bring the quote down | **Narrowed**: bread only. Still true for bread while demand is unmet at the cap. For Daniel, below |
| 7. The memory's floor line covers one good and did not name it | **Partly**: the line names the good. The memory still follows one good a house |
| 8. `PRICE -0.4%` at the floor passed; `DUMP` at the floor is not refused | **Fixed** for PRICE. DUMP is left: on `main` too it can raise a price, which needs its own trace |
| 9. A docstring said the market reads `price_bounds` | **Fixed** (the docstring). The market keeps its own table of the same bounds |

**Re-check** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_abasto-brake-recheck.md`): RED again, on one new finding: the council renewed whatever cap was in force, so a baker on the council who moved a cap at the ceiling had it renewed, and the real brake was never moved. Fixed: the council keeps its own cap and no other. Also fixed from it: a cast councillor's open motion no longer makes the brake wait; a motion that fell at an election no longer counts as tried; tests for the four-turn judgment and for the market's bounds against `price_bounds`; the golden-run sentence, which was reversed. Stated, not changed: a model Governor is not woken by a renewal and so can seldom veto one. Measured by QA in 100-turn rule runs from the 1586 start: bread capped 0, 45, 43 and 30 turns on seeds 1700, 42, 7 and 123; bankruptcies equal or one fewer than on `main`; no cap renewed without end. **Third pass** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_abasto-brake-third-pass.md`): RED once more: a baker on the council who filed a cap of 48.99 while the council's motion was open had both carried, and his, enacted last, stood for 38 turns of 40. Fixed at the root: a cap in force is never raised. Four of his mutants that passed the tests are now caught by new assertions. **Fourth pass** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_abasto-brake-fourth-pass.md`): AMBER; the third pass's RED is fixed (the council's 18.20 in force 38 turns of 40 against a baker refiling 48.99). From it: a test now enacts a renewal; a cap a shade under the council's (a baker's 18.19) is renewed by the council as held, not left to lapse; two sentences corrected. Left for Daniel: one cast councillor who makes no bread can hold bread at a low cap (14.00) by refiling it, while neutrals agree because bread is dear.

**Decision.** Daniel ruled the brake (A27), and on 2026-12-14, in session:
- **The level:** the cap stays at 1.3 times the usual price (trigger at twice).
- **The cap is renewed for as long as it binds.**
- Still his to say: whether a cast councillor may move a cap on bread at all while the council's stands. Today he may move a lower one, never a higher.

**Open.**
- The plaza's quote of a capped good reads above its cap while trades are at the cap (QA: grain traded at 1.10, quoted 1.19 to 1.31). A briefing shows the quote.
- Grain, flour and fish have no brake. Their ceiling is 2.2 times the usual price, so one seller can do less with them than with bread (3.5).
- The obligado del abasto (`ECONOMY_REVIEW_2026-12-09.md` §8b) is the period's fuller answer and is not built.
- Not tried live: a model baker may court the Governor for a veto. That is intended play, and it is not measured.

### 2026-12-14 — A low cap on bread only past the council's trigger (A27, branch `low-cap-gate`)

**Question.** QA's fourth pass on the bread brake (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_abasto-brake-fourth-pass.md`): one cast councillor who makes no bread can hold it at its usual price, 14.00, for 38 or 39 turns of 40 by refiling a cap, the neutral councillors agreeing while bread is quoted at 20, under the council's trigger of 28. Daniel, 2026-12-14: a cap lower than the council's own only past the trigger.

**Change.** At the TASA gate, for a good in `CABILDO_ABASTO_GOODS` (bread): a cap under 0.95 of the council's own (under 17.29) is refused unless the plaza quotes the good above `CABILDO_ABASTO_TRIGGER` times its usual price (28.00). No new constant. Off with the brake: `CABILDO_ABASTO_GOODS = ()`.

**Evidence.** The golden run is unchanged on Python 3.12: no rule house moves such a cap, so the rule-driven city and its scorecard (`eval_econ_bread-brake.md`) do not move. `tests/core/test_cabildo.py::test_a_cap_on_bread_under_the_councils_own_is_moved_only_past_the_trigger`: refused when bread is dear and under the trigger; the council's own range stays open; allowed past the trigger; cloth is not touched.

**Review.** `docs/archive/reviews/2026-12/2026-12-14_c16-qa_low-cap-gate.md`: AMBER. The gate does what the ruling says in every case tried; the council's renewals and the rule city are untouched (no refusal fired in four rule runs). His earlier probe, one cast councillor refiling 14.00, held bread under 17.29 for 26 and 11 turns of 40 on `main` (seeds 1700 and 42) and for none on the branch. His one finding, three mutants of the gate that passed the test, is **fixed**: the test now pins the floor, the trigger's edge and that today's quote is read.

**Decision.** Daniel's, as above.

**Open.** Past the trigger a cast councillor can still move a cap at the usual price, and once in force it cannot be raised for its eight turns. Not measured live.

### 2026-12-16 — The fleet brings people (E42, branch `fleet-people`)

- **Question.** Daniel chose four ideas from a world-building review (`PLAN_FLEET_WATER_ABASTO_CENSOS.md`, rulings E41-E44). Step 1: the fleet was a flat 1.8 on everyone's demand for two turns, with no one behind it and no money to pay for it.
- **Change.** While the fleet is in, `FLEET_PEOPLE` (4,000) are ashore by `FLEET_PEOPLE_SHARE` (80% poor, 15% middle, 5% high). They buy as their class (`town.consumers`, `consumer_fracs`, the needs' headcount), with a stake from abroad of `FLEET_PURSE_PER_HEAD` a turn put into the class's purse (`EXTERIOR:fleet people land`). Their share of the class's spending, by headcount, comes out of the stake; the rest sails with them (`EXTERIOR:fleet people sail`). Half sleep ashore (`FLEET_LODGED_SHARE`), so rents and the slum index rise. A landing may bring yellow fever (`FLEET_FEVER_CHANCE` × (1 + slum)). The fleet's own multiplier is now 1.0. Off: `FLEET_PEOPLE = 0`.
- **Evidence.**
  - Money: no unexplained peso on any turn (`tests/core/test_fleet_people.py`; both scorecards 0.0).
  - From the 1600 start, seeds 1700 and 42, 100 turns: money at the end 156,969 → 166,997 and 160,048 → 169,500; bankrupt 1 → 1 and 0 → 0; the first failure on seed 1700 at turn 67 → 93.
  - Scorecards (1586 start, six seeds, 200 turns): `eval_econ_main-1bf8a60.md` against `eval_econ_fleet-people.md`. Houses failed at the end 3.17 → 3.83 (19 → 23; seed 1700 0 → 5, seed 7 6 → 3); at turn 100 0.33 → 0.67. Contentment from turn 50 0.695 → 0.688. Spending ÷ asked 0.343 → 0.371. Hands ÷ room 0.476 → 0.454. **Houses' share of the money 0.931 → 0.728.**
  - Where the houses' share went (`scriptoutputs/eval_fleet_people_probes.md`, seed 1700): to the middle class's purse, which on `main` peaks near 8,600 and drains to about 1,300 by turn 100, and with the fleet climbs to 67,192 at turn 200. Two causes, shown by the probes:
    1. While the fleet is in, the middle's residents buy less (spending on turn 24: 547 on `main`, 293 with the fleet): the goods are short in the 1586 rebuilding and the visitors take a share. The income they cannot spend stays in the purse.
    2. Once the purse passes 90% of its cap (9,000) for three turns, 2% of the middle is promoted to high each turn (`STRATA_PROMOTE_*`). A smaller middle asks for less, saves more and is promoted again. The middle's share falls 0.30 → 0.16 by turn 120; on `main` it never moves.
  - With promotion off (`STRATA_PROMOTE_FULLNESS=99`) the middle still builds up, to 21,908 at turn 100, then drains to 1,597 by turn 200 as on `main`; houses end with 271,786, the most of any run. `main` with the middle's cap at 9,000 does not run away. Seed 1700's failures move with any change (0 on `main`, 4 on `main` with the cap at 9,000, 5 with the fleet with or without promotion): one seed is one story.
- **Review.** Not yet: c16-qa before the pull request.
- **Decision.** Waits for Daniel: whether to fix promotion (it reads the size of a class's pool, not its money per head, so a class that cannot find goods to buy is promoted and the loop does not stop) before this lands, or to land the fleet as it is.
- **Open.** Promotion's runaway; the middle's unmet demand in the 1586 rebuilding, which the fleet makes worse.

### 2026-12-16 — Promotion reads money per head (branch `fleet-people`)

- **Question.** Daniel, on the entry above: "fix promotion per head first, then qa".
- **Change.** A class is promoted when its residents' money per head (the fleet's stake left out) is at least `STRATA_PROMOTE_FULLNESS` of its cap's money per head at the town's usual size (the cap over its share of `DEMAND_SCALE_POP`), for `STRATA_PROMOTE_STREAK` turns. The promoted take their share of the class's money with them, inside the town. Before, the pool was read whole and the money stayed behind, so a shrinking class looked ever richer.
- **Evidence.**
  - Scorecard `eval_econ_fleet-people-perhead.md` (1586 start, six seeds, 200 turns), against `main` 1bf8a60 and the fleet with the old rule: houses failed at the end 3.17 / 3.83 / **3.33** (19 / 23 / **20**; seed 1700 0 / 5 / 2); at turn 100 0.33 / 0.67 / 0.33. Spending ÷ asked 0.343 / 0.371 / **0.382**. Contentment 0.695 / 0.688 / 0.691. Hands ÷ room 0.476 / 0.454 / 0.467. Houses' share of the money 0.931 / 0.728 / **0.770**. No unexplained money.
  - It does not stop the middle's purse growing (seed 1700: 59,941 at turn 200; `eval_fleet_people_probes.md`). Per head the middle really is rich: it cannot find food to buy. Over turns 41-100 it got 441 of the 1,080 bread it asked for, and with the fleet in, 160 of 995 smoked fish (696 on `main`); fresh fish and grain fall too. The sailors eat the city's staples. Promotion still runs the high class up to its cap of 25%, by turn 140.
  - Tests: `tests/core/test_fleet_people.py` (promotion: a class rich per head is promoted and its money moves with it, conserving the total; a full pool over many people is not promoted; the fleet's stake does not count).
- **Review.** c16-qa next.
- **Open.** The staples' supply: the middle class's idle money is unmet demand for bread, sausages and fish. This is the abasto's ground (plan step 3) and E37's ("make more productive staple works").

### 2026-12-16 — QA on the fleet's people: AMBER, fixed (branch `fleet-people`)

- **Review.** `docs/archive/reviews/2026-12/2026-12-16_c16-qa_fleet-people.md` (Tomás, AMBER). Fixed:
  - F1: a class's contentment counted what the visitors bought. Now its residents' share only (`Town.residents_share`).
  - F2: visitors kept buying from their class's purse once their stake was spent. Now they stop buying (`Town.fleet_buying`) and stay ashore, lodging, until the fleet sails. **The builder's default; Daniel to confirm.**
  - F3: tests for the visitors in `class_shares`, in the needs' headcount, and for a fever the landing brings reaching the city.
  - F4: a fleet event from a world saved before E42 keeps 1.8; the engine now resets it.
  - F5: the probes ran on the laptop's Python 3.9; the image's figures are appended to `eval_fleet_people_probes.md`. Every figure below is from the image.
  - F6: the config comment, the plan's briefing line, ruling E45 in `DECISIONS.md`, and the middle class's contentment (below).
  - F7: the demand's wealth boost leaves the fleet's stake out, as promotion does.
- **Evidence.** Scorecard `eval_econ_fleet-people-qa1.md` against `main` 1bf8a60: houses failed at the end 3.17 → 3.67 (19 → 22; by seed 0/2/6/3/3/5 → 3/2/6/4/3/4); at turn 100 0.33 → 0.17. Spending ÷ asked 0.343 → 0.389. Contentment 0.695 → 0.686; **by class: poor 0.702 → 0.704, middle 0.704 → 0.552, high 0.623 → 0.724**. Hands ÷ room 0.476 → 0.460. Houses' share of the money 0.931 → 0.762. No unexplained money. The middle's contentment falls because it gets less of the staples (turns 41-100: smoked fish 215 of 969, bread 427 of 1,052) and the high class grows to its cap of 25%; its purse ends at 64,530 on seed 1700.
- **Open.** The staples' supply (plan step 3, E37). Daniel: F2's default.
- **QA round 2** (`docs/archive/reviews/2026-12/2026-12-16_c16-qa_fleet-people-r2.md`, AMBER): F3-F7 fixed; F1 and F2 open on one turn, the turn a class's stake runs out.
  - R1, fixed: that turn's contentment counted what the visitors bought, because the stake is cleared after the market. `fleet_spent` now records the residents' share the market saw (`market_resident_share`), and contentment reads it.
  - R2, left as built: on that turn the visitors still buy as the market sizes them, so they can spend more than their stake, and the rest is paid by the residents' money (60 turns: 946 on `default` 1700, 1,450 on `default` 7, 3,983 on `ciudad` 3, against stakes of 17,920 to 22,400). They stop buying from the next turn. Capping their buying within the turn would need the market to know the visitors apart. **Daniel to confirm F2's rule: "they stop the next turn" (as built) or "never past their stake" (a change to the market).**
  - R3: the middle class's contentment from turn 50 is 0.552 against the 0.55 threshold (0.704 on `main`); the cause is above.
- **Decision.** Daniel, 2026-12-16: F2/R2 as built, "stop next turn is fine" (E46); the middle's contentment of 0.552 accepted (E47); merge.

### 2026-12-17 — The obligado del abasto, meat first (E44, branch `abasto-obligado`)

- **Built.** `c1600/systems/abasto.py`; table `config.ABASTO_GOODS` (meat its one row). The Cabildo cries each staple's supply for 4 turns; houses that make it bid with `BID carne <price>`, through the same gates as the wall's bids. The lowest bid wins. Under contract:
  - The obligado asks no more than his price, and the town buys his meat first.
  - He owes 40% of the town's usual demand, on a running balance. A turn more than one duty behind is fined into the treasury.
  - Three short turns forfeit the contract and bar him for 8 turns.
  - Rule-driven makers bid only if they already sell the town the duty, and while the plaza is under the ceiling.
  - Not built: the Fiel Ejecutor and `INSPECT`.
- **What the probes changed** (`scriptoutputs/eval_abasto_probes.md`):
  - With his ask pinned to the contract price, the town went short: on the 1586 start, unmet meat was 0.048 on `main` and 0.09 to 0.17 under the contract. So the price is a cap.
  - Even capped, a butcher that could not supply took the contracts, and the fines took the gold he needed for livestock (seed 42). Hence the two gates on rule bids.
- **Evidence.** Six seeds, 1586 start:
  - Meat unmet: 0.193 on `main`, 0.189 on the branch.
  - Mean price: 7.59 on `main`, 7.56 on the branch.
  - Four seeds at the 1600 start: unmet 0.136 → 0.150, price 7.23 → 7.14. Drift 0.0 in every run.
  - Scorecard `eval_econ_abasto-obligado.md` against the same code switched off (`-off`): houses failed 3.83 → 3.33, contentment 0.683 → 0.684, spending ÷ asked 0.390 → 0.387. Level.
- **Reading.** For the rule city the abasto is neutral: 1600 has one maker of meat. It gives the agents a contract to play for, and it is the machinery for the next staple.
- **Open, for Daniel:** the builder's readings in `PLAN_FLEET_WATER_ABASTO_CENSOS.md` §4:
  - one `BID` verb for every auction;
  - only makers bid;
  - the duty's 40% and the bounds 0.75 to 1.05.
- **QA** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_abasto-obligado.md`, Tomás, AMBER; every claim held). Fixed:
  - F1, F2: tests for the market's hook (removing it now fails a test) and for a bankrupt holder.
  - F3, F4: the obligado is first only among equal prices. Put first even when dearer, he sold dear while a cheaper rival sold nothing, and the clearing stopped before the cheaper offers. What a cheaper rival sells the town is off his duty. **Ruled E48** (Daniel, 2026-12-17: "first among equals is fine").
  - F5: the test checks that no bid is tried over the ceiling.
  - F6: switched off, a running contract ends and the turn log has no `abasto` key, as on `main`.
  - Left: F7 (the ontology's generator does not list lazy books such as `sim.abasto`, as already for `muralla`; for Danilo). Also left: the abasto against a meat guild's floor. No meat guild can form in 1600; noted in the review.
  - The golden run is unchanged by these fixes (one maker of meat).
- **QA round 2** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_abasto-obligado-r2.md`, AMBER): F1-F3, F5 and F6 fixed, each with a test that fails when undone.
  - R1, fixed: the duty's excuse took off every sale priced under his cap, including the city's reserve and rivals that filled his gap after he ran out. An agent could have bid the ceiling, brought little and gone unfined. Now only what the town bought from offers ranked ahead of his first offer counts (recorded by `offers` with the market's key); with no offer of his, nothing does. In the rule city the old excuse had only ever counted the reserve's sales and changed no event.
  - R2, fixed: a test that the market's quality key decides the order.

### 2026-12-17 — Water: cisterns, the rains and the water-carriers (E43, branch `water-aljibes`)

- **Question.** Plan step 2 (`PLAN_FLEET_WATER_ABASTO_CENSOS.md` §3): water is a good that every class needs and will pay for almost whatever it costs. Cisterns fill in the rains and are drawn down in the dry season; water-carriers sell dearer. A tasa with no supply behind it makes a shortage. No new verb is added; the briefing gets one line.
- **Change.**
  - New modules: `c1600/systems/agua.py` and `c1600/buildings/aljibe.py`.
  - Two cistern houses, *Aljibe de Santo Domingo* and *Aljibe de los Portales*.
  - The cisterns catch the year's rain mostly in seasons 3-4, plus 10% in season 2 (`ALJIBE_FILL_BY_SEASON`: 0 / 10 / 40 / 50%). They sell through seasons 1-2, rationed by season and dearer as they empty.
  - A cistern's water leaves it only by sale or run-off; it never goes to a bodega.
  - The water-carriers are paid to the poor stratum.
  - The carriers pay no sales tax, and neither do the roster's cistern houses: they are farmers, who are exempt. A cistern founded by another house pays as that house does.
  - The town buys water before any other good. Water counts in every class's contentment.
  - Switch: `config.WATER_ON`. With it off, the golden run is unchanged against `main`'s own golden file. QA found the full turn log byte-identical to `main` in 15 rule worlds.
  - The builder's readings are in the plan, §3.
- **What the probes changed** (`scriptoutputs/eval_water_probes.md`, `tools/water_probe.py`):
  - **Wet-season shortage while the cisterns spilled.** The catch was capped at the cistern's size before the market. Now the overflow can be sold that turn at a lower price, and what is still left runs off after the market.
  - **Holy Week cut the town's water to a third.** Water now follows the headcount, not the turn's events. With the needs switch on as well (QA F4).
  - **Two cisterns did not grow with the city.** Wet-season water stayed at 1.46 against a usual price of 1.0. Owners now enlarge a cistern while water is dear and the cistern is under half full, paying masons in the city (`ALJIBE_GROWS`).
  - **The cistern houses hoarded** 3,000 to 4,900 each. A house that owns only cisterns now pays 85% of each turn's profit to its owner household (`ALJIBE_PROFIT_DRAW`).
  - **Two ceilings.** The market capped water at 2.2 times its usual price, while the cistern and the agents' bounds used 4.0. There is now one ceiling, `PRICE_CEIL_WATER` = 2.2, and a test holds all of them equal.
- **QA** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_water-aljibes.md`, Tomás, **RED**). Fixed:
  - **F1 (RED): the cisterns' water leaked into the bodegas.** `engine._bodega_thresholds` treated a cistern as a farm and moved everything above three turns of "yield" to a bodega before the market. Bodegas held 700-2,300 units of water from turn 80-180 on; there it never ran off, and the briefing did not count it. With the owner's season-1 ration reading only the small stock left in the cistern, the cisterns sold nothing while the town went short. The journal's first figures included this leak. Cisterns now get no bodega threshold, and a test holds that a cistern's water leaves it only by sale or run-off.
  - **F2:** a world saved before water crashed on its first turn (no water row in the market). The market now gets one.
  - **F3:** with water off, FOUND *aljibe* and the player's BUILD `farm:water` were accepted. Both now refuse.
  - **F4:** with the needs on, water followed the turn's events and lost its floor. Fixed.
  - **F5:** the briefing's worst case drew only 1 to 3 of the 6 news lines a briefing keeps. The test now fills them. It measures 9,209 tokens without water, so the old 9,000 was not a bound on `main` either, and 9,240 with water. Budget: 9,350.
  - **F6-F10, F13:** false statements in this entry, the test comment and the docstrings, now corrected here and in the code. The cisterns fill in season 2 too. Seed 1700's austerity count is 27, not 24. The cisterns pay no tax either. The two causes this entry gave (see Open) were not borne out. The dry season is named one way: seasons 1-2, January to June.
  - **F11:** the player's catalogue has `farm:water`. There is a test that a FOUND *aljibe* is a cistern, and the abasto's run test also runs with water on (awarded within 40 turns).
  - **F12:** the bare numbers moved to config (`ALJIBE_GROW_BELOW`, `WATER_DRY_YEAR`, `WATER_WET_YEAR`). The three unread per-class water elasticities are removed.
- **QA round 2** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_water-aljibes-r2.md`, AMBER: F1 fixed, no RED left; every committed figure reproduced). Fixed:
  - **F2, still open in round 2:** a real save from `main` crashed: its era's goods left water out, so the water step stopped before giving the market its row. Now such a world gets, on its first turn with water on, the row, water among its goods, and the two cistern houses, whose cash comes in from outside (`agua.adopt`). Tested on saves made with `main`'s code (`cartagena_1600` and `default`; money exact) and with a test that rebuilds such a world.
  - **F14:** FOUND accepted a second *aljibe* in one house; its stock was capped at one cistern's size and counted twice. Now one cistern a house.
  - **F15:** a player's cistern paid the 85% draw (18.5 gained in 40 turns, against 209.5). It now keeps the usual 25%. **The builder's default; Daniel to confirm.**
  - **F16:** with the needs on, the needs' log still cut water by the turn's events; and two constants gave water's rule twice. Both fixed.
  - **F17:** statements corrected: the briefing budget in the plan, who pays sales tax, the Construir page (it does not list water; open), "seasons 3-4" in two comments. The scorecard's header named `main`'s commit; it is re-run on the branch's commit.
- **Evidence after the fixes.** Scorecard `eval_econ_water-aljibes.md` against the same code with water off (`eval_econ_water-aljibes-off.md`, identical to `main` 9fea20f). Six seeds, 1586 start, 200 turns:

  | Measure | Water off | Water on |
  |---|---|---|
  | Houses failed at turn 100 | 0.17 | 1.17 |
  | Houses failed at the end | 3.33 | 4.33 |
  | Contentment, turn 50 on | 0.684 | 0.688 |
  | Poor / middle / high | 0.699 / 0.556 / 0.724 | 0.708 / **0.547** / 0.728 |
  | Spending ÷ asked | 0.387 | 0.375 |
  | Hands ÷ room | 0.457 | 0.446 |
  | Houses' share of the money | 0.754 | 0.789 |
  | Population at the end | 24,343 | 24,560 |
  | Unexplained money | 0.0 | 0.0 |

  - **Water itself:**
    - 1586 start, 200 turns: dry season 1.21, wet season 0.93, the carriers sell 4.3% of the town's water, 1.9% goes unmet.
    - 1600 start, 100 turns: 1.20, 0.89, 3.5% and 1.7%; no house failed.
    - The cistern houses end with 76 to 1,143.
  - **Twelve more seeds** (1-14 without 7 and 11):
    - houses failed at the end: 3.75 off, 4.75 on;
    - at turn 100: 0.50 off, 0.67 on;
    - middle class: 0.553 off, 0.566 on.
  - **The governor's austerity turns** in `test_governor_chest`'s own run: 19 off, 27 on. Ten seeds give 16-30 with water off (seed 42: 30), so `main`'s bound of < 24 held for one seed only. Now ≤ 30.
  - **Golden run, updated with this reason.** The Crown's chest at its end: seed 1700 1,452 → 1,062, seed 42 1,549 → 960.
- **Tests.**
  - `tests/core/test_agua.py`: 36 tests (with E50); 43 with E51; 45 after QA round 4.
  - Fourteen tests elsewhere were changed, each with its reason in the test. They follow the new need, roster and one-stage chain, or one seed's path: a wear event now falls on turn 1; the repair line names roof tile (*teja*); a dear bread quote falls earlier in the council's term.
  - `run_turn` is held to its 1,016 lines.
- **Open, for Daniel:**
  - **About one more house fails by turn 200** (3.33 → 4.33 on six seeds, 3.75 → 4.75 on twelve), mostly merchants. The cause is **not known**. The first reading, that water takes what households would spend on imports, did not hold: with no water bought at all (`BASE_WATER_DEMAND=0`), most of the extra failures remained (QA F10). Accept it, or ask for the cause to be traced (Bruno, Walter).
  - **The Crown's chest is lighter, cause not known.** The carriers' untaxed sales come to about 4 pesos of tax in 40 turns, against falls of 566 to 1,491 (QA F9). Taxing water would recover little.
  - **The middle class's contentment is 0.547 on the six seeds** (0.55 target; 0.556 with water off). On the twelve other seeds it is 0.566.
  - **The briefing budget of 9,350** (9,209 on `main`'s own code once the news is filled): accept it, or name what gives way.
  - **A player's cistern keeps the usual 25% draw** (round 2, F15), and **one cistern a house** (F14): the builder's defaults.
  - **QA's asks:**
    - May water be kept in a bodega? As built, no: it stays in the cistern, and what is above the cistern's size runs off.
    - Should water pay the sales tax? As built, neither the carriers nor the cisterns pay it.
    - Should cisterns be stone rather than thatch? As built they wear like a thatch roof.
  - The plan's readings (§3): the two houses and their names, the rationing by season, the carriers' share and price, the demand of 40, the growth and the owner's draw.
  - Not built: the ships' water (*aguada*), water as the abasto's second row, an inspection.
- **Decision.** Daniel, 2026-12-17 (E49): accepted as built: the one more house failing by turn 200, the lighter chest (both causes not known), the middle class's 0.547, and the briefing budget of 9,350. Open: QA's three asks and the builder's two defaults (one cistern a house; a player's cistern keeps the 25% draw).
- **Daniel's answers to QA's three asks** (2026-12-17, E50: "no bodega, untaxed, stone"):
  - **No bodega:** as built since QA F1.
  - **Untaxed:** the market now takes no sales tax on water from any seller. Before, a cistern founded by a house that is not a farmer paid it.
  - **Stone:** every cistern is stone (`ALJIBE_MATERIAL`): the roster's, the 1586 start's (its random materials leave a cistern alone), FOUND's whatever material is named, and the player's, priced in stone. Before, cisterns were thatch, like a field, and wore out like a roof.
  - Tests: `test_every_cistern_is_stone_however_it_is_built`, `test_water_is_untaxed_whoever_sells_it`. The second fails with the tax put back.
  - Two tests elsewhere follow stone. `test_obras` holds every farm but a cistern to "not stone". `test_live_run_1208`'s repair line now damages the Almacén's stone bodega itself: no bodega comes through 1586 damaged any more, because cisterns no longer take a random material draw.
- **Evidence with stone cisterns.** Scorecard `eval_econ_water-aljibes.md` (rewritten) against water off, six seeds, 1586 start, 200 turns:

  | Measure | Water off | Water on, thatch | Water on, stone |
  |---|---|---|---|
  | Houses failed at turn 100 | 0.17 | 1.17 | 0.67 |
  | Houses failed at the end | 3.33 | 4.33 | 4.50 |
  | Contentment, turn 50 on | 0.684 | 0.688 | 0.704 |
  | Poor / middle / high | 0.699 / 0.556 / 0.724 | 0.708 / 0.547 / 0.728 | 0.716 / **0.597** / 0.726 |
  | Spending ÷ asked | 0.387 | 0.375 | 0.400 |
  | Hands ÷ room | 0.457 | 0.446 | 0.468 |
  | Unexplained money | 0.0 | 0.0 | 0.0 |

  - **Twelve more seeds:** houses failed at the end 3.75 off, 4.75 with thatch cisterns, **3.42** with stone ones; middle class 0.553 off, 0.577 with stone.
  - **Over all 18 seeds, about 3.8 houses fail with water and 3.6 without.** The "one more house" accepted in E49 was mostly the thatch cisterns and the six seeds' luck. *(Not shown, QA round 3, R6: on the six seeds stone failed more houses than thatch, and stone made the 1586 start raze 48 of 80 cisterns against 12 of 80. Re-measured under E51 below: the twelve seeds' 3.42 was luck.)*
  - **The middle class's contentment is now 0.597**, over the 0.55 target.
  - **Water itself** (`eval_water_probes.md`): dry season 1.22, wet season 0.91, carriers 3.9%, unmet 2.0% (1586 start, 200 turns). At the 1600 start over 100 turns: 1.19, 0.88, 3.0% and 1.4%.
  - **Golden run** updated with this reason. The Crown's chest at its end: seed 1700 1,452 → 1,061, seed 42 1,549 → 960; still lighter, cause not known (E49).
- **QA round 3** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_water-aljibes-r3.md`, AMBER; every committed figure reproduced). E50 held only on the paths it was written at:
  - **R1:** a razed cistern was rebuilt in timber by the rule when its owner could not pay for stone (17 of 48 rebuilt, seeds 1-40), and in any material by an agent's REBUILD; the briefing offered thatch and timber.
  - **R2:** the briefing quoted FOUND *aljibe* in timber (150 + 139); the order charged stone (300 + 294).
  - **R3:** a private SELL of water between houses paid the alcabala.
  - **R4:** a save from `main` crashed on the branch with water off.
  - **R5:** no test held the player's cistern to stone.
  - **R6:** stone made the 1586 start raze 60% of the cisterns (stone's raze weight is 4), and nothing said so.
- **Daniel's ruling E51** (2026-12-17: "yes, one rule in agua.py and spare cisterns in 1586"):
  - **One rule.** `agua.py` holds the cistern's rules: `material` (a new building of water is stone, whatever is named), `rebuild_material` and `materials_for` (a cistern is rebuilt only in stone), `taxed` (no alcabala on water), `keeps_its_stock` (never to a bodega), `spared_1586`. FOUND, its offer in the briefing, the rule's founding, REBUILD and its offer, the rule's rebuilds, the player's BUILD, the Construir page's price, the market, the private sale and the bodegas ask it. The works book asks it too when it opens a work, so a cistern's work is stone by any path. The `fixed_material` marker is gone.
  - **The 1586 start spares the cisterns:** a stone tank under a house does not burn. The raid then draws every other building exactly as in the world without water (tested on three seeds). The 1586 map has 60 burned buildings again, as on `main`.
  - **R4:** a world saved before water gets the market's water row whatever the switch says; the good and the cisterns only with water on. Main's saves (`cartagena_1600`, `default`) run 8 turns with water on and with it off, money exact.
  - **Tests:** seven new in `test_agua.py` (R1 three ways, a sound stone cistern refused thatch, R2 quote against charge, R3, R5 with the price the player pays, the 1586 sparing against water off, R4). Each defect put back fails a test, with three exceptions. Two are safety nets: with the rule's own rebuild left choosing timber, REBUILD still turns it to stone, so that line only makes the rule's written order name stone; and the works book's own correction to stone. The third was the rule's founding of an *aljibe*, untested until QA round 4 (S1, below). `test_obras` (the spared list now includes the cisterns) and `test_ashes_view` (60 burned buildings, as on `main`) follow.
- **Evidence under E51.** Scorecard `eval_econ_water-aljibes.md` (rewritten) against water off, six seeds, 1586 start, 200 turns:

  | Measure | Water off | Thatch | Stone, razed in 1586 (E50) | Stone, spared (E51) |
  |---|---|---|---|---|
  | Houses failed at turn 100 | 0.17 | 1.17 | 0.67 | 0.33 |
  | Houses failed at the end | 3.33 | 4.33 | 4.50 | 4.00 |
  | Contentment, turn 50 on | 0.684 | 0.688 | 0.704 | 0.699 |
  | Poor / middle / high | 0.699 / 0.556 / 0.724 | 0.708 / 0.547 / 0.728 | 0.716 / 0.597 / 0.726 | 0.713 / **0.590** / 0.721 |
  | Spending ÷ asked | 0.387 | 0.375 | 0.400 | 0.396 |
  | Hands ÷ room | 0.457 | 0.446 | 0.468 | 0.485 |
  | Unexplained money | 0.0 | 0.0 | 0.0 | 0.0 |

  - **Twelve more seeds:** houses failed at the end 3.75 off, **4.17** on (3.42 under E50 was luck); middle class 0.553 off, 0.549 on.
  - **Over all 18 seeds, about 4.1 houses fail with water and 3.6 without: half a house more.** It is within the seeds' spread: paired by seed, +0.50 with a standard error of 0.41 (QA round 4, S3). The 1586 draws are now the same as with water off, but the rest of the run is not, because the cistern houses and the year's rain draw from the engine's own generator; so the half house is not shown to be water's effect. E49 accepted one house.
  - **The middle class** is 0.590 on the six seeds and 0.549 on the twelve (0.55 target; 0.556 and 0.553 with water off).
  - **Water itself** (`eval_water_probes.md`, rewritten): 1586 start, 200 turns: dry season 1.17, wet season 0.86, carriers 2.8%, unmet 1.4%. The 1600 start (no raid) is unchanged: 1.19, 0.88, 3.0%, 1.4%.
  - **Golden run unchanged** (it runs without the 1586 start); with water off the turn logs are still identical to `main`.
- **QA round 4** (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_water-aljibes-r4.md`, AMBER, no RED). E51 held on every path tried: rule founding on 12 seeds, contracts, the abasto, the player's orders; the 1586 sparing on 105 worlds; every figure reproduced. Fixed:
  - **S1:** the rule's founding of an *aljibe* had no test. Now `test_the_rule_founds_a_cistern_only_for_a_house_that_can_carry_it_in_stone`: a house that can carry timber and not stone founds nothing; one that can carry stone founds a stone cistern and pays the stone licence. It fails with the timber price put back.
  - **S2:** since R4 the market's water row is added with the switch off, so a world that had run with water off took the row for "adopted" and never got its cisterns when water was switched on: its town bought from the carriers at twice the price. Now the world's own flag decides (`water_founded`, set by the engine when it founds the cisterns, and by `agua.adopt` once): such a world gets its two cistern houses on its first turn with water on, and houses that later fail are not founded again. Test: `test_a_world_run_with_water_off_gets_its_cisterns_once_when_water_is_switched_on`, which fails with either half put back.
  - **S3:** the half house is within the seeds' spread, not shown to be water's (above; `eval_water_probes.md` corrected).
  - **S4:** the PR's description is refreshed.
  - **S5,** older than this branch: the player's BUILD gate says "ok" to some building types the engine refuses (no money moves). Left for its own change.
- **Open, for Daniel:** half a house more fails by turn 200 with water (above); the builder's defaults (one cistern a house; a player's cistern keeps the 25% draw); the Construir page does not list the cistern; not built: the *aguada*, water as the abasto's second row, an inspection.


### 2026-12-17 — Censos: the convent lends against a building (E41, E52, E53; pull request 101)

- **Question.** Plan step 4 (`PLAN_FLEET_WATER_ABASTO_CENSOS.md` §5): a long, cheap loan for houses short of cash but holding buildings, and a failure with a visible cause. Daniel's answers (E52): the convent is a fund, not a house; it starts with a fund founded with the world; what it seizes it sells at auction.
- **Change.**
  - New module `c1600/systems/censos.py`; verbs `CENSO <building> <pesos>` and `REDIMIR <building>`; `BID remate-<n> <pesos>` for a seized building. Tests: `tests/core/test_censos.py` (30).
  - The fund, 3,000 pesos, counted in `money_stock`. Interest 7.14% a year (1.785% a turn) on the principal, no due date: half to the clergy (middle stratum), half to church works (poor stratum).
  - Up to half the building's appraisal (its works at base prices; a farm's fields at 50 each). Not a bodega, a cistern, a ruin, a building under works, or a player's.
  - A year of interest unpaid, or a quiebra, and the convent takes the building and cries it for 2 turns from two thirds of its appraisal. The highest bid wins; the convent keeps what it is owed, the rest goes to the old owner. Unsold, it is cried again, cheaper.
  - Rule houses, through the same gates: borrow under 100 in hand if their cash grew over the last 8 turns by at least the censo's interest; redeem with what they owe and 800 more; at a remate with no bid, the richest rule house of that trade, or else of that kind of building, bids the floor.
  - The convent's turn runs in the credit step, before a broken house's debts are settled: remates close, interest is paid, buildings are seized, rule houses order. `engine.run_turn` keeps its length (its guardrail).
  - Switch `config.CENSOS_ON`. With it off, the full turn logs are byte-identical to `water-aljibes` (three worlds hashed: `cartagena_1600` 1700 at 1600 for 40 turns, 42 at 1586 for 60, `ciudad` 5 for 30).
  - The answer schema's worst case went from 1,449 to 1,451 tokens (the two verbs); its budget is raised from 1,450 to 1,500.
- **What the probes changed** (`scriptoutputs/eval_censo_probes.md`, `tools/censo_probe.py`):
  - **The first cut emptied houses.** A rule house borrowed when under 100 in hand, and the convent left it 20 before taking interest. The borrowers were the houses least able to pay: they hovered under 20, paid nothing and lost the building a year later. Failed or left with no building: 9.33 a seed, against 4.00 with censos off. No seizure was for a quiebra.
  - **Two changes:** a rule house borrows only while its cash is growing (7.50), and the convent is paid before the house keeps a float (6.17). Two years before seizure instead of one gives about the same (6.00 alone, 6.17 with both); a year is kept. As committed, with the convent's turn in the credit step: 6.00.
  - **Unsold buildings stood idle.** With bids only from houses of the same trade, the construction mills found no buyer and tied up the fund (empty by turn 200 on seed 123). Houses that run that kind of building now bid too: every seized building sells, none is unsold at the end.
- **Evidence.** Scorecard `eval_econ_censos.md` against censos off (`eval_econ_censos-off.md`, which matches `water-aljibes`' scorecard to the digit), both at commit `715d78a`, six seeds, 1586 start, 200 turns:

  | Measure | Censos off | Censos on |
  |---|---|---|
  | Houses failed at turn 100 | 0.33 | 0.33 |
  | Houses failed at the end (bankrupt) | 4.00 | 1.67 |
  | **Failed or left with no building** (probe) | 4.00 | **6.00** |
  | Contentment, turn 50 on | 0.699 | 0.707 |
  | Poor / middle / high | 0.713 / 0.590 / 0.721 | 0.721 / 0.597 / 0.727 |
  | Spending ÷ asked | 0.396 | 0.396 |
  | Hands ÷ room | 0.485 | 0.485 |
  | Houses' share of the money | 0.807 | 0.799 |
  | Unexplained money | 0.0 | 0.0 |

  - Paired by seed, failed or left with none: +2.00 houses with censos, standard error 0.68. Outside the spread.
  - The houses' share falls (0.807 to 0.799) because the convent's fund is now in the money stock, the denominator, not because less money circulates (Bruno, `docs/archive/reviews/2026-12/2026-12-17_c16-bridge_censos-money-share.md`): the fund accounts for 0.005 of the 0.008, and the rest is inside the seeds' spread. Daniel ruled that it counts (E53): the share with censos is 0.799, as reported.
  - Seen on the stream (Walter, `docs/archive/reviews/2026-12/2026-12-17_c16-tracer_censos-seized-building.md`): nothing breaks, but a house left with no building read as working, and most CENSO events missed the ticker's eight lines; both fixed (pull request 102). His two low findings were fixed on 2026-12-18 (branch `censos-report`), and neither moves the economy (golden run unchanged):
    - **Smoke follows the building.** A building sold at a remate used to smoke at the buyer's door. Now it smokes where it stood: the stream view gives each building the home of the house that held it when the view first saw it (`spectate._building_sites`). A view opened after a sale therefore places that building at the buyer's home.
    - **The convent in the run's record.** run.txt's final report and report.html's city tab now show the convent's fund, what it has lent, the run's totals, the open censos and the remates not sold (`censos.report`). A building in an open remate belongs to no house, so this is the only place either report shows it.
  - **Daniel, 2026-12-17 (E53):** the two more houses a seed out of business are acceptable; the token budgets, the fund in the city's money and the first guesses stand.
  - Per seed: 9.7 censos taken, 0.7 redeemed, 4.5 buildings seized (all for interest unpaid), 4.5 sold, about 1,850 pesos of interest paid over 200 turns.
  - The 1600 start, 100 turns: 1.3 censos a seed, nothing seized.
  - Golden run: the fund adds 3,000 to the money stock and the log a `censos` key; no house takes a censo in its 40 turns, so nothing else moves.
- **Reading.** Censos make failure visible and fast: a house that cannot pay loses its building within a year, and the building passes at auction to a solvent house and keeps working (hands at work level, contentment level or up). The cost is about two more houses a seed out of business by turn 200, mostly the construction trade, which mostly fails without censos too, only later and keeping its idle buildings.
- **Open, for Daniel:** whether two more houses a seed out of business is the failure the plan wanted, or too many (the levers: a year or two before seizure; the rule houses' test; a reserve); the builder's readings in the plan, §5 (the fund's 3,000, the appraisal, the floor, what is not pledged); not built: the player's censos, capellanías feeding the fund, partial redemption.

### 2026-12-18 — The Fiel Ejecutor: the tasa becomes law, an officer inspects, a bribe on the spot (E54-E57; pull request 105)

- **Question.** Plan step 3's last piece (`PLAN_FLEET_WATER_ABASTO_CENSOS.md` §4; handoff of 2026-12-17, item 4): an office that inspects the sellers of a capped good, Honra for a catch, Sombra for a bribe. Until now the market cut every ask to the tasa or the contract price, so there was nothing to inspect. Daniel's answers (E54-E57): the breach is a sale over the cap; the office rotates among the regidores; the fine is twice the excess; the bribe is offered on the spot.
- **Change** (commit `2ba6ab8`; switch `config.FIEL_ON`):
  - New module `c1600/systems/fiel.py`; verbs `OVERCHARGE <good>`, `INSPECT <house>` (the next turn's officer only) and `BRIBE <pesos>` (a letter to the officer). Tests: `tests/core/test_fiel.py` (24).
  - A house that orders `OVERCHARGE` keeps its ask over the cap for 3 turns and sells after every cheaper offer. Without the order every ask is still clamped, as before.
  - After the market the officer inspects one seller of a capped good. A breach caught is fined twice what was taken over the cap that turn, collected 2 turns later into the Governor's treasury, up to what the house holds. A bribe taken tears up the acta. No money is made or lost: it moves between houses or to the treasury.
  - Rule houses with a greedy or cunning head (and no pious or loyal trait) overcharge after the town went 10% short of the good the turn before. Caught, they offer half the fine. A rule officer with a greedy head takes 40% of the fine or more.
  - The briefing's worst case is 9,697 tokens, and its budget is raised from 9,600 to 9,800. The answer schema's is 1,493 (1,457 before), and its budget is raised from 1,500 to 1,550. Both are recorded in `cerebro_cartagena.py`.
  - Golden run updated: the new `fiel` key, its events and letters, and what they move.
- **Evidence.** Scorecard `eval_econ_fiel.md` against the office off (`eval_econ_fiel-off.md`), both at `cdffc73` (with QA's fixes, below), six seeds, 1586 start, 200 turns. With the office off the card matches censos' on `main` (`eval_econ_censos.md`) to the digit.

  | Measure | Office off | Office on |
  |---|---|---|
  | Houses failed at turn 100 | 0.33 | 0.50 |
  | Houses failed at the end (bankrupt) | 1.67 | 1.67 |
  | Contentment, turn 50 on | 0.707 | 0.702 |
  | Poor / middle / high | 0.721 / 0.597 / 0.727 | 0.714 / 0.604 / 0.720 |
  | Spending ÷ asked | 0.396 | 0.400 |
  | Hands ÷ room | 0.485 | 0.487 |
  | Houses' share of the money | 0.799 | 0.809 |
  | Bread / fresh fish basket | 0.41 / 0.79 | 0.45 / 0.78 |
  | Unexplained money | 0.0 | 0.0 |

  - **What the office did** (a probe over the same six runs at `cdffc73`, counting `turn_log["fiel"]` and the trades), summed over the six seeds:
    - 121 breaches caught; 104 fines collected, 2,048 pesos in all, every one paid in full.
    - 110 bribes offered: 16 taken (144 pesos), 94 refused.
    - 2,525 pesos taken over the cap. An OVERCHARGE stood on 307 turns, and sales over the cap were made on 180 of them, mostly fresh fish, grain and bread. A seller not caught keeps the excess: on seed 123, 780 over the cap and 175 in fines set.
    - The town's reserve sold over the tasa on no turn (QA's F2, fixed below).
    - Seed 42 never overcharged: no rule house met the test. The office inspected 183 times and found nothing.
  - **The houses' share** rises from 0.799 to 0.809, most of it on seed 11: 0.778 off, 0.838 on (0.939 before the fixes below). QA traced it (`docs/archive/reviews/2026-12/2026-12-18_c16-qa_fiel-ejecutor.md`, question 9).
    - It is not noise and not Honra. Setting every Fiel Honra and Sombra point to 0 leaves it (0.945). With no fines and no bribes it goes back to 0.801.
    - The council's composition differs from turn 13, and more bread, smoked fish, sausages and meat reach the middle class, which spends its savings (51k with the office off, 1.5k with it on at turn 200).
    - Seed 42 is in that state with the office off too (1.8k, share 0.938). The fines tip seed 11 into a state the city reaches anyway, so the cause lies in the economy, not the office. Handed to Bruno.
- **Review.** QA, `docs/archive/reviews/2026-12/2026-12-18_c16-qa_fiel-ejecutor.md`: AMBER, no RED; every claim held, and unexplained money was 0 on every turn of 11 runs. Fixed on the branch (commit `cdffc73`):
  - **F1:** accepting a bribe from a house gone broke raised an error; now it is refused.
  - **F2:** the town's reserve sold at the price so far, which an overcharge lifted over the tasa (on seeds 1700 and 11, from 15 and 11 sales over the tasa to 98 and 112, paid by households to `CAMPO`). Now it is held to the tasa while the office is on (`FIEL_RESERVE_AT_TASA`; the builder's reading, for Daniel). This change moves the golden run a little.
  - **F3:** the briefing's bound now holds the office every turn: 9,697, not 9,644. The schema's worst case is 1,493, and its budget is raised to 1,550.
  - **F4:** tests for preview of the three verbs and of the answer, the accept-time gate and the legality gate.
  - **F5:** a rule house's bribe is now sized on the newest acta, the one BRIBE goes to.
  - **F6:** a comment on the officer's own dice.
  - **F7:** `FIEL_PENNY` moved into config.
  - **F8:** this entry's turns, counted as above.
  - **F9** (the ontology's `turn_log_keys` lacks `fiel`, as it lacks `abasto`) is the generator's known gap. Fixed afterwards on branch `loose-ends`: the generator reads the whole package, and a test checks a run's keys and books against it.
- **Reading.** The office works as Daniel ruled, and costs the economy little on six seeds: failures at the end are level, and contentment is 0.005 lower. Most caught houses offer a bribe, and most officers refuse it, since only a greedy head takes one. So the fines go to the treasury and the Honra to the officers, and Sombra is rare.
- **Accepted by Daniel** (2026-12-18, E58, "ok on items"); these were open:
  - the builder's readings: an overcharge lasts 3 turns; 2 turns of grace before a fine is collected; a rule house overcharges after a 10% shortfall, offers half the fine, and is taken at 40%;
  - the reserve held to the tasa (F2);
  - the officer's draw from its own dice, seeded by the world's seed and the turn, not from `sim.rng` (F6);
  - the token budgets' raises (briefing 9,600 to 9,800; schema 1,500 to 1,550).

  Not built: a model-played officer's only choice is his `INSPECT`, so he can look the other way only by not naming the house.

### 2026-12-18 — Water in the abasto, with a price for the rains and one for the dry season (E60; pull request 107)

- **Question.** Water as the abasto's second staple (plan §3, "not built"; the handoff of 2026-12-17). The abasto's code serves any staple, so the first try was a row like meat's, with one price for the year.
- **One price, probed and dropped** (three seeds × 60 turns, the 1600 start, the row in memory):
  - The two cistern houses bid the year's plaza price less the undercut, about 0.75. The holder was held to it in the dry season, when free water sold at 1.0 to 1.2, and sold his cistern dry by the dry season's second turn.
  - Water never reached 1.15 of its usual price, at which an owner enlarges a cistern (`LAND_INVEST_THRESHOLD`). After 60 turns the cisterns had 5 units of size each, against 6 to 7 with no contract.
  - In the first dry year (seed 42, turn 40) the town went short by 25 units in one turn, against 11 with no contract, and the carriers set the price at 2.0.
  - Daniel chose two seasonal prices (E60), the recommended option.
- **Change** (commit `8d24119`; switch `config.ABASTO_WATER_ON`, a row's `switch`):
  - Water's row in `ABASTO_GOODS`: floor 0.60, ceiling 1.05, duty 0.40, fine 1.0, `dry` 2.0. The obligado asks no more than his bid in the rains and twice it in the dry season (`WATER_DRY_SEASONS`).
  - The season's price (`abasto.price_now`) is read by the market's cap, the Fiel Ejecutor's cap and a short turn's fine. The market now passes the turn to the abasto.
  - A rule house bids so that the year's mean of the two prices is the plaza's recent price less the undercut (`abasto.year_mult`). A contract with two prices has `dry_price` in the log, and the award and the briefing name it.
  - Meat keeps one price, and its contracts and log are as before. Tests: `tests/core/test_abasto.py`, nine new on water; each fails when its piece is broken (the briefing's next-turn cap got its test after QA, below). The golden run is updated.
- **Probe of two prices** (five seeds × 60 turns): the town's shortfall and the cisterns' sizes are level with no contract, within what the weather moves. The dry multiple was tried at 1.4, 1.6 and 2.0; 2.0 with the floor at 0.60 keeps the dry cap (1.20) over the price at which cisterns are enlarged.
- **Evidence.** Scorecard `eval_econ_abasto-water.md` against water's row off (`eval_econ_abasto-water-off.md`), both on this branch, six seeds, 1586 start, 200 turns. With the row off the card matches `main`'s (`eval_econ_fiel.md`) figure for figure. Both cards are stamped `8d24119`, before the switch existed; QA reproduced both exactly at `343bf03`, and the fixes below change only briefing text and the ontology.

  | Measure | Row off | Row on |
  |---|---|---|
  | Houses failed at turn 100 | 0.50 | 0.50 |
  | Houses failed at the end (bankrupt) | 1.67 | 2.00 |
  | Contentment, turn 50 on | 0.702 | 0.697 |
  | Poor / middle / high | 0.714 / 0.604 / 0.720 | 0.711 / 0.577 / 0.733 |
  | Spending ÷ asked | 0.400 | 0.394 |
  | Hands ÷ room (turn 200) | 0.487 | 0.457 |
  | Houses' share of the money | 0.809 | 0.769 |
  | Population at the end | 25,000 | 24,358 |
  | Unexplained money | 0.0 | 0.0 |

  - **Hands ÷ room is one reading at turn 200**, and farms hire by the season. Averaged over turns 50 to 200 it is level: 0.471 off, 0.471 on. So is contentment: 0.702 off, 0.698 on (the same six runs, a probe).
  - **Seed 123 grows more slowly** with the row on: 21,147 people at turn 200 against 25,000, and a mean of 15,996 against 17,372 over turns 50 to 200. Its water shortfall is no worse (137 units against 233 over the run). Not traced.
  - **What the contract did** (a census of the same six runs, summed):

    | | Row off | Row on |
    |---|---|---|
    | Water's price, rains / dry season | 0.87 / 1.18 | 0.71 / 1.13 |
    | Water the town went short of | 1,710 | 1,810 |
    | Cisterns' size at turn 200, all | 182 | 164 |
    | Contracts awarded; mean rains price | — | 295; 0.63 |
    | Short turns; fines | — | 6; 90 pesos |
    | Water sales over the cap caught by the Fiel | — | 9 |

  - Water is cheaper, most of all in the rains. The town goes 6% shorter over the runs, more on some seeds and less on others. The holder's cistern grows; the other house's stalls, since the holder sells the town first in the rains (seed 7: 7 and 20 units, against 13 and 17 with no contract). So the cisterns are 10% smaller in all.
- **Reading.** Two prices undo what one price did: the holder keeps water for the dry season, and the dry price lets cisterns grow. The contract makes water cheaper, chiefly in the rains, at the cost of the rival's growth.
- **Review.** QA, `docs/archive/reviews/2026-12/2026-12-18_c16-qa_loose-ends.md`: AMBER; the gate, the golden run and the money held, and with water's row off every turn log matched `main`'s. Fixed on the branch:
  - **F1:** the briefing's worst case never carried the abasto's lines. A house that founds a cistern and the meat mill, holding both contracts while they are cried again, carries two contract lines and two bid lines: 9,979 tokens against 9,800 (meat alone was already 9,828 on `main`). The bound now includes them; the four lines were trimmed (9,905), and the budget is raised from 9,800 to 10,000.
  - **F2:** the E59 test did not check the market's order (the guild's floor, then the contract's cap); a test now does.
  - **F3:** the OVERCHARGE reply named this turn's cap; the order is for the next turn, whose season may be the other one. The briefing shows caps under 10 to two figures (water's 0.60 and 1.20 both read "1").
  - **F4, F5:** the ontology counts writes through `turn_log.setdefault` (every module that writes `events`) and books set by other engine methods (`player`).
  - **F6:** this entry's count of tests and the cards' stamp (above). **F7:** a misspelt row switch now fails instead of turning its row off.
- **Accepted by Daniel** (2026-12-18, E62, "ok on items"); these were open: the briefing's budget raise (9,800 to 10,000), with a note that the budget keeps creeping up and needs review; the first guesses (dry 2.0, floor 0.60, ceiling 1.05, duty 0.40); the rival's cistern stalls; seed 123's slower growth, left untraced. The ships' water (*aguada*) is the next entry.

### 2026-12-18 — The ships' water (*aguada*) (E61; pull request 110)

- **Question.** The plan's last piece of water (§3, "each ship takes water before it sails"; not built). Daniel's answers (E61, each the recommended option): the fleet takes water for its run to Havana, about 60 units; the town is served first; the fleet buys at the sellers' asks, cheapest first, cisterns and carriers alike, with money from abroad; its water is no part of the obligado's duty.
- **Change** (switch `config.AGUADA_ON`; `AGUADA_WEEKS` = 3):
  - On the fleet's last turn in port (its calendar event ends with that turn), after the town's market and before the cisterns' run-off, `agua.aguada` takes up to 60 units: three weeks of water for the fleet's 4,000 people (`AGUADA_WEEKS` × `BASE_WATER_DEMAND` × `FLEET_PEOPLE` ÷ `DEMAND_SCALE_POP`). The run-off comes after, so the rains' glut can go to the ships.
  - It buys from what the market left: the market now keeps its unsold offers (`market.unsold`, imports excepted) until the next clearing. Each offer is taken at its ask, inside the market's bounds. The tasa and the abasto's caps were applied to the asks before the town bought. A house is paid into its gold; the carriers are paid into the poor stratum. Every peso comes from abroad (`EXTERIOR`, "water taken by the fleet (aguada)").
  - The trades carry the buyer `FLOTA`, and the turn's events an `AGUADA` line, for example "La flota hace aguada antes de zarpar: toma 60 de agua de 60 que quería, por 44 pesos". When there was no water the line reads "La flota zarpa sin aguada". The water book's record carries `aguada` (wanted, took, paid, from whom).
  - Not the town's water: the abasto's duty counts only what the town bought (`abasto.settle`, buyer `TOWN`). Nor is it in the carriers' "sold" figure that the record and the briefing show (QA F2, below).
  - A guild sees its members' sales to the fleet (`market.fleet_trades`, read by `gremios.settle` with the market's trades): a sale under the floor is a breach, as in the plaza (QA F1, below; the builder's reading).
  - No briefing line, no new verb: a house sells to the fleet by leaving water on offer.
  - Tests: `tests/core/test_aguada.py`, fifteen. Each of these defects, put back, fails a test:
    - dearest first;
    - no money from abroad;
    - carriers unpaid;
    - on the first turn in port;
    - never called;
    - the stock not taken;
    - QA's (F3): the run-off before the fleet; no stock limit; no clamp; the carriers' sale booked; no revenue; no sold_last_turn; imports taken; `unsold` carried over;
    - the guild blind to the fleet;
    - the INSPECT hint counting the fleet.

    The golden run is updated.
- **Evidence.** Scorecard `eval_econ_aguada.md` against the switch off (`eval_econ_aguada-off.md`), both on this branch, six seeds, 1586 start, 200 turns. With the switch off the card matches `main`'s (`eval_econ_abasto-water.md`) figure for figure, and QA found every turn log the same as `main`'s byte for byte. The scorecard did not move with QA's fixes. Water's own figures: `tools/water_probe.py --pin-rain` (now with the fleet's table and the dry season's unmet share), `scriptoutputs/eval_water_aguada_probes.md`, 18 seeds with the same rains on and off (205 dry years of 900 each).

  | Measure (scorecard, six seeds) | Aguada off | Aguada on |
  |---|---|---|
  | Houses failed at turn 100 | 0.50 | 0.50 |
  | Houses failed at the end (bankrupt) | 2.00 | 1.17 |
  | Contentment, turn 50 on | 0.697 | 0.696 |
  | Spending ÷ asked | 0.394 | 0.380 |
  | Hands ÷ room (turn 200) | 0.457 | 0.454 |
  | Houses' share of the money | 0.769 | 0.786 |
  | Population at the end | 24,358 | 25,000 |
  | Unexplained money | 0.0 | 0.0 |

  | Water probe, 18 seeds, same rains | Aguada off | Aguada on |
  |---|---|---|
  | Town's unmet share of water, all year / dry season | 0.017 / 0.0191 | 0.017 / 0.0192 |
  | Water's price, dry / wet season | 1.13 / 0.70 | 1.14 / 0.70 |
  | Houses failed at the end | 1.50 | 2.22 |
  | Santo Domingo's / los Portales' cash at the end | 918 / 96 | 1,037 / 77 |
  | Sailings a run | | 27 to 37 |
  | The fleet took ÷ wanted | | 0.89 |
  | Carriers' share of what it took | | 0.14 |
  | Its mean price; pesos a sailing | | 0.83; 44 |

  - **The town's water is level.** With the same rains the town's unmet share, all year and in the dry season, and the price are as without the fleet's water. QA's first same-rains runs, before the fixes, read 0.0192 against 0.0184 in the dry season (higher in 14 of 18 seeds), and found why: the fleet takes in season 4 water above the owners' keep line that would otherwise have gone into the dry season. After the fixes, and with the probe's pinned rain, the dry season reads 0.0192 against 0.0191.
  - **More houses fail, not traced.** 2.22 against 1.50 at the end with the same rains: more in 9 seeds, fewer in 5, the same in 4 (QA's runs: 2.06 against 1.56). The six seeds of the scorecard go the other way (1.17 against 2.00), with different rains. The other draws part from the first sailing, so a house's failure can move on any seed; no trace yet says whether the fleet's water causes it.
  - **The cisterns' owners gain.** The fleet comes about two years in three (`CALENDAR_FLEET_ODDS` 0.65; 27 to 37 sailings in 50 years) and pays about 44 pesos a sailing, mostly to the cistern houses. Santo Domingo ends with 1,037 against 918; los Portales, the smaller, with 77 against 96.
  - **The fleet sails short in some years.** It takes 89% of what it wants. When the cisterns are empty at the sailing it takes only the carriers' water at 2.0, or none: seed 1700 at the 1586 start, turn 52, none; at the 1600 start, turns 12 and 40, 23 and 35 units.
- **Reading.** The fleet's water is about 9% of the water sold over a run (seed 1700, 200 turns: 1,680 of 17,805 units; the town buys about 80 a turn). It comes after the town has bought, mostly from the rains' glut, and the town's water is as before. It gives the cistern owners a buyer from outside the city.
- **Review.** QA, `docs/archive/reviews/2026-12/2026-12-18_c16-qa_aguada.md`: AMBER. The money held in every run (four scenarios, both starts, a player's cistern, a guild, a tasa). With the switch off every turn log matched `main`'s. Saves from `main` and from before water load and go on. Fixed on the branch:
  - **F1:** a guild member's sale to the fleet under the floor was never fined, since `gremios.settle` read only the market's trades. The fleet's trades from houses now go to it too. This is the builder's reading, open below.
  - **F2:** the fleet's water from the carriers was booked as the carriers' sales, so the record and every house's briefing counted it ("carriers sold 24 at 2.00" on a turn the town bought none). It is no longer booked there.
  - **F3:** the tests above, for each defect QA put back that no test caught.
  - **F4, F5, F6:** this entry's short sailings (the 1600 start's, not the 1586 start's), its count of tests, and "once a year" (two years in three).
  - **F7:** the comparison drew different rains; the probe now pins them (`--pin-rain`), and the figures above are with the same rains.
  - **F8:** the officer's INSPECT hint counted sales to the fleet, which he does not inspect; it leaves them out.
  - **F9:** the golden file's history had E61's reason twice.
- **Accepted by Daniel** (2026-12-18, E63, "ok on items"); these were open:
  - Does a guild's floor bind a member's sales to the fleet? Built as yes: a guild binds its members' sales, wherever they sell.
  - A house under an OVERCHARGE order keeps its ask above the tasa. If its water is left unsold, the fleet can buy it at that ask, and the Fiel Ejecutor does not see the sale (he inspects the town's market). The fleet buys the cheapest water first, so this is rare.
  - About 0.7 more houses fail by turn 200 with the same rains (above), not traced.
  - The first guess of three weeks (about 60 units).
  - The briefing does not tell the houses when the fleet will sail.

  The extra failures are taken up in the next entry's study of why houses fail.

### 2026-12-18 — Why houses fail: a study (branch `house-failures`)

- **Question.** Which houses fail, and why (`CLAUDE.md`: "why is not yet known")? The last three changes each added failures left untraced (E62, E63). The study: `STUDY_HOUSE_FAILURES_2026-12-18.md`.
- **Instrument.** `tools/failure_probe.py` (new): every change to a house's gold put down to the function that made it, each failure's money over the 20 turns before it and over its life. 18 seeds, 200 turns, the 1586 start, the same rains (`--pin-rain`); six seeds to 300 turns. Tables: `scriptoutputs/eval_failures_main.md`, `eval_failures_300.md`. Two tracers' notes: `docs/archive/reviews/2026-12/2026-12-18_c16-tracer_material-houses.md`, `docs/archive/reviews/2026-12/2026-12-18_c16-tracer_gold-mine.md`.
- **Finding.** Whole kinds of house lose money in every seed; a failure by turn 200 is the copy with the least purse or the worst luck. Of 40 failures in 18 runs: 25 merchants, 11 building-material houses, 3 gold mines, one cacao mill. Three causes:
  - the owner's draw takes 25% of every winning turn and returns nothing on a losing one, which drains houses whose income comes in lumps (merchants, the tobacco and spirits mills);
  - the building-material houses have too little steady demand for a standing crew (53 to 70% of their wages paid in turns that make nothing) and a tools bill as large as their other inputs;
  - the gold mine and the export plantations pay to hold stock with too few buyers (the mine: 74% of its outgoings on seed 1700; gold dust's one buyer is the mint).
- **Why every change adds failures.** The building-material houses end turn 200 on the bankruptcy line: 50 of 61 surviving copies have less than nothing (median −41; the line is −150). Any change moves one or two of them over it.
- **Built, off.** `config.OWNER_DRAW_CARRIES_LOSSES` (engine `_owner_draws`; the draw moved out of `run_turn`): the owner draws only on gains past earlier losing turns. Off, the run and the golden run are unchanged. On (scorecard `eval_econ_owner-draw-carry.md` against `eval_econ_aguada.md`): houses failed at the end 1.17 → 0.00; contentment 0.696 → 0.704 (poor 0.708 → 0.754, high 0.740 → 0.679); spending ÷ asked 0.380 → 0.355; hands ÷ room 0.454 → 0.498; unexplained money 0.0. By turn 300 failures are 5.0 a seed as now, 3.5 with it, all of them building-material houses. Tests: `tests/core/test_owner_draw.py`.
- **Open, for Daniel:** the five rulings of the study's §8 (the draw; the building-material houses' crew or their demand; gold dust's buyers; the plantations' stock; merchants without ships).

### 2026-12-21 — Why houses fail: the rulings built (E64-E67; branch `house-fixes`)

- **What changed.** Four of the study's five asks were ruled (`DECISIONS.md` E64-E67):
  - **E64, the owner's draw** carries losses forward (`OWNER_DRAW_CARRIES_LOSSES` on, the form built).
  - **E65, the Crown buys a mine's dust** left unsold, after bars and coin and from the same 500 a turn, at four fifths of its base price (64; the royal fifth kept). `CROWN_BUYS_LICENCE` lets a farm sell it; only Minas del Chocó holds dust under a farm licence.
  - **E66, no ship, no trade.** A merchant whose last ship pirates took has no slots, no fleet upkeep and no charter; it buys a ship back at 300 when it holds 300 more (`Merchant.lose_ships`, `replace_ship`; `engine._pirate_attacks`, moved out of `run_turn`). Cargo already at sea sails on (the Governor ransoms the hold); a fleet with no ship left pays no ransom. Before, it kept trading with none. Losing the cargo with the last ship was tried on QA's finding and lifted failures at the end to 1.17 a seed: the merchant then cannot buy a ship back.
  - **E67, idle hands go at once.** A mill or workshop glutted and starved lays off the hands it cannot use in one decision, past the hire-lock (`IDLE_HANDS_GO_AT_ONCE`). Daniel left §8.2 to the builder; the reading: thin demand is the cause, the staffing rule a smaller one.
- **Scorecard** (`eval_econ_house-fixes.md`, against `eval_econ_owner-draw-carry.md`, the draw alone, and `eval_econ_aguada.md`, main before):

  | Measure | Main before | Draw alone | All four |
  |---|---|---|---|
  | Houses failed at turn 100 / at the end | 0.50 / 1.17 | 0.00 / 0.00 | 0.17 / 0.67 |
  | Contentment, turn 50 on | 0.696 | 0.704 | 0.688 |
  | Poor / middle / high | 0.708 / 0.573 / 0.740 | 0.754 / 0.542 / 0.679 | 0.730 / 0.546 / 0.656 |
  | Spending ÷ asked | 0.380 | 0.355 | 0.352 |
  | Hands ÷ room | 0.454 | 0.498 | 0.462 |
  | Houses' share of the money | 0.786 | 0.806 | 0.857 |
  | Unexplained money | 0.0 | 0.0 | 0.0 |

- **The failures at the end** (0.67: the Calera and Madereros del Río on seed 7, El Contrabandista on seed 99, La Casa Flamenca on seed 123). The material houses are the houses on the line tipping: before QA's changes, on seeds 7 and 123 alone, with the dust purchase off there were none, and with the layoff off two merchants failed on seed 123 instead; QA, on 12 fresh seeds, found 0.42 a seed with the four rulings against 0.83 for the draw alone. The merchants are E66's cost: a house whose ships are taken and that cannot raise 600 stops trading and pays its office until it fails. With the same rains (`failure_probe.py --pin-rain`, `eval_failures_house-fixes.md`): 0.33 a seed by turn 200 (El Contrabandista, La Casa Flamenca) against 0.17 for the draw alone. By turn 300 (`eval_failures_house-fixes_300.md`): 3.8 a seed against 3.5; 21 of 23 are tile, brick, lime and timber houses.
- **The building-material houses.** The layoff works (the Tejar on seed 1700 is down to two hands by turn 33; before, 18 at turn 30) but is worth only 30 to 230 pesos a house over 200 turns. They then make and sell nothing for long stretches: in their last 20 turns before failing nothing comes in. Their demand is the open question.
- **The gold mine** now gains (median +26,800 over 200 turns, six seeds, the same rains; it failed on three of 18 seeds before). The Crown paid 36,000 for 563 units of dust on seed 1700 over 200 turns, money from outside; the houses' share of the money rises 0.806 → 0.855 with it. Its hands still follow its stock loosely (§8.3's question on `farm.decide_hiring` was not ruled).
- **QA** (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_house-fixes.md`, AMBER): money balances, saves resume; F1 (charters to a house with no ship), F2 (five mutants passed the tests), F3, F5-F7 fixed; F4 asked below.
- **Open, for Daniel:** demand for building materials (E67); the plantations' bodega stock (§8.4, being traced); the dust's price, order and budget and the ship's price (E65, E66, the builder's readings); whether a player's building with no head count set should lose its idle hands at once (QA F4; it does, as it already followed the house rules).

### 2026-12-21 — The estates and the bodegas (E68-E70; branch `estates-demand`)

- **Why.** The plantations' trace (`docs/archive/reviews/2026-12/2026-12-21_c16-tracer_plantations.md`): the estates made about 2.5 times what anyone bought, paid wages to grow the surplus and a bodega fee to keep it, rehired a full crew on any sale because their hiring saw only the stock in hand, and lost everything stored when they could not pay the fee (the goods vanished).
- **What changed.**
  - **E68, an estate grows what sells, as its own decision.** Each house knows its stock in the bodegas (`bodega.note_stored`, `Casa.stored`). Its farm's hiring counts it, and a cast agent's briefing shows it ("In store: ...; in the bodegas, at a fee: ..."). The fee is unchanged.
  - **E69, the bodega keeps what it seizes.** A defaulting tenant's goods go to the bodega's owner, who offers them at 0.9 of the market's price (`Bodega._seize`, `bodega.sell_seized`).
  - **E70, the fleet's return cargo** (`systems/retornos.py`). On its last turn in port the fleet buys tobacco leaf, cured tobacco, cacao, molasses and indigo cake, up to 1,500 a visit shared evenly first. It buys from the market's leftovers at the sellers' asks, then from the bodegas at the market's price. The money comes from abroad.
- **Scorecard** (`eval_econ_estates.md`, against `eval_econ_house-fixes.md`):

  | Measure | Before | After |
  |---|---|---|
  | Houses failed at turn 100 / at the end | 0.17 / 0.67 | 0.00 / 0.17 |
  | Contentment, turn 50 on | 0.688 | 0.693 |
  | Poor / middle / high | 0.730 / 0.546 / 0.656 | 0.730 / 0.563 / 0.686 |
  | Spending ÷ asked | 0.352 | 0.352 |
  | Hands ÷ room | 0.462 | 0.392 |
  | Houses' share of the money | 0.857 | 0.892 |
  | Unexplained money | 0.0 | 0.0 |

- **The estates** now gain over 200 turns (median of six seeds, the same rains, `eval_failures_estates.md`): Vega de Torquemada +5,150, Cacao del Orinoco +6,130, Cañaveral de Ríos +1,460; before, −2,280, −2,110 and −2,570. Failures by turn 200: one in six seeds, El Contrabandista on seed 99.
- **Hands.** The scorecard's 0.392 is one reading, at turn 200. Averaged over the run, hands at work against the room for them fall only a little, from about 0.363 to 0.340, and the estates' farms average more hands than before (35.2 against 33.5): they shed hands in a glut and hire back when the crop sells (QA, F4). Money from abroad (the fleet's cargo, the Crown's dust) lifts the houses' share of the money.
- **By turn 300** (`eval_failures_estates_300.md`): 3.7 failures a seed, 21 of 22 tile, brick, lime and timber houses. Their demand is the next piece of work: the tracer's measure is in `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_building-demand.md`.
- **QA** (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_estates-demand.md`, AMBER). Fixed:
  - F1: the bodega stock in the turn log and the briefing is counted again as the turn ends.
  - F5: the seized goods' book drains by what sold. The owner's own stock of the same good is offered apart, at the import price.
  - F2: tests for the three defects that slipped through.
  - F3: the worst-case briefing carries the bodegas' line, at 9,928 of 10,000 tokens.
- **Open, for Daniel:**
  - The price a bodega asks for seized goods (0.9 of the market's) is the builder's reading.
  - The fleet pays a seller's ask up to the price ceiling, not the market's price (F6).
  - Seized goods nobody buys stay with the bodega's owner (F7).
  - The game page doesn't show the player its bodega stock.

### 2026-12-21 — Steady demand for building materials (E72-E74; branch `building-demand`)

- **Why.** The tracer's measure (`docs/archive/reviews/2026-12/2026-12-21_c16-tracer_building-demand.md`): after about turn 170 the city wanted almost no timber, brick, tile or lime. The town stopped growing at its cap, the wall's 24 stretches were done, nothing wore out and no new business opened. By turn 300, 21 of 22 failures were the houses that make them.
- **What changed.**
  - **E72, the dwellings wear.** Each turn the housing stock wants 1% of its build materials in repairs, from the royal depot, before any new building (`Governor._housing_wear`). The depot mends the share its scarcest material allows. The rest is housing lost to ruin, the town's own houses first and then the Governor's, which his building replaces.
  - **E73, the shops** (`systems/tiendas.py`). The well-off build one shop for about 200 people, one at a time, and mend them at 1% a turn. They pay from the high stratum's purse, just after the season's income reaches it, materials and builders together within a tenth of it. A shop stands only when its builders are paid. The repairs owed come first, and no new shop is begun while any is owed (Daniel). The materials come from the market's leftovers at the sellers' asks; the builders' pay goes to the construction stratum. Money stays inside the city.
  - **E74, the wall.** 48 stretches instead of 24, each with brick and timber besides stone and lime. Every standing stretch gets a Crown repair, por administración, every 40 turns (a quarter of a stretch's bill). At most 3 repairs are open at once, the most overdue first, and only while the treasury holds the cost over its floor. A stalled repair waits 8 turns.
- **Scorecard** (`eval_econ_building.md`, against `eval_econ_estates.md`):

  | Measure | Before | After |
  |---|---|---|
  | Houses failed at turn 100 / at the end | 0.00 / 0.17 | 0.17 / 0.33 (two merchants: El Contrabandista, El Armador Criollo) |
  | Contentment, turn 50 on | 0.693 | 0.686 |
  | Spending ÷ asked | 0.352 | 0.355 |
  | Hands ÷ room | 0.392 | 0.355 |
  | Houses' share of the money | 0.892 | 0.849 |
  | Unexplained money | 0.0 | 0.0 |

- **By turn 300** (`eval_failures_building_300.md`, the same rains): 0.5 failures a seed, against 3.7. No tile, brick, lime or timber house fails; the three are El Contrabandista and La Casa Flamenca, merchants, and Almacén del Barrio, a bodega. By turn 200, 0.33 a seed, the two merchants (`eval_failures_building.md`). The scorecard's hands ÷ room is one reading, at turn 200.
- **Seed 7 over 300 turns:** 112 wall repairs opened, 98 done, 11 stalled, never more than 3 open; 119 shops standing against the town's 125, 113 built and 34 fallen; the treasury at least about 900 from turn 41 on (246 at turn 5). The depot is often short of brick, so about 10,500 places of housing were lost to ruin over the run and built again.
- **Still weak: the tile works.** Tejar de Turbaco loses money over 300 turns; tile at about 2.5 to 3 a unit does not pay its crew. That is a price, not a demand.
- **The houses' share of the money falls** because more of it now passes to the builders' households and the treasury's works.
- **QA** (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_building-demand.md`, RED). Fixed:
  - F1: the construction tests run with the wear off, and the shops are in the ontology's books.
  - F2: the wall's repairs churned: 408 abandoned on seed 7. They are now capped and retried after a wait.
  - F3: seven defects QA put back passed the tests; each now has a test.
  - F4: the builders' pay is inside the purse share.
  - F5: the wear draws evenly, and lost housing comes off the Governor's buildings past the town's own.
  - F6: the view's document and the wall's comments now say 48.
  - Round 2 (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_building-demand-r2.md`, AMBER), fixed:
    - New shops took the repairs' materials, and 84 to 95 shops fell in 300 turns; now no new shop is begun while repairs are owed.
    - Six more defects passed the tests; each now has a test.
    - The repairs' treasury check counts every repair opened in a turn.
    - Lost housing makes new records, so logs already written stay as they were.
    - Stale text corrected.

  - Found on the way: the golden run differed between Windows and Linux. A house's inventory kept about 1e-14 of chocolate on Linux and none on Windows, so the log showed a "chocolate 0" on one only. A residue under 1e-9 is no longer shown (`Casa` snapshot and short memory; the log only).

  A first fix ran the wear after new building; brick went to new houses, about 28,000 places were lost on seed 7, and the shops' reserve for builders swallowed their budget (2 shops left). Both were changed back.
- **Open, for Daniel:**
  - The rates are the builder's first guesses: 1% wear; one shop for 200 people; the shop's bill and its labour of 15; the wall's repair every 40 turns at a quarter of the bill, 3 at once.
  - Whether the shops' purchases pay the alcabala.
  - The shops' purchases escape a guild's floor (QA F7).
  - Neither the shops nor the fleet buy the player's leftovers (F8).
  - The view counts the wall's stretches from config, so an old save forced open draws half the wall (F6; the view's code).

### 2026-12-21 — Needs, step N3: contentment and growth read the needs (E40, branch `needs-n3`)

**Question.** Step N3 of `NEEDS_DESIGN.md` §5. At N2, population ended lower with the needs on because contentment still read goods against the old baskets (QA, N2). With the switch on, contentment should read the needs met, growth the basic needs, and leaving a long shortage of basic food (Daniel, 2026-12-10, §7 answers 3 and 4).

**Change.** All of it only with `config.NEEDS_DEMAND` on, and it stays **off**: the golden run does not move.
- **Each need met by value** (`needs.met`). A class's need met is what it bought of the need's goods for itself (its residents' share) and what stood in for what it could not get. Each good counts at base price times its weight in the need (`config.NEEDS`, read for the first time), over the weight of the class's usual mix (`needs.mean_weight`), so the usual mix bought in full meets the need whole. A good asked for two needs (bread) is shared between them as it was asked. The measure is against the need's amount for the class's residents (`NEEDS_AMOUNT` at their headcount, no prices, no events), at most whole.
- **A shortage bites by the share the good carried.** Missing bread (0.56 of the poor's basic food) leaves the need under half met; missing grain (0.08) leaves it over nine tenths. This is the design's "basic food shortage weighted by mix", carried by the value measure itself.
- **Contentment** of a class is its needs met, weighed by `NEEDS_CONTENT_WEIGHT`: water and basic food 3, simple clothing 1.5, the rest 1 or 0.75 (`needs.contentment`). The goods' baskets are still reckoned for the log.
- **Growth** reads the basic needs (basic food and simple clothing, Daniel's answer 3) met over the people, each class at most whole, a rolling average like contentment's: over `NEEDS_GROWTH_MET` (0.65, contentment's own bar today) and with housing, the town grows. **Leaving** reads basic food: under `NEEDS_LEAVE_MET` (0.40) two turns running, people leave as today, and a town that hungry does not grow that turn. The rolling share of basic food starts from a town fed (turn 1's market is empty); the basic needs' starts from what was met, so an empty market neither sends people away nor makes the town grow. Luxuries feed contentment only.
- **The log** (`town`): `needs_met` (each class, each need, the share met), `basic_met`, `food_met`. The scorecard adds a line for them.
- **Not in this step:** the Cabildo petitioning the Governor in a food shortage (§7, answer 4: nothing of the kind exists yet); the brain's line on growth, which still reads contentment (N5); amounts that follow the purse (N4).

**Evidence.** `cartagena_1600`, 1586 start, six seeds × 200 turns, rule-only.

1. *The scorecard.* `python tools/econ_scorecard.py --set NEEDS_DEMAND=True --label needs-n3 --write`, against the needs buying on today's `main` without N3 (`eval_econ_needs-n2-main.md`) and the switch off (`eval_econ_building.md`):

| | Switch off | N2 on `main` | N2 and N3 |
|---|---|---|---|
| Unexplained money, worst turn | 0 | 0 | 0 |
| Houses failed at the end, a seed | 0.33 | 0.83 | 0.83 |
| Contentment from turn 50 | 0.686 | 0.654 | 0.668 |
| Poor / middle / high | 0.709 / 0.568 / 0.690 | 0.695 / 0.512 / 0.627 | 0.661 / 0.846 / 0.530 |
| Households' spending ÷ what they asked | 0.355 | 0.307 | 0.291 |
| Population at the end, mean | 24,345 | 21,134 | 21,347 |
| Basic needs met over the people | | | 0.663 |
| Basic food met, poor / middle / high | | | 0.601 / 0.770 / 0.638 |

The N2-and-N3 column is after QA's fixes, on the commit `eval_econ_needs-n3.md` names.

2. *What it says.* N3 lifts contentment and population a little over N2 alone, but with the needs on the town still ends some 3,000 people under the switch off. The failures are Saladero El Ancla on five seeds in both (`tools/failure_probe.py --set NEEDS_DEMAND=True`: 0.83 a seed): the needs buy less salted fish (its basket 0.67 to 0.74 against 0.91). That is N2's buying, not N3's measure.
3. *The classes read differently.* The middle class has a full purse (about 19,000 on seed 1700 at turn 60), asks more than usual at low prices and gets it: its needs are met in full and its contentment is 0.85, against 0.57 by goods. The high class's purse is nearly empty when it comes to its luxuries (about 1,000, and the shops draw on it since E73): drink, fine drink, tobacco and fine goods go unmet, and its contentment falls to 0.53. By goods the old measure gave each good the same weight, so these were hidden.
4. *The growth bar is the city's size.* The town grows until its basic needs met fall to the bar, then holds: under scorecard conditions, a bar of 0.55 ends at the 25,000 cap (basic needs met 0.633), 0.65 at 21,347 (0.663), 0.75 at 16,135 (0.711). The first measure's 0.75 figures (15,300 to 16,200) came from runs with the rain pinned (QA F6). Basic food over the people is met 0.60 to 0.77.
5. *Early hunger after the fire.* With the needs on, basic food is short in the first 20 turns of the 1586 start: the poor's swings between 0.2 and 0.9 from turn to turn, the middle and high classes' (bread and cured meat) between 0.05 and 0.5, and flour goes from 3 to 15 pesos, bread to 28. The rolling share falls under 0.40 and the town loses people by turn 20 on four seeds of six (123 −9.6%, 42 −7.7%, 99 −4%, 11 −2%), and on the 1600 start too (QA re-check); it is back by turn 40. This is supply against N2's buying, not the measure; it is N4's to look at.
6. *QA* (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n3.md`, AMBER), fixed: people left early because the rolling share started from turn 1's empty market (F1); four broken variants passed the tests (F2); no basic food at all read as fed (F3); water counted among the basic needs though the ruling names basic food and simple clothing (F4); the usual weight missed a good of a later era, so the high class's drink was met over whole in `default` and `frontier` (F5); the 0.75 figures (F6); the order of growth and leaving (F8). Left as it is: a good that stood in counts at the weight of the good it stood for (F9).
7. *With the switch off nothing moves:* the golden run is unchanged. `tests/core/test_needs_n3.py`, 17 tests (19 cases), each of QA's broken variants caught but water back among the basic needs, which waits on Daniel: the usual mix bought in full meets each need whole, in every roster; a shortage of the good that carried most of the food bites hardest; a good counts by its weight; a good of two needs is shared as asked; what stood in counts and the fleet's share does not; basic food weighs more than tobacco in contentment and more than asked counts whole; basic needs over the people, each class at most whole; the usual is the residents', not the fleet's; a class's contentment is its needs met; the rolling shares start fed for leaving and from what was met for growth; food met is basic food alone and rolls each turn; the town grows on basic needs, not luxuries; no food at all is hunger and a hungry town does not grow; people leave after two turns short of basic food and not on discontent alone; off, nothing reads the needs; a run with them on balances its money; a save carries the needs met.

**Decision.** For Daniel: the switch stays off. The measure is now fair to the needs, and what it shows is the next work: basic food short by value, the middle class's money unspent on anything but what it already has, the high class short of money (N4, amounts that follow each purse).

**Open.**
- `NEEDS_CONTENT_WEIGHT`, `NEEDS_GROWTH_MET` and `NEEDS_LEAVE_MET` are first figures; the growth bar sets the city's size (point 4).
- For Daniel: should water count among the basic needs for growth? It weighs in contentment; growth leaves it out, as answer 3 names only basic food and simple clothing.
- For Daniel: hunger is read before growth (a town with basic food under 0.40 does not grow that turn). Is that the order he wants?
- Early hunger in the 1586 start (point 5).
- The spectator reads every "Growth stalled" as low contentment (`c1600/server/spectate.py`), stalls on basic needs or housing too; for N5.
- The Cabildo's petition in a food shortage is not built.
- The salted-fish house fails with the needs on (N2's buying).
- The brain's growth line reads contentment (N5).

### 2026-12-21 — Needs, step N4: a class with money asks for more; water is a basic need (E40, E75, branch `needs-n4`)

**Question.** Step N4 of `NEEDS_DESIGN.md` §5: need amounts that follow each class's purse, so the middle class's idle money is spent when goods exist (QA, 9 December). And Daniel's two answers on N3 (2026-12-21, E75): water counts among the basic needs for growth ("yes very much needed"), and hunger is read before growth ("yes").

**Change.** All of it only with `config.NEEDS_DEMAND` on, and it stays **off**: the golden run does not move.
- **Money asks for more** (`needs.wealth`). A class keeps a reserve (`needs.reserve`): `NEEDS_WEALTH_COVER` (4) turns of its residents' usual spending (`needs.usual_spend`: `NEEDS_AMOUNT` at their headcount, at base prices), or the money promotion to the class above reads (`Town.promotion_reserve`), whichever is more. Holding more, its residents ask more of each need that is not basic, by (money ÷ reserve) ^ `NEEDS_WEALTH_POWER` (0.5), at most `NEEDS_WEALTH_MAX` (2). Upward only, as Daniel's answer 2 reads ("a class with money asks for more"): a class short of money asks what it asks today, and its purse decides what it gets. The fleet's stake is not the class's money, and the fleet's people ask what they ask. The basic needs are never raised.
- **The fleet's people pay for what they asked.** With the needs on, a class's spending is shared between its residents and the fleet's visitors by the value each asked this turn (`Town.residents_share`, from `needs.demand`), not by headcount: residents with money ask more, and the visitors' stake no longer pays for it. Contentment reads the same share.
- **Water is a basic need** (`NEEDS_BASIC`: water, basic food, simple clothing). Read by value, as N3 added the basic needs, water could not stop growth: it asks about 24 pesos a turn of the poor against 601 for basic food, so a town with no water at all read 0.97 of its basic needs met. The basic needs are now weighed within each class by `NEEDS_CONTENT_WEIGHT`, as contentment is (water and basic food 3, simple clothing 1.5): a town with no water reads under the growth bar.
- **Hunger before growth** stays as built at N3.

**Evidence.** `cartagena_1600`, 1586 start, six seeds × 200 turns, rule-only, the needs on.

1. *The scorecard.* `python tools/econ_scorecard.py --set NEEDS_DEMAND=True --label needs-n4 --write`; the middle column with `NEEDS_WEALTH_MAX=1.0` (no N4):

| | N3 on `main` | Water, weighed | Water and N4 |
|---|---|---|---|
| Unexplained money, worst turn | 0 | 0 | 0 |
| Houses failed at the end, a seed | 0.83 | 0.50 | 0.67 |
| Contentment from turn 50 | 0.668 | 0.653 | 0.655 |
| Poor / middle / high | 0.661 / 0.846 / 0.530 | 0.640 / 0.839 / 0.523 | 0.642 / 0.848 / 0.517 |
| Households' spending ÷ what they asked | 0.291 | 0.271 | 0.277 |
| Population at the end, mean | 21,347 | 25,000 | 25,000 |
| Basic needs met over the people | 0.663 | 0.785 | 0.781 |
| Basic food met, poor / middle / high | 0.601 / 0.770 / 0.638 | 0.579 / 0.764 / 0.624 | 0.571 / 0.741 / 0.606 |

2. *The middle class spends part of its money, as far as there is something to buy.* At turn 200 (seeds 1700 and 42) the middle's residents hold 29,809 and 41,996 pesos with N4, against 53,906 and 56,893 without, and 57,159 and 46,131 with the switch off. Its reserve is 14,062 (what promotion reads at 25,000 people; four turns of spending would be about 7,300). From turn 50 it spends 1,202 and 989 a turn on the mean, against 956 and 882 without (+26% and +12%). On seed 42 it asks about 1.7 times its usual of the needs that are not basic and still cannot spend its money: what is left is not idle by choice but goods that are not for sale ("when goods exist"). The classes' shares at turn 200 are 0.60 / 0.15 / 0.25 with N4, without it and with the switch off.
3. *QA's first round* (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n4.md`, AMBER). The first cut kept only four turns of spending, so the middle spent the money promotion reads and stopped rising: the high class's share at turn 200 was 0.12 against 0.25, which also moved contentment, spending and the saladero's failures. The reserve now holds what promotion reads. The first cut also raised what the fleet's visitors ask with the residents' money; they now ask what they ask. The re-check (`2026-12-21_c16-qa_needs-n4-r2.md`, AMBER) found their stake still paid a headcount share of the residents' extra spending (some 1,600 to 1,900 over 200 turns, of about 12,300); it now pays for the share of value they asked. It also found the spending figures above quoted at turn 200 alone; they are now means from turn 50.
4. *The growth bar does not bind at 0.65 in Cartagena.* Water is met 0.98 to 0.99 there, so with water weighed as heavily as food the basic needs read 0.78, and the town grows to the cap (25,000) on every seed with the poor's basic food at about 0.58 and simple clothing as low as 0.13 (QA). The reweighting alone, without water, moves the measure only from 0.656 to 0.652; water carries the lift. In `frontier`, where water is met about 0.50, the measure falls to 0.647 and binds. With water and N4 the bar sets the size again higher up: 0.75 ends at 23,608, 0.80 at 19,921. It stays 0.65, a first figure, and is a question for Daniel.
5. *Saladero El Ancla* fails on four seeds of six with N4, on three with water alone (on five with the first cut). QA's look at seed 42 found the fresh fish dearer only on turns 50 to 100 and smoked fish selling less: a marginal house that tips on small price moves. Not traced further.
6. *Tests.* `tests/core/test_needs_n4.py`, 11 tests: the usual spending is the residents' needs at base; the reserve is four turns of spending or what promotion reads, whichever is more; a class holding what promotion reads still rises, and the reserve is no more than that; a class with money asks for more up to a ceiling, and in debt asks what it asks today; the fleet's money is not the class's; money raises the needs that are not basic and no other, and no other class's; the fleet's people ask what they ask; the residents' share is by what each asked; the fleet's stake pays only for what its people asked; a class with money spends more in a turn and the money balances; water is a basic need, and a town with no water reads under the growth bar. Each of ten broken variants fails one.

**Decision.** For Daniel: the switch stays off. N4 does what the design asked, within the reserve promotion needs and the goods for sale.

**Open.**
- For Daniel: with water weighed as heavily as food, should the growth bar stay at 0.65, rise, or should water be a gate of its own (point 4)?
- For Daniel: a class keeps the money promotion reads before it spends more (point 3), so saving is still how the middle rises to the high, as today. Is that what he wants?
- The wealth cover, power and ceiling are first figures. A class short of money does not ask for less (Daniel's answer 2 named only the upward side). The high class's usual needs at turn 200 are about 13,500 a turn at base against 905 to 969 spent a turn on the mean from turn 50: calibration, for N6.
- Saladero El Ancla (point 5).
- Water short does not make people leave; only basic food does (answer 4 names basic food).

### 2026-12-21 — Water scarcer in the dry season (E76, branch `water-dry`)

**Question.** Daniel, 2026-12-21: "water should be way scarcer on dry season". With the needs on, the poor got 0.99 of their water in every season (seed 1700, turns 20 to 200): the two cisterns catch about 525 units a year against some 320 the town drinks and 60 the fleet takes, a cistern fills to its size in one rainy season, and the carriers could bring half the town's water at twice the price whatever the season. He chose, of four levers, the carriers short in the dry season and the cisterns losing water, aimed at the poor getting about 70% of their water in the dry season of a usual year.

**Change.** This one is live (`WATER_ON` is on): the golden run moves.
- **The carriers in the dry season** (`WATER_DRY_SEASONS`, seasons 1 and 2) bring `AGUADOR_DRY_SHARE` (0.25) of the usual demand at `AGUADOR_DRY_PRICE_MULT` (3.0) times water's usual price; in the rains, as before, half at twice.
- **A cistern loses `ALJIBE_DRY_LOSS` (0.42) of what it holds each dry turn**, before the market: evaporation, leaks, its owners' own households. The record (`turn_log["agua"]["lost"]`) carries it.
- **What follows the carriers:** the price ceiling `PRICE_CEIL_WATER` from 2.2 to 3.3 (a cap under the carriers' price keeps them away, as before), and the water contract's dry-season price (`ABASTO_GOODS["water"]["dry"]`) from 2 to 3 times its rains price. With 2, the plaza's water was so dear in the first turns that no cistern house would bind itself to the Cabildo's postura: no contract in seed 1700's first 16 turns (`test_a_run_awards_water_and_keeps_every_peso`); over 200 turns 36 to 41 awards against 44 to 47 with 3 (QA). With 3 the obligado may ask more in the dry season, and the poor get a little less water (below).

**Why 0.42.** The owners enlarge their cisterns while water is dear (`ALJIBE_GROWS`), to `LAND_MAX_FIELDS`: capacity rises from 80 to 440 over a run whatever the loss, so a small loss buys nothing. With the needs on, the poor's water in the dry season's first turn (three seeds, 1700, 42 and 7; turns 20 to 200), swept with the contract's dry price still at 2:

| `ALJIBE_DRY_LOSS` | Usual year | Dry year (rain under 0.8) |
|---|---|---|
| 0.15 | 0.99 | — |
| 0.25 | 0.97–0.98 | 0.91–0.92 |
| 0.35 | 0.93 | 0.83–0.86 |
| 0.40 | 0.77–0.85 | 0.56–0.64 |
| **0.42** | **0.71–0.77** | **0.51–0.61** |
| 0.45 | 0.62–0.66 | 0.46–0.49 |

As shipped (the contract's dry price at 3), QA measured 0.67–0.74 and 0.47–0.51 on the same three seeds, and over six seeds 0.63–0.74 in a usual year and 0.41–0.51 in a dry one: about 70%, a little under. With the needs off (the game as it runs) the town's share is 0.63–0.79 in a usual year, and the worst turn 0.25 on four seeds.

The shortage falls on season 1 (January to March), Cartagena's driest months. Season 2 is not short: it has the first rains (`ALJIBE_FILL_BY_SEASON`, a tenth of the year's catch), which with cisterns of 440 is more than the town drinks.

**Evidence.** `cartagena_1600`, 1586 start, six seeds × 200 turns, rule-only.

1. *The game as it runs* (the needs off): `python tools/econ_scorecard.py --label water-dry --write`, against `main` (`eval_econ_building.md`; the golden run had not moved since).

| | `main` | Dry water |
|---|---|---|
| Unexplained money, worst turn | 0 | 0 |
| Houses failed at the end, a seed | 0.33 | 0.17 |
| Contentment from turn 50 | 0.686 | 0.682 |
| Poor / middle / high | 0.709 / 0.568 / 0.690 | 0.706 / 0.559 / 0.688 |
| Households' spending ÷ what they asked | 0.355 | 0.362 |
| Population at the end, mean | 24,345 | 23,913 |

The town gets 0.62 to 0.73 of the water it asks in season 1 over the six seeds (QA; 0.26 to 0.34 in the worst dry year on seeds 1700 and 123), at about 2.1 pesos, against 0.82 to 1.34 in the rains; every other season 0.99 or more.
*The cistern houses.* Both enlarge their cisterns to the most allowed on every seed, and one of the two runs its cash down to 0 to 92 pesos at its lowest on five seeds of six (neither went under 238 on `main`); on seed 42 the Aljibe de Santo Domingo reaches 0 and borrows at turn 128, and on `default` (seed 42) a cistern house reaches 0 at turn 108. None fails in 200 turns; the water contract's fines are 27 to 418 a run, and no contract is forfeited (QA).

2. *With the needs on* (`--set NEEDS_DEMAND=True`), against N4 on `main`: contentment 0.618 against 0.655 (the poor 0.602, the high 0.485); basic needs met over the people 0.730 against 0.781; population still at the cap, 25,000, on every seed: one hard season a year moves the rolling average, not under the 0.65 bar. Houses failed 0.33 a seed (Saladero El Ancla on two seeds).
3. *QA* (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_water-dry.md`, AMBER): the code holds (money, saves from before the change, other rosters and the 1600 start); the sweep's table was measured with the contract's old dry price, the contract claim held for 16 turns only, the cistern houses' cash was not reported, and three documents were stale. All corrected here.
4. *Tests.* `tests/core/test_agua.py`: in each season the carriers bring and ask as the season says, and a tasa under the dry price keeps them away; the price cap lets the dry season's carriers sell; a cistern loses its share each dry turn and none in the rains; the record carries what the dry season took. Each of four broken variants fails one. `tests/core/test_abasto.py`: two tests' figures moved with the contract's dry price (an ask above both seasons' caps; a plaza price whose rains price is over the floor).

**Decision.** Daniel's (E76). The golden run is updated with the reason.

**Open.**
- For Daniel: a cistern house's cash falls to 0–92 pesos at its lowest, once ending in a loan. Accept it, or a smaller loss with a ceiling on cistern size (the loss is large because the owners keep enlarging; "fewer cisterns" was a lever he left out)?
- Season 2 is not short (the first rains). If Daniel wants the end of the dry season short too, the rains' shares by season (`ALJIBE_FILL_BY_SEASON`) are the lever.
- With the needs on, the growth bar still does not bind (N4's open question).

### 2026-12-21 — Needs, step N5: the needs in the turn log and the briefing (E40, branch `needs-n5`)

**Question.** `NEEDS_DESIGN.md` §5, N5: `town.needs` in the turn log, the run report and the scorecard; the brain's briefing shows the needs in numbers. The test: a cast house can see why bread sells.

**Found.** Since N3 the turn log's `town` has held, with the switch on, what each class asked of each need (`needs`) and the share met (`needs_met`), and the scorecard reads `needs_met` and `basic_met`. Nothing said which goods met a need, and no briefing showed any of it. The design's "run report" is the brain's cost table (`run_report`), not the place for the town's needs. The run record's `turns.jsonl` keeps every turn's full log, so what the turn log carries, it carries.

**Change.** All behind `NEEDS_DEMAND` (off on `main`); nothing moves with it off.
- `needs.met(town, goods_out)` fills, when asked, each good's part of the need met, in the need's own measure, so a need's goods add up to it.
- `town.needs_goods` in the turn log: for each class and need, the three goods that met the most of it, as parts of the class's usual amount (`needs_met`'s measure before its cap at 1), largest first. With three goods or fewer they add up to the need met.
- The briefing: after a cast house's output, a good it makes gets one line, `Usual need met: bread: basic food poor 58% middle 74% high 63%; good food middle 81% high 60%`: the needs the good serves, in the order of `config.NEEDS`, at most `BRIEFING_MAX_NEEDS` (2), and only the classes that have the need. A share is of the class's usual amount, at most 100%; a class with money may ask more (N4), so 100% can sit beside "SOLD OUT". At most `BRIEFING_MAX_NEED_LINES` (2) lines a briefing, one a good. With the switch off there is no line.

**Evidence.**
- Money: nothing in the ledger changes; the golden run is unchanged (the switch off).
- The briefing's worst case (`tests/agents/test_briefing_bound.py`, now also run with the needs on, at the line cap): 8,981 tokens; 9,887 with the FOUND lines; 9,979 with those and the needs on, against the budget of 10,000. The first wording measured 10,007 and was cut, not the budget raised (Daniel, 2026-12-18: review the budget before the next raise).
- Tests: `tests/core/test_needs_n5.py` (a need's goods add up to the need met; the logged goods are the three that met the most, by the need's measure; the turn log carries them; nothing with the switch off) and `tests/agents/test_brain_needs.py` (the line's numbers and order, the classes without the need left out, the caps, one line a good, nothing off or for a good no one needs, the line after the house's output).
- QA (`docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n5.md`, AMBER): with the switch off every turn log and briefing byte-identical to `main`; on, money exact and saves load. Fixed from it: the logged goods were ranked by units and did not add up to the need met (F2); the line now says its share is of the usual amount (F3); a cap on the lines a briefing (F1); the docs said "sells" (F4), a token figure (F5) and what the scorecard reads (F6).

**Decision.** None needed: the switch stays off, and N5 only reports. QA's re-check (`…-r2.md`, AMBER) found the new test of the logged goods compared them with a call made after the turn (R2-2: now caught inside the turn, every turn of twenty) and a stale figure (R2-3); both fixed. Its R2-1 is the Open item below.

**Open.**
- QA F1, before N5: nothing caps a house's buildings, and each adds about 95 tokens to its briefing; one more than the worst case takes it to 9,982 with the needs off and 10,074 with them on, over the budget; a second to 10,087 off (QA R2-1, `docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n5-r2.md`). The briefing has 21 tokens left at its worst with the needs on. For Daniel: the budget's review (a cap on the buildings shown, trimming, or a priority among lines), not another raise.
- N6: retire `SUBSTITUTES`, `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND` and the per-good elasticities, tune, then decide the switch.

### 2026-12-21 — Needs, step N6: the needs on; the works make what they sell (E77, branch `needs-n6`)

**Question.** `NEEDS_DESIGN.md` §5, N6: tune with the scorecard, retire the old tables, the needs on. Daniel: the works make what they sell; the middle and high keep asking for luxuries nobody sells; the switch on if the scorecard holds (no more houses failed than with the needs off, contentment 0.55 or more); the old tables' retirement in a branch of its own.

**Found.**
- With the needs on (`main`, six seeds), households' spending against what they asked fell from 0.362 to 0.280. The gap is supply. Paper, molasses and cured tobacco are asked for and nobody sells them, either way. With the needs on, the wealthy ask about three times the chocolate and nearly twice the wine and fine linen (N4), and almost none of it is for sale (seed 1700, turns 50–120).
- Saladero El Ancla failed on four seeds of seven with the needs on and on none with them off (`docs/archive/reviews/2026-12/2026-12-21_c16-tracer_saladero-needs-on.md`). The old substitution chain sent households to salted fish every turn when fresh fish was dear: 58 a turn with the needs off against 23 with them on, on seed 7. The needs' spill fires only when bread, flour or grain sell out, so its sales swung from 13 to 134. Its mill kept 40 hands making 120 a turn regardless.
- The rule that should have held it, the glut guard (`STAFF_GLUT_TURNS`), waits for four turns of output unsold. What a full store holds past 120 goes to a bodega (`bodega.deposit`), so the store never held four turns and the guard never fired. With the needs on and no new rule (`cartagena_1600`, 1586 start, turns 60–140), the saladero's stock, in its store and the bodega, reached 1,044 to 2,188 on seeds 1700, 42 and 7.

**Change.**
- `STAFF_MAKE_WHAT_SELLS` (`Building.sell_cap`, in `staffing_cap`, for mills and workshops):
  - What goes out is a flow: what the house sold of the good last turn (`sold_last_turn`), and what left its store otherwise, which `buildings.base.note_out` writes on the house and the house keeps a turn as `_out_last`: the royal depot, the wall's Crown buys, its own building works, private deals, a player's supply contracts, and its own works' inputs. A house's works of one good share by what each made.
  - Its own unsold output is what it made less what went out, run over the turns, never below nothing and never more than the house holds in its store and the bodegas (`owner.stored`). Stock the house bought is not its own output.
  - A running mean of what goes out (`STAFF_SELL_EMA` 0.3).
  - While more is unsold than `STAFF_SELL_STOCK_TURNS` (1) turns of that mean, the hands' target is what makes the mean less the surplus over `STAFF_SELL_CLEAR_TURNS` (8) turns, at what each hand made last turn. The hands go at the usual pace.
  - Tried and dropped: letting the hands go at once swung the mill between 40 and 3 hands. Making a margin of 25% over the mean never ran a stock down; on seed 1700 the bodega stock still grew. Reckoning what went out from the change in the stock (QA round 1, F1, RED): what the house bought read as its works' unsold output, and Compañía de Algodón's mill was held to about 12 hands against 28–32. Reckoning it from the sales alone, with own use estimated from the recipes (round 2, F1, RED, and F2): the depot, the wall and a house's own works take most of the brick, tile, timber and lime with no sale record, and the recipe estimate ignored productivity, counting own use 2.4 to 3.9 times too high.
- `NEEDS_DEMAND` on. The old tables still give the goods no need of a class covers and the order goods are filled in. The substitution chain runs only with the switch off; its tests pin it off.

**Evidence.** `python tools/econ_scorecard.py --label n6-… [--set NEEDS_DEMAND=True] --write`, `cartagena_1600`, 1586 start, six seeds × 200 turns. Off and on are the needs; "+ rule" is `STAFF_MAKE_WHAT_SELLS`.

| | Off (`main`, `n6-off`) | Off + rule (`n6-rule-off`) | On (`main`, `n6-on`) | **On + rule, now (`n6-rule-on`)** |
|---|---|---|---|---|
| Unexplained money, worst turn | 0 | 0 | 0 | 0 |
| Houses failed at turn 100, a seed | 0.00 | 0.00 | 0.33 | 0.00 |
| Houses failed at the end, a seed | 0.17 | 0.17 | 0.33 | 0.00 |
| Contentment from turn 50 | 0.682 | 0.687 | 0.618 | 0.625 |
| Poor / middle / high | 0.706 / 0.559 / 0.688 | 0.710 / 0.564 / 0.692 | 0.602 / 0.816 / 0.485 | 0.605 / 0.771 / 0.504 |
| Basic food met, poor / middle / high | | | 0.553 / 0.742 / 0.597 | 0.590 / 0.718 / 0.609 |
| Households' spending ÷ what they asked | 0.362 | 0.362 | 0.280 | 0.311 |
| Hands at work ÷ room for them | 0.387 | 0.325 | 0.434 | 0.331 |
| Population at the end, mean | 23,913 | 22,738 | 25,000 | 24,530 |

The "+ rule" columns are commit 07df174 (the rule as QA round 2 left it). The bar of the ruling: 0.00 failed with the needs on against 0.17 with them off (either column), and contentment 0.625.
- The one house that fails with the rule and the needs off (La Compañía Sevillana) is a trader without works, which the rule does not touch.
- With the needs on and the round-1 rule, the saladero's stock (store and bodega, turns 60–140) peaked at 228 to 675 on seeds 1700, 42 and 7, against 1,044 to 2,188 without the rule; without it, it fails on seed 7. With the rule its mean from turn 30 to 200 is 20.6 and 26.8 hands on seeds 1700 and 42 (26.5 and 32.8 without), and it fails on no seed of the six (`n6-rule-on`).
- *Works whose buyers come in bursts.* The depot and the wall take 15 to 20 bricks in a turn, then nothing for a few. Between bursts Horno de Ladrillo holds 20 to 35 and the rule cuts it toward a crew: its mean from turn 30 to 200 is 7.2 and 8.8 hands on seeds 1700 and 42 (11.8 and 13.1 without the rule), and the Aserradero del Río's 5.0 and 5.6 (8.4 and 11.0). The depot buys what a house holds, so making less means less bought. A threshold of 2 or 3 turns of stock does not change it (6 to 8.4 hands).
- *The default roster, 1600 start, 150 turns* (QA F5; needs on, `n6-default-norule` against `n6-default-rule`): houses failed at the end, a seed, 5.00 → 2.83; contentment 0.693 → 0.657; hands at work against room 0.262 → 0.213; population 24,572 → 23,628 (at 9a3aac3, with the tools worn and the debtors' goods counted; 2.50 and 23,904 before). The rule cuts the failures there and costs people: fewer hands, and the city grows less.
- Hands at work against room falls with the rule, either way: the works no longer make what nobody buys. The target (0.6) was already failing.
- Tests: `tests/core/test_make_what_sells.py` (the hands held to what sells; free again when it sells out; the bodega's stock is held, not sold; two works of one good share the store; nothing with the rule off; the unsold carried from turn to turn; the house's roll-over at its turn; and one test for each path that notes what leaves a store, which a mutant silencing it fails).
- Moved by the switch: the fiel's fixture now starts with no rule house cheating and no meat contract. With the needs the plaza is short of meat by turn 6, so the butcher's head would overcharge and he held the meat contract. The debts test moves to seed 123, where two borrowers still fail. The molasses test says both demands. The golden run is updated with the reason and matches in the Linux container.

**Review.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n6.md`, RED: what went out was reckoned from the stock's change, so purchases read as unsold output (F1, fixed: flows); a test the older glut guard passed, and no test of the mean or the floor (F2, fixed); the fiel's money run had no overcharge (F3, fixed: the real rule there); journal figures (F4, fixed); the default roster not measured (F5: measured above); an override's stale stock (F6: gone with the flows). Round 2 (`…-r2.md`, RED): sales alone missed the depot, the wall, a house's own works, private deals and contracts (F1, fixed: `note_out`); own use from the recipes counted 2.4 to 3.9 times too high (F2, fixed: what the works took); the kept-inputs deduction untested (F3: gone, the tests call `sell_cap` itself); "0.33 with the needs off" named the wrong column (F4, fixed); bought stock still counted as unsold (F5, fixed: the work's own unsold output). Round 3 (`…-r3.md`, AMBER): three of the paths that note what leaves were pinned by nothing, and two tests did less than their names (fixed: a test for each path, the roll-over and the carried unsold); the tools a house's works wear out and a debtor's goods were not counted (fixed; what a bodega seizes and what decays are left out, not being demand); the journal's hand ranges named no window (fixed: means over turns 30 to 200). Round 3 also put the approach to Daniel, against two stock-based alternatives it scored.

**Decision.** Daniel's (E77). After round 3 he kept this rule over the stock-based alternatives (2026-12-21, "Keep the branch's rule").

**Open.**
- The rest of N6: done the same day (the entry below).
- The growth bar still does not bind (the city reaches 25,000 on four seeds of six). The poor get 0.59 of their basic food. Supply is the lever: grain, staples by sea.
- Luxuries nobody sells stay asked for (Daniel), so spending against what was asked stays far from its 0.6 target.
- For Daniel (QA F5): on the default roster the rule cuts the failures from 5.0 to 2.8 a seed but the city ends about 940 smaller; the brick and timber works, whose buyers (the depot, the wall) come in bursts, keep about half their hands. Keep it, add a floor (a batch or two of stock before it holds), leave the Crown's buyers' goods out of the rule, or measure more first?

### 2026-12-21 — Needs, N6, the rest: the old demand tables retired (E78, branch `needs-n6-retire`)

**Question.** With the needs the town's demand (E77), what do the old tables still do, and can they go? (`docs/core/STATE.md`, what is next, item 3; `docs/core/NEEDS_DESIGN.md` §5.)

**Found** (`docs/archive/reviews/2026-12/2026-12-21_c16-tracer_old-demand-tables.md`). With the needs on, the old demand was still built every turn and then replaced by the needs. It decided three things:
- the order the market fills the goods in (the old table's order, the staples first);
- the goods no need of a class lists: the high class's cloth (it has no simple clothing), and dyes and quina from 1780. Over 60 turns of the 1586 start the old path bought 19.8 units, all the high's cloth, against 12,847 by the needs;
- how much less the town buys at a dearer offer: the market read each good's `DEMAND_ELASTICITY_<GOOD>`.

The substitution chain (`SUBSTITUTES`, `SUBST_*`) decided nothing with the needs on: a need's goods stand in for each other (`needs.spill`).

**Change** (Daniel, 2026-12-21: the switch, "remove it"; the goods no need covers, "a small table of their own").
- Gone: `NEEDS_DEMAND`, `SUBSTITUTES` and `SUBST_*`, `STRATA_DIRECT_DEMAND`, `ERA_STANDIN_DEMAND`, the per-class `DEMAND_ELASTICITY`, each good's `DEMAND_ELASTICITY_<GOOD>` (but water's own), `STRATA_GOODS` and its boosts, the old demand table in `Town.consumer_demand`, `Town._apply_food_substitution`, the market's substitution chain, and the turn log's `moved_on_price` (always empty with the needs).
- New: `NEEDS_FILL_ORDER` (the old table's order) and `NEEDS_FILL_STANDINS` (in an era without rum or cigars, molasses then cured tobacco come next, as the old table's stand-ins did; otherwise every other good comes in name order, cured tobacco before molasses), `NEEDS_OTHER` (cloth, indigo, quina: base, elasticity, and quina's raise by the high's savings, as before) and `OFFER_ELASTICITY` (the goods' offer elasticities, value for value).
- Kept: `BASE_<GOOD>_DEMAND`, read as the goods' baskets in contentment's log (`strata_demand`), as the usual demand an abasto duty is a share of (`abasto.duty`), and by `NEEDS_OTHER`; `STRATA_BASE_DEMAND` and `CLASS_BUYER`, read by `class_shares`.

**Evidence.**
- `tools/turn_fingerprint.py`, every world, before and after (with `moved_on_price` still in the log): every turn log of the 1600 start (seeds 1700, 42, 123), the 1586 start (1700, 7), the switches-on world, the player's and the prologue is the same. The saved worlds differ, as any config change makes them (a save carries the config).
- A first cut put molasses before cured tobacco in every era. QA (round 1, RED) found the old order depended on the era: in 1650, 1780 and the blended rosters cured tobacco came first, and the default roster drifted after 25 to 99 turns, a 1650 world after 21 (seed 1700 at turn 100: 18,041 people against 18,476). Daniel: "keep the old order" (`NEEDS_FILL_STANDINS`). With it, the turn logs of `main` (aab6615) and the branch are the same in nine worlds, `moved_on_price` aside: the default roster on seeds 1700, 7 and 42 for 100 to 110 turns, `ciudad`, the 1650 and 1780 eras and the default roster without water for 60, and the 1600 and 1586 starts for 60.
- Saves: a save from `main` runs on the branch as on `main` (QA). In a 1600-era town the goods history (`demand_history`, read by nothing) no longer lists rum and cigars, which the old table asked for and the era then dropped.
- The golden run: three figures, the length of the town's log (`moved_on_price` gone); updated with the reason.
- No scorecard re-run: no figure moves.

**Tests.** `tests/core/test_needs_other.py`: the old names gone; the high's cloth from `NEEDS_OTHER` (none without it); a class whose need lists the good asks it by the need; a full purse raises the quina; the goods come in the fill order, the stand-ins by the era; the market reads `OFFER_ELASTICITY`. `tests/core/test_substitution.py` is gone with the chain; its three tests of what is still live are in `tests/core/test_market_households.py` (a spent offer does not stop the town buying, `STAPLE_LABOUR_MULT`, and what a class buys in place of a good sold out counts as demand for the price). In `test_needs`, the two tests that compared the needs with the old table now check them against the needs' own value and the old table's formula for the goods of `NEEDS_OTHER`, worked out in the test. Each new test fails with its defect put back. The figures of `NEEDS_OTHER` are pinned to what `main` asked (cloth, indigo and quina, at base and at twice it; QA round 2). The tests of the switch off are gone or read the needs (`test_needs`, `test_needs_n3`, `test_needs_n5`, `test_sim`, `test_class_purses`, the briefing's bound).

**Review.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_needs-n6-retire.md`, RED: the fixed fill order moved the default roster, `ciudad` and the later eras (fixed: the old era rule, `NEEDS_FILL_STANDINS`); the documents described the old order wrongly (fixed); `BASE_<GOOD>_DEMAND` is also read by the abasto's duty (now said); two tests compared the branch with itself (rewritten); the deleted file held the only tests of three live behaviours (restored); stale comments (fixed); saves hold the goods history and two dead attributes of `main` (noted above). Round 2 (`…-r2.md`, GREEN): the turn logs match `main`'s in all 38 worlds tried (rosters, eras, switches, purses that bind, saves, the player); the figures of `NEEDS_OTHER` were pinned by no test (R2-1, now pinned to `main`'s) and a range was misquoted (R2-2, corrected).

**Decision.** Daniel's (E78), and after QA's first round, "keep the old order".

**Open.**
- The growth bar, the poor's 0.59 of basic food, the works whose buyers come in bursts (the entry above).
- `BASE_<GOOD>_DEMAND` is read as the log's baskets, by the abasto's duty and by `NEEDS_OTHER`: making the baskets the needs' usual amounts would move every abasto duty.

### 2026-12-21 — The staple works grow: a sold-out turn counted at the kept shelf; flour and bread to 80 hands (E79, branch `staples-supply`)

**Question.** Why do the poor get 0.59 of their basic food? (`docs/core/STATE.md`, what is next, item 4: grain, staples by sea, idle profit.)

**Found** (`docs/archive/reviews/2026-12/2026-12-21_c16-tracer_poor-basic-food.md`; seeds 1700 and 42, 1586 start, 200 turns).
- The purse does not bind: about 88% of what the poor go without, in value, was sold out before they came to it. Bread is about 60% of their basic food and was sold out on 78 to 95% of turns. The 0.59 is the mean of a falling line (on seed 1700, 0.69 in turns 30-79, 0.50 in turns 180-200): the supply is flat while the town grows from 8,000 to 24,600.
- The bakery never grew. `decide_hiring` counted a turn as sold out only at 2 or fewer on the shelf, but a house posts its sales keeping `profile.target_inventory` back, 3 for most houses (`profile.py`), so the shelf never fell that low: the bakery's sold-out streak stayed 0 from turn 40 to 120 and its ceiling never rose. The same test holds every mill and workshop.
- The mill sat at `MAX_ABSOLUTE_WORKERS` (40): at most 120 flour a turn for the whole town.
- Not levers (probes): the purse, the fill order, the other classes, the subsistence rate. Grain and flour by sea: 0.57 to 0.625, with houses failing. Rule founding as built: 0.665, but 3 seeds of 6 lose a house.

**Change** (Daniel, 2026-12-21: "Fix bakery + mill"; prices left for now).
- A turn that sold counts as sold out when the shelf is down to what the house keeps back, never below `SOLD_OUT_SHELF_MIN` (2) (`Building.sold_out_line`). Every mill and workshop reads it, the player's under orders too.
- A works making a good in `MAX_WORKERS_BY_GOOD` (flour and bread, 80) may grow to that many hands; any other to `MAX_ABSOLUTE_WORKERS` (40) as before (`Building.hands_ceiling`). The player's `WORKERS` order is bounded by the same ceiling. The labour report's "AT MAX" reads it.
- To turn it off: `MAX_WORKERS_BY_GOOD = {}` takes the ceiling back to 40. The line has no switch: putting back the flat 2 brings the defect back.

**Evidence.**
- `python tools/econ_scorecard.py --label staples-capacity --write` (`scriptoutputs/eval_econ_staples-capacity.md`, at 570303a) against `eval_econ_n6-rule-on.md` (9a3aac3, the same figures as `main`: N6-retire moved no figure):

| Measure | `main` | Branch |
|---|---|---|
| Basic food met, poor / middle / high | 0.590 / 0.718 / 0.609 | 0.724 / 0.764 / 0.710 |
| Basic needs met over the people | 0.736 | 0.768 |
| Contentment from turn 50 (poor / middle / high) | 0.625 (0.605 / 0.771 / 0.504) | 0.652 (0.620 / 0.750 / 0.575) |
| Houses failed at turn 100 / at the end | 0 / 0 | 0 / 0.17 (seed 123, La Compañía Sevillana) |
| Population at the end | 24,530 | 24,624 |
| Staples' baskets, grain / flour / bread | 0.55 / 0.72 / 0.49 | 0.33 / 0.45 / 0.80 |
| Households' spending ÷ what they asked | 0.311 | 0.387 |
| Hands at work ÷ room | 0.331 | 0.296 |
| Houses' share of the money | 0.915 | 0.953 |

- The default roster (`--scenario default --start 1600 --turns 150`, `eval_econ_staples-capacity-default.md` against `eval_econ_n6-default-rule.md`): basic food met for the poor 0.570 to 0.643; failures at the end 2.83 to 2.67; contentment 0.657 to 0.659; the town ends at 21,309 against 23,628 on these six seeds.
- On 24 seeds (QA; 1700, 42, 7, 11, 99, 123, 1-6, 8-10, 12-20): the poor's basic food 0.579 to 0.709 at the 1586 start and 0.575 to 0.634 on the default roster; failures 0.25 to 0.25 and 2.54 to 2.38. The town is smaller on both: the default roster ends 886 lower (22,519 against 23,405; 580 ± 264 lower over turns 100-150, on 17 seeds of 24), the 1586 start 818 lower (351 ± 229 over turns 100-200, on 15 of 24). The six seeds overstate the default roster's gap (2,319) and hide the 1586 start's.
- What carries the loss (QA, 24 seeds, default roster): the new line, not the ceiling. The 80 hands with the old flat line are +125 ± 137 people against `main`; the line alone against the full change is −70 ± 151. A line for the staple works only is no better (−597 ± 267 on the default roster, failures 2.88; −1,413 ± 279 at the 1586 start), so the line holds for every works.
- Why the town is smaller (QA's 24 seeds; traced after the merge, `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_sanitation-after-e79.md`). The town grows only when housed (unhoused on about 100 turns of 150 on the default roster). Over 24 seeds the Governor builds the same housing on both (6,538 places on `main`, 6,525 on the branch); the gap is in the slum term driven by his sanitation spending (`SimEngine._slums_and_sickness`: +11,259 on `main`, +10,192 on the branch). On the branch his spending is above 25 on fewer turns (107 to 100.5 on the default roster, 143 to 130 at the 1586 start), and the customs fall (2,232 to 1,216 and 3,553 to 950 over the run) as bread and flour made here replace bread from the ships. A first reading of mine, on seed 1700 alone, put it on brick for new houses: it holds for that seed only.
  - The trace: the slum term adds housing for 1% of the town on any turn the Governor's sanitation is above 25 while the town is full, and is 60 to 65% of all new housing. His sanitation is above 25 only in his "investment" mode, while the treasury holds at least 1.5 turns of his last 4 turns' spending (`governor.py`, the chest ratio), and the treasury sits within 0.15 of that line on about 40% of turns. The housing he builds falls with it, sized by the same multiplier. Across 96 runs the turns above 25 go with the final population (correlation 0.85, about 119 people a turn).
  - The customs drop is bread only (about 415 loaves from the ships to 45, seed 1700, default roster) and about 1% of the Crown's income. On 24 other seeds, removing the customs from `main` costs about as many people as E79 does (−340 against −381, each about one standard error), and giving 7 pesos a turn back to the branch's chest wins them back (+435). Any few pesos a turn in the chest move the town as much: one seed swings by up to 2,700 people.
  - So the smaller town comes from a rule that ties growth to the Crown's chest at a sharp line, not from bread. Daniel, 2026-12-21: "Leave it, write it down"; the rule is revisited with the health design, where sanitation and sickness belong.
- The one failure on the 1586 start: La Compañía Sevillana, a merchant of raw cotton, cane and cacao, fails at turn 134 on seed 123. On `main` it is at 165 pesos at turn 130, selling nothing for turns at a time, and recovers.
- The golden run: contentment 0.748 to 0.768, households' money 10,728 to 9,926, the houses' 96,464 to 102,641; updated with the reason.

**Tests.** `tests/core/test_staple_capacity.py`: selling all it offers (the shelf at the kept 3) grows a bakery and a mill, and stock above the kept line does not; the line never falls below 2; the bakery and the mill grow past 40 to 80, a clothing workshop and a cloth mill stop at 40; a works under the player's orders grows by the same line and ceiling.

**Review.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_staples-capacity.md`, AMBER: the cause of the smaller town was wrong and its size taken from six seeds (F1, corrected above); "the higher ceiling helps" was not borne out (F2, removed); the player's 80-hand bound and the idle side of the line had no test (F3, F4: now tested, and each test fails with the old code put back); the labour report's edit could never run (F5, taken out); two docstrings were stale (fixed). Older than the change, left open below: F6, F7, F8.

**Decision.** Daniel's (E79): "Fix bakery + mill"; "Leave prices for now"; after QA, "Merge, note the cost": the town about 800 to 900 smaller on both starts, the cause to be traced next.

**Open.**
- Grain is now the limit: the mill takes more of it, and grain's basket got falls from 0.55 to 0.33, flour's from 0.72 to 0.45. The grain farm is at its fields (20 to 22 of `LAND_MAX_FIELDS` 22) and buys more only at 1.15 times grain's base price, which grain does not reach (tracer note, §2).
- The staples' prices carry no shortage: bread stays at about half its base while sold out (tracer note, finding 3). Daniel: left for now.
- The works whose buyers come in bursts (E77).
- Idle money: the houses' share rises to 0.953. Rule founding is still off (item 4's third part).
- The town's growth hangs on the Governor's chest at the 1.5 line (above); left as it is, for the health design (Daniel, 2026-12-21).
- Grain: probed after the merge (six seeds, 1586 start; the probe set `LAND_MAX_FIELDS` 44 and `FARMER_COMMIT_TURNS` 3 for every farm and cistern). The town fills to 25,000 on every seed, contentment 0.652 to 0.674, basic needs met 0.768 to 0.804, no house fails, but the poor's basic food does not rise (0.724 to 0.714). The mill buys about 93% of the grain sold (121 of 130 a turn, turns 151-200, seed 1700). Daniel, 2026-12-21: grain left as it is; staples by sea next.
- A works' room grows when its shelf is empty because it made nothing (QA F6): the frontier bakery's room reaches 41 to 80 with 2 to 6 hands. The room feeds the mill's bodega threshold, the agents' `HIRE` bound and the "hands ÷ room" figure.
- Older than this change: a mill or workshop never invests in capital, because `_maybe_invest` waits for a sold-out streak of 2 and `decide_hiring` sets the streak back to 0 on every expansion, so `in_demand` is never true either (QA F7); a room that starts above the ceiling is cut to it (Casa del Caribe's molasses works, 90 to 40 on turn 4; F8).

### 2026-12-21 — Staples by sea: maize from the encomiendas, wheat by Sevilla's fleet (E80, S1 and S2; branch `staples-maize`)

**Question.** Daniel, 2026-12-21: "grain and flour should only arrive by trade and not locally, ie these were brought from spain or upriver ... move these items to elites basket, while creating local grown food staples". The scope is `docs/core/STAPLES_DESIGN.md`. S1 (maize) and S2 (wheat by trade) were built together, as he asked ("Ship S1 and S2 together").

**Change.** What was built, and the numbers that are the builder's first guesses, are in `STAPLES_DESIGN.md` §8. In short:

- **Maize** is a good, grown by the Milpa de Turbaco (the Granja de Trigo before). The poor eat it for 0.81 of their basic food and no wheat; the middle and the high eat it beside their wheat. The countryside's backstop, the poor's plots and the Governor's stimulus food give maize.
- **Four Indian towns** pay a tasa in maize to three landed houses and the Crown, sell their own maize in the city (spent there, half as the poor's pay and half as the middle's), and shrink with fever and recover (`c1600/systems/encomienda.py`, `ENCOMIENDA_ON`).
- **No wheat is grown or gathered.** Sevilla's standing order of grain and flour lands with each fleet, is offered to the households first, and the rest goes to the mill and the bakery (`c1600/systems/trigo.py`, `SEA_WHEAT_ON`).

**Evidence.**

- The command: `python tools/econ_scorecard.py --label staples-by-sea --write` (six seeds, 1586 start, 200 turns), and with `--scenario default --start 1600 --turns 150` for the default roster.
- Before: `eval_econ_staples-capacity.md` and `-default.md`, which are `main` since E79. After: `eval_econ_staples-by-sea.md` and `-default.md`.

| Measure | 1586 start, `main` | 1586 start, branch | Default roster, `main` | Default roster, branch |
|---|---|---|---|---|
| Unexplained money, worst turn | 0.0 | 0.0 | 0.0 | 0.0 |
| Houses failed at turn 100 / at the end | 0.00 / 0.17 | 0.17 / 0.67 | 1.17 / 2.67 | 1.17 / 3.17 |
| Contentment from turn 50 | 0.652 | 0.655 | 0.659 | 0.687 |
| Poor / middle / high | 0.620 / 0.750 / 0.575 | 0.629 / 0.855 / 0.534 | 0.638 / 0.684 / 0.646 | 0.650 / 0.742 / 0.663 |
| Basic food met, poor / middle / high | 0.724 / 0.764 / 0.710 | 0.743 / 0.786 / 0.752 | 0.643 / 0.631 / 0.608 | 0.748 / 0.723 / 0.694 |
| Basic needs met over the people | 0.768 | 0.793 | 0.750 | 0.793 |
| Households' spending ÷ what they asked | 0.387 | 0.328 | 0.409 | 0.474 |
| Hands at work ÷ room | 0.296 | 0.304 | 0.183 | 0.136 |
| Houses' share of the money | 0.953 | 0.887 | 0.964 | 0.962 |
| Population at the end | 24,624 | 22,678 | 21,309 | 20,520 |

On 24 seeds at the 1586 start (1700, 42, 7, 11, 99, 123, 1-6, 8-10, 12-20; `main` and branch on the same seeds):

| Measure | `main` | Branch |
|---|---|---|
| Poor's basic food | 0.709 | 0.746 |
| Contentment | 0.649 | 0.654 |
| Population at the end | 23,977 | 22,327 |
| Failures at the end | 0.25 (6 in 24 runs) | 0.71 (17) |
| Houses' share of the money | 0.936 | 0.892 |

**Who fails.**

- **1586 start, 24 seeds:** the extra failures are trading houses (La Casa Flamenca, La Compañía Sevillana, El Armador Criollo, El Contrabandista, Casa de los Genoveses), and Dulcería de Ibarra on two seeds.
- **Default roster:** Botica de Extractos fails on 3 of 6 seeds on both `main` and the branch. The extra failures are La Casa Flamenca (+2), Casa Cubillana (+1) and Secadero de Quina Mora (+1), with La Compañía Sevillana one fewer (QA, round 2).
- **Neither the mill, the bakery nor the milpa fails.**
- **No cause is traced.** On seed 1700 La Casa Flamenca carried the city's bread out on `main`, so "they no longer carry bread from the ships" is not it (QA F5).

How the numbers were found (probes on seed 1700, and six seeds where marked). They were run while the code was being built, before QA's rounds, and are not measured again on the final code; QA, re-running the money-home probe at 2098fd0, got 18,552 where the list says 18,175:

- **The tasa alone, sized to the city of 1586** (0.2 a tributary a turn, 1,500 tributaries): the poor's basic food fell to 0.591 and the town to 18,986 (six seeds, with wheat by sea). On `main` the poor ate wheat bread at 0.58 of its base price. Maize sold at about base, because the milpa prices as any farm and does not ask under base. The poor's mix follows price (`NEEDS_SPLIT_POWER`), so part of their ask went to salted fish, which ran short. Only more maize, cheap enough, brought them back: at a tasa of 1.0 the poor ate 0.704 and the town reached 22,370.
- **The towns' own maize, money taken home:** the poor at 0.647, the town at 18,175. About 420 pesos a turn left the city.
- **Spent in the city:** to the middle, the town reached 21,486 (poor 0.649, middle's contentment 0.873); to the poor, 24,024 (poor 0.788); half and half, 21,700 (poor 0.756). Daniel chose half and half. These probes ran with the first standing order, before QA's round.
- **The milpa:** its expansion line at 1.15 of base was never reached once the tribute held maize near base, and lowering the line under 1.0 changed nothing. Its yield (6, 9 and 12 a field) moved the poor 0.587, 0.607 and 0.620 on seed 1700.
- **The standing order:** first 25 grain and 20 flour a turn. 20% of the flour sold and 49% spoiled in store (QA), as the mill makes flour from imported grain more cheaply than flour lands. At 5 flour, about three quarters sells (seed 1700, 1586 start).

**Why the town is smaller** (QA, 24 seeds, 1586 start). It is E79's mechanism. The Governor spends in investment mode on 124.5 turns on `main` and 106.9 on the branch (−17.6 ± 4.4). Across the 48 runs those turns track the final town (correlation 0.91, about 105 people a turn): some 1,850 people, against a gap of about 1,650 (QA, round 2, on the final code; round 1 measured −23.9 on the first).

Which flow pushes his chest under its line is not traced. Ruled out or measured so far:

- **Not the alcabala on food:** bread is exempt on `main` too, so maize does not take a tax away. The first version of this entry said it did.
- **Not the doctrina:** set to 0, the town moves +130 ± 395.
- **Small amounts:** the chest loses about 2.7 a turn of bread customs, and about 87 pesos a turn leave the city for the fleet's wheat (seed 1700).
- **What falls:** wages, profits and exports.

**Tests.**

- `tests/core/test_staples_by_sea.py`, the towns:
  - the towns and their holders, and none in a world without the holders;
  - the tasa in kind, on the book, with the doctrina paid;
  - the Crown's granary never overfilled;
  - fever and recovery;
  - a failed holder's towns to the Crown;
  - pricing down when unsold;
  - the tribute book coming down by what sold;
  - the takings split as ruled;
  - the milpa growing past other farms, sooner and at base price;
  - the stimulus buying maize as the Crown's.
- The same file, the fleet's wheat:
  - the cargo's size, one cargo a fleet and one at the start;
  - the households' part kept from the works' wholesale matching, and only the fleet's open part sold there;
  - a foreign cargo sold to a works with the customs to the Crown and the rest out of the city;
  - the store kept less spoilage;
  - the council judging wheat against its landed price, both in `trigo` and through a seated miller;
  - in a run: maize from the towns and the holders, the mill working wheat from the ships, and no peso unexplained.
- Four older tests named the poor's bread; they now name maize, with the same claims (`test_needs.py`, `test_needs_n3.py`). The offer-elasticity test named bread, which on seed 1700 no longer shows the curve in eight turns (the bakery's little stock sells out at either slope; QA); it now reads cured meat (`test_needs_other.py`).
- Four depended on which house a seed's draws kill or which councillor's input happens to be dear on turn 3, and now set those apart:
  - no deaths in the two memory tests (`test_memory_persistence.py`, `test_brain.py`);
  - a calm market for the tax motion (`test_cabildo.py`);
  - the lapse test checks the offer it made, not every letter (`test_sim.py`).
- The golden run is updated with the reason.

**Review.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_staples-by-sea.md`, round 1 RED. Each finding and what was done:

- **F1, two more tests hung on the seed's draws:** set apart as above.
- **F2, the works could buy any foreign cargo in the wholesale stage:** only the fleet's open part now (`OrderEntry.to_works`).
- **F3, that sale paid the alcabala at a fixed rate:** now the market's rule.
- **F4, the false tax explanation:** corrected above.
- **F5, the failures:** described above.
- **F6, untested parts:** four tests added.
- **F7, two test edits not needed:** reverted.
- **F8, numbers outside config:** moved to `config.py`.
- **F9, a dangling pointer on the design page:** fixed.
- **F10, the frontier's four Crown towns:** no towns without the holders.
- **F11, a docstring:** fixed.

Round 2, AMBER (`2026-12-21_c16-qa_staples-by-sea-r2.md`): the fixes held, the money balanced on 48 runs and every other start, a save and load matched. What it found, and what was done:

- **R2-1, a sale with no house paid one alcabala in the works' stage and another in the households':** a player's per-good rate was read in the first and not the second. One rule now serves both (`market._no_house_rate`): the good's rate at the Governor's level, as the households' stage always had it.
- **R2-2, two fixes no test caught undone:** the tribute-book test and a new alcabala test now fail with either fix taken out.
- **R2-3, figures measured before round 1:** corrected above.
- **R2-4, the scorecards' commit stamp:** written again from the committed code.

**Decision.** Daniel's, in session: "Encomenderos, local houses"; "Ship S1 and S2 together"; "A few landed houses + the Crown"; "Fixed towns, milpas fill the gap"; "Towns shrink and recover"; "Towns also sell surplus"; "Half poor, half middle".

**Open.**

- **The town is smaller:** about 1,650 people at the 1586 start on 24 seeds, through the Governor's chest (above), and the flow that does it is not traced.
- **More houses fail:** 17 in 24 runs against 6 at the 1586 start, mostly trading houses; not traced.
- **The order is sized for the 1586 city:** on the default roster only 31% of the fleet's grain sells (seed 1700, 200 turns; 4,153 left in store), against 75% at the 1586 start (QA, round 2). Whether to size it by roster is Daniel's to say.
- **A council cap on flour or grain** under the landed price would make Sevilla's shippers sell at a loss (`STAPLES_DESIGN.md` §8).
- **S3, S4 and the river:** casabe and the bread brake's move (S3); the words, the art, the brain's lines and the 1586 stores (S4); the river after Sevilla.

### 2026-12-21 — Casabe: a yuca farm, a casabe-maker, the towns' tribute in casabe (E80, S3; branch `staples-casabe`)

**Question.** Step S3 of `docs/core/STAPLES_DESIGN.md`: casabe in the poor's food beside maize, and the Cabildo's brake (A27) moved from bread to casabe, as ruled ("Casabe", §7.3).

**Change.** What was built is in `STAPLES_DESIGN.md` §9. Daniel's answers for this step:

- "Two new small houses": the Yucal de Ternera grows yuca and the Casabería de Getsemaní bakes it, at the end of the roster.
- "A third of the starch": the poor's basic food is maize 0.54 and casabe 0.27.
- "Yes, part in casabe": the towns' tasa and the goods they bring are tables by good, maize and casabe.

The council's brake is on casabe, and bread is left to its price.

**Evidence.**

- The command: `python tools/econ_scorecard.py --label staples-casabe --write` (six seeds, 1586 start, 200 turns), and with `--scenario default --start 1600 --turns 150` for the default roster.
- Before: `eval_econ_staples-by-sea.md` and `-default.md`, which are `main` since S1 and S2. After: `eval_econ_staples-casabe.md` and `-default.md`.

| Measure | 1586 start, `main` | 1586 start, branch | Default roster, `main` | Default roster, branch |
|---|---|---|---|---|
| Unexplained money, worst turn | 0.0 | 0.0 | 0.0 | 0.0 |
| Houses failed at turn 100 / at the end | 0.17 / 0.67 | 0.00 / 0.50 | 1.17 / 3.17 | 0.50 / 3.33 |
| Contentment from turn 50 | 0.655 | 0.661 | 0.687 | 0.698 |
| Poor / middle / high | 0.629 / 0.855 / 0.534 | 0.646 / 0.849 / 0.527 | 0.650 / 0.742 / 0.663 | 0.678 / 0.726 / 0.665 |
| Basic food met, poor / middle / high | 0.743 / 0.786 / 0.752 | 0.752 / 0.798 / 0.756 | 0.748 / 0.723 / 0.694 | 0.758 / 0.737 / 0.710 |
| Basic needs met over the people | 0.793 | 0.795 | 0.793 | 0.799 |
| Households' spending ÷ what they asked | 0.328 | 0.305 | 0.474 | 0.453 |
| Hands at work ÷ room | 0.304 | 0.290 | 0.136 | 0.146 |
| Houses' share of the money | 0.887 | 0.905 | 0.962 | 0.962 |
| Population at the end | 22,678 | 24,074 | 20,520 | 21,233 |

On 24 seeds at the 1586 start (1700, 42, 7, 11, 99, 123, 1-6, 8-10, 12-20; `main` is the S2 branch's last 24-seed run, the same code as `main`):

| Measure | `main` | Branch |
|---|---|---|
| Poor's basic food | 0.746 | 0.757 |
| Contentment | 0.654 | 0.667 |
| Population at the end | 22,327 | 22,707 |
| Failures at the end | 0.71 (17 in 24 runs) | 0.71 (17) |
| Houses' share of the money | 0.892 | 0.905 |

**Who fails.**

- **1586 start, 24 seeds:** La Casa Flamenca on 10 seeds, El Armador Criollo on 3, La Compañía Sevillana on 3, Dulcería de Ibarra on 1. Neither new house fails.
- **Default roster:** Real Casa de la Moneda on all six seeds, as on `main`, and Botica de Extractos on five (three on `main`).

**What casabe does** (seeds 1700 and 99, 1586 start, turns 51-200, `logs/_cb2.py` with `START_1586_THIRDS` on; the first version of this entry gave the 1600 start's figures under the 1586 label, QA finding 1):

- The maker buys about 75 yuca a turn from the farm and bakes and sells about 62 casabe (67 and 56 on seed 99): its works' productivity makes more than the recipe's one in two. (Round 1's figures halved this, dividing the yuca by the recipe; QA round 2 counted the casabe; `logs/_cb3.py`.)
- The towns sell about 13 casabe a turn (15 on seed 99).
- Casabe's price runs 2.02 to 6.00 over the turns measured (2.46 to 6.80 on seed 99), mostly under its base of 6.0, so the poor's mix leans to it (`NEEDS_SPLIT_POWER`). The yuca farm stays at its first 7 fields (8 by the end on seed 99).
- **The first 50 turns are tight:** the 1586 start opens in the ashes. On seed 1700 the maker falls to 50 pesos at turn 47; on seed 99 the farm falls to 17 at turn 52 and the maker to 59 at turn 55. Both recover: on seed 1700 the farm ends at 9,139 and the maker at 4,116; on seed 99, 6,935 and 6,202.
- The households buy about 560 maize a turn on seed 1700: 322 from the towns, 237 from the milpa, the holders and the reserve.

**Tests.**

- `tests/core/test_casabe.py`:
  - the two houses and the chain;
  - casabe a third of the poor's starch, and none of their food wheat;
  - the towns' two goods, each priced on its own;
  - maize alone in a world without casabe;
  - the Crown's casabe for sale from the reserve;
  - the brake on casabe and none on bread;
  - in a run, the maker baking the farm's yuca and the poor buying from it and from the towns;
  - after QA: no alcabala and no foreign quote on yuca or casabe; each of the towns' goods priced from its own market; no casabe asked where none is made; the council's table the poor's needs; an encomendero's stake in his tribute.
- `test_staples_by_sea.py` reads the tribute tables. `test_needs_n3.py` buys each world's usual mix, without casabe where none is made.
- Five older tests hung on the roster's size or a seed's draws, and now say so:
  - the house count (66 to 68, `test_sim.py`);
  - the buildings burned in 1586 (60 to 62, `test_ashes_view.py`);
  - a bodega's material, now set by the test as its condition was (`test_live_run_1208.py`);
  - the long-run debt test, seed 123 to seed 7, where a borrower still fails (`test_politics.py`);
  - the election test, which checks that the two most voted are alcaldes rather than naming Casa Aguirre. The rule houses now seat the two encomenderos, 18 and 14 votes against its 7 (`test_cabildo.py`).
- The two brake tests read casabe (`test_cabildo.py`).
- The golden run is updated with the reason.

**Review.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_staples-casabe.md`, round 1 AMBER: the money balanced on 14 runs (frontier, default, ciudad, both starts, the later eras), a save and load matched, and no test change hid a regression. Each finding and what was done:

- **1, the casabe figures under the wrong start:** measured again at the 1586 start (above).
- **2, the council's poor's table:** it was the old demand table's poor row, which named wheat bread, flour and grain and not maize. Daniel: "The needs' poor mix". It is now every good with a share in the poor's needs (`agent_actions._poor_table`). (Round 1 tied the bakery's flour cap, carried 8 to 0 on seed 42, to this table; round 2 found the councillors voted it by the mover's record and name, which the table does not touch. See round 2.)
- **3, `POLITICS_DESIGN.md`:** brought up to date.
- **4, the election test's reason:** it was a marriage between Cañaveral de Ríos and Rancho del Norte at turn 4, not casabe money.
- **5, untested claims:** tests for the alcabala, for staying in the city, and for each good priced from its own market.
- **6, the frontier's poor asked for casabe nobody sells:** Daniel: "Maize only where none is made". Casabe is left out of the needs where no works makes it and no town brings it (`encomienda.staples_absent`, `needs.allowed_of`).
- **7, five small figures:** corrected.
- **8, an encomendero selling tribute casabe had no stake in its price:** now he has one, as its maker has (`agent_actions._sells`).
- **9, low:** the maker prices as a mill selling to a works, and once sold a casabe at the 15.0 ceiling against a 6.36 quote. Left open.
- **10, low:** the scorecard's staples line does not read maize or casabe; the change was reverted.

Round 2, AMBER (`2026-12-21_c16-qa_staples-casabe-r2.md`): the fixes did what was ruled, the runs repeated exactly and the money balanced. What it found, and what was done:

- **1, the flour cap:** still carried 8 to 0 on seed 42, by the mover's record and name. Daniel, 2026-12-22: "Refuse it". The council's gate refuses a cap on grain or flour under what Sevilla's fleet lands it at (`agent_actions`, the TASA gate; `trigo.usual_price`).
- **2, the casabe figures:** the maker's output was halved; measured again (above).
- **3, rum and cigars:** the poor's table read the needs' row as written and left out rum and cigars where they exist. Daniel: "What the poor buy in that world". It is now the mix the needs give in that world (`_poor_table(sim)`).
- **4, three behaviours no test caught:** the refresh of absent staples each turn, the towns as bringers of casabe, and the tribute stake at the brake's mover. Each now has a test that fails when its line is taken out.
- **5, the frontier's mix:** casabe's share went to all the poor's other foods. Daniel: "To maize alone" (`STAPLES_ONLY_WHERE_MADE` is now `{staple: instead}`).
- **6, the rulings index:** brought up to date.

After round 2 the 1586 six-seed, default and 24-seed figures are again unchanged, and the frontier aldea (six seeds, 100 turns) now matches `main` exactly: failures 0.50, contentment 0.558, the town 894. Its poor eat what they ate before casabe.

None of the round-1 fixes moved the scorecards' figures: the 1586 six-seed, default and 24-seed runs came out the same. The frontier aldea, six seeds, 100 turns (`--scenario frontier --start 1600 --turns 100`), against `main` at 930af3a: failures 0.67 against 0.50 (one house on four seeds against three), contentment 0.556 against 0.558, the town 918 against 894. Before the fix QA measured 4.5 failures a seed against 3.0, on its own settings.

**Decision.** Daniel's, in session: "Two new small houses"; "A third of the starch"; "Yes, part in casabe"; after QA, "The needs' poor mix" and "Maize only where none is made"; after round 2 (2026-12-22), "Refuse it" (wheat caps under the landed price), "What the poor buy in that world" and "To maize alone".

**Open.**

- **The maker's pricing** (QA finding 9): it prices as a mill selling to a works, and once sold at the ceiling.
- **Casabe is mostly under its base price** and the yuca farm never grows: the towns' casabe and the maker's 60 a turn cover the ask. Whether the towns should bring less is a measure to take, not taken.
- **The grain glut on the default roster** (S2) is unchanged.
- **S4:** the words, the art, the brain's lines, the player's archetypes, the 1586 stores, and casabe as the ships' provision (built 2026-12-22 but for the art and the provision: the entry below).

## 2026-12-22 — E80, S4: no farm grows wheat; the player's milpa, yucal and casabería; the 1585 stores

**Decision** (Daniel, 2026-12-22, in session): the player's buildings, "Milpa, Yucal, Casabería"; the 1585 stores, "Maize and casabe for grain"; the art, "Leave art for later"; casabe as the ships' provision, "Later, after the river". `docs/core/STAPLES_DESIGN.md` §10.

**What changed:**

- **No farm grows wheat while it comes by sea** (`SEA_WHEAT_NOT_GROWN`, `trigo.grown_here`). S2 took grain off the roster, but a house could still FOUND a labranza, the briefing could offer one, the rule houses could found one when grain ran dear, and the player could buy a Granja that grew grain. All four now refuse it (`agent_actions._found_what`, `player_gates.building`); the mill and the bakery stay.
- **The player's catalogue:** a Milpa, a Yucal and a Casabería in the Granja's place; the Hacendado's licence is maize.
- **The 1585 stores** (`PROLOGUE_STORES`): maize and casabe for grain, beside salted fish, cured meat and flour.
- **The words:** *trigo* for grain everywhere; the brain is told the poor buy maize, casabe and fish first, and wheat (grain) comes from Spain.

**Scorecard** (`scriptoutputs/eval_econ_staples-s4.md`, six seeds, 1586 start): the same as S3's to the last figure (poor / middle / high food 0.752 / 0.798 / 0.756, contentment 0.661, the town 24,074, failures 0.00 at turn 100 and 0.50 at the end, unexplained money 0). The golden run is unchanged: the rule city founds nothing (`RULE_FOUND_ON` is off) and builds no player building.

**The prologue** (seeds 1700, 42, 99; `logs/_pro.py`, the stores of before set by hand for the comparison):

| | maize bought | casabe bought | grain | flour | houses' cash on the eve |
|---|---|---|---|---|---|
| Before (grain hoarded) | 4,131 / 4,133 / 4,234 | 396 / 441 / 396 | 144 each | 173 / 173 / 166 | 62,688 / 64,767 / 69,163 |
| S4 (maize and casabe) | 5,078 / 4,963 / 5,041 | 441 / 488 / 445 | 144 each | 173 / 173 / 166 | 63,840 / 65,401 / 69,518 |

Hoarding grain never sold more: the fleet's cargo capped it. Maize's price stays at 1.19 through the hoarding (the towns and the milpa keep up); casabe's rises to about 6.2, as before. Act I is the same in every figure measured (20 turns: no failure, the same contentment), as the prologue resets to the same 1586 start. Money balances on every turn.

**Review** (c16-qa, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_staples-s4.md`): AMBER. Every claim held: on `main` with rule founding on, the rule houses founded one or two labranzas in 60 turns, on the branch none; the player's milpa, yucal and casabería work and sell; Act I is the same in the prologue; the briefings grow 16 tokens (worst 9,561 of 10,000). What it found, and what was done:

- **1:** `UNITS_AND_TIME.md` and E12 said maize took grain's yield as well as its price; it took the price only (9.0 a field against 1.5). Corrected, with the stale comment in `resources.py`.
- **2:** FOUND's help and its error named the labranza as the example: now the milpa.
- **3, 4:** the brain's knowledge no longer tied grain to wheat, and said the poor buy meat first (it is about 1% of their food): "wheat (grain, by sea)", "maize, casabe and fish".
- **5, 6:** the player's gate passed types the catalogue lacks (`processor:maize`, `finisher:cassava`; and `farm:grain` with the switch off), which the engine then refused; the decisions log kept an "ok" for a build that never happened. The gate now refuses them.
- **7:** a test that the player's casabería buys yuca and sells casabe and the milpa sells maize.
- **Seen, left:** a save from `main` holding a player's wheat farm loads only with `force` and keeps growing grain; the player's casabería's cash falls from 374 to 47 in 24 turns, not looked into.

**Open:** the art for maize, yuca and casabe (a room draws them as its default box); casabe as the ships' provision, after the river; the grain glut on the default roster (S2).

## 2026-12-22 — Holy Week halts work, not eating (E81); the river measured and not built; Sevilla's grain trimmed (E80)

**Decision** (Daniel, 2026-12-22, in session): Holy Week, "Halts work, not eating"; the river, "Skip it, trim the grain". Both the recommended options.

**What was found.** The river (flour by Mompox, `STAPLES_DESIGN.md` §7) was to fill the gaps between Sevilla's fleets. Measured on the 1586 start (seeds 1700, 42, 99, turns 21 to 200, the rules of before; a probe of the turn log's `sea_wheat`, not kept): grain and flour were never out of the fleet's store together, even through 28 turns between fleets. Grain alone ran out on 0, 10 and 33 of 180 turns, flour on 76, 22 and 42, and the mill made flour from the grain. Grain piled up: 1,337, 362 and 409 on average, up to 3,213, while the mill bought 16 to 40 a turn and the households 4 to 7.

The same runs showed every class's basic food met at about 0.30 on one turn in four, the poor's too, and 0.85 to 0.97 on the others. That turn is Holy Week (E14: every year, in season 2, and a year is four turns). Its event multiplies all the town's buying by 0.3, food included, and the needs measure what was bought against the usual need with no events (`needs.met`), so the cut read as hunger. The households had the money (seed 1700, turns 21 to 32: the poor held 4,500 to 6,000 pesos); what fell was what they asked. Most of the poor's "basic food 0.75" in every scorecard since N3 was this.

**What changed:**

- **Holy Week** (`config.HOLY_WEEK_FOOD_MULT` 1.0, `EVENT_FOOD_NEEDS` `("basic_food",)`): an event may carry a `food_mult` (`events.WorldEvent`), which stands for its demand cut in the needs of `EVENT_FOOD_NEEDS` (`needs.asked`); only Holy Week has one. Its demand cut (0.3) stays on every other need and good, and its labour cut (0.4) stays. Other events (an earthquake, settlers) move food as before. Water already followed the bodies (E43).
- **Sevilla's grain** (`SEA_WHEAT_PER_TURN`): 25 to 18 a turn of each fleet's standing order. Probed at 25, 18 and 12 on the three seeds, with Holy Week's change in: at 18 the store holds 200 to 300 on average and runs out on 22 to 46 of 180 turns; the middle's and the high's basic food move by 0.02 at most; bread costs 0.2 to 2 more; the mill and the bakery end with 10,000 and 18,000 or more. At 12 the store is empty half the time and the high's food falls further.

**Scorecard** (`scriptoutputs/eval_econ_holy-week-eats*.md`, `eval_econ_grain-18*.md`; each step on its own, the second on top of the first):

| | S4 (before) | Holy Week eats | and grain 18 |
|---|---|---|---|
| 1586, six seeds: basic food met, poor / middle / high | 0.752 / 0.798 / 0.756 | 0.908 / 0.964 / 0.924 | 0.907 / 0.963 / 0.915 |
| contentment, turn 50 on | 0.661 | 0.681 | 0.678 |
| houses failed at turn 100 / at the end | 0.00 / 0.50 | 0.00 / 0.67 | 0.00 / 1.00 |
| the town at the end | 24,074 | 23,140 | 22,571 |
| houses' share of the money; spending ÷ asked; hands ÷ room | 0.905; 0.305; 0.290 | 0.925; 0.333; 0.264 | 0.928; 0.330; 0.259 |
| goods held at a bound 10 turns running (1586, six seeds) | 0.17 (flour, seed 42) | 0.00 | 0.17 (grain at its ceiling, seed 11, with Sevilla's store empty) |
| 24 seeds: poor's food; contentment; the town; failures at the end | 0.757; 0.667; 22,707; 0.71 | 0.921; 0.689; 21,918; 0.67 | 0.921; 0.686; 21,931; 0.71 |
| default, 1600, 150 turns: poor's food; contentment; the town; failures 100 / end | 0.758; 0.698; 21,233; 0.50 / 3.33 | 0.930; 0.715; 20,897; 0.83 / 3.67 | 0.932; 0.718; 20,457; 0.83 / 3.83 |

Unexplained money is 0 on every turn of every run. The golden run moved (contentment 0.811 to 0.781 on the 1600 start, the houses' money up 2,291); updated with the reason.

**The town is smaller at the end although fed better** (QA, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_holy-week-grain.md`, finding 1; a first reading here blamed the Governor's dwellings, wrongly: his built stock ends larger, 7,200 places on seed 1700 against 6,900). The town fills the housing there is, in both rules. Its own houses wear in both; it gains housing only on turns the Governor is in investment mode, the turns his sanitation is over 25 (the slum term, `engine.py`, about lines 2650-2677: E79's mechanism). On 24 seeds he has 6.5 ± 2.8 fewer such turns with Holy Week eating, and the town ends 789 ± 439 smaller; the town follows those turns closely (r 0.93, about 125 people a turn). Upstream, the alcabala falls by 3,488 ± 464 over 200 turns, about 17 pesos a turn: the money of Holy Week now goes to the staples, which pay none (likely, not traced in full: r 0.41). More houses failing at the end is not this change: on 24 seeds 0.71, 0.67, 0.71; on the default roster 3.38 against 3.54 (+0.17 ± 0.23); the six-seed rises are seeds.

**Open:** the town's housing and the Governor's investment turns, which the staples' exemption from the alcabala now moves (accept, or look at the investment line or the exemption: for Daniel); the merchants that fail late (La Casa Flamenca and La Compañía Sevillana on seed 1700 in both rules); whether the growth bar (`NEEDS_GROWTH_MET`) and the leaving bar, set when Holy Week read as hunger, are still where they should be. Review: QA AMBER, findings 1-5 handled (the texts the agents read say Holy Week stops work and trade and food still sells; the tests catch the three defects they missed).

**Decision (Daniel, 2026-12-22, after the merge):** "Accept it": the smaller town and the alcabala lost on Holy Week's food are the ruling's cost; the town's growth is left for the health design.

## 2026-12-22 — Idle money: the rule houses found again (E82); FOUND held to what is made in the era (branch `idle-money`)

**Question.** Item 4's last part (`docs/core/STATE.md`): investment of idle profit. The houses hold about 92% of the city's money, and the one outlet built for it, the rule houses' founding (E38, A3), has been off since 2026-12-10, when it doubled the houses that failed (18 to 39 on six seeds; the entry of that day). Much has changed since: the needs are the demand, the staple works grow, wheat comes by sea, Holy Week no longer reads as hunger. Does founding still fail houses?

**Change.**
- `config.RULE_FOUND_ON` is True, with the settings of 2026-12-10 (a good dear at 1.5 × base over `RULE_FOUND_TURNS` 6 turns; no trade again within `RULE_FOUND_COOLDOWN` 12). `RULE_FOUND_ON = False` gives back the city before this change.
- **A fault found on the way:** `agent_actions._found_what` let a house found the works of a good that is sold in the era but not yet made here. Tools and iron ingots are import-only before 1650 (`resources.IMPORT_ONLY_BEFORE`), yet the rule founded a smithy on every seed of the 1600 era, and an agent's FOUND could too; the player's gate already refused it. `_found_what` now asks `in_era(producer_era(good), sim.era)`, so the order, the briefing and the rule all refuse it. The default roster has no era and is unchanged.
- Tests: `tests/core/test_licences.py`, the new defaults; a smithy refused in 1600 by the order, the briefing and the rule (it fails with the old gate); the test of one house's own founding pins the rule off, as the rule would found more. Three tests elsewhere had failed with the smithy in their world (`test_sim`'s 1600 era, `test_contracts`' player bakery, `test_staples_s4`'s casabería) and pass with the fix.

**Evidence.** 1586 start, 200 turns, `cartagena_1600`; the six usual seeds and twelve more (9, 10, 12-20, 1), 18 in all. `python tools/econ_scorecard.py [--seeds 9,10,12,13,14,15,16,17,18,19,20,1] [--set RULE_FOUND_ON=False | RULE_FOUND_TURNS=12,RULE_FOUND_COOLDOWN=24] --label <name>`. Off is `main` 33fe574; the two "on" columns are with the era fix. The twelve-seed tables (`-12`) were saved from the printed output.

| 18 seeds (six / twelve) | Off (`idle-baseline`, `-12`) | On, as built: 6 turns, 12 cooldown (`rule-found-on-now`, `-12`) | On, patient: 12 turns, 24 cooldown (`rule-found-patient`, `-12`) |
|---|---|---|---|
| Houses failed at the end, a run (all 18) | 0.83 (1.00 / 0.75) | 0.72 (0.83 / 0.67) | 1.17 (1.00 / 1.25) |
| Houses failed at turn 100, a run (all 18) | 0.17 | 0.22 | 0.22 |
| Contentment from turn 50 | 0.678 / 0.690 | 0.700 / 0.701 | 0.694 / 0.700 |
| Poor / middle / high, six seeds | 0.641 / 0.867 / 0.576 | 0.672 / 0.916 / 0.581 | 0.655 / 0.873 / 0.602 |
| Basic food met, poor | 0.907 / 0.927 | 0.925 / 0.924 | 0.910 / 0.924 |
| Houses' share of the money | 0.928 / 0.917 | 0.891 / 0.903 | 0.920 / 0.911 |
| Hands at work ÷ room | 0.259 / 0.251 | 0.216 / 0.226 | 0.239 / 0.220 |
| The town at the end | 22,571 / 22,214 | 24,865 / 24,303 | 23,101 / 22,093 |
| Unexplained money | 0 | 0 | 0 |

With the as-built rule, 16 of 18 towns reach 25,000 or close to it (the lowest 20,486). "Hands ÷ room" falls because a new works counts as empty room until it hires (as on 2026-12-10). The failure counts are within the seeds' noise; the town and the money's share are not. QA ran 54 seeds (`docs/archive/reviews/2026-12/2026-12-22_c16-qa_idle-money.md`): failures 0.81 off, 0.83 as built, 0.87 patient, so founding neither saves nor costs houses; the town about 1,800 larger (± 345) and the houses' share 0.028 lower (± 0.004) as built.

Before the fix the smithy was in every "on" run, and the order was the other way: as built 1.22 failures a run and patient 0.72. Daniel's first answer ("On, patient") was given on those figures; asked again on these, he chose as built.

The other starts, six seeds, 150 turns, off against on as built:

| | 1600 start, `cartagena_1600` (`idle-1600-off`, `idle-1600-on`) | Default roster, 1600 start (`idle-default-off`, `idle-default-on`) |
|---|---|---|
| Houses failed at the end | 0.00 → 0.00 | 3.83 → 3.00 |
| Contentment from turn 50 | 0.697 → 0.732 | 0.718 → 0.748 |
| Basic food met, poor / middle / high | 0.927 / 0.963 / 0.941 → 0.928 / 0.962 / 0.940 | 0.932 / 0.920 / 0.885 → 0.943 / 0.935 / 0.907 |
| The town at the end | 22,034 → 22,949 | 20,457 → 20,763 |
| Houses' share of the money | 0.952 → 0.950 | 0.963 → 0.964 |

**What is founded** (a probe reading the politics book's grants, not kept; as built with the fix, 1586 start, 200 turns). Seed 1700: 20 foundings; five in turns 7 to 11 (a cistern, a mill, a fishery, a bakery, a sausage works), the same four trades again in turns 27 to 30, cisterns at 43, 55 and 88, then from turn 147 five sweet works, a mill, a bakery and a cattle ranch. Two houses fail (La Casa Flamenca at 75, El Armador Criollo at 136), merchants that also fail with the rule off. Seed 123: 26 foundings, none failing; four mills and three bakeries over the run. The richest founders end with 21,000 to 46,000 pesos.

**The golden run** (1600 start, 40 turns) moved: contentment 0.781 → 0.821 (seed 1700) and 0.774 → 0.843 (seed 42), the scripted run's 0.751 → 0.823; the houses' money down 2,400 and 6,100, the households' down 800 and 1,600. Updated with the reason.

**Review.** c16-qa, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_idle-money.md`.

**Decision.** Daniel's (E82), 2026-12-22: on, as built ("On, as built", asked again after the smithy was found; his first answer, "On, patient", was on the faulty figures); and on the money the houses still hold, "Not now": founding is the outlet for now, and the houses' share is the merchants' capital.

**Open.**
- The houses keep about 90% of the money even with founding on.
- The foundings bunch after the fire (turns 7 to 20) and repeat trades: four mills on one seed, five sweet works late on another. The rule founds a trade again the turn after the first new works serves, before its price has seen it (QA's re-check of 2026-12-10, finding 3: seed 1700, the same four trades at turns 27 to 30, the first works done at 26); the 12-turn cooldown does not bind. On 54 seeds it costs no failures (QA, 2026-12-22, finding 5).
- The town's growth hangs on the Governor's investment turns (the entries above, E79, E81); left for the health design.

## 2026-12-22 — The player's licence: the fee, the Governor's favour, the archetype's own trade (E38, E83; branch `licences-rest`)

**Question.** Item 5 of `docs/core/STATE.md`: the licence pieces E38 left unbuilt. Daniel's order (E83): the player's licence first, then revocation, then a model Governor's own say. Daniel, 2026-12-09: "the player pays the same as a house". Before this, the player's new building cost only its work, the player could give no gift, and so had no favour.

**Change.**
- `SimEngine.add_player_building` charges the licence, `houses/player.licence_fee`: the same figure as a house's FOUND, `LICENCE_FEE_MULT` × the work at base prices, so 150 for a farm, 300 for a cistern, 350 for a processor and 500 for a finisher. The fee goes to the Real Caja, the Governor's treasury. The building needs the Governor's favour at `GOV_RULE_FAVOUR_LICENCE` (60), as FOUND does. The building carries its licence, and the politics book records the grant.
- No fee and no favour for a building that makes a good on the archetype's own list, the list `ARCHETYPES` has always carried, unused until now (Daniel, 2026-12-22: "Archetype goods are licensed"):
  - hacendado: maize, raw cotton, livestock (the Milpa, the Hacienda Algodón, the Rancho);
  - artesano: flour, cloth, salted fish (the mill, the weaving shop, the saladero);
  - pescador: fresh and salted fish.
  - The comerciante and the contrabandista hold none.
- The player gives the Governor gifts through a house's GIFT gates: no more than a quarter of the cash, one a turn (`player_gates.gift`, `SimEngine.player_gift`). The money goes to the high households, as a house's gift does.
- `POST /api/player/gift` and `GET /api/player/licence` (the favour, what the Governor asks, the gift's limits, the goods licensed). The Construir page shows the licence in the price line and the catalogue, the favour, and a gift form.
- `player_gates.building` asks for the favour (gate "legality") and counts the fee in its means.
- `config.PLAYER_LICENCE_ON = False` gives back the old charge.

**Evidence.**
- The rule-only runs have no player, so neither the scorecard nor the golden run moves (golden run unchanged).
- `tests/core/test_player_licence.py`, 8 tests:
  - the player's fee equals a house's for every building;
  - the archetype's goods need no licence;
  - without favour nothing is paid;
  - with favour the fee reaches the Real Caja, the house gets the work and the budget, the worth counts the work, the licence is recorded, and no money goes unexplained;
  - the means gate counts the fee;
  - the switch off;
  - the gift's gates and its named flow.
- `tests/view/test_player_gates.py`: the two routes.
- The tests that build for a player about something else pin the switch off: `test_agua`, `test_contracts`, `test_obras`, `test_staples_s4`, and one test of `test_worldstate`. With the licence forced on, 20 of them fail, all on favour (QA). `tools/turn_fingerprint.py`'s player builds a farm of the hacendado's own trade.

**Review.** c16-qa, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_player-licence.md`: AMBER. Every fee equals a house's, and the exemption has no hole. An abandoned work keeps its fee in the Caja. A save keeps the favour, the grant and the licence. Nothing else read the old charge. What it found, and what was done:
- **F1, a money fault.** The gift was credited to the process's current ledger, which between turns may be another world's. It now goes to this world's ledger (`Ledger.household_between`), and a test with two worlds holds it.
- **F2.** The gift was named in no turn's flows. It is now named in the next turn's (`Ledger.begin_turn` carries what was paid between turns).
- **F3, F4, F5.** The tests missed a gift that destroyed its money and a fee that ignored the cistern's stone. They now catch both, and the page's figure is checked against the engine's charge for every archetype with the licence on; each defect put back fails a test.
- **F6.** The page's favour went stale after a turn; the player panel now fetches it again.
- **F7.** This entry corrected.
- **F8.** The gift's gate without a politics book is now tested.
- **F9.** `player.building_good` renamed `catalogue_good`, so it no longer shares its name with `resources.building_good`.

**Decision.** Daniel, 2026-12-22 (E83): the player's licence first; fee and favour, with a gift; the archetype's goods licensed. For the next step: a revoked building is auctioned by the Crown, and revoked for cause only.

**Open.** Revocation (next); a model Governor's own say on licences; the hacendado's, artesano's and pescador's descriptions still say they "start with" a building, which they do not. Older than this change (QA F10): the engine accepts a rum distillery that the player's gate refuses on era; the route passes the gate first.

## 2026-12-22 — Revocation for cause: a building to the Crown's remate (E38, E83; branch `licence-revoke`)

**Question.** The second of the licence pieces (E83). Daniel, 2026-12-09: the Governor can revoke a licence, and the building then passes to the Crown. Daniel, 2026-12-22: the Crown auctions it, and the Governor revokes for cause only (a conviction, a fine unpaid, a debt to the Crown). Before this, REVOKE took a house's old trade, industry or farm licence at the Governor's will, and no building could be taken.

**Measured first.** Three rule runs, 150 turns, the 1586 start on the default roster (seeds 1700, 42, 9): 6, 8 and 9 fines to the Crown a run, every one paid in the turn it was laid; no conviction (rule houses do not smuggle). On cartagena_1600, the roster `play_server` uses for the 1586 start, 1, 3 and 3 (QA F7). The only debts to the Crown are fines: the FINE order, a conviction for contraband, a false denunciation, the wall's default. So a cause stands mostly for model houses and under a model Governor.

**Change.**
- **The cause** (`PoliticsBook.cause`): a conviction for contraband within `REVOKE_CONVICTION_TURNS` (8, two years) not yet answered, or a fine to the Crown unpaid `REVOKE_DEBT_TURNS` (6) turns past its due turn. The book now keeps its convictions (`convicted`, from `agent_actions._convict`); a book saved before has none. REVOKE without a cause is refused (gate "standing"), for the old licences too (Daniel, 2026-12-22: "Cause for both"). Each revocation answers its cause: it spends the oldest open conviction, or else a debt allows the next revocation only `REVOKE_DEBT_TURNS` turns later (Daniel, 2026-12-22, after QA F3: "One every 6 turns").
- **REVOKE <house> building** (`licence: "building"` in the JSON form; `edificio` in the text form; never GRANT). The Crown takes a farm, mill or workshop of the house: not a cistern, not pledged to the convent, not a ruin, not a player's. One under works is taken too, and its work stops, what was spent on it lost (Daniel, after QA F4: "Take it, work stops"). It takes the smallest whose appraisal covers what the house owes the Crown, or else its largest; with nothing owed (a conviction alone), its smallest (`agent_actions._crown_pick`). The house's fines to the Crown are cleared then, the oldest first, up to the building's appraisal; the rest stays owed (Daniel, 2026-12-22: "Crown keeps all"; after QA F6: "Up to its value").
- **The Crown's remate.** The building leaves its house and is cried at the convent's remates (`censos.CensoBook.cry_for_crown`; a remate's `seller` is now the convent or the Crown). It has the same floor (two thirds of its appraisal), turns, bids, second cries and rule bidders as a building the convent seizes. The whole price goes to the Real Caja; the old house gets nothing and may not bid for it (after QA F6: "no buy-back"). A house's briefing lists it as "Real Hacienda's remate", inside the same cap as the convent's (`CENSO_OFFER_MAX`), so the briefing's worst case does not grow. The run's report counts the Crown's buildings and their price apart from the convent's.
- **The rule-driven Governor** revokes one building a turn from a house whose fine has stood unpaid 6 turns (Daniel, 2026-12-22: "Fine unpaid N turns"). A conviction he answers with the fine, as before.
- **A house the Crown emptied** may still FOUND (with licence and favour) and bid at remates; a rule-driven one bids for a building no house of that kind can pay for, and founds as the others do (Daniel, after QA F5: "May found and bid").
- **Mine, not ruled.** A debt is a cause only after 6 turns for a model Governor too, not at once: otherwise he could fine a house at will and take its building the same turn.
- `config.CROWN_REVOKE_ON = False` gives back the old REVOKE, at his will and with no building.

**Evidence.**
- `tests/core/test_crown_revoke.py`, 17 tests:
  - no cause, no revocation;
  - a conviction answers one revocation, and only for 8 turns;
  - a fine is a cause only once it has stood 6 turns;
  - which building the Crown takes, for 0, 400 and 600 owed;
  - the building goes to the Crown's remate, and the fines are cleared;
  - a bid wins, the whole price reaches the Real Caja, nothing goes back, and no money goes unexplained;
  - no pledged building and no cistern is taken;
  - the rule-driven Governor revokes at 6 turns and not at 5, and not for a conviction;
  - the switch off;
  - GRANT takes no building;
  - the briefing names the Crown;
  - a book saved before.
- `tests/core/test_politics.py`'s test of the Governor's acts pins the switch off: it revokes with no cause.
- QA's round: `test_crown_revoke.py` grew to 30 tests, for the defects its first 17 missed (the price paid to the old house, the filters, one a turn, the rate gate, the orders and hands dropped, one conviction at a time, the record's seller) and for Daniel's four answers.

**Review.** c16-qa, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_revocation.md`: AMBER. Money held on every turn through seven takes, seven sales and an unsold second cry, on two rosters; a save in mid-run repeats exactly; the convent's remates are unchanged; the worst-case briefing is unchanged (the Governor's own grew about 28 tokens). What it found, and what was done:
- **F1.** A world saved by older code and loaded with force failed at the first building taken, half changed. The Crown's two counts now default, and the cause is answered after the building is cried.
- **F2.** The tests missed 9 of 22 defects put back; 13 tests added.
- **F3 to F6.** Put to Daniel: a debt allows one revocation every 6 turns; fines are cleared up to the building's value and the old house may not buy it back; an emptied house may found and bid; a building under works is taken. Built.
- **F7.** The measured figure above names its roster.
- **F8.** The briefing said "your edificio: algodonal"; it now says "your building, the algodonal (to the Crown)", and the chronicle that it passes to the Real Hacienda. A refused bid on a closed Crown remate names the Crown.
- **F9, low, open.** A preview (`_DRY`) of a second revocation on one conviction says it would pass; applied, it is refused.

**Decision.** Daniel, 2026-12-22: as above; every answer the recommended option but "Crown keeps all".

**Open.** The player can be neither fined nor convicted, so the player's buildings are never revoked. The 6-turn wait for a debt holds for a model Governor too: mine, not ruled. Revocation needs `CENSOS_ON` (the remates). QA's hand-offs: E38's wording (one REVOKE form) against the two built, for Danilo; the Crown's sale income against the Governor's income lines, for Bruno. Next: a model Governor's own say.

## 2026-12-22 — A model Governor's own say on licences (E38, E83; branch `governor-say`)

**Question.** The third licence piece (E83). E38's review (`docs/archive/ECONOMY_REVIEW_2026-12-09.md` §8): "a rule Governor grants at or above a favour threshold; a model Governor decides". Until now every FOUND passed at once on favour 60, whoever held the office. In the usual cast the Governor is a model and speaks every 4th turn (`docs/agents/STATE.md`).

**Change.**
- **The request.** While a model holds the office (`agent_actions._model_licences`: `config.LICENCE_REQUESTS_ON` and no rule-driven Governor), FOUND files a licence request in the politics book (`PoliticsBook.request`) instead of founding. It passes every other gate when filed (the trade of this era, the house's standing, one new building and one request at a time, the means for the fee and the work's first turn), asks no favour, and pays nothing yet (Daniel, 2026-12-22: "Requests on his docket").
- **His answer.** `GRANT <house> request` runs FOUND again through its gates, the favour excepted, and the fee and the work are paid then. A house that has spent its cash meanwhile is answered `failed`, and nothing moves. `DENY <house> request` refuses it; a DENY without `request` still answers a petition. Each answer is one of his acts a turn (`GOV_ACTS_PER_TURN`). In the JSON form the field `licence` takes `request`.
- **The rule's answer.** A request he has not answered within `LICENCE_REQUEST_TURNS` (4) turns, and every open request once the rule holds the office again, is decided by the rule (`licence_requests_step`, each turn beside the rule Governor's docket). It grants at favour 60 and refuses below, reading the favour the house stood at when it asked: gifts fade while a request waits (Daniel, after QA F1: "Favour at filing"). A rule-driven house with a request waiting neither gives nor asks again, and no other rule house asks for the same trade meanwhile.
- **The player too** (Daniel: "Player too"). A building off the archetype's own trade files the same request (`SimEngine.player_request_licence`; `POST /api/player/building` answers `pending`), and the grant builds it (`player_build_granted`). The Construir page shows the request and the last answer. Under the rule-driven Governor nothing changes.
- **His briefing** lists at most `GOV_BRIEF_REQUESTS` (3) requests, each with its fee, the house's favour and the turn the rule decides, and at most `GOV_BRIEF_CAUSES` (3) houses he may revoke from, with the cause and the building the Crown would take (Daniel: "Yes, capped"). A request waits for his own turn and does not wake him (Daniel, after QA F7: "Wait for his turn"); a refusal or a failed grant wakes the house (`politics_news`).
- **A house's briefing:** a pending request takes the place of its FOUND lines. With a model Governor the favour line is not shown (he may grant without it), so a house with the cash and no favour sees up to two FOUND lines where it saw one favour line, about 45 tokens more (QA F5). The worst case is unchanged: 9,863 of 10,000 (QA), since the bound already carries its FOUND lines. The Governor's own briefing measures about 5,510, and about 310 more past both caps.
- `config.LICENCE_REQUESTS_ON = False`: FOUND passes on favour whoever the Governor is, as before.

**Evidence.**
- `tests/core/test_governor_say.py`, 20 tests:
  - the rule-driven Governor changes nothing;
  - a request pays nothing and needs the means;
  - a grant founds and pays, and no money goes unexplained;
  - a grant to a house without the cash fails and moves nothing;
  - DENY with and without `request`;
  - the rate gate;
  - the rule's answer at 4 turns, on favour, both ways, and through the turn;
  - back under the rule;
  - the switch off;
  - the forms;
  - his briefing, capped, with a cause;
  - a house's pending line;
  - a book saved before;
  - the player: the request, no going around it, the grant, the archetype's own trade, under the rule.
- `tests/agents/test_governor_say_wake.py`: the wake lines. `tests/view/test_player_gates.py`: the build route under a model Governor.
- The golden run does not move (no model Governor in rule runs).

**Measured** (after QA's round; a model Governor who never answers, 60 turns, rule-driven houses' foundings against the rule Governor's):

| World | Silent model Governor | Rule Governor |
|---|---|---|
| cartagena_1600, seed 1700 | 2 (2 granted) | 3 |
| cartagena_1600, seed 42 | 3 (3 granted) | 5 |
| default, seed 1700 | 3 (3 granted) | 6 |
| default, seed 42 | 7 (7 granted, 1 waiting) | 5 |

Before the fixes it was 0 against 3 (seed 1700) and 0 against 5 (default, seed 42): every request refused, a gift every turn. Now every request is granted and no gift is repeated. Fewer foundings in 60 turns, because each waits 4 turns and its trade is held meanwhile.

**Review.** c16-qa, `docs/archive/reviews/2026-12/2026-12-22_c16-qa_governor-say.md`: RED. Money held through every kind of grant; a save with a request open replays the same; nothing is filed, granted or left open twice. What it found, and what was done:
- **F1, RED.** The rule read the favour at the turn it decided, and gifts fade (half-life 8 turns): every rule house's request was refused, so with a silent model Governor no house founded. Put to Daniel: the favour at filing. Built.
- **F2.** A rule house with a request waiting gave a gift and asked again every turn. It now waits, and the trade it asked for is held from other rule houses as a recent founding is.
- **F3.** 6 of 16 defects put back passed the tests. Nine tests added:
  - the favour line;
  - the causes' cap;
  - the one-new-building gate at grant;
  - a broken house;
  - DENY's house;
  - the switch off for an answer;
  - the favoured player and the player's second request;
  - the favour at filing;
  - the waiting rule house.
- **F4.** Two numbers moved into config: `LICENCE_REQUESTS_KEPT` (30), `PLAYER_ANSWERS_SHOWN` (3).
- **F5.** The claim that a house's briefing does not grow corrected (above).
- **F6.** E38's row no longer opens "Ruled, not yet built".
- **F7.** A request woke him: 19 calls against 15 in a 40-turn cast run. Put to Daniel: it waits for his turn. Built.
- **F8, outside this change.** `tests/view/test_seat_cards.py` fails alone or in reverse order: it leans on an earlier file loading the Spanish names. Left for its own session.
- `SimEngine.player_request_licence` now refuses a second open request itself.

**Decision.** Daniel, 2026-12-22: "Requests on his docket", "Player too", "Yes, capped"; after QA, "Favour at filing" and "Wait for his turn". All the recommended options.

**Open.** The estanco (not in the first build, E38). A live model Governor answering requests has not been run (it costs a model's calls).

### 2026-12-27 — "Can make" counts the tools and the staple extra; the hands gate judges by it (branch `core-from-play`)

**Question.** Daniel played ten turns on the seat. A works of his held 4.5 tools and made 16 a turn; its row read "can make 8", and the gate that refuses more hands where those there stood idle judged it against 8.

**Found.** `agent_actions.buildings_table` and `agent_actions.hands_used` each kept a sum of their own for what a works' hands make. Both left out the tools' bonus (`TOOLS_BONUS_MAX`: twice the output at `TOOLS_SATURATION_QTY` tools) and the staple works' batches a hand (`STAPLE_LABOUR_MULT`), and both read a player-owned works at the NPC rate (`NPC_PRODUCTIVITY_MULT`, where `produce` uses `PLAYER_PRODUCTIVITY_MULT`). Since "made" is capped at "could", a works with tools that stood half idle read as fully used, and the gate let more hands in.

**Change.**
- The sum is now in one place, `Building` (`c1600/buildings/base.py`): `hand_batches`, `tools_bonus` (the bonus after a turn's wear, nothing taken from the store), `output_eff`, `pieces`, and `can_make`. `Mill.produce` and `Workshop.produce` call them; the books call the same.
- The row's `can_make`, `takes` and `enough_for` count the tools and the staple extra.
- `hands_used` reckons each past turn with that turn's hands and the tools the house's store held when the turn began (the books of the turn before), and with the condition of those same books: a repair ends after the work of its turn, so the turn it ended in was worked damaged. Capital and skill are today's, as before.
- No number added or changed; no switch (nothing a rule-driven house reads moved).

**Who reads the row.** The briefing's table and the HIRE gates (models and the seat), the FIRE example, and the seat's page (`c1600/server/seat_sheets.py`). No rule-driven house reads it: their hiring is `Building.staff_cap`, not touched.

**Evidence.**
- `python tools/golden.py`: unchanged on the three runs (rule city seeds 1700 and 42, the scripted run). No scorecard was run: the scorecard's runs are rule-driven, and no figure a rule-driven house reads moved.
- A probe on seed 1700, 25 turns, default scenario: `can_make` asked just before each `produce` of a mill or workshop. In the 719 calls of 1,100 where the input covered every batch, it equalled what was made, every time.
- `tests/core/test_can_make.py`, 5 tests (the fifth after the review, below): the row with tools is what `produce` then makes, and asking wears no tool; a staple works; a player-owned works; the gate passes a works that made all its tools allow, refuses one that made what bare hands make, and judges the turns before the tools came without them.

**Review.** `c16-qa`, 2026-12-27, AMBER (`docs/archive/reviews/2026-12/2026-12-27_c16-qa_core-from-play.md`): production unchanged on ten runs compared turn by turn; the gate judged past turns by today's condition, so a works just repaired was refused hands for up to three turns (79 wrong refusals beside 276 right ones over five 60-turn runs; `main` has the fault, less often). Mended the same day: the condition is read from the books of the turn before, which in the review's probe cured 69 of the 79. The other 10, with 4 that `main` has too (14 in all, against 67 on `main`), are set out in the re-check (`docs/archive/reviews/2026-12/2026-12-27_c16-qa_core-from-play-recheck.md`, AMBER on one test's list, mended): the log's first judged turn, which has no books before it; a house with two works sharing its tools; the books keeping tools to one decimal. None is about a condition. A test now holds each past turn to its own hands, tools and condition.

**Decision.** None asked.

**Open.**
- A cast run has not been made: models and the seat will be refused HIRE at works with tools that stand part idle, where before they passed. How often is not measured.
- Two works of one house share its tools; each row reads the store as if it worked first.
- `Building.staff_cap`, the rule-driven houses' own cap on hiring, counts the staple extra and not the tools. Left as it is: changing it moves the rule city.

## 2026-12-28 — The works' queue: repairs first, then the work that lacks least; a work that waits its turn is not stalled (branch `repair-queue-c`, the switch off; the words on `main`, #216)

**Question.** Daniel, playing the 1586 start (2026-12-27): his order to repair said "1 vuelta" and the repair stood open for the whole sitting. Traced on seed 1700, `cartagena_1600`, rule houses, 40 turns: 13 repairs open on turn 1; one (1 timber) is done that turn, the other 12 are all still open after turn 20 and 3 after turn 40. Casa Aguirre's workshop repair in stone (19 stone, 6 lime, 4 brick, 5 tile, 4 timber) is short 1.46 of lime at turn 40 with the money to pay; a thatch farm's repair that wants 1 timber ends on turn 21. The 25 works of turn 1 want 220 lime and 652 stone; the city sells 180 lime in the 40 turns. Equal bids share a short building material in proportion to the ask (`market.tie_share`), so a repair beside rebuilds gets a sliver, and a sliver counts as progress, so no work ever stalls out.

**Daniel's ruling (2026-12-27), two parts.** A: the order's line and the chronicle's stop promising a date. B: when a building material is short, a repair is served before a rebuild or a new building, and among works of the same kind the smallest ask first.

**Change A (on `main`, pull request #216; no rule, no number).** `agent_actions._works`: "…, 1 vuelta (220 la primera)" is now "…, 1 vuelta de obra con los materiales en mano (220 la primera)". `WorksBook.open`: "… 220 pesos en 1 vuelta." is now "… 220 pesos y 1 vuelta de obra, con los materiales en mano." The seat's pattern for the order's line takes both wordings (recorded runs carry the old one); what the seat says is unchanged. The golden run's text sizes moved; no headline figure.

**Change B, the first build (branch `repair-queue-b`; stopped).** `config.WORKS_QUEUE_ON` (True there; False gives the share in proportion exactly) and `WORKS_QUEUE_RANK` (repair 0; rebuild, new and public 1).
- A house's bid for a building material carries a lot for each of its open works: the rank, what the work lacks of the good beyond the house's store, and what the house asks for it this turn (`obras.lots`, `Casa.purchase_lots`, `BuyOrder.lots`). The lots add up to `obras.want`.
- `market.queue_share`: when an offer is too small for the equal bids, it is cut in two in proportion to what is asked with a mark and without. What a bid asks without a mark (a works' input, a player's standing order) gets the share in proportion it had. The marked part goes lot by lot: the lower rank first, then the work that lacks least, then the bid that stands first (the turn rotates who that is). The market knows ranks and sizes, nothing of buildings. Every unit of the offer is sold as before.
- The town's reserve (stage 1) sold the countryside's units in the roster's order, each house all it wanted: 84 of the 180 lime sold in the 40 turns above. For the five building materials it now follows the same queue (`Market._queue_the_reserve`).
- Inside a house the store goes to its works in the queue's order (`WorksBook._in_turn`), so what a house bought ahead of others for a repair does not go into its rebuild.
- The order's note says how a short material is handed out, by the switch. The stall rule (`WORKS_STALL_TURNS`, 6) is not touched.
- Tests: `tests/core/test_works_queue.py` (12). One test of the build before fails with the queue on and is left as it is, because it is the harm: `tests/core/test_obras.py::test_a_player_building_with_the_default_budget_comes_into_service`, its three cases on the 1586 start (below).

**Evidence, the first build.**

*The switch off is the build before.* A hash of every turn log and of every house's money and store at the end, five worlds (1586 start seeds 1700 and 7, 40 turns, and seed 11, 60 turns; 1600 start seed 1700; the default roster seed 42): the same before the change and with the switch off.

*The case above, seed 1700, 40 turns* (a probe that follows each work from the turn it opens; not kept):

| | In proportion (off) | The queue (on) |
|---|---|---|
| Casa Aguirre's repair | open at turn 40, short 1.46 lime | done on turn 5 |
| The thatch farm's repair (1 timber) | done on turn 21 | done on turn 1 |
| The 13 repairs of turn 1 still open after turn 10 / 20 / 40 | 12 / 12 / 3 | 1 / 0 / 0 |
| Rebuilds opened / done / abandoned / open, by turn 40 | 12 / 1 / 0 / 11 | 25 / 13 / 12 / 0 |
| Rebuilds done by turn 20 | 0 | 6 |
| New buildings opened / done / abandoned | 9 / 9 / 0 | 9 / 6 / 3 |
| Buildings not sound at turn 40 | 16 | 2 |
| Sound in stone / timber / thatch | 7 / 23 / 10 | 15 / 21 / 15 |
| Wall stretches built | 1 | 3 |
| Pesos sunk in abandoned works | 109 | 1,694 |
| The town | 9,561 | 9,420 |

*The scorecard* (`python tools/econ_scorecard.py --set WORKS_QUEUE_ON=False --label repair-queue-off --write` and `--label repair-queue-on --write`; six seeds, 200 turns, 1586 start, `cartagena_1600`):

| | Off (`eval_econ_repair-queue-off.md`) | On (`eval_econ_repair-queue-on.md`) |
|---|---|---|
| Unexplained money, worst turn | 0.0 | 0.0 |
| Houses failed at turn 100 | 0.17 | 0.17 |
| Houses failed at the end | 0.83 (2 / 0 / 0 / 2 / 1 / 0) | 0.17 (1 / 0 / 0 / 0 / 0 / 0) |
| Goods at a bound 10 turns running | 0.17 | 0.17 |
| Contentment from turn 50 | 0.700 | 0.704 |
| Poor / middle / high | 0.672 / 0.916 / 0.581 | 0.682 / 0.921 / 0.578 |
| Basic needs met; basic food, poor / middle / high | 0.879; 0.925 / 0.969 / 0.932 | 0.885; 0.924 / 0.965 / 0.913 |
| Households' spending ÷ what they asked | 0.305 | 0.304 |
| Hands at work ÷ room | 0.216 | 0.212 |
| Houses' share of the money | 0.891 | 0.893 |
| The town at the end | 24,865 (25,000 / 24,791 / 25,000 / 25,000 / 24,400 / 25,000) | 24,773 (25,000 / 25,000 / 23,636 / 25,000 / 25,000 / 25,000) |

*The works over those 200 turns* (the same probe, the same six seeds; a mean, each seed in brackets where it matters). The last two columns are the queue with the stall limit raised, a reading only (`WORKS_STALL_TURNS` set for the run; nothing built):

| | Off | On | On, stall 12 | On, stall 24 |
|---|---|---|---|---|
| A repair is open, turns (mean) | 4.2 | 1.3 | 1.3 | 1.3 |
| Repairs abandoned | 0 | 0 | 0 | 0 |
| Rebuilds opened | 13.0 | 24.0 | 16.0 | 13.8 |
| Rebuilds abandoned | 0 | 11.0 (12 / 9 / 11 / 12 / 12 / 10) | 3.0 | 0.8 |
| Rebuilds done by turn 40 | 7.3 (1 / 13 / 13 / 3 / 1 / 13) | 13.0 | 12.3 | 10.8 |
| Rebuilds done by turn 100 / at the end | 13 / 13 | 13 / 13 | 13 / 13 | 13 / 13 |
| A rebuild that is done was open, turns (mean) | 37.7 | 8.1 | 17.0 | 23.0 |
| New buildings opened / done / abandoned | 21.5 / 21.0 / 0 | 20.2 / 17.0 / 2.2 | 20.5 / 19.8 / 0.7 | 17.3 / 17.3 / 0 |
| Wall stretches built | 39.2 | 44.5 | 44.5 | 43.3 |
| Wall contracts failed | 2.7 | 0 | 0.2 | 0.3 |
| Contractors' wall works abandoned | 5.2 | 2.7 | 0.2 | 0.3 |
| The Governor's housing, places at the end | 24,737 | 24,719 | 24,587 | 24,254 |
| Buildings sound in stone / timber / thatch at the end | 21.3 / 33.5 / 11.0 | 16.7 / 29.7 / 15.7 | 19.5 / 33.8 / 11.7 | 20.2 / 31.7 / 11.2 |
| Pesos sunk in abandoned works | 755 | 1,504 | 928 | 387 |
| Lime / stone sold | 656 / 2,728 | 593 / 2,571 | 632 / 2,770 | 616 / 2,750 |
| Houses failed at the end | 0.83 | 0.17 | 0.50 | 0.33 |
| The town at the end | 24,865 | 24,773 | 24,737 | 24,266 |

*A player's new building after the fire* (seed 1700, the three cases of `tests/core/test_obras.py::test_a_player_building_with_the_default_budget_comes_into_service`): in proportion it comes into service on turn 26, 26 and 24 (workshop, mill, farm). With the queue it is abandoned on turn 6 in all three, and wound up. With the stall limit at 12 the workshop and the mill are abandoned on turn 12 and the farm is in service on turn 16; at 24 they are in service on turns 28, 21 and 16.

*The golden run* (1600 start, 40 turns) moves on the three runs with the queue on; the file on the side branch gives the figures.

**What the first build showed.**
- The queue does what was asked for repairs: one is open 1.3 turns, not 4.2, and after the fire all but one of the first turn's are done by turn 10.
- The scorecard shows no harm: the town, the failures, contentment, the wall and the Governor's housing are level or better.
- **The rebuilds are abandoned wholesale.** A work behind in the queue gets nothing, and a work that gets nothing for 6 turns is struck from the book. On every seed 9 to 12 rebuilds are abandoned for 13 razed buildings; each waits the 4 turns and is begun again a material cheaper. On seed 1700 seven rebuilds in stone are struck on turn 7, and five of them, begun again in timber, are struck again on turns 17 to 24 and end in thatch. The buildings still stand sooner (all 13 by turn 40 on every seed; in proportion three seeds of six had 1 to 3 by then). The price is a poorer fabric (4.7 fewer buildings in stone, 4.7 more in thatch), twice the pesos sunk, 2.2 of 20 new buildings lost with their licence fee, and a player's new building lost on turn 6.
- Part of the faster rebuilding is that abandonment itself: once the stone rebuilds are struck (turn 7 on seed 1700), the lime-burner at last gets stone (11 to 14 a turn on turns 8 to 10, where it had 0.3) and makes lime.

**Where the first build stopped.** B was built to his ruling and stopped by its own stop rule (rebuilds abandoned wholesale; the stall rule not to be changed without him). The choices put to him, as the evidence read: (1) the queue with the stall limit raised or a work that waits its turn not counted as stalled (stall 24: 0.8 rebuilds abandoned, none of the new, a player's building in service; the rebuilds take 23 turns, not 8 or 38); (2) the queue as built, accepting that the fire's ruins are rebuilt cheaper; (3) the words alone.

**Open after the first build** (the note's count is settled in C; the lime works is measured again below; the last list of this entry is the one that stands).
- The lime-burner is starved by the works it serves. Lime takes 2 stone, and the Calera's bid for stone shares the quarry's offer in proportion with every stone work: on seed 1700 it buys 0.4 to 0.7 of stone a turn on turns 6 to 12 and makes 4 lime on some turns and none on others (132 in 40 turns; 175 with the queue). With the queue its bid keeps that share in the market and loses the reserve's roster luck (it made no lime in turns 1 to 7). A works' input ahead of the works that want its output was not in the ruling and is not built.
- `agent_actions`' line for FOUND still says "en N vueltas" for the new building's work; not in the ruling, left.
- The note to an order still counts every other open work's want of the short material; with the queue a repair waits only for the repairs that lack less.
- The size in the queue is what the work lacks, so a work nearly done passes a small one just begun. No other measure was tried.

**Daniel's second ruling (2026-12-28).** "Go ahead with small repairs first, waiting not counted as stalled."

**Change C, the second build (branch `repair-queue-c`).** The queue of B, and a work that waits its turn in it is not struck.
- *The definition, in one place* (`market.queue_waits`): in one handing out of a short material, a lot waited when it asked for units, got fewer than it asked, and lots that stand ahead of it in the queue (the lower rank, then the smaller size, then the bid that stands first) took units of that same offer. Each lot carries its work's number as a tag (`obras.lots`), which the market hands back and does not read: `Market.queue_waited` is the set of works that waited in this turn's clearing, at the town's reserve or in the wholesale matching.
- `WorksBook.advance`: a turn with nothing drawn and no turn of work paid, in which the work waited, adds one to the work's `waiting` and does not count toward `WORKS_STALL_TURNS` (6). A unit drawn or a turn of work paid sets `waiting` back to nothing. The work is struck when the turns since it last moved, less the turns it waited, reach 6.
- *What still counts as stalled, exactly as before:* a work whose house does not ask (no cash, so `obras.want` is nothing; bankrupt, struck at once; a bid under the seller's price, which is never in the handing out); a work short of a material nobody offered that turn (nothing was handed out, so nobody stood ahead); the work at the head of the queue that gets part or nothing.
- *The outer bound:* `config.WORKS_QUEUE_WAIT_TURNS`, 52 (a year of the market's weeks, E13). A work that has waited that many turns in a row is struck as a stalled work is (`_abandon`, "stalled"): what it drew stays sunk (the makers were paid for it when it was bought, the labour went to the construction stratum when it was done), no peso moves at the strike, a founded building's licence fee stays in the Real Caja, a player's new building is wound up and what is left in its house goes back to him, and the building takes no new work for `WORKS_ABANDON_COOLDOWN_TURNS`. The longest wait in a row measured was 47 turns (twelve seeds, 200 turns), so the bound struck nothing in any run below. Without a bound a stream of repairs can hold a rebuild's material for ever, and a rule house has one work open at a time.
- The line of a work struck names the turns it stood: "N vueltas sin avanzar", N being 6 where nothing waited (as before) and more where it did. The same template; the seat's guard passes.
- The order's note and the briefing's count the works that stand ahead of the new work in the queue for the short material (a lower rank, or the same rank and no more of it to come than the new work asks), not every other open work (`agent_actions.materials_queue`, which now takes the kind of work). The sentence is the same; only the number differs, and only with the switch on. Where nobody stands ahead there is no note.
- Tests: `tests/core/test_works_queue.py`, 25 (13 new). The definition: `test_a_lot_waits_when_it_asked_got_less_and_lots_ahead_took_the_offer`. In the book: `test_a_work_that_waits_its_turn_is_not_struck_and_one_that_nobody_serves_is`, `test_a_work_whose_house_does_not_ask_still_counts_as_stalled` (no cash; bankrupt), `test_turns_of_waiting_and_turns_of_nothing_are_counted_apart`, `test_no_work_waits_for_ever_and_no_money_moves_when_it_is_struck`, `test_with_the_switch_off_nothing_waits_and_the_stall_rule_is_todays`. In the city: `test_after_the_fire_no_rebuild_is_abandoned_for_waiting`, `test_a_run_saved_with_works_waiting_runs_on_the_same`, `test_a_players_new_building_after_the_fire_comes_into_service_with_the_queue_on` (three cases), `test_with_the_switch_off_a_city_after_the_fire_knows_nothing_of_the_queue`, `test_the_orders_note_counts_the_works_that_stand_ahead`. One assertion of the first build changed: a lot has four parts now (the tag).
- **`config.WORKS_QUEUE_ON` is False on this branch** (the stop rule, below).

**Evidence, the second build.**

*The switch off is `main`.* The hash of every turn log and of every house's money and store at the end, five worlds (1586 start seeds 1700 and 7, 40 turns, and seed 11, 60 turns; 1600 start seed 1700; the default roster seed 42): `main` at `0f84594` and this branch with the switch off give the same five. The golden file is `main`'s and `tools/golden.py` says unchanged. The scorecard with the switch off equals the first build's off to the last figure.

*The case, seed 1700, 40 turns* (a probe that follows each work from the turn it opens; not kept; its off column gives the first build's off column again):

| | In proportion (off) | The queue as first built | The queue, waiting not stalled |
|---|---|---|---|
| Casa Aguirre's repair | open at turn 40, short 1.46 lime | done on turn 5 | done on turn 5 |
| The thatch farm's repair (1 timber) | done on turn 21 | done on turn 1 | done on turn 1 |
| The 13 repairs of turn 1 still open after turn 10 / 20 / 40 | 12 / 12 / 3 | 1 / 0 / 0 | 1 / 0 / 0 |
| Rebuilds opened / done / abandoned / open, by turn 40 | 12 / 1 / 0 / 11 | 25 / 13 / 12 / 0 | 13 / 13 / 0 / 0 |
| Rebuilds done by turn 20 | 0 | 6 | 4 |
| New buildings opened / done / abandoned | 9 / 9 / 0 | 9 / 6 / 3 | 8 / 7 / 0 (one open) |
| Buildings not sound at turn 40 | 16 | 2 | 0 |
| Sound in stone / timber / thatch | 7 / 23 / 10 | 15 / 21 / 15 | 22 / 21 / 11 |
| Wall stretches built | 1 | 3 | 1 |
| Pesos sunk in abandoned works | 109 | 1,694 | 0 |
| Lime made | 132 | 175 | 245 |
| The longest a work waited in a row, turns | | | 14 |
| The town | 9,561 | 9,420 | 9,281 |

*The scorecard* (`python tools/econ_scorecard.py --set WORKS_QUEUE_ON=False --label repair-wait-off --write` and `--set WORKS_QUEUE_ON=True --label repair-wait-on --write`; six seeds, 200 turns, 1586 start, `cartagena_1600`; commit `b35429b`):

| | Off (`eval_econ_repair-wait-off.md`) | On, waiting not stalled (`eval_econ_repair-wait-on.md`) |
|---|---|---|
| Unexplained money, worst turn | 0.0 | 0.0 |
| Houses failed at turn 100 | 0.17 | 0.00 |
| Houses failed at the end | 0.83 (2 / 0 / 0 / 2 / 1 / 0) | 0.50 (0 / 0 / 0 / 2 / 1 / 0) |
| Goods at a bound 10 turns running | 0.17 | 0.33 (grain, two seeds) |
| Contentment from turn 50 | 0.700 | 0.706 |
| Poor / middle / high | 0.672 / 0.916 / 0.581 | 0.679 / 0.925 / 0.583 |
| Basic needs met; basic food, poor / middle / high | 0.879; 0.925 / 0.969 / 0.932 | 0.888; 0.931 / 0.974 / 0.930 |
| Households' spending ÷ what they asked | 0.305 | 0.308 |
| Hands at work ÷ room | 0.216 | 0.232 |
| Houses' share of the money | 0.891 | 0.892 |
| **The town at the end** | **24,865** (25,000 / 24,791 / 25,000 / 25,000 / 24,400 / 25,000) | **23,606** (25,000 / 22,004 / 23,263 / 22,357 / 25,000 / 24,015) |

*The works over those 200 turns* (the same probe and seeds; a mean, each seed in brackets where it matters; the middle column is the first build's, from above):

| | Off | The queue as first built | The queue, waiting not stalled |
|---|---|---|---|
| A repair is open, turns (mean) | 4.2 | 1.3 | 1.3 |
| Repairs abandoned | 0 | 0 | 0 |
| Rebuilds opened | 13.0 | 24.0 | 13.0 |
| Rebuilds abandoned | 0 | 11.0 | 0 |
| Rebuilds done by turn 20 | 0.5 | | 4.8 |
| Rebuilds done by turn 40 | 7.3 (1 / 13 / 13 / 3 / 1 / 13) | 13.0 | 10.8 (13 / 13 / 13 / 7 / 6 / 13) |
| Rebuilds done by turn 100 / at the end | 13 / 13 | 13 / 13 | 12.7 / 13 (seed 99: 11 by turn 100) |
| A rebuild that is done was open, turns (mean; the longest) | 37.7; 66 | 8.1 | 28.5 (21.7 / 17.3 / 19.8 / 35.3 / 54.9 / 22.1); 139 |
| The longest a work waited in a row, turns | | | 14 / 14 / 21 / 26 / 47 / 19 |
| New buildings opened / done / abandoned | 21.5 / 21.0 / 0 | 20.2 / 17.0 / 2.2 | 19.5 / 19.3 / 0 |
| Wall stretches built | 39.2 | 44.5 | 42.5 |
| Wall contracts failed | 2.7 | 0 | 0.3 |
| The Governor's housing, places at the end | 24,737 | 24,719 | 23,592 (25,170 / 21,884 / 23,248 / 22,278 / 25,129 / 23,845) |
| Buildings sound in stone / timber / thatch at the end | 21.3 / 33.5 / 11.0 | 16.7 / 29.7 / 15.7 | 20.2 / 32.3 / 11.2 |
| Pesos sunk in abandoned works | 755 | 1,504 | 569 (0 / 0 / 70 / 838 / 2,394 / 114; all of it in the wall) |
| The Crown's own wall works struck as stalled | 2.5 (0 / 3 / 10 / 0 / 1 / 1) | | 6.0 (0 / 0 / 1 / 7 / 26 / 2) |
| Lime made / the stone its makers bought | 1,064 / 1,283 | | 1,160 / 1,473 |
| Houses failed at the end | 0.83 | 0.17 | 0.50 |
| The town at the end | 24,865 | 24,773 | 23,606 |

*The town on the way* (mean of the six seeds; the difference seed by seed in brackets):

| Turn | Off | On | |
|---|---|---|---|
| 40 | 10,248 | 9,574 | -6.6% (-280 / -1,346 / -1,288 / -448 / -817 / +137) |
| 100 | 17,202 | 16,713 | -2.8% (+665 / -813 / -1,161 / -1,076 / -298 / -255) |
| 200 | 24,865 | 23,606 | -5.1% (0 / -2,787 / -1,737 / -2,643 / +600 / -985) |

Six more seeds, outside the scorecard (1, 2, 3, 5, 8, 13), the same reading: turn 40, 10,392 against 10,051 (-3.3%); turn 100, 17,438 against 17,221 (-1.2%); turn 200, 24,247 (21,657 to 25,000) against 23,664 (19,688 to 25,000), -2.4%, the difference seed by seed -600 / 0 / -4,137 / +3,343 / 0 / -2,104; houses failed 1.0 against 1.17. The town stops at 25,000 (`GROWTH_POP_CAP`), which four of the six scorecard seeds reach with the switch off, so the off spread at the end is squeezed.

*Where the town's difference comes from, as far as it was traced* (seed 42 and seed 7, the first 50 turns): the town grows as the Governor's housing does, and his housing waits on timber and brick from the royal depot, which buys only what the makers have left unsold, with a twentieth of the treasury a turn. With the queue on the houses' works take their materials sooner and finish; the depot bought 161 brick against 224 and 129 timber against 157 (seed 42), the treasury stood at 886 on average against 1,171, trade was worth 243,000 pesos against 259,000, and 891 places of housing were built against 2,607. Later it comes and goes: on seed 42 the queue was 1,100 places ahead at turn 150 and 2,760 behind at turn 200. Why trade is smaller in those first turns was not traced to its root.

*The lime works* (the first build found it starved of stone; reported only, nothing changed). Seed 1700, lime made in turns 1 to 10 / 11 to 20 / 21 to 40: off 20 / 20 / 92, on 8 / 52 / 185. The Calera bought 0.2 to 0.5 of stone a turn in turns 1 to 7 with the queue (no lime before turn 8), 1 to 1.5 in turns 8 to 12, then 2.5 to 22 to turn 32; with it off 0.1 to 0.8 a turn from turn 6 to turn 28, but for 4.9 on turn 15. Lime made by turn 40, six seeds: off 140 (132 / 236 / 167 / 122 / 28 / 157), on 168 (245 / 191 / 142 / 98 / 112 / 219); by turn 200, 1,064 against 1,160. The stone its makers bought over 200 turns: 1,283 against 1,473. So with nothing abandoned the queue still makes more lime than the share in proportion over the six seeds together (on three of the six by turn 40, on four by turn 200), and the speed of the first build did not rest on the abandonments alone; but the Calera is starved in the first ten turns either way, and worse with the queue (its bid for stone carries no mark and keeps a share in proportion of an offer the works ahead of it are fighting for).

*A player's new building after the fire* (seed 1700, the three 1586 cases of `test_a_player_building_with_the_default_budget_comes_into_service`, not changed): they pass with the switch off (the default) and with it on. The same three with the switch forced on are in `test_works_queue.py`.

*The golden run*: not moved (the switch is off). With it on 233 figures move, on the rule city of seed 1700: contentment 0.821 to 0.845, the households' money 10,379 to 11,309, the houses' 109,004 to 110,777, and the sizes of the log.

**What it shows.**
- The ruling does what it was made for. Repairs are open 1.3 turns, not 4.2. No rebuild, no new building and no repair is abandoned on any of twelve seeds; the first build abandoned 11 rebuilds a seed. The fabric is as good as with the switch off (20.2 buildings in stone against 21.3), where the first build's was poorer (16.7). Less is sunk than today (569 pesos against 755). A rebuild is open 28.5 turns against 37.7. A player's new building comes into service.
- The wall does better (42.5 stretches against 39.2, 0.3 contracts failed against 2.7), fewer houses fail, contentment and hands at work are a little up.
- **The town is smaller.** 23,606 against 24,865 at turn 200 (-5.1%), three seeds of six below every seed with the switch off, and the Governor's housing with it (23,592 places against 24,737). It is behind from turn 40 (-6.6%) and closer at turn 100 (-2.8%). The six further seeds say the same thing more faintly (-2.4% at the end, inside their own spread). The Governor's housing is not stalled: it is built later. This is the first build's trade again from the other side: there the houses' works were struck and the town kept its pace; here they finish and his housing waits for the brick and timber.
- The Crown's own works on the wall are struck more often on two seeds (26 on seed 99, 7 on seed 11; fewer on seeds 7 and 42). The Crown does not bid in the market, so its works have no place in the queue and never wait: they are short for 6 turns and struck, as before. All the pesos sunk with the switch on are these and two contracts; with it off they are mostly contracts that ran past their date.
- Some rebuilds wait very long where lime is scarcest: on seed 99 five stone rebuilds were open 62 to 139 turns (66 at the worst with the switch off), each asking every turn. All finished; a rule house opens nothing else meanwhile.

**Review.** None yet: the switch is off and nothing is proposed that changes a run.

**Decision.** Stopped a second time by the stop rule, for Daniel: the scorecard's town is smaller beyond the six seeds' own spread. The work is whole on `repair-queue-c` with `WORKS_QUEUE_ON` False, so the branch runs as `main` does. His choices, as the evidence reads: (1) turn it on as built and accept a town about 3 to 5% later for repairs in a turn and no ruin rebuilt cheaper; (2) first give the Governor's housing its place (the depot buys before the works, or the housing's materials stand in the queue with a rank), then measure again; (3) leave it off.

**Open.**
- Turning the switch on moves the golden run, and one test of the build before must then be decided: `tests/core/test_obras.py::test_save_mid_work_load_and_run_on_equals_straight` makes a work stall by a house whose works can never draw what it buys; with the queue that house's work waits its turn behind the others, so nothing is abandoned within the test's 12 turns and its last-but-one line fails. The save and load it is about hold (`test_a_run_saved_with_works_waiting_runs_on_the_same`).
- The lime works: a works' input for a material the queue is short of, served ahead of the works that want its output (or a floor under its share), would let the Calera burn from turn 1. Recommended as the next thing to measure; not built, and it moves the run with the switch on only if it is tied to it.
- The Crown's own wall works and the queue: whether they should stand in it was not asked and is not built.
- The bound of 52 turns struck nothing in any run; what a lower one would do to seed 99's long rebuilds was not measured.
- `agent_actions`' line for FOUND still says "en N vueltas" for the new building's work; not in the ruling, left.
- The size in the queue is what the work lacks, so a work nearly done passes a small one just begun. No other measure was tried.
- The note's count takes each other work's whole want of the material, not what it lacks beyond its own store (as before), and counts a work of the same rank and size as ahead (they take turns).
- A cast run with the switch on has not been made.
