# Water (plan step 2, E43): probes

2026-12-17 · branch `water-aljibes`, with stone cisterns (E50) and a cistern's water kept out of the bodegas (QA F1) · `python tools/water_probe.py` (defaults: scenario `cartagena_1600`, 1586 start, 200 turns, seeds 1700,42,7,11,99,123). Rule-only runs. Prices are the plaza's quote: dry = seasons 1-2, wet = 3-4. Carriers' share = the town's water bought from the water-carriers. Unmet = water asked and not bought, as a share of what was asked. Cistern houses: their cash at the end.

## 1586 start, 200 turns

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.19 | 0.9 | 2.2 (144) | 0.038 | 0.016 | 13 of 50 | Santo Domingo 218, los Portales 139 | 8 | 0.0 |
| 42 | 1.15 | 0.84 | 2.2 (24) | 0.019 | 0.014 | 12 of 50 | Santo Domingo 260, los Portales 232 | 3 | 0.0 |
| 7 | 1.11 | 0.78 | 1.73 (2) | 0.006 | 0.009 | 5 of 50 | Santo Domingo 729, los Portales 69 | 4 | 0.0 |
| 11 | 1.36 | 1.05 | 2.2 (27) | 0.07 | 0.039 | 9 of 50 | Santo Domingo 247, los Portales 166 | 3 | 0.0 |
| 99 | 1.34 | 1.04 | 2.2 (92) | 0.075 | 0.026 | 15 of 50 | Santo Domingo 132, los Portales 646 | 4 | 0.0 |
| 123 | 1.16 | 0.86 | 2.2 (140) | 0.026 | 0.015 | 12 of 50 | Santo Domingo 595, los Portales 83 | 5 | 0.0 |
| **Mean** | 1.22 | 0.91 | | 0.039 | 0.020 | | | 4.50 | 0.0000 |

## 1600 start, 100 turns (`--start 1600 --turns 100`)

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.16 | 0.85 | 2.09 (54) | 0.024 | 0.015 | 7 of 25 | Santo Domingo 137, los Portales 162 | 0 | 0.0 |
| 42 | 1.18 | 0.85 | 1.93 (42) | 0.021 | 0.011 | 8 of 25 | Santo Domingo 495, los Portales 88 | 0 | 0.0 |
| 7 | 1.27 | 0.97 | 2.2 (28) | 0.044 | 0.018 | 11 of 25 | Santo Domingo 573, los Portales 119 | 0 | 0.0 |
| 11 | 1.19 | 0.87 | 2.05 (92) | 0.035 | 0.015 | 5 of 25 | Santo Domingo 465, los Portales 157 | 0 | 0.0 |
| 99 | 1.24 | 0.94 | 2.06 (92) | 0.046 | 0.018 | 11 of 25 | Santo Domingo 343, los Portales 117 | 0 | 0.0 |
| 123 | 1.13 | 0.8 | 1.92 (54) | 0.007 | 0.009 | 6 of 25 | Santo Domingo 285, los Portales 95 | 0 | 0.0 |
| **Mean** | 1.19 | 0.88 | | 0.030 | 0.014 | | | 0.00 | 0.0000 |

## Twelve more seeds, 1586 start, 200 turns

`python tools/econ_scorecard.py --seeds 1,2,3,4,5,6,8,9,10,12,13,14`, water on, and again with `--set WATER_ON=False` (identical to `main`):

| Measure | Water off | Water on |
|---|---|---|
| Houses failed at turn 100 | 0.50 | 0.58 |
| Houses failed at the end | 3.75 | 3.42 |
| Contentment, turn 50 on | 0.685 | 0.701 |
| Poor / middle / high | 0.708 / 0.553 / 0.706 | 0.722 / 0.577 / 0.716 |
| Spending ÷ asked | 0.384 | 0.379 |
| Hands ÷ room | 0.469 | 0.476 |
| Houses' share of the money | 0.807 | 0.823 |
| Unexplained money | 0.0 | 0.0 |

Before the cisterns were stone (thatch, which wears out and needs repair), the same twelve seeds gave 4.75 houses failed with water on.
