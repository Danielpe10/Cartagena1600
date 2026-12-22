# Economy scorecard: rule-found-patient-12

2026-12-22 · commit `33fe574` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 9,10,12,13,14,15,16,17,18,19,20,1 · `python tools/econ_scorecard.py --seeds 9,10,12,13,14,15,16,17,18,19,20,1 --turns 200`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.25 | 0 / 0 / 0 / 0 / 0 / 2 / 1 / 0 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 0.83 | 0 / 2 / 1 / 0 / 0 / 2 / 1 / 1 / 0 / 1 / 1 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.08 | 0 / 0 / 0 / 0 / 1 / 0 / 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.703 | 0.688 / 0.72 / 0.677 / 0.712 / 0.709 / 0.724 / 0.707 / 0.696 / 0.71 / 0.704 / 0.702 / 0.687 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.320 | 0.407 / 0.315 / 0.294 / 0.304 / 0.299 / 0.321 / 0.301 / 0.308 / 0.298 / 0.307 / 0.412 / 0.276 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.184 | 0.161 / 0.208 / 0.2 / 0.216 / 0.175 / 0.136 / 0.145 / 0.235 / 0.175 / 0.217 / 0.174 / 0.161 |
| Houses' share of the city's money | (circulation, review §10) | 0.916 | 0.961 / 0.895 / 0.909 / 0.904 / 0.901 / 0.904 / 0.91 / 0.909 / 0.912 / 0.901 / 0.964 / 0.918 |
| Population at the end |  | 22721 | 25000 / 21147 / 22357 / 24595 / 25000 / 14703 / 23825 / 19845 / 24595 / 24400 / 22180 / 25000 |

**Contentment by class (turn 50 on):** poor 0.673, middle 0.893, high 0.597

**Needs (N3), turn 50 on:** basic needs met over the people 0.877; basic food met, poor / middle / high: 0.916 / 0.964 / 0.924

**Staples' baskets got:** grain 0.08, flour 0.54, bread 0.28, fresh_fish 0.35, salted_fish 0.76

**Goods held at a bound:** 9: none; 10: none; 12: none; 13: none; 14: grain; 15: none; 16: none; 17: none; 18: none; 19: none; 20: none; 1: none

**Houses failed:** 9: none; 10: Dulcería de Ibarra, La Casa Flamenca; 12: La Casa Flamenca; 13: none; 14: none; 15: Casa de los Genoveses, La Casa Flamenca; 16: La Compañía Sevillana; 17: El Armador Criollo; 18: none; 19: La Casa Flamenca; 20: La Casa Flamenca; 1: El Armador Criollo

**Set for these runs:** `RULE_FOUND_ON=True,RULE_FOUND_TURNS=12,RULE_FOUND_COOLDOWN=24`

