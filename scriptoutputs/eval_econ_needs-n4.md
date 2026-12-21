# Economy scorecard: needs-n4

2026-12-21 · commit `bef1d7b` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 0.83 | 1 / 1 / 1 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.676 | 0.691 / 0.69 / 0.659 / 0.678 / 0.678 / 0.661 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.392 | 0.414 / 0.395 / 0.366 / 0.361 / 0.425 / 0.389 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.397 | 0.4 / 0.411 / 0.363 / 0.419 / 0.44 / 0.352 |
| Houses' share of the city's money | (circulation, review §10) | 0.956 | 0.954 / 0.952 / 0.957 / 0.955 / 0.955 / 0.962 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.643, middle 0.790, high 0.558

**Needs (N3), turn 50 on:** basic needs met over the people 0.777; basic food met, poor / middle / high: 0.567 / 0.701 / 0.599

**Staples' baskets got:** grain 0.56, flour 0.82, bread 0.45, fresh_fish 0.49, salted_fish 0.67

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: Saladero El Ancla; 42: Saladero El Ancla; 7: Saladero El Ancla; 11: Saladero El Ancla; 99: none; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
