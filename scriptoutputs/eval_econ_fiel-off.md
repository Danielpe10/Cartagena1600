# Economy scorecard: fiel-off

2026-12-18 · commit `cdffc73` · scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123 · `python tools/econ_scorecard.py`

| Target (WORKSTREAM_ECONOMY_REVIEW.md §5) | Threshold | Mean | Each seed |
|---|---|---|---|
| Unexplained money, worst turn | < 1.0 a turn (E9) | 0.0000 | 0.0 / 0.0 / 0.0 / 0.0 / 0.0 / 0.0 |
| Houses failed at turn 100 | ≤ 5 of 56 (≈ 4 of the houses here) | 0.33 | 1 / 0 / 0 / 0 / 0 / 1 |
| Houses failed at the end |  | 1.67 | 3 / 0 / 1 / 1 / 0 / 5 |
| Goods held at a bound 10 turns running | ≤ 3 | 0.00 | 0 / 0 / 0 / 0 / 0 / 0 |
| Contentment, turn 50 on | ≥ 0.55 | 0.707 | 0.693 / 0.724 / 0.713 / 0.717 / 0.712 / 0.682 |
| Households' spending ÷ what they asked at the day's prices | ≥ 0.6 | 0.396 | 0.381 / 0.462 / 0.386 / 0.382 / 0.384 / 0.382 |
| Hands at work ÷ room for them | ≥ 0.6 | 0.485 | 0.472 / 0.527 / 0.504 / 0.476 / 0.458 / 0.472 |
| Houses' share of the city's money | (circulation, review §10) | 0.799 | 0.778 / 0.938 / 0.726 / 0.778 / 0.795 / 0.782 |
| Population at the end |  | 25000 | 25000 / 25000 / 25000 / 25000 / 25000 / 25000 |

**Contentment by class (turn 50 on):** poor 0.721, middle 0.597, high 0.727

**Staples' baskets got:** grain 0.67, flour 0.72, bread 0.41, fresh_fish 0.79, salted_fish 0.92

**Goods held at a bound:** 1700: none; 42: none; 7: none; 11: none; 99: none; 123: none

**Houses failed:** 1700: La Casa Flamenca, La Compañía Sevillana, Minas del Chocó; 42: none; 7: La Casa Flamenca; 11: La Casa Flamenca; 99: none; 123: Calera de la Bahía, El Armador Criollo, El Contrabandista, La Casa Flamenca, La Compañía Sevillana

**Set for these runs:** `FIEL_ON=False`
