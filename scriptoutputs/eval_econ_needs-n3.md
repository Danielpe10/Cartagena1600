# Economy scorecard: needs-n3

2026-12-21 · commit `961f111` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 0.83 | 1 / 1 / 1 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.668 | 0.67 / 0.669 / 0.672 / 0.663 / 0.666 / 0.666 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.291 | 0.304 / 0.275 / 0.305 / 0.291 / 0.279 / 0.291 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.342 | 0.409 / 0.324 / 0.307 / 0.312 / 0.349 / 0.35 |
| Houses' share of the city's money | (circulation, review §10) | 0.830 | 0.82 / 0.799 / 0.843 / 0.838 / 0.839 / 0.839 |
| Population at the end |  | 21347 | 20003 / 22409 / 21316 / 21567 / 22255 / 20530 |

**Contentment by class (turn 50 on):** poor 0.661, middle 0.846, high 0.530

**Needs (N3), turn 50 on:** basic needs met over the people 0.663; basic food met, poor / middle / high: 0.601 / 0.770 / 0.638

**Staples' baskets got:** grain 0.55, flour 0.82, bread 0.44, fresh_fish 0.48, salted_fish 0.67

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: Saladero El Ancla; 42: Saladero El Ancla; 7: Saladero El Ancla; 11: Saladero El Ancla; 99: none; 123: Saladero El Ancla

**Set for these runs:** `NEEDS_DEMAND=True`
