# Probes for the fleet's people (E42, branch `fleet-people`, 2026-12-16)

Rule-only runs, scenario `cartagena_1600`, 1586 start (`START_1586_THIRDS`), seed 1700, run from the repository root with the local interpreter. `main` is 1bf8a60 (a detached worktree); the branch is `fleet-people`.

- `where.py <seed>` (scripts and outputs below): every 25 turns to 200, where the money is (houses, the three class purses, treasury, housing fund, pay not yet credited) and the fleet's net inflow. `SETS="NAME=value;..."` overrides config.
  - `where_base.txt`, `where_fleet.txt`: as configured.
  - `where_base_cap9k.txt`: `main` with `STRATA_SAVINGS_CAP_MIDDLE=9000.0`.
  - `where_fleet_nopromo.txt`: the branch with `STRATA_PROMOTE_FULLNESS=99.0` (no promotion).
- `mid.py`: every 8 turns to 120, the middle class's purse, income, spending, class shares, the fleet ashore, and what it asked and got (`mid_base.txt`, `mid_fleet.txt`).

What they show is in `docs/core/ECONOMY_JOURNAL.md`, entry of 2026-12-16.

## where_base.txt

```
25 money 64353 houses 51075 purses {'poor': 705, 'middle': 6764, 'high': 757} treasury 368 housefund 402 pending 161 fleet net 0 bankrupt 0
50 money 81501 houses 65619 purses {'poor': 1350, 'middle': 8612, 'high': 1355} treasury 410 housefund 545 pending 192 fleet net 0 bankrupt 0
75 money 106009 houses 93630 purses {'poor': 855, 'middle': 6366, 'high': 977} treasury 1379 housefund 81 pending 289 fleet net 0 bankrupt 0
100 money 132357 houses 123411 purses {'poor': 959, 'middle': 1651, 'high': 1183} treasury 1592 housefund 161 pending 282 fleet net 0 bankrupt 0
125 money 163334 houses 155219 purses {'poor': 1006, 'middle': 1323, 'high': 931} treasury 1479 housefund 164 pending 226 fleet net 0 bankrupt 0
150 money 193464 houses 184201 purses {'poor': 1260, 'middle': 1613, 'high': 964} treasury 1754 housefund 78 pending 199 fleet net 0 bankrupt 0
175 money 233301 houses 221937 purses {'poor': 1484, 'middle': 1323, 'high': 1648} treasury 1912 housefund 541 pending 591 fleet net 0 bankrupt 0
200 money 273466 houses 259747 purses {'poor': 1116, 'middle': 1335, 'high': 1503} treasury 2971 housefund 2100 pending 70 fleet net 0 bankrupt 0
```

## where_fleet.txt

```
25 money 68878 houses 51473 purses {'poor': 3036, 'middle': 8237, 'high': 659} treasury 398 housefund 374 pending 159 fleet net 4174 bankrupt 0
50 money 92442 houses 67377 purses {'poor': 1957, 'middle': 17214, 'high': 1290} treasury 476 housefund 366 pending 204 fleet net 12995 bankrupt 0
75 money 122573 houses 89497 purses {'poor': 892, 'middle': 25899, 'high': 869} treasury 1361 housefund 114 pending 289 fleet net 18638 bankrupt 0
100 money 154308 houses 112349 purses {'poor': 978, 'middle': 34039, 'high': 1139} treasury 1542 housefund 430 pending 304 fleet net 23980 bankrupt 0
125 money 193154 houses 140000 purses {'poor': 1251, 'middle': 44659, 'high': 1069} treasury 1594 housefund 951 pending 290 fleet net 29920 bankrupt 1
150 money 230171 houses 167000 purses {'poor': 1016, 'middle': 54278, 'high': 701} treasury 1636 housefund 1384 pending 196 fleet net 33611 bankrupt 3
175 money 271877 houses 198291 purses {'poor': 1098, 'middle': 62669, 'high': 1818} treasury 1659 housefund 2041 pending 634 fleet net 42898 bankrupt 3
200 money 307894 houses 230537 purses {'poor': 1165, 'middle': 67192, 'high': 1339} treasury 2468 housefund 2100 pending 72 fleet net 49752 bankrupt 5
```

## where_base_cap9k.txt

