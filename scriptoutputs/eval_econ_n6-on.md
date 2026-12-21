# Economy scorecard: n6-on

2026-12-21 · commit `7bc5cfe` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.33 | 0 / 0 / 1 / 0 / 1 / 0 |
| Houses failed at the end |  | 0.33 | 0 / 0 / 1 / 0 / 1 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.618 | 0.627 / 0.623 / 0.604 / 0.631 / 0.595 / 0.63 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.280 | 0.283 / 0.279 / 0.28 / 0.284 / 0.27 / 0.282 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.434 | 0.442 / 0.432 / 0.4 / 0.459 / 0.431 / 0.439 |
| Houses' share of the city's money | (circulation, review §10) | 0.889 | 0.889 / 0.855 / 0.905 / 0.874 / 0.909 / 0.902 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.602, middle 0.816, high 0.485

**Needs (N3), turn 50 on:** basic needs met over the people 0.730; basic food met, poor / middle / high: 0.553 / 0.742 / 0.597

**Staples' baskets got:** grain 0.57, flour 0.82, bread 0.40, fresh_fish 0.47, salted_fish 0.69

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: none; 42: none; 7: Saladero El Ancla; 11: none; 99: Saladero El Ancla; 123: none

**Set for these runs:** `NEEDS_DEMAND=True`
