# Economy scorecard: rule-openers

2026-12-29 · commit `e898d4e` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.33 | 1 / 0 / 0 / 1 / 0 / 0 |
| Houses failed at the end |  | 1.50 | 3 / 0 / 2 / 2 / 2 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Contentment, turn 50 on | ≥ 0.55 | 0.686 | 0.676 / 0.7 / 0.686 / 0.689 / 0.658 / 0.709 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.311 | 0.303 / 0.384 / 0.285 / 0.305 / 0.281 / 0.308 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.201 | 0.169 / 0.225 / 0.227 / 0.223 / 0.181 / 0.183 |
| Houses' share of the city's money | (circulation, review §10) | 0.911 | 0.897 / 0.957 / 0.911 / 0.904 / 0.908 / 0.887 |
| Population at the end |  | 24804 | 23825 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.655, middle 0.893, high 0.574

**Needs (N3), turn 50 on:** basic needs met over the people 0.867; basic food met, poor / middle / high: 0.915 / 0.973 / 0.916

**Staples' baskets got:** grain 0.05, flour 0.49, bread 0.26, fresh_fish 0.33, salted_fish 0.79

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: grain

**Houses failed:** 1700: Dulcería de Ibarra, La Casa Flamenca, Molino Cacao Pérez; 42: none; 7: Confitería Porras, La Casa Flamenca; 11: La Casa Flamenca, La Compañía Sevillana; 99: Dulcería de Ibarra, La Casa Flamenca; 123: none

**Set for these runs:** `RULE_GREMIO_ON=True`
