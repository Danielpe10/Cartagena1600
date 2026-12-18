# The ships' water (aguada, E61): water probes

2026-12-18 · branch `aguada`, after QA's fixes · rule-only runs, scenario `cartagena_1600`, 1586 start, 200 turns, 18 seeds. **The rain is pinned** (`--pin-rain`): the year's rain is drawn from (seed, turn), so the runs with the fleet's water on and off get the same rains (QA 2026-12-18, F7). The other draws still part from the first sailing. First table as in `eval_water_probes.md`; its carriers' share is of the town's water only. Second table: the fleet's last turns in port, and the town's unmet share in the dry season. With the switch off the fleet takes nothing and its columns read 0.

## Aguada on

`python tools/water_probe.py --seeds 1700,42,7,11,99,123,3,5,8,13,21,34,55,89,144,233,377,610 --turns 200 --start 1586 --scenario cartagena_1600 --pin-rain`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.12 | 0.67 | 2.2 (196) | 0.014 | 0.015 | 15 of 50 | Santo Domingo 783, los Portales 56 | 3 | 0.0 |
| 42 | 1.14 | 0.66 | 2.2 (68) | 0.012 | 0.012 | 7 of 50 | Santo Domingo 1255, los Portales 32 | 0 | 0.0 |
| 7 | 1.15 | 0.71 | 2.2 (112) | 0.028 | 0.02 | 11 of 50 | Santo Domingo 1155, los Portales 47 | 2 | 0.0 |
| 11 | 1.16 | 0.68 | 2.2 (108) | 0.026 | 0.016 | 10 of 50 | Santo Domingo 1422, los Portales 84 | 1 | 0.0 |
| 99 | 1.14 | 0.66 | 2.2 (192) | 0.017 | 0.016 | 6 of 50 | Santo Domingo 974, los Portales 274 | 0 | 0.0 |
| 123 | 1.12 | 0.66 | 2.04 (76) | 0.015 | 0.013 | 9 of 50 | Santo Domingo 1096, los Portales 115 | 5 | 0.0 |
| 3 | 1.16 | 0.75 | 2.2 (36) | 0.029 | 0.021 | 13 of 50 | Santo Domingo 948, los Portales 1 | 2 | 0.0 |
| 5 | 1.14 | 0.7 | 2.17 (200) | 0.021 | 0.018 | 15 of 50 | Santo Domingo 942, los Portales 22 | 2 | 0.0 |
| 8 | 1.13 | 0.66 | 2.2 (152) | 0.015 | 0.013 | 12 of 50 | Santo Domingo 1189, los Portales 63 | 4 | 0.0 |
| 13 | 1.16 | 0.77 | 2.2 (188) | 0.031 | 0.023 | 15 of 50 | Santo Domingo 699, los Portales 73 | 3 | 0.0 |
| 21 | 1.16 | 0.68 | 2.2 (156) | 0.028 | 0.018 | 10 of 50 | Santo Domingo 1263, los Portales 66 | 3 | 0.0 |
| 34 | 1.11 | 0.69 | 2.2 (200) | 0.017 | 0.015 | 12 of 50 | Santo Domingo 753, los Portales 112 | 4 | 0.0 |
| 55 | 1.13 | 0.71 | 2.2 (132) | 0.021 | 0.017 | 12 of 50 | Santo Domingo 1168, los Portales 56 | 5 | 0.0 |
| 89 | 1.15 | 0.75 | 2.2 (140) | 0.026 | 0.02 | 13 of 50 | Santo Domingo 998, los Portales 99 | 1 | 0.0 |
| 144 | 1.14 | 0.69 | 2.2 (184) | 0.022 | 0.018 | 10 of 50 | Santo Domingo 1082, los Portales 2 | 0 | 0.0 |
| 233 | 1.19 | 0.73 | 2.2 (64) | 0.044 | 0.019 | 13 of 50 | Santo Domingo 1009, los Portales 85 | 1 | 0.0 |
| 377 | 1.12 | 0.69 | 2.11 (44) | 0.013 | 0.012 | 14 of 50 | Santo Domingo 910, los Portales 64 | 1 | 0.0 |
| 610 | 1.14 | 0.69 | 2.2 (188) | 0.026 | 0.016 | 8 of 50 | Santo Domingo 1014, los Portales 137 | 3 | 0.0 |
| **Mean** | 1.14 | 0.70 | | 0.022 | 0.017 | | | 2.22 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns | Town's unmet, dry season |
|---|---|---|---|---|---|---|---|
| 1700 | 33 | 0.877 | 0.102 | 0.77 | 40.6 | 0.035 | 0.0174 |
| 42 | 34 | 0.947 | 0.074 | 0.73 | 41.7 | 0.013 | 0.0207 |
| 7 | 30 | 0.893 | 0.16 | 0.85 | 45.4 | 0.041 | 0.0208 |
| 11 | 29 | 0.929 | 0.226 | 0.94 | 52.2 | 0.024 | 0.0217 |
| 99 | 34 | 0.94 | 0.18 | 0.88 | 49.9 | 0.026 | 0.0218 |
| 123 | 29 | 0.944 | 0.14 | 0.82 | 46.2 | 0.016 | 0.0201 |
| 3 | 34 | 0.813 | 0.144 | 0.84 | 40.8 | 0.056 | 0.0187 |
| 5 | 27 | 0.84 | 0.118 | 0.79 | 39.9 | 0.038 | 0.0197 |
| 8 | 35 | 0.932 | 0.099 | 0.76 | 42.7 | 0.022 | 0.017 |
| 13 | 37 | 0.825 | 0.109 | 0.78 | 38.7 | 0.067 | 0.0166 |
| 21 | 31 | 0.884 | 0.127 | 0.81 | 42.7 | 0.043 | 0.0199 |
| 34 | 30 | 0.83 | 0.198 | 0.9 | 44.7 | 0.035 | 0.0183 |
| 55 | 37 | 0.887 | 0.144 | 0.82 | 43.7 | 0.019 | 0.0178 |
| 89 | 33 | 0.807 | 0.081 | 0.74 | 35.8 | 0.05 | 0.0159 |
| 144 | 31 | 0.911 | 0.095 | 0.77 | 41.9 | 0.025 | 0.0197 |
| 233 | 37 | 0.873 | 0.206 | 0.92 | 48.3 | 0.024 | 0.0221 |
| 377 | 33 | 0.88 | 0.22 | 0.93 | 49.1 | 0.019 | 0.0182 |
| 610 | 30 | 0.962 | 0.178 | 0.87 | 50.2 | 0.018 | 0.019 |
| **Mean** | | 0.887 | 0.144 | 0.83 | 44.1 | 0.032 | 0.0192 |