```
25 money 64310 houses 51075 purses {'poor': 705, 'middle': 6747, 'high': 755} treasury 367 housefund 401 pending 161 fleet net 0 bankrupt 0
50 money 78752 houses 65673 purses {'poor': 919, 'middle': 6177, 'high': 1265} treasury 419 housefund 206 pending 196 fleet net 0 bankrupt 0
75 money 106748 houses 92808 purses {'poor': 875, 'middle': 5866, 'high': 1434} treasury 1201 housefund 54 pending 159 fleet net 0 bankrupt 0
100 money 128976 houses 118845 purses {'poor': 908, 'middle': 1492, 'high': 1275} treasury 1503 housefund 178 pending 82 fleet net 0 bankrupt 0
125 money 156683 houses 146490 purses {'poor': 1203, 'middle': 1540, 'high': 1618} treasury 1815 housefund 315 pending 221 fleet net 0 bankrupt 1
150 money 181955 houses 170653 purses {'poor': 1056, 'middle': 1832, 'high': 1094} treasury 2445 housefund 1607 pending 330 fleet net 0 bankrupt 3
175 money 208572 houses 195920 purses {'poor': 1080, 'middle': 1452, 'high': 1304} treasury 1920 housefund 2024 pending 725 fleet net 0 bankrupt 3
200 money 239230 houses 225404 purses {'poor': 1132, 'middle': 1519, 'high': 1163} treasury 2456 housefund 2100 pending 327 fleet net 0 bankrupt 4
```

## where_fleet_nopromo.txt

```
25 money 68878 houses 51473 purses {'poor': 3036, 'middle': 8237, 'high': 659} treasury 398 housefund 374 pending 159 fleet net 4174 bankrupt 0
50 money 91857 houses 67815 purses {'poor': 1591, 'middle': 16213, 'high': 1376} treasury 423 housefund 257 pending 85 fleet net 13234 bankrupt 0
75 money 126486 houses 97438 purses {'poor': 878, 'middle': 20867, 'high': 1372} treasury 1725 housefund 153 pending 427 fleet net 27425 bankrupt 0
100 money 155442 houses 124797 purses {'poor': 936, 'middle': 21908, 'high': 1407} treasury 1668 housefund 179 pending 335 fleet net 36061 bankrupt 0
125 money 185034 houses 159463 purses {'poor': 1023, 'middle': 17016, 'high': 1240} treasury 1765 housefund 623 pending 339 fleet net 41781 bankrupt 0
150 money 216585 houses 197152 purses {'poor': 1121, 'middle': 8404, 'high': 1247} treasury 2339 housefund 1869 pending 218 fleet net 47599 bankrupt 3
175 money 253806 houses 239469 purses {'poor': 1693, 'middle': 1485, 'high': 1615} treasury 2609 housefund 1921 pending 640 fleet net 56656 bankrupt 4
200 money 285057 houses 271786 purses {'poor': 1190, 'middle': 1597, 'high': 1013} treasury 2766 housefund 2100 pending 325 fleet net 61500 bankrupt 5
```

## mid_base.txt

```
8 mid gold 2813 inc 633.1 spent 506.21 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 81.2 filled 37.1
16 mid gold 5065 inc 1044.31 spent 531.74 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 81.2 filled 42.5
24 mid gold 6433 inc 879.55 spent 546.96 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 82.4 filled 41.8
32 mid gold 6457 inc 748.55 spent 592.45 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 86.2 filled 46.2
40 mid gold 7499 inc 934.2 spent 1068.84 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 86.2 filled 58.0
48 mid gold 7967 inc 976.83 spent 980.49 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 91.5 filled 67.7
56 mid gold 7611 inc 1046.17 spent 1092.9 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 103.0 filled 64.5
64 mid gold 6731 inc 1093.67 spent 1513.95 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 112.6 filled 63.7
72 mid gold 5721 inc 1199.13 spent 1533.08 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 121.3 filled 84.7
80 mid gold 6000 inc 1139.91 spent 1809.86 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 130.6 filled 125.4
88 mid gold 5160 inc 1417.86 spent 1839.69 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 144.9 filled 106.3
96 mid gold 2966 inc 1430.23 spent 2296.27 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 157.5 filled 126.6
104 mid gold 1346 inc 1374.59 spent 1417.88 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 166.6 filled 122.5
112 mid gold 1339 inc 1366.94 spent 1363.27 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 177.5 filled 120.6
120 mid gold 1375 inc 1402.67 spent 1362.12 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 189.1 filled 130.9
```

