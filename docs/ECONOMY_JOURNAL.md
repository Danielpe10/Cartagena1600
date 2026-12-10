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
- **Review.** The QA note (`docs/reviews/`) and what it found.
- **Decision.** Daniel's ruling, or what waits for him.
- **Open.** What the evidence shows that is not yet fixed.

The scorecard measures the targets of `WORKSTREAM_ECONOMY_REVIEW.md` §5 on the `cartagena_1600` scenario, from the 1586 start, over 200 turns, on seeds 1700, 42, 7, 11, 99 and 123. Two cautions about the numbers:
- Rule-only runs: free, no model.
- One seed is one story; read the six together.

## Scoreboard

Each column is one scorecard. Its file is named in the header.

| Measure (target) | `main` b47e923 (`eval_econ_main-b47e923.md`) | PR #58 22d75db (`eval_econ_pr58-22d75db.md`) | Class purses (`eval_econ_class-purses.md`) |
|---|---|---|---|
| Unexplained money, worst turn (< 1.0) | 0.0 | 0.0 | 0.0 |
| Houses failed at turn 100 (≈ ≤ 4) | 0 | 0 | 0.5 |
| Houses failed at turn 200, six seeds | 25 | 31 | 18 |
| Goods at a bound 10 turns running (≤ 3) | 0 | 0.17 | 0 |
| Contentment from turn 50 (≥ 0.55) | 0.687 | 0.775 | 0.701 * |
| Poor / middle / high | 0.709 / 0.679 / 0.584 | 0.803 / 0.769 / 0.624 | 0.716 / 0.693 / 0.619 * |
| Households' spending ÷ what they asked (≥ 0.6) | 0.343 | 0.323 | 0.333 |
| Hands at work ÷ room (≥ 0.6) | 0.460 | 0.441 | 0.467 |
| Houses' share of the money | 0.940 | 0.943 | 0.931 |
| Bread / fresh fish / flour / grain basket | 0.33 / 0.54 / 0.60 / 0.81 | 0.44 / 0.88 / 0.82 / 0.84 | 0.46 / 0.83 / 0.75 / 0.75 |

\* With class purses, contentment is what each class bought with its own purse. Before, it was the town's purchases shared among the classes by their baskets. The two are not the same measure: the class-purses figure is the stricter one, and the honest one.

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

**Review.** `reviews/2026-12-09_c16-qa_economy-demand-review.md` was AMBER: six findings, all fixed. The re-check (`…-recheck.md`) was AMBER again: the review's §9-§11 figures had been measured on an earlier commit, and two switches had no tests. These were fixed in 22d75db.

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
- Tests: `tests/test_class_purses.py`, five tests:
  - an empty purse buys nothing;
  - the poor do not pay for chocolate;
  - a short offer is shared within purses;
  - contentment is what each class got;
  - money balances in a rule run.
- Four tests changed:
  - The E20 contentment tests now clear the classes' purchases. They test the pooled reckoning, which is still used when `CLASS_PURSES` is off.
  - The guild test now has both members ask the floor each turn, as a member keeping it does. Before, it passed with sharing removed (QA finding 1).
  - In `tests/test_substitution.py`, the contentment test clears the class credit too, and the after-the-luxuries test gives the high class the purse and both goods.