## Aguada off

`python tools/water_probe.py --seeds 1700,42,7,11,99,123,3,5,8,13,21,34,55,89,144,233,377,610 --turns 200 --start 1586 --scenario cartagena_1600 --set AGUADA_ON=False --pin-rain`

| Seed | Dry-season price | Wet-season price | Dearest (turn) | Carriers' share | Unmet | Dry years | Cistern houses: cash (failed) | Houses failed | Unexplained |
|---|---|---|---|---|---|---|---|---|---|
| 1700 | 1.11 | 0.67 | 2.2 (196) | 0.021 | 0.015 | 15 of 50 | Santo Domingo 604, los Portales 96 | 4 | 0.0 |
| 42 | 1.12 | 0.65 | 2.2 (68) | 0.01 | 0.011 | 7 of 50 | Santo Domingo 1174, los Portales 83 | 0 | 0.0 |
| 7 | 1.13 | 0.71 | 2.19 (112) | 0.035 | 0.02 | 11 of 50 | Santo Domingo 1107, los Portales 135 | 1 | 0.0 |
| 11 | 1.16 | 0.7 | 2.19 (108) | 0.031 | 0.017 | 10 of 50 | Santo Domingo 1044, los Portales 113 | 1 | 0.0 |
| 99 | 1.15 | 0.69 | 2.2 (192) | 0.031 | 0.017 | 6 of 50 | Santo Domingo 1115, los Portales 34 | 1 | 0.0 |
| 123 | 1.1 | 0.66 | 2.2 (76) | 0.012 | 0.014 | 9 of 50 | Santo Domingo 910, los Portales 76 | 2 | 0.0 |
| 3 | 1.13 | 0.73 | 2.2 (132) | 0.023 | 0.019 | 13 of 50 | Santo Domingo 986, los Portales 74 | 3 | 0.0 |
| 5 | 1.12 | 0.69 | 2.18 (200) | 0.021 | 0.018 | 15 of 50 | Santo Domingo 1045, los Portales 53 | 0 | 0.0 |
| 8 | 1.13 | 0.7 | 2.2 (152) | 0.021 | 0.014 | 12 of 50 | Santo Domingo 724, los Portales 129 | 3 | 0.0 |
| 13 | 1.13 | 0.75 | 2.2 (188) | 0.03 | 0.022 | 15 of 50 | Santo Domingo 491, los Portales 133 | 0 | 0.0 |
| 21 | 1.13 | 0.69 | 2.2 (156) | 0.031 | 0.018 | 10 of 50 | Santo Domingo 1062, los Portales 71 | 1 | 0.0 |
| 34 | 1.11 | 0.7 | 2.2 (200) | 0.017 | 0.014 | 12 of 50 | Santo Domingo 848, los Portales 114 | 5 | 0.0 |
| 55 | 1.12 | 0.71 | 2.2 (132) | 0.028 | 0.017 | 12 of 50 | Santo Domingo 982, los Portales 129 | 2 | 0.0 |
| 89 | 1.15 | 0.76 | 2.2 (140) | 0.035 | 0.022 | 13 of 50 | Santo Domingo 879, los Portales 39 | 1 | 0.0 |
| 144 | 1.14 | 0.7 | 2.2 (184) | 0.027 | 0.019 | 10 of 50 | Santo Domingo 1017, los Portales 113 | 1 | 0.0 |
| 233 | 1.22 | 0.75 | 2.2 (64) | 0.047 | 0.021 | 13 of 50 | Santo Domingo 837, los Portales 132 | 0 | 0.0 |
| 377 | 1.11 | 0.68 | 2.11 (44) | 0.011 | 0.012 | 14 of 50 | Santo Domingo 823, los Portales 115 | 1 | 0.0 |
| 610 | 1.11 | 0.69 | 2.2 (188) | 0.025 | 0.016 | 8 of 50 | Santo Domingo 884, los Portales 91 | 1 | 0.0 |
| **Mean** | 1.13 | 0.70 | | 0.025 | 0.017 | | | 1.50 | 0.0000 |

