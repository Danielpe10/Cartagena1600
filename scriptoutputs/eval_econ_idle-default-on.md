# Economy scorecard: idle-default-on

2026-12-22 · commit `33fe574` · scenario `default`, 1600 start, 150 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py --seeds 1700,42,7,11,99,123 --turns 150`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 1.00 | 1 / 1 / 2 / 1 / 1 / 0 |
| Houses failed at the end |  | 3.17 | 4 / 1 / 4 / 3 / 4 / 3 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.737 | 0.737 / 0.743 / 0.74 / 0.748 / 0.75 / 0.706 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.446 | 0.462 / 0.439 / 0.447 / 0.475 / 0.448 / 0.406 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.153 | 0.175 / 0.148 / 0.176 / 0.137 / 0.14 / 0.145 |
| Houses' share of the city's money | (circulation, review §10) | 0.963 | 0.962 / 0.964 / 0.961 / 0.964 / 0.963 / 0.963 |
| Population at the end |  | 19943 | 21830 / 19377 / 18476 / 19224 / 18921 / 21830 |

**Contentment by class (turn 50 on):** poor 0.707, middle 0.777, high 0.723

**Needs (N3), turn 50 on:** basic needs met over the people 0.893; basic food met, poor / middle / high: 0.939 / 0.919 / 0.885

**Staples' baskets got:** grain 0.11, flour 0.56, bread 0.24, fresh_fish 0.44, salted_fish 0.77

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: Botica de Extractos, Casa Cubillana, El Armador Criollo, Real Casa de la Moneda; 42: Real Casa de la Moneda; 7: Botica de Extractos, Casa Cubillana, La Casa Flamenca, Real Casa de la Moneda; 11: Botica de Extractos, La Compañía Sevillana, Real Casa de la Moneda; 99: Botica de Extractos, Casa Cubillana, Casa de los Genoveses, Real Casa de la Moneda; 123: Botica de Extractos, El Contrabandista, Real Casa de la Moneda
