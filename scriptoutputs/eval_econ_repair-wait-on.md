# Economy scorecard: repair-wait-on

2026-12-28 · commit `b35429b` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.50 | 0 / 0 / 0 / 2 / 1 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.33 | 0 / 1 / 0 / 1 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.706 | 0.708 / 0.71 / 0.709 / 0.71 / 0.677 / 0.721 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.308 | 0.297 / 0.319 / 0.325 / 0.306 / 0.278 / 0.323 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.232 | 0.243 / 0.255 / 0.267 / 0.207 / 0.195 / 0.227 |
| Houses' share of the city's money | (circulation, review §10) | 0.892 | 0.895 / 0.887 / 0.889 / 0.892 / 0.903 / 0.887 |
| Population at the end |  | 23606 | 25000 / 22004 / 23263 / 22357 / 25000 / 24015 |

**Contentment by class (turn 50 on):** poor 0.679, middle 0.925, high 0.583

**Needs (N3), turn 50 on:** basic needs met over the people 0.888; basic food met, poor / middle / high: 0.931 / 0.974 / 0.930

**Staples' baskets got:** grain 0.04, flour 0.48, bread 0.27, fresh_fish 0.29, salted_fish 0.83

**Goods held at a bound:** 1700: none; 42: grain; 7: none; 11: grain; 99: none; 123: none

**Houses failed:** 1700: none; 42: none; 7: none; 11: Confitería Porras, La Compañía Sevillana; 99: Dulcería de Ibarra; 123: none

**Set for these runs:** `WORKS_QUEUE_ON=True`
