# Economy scorecard: idle-default-on

2026-12-22 · commit `b1dd0c4` · scenario `default`, 1600 start, 150 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py --seeds 1700,42,7,11,99,123 --turns 150`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.50 | 1 / 0 / 0 / 1 / 1 / 0 |
| Houses failed at the end |  | 3.00 | 6 / 1 / 3 / 2 / 3 / 3 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.748 | 0.752 / 0.754 / 0.73 / 0.767 / 0.749 / 0.736 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.447 | 0.458 / 0.44 / 0.432 / 0.461 / 0.44 / 0.452 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.156 | 0.13 / 0.182 / 0.159 / 0.151 / 0.163 / 0.151 |
| Houses' share of the city's money | (circulation, review §10) | 0.964 | 0.971 / 0.964 / 0.961 / 0.956 / 0.964 / 0.965 |
| Population at the end |  | 20763 | 18623 / 23263 / 20324 / 21830 / 21316 / 19224 |

**Contentment by class (turn 50 on):** poor 0.715, middle 0.797, high 0.730

**Needs (N3), turn 50 on:** basic needs met over the people 0.902; basic food met, poor / middle / high: 0.943 / 0.935 / 0.907

**Staples' baskets got:** grain 0.09, flour 0.59, bread 0.27, fresh_fish 0.41, salted_fish 0.76

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: Botica de Extractos, Casa Cubillana, El Armador Criollo, El Contrabandista, La Casa Flamenca, Real Casa de la Moneda; 42: Real Casa de la Moneda; 7: Botica de Extractos, La Casa Flamenca, Real Casa de la Moneda; 11: Botica de Extractos, Real Casa de la Moneda; 99: Botica de Extractos, Casa de los Genoveses, Real Casa de la Moneda; 123: Botica de Extractos, La Casa Flamenca, Real Casa de la Moneda
