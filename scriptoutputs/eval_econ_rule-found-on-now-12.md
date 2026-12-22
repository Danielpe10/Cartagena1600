# Economy scorecard: rule-found-on-now-12

2026-12-22 · commit `c0b6e36` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 9,10,12,13,14,15,16,17,18,19,20,1 · `python tools/econ_scorecard.py --seeds 9,10,12,13,14,15,16,17,18,19,20,1 --turns 200`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.25 | 0 / 0 / 0 / 0 / 0 / 1 / 0 / 1 / 0 / 1 / 0 / 0 |
| Houses failed at the end |  | 0.67 | 0 / 1 / 1 / 1 / 0 / 2 / 0 / 1 / 0 / 1 / 0 / 1 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 1 / 0 / 0 / 0 / 1 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.701 | 0.683 / 0.706 / 0.674 / 0.709 / 0.71 / 0.696 / 0.708 / 0.719 / 0.702 / 0.69 / 0.701 / 0.717 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.325 | 0.301 / 0.293 / 0.286 / 0.31 / 0.314 / 0.312 / 0.3 / 0.328 / 0.309 / 0.304 / 0.447 / 0.391 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.226 | 0.241 / 0.152 / 0.168 / 0.239 / 0.236 / 0.255 / 0.247 / 0.238 / 0.217 / 0.207 / 0.268 / 0.248 |
| Houses' share of the city's money | (circulation, review §10) | 0.903 | 0.897 / 0.898 / 0.9 / 0.876 / 0.889 / 0.908 / 0.894 / 0.893 / 0.873 / 0.888 / 0.956 / 0.96 |
| Population at the end |  | 24303 | 25000 / 25000 / 25000 / 25000 / 25000 / 20486 / 25000 / 21147 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.671, middle 0.900, high 0.589

**Needs (N3), turn 50 on:** basic needs met over the people 0.874; basic food met, poor / middle / high: 0.924 / 0.967 / 0.931

**Staples' baskets got:** grain 0.05, flour 0.51, bread 0.27, fresh_fish 0.33, salted_fish 0.83

**Goods held at a bound:** 9: none; 10: none; 12: none; 13: grain; 14: none; 15: none; 16: none; 17: grain; 18: none; 19: none; 20: none; 1: none

**Houses failed:** 9: none; 10: La Casa Flamenca; 12: La Casa Flamenca; 13: La Casa Flamenca; 14: none; 15: Casa de los Genoveses, La Casa Flamenca; 16: none; 17: El Armador Criollo; 18: none; 19: El Contrabandista; 20: none; 1: El Armador Criollo

**Set for these runs:** `RULE_FOUND_TURNS=6,RULE_FOUND_COOLDOWN=12`