## mid_fleet.txt

```
8 mid gold 2813 inc 633.1 spent 506.21 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 0 asked 81.2 filled 37.1
16 mid gold 5807 inc 1138.34 spent 479.71 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 4000 asked 81.2 filled 39.6
24 mid gold 8159 inc 730.55 spent 293.38 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 4000 asked 81.2 filled 32.7
32 mid gold 9994 inc 757.07 spent 389.42 fracs {'poor': 0.6, 'middle': 0.288, 'high': 0.112} ashore 0 asked 81.2 filled 32.1
40 mid gold 13882 inc 927.05 spent 614.29 fracs {'poor': 0.6, 'middle': 0.277, 'high': 0.123} ashore 4000 asked 87.5 filled 57.8
48 mid gold 16652 inc 994.78 spent 598.33 fracs {'poor': 0.6, 'middle': 0.261, 'high': 0.14} ashore 4000 asked 97.1 filled 48.9
56 mid gold 19555 inc 1092.3 spent 824.49 fracs {'poor': 0.6, 'middle': 0.245, 'high': 0.155} ashore 4000 asked 103.0 filled 61.5
64 mid gold 22213 inc 1189.57 spent 986.78 fracs {'poor': 0.6, 'middle': 0.235, 'high': 0.165} ashore 4000 asked 111.0 filled 66.9
72 mid gold 25061 inc 1065.8 spent 838.79 fracs {'poor': 0.6, 'middle': 0.222, 'high': 0.178} ashore 0 asked 123.1 filled 69.2
80 mid gold 27062 inc 1202.98 spent 1001.49 fracs {'poor': 0.6, 'middle': 0.209, 'high': 0.191} ashore 0 asked 132.6 filled 96.9
88 mid gold 29576 inc 1291.73 spent 1148.41 fracs {'poor': 0.6, 'middle': 0.2, 'high': 0.2} ashore 4000 asked 142.8 filled 86.8
96 mid gold 31926 inc 1318.75 spent 1252.45 fracs {'poor': 0.6, 'middle': 0.189, 'high': 0.211} ashore 4000 asked 155.0 filled 95.8
104 mid gold 35439 inc 1256.5 spent 981.34 fracs {'poor': 0.6, 'middle': 0.178, 'high': 0.222} ashore 4000 asked 163.9 filled 77.6
112 mid gold 39449 inc 1347.57 spent 1192.28 fracs {'poor': 0.6, 'middle': 0.171, 'high': 0.23} ashore 4000 asked 171.9 filled 105.3
120 mid gold 43064 inc 1327.56 spent 970.92 fracs {'poor': 0.6, 'middle': 0.161, 'high': 0.239} ashore 4000 asked 181.8 filled 78.9
```

## where.py

```python
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'tools')
import golden
from c1600.sim import config
config.START_1586_THIRDS = True
import ast, os
for kv in [x for x in os.environ.get("SETS","").split(";") if x]:
    k, v = kv.split("=", 1); assert hasattr(config, k), k; setattr(config, k, ast.literal_eval(v))
from c1600.sim.engine import SimEngine
with golden.clean_room():
    e = SimEngine(seed=int(sys.argv[1]), verbose=False, scenario="cartagena_1600")
    land = sail = 0.0
    for t in range(1, 201):
        e.run_turn()
        land += e.ledger.turn_out.get("EXTERIOR:fleet people land", 0.0)
        sail += e.ledger.turn_out.get("EXTERIOR:fleet people sail", 0.0)
        if t % 25 == 0:
            houses = sum(a.gold for a in e.agents if hasattr(a, "buildings"))
            g = e.governor
            print(t, "money", round(e.money_stock()), "houses", round(houses), "purses", {k: round(v) for k, v in e.town.strata_gold.items()},
                  "treasury", round(g.treasury), "housefund", round(g.housing_build_fund), "pending", round(sum(e.ledger.pending.values())),
                  "fleet net", round(land + sail), "bankrupt", sum(1 for a in e.agents if getattr(a, "bankrupt", False)), flush=True)
```

