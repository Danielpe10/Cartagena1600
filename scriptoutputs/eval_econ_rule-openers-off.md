# Economy scorecard: rule-openers-off

2026-12-29 · commit `1d40c30` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 1 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.83 | 2 / 0 / 0 / 2 / 1 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 1 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.700 | 0.707 / 0.705 / 0.698 / 0.7 / 0.673 / 0.718 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.305 | 0.303 / 0.307 / 0.299 / 0.311 / 0.295 / 0.315 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.216 | 0.233 / 0.18 / 0.238 / 0.226 / 0.224 / 0.196 |
| Houses' share of the city's money | (circulation, review §10) | 0.891 | 0.901 / 0.873 / 0.893 / 0.892 / 0.909 / 0.878 |
| Population at the end |  | 24865 | 25000 / 24791 / 25000 / 25000 / 24400 / 25000 |

**Contentment by class (turn 50 on):** poor 0.672, middle 0.916, high 0.581

**Needs (N3), turn 50 on:** basic needs met over the people 0.879; basic food met, poor / middle / high: 0.925 / 0.969 / 0.932

**Staples' baskets got:** grain 0.05, flour 0.50, bread 0.28, fresh_fish 0.32, salted_fish 0.82

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: grain; 99: none; 123: none

**Houses failed:** 1700: El Armador Criollo, La Casa Flamenca; 42: none; 7: none; 11: Confitería Porras, La Compañía Sevillana; 99: La Casa Flamenca; 123: none

**Set for these runs:** `RULE_GREMIO_ON=False,RULE_BORROW_ON=False,RULE_SMUGGLE_ON=False,RULE_DENOUNCE_ON=False,RULE_PETITION_ON=False`
