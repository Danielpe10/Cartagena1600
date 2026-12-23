# Economy scorecard: idle-1600-off

2026-12-22 · commit `33fe574` · scenario `cartagena_1600`, 1600 start, 150 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py --seeds 1700,42,7,11,99,123 --turns 150`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 1 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.697 | 0.699 / 0.71 / 0.69 / 0.688 / 0.697 / 0.7 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.481 | 0.472 / 0.486 / 0.482 / 0.491 / 0.501 / 0.456 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.311 | 0.314 / 0.285 / 0.317 / 0.319 / 0.332 / 0.297 |
| Houses' share of the city's money | (circulation, review §10) | 0.952 | 0.954 / 0.951 / 0.947 / 0.957 / 0.954 / 0.948 |
| Population at the end |  | 22034 | 23825 / 17477 / 23449 / 23263 / 22357 / 21830 |

**Contentment by class (turn 50 on):** poor 0.634, middle 0.815, high 0.651

**Needs (N3), turn 50 on:** basic needs met over the people 0.843; basic food met, poor / middle / high: 0.927 / 0.963 / 0.941

**Staples' baskets got:** grain 0.07, flour 0.55, bread 0.26, fresh_fish 0.32, salted_fish 0.90

**Goods held at a bound:** 1700: grain; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Set for these runs:** `RULE_FOUND_ON=False`

