# Economy scorecard: censos-off

2026-12-17 · commit `715d78a` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.33 | 1 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 4.00 | 4 / 1 / 4 / 5 / 3 / 7 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.699 | 0.691 / 0.719 / 0.702 / 0.697 / 0.712 / 0.675 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.396 | 0.378 / 0.463 / 0.388 / 0.38 / 0.387 / 0.379 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.485 | 0.474 / 0.556 / 0.525 / 0.456 / 0.502 / 0.397 |
| Houses' share of the city's money | (circulation, review §10) | 0.807 | 0.791 / 0.952 / 0.736 / 0.791 / 0.803 / 0.769 |
| Population at the end |  | 24836 | 25000 / 25000 / 25000 / 25000 / 25000 / 24015 |

**Contentment by class (turn 50 on):** poor 0.713, middle 0.590, high 0.721

**Staples' baskets got:** grain 0.67, flour 0.71, bread 0.41, fresh_fish 0.78, salted_fish 0.91

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: La Casa Flamenca, La Compañía Sevillana, Minas del Chocó, Tejar de Turbaco; 42: Aserradero del Río; 7: Calera de la Bahía, Horno de Ladrillo, La Casa Flamenca, Tejar de Turbaco; 11: Aserradero del Río, Calera de la Bahía, Horno de Ladrillo, La Casa Flamenca, Tejar de Turbaco; 99: Calera de la Bahía, Horno de Ladrillo, Tejar de Turbaco; 123: Calera de la Bahía, Dulcería de Ibarra, El Armador Criollo, El Contrabandista, La Casa Flamenca, La Compañía Sevillana, Tejar de Turbaco

**Set for these runs:** `CENSOS_ON=False`
