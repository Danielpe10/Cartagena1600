# Economy scorecard: rule-openers-no-guilds

2026-12-29 · commit `e711829` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 1 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.83 | 2 / 1 / 0 / 1 / 1 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.33 | 0 / 0 / 0 / 1 / 0 / 1 |
| Contentment, turn 50 on | ≥ 0.55 | 0.701 | 0.707 / 0.701 / 0.704 / 0.694 / 0.678 / 0.719 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.331 | 0.291 / 0.387 / 0.3 / 0.298 / 0.397 / 0.314 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.210 | 0.172 / 0.179 / 0.227 / 0.252 / 0.192 / 0.238 |
| Houses' share of the city's money | (circulation, review §10) | 0.908 | 0.888 / 0.959 / 0.875 / 0.897 / 0.956 / 0.876 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.671, middle 0.882, high 0.593

**Needs (N3), turn 50 on:** basic needs met over the people 0.872; basic food met, poor / middle / high: 0.921 / 0.968 / 0.931

**Staples' baskets got:** grain 0.04, flour 0.49, bread 0.27, fresh_fish 0.31, salted_fish 0.83

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: grain; 99: none; 123: grain

**Houses failed:** 1700: La Casa Flamenca, Molino Cacao Pérez; 42: La Casa Flamenca; 7: none; 11: La Compañía Sevillana; 99: La Casa Flamenca; 123: none

**Set for these runs:** `RULE_GREMIO_ON=False`