**Open.**
- Half a house a seed fails before turn 100 (none on `main` or PR #58): La Casa Flamenca (turn 78 on seed 42, 80 on seed 7) and El Armador Criollo (turn 65 on seed 123), export merchants that sell nothing to the town. With purses off, Flamenca recovers. Why: not yet traced (QA, finding "early failures").
- **The middle class's money sits unspent** (QA finding 4). With purses on, the middle purse peaks at 7,000 to 28,000 between turns 30 and 150 on every seed (about 1,300 to 2,700 with purses off); on seed 7 it holds 23,659 at turn 200, about 10% of the money. The goods it wants are short (bread: 3.7 bought of 24.3 wanted). The cure is supply (licences), and money that waits for goods is idle money.
- The high class is the least content (0.62): its luxuries are not made in the 1586 scenario.
- Bread's basket is 0.46 for the town, and about 0.26 to 0.30 for the poor (seeds 1700 and 42, turns 150 to 200).
- Clothing demand swings from 9 to 61 a turn in the guild test's run, on both the pooled and the class purses. Not traced.

### 2026-12-09 — QA on the class purses: AMBER, fixed (branch `class-purses`)

**Review.** `reviews/2026-12-09_c16-qa_class-purses.md`. The claims held in 24 runs: four rosters, both starts, three eras, purses on and off, a player, a save and load. Unexplained money stayed 0.0 and no purse went below 0. Seven findings:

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

**Change** (commit b93fbd7).
- **The order.** `FOUND <the building's own name> [thatch|timber|stone]`, for example `FOUND panadería`. It is in `agent_actions.VERBS` (46 verbs) and the ontology, is read from words and from a typed order, and passes the same gates for every house.
- **The gates.**
  - Legality: licences are on, the trade belongs to the era, and the house's favour with the Governor is at least `GOV_RULE_FAVOUR_LICENCE` (60, from gifts).
  - Standing: a live house that runs buildings of its own.
  - Rate: `FOUND_MAX_OPEN` (1) new building under way per house.
  - Means: cash for the licence and the first turn of the work.
- **The money.** The licence costs `LICENCE_FEE_MULT` (1.0) × the building's work at base prices, the figure a player's new building is charged for its work. It goes at once from the house to the Real Caja (the Governor's treasury), inside the city, and is not returned if the work is abandoned.
- **The building.** It is a work of the works book (`obras.py`, kind "new"): the house buys its materials and pays its labour, and it serves when the work is done. It carries its own licence (`building.licence`). The buildings a world starts with hold theirs.
- **The briefing.** A house that could pass the gates is offered at most `FOUND_OFFER_MAX` (3) trades, its own chains first and then the dearest goods. A house with the cash and not the favour gets one line saying what the Governor asks.
- **Rule houses** (ruling A3) found through the same gates: `agent_actions.rule_house_founds`, called from `obras.rule_turn`. When a good has averaged `RULE_FOUND_PRICE_MULT` (1.5) × its base over `RULE_FOUND_TURNS` (6) turns, the richest house that can carry it gives the Governor what his favour asks and founds the works that make it; one founding a turn, and no second founding of a trade within `RULE_FOUND_COOLDOWN` (12) turns. **It is off** (`config.RULE_FOUND_ON = False`): see the evidence.
- **Off switches.** `config.LICENCES_ON = False` refuses every licence. With `RULE_FOUND_ON` off, a rule-only run is the run of `main` b4cedcf: the golden run is unchanged.

**Evidence.** All runs: `cartagena_1600`, 1586 start, seeds 1700, 42, 7, 11, 99 and 123, rule-only.

1. *Entry works, in the test case of review §6.* `python tools/staples_probe.py --baker 3.5 --turns 100`, then the same with `--found 10`. With `--found`, at turn 10 the richest house that bakes no bread gives the Governor what his favour asks and orders `FOUND panadería`, from its own cash and through the gates. Means over the six seeds:

| The one baker asks 3.5× base, 100 turns | No entry | A second bakery by licence at turn 10 |
|---|---|---|
| The baker's cash at the end | 40,784 | 6,818 |
| Bread's price at the end | 43.74 | 9.35 |
| Bread's basket got | 0.52 | 0.69 |
| Flour's basket got / flour's price | 0.45 / 2.82 | 0.21 / 4.78 |
| Population at the end | 11,844 | 14,464 |
| Contentment | 0.581 | 0.613 |
| Houses failed, a seed | 0.83 | 0.33 |

   The second bakery came into service between turns 17 and 24 (the work is two turns; the rest is waiting for materials). It baked 2,892 to 4,898 loaves, and no founder failed: they ended with 15,157 to 31,338 pesos. Flour is now the limit: the two bakeries bid for the same mill's flour.

2. *With the rule off, nothing moves.* `python tools/econ_scorecard.py --label licences-found --write` (`scriptoutputs/eval_econ_licences-found.md`) is the class-purses scorecard figure for figure: 18 houses failed, contentment 0.701, unexplained money 0.

3. *The first cut of the rule houses' founding makes the city worse.* `python tools/econ_scorecard.py --set RULE_FOUND_ON=True --label licences-rule-found-on --write` (`scriptoutputs/eval_econ_licences-rule-found-on.md`):

| Six seeds × 200 turns | Rule off | Rule on |
|---|---|---|
| Houses failed at the end | 18 | 42 |
| Houses failed at turn 100 | 3 | 9 |
| Contentment from turn 50 | 0.701 | 0.694 |
| Hands at work ÷ room | 0.467 | 0.355 |
| Houses' share of the city's money | 0.931 | 0.781 |
| Population at the end, mean | 25,000 | 21,874 |
| Bread / flour basket | 0.46 / 0.75 | 0.64 / 0.56 |
| Unexplained money | 0 | 0 |

   Bread is better fed and almost everything else is worse. On seed 1700 with the rule on, the only foundings in 120 turns were three smithies (turns 7, 60 and 94): tools are the dearest good after the fire. The first of those founders, Minas del Chocó, is among that seed's seven failed houses. Why is not traced; see Open.

4. *Tests.* `tests/test_licences.py`, 15 tests (one slow): the order's shape in words and typed; no licence without favour, and nothing paid; the threshold is the rule Governor's; the fee equals the work's cost and reaches the Real Caja with no money made or lost; means and rate; a dry run changes nothing; the off switch; a trade outside the era; the founded bakery comes into service and bakes, with no unexplained money over 25 turns; a save carries the licence and the work; the briefing offers only what would pass; the rule founds what is dear, gives first, respects the cooldown, founds nothing it cannot carry, and is off by default. Full suite: 568 passed. Ruff clean. Ontology check clean.

**Review.** Not yet reviewed by `c16-qa`.

**Decision.** For Daniel: whether rule houses found at all before the rule is tuned (it stays off until then).

**Open.**
- **Why the rule's foundings fail houses** (evidence 3). To check, in this order: the founder's cash after the licence, the gift and the work (the rule keeps `RULE_WORKS_CASH_TURNS` turns of running costs, which counts no inputs: the ransom's working cash had the same fault, `PROLOGUE_1585.md` §9); the licence fees and gifts leaving the houses for the Real Caja and the high class (houses' share of money 0.93 → 0.78); a new works drawing hands and inputs from the old ones (hands ÷ room 0.47 → 0.36); smithies founded on a price that is dear only while the city rebuilds.
- **A model Governor has no say yet.** The favour threshold decides, whoever plays the Governor. His own grant or refusal needs a request on his docket.
- **Revocation.** The Governor's `REVOKE` still takes only the three old licences (trade, industry, farm). A building's licence revoked, and the building passing to the Crown, is not built.
- **The player** opens a building as before, without a licence or the favour; ruling E38 says the player pays the same.
- **A gift for a licence also earns the old trade licence.** A rule Governor gives a trade licence to any house at favour 60 (`rule_governor`), so a house that gives for a FOUND receives one too.
- **The old three licences** (`Casa.licenses`) are now only categories: a founded building adds its category to the house.
- **The briefing's budget** was not re-measured with FOUND lines; the worst-case briefing test passes.
