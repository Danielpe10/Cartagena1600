# Economy scorecard: idle-default-off

2026-12-22 · commit `33fe574` · scenario `default`, 1600 start, 150 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py --seeds 1700,42,7,11,99,123 --turns 150`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.83 | 2 / 0 / 2 / 0 / 1 / 0 |
| Houses failed at the end |  | 3.83 | 4 / 3 / 4 / 3 / 6 / 3 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.718 | 0.711 / 0.719 / 0.712 / 0.733 / 0.717 / 0.716 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.442 | 0.423 / 0.437 / 0.429 / 0.46 / 0.456 / 0.448 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.169 | 0.139 / 0.19 / 0.156 / 0.171 / 0.164 / 0.196 |
| Houses' share of the city's money | (circulation, review §10) | 0.963 | 0.961 / 0.957 / 0.961 / 0.963 / 0.968 / 0.968 |
| Population at the end |  | 20457 | 19072 / 20324 / 21486 / 22896 / 18476 / 20486 |

**Contentment by class (turn 50 on):** poor 0.688, middle 0.758, high 0.709

**Needs (N3), turn 50 on:** basic needs met over the people 0.860; basic food met, poor / middle / high: 0.932 / 0.920 / 0.885

**Staples' baskets got:** grain 0.11, flour 0.57, bread 0.25, fresh_fish 0.43, salted_fish 0.77

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: Casa Cubillana, El Armador Criollo, La Casa Flamenca, Real Casa de la Moneda; 42: Botica de Extractos, Real Casa de la Moneda, Secadero de Quina Mora; 7: Botica de Extractos, Casa Cubillana, La Casa Flamenca, Real Casa de la Moneda; 11: Botica de Extractos, Casa Cubillana, Real Casa de la Moneda; 99: Botica de Extractos, Casa Cubillana, Casa de los Genoveses, El Contrabandista, La Casa Flamenca, Real Casa de la Moneda; 123: Botica de Extractos, El Contrabandista, Real Casa de la Moneda

**Set for these runs:** `RULE_FOUND_ON=False`