## mid.py

```python
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'tools')
import golden
from c1600.sim import config
config.START_1586_THIRDS = True
from c1600.sim.engine import SimEngine
with golden.clean_room():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    for t in range(1, 121):
        tl = e.run_turn(); tw = tl["town"]
        if t % 8 == 0:
            dm = tw["strata_demand"]["middle"]; fm = tw["strata_filled"]["middle"]
            print(t, "mid gold", round(tw["strata_gold"]["middle"]), "inc", tw["strata_income"].get("middle"), "spent", tw["strata_spent"]["middle"],
                  "fracs", {k: round(v,3) for k,v in e.town.strata_fracs.items()}, "ashore", sum(tw.get("fleet_people", {}).values()),
                  "asked", round(sum(dm.values()),1), "filled", round(sum(fm.values()),1), flush=True)
```

## where_fleet_perhead.txt (the branch with promotion per head)

```
25 money 68878 houses 51473 purses {'poor': 3036, 'middle': 8237, 'high': 659} treasury 398 housefund 374 pending 159 fleet net 4174 bankrupt 0
50 money 91768 houses 69221 purses {'poor': 1601, 'middle': 15528, 'high': 1253} treasury 609 housefund 379 pending 198 fleet net 13303 bankrupt 0
75 money 126642 houses 95291 purses {'poor': 1075, 'middle': 22218, 'high': 2005} treasury 1586 housefund 59 pending 241 fleet net 25251 bankrupt 0
100 money 159550 houses 121176 purses {'poor': 925, 'middle': 29956, 'high': 1135} treasury 1745 housefund 193 pending 226 fleet net 34564 bankrupt 0
125 money 191152 houses 147595 purses {'poor': 1179, 'middle': 35865, 'high': 1492} treasury 2039 housefund 31 pending 216 fleet net 38027 bankrupt 0
150 money 231793 houses 176150 purses {'poor': 1058, 'middle': 44838, 'high': 1359} treasury 1525 housefund 169 pending 1019 fleet net 44670 bankrupt 1
175 money 273941 houses 207608 purses {'poor': 1085, 'middle': 53731, 'high': 1651} treasury 2159 housefund 1163 pending 1014 fleet net 51087 bankrupt 1
200 money 320501 houses 246411 purses {'poor': 1568, 'middle': 59941, 'high': 1289} treasury 2228 housefund 2100 pending 491 fleet net 57912 bankrupt 1
```

## short_base.txt / short_fleet.txt (the middle class, turns 41-100: what it asked, got, and the value short)

```
MAIN
bread          asked    1072 got     495  short value     9090
sausages       asked    1010 got     493  short value     8265
smoked_fish    asked     987 got     696  short value     3186
cured_meat     asked     691 got     543  short value     1884
clothing       asked     571 got     513  short value     1497
cloth          asked     276 got     186  short value      860
grain          asked     808 got     467  short value      483
fresh_fish     asked     657 got     562  short value      292
FLEET (promotion per head)
smoked_fish    asked     995 got     160  short value     9000
bread          asked    1080 got     441  short value     6894
sausages       asked    1018 got     694  short value     2850
clothing       asked     576 got     505  short value     1524
cured_meat     asked     696 got     522  short value      921
fresh_fish     asked     662 got     425  short value      778
cloth          asked     278 got     184  short value      716
grain          asked     814 got     312  short value      659
```

## short.py

```python
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'tools')
import golden
from c1600.sim import config
config.START_1586_THIRDS = True
from c1600.sim.engine import SimEngine
with golden.clean_room():
    e = SimEngine(seed=1700, verbose=False, scenario="cartagena_1600")
    want, got = {}, {}
    for t in range(1, 101):
        tw = e.run_turn()["town"]
        if t > 40:
            for g, q in tw["strata_demand"]["middle"].items(): want[g] = want.get(g, 0) + q
            for g, q in tw["strata_filled"]["middle"].items(): got[g] = got.get(g, 0) + q
    rows = sorted(((want[g] - got.get(g, 0)) * e.market.get_price(g), g) for g in want)[::-1][:8]
    for v, g in rows:
        print("%-14s asked %7.0f got %7.0f  short value %8.0f" % (g, want[g], got.get(g, 0), v))
```

