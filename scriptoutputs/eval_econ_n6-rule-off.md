# Economy scorecard: n6-rule-off

2026-12-21 · commit `8cf548f` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 0.33 | 1 / 0 / 0 / 0 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.694 | 0.704 / 0.697 / 0.704 / 0.693 / 0.689 / 0.679 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.364 | 0.375 / 0.358 / 0.352 / 0.378 / 0.363 / 0.358 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.323 | 0.336 / 0.319 / 0.377 / 0.302 / 0.334 / 0.271 |
| Houses' share of the city's money | (circulation, review §10) | 0.860 | 0.842 / 0.865 / 0.882 / 0.852 / 0.855 / 0.866 |
| Population at the end |  | 21648 | 19532 / 22896 / 22896 / 20649 / 23263 / 20649 |

**Contentment by class (turn 50 on):** poor 0.716, middle 0.569, high 0.701

**Staples' baskets got:** grain 0.68, flour 0.70, bread 0.50, fresh_fish 0.83, salted_fish 0.90

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: La Compañía Sevillana; 42: none; 7: none; 11: none; 99: none; 123: La Casa Flamenca

**Set for these runs:** `NEEDS_DEMAND=False`
