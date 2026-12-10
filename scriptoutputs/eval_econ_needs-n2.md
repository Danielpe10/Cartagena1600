# Economy scorecard: needs-n2

2026-12-10 · commit `b32dcdb` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.50 | 1 / 0 / 0 / 0 / 0 / 2 |
| Houses failed at the end |  | 2.83 | 4 / 3 / 4 / 2 / 1 / 3 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.17 | 0 / 0 / 0 / 0 / 1 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.669 | 0.665 / 0.663 / 0.696 / 0.668 / 0.671 / 0.654 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.320 | 0.324 / 0.36 / 0.273 / 0.331 / 0.264 / 0.365 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.457 | 0.417 / 0.469 / 0.452 / 0.464 / 0.449 / 0.489 |
| Houses' share of the city's money | (circulation, review §10) | 0.915 | 0.958 / 0.953 / 0.843 / 0.951 / 0.835 / 0.949 |
| Population at the end |  | 23916 | 25000 / 22535 / 25000 / 23636 / 24791 / 22535 |

**Contentment by class (turn 50 on):** poor 0.699, middle 0.636, high 0.572

**Staples' baskets got:** grain 0.68, flour 0.82, bread 0.42, fresh_fish 0.56, salted_fish 0.89

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: livestock; 123: none

**Houses failed:** 1700: Ingenio Balboa, La Casa Flamenca, La Compañía Sevillana, Tejar de Turbaco; 42: Calera de la Bahía, La Casa Flamenca, Tejar de Turbaco; 7: Aserradero del Río, Calera de la Bahía, Madereros del Río, Tejar de Turbaco; 11: La Casa Flamenca, Tejar de Turbaco; 99: La Compañía Sevillana; 123: Calera de la Bahía, El Armador Criollo, Tejar de Turbaco

**Set for these runs:** `NEEDS_DEMAND=True`
