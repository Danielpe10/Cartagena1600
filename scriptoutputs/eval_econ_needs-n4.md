# Economy scorecard: needs-n4

2026-12-21 · commit `7e541f1` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.50 | 0 / 0 / 0 / 1 / 1 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.657 | 0.652 / 0.655 / 0.655 / 0.661 / 0.656 / 0.662 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.277 | 0.283 / 0.288 / 0.276 / 0.278 / 0.261 / 0.274 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.426 | 0.433 / 0.444 / 0.413 / 0.408 / 0.426 / 0.431 |
| Houses' share of the city's money | (circulation, review §10) | 0.893 | 0.903 / 0.858 / 0.913 / 0.898 / 0.884 / 0.901 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.639, middle 0.858, high 0.524

**Needs (N3), turn 50 on:** basic needs met over the people 0.785; basic food met, poor / middle / high: 0.586 / 0.775 / 0.629

**Staples' baskets got:** grain 0.56, flour 0.79, bread 0.45, fresh_fish 0.44, salted_fish 0.84

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: none; 42: none; 7: none; 11: Saladero El Ancla; 99: Saladero El Ancla; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
