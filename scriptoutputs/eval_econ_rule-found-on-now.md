# Economy scorecard: rule-found-on-now

2026-12-22 · commit `33fe574` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 1 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 1.33 | 4 / 0 / 0 / 3 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.705 | 0.702 / 0.705 / 0.707 / 0.698 / 0.704 / 0.716 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.311 | 0.286 / 0.358 / 0.305 / 0.292 / 0.324 / 0.301 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.165 | 0.13 / 0.145 / 0.167 / 0.209 / 0.176 / 0.162 |
| Houses' share of the city's money | (circulation, review §10) | 0.924 | 0.914 / 0.96 / 0.899 / 0.91 / 0.959 / 0.905 |
| Population at the end |  | 23613 | 20163 / 24207 / 24595 / 25000 / 25000 / 22715 |

**Contentment by class (turn 50 on):** poor 0.668, middle 0.909, high 0.597

**Needs (N3), turn 50 on:** basic needs met over the people 0.883; basic food met, poor / middle / high: 0.918 / 0.968 / 0.928

**Staples' baskets got:** grain 0.07, flour 0.54, bread 0.29, fresh_fish 0.33, salted_fish 0.76

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: grain; 123: none

**Houses failed:** 1700: Dulcería de Ibarra, El Armador Criollo, La Casa Flamenca, La Compañía Sevillana; 42: none; 7: none; 11: Almacén del Barrio, La Casa Flamenca, La Compañía Sevillana; 99: none; 123: El Contrabandista

**Set for these runs:** `RULE_FOUND_ON=True`
