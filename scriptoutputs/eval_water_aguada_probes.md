# The ships' water (aguada, E61): water probes

2026-12-18 · branch `aguada` (commit `0f7b6ee` with the change uncommitted; the code as committed differs only in the text of a sailing with no water) · rule-only runs, scenario `cartagena_1600`, 1586 start, 200 turns. First table as in `eval_water_probes.md`; its carriers' share is of the town's water only. Second table: the fleet's last turns in port. With the switch off the fleet takes nothing, and its columns read 0; the town's unmet share on those turns is the comparison.

## Six seeds, aguada on

`python tools/water_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.12 | 0.68 | 2.2 (72) | 0.009 | 0.011 | 10 of 50 | Santo Domingo 585, los Portales 109 | 3 | 0.0 |
| 42 | 1.21 | 0.81 | 2.2 (160) | 0.063 | 0.027 | 21 of 50 | Santo Domingo 1141, los Portales 73 | 0 | 0.0 |
| 7 | 1.2 | 0.76 | 2.19 (140) | 0.037 | 0.022 | 16 of 50 | Santo Domingo 941, los Portales 44 | 1 | 0.0 |
| 11 | 1.16 | 0.68 | 2.2 (24) | 0.026 | 0.016 | 11 of 50 | Santo Domingo 1448, los Portales 128 | 1 | 0.0 |
| 99 | 1.17 | 0.72 | 2.2 (152) | 0.028 | 0.019 | 12 of 50 | Santo Domingo 1023, los Portales 36 | 0 | 0.0 |
| 123 | 1.15 | 0.73 | 2.2 (116) | 0.031 | 0.019 | 14 of 50 | Santo Domingo 1187, los Portales 119 | 2 | 0.0 |
| **Mean** | 1.17 | 0.73 | | 0.032 | 0.019 | | | 1.17 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns |
|---|---|---|---|---|---|---|
| 1700 | 29 | 0.966 | 0.069 | 0.73 | 42.1 | 0.003 |
| 42 | 33 | 0.664 | 0.263 | 1.01 | 40.1 | 0.092 |
| 7 | 31 | 0.89 | 0.137 | 0.82 | 43.7 | 0.04 |
| 11 | 29 | 0.889 | 0.242 | 0.96 | 51.2 | 0.027 |
| 99 | 33 | 0.892 | 0.164 | 0.86 | 46.0 | 0.037 |
| 123 | 38 | 0.879 | 0.14 | 0.82 | 43.2 | 0.035 |
| **Mean** | | 0.863 | 0.169 | 0.87 | 44.4 | 0.039 |

## Six seeds, aguada off

`python tools/water_probe.py --seeds 1700,42,7,11,99,123 --turns 200 --start 1586 --scenario cartagena_1600 --set AGUADA_ON=False`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.17 | 0.77 | 2.2 (164) | 0.037 | 0.021 | 15 of 50 | Santo Domingo 391, los Portales 110 | 3 | 0.0 |
| 42 | 1.14 | 0.72 | 2.2 (88) | 0.03 | 0.018 | 19 of 50 | Santo Domingo 802, los Portales 139 | 0 | 0.0 |
| 7 | 1.12 | 0.65 | 1.99 (192) | 0.013 | 0.013 | 10 of 50 | Santo Domingo 1250, los Portales 73 | 4 | 0.0 |
| 11 | 1.14 | 0.75 | 2.2 (116) | 0.043 | 0.021 | 12 of 50 | Santo Domingo 1033, los Portales 56 | 2 | 0.0 |
| 99 | 1.15 | 0.72 | 2.16 (140) | 0.027 | 0.02 | 11 of 50 | Santo Domingo 749, los Portales 116 | 0 | 0.0 |
| 123 | 1.07 | 0.62 | 1.7 (2) | 0.002 | 0.009 | 7 of 50 | Santo Domingo 745, los Portales 20 | 3 | 0.0 |
| **Mean** | 1.13 | 0.70 | | 0.025 | 0.017 | | | 2.00 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns |
|---|---|---|---|---|---|---|
| 1700 | 30 | 0.0 | None | None | 0.0 | 0.063 |
| 42 | 31 | 0.0 | None | None | 0.0 | 0.031 |
| 7 | 32 | 0.0 | None | None | 0.0 | 0.003 |
| 11 | 27 | 0.0 | None | None | 0.0 | 0.051 |
| 99 | 27 | 0.0 | None | None | 0.0 | 0.055 |
| 123 | 40 | 0.0 | None | None | 0.0 | 0.004 |
| **Mean** | | 0.000 | 0.000 | 0.00 | 0.0 | 0.035 |

## Twelve more seeds, aguada on

`python tools/water_probe.py --seeds 3,5,8,13,21,34,55,89,144,233,377,610 --turns 200 --start 1586 --scenario cartagena_1600`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 1.13 | 0.66 | 1.7 (2) | 0.015 | 0.012 | 12 of 50 | Santo Domingo 1288, los Portales 34 | 3 | 0.0 |
| 5 | 1.15 | 0.68 | 1.88 (90) | 0.018 | 0.012 | 11 of 50 | Santo Domingo 1175, los Portales 58 | 1 | 0.0 |
| 8 | 1.13 | 0.65 | 1.7 (2) | 0.008 | 0.01 | 14 of 50 | Santo Domingo 1200, los Portales 112 | 2 | 0.0 |
| 13 | 1.13 | 0.68 | 2.12 (60) | 0.014 | 0.013 | 15 of 50 | Santo Domingo 979, los Portales 60 | 4 | 0.0 |
| 21 | 1.15 | 0.77 | 2.2 (168) | 0.038 | 0.021 | 19 of 50 | Santo Domingo 833, los Portales 46 | 1 | 0.0 |
| 34 | 1.14 | 0.68 | 2.2 (88) | 0.019 | 0.013 | 7 of 50 | Santo Domingo 1117, los Portales 35 | 7 | 0.0 |
| 55 | 1.15 | 0.74 | 2.08 (144) | 0.029 | 0.017 | 16 of 50 | Santo Domingo 895, los Portales 132 | 3 | 0.0 |
| 89 | 1.18 | 0.79 | 2.2 (156) | 0.036 | 0.025 | 18 of 50 | Santo Domingo 1003, los Portales 85 | 3 | 0.0 |
| 144 | 1.17 | 0.71 | 1.95 (12) | 0.015 | 0.014 | 16 of 50 | Santo Domingo 1089, los Portales 93 | 1 | 0.0 |
| 233 | 1.15 | 0.68 | 2.2 (188) | 0.016 | 0.016 | 6 of 50 | Santo Domingo 1007, los Portales 108 | 1 | 0.0 |
| 377 | 1.15 | 0.74 | 2.2 (136) | 0.027 | 0.02 | 16 of 50 | Santo Domingo 663, los Portales 143 | 1 | 0.0 |
| 610 | 1.19 | 0.78 | 2.2 (100) | 0.036 | 0.023 | 18 of 50 | Santo Domingo 699, los Portales 132 | 2 | 0.0 |
| **Mean** | 1.15 | 0.71 | | 0.023 | 0.016 | | | 2.42 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns |
|---|---|---|---|---|---|---|
| 3 | 28 | 0.929 | 0.134 | 0.82 | 45.6 | 0.012 |
| 5 | 31 | 0.909 | 0.128 | 0.81 | 44.4 | 0.014 |
| 8 | 34 | 0.982 | 0.107 | 0.78 | 45.8 | 0.003 |
| 13 | 29 | 0.946 | 0.12 | 0.8 | 45.3 | 0.015 |
| 21 | 31 | 0.811 | 0.144 | 0.82 | 40.1 | 0.043 |
| 34 | 29 | 0.962 | 0.108 | 0.78 | 44.8 | 0.003 |
| 55 | 33 | 0.802 | 0.124 | 0.8 | 38.7 | 0.037 |
| 89 | 35 | 0.815 | 0.181 | 0.88 | 43.0 | 0.068 |
| 144 | 33 | 0.897 | 0.134 | 0.82 | 44.4 | 0.017 |
| 233 | 36 | 0.94 | 0.086 | 0.75 | 42.6 | 0.033 |
| 377 | 32 | 0.851 | 0.152 | 0.85 | 43.6 | 0.053 |
| 610 | 32 | 0.859 | 0.161 | 0.86 | 44.1 | 0.049 |
| **Mean** | | 0.892 | 0.132 | 0.81 | 43.5 | 0.029 |

## Twelve more seeds, aguada off

`python tools/water_probe.py --seeds 3,5,8,13,21,34,55,89,144,233,377,610 --turns 200 --start 1586 --scenario cartagena_1600 --set AGUADA_ON=False`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 1.16 | 0.73 | 2.2 (152) | 0.044 | 0.02 | 13 of 50 | Santo Domingo 1226, los Portales 43 | 2 | 0.0 |
| 5 | 1.13 | 0.7 | 2.2 (128) | 0.014 | 0.014 | 12 of 50 | Santo Domingo 705, los Portales 46 | 1 | 0.0 |
| 8 | 1.16 | 0.75 | 2.2 (192) | 0.037 | 0.023 | 19 of 50 | Santo Domingo 735, los Portales 149 | 3 | 0.0 |
| 13 | 1.09 | 0.63 | 1.7 (2) | 0.01 | 0.01 | 8 of 50 | Santo Domingo 1041, los Portales 34 | 1 | 0.0 |
| 21 | 1.12 | 0.71 | 2.2 (88) | 0.019 | 0.014 | 11 of 50 | Santo Domingo 919, los Portales 77 | 3 | 0.0 |
| 34 | 1.11 | 0.68 | 2.11 (128) | 0.017 | 0.015 | 10 of 50 | Santo Domingo 922, los Portales 123 | 4 | 0.0 |
| 55 | 1.16 | 0.79 | 2.2 (148) | 0.045 | 0.024 | 16 of 50 | Santo Domingo 901, los Portales 109 | 2 | 0.0 |
| 89 | 1.15 | 0.75 | 2.2 (156) | 0.03 | 0.018 | 16 of 50 | Santo Domingo 855, los Portales 175 | 0 | 0.0 |
| 144 | 1.14 | 0.69 | 1.96 (12) | 0.018 | 0.014 | 16 of 50 | Santo Domingo 768, los Portales 274 | 0 | 0.0 |
| 233 | 1.21 | 0.79 | 2.19 (148) | 0.058 | 0.021 | 11 of 50 | Santo Domingo 778, los Portales 134 | 0 | 0.0 |
| 377 | 1.13 | 0.7 | 2.2 (104) | 0.015 | 0.014 | 15 of 50 | Santo Domingo 958, los Portales 52 | 2 | 0.0 |
| 610 | 1.16 | 0.77 | 2.2 (168) | 0.04 | 0.025 | 14 of 50 | Santo Domingo 775, los Portales 36 | 2 | 0.0 |
| **Mean** | 1.14 | 0.72 | | 0.029 | 0.018 | | | 1.67 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns |
|---|---|---|---|---|---|---|
| 3 | 31 | 0.0 | None | None | 0.0 | 0.052 |
| 5 | 25 | 0.0 | None | None | 0.0 | 0.025 |
| 8 | 34 | 0.0 | None | None | 0.0 | 0.07 |
| 13 | 40 | 0.0 | None | None | 0.0 | 0.006 |
| 21 | 37 | 0.0 | None | None | 0.0 | 0.016 |
| 34 | 33 | 0.0 | None | None | 0.0 | 0.018 |
| 55 | 35 | 0.0 | None | None | 0.0 | 0.064 |
| 89 | 37 | 0.0 | None | None | 0.0 | 0.031 |
| 144 | 37 | 0.0 | None | None | 0.0 | 0.024 |
| 233 | 36 | 0.0 | None | None | 0.0 | 0.031 |
| 377 | 32 | 0.0 | None | None | 0.0 | 0.029 |
| 610 | 33 | 0.0 | None | None | 0.0 | 0.059 |
| **Mean** | | 0.000 | 0.000 | 0.00 | 0.0 | 0.035 |

## Eighteen seeds together

| | Aguada off | Aguada on |
|---|---|---|
| Town's unmet share of water | 0.0174 | 0.0172 |
| Houses failed at the end | 1.78 | 2.00 |
| Dry years drawn (of 900) | 235 | 252 |
| Santo Domingo's cash at the end | 864 | 1,015 |
| los Portales' cash at the end | 98 | 86 |
