# Economy scorecard: needs-n2

2026-12-10 · commit `22086e1` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.17 | 0 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 2.17 | 4 / 1 / 2 / 3 / 1 / 2 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.668 | 0.672 / 0.664 / 0.681 / 0.665 / 0.674 / 0.654 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.349 | 0.366 / 0.389 / 0.271 / 0.398 / 0.271 / 0.4 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.506 | 0.487 / 0.53 / 0.511 / 0.499 / 0.481 / 0.528 |
| Houses' share of the city's money | (circulation, review §10) | 0.908 | 0.964 / 0.954 / 0.858 / 0.948 / 0.776 / 0.95 |
| Population at the end |  | 24255 | 24207 / 24791 / 25000 / 22896 / 25000 / 23636 |

**Contentment by class (turn 50 on):** poor 0.699, middle 0.627, high 0.580

**Staples' baskets got:** grain 0.61, flour 0.85, bread 0.44, fresh_fish 0.48, salted_fish 0.90

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: La Casa Flamenca, La Compañía Sevillana, Madereros del Río, Tejar de Turbaco; 42: Tejar de Turbaco; 7: Calera de la Bahía, Tabaquería Valverde; 11: Aserradero del Río, Horno de Ladrillo, Tejar de Turbaco; 99: Tejar de Turbaco; 123: El Armador Criollo, La Compañía Sevillana

**Set for these runs:** `NEEDS_DEMAND=True`
