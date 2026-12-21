# Economy scorecard: needs-n3

2026-12-21 · commit `218e0a4` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 0.67 | 0 / 1 / 1 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.33 | 0 / 0 / 0 / 1 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.669 | 0.677 / 0.675 / 0.653 / 0.665 / 0.665 / 0.676 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.287 | 0.291 / 0.284 / 0.282 / 0.286 / 0.279 / 0.301 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.376 | 0.41 / 0.346 / 0.367 / 0.399 / 0.37 / 0.366 |
| Houses' share of the city's money | (circulation, review §10) | 0.821 | 0.818 / 0.799 / 0.854 / 0.811 / 0.805 / 0.836 |
| Population at the end |  | 21718 | 21559 / 21185 / 21725 / 22605 / 22232 / 21005 |

**Contentment by class (turn 50 on):** poor 0.661, middle 0.850, high 0.531

**Needs (N3), turn 50 on:** basic needs met over the people 0.675; basic food met, poor / middle / high: 0.606 / 0.780 / 0.638

**Staples' baskets got:** grain 0.55, flour 0.81, bread 0.45, fresh_fish 0.45, salted_fish 0.74

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: salted_fish; 99: livestock; 123: none

**Houses failed:** 1700: none; 42: Saladero El Ancla; 7: Saladero El Ancla; 11: Saladero El Ancla; 99: none; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
