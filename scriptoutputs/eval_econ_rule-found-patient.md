# Economy scorecard: rule-found-patient

2026-12-22 · commit `33fe574` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.50 | 3 / 0 / 0 / 0 / 0 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.702 | 0.697 / 0.698 / 0.712 / 0.705 / 0.691 / 0.711 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.341 | 0.285 / 0.391 / 0.299 / 0.376 / 0.401 / 0.295 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.176 | 0.14 / 0.165 / 0.163 / 0.201 / 0.18 / 0.21 |
| Houses' share of the city's money | (circulation, review §10) | 0.934 | 0.921 / 0.957 / 0.908 / 0.962 / 0.959 / 0.895 |
| Population at the end |  | 23551 | 20163 / 24791 / 22715 / 25000 / 25000 / 23636 |

**Contentment by class (turn 50 on):** poor 0.671, middle 0.849, high 0.612

**Needs (N3), turn 50 on:** basic needs met over the people 0.871; basic food met, poor / middle / high: 0.907 / 0.957 / 0.912

**Staples' baskets got:** grain 0.09, flour 0.56, bread 0.27, fresh_fish 0.34, salted_fish 0.73

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: El Armador Criollo, La Casa Flamenca, La Compañía Sevillana; 42: none; 7: none; 11: none; 99: none; 123: none

**Set for these runs:** `RULE_FOUND_ON=True,RULE_FOUND_TURNS=12,RULE_FOUND_COOLDOWN=24`
