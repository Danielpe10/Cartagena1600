# Economy scorecard: rule-found-patient

2026-12-22 · commit `535d58f` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 1.00 | 2 / 2 / 0 / 2 / 0 / 0 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Contentment, turn 50 on | ≥ 0.55 | 0.694 | 0.695 / 0.696 / 0.701 / 0.692 / 0.677 / 0.702 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.342 | 0.3 / 0.415 / 0.303 / 0.306 / 0.408 / 0.318 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.239 | 0.192 / 0.254 / 0.274 / 0.232 / 0.228 / 0.253 |
| Houses' share of the city's money | (circulation, review §10) | 0.920 | 0.904 / 0.961 / 0.896 / 0.915 / 0.96 / 0.884 |
| Population at the end |  | 23101 | 20486 / 22180 / 25000 / 21147 / 25000 / 24791 |

**Contentment by class (turn 50 on):** poor 0.655, middle 0.873, high 0.602

**Needs (N3), turn 50 on:** basic needs met over the people 0.867; basic food met, poor / middle / high: 0.910 / 0.962 / 0.926

**Staples' baskets got:** grain 0.05, flour 0.51, bread 0.26, fresh_fish 0.31, salted_fish 0.82

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: grain

**Houses failed:** 1700: El Armador Criollo, La Casa Flamenca; 42: El Armador Criollo, El Contrabandista; 7: none; 11: La Casa Flamenca, La Compañía Sevillana; 99: none; 123: none

**Set for these runs:** `RULE_FOUND_TURNS=12,RULE_FOUND_COOLDOWN=24`
