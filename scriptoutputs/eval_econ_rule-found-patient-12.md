# Economy scorecard: rule-found-patient-12

2026-12-22 · commit `535d58f` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 9,10,12,13,14,15,16,17,18,19,20,1 · `python tools/econ_scorecard.py --seeds 9,10,12,13,14,15,16,17,18,19,20,1 --turns 200`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.33 | 0 / 0 / 0 / 0 / 0 / 2 / 1 / 1 / 0 / 0 / 0 / 0 |
| Houses failed at the end |  | 1.25 | 1 / 4 / 1 / 0 / 0 / 2 / 1 / 2 / 1 / 1 / 0 / 2 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 1 / 0 / 0 / 0 / 1 / 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.700 | 0.675 / 0.688 / 0.671 / 0.713 / 0.704 / 0.732 / 0.701 / 0.704 / 0.709 / 0.706 / 0.695 / 0.7 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.327 | 0.395 / 0.301 / 0.299 / 0.316 / 0.309 / 0.344 / 0.3 / 0.321 / 0.314 / 0.316 / 0.404 / 0.304 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.220 | 0.242 / 0.181 / 0.188 / 0.225 / 0.233 / 0.223 / 0.225 / 0.235 / 0.219 / 0.236 / 0.217 / 0.212 |
| Houses' share of the city's money | (circulation, review §10) | 0.911 | 0.961 / 0.909 / 0.912 / 0.888 / 0.909 / 0.885 / 0.907 / 0.911 / 0.896 / 0.891 / 0.959 / 0.899 |
| Population at the end |  | 22093 | 25000 / 18185 / 21486 / 25000 / 25000 / 17898 / 23449 / 20003 / 19377 / 22535 / 25000 / 22180 |

**Contentment by class (turn 50 on):** poor 0.670, middle 0.893, high 0.587

**Needs (N3), turn 50 on:** basic needs met over the people 0.874; basic food met, poor / middle / high: 0.924 / 0.965 / 0.924

**Staples' baskets got:** grain 0.06, flour 0.49, bread 0.26, fresh_fish 0.34, salted_fish 0.82

**Goods held at a bound:** 9: none; 10: grain; 12: none; 13: none; 14: none; 15: grain; 16: none; 17: none; 18: none; 19: none; 20: none; 1: none

**Houses failed:** 9: La Casa Flamenca; 10: Dulcería de Ibarra, El Contrabandista, La Casa Flamenca, La Compañía Sevillana; 12: La Casa Flamenca; 13: none; 14: none; 15: Casa de los Genoveses, La Casa Flamenca; 16: La Compañía Sevillana; 17: El Armador Criollo, La Compañía Sevillana; 18: La Casa Flamenca; 19: La Casa Flamenca; 20: none; 1: El Armador Criollo, La Casa Flamenca

**Set for these runs:** `RULE_FOUND_TURNS=12,RULE_FOUND_COOLDOWN=24`
