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
