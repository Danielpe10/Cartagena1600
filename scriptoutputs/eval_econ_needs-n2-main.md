# Economy scorecard: needs-n2-main

2026-12-21 · commit `218e0a4` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 1 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.83 | 1 / 1 / 1 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.654 | 0.649 / 0.651 / 0.675 / 0.642 / 0.653 / 0.652 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.307 | 0.313 / 0.32 / 0.303 / 0.299 / 0.31 / 0.296 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.362 | 0.364 / 0.299 / 0.41 / 0.381 / 0.321 / 0.396 |
| Houses' share of the city's money | (circulation, review §10) | 0.816 | 0.809 / 0.803 / 0.826 / 0.84 / 0.793 / 0.823 |
| Population at the end |  | 21134 | 19377 / 19377 / 24595 / 20486 / 21486 / 21486 |

**Contentment by class (turn 50 on):** poor 0.695, middle 0.512, high 0.627

**Staples' baskets got:** grain 0.54, flour 0.82, bread 0.46, fresh_fish 0.47, salted_fish 0.67

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: Saladero El Ancla; 42: Saladero El Ancla; 7: Saladero El Ancla; 11: Saladero El Ancla; 99: none; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