## After QA (2026-12-16), run in the image `cartagena-game` (Python 3.12)

The probes above ran on the laptop's Python 3.9; QA found the image gives slightly different figures from turn 75 on (finding F5). These are the branch after the QA fixes, in the image.

### where.py 1700

```
25 money 68880 houses 51472 purses {'poor': 3036, 'middle': 8240, 'high': 659} treasury 399 housefund 374 pending 159 fleet net 4173 bankrupt 0
50 money 91102 houses 68426 purses {'poor': 1396, 'middle': 15750, 'high': 1199} treasury 553 housefund 584 pending 201 fleet net 13402 bankrupt 0
75 money 122016 houses 91125 purses {'poor': 845, 'middle': 22481, 'high': 1749} treasury 1624 housefund 175 pending 201 fleet net 20955 bankrupt 0
100 money 153174 houses 111037 purses {'poor': 1094, 'middle': 31311, 'high': 1075} treasury 1892 housefund 90 pending 228 fleet net 24856 bankrupt 0
125 money 185047 houses 137950 purses {'poor': 1602, 'middle': 37172, 'high': 1050} treasury 1814 housefund 62 pending 196 fleet net 27276 bankrupt 0
150 money 220741 houses 161825 purses {'poor': 1103, 'middle': 47476, 'high': 1337} treasury 2217 housefund 1112 pending 222 fleet net 32423 bankrupt 2
175 money 262491 houses 191727 purses {'poor': 1109, 'middle': 56237, 'high': 1786} treasury 2246 housefund 2100 pending 720 fleet net 39840 bankrupt 2
200 money 307575 houses 230047 purses {'poor': 1158, 'middle': 64530, 'high': 1618} treasury 2502 housefund 2100 pending 325 fleet net 43457 bankrupt 3
```

### short.py

```
smoked_fish    asked     969 got     215  short value     8297
bread          asked    1052 got     427  short value     7662
sausages       asked     992 got     545  short value     4778
clothing       asked     561 got     483  short value     1625
cured_meat     asked     678 got     420  short value     1445
fresh_fish     asked     645 got     435  short value      810
cloth          asked     271 got     189  short value      745
grain          asked     793 got     309  short value      658
```

### mid.py (to turn 200)

```
20 mid gold 6899 inc 788.29 spent 627.95 fracs {'poor': 0.6, 'middle': 0.3, 'high': 0.1} ashore 4000 asked 81.2 filled 37.9
40 mid gold 13172 inc 927.05 spent 618.53 fracs {'poor': 0.6, 'middle': 0.277, 'high': 0.123} ashore 4000 asked 84.9 filled 49.6
60 mid gold 17723 inc 1220.64 spent 871.61 fracs {'poor': 0.6, 'middle': 0.24, 'high': 0.16} ashore 0 asked 101.5 filled 76.0
80 mid gold 24228 inc 1454.51 spent 919.54 fracs {'poor': 0.6, 'middle': 0.213, 'high': 0.187} ashore 0 asked 128.7 filled 89.1
100 mid gold 31311 inc 1491.82 spent 1267.59 fracs {'poor': 0.6, 'middle': 0.185, 'high': 0.215} ashore 4000 asked 161.3 filled 106.4
120 mid gold 35576 inc 1382.59 spent 1001.38 fracs {'poor': 0.6, 'middle': 0.161, 'high': 0.239} ashore 0 asked 181.8 filled 98.0
140 mid gold 42875 inc 1586.29 spent 1493.27 fracs {'poor': 0.6, 'middle': 0.15, 'high': 0.25} ashore 4000 asked 213.1 filled 113.5
160 mid gold 50794 inc 1532.14 spent 1978.38 fracs {'poor': 0.6, 'middle': 0.15, 'high': 0.25} ashore 4000 asked 234.4 filled 147.6
180 mid gold 57843 inc 1518.96 spent 1481.87 fracs {'poor': 0.6, 'middle': 0.15, 'high': 0.25} ashore 4000 asked 249.8 filled 103.6
200 mid gold 64530 inc 1583.6 spent 1410.63 fracs {'poor': 0.6, 'middle': 0.15, 'high': 0.25} ashore 4000 asked 253.9 filled 101.2
```