| Seed | Sailings | Fleet took ÷ wanted | Carriers' share of it | Its mean price | Pesos a sailing | Town's unmet, sailing turns | Town's unmet, dry season |
|---|---|---|---|---|---|---|---|
| 1700 | 28 | 0.0 | None | None | 0.0 | 0.03 | 0.0182 |
| 42 | 32 | 0.0 | None | None | 0.0 | 0.003 | 0.019 |
| 7 | 32 | 0.0 | None | None | 0.0 | 0.038 | 0.02 |
| 11 | 27 | 0.0 | None | None | 0.0 | 0.032 | 0.0218 |
| 99 | 36 | 0.0 | None | None | 0.0 | 0.029 | 0.0222 |
| 123 | 37 | 0.0 | None | None | 0.0 | 0.023 | 0.0187 |
| 3 | 36 | 0.0 | None | None | 0.0 | 0.034 | 0.018 |
| 5 | 29 | 0.0 | None | None | 0.0 | 0.047 | 0.0191 |
| 8 | 32 | 0.0 | None | None | 0.0 | 0.028 | 0.0171 |
| 13 | 32 | 0.0 | None | None | 0.0 | 0.048 | 0.0165 |
| 21 | 31 | 0.0 | None | None | 0.0 | 0.045 | 0.0197 |
| 34 | 29 | 0.0 | None | None | 0.0 | 0.012 | 0.0182 |
| 55 | 40 | 0.0 | None | None | 0.0 | 0.026 | 0.018 |
| 89 | 34 | 0.0 | None | None | 0.0 | 0.048 | 0.017 |
| 144 | 35 | 0.0 | None | None | 0.0 | 0.044 | 0.0197 |
| 233 | 35 | 0.0 | None | None | 0.0 | 0.032 | 0.023 |
| 377 | 35 | 0.0 | None | None | 0.0 | 0.016 | 0.0184 |
| 610 | 32 | 0.0 | None | None | 0.0 | 0.019 | 0.0183 |
| **Mean** | | 0.000 | 0.000 | 0.00 | 0.0 | 0.031 | 0.0191 |

## Failures at the end, seed by seed (off → on)

On higher in 9 seeds, lower in 5, equal in 4. 1700: 4→3; 42: 0→0; 7: 1→2; 11: 1→1; 99: 1→0; 123: 2→5; 3: 3→2; 5: 0→2; 8: 3→4; 13: 0→3; 21: 1→3; 34: 5→4; 55: 2→5; 89: 1→1; 144: 1→0; 233: 0→1; 377: 1→1; 610: 1→3. Not traced.
