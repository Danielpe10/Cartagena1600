# Economy scorecard: needs-n4

2026-12-21 · commit `bc7d47a` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 1 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.67 | 1 / 0 / 1 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.655 | 0.662 / 0.66 / 0.648 / 0.658 / 0.657 / 0.647 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.277 | 0.29 / 0.267 / 0.28 / 0.286 / 0.263 / 0.275 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.414 | 0.461 / 0.402 / 0.335 / 0.418 / 0.439 / 0.428 |
| Houses' share of the city's money | (circulation, review §10) | 0.892 | 0.89 / 0.855 / 0.915 / 0.908 / 0.873 / 0.91 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.642, middle 0.848, high 0.517

**Needs (N3), turn 50 on:** basic needs met over the people 0.781; basic food met, poor / middle / high: 0.571 / 0.741 / 0.606

**Staples' baskets got:** grain 0.56, flour 0.79, bread 0.45, fresh_fish 0.49, salted_fish 0.63

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: Saladero El Ancla; 42: none; 7: Saladero El Ancla; 11: Saladero El Ancla; 99: none; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
