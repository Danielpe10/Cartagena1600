# Economy scorecard: n6-default-norule

2026-12-21 · commit `8cf548f` · scenario `default`, 1600 start, 150 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py --seeds 1700,42,7,11,99,123 --turns 150`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 1.67 | 1 / 2 / 1 / 2 / 2 / 2 |
| Houses failed at the end |  | 5.00 | 4 / 7 / 7 / 5 / 3 / 4 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 1 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.693 | 0.701 / 0.69 / 0.694 / 0.686 / 0.682 / 0.702 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.443 | 0.456 / 0.444 / 0.439 / 0.429 / 0.448 / 0.441 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.262 | 0.26 / 0.279 / 0.264 / 0.265 / 0.266 / 0.235 |
| Houses' share of the city's money | (circulation, review §10) | 0.956 | 0.958 / 0.955 / 0.952 / 0.959 / 0.955 / 0.957 |
| Population at the end |  | 24572 | 25000 / 25000 / 24015 / 23825 / 25000 / 24595 |

**Contentment by class (turn 50 on):** poor 0.660, middle 0.758, high 0.650

**Needs (N3), turn 50 on:** basic needs met over the people 0.765; basic food met, poor / middle / high: 0.613 / 0.691 / 0.624

**Staples' baskets got:** grain 0.54, flour 0.78, bread 0.56, fresh_fish 0.40, salted_fish 0.85

**Goods held at a bound:** 1700: none; 42: salted_fish; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: Casa del Caribe, La Compañía Sevillana, Molino del Río, Real Casa de la Moneda; 42: Casa Cubillana, Casa del Caribe, La Casa Flamenca, Molino del Río, Real Casa de la Moneda, Saladero El Ancla, Secadero de Quina Mora; 7: Botica de Extractos, Casa de los Genoveses, Casa del Caribe, Cía. Real del Cacao, Molino del Río, Real Casa de la Moneda, Secadero de Quina Mora; 11: Botica de Extractos, Casa Cubillana, Casa del Caribe, El Armador Criollo, Real Casa de la Moneda; 99: Casa del Caribe, Cía. Real del Cacao, Real Casa de la Moneda; 123: Casa del Caribe, La Casa Flamenca, Molino del Río, Real Casa de la Moneda

**Set for these runs:** `STAFF_MAKE_WHAT_SELLS=False`
