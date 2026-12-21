# c16-tracer — why the poor get 0.59 of their basic food, and what limits staples — 2026-12-21
**Status:** AMBER — the path reproduces hop by hop. Along it: the bread works cannot grow because its "sold out" test never fires, and every stage of the grain chain sits at a fixed ceiling with no price signal to lift it.
**Level:** not a review (a trace; nothing changed). **Round:** 1 on this topic. **Took:** about 75 min.
**Looked at:** commit e901e9a on `staples-supply` (worktree at origin/main); working tree clean (my scripts are in the git-ignored `logs/tracer/`).

## Bottom line
The poor's purse is not the limit: about 88% of what they go short of (in value) is goods that are sold out, and they are short mostly of **bread** (60% of their basic-food value). Bread is made by one bakery that stops growing at 6 to 13 hands, because the rule that grows a bakery reads "my shelf is empty" and the house always keeps 3 loaves back, so it never reads it. Behind it the single mill is at its 40-hand cap and the grain farm at its 22-field cap. Imports do not help: the import rule only orders when the local price is 35% above the import price, and local staple prices are held at cost-plus, half of base for bread and flour. The idle money (houses hold 80 to 89% of the city's money) is real, but nothing in the default rule house turns it into a staple works: founding is off, and when it is on it fires only on a good that has been 1.5 times dear for six turns, which bread never is.

## What I ran
Free runs, cartagena_1600, 1586 start (`START_1586_THIRDS`), 200 turns, `golden.clean_room`, the default rule houses, seeds 1700 and 42 (probes on 1700, 42, 7, 11). Interpreter: the one the caller named. Scripts (in `logs/tracer/`): a wrapper on `Market._fill_consumer_demand` that records, per turn and class, what was asked (`town.class_parts`), got (`town.class_bought`), the offers and reserve left, and the purse; a per-building probe; wrappers on `Town.sell_reserve`, `Town.regenerate` and `Engine._merchant_import_step`; `tools/econ_scorecard.py` `one()` for the probe variants. The baseline scorecard on six seeds reproduces the N6 figures: basic food met poor / middle / high 0.590 / 0.718 / 0.609.

## 1. The poor's basic food (seed 1700; units a turn, asked / got, poor class)
| turns | grain | flour | bread | fresh fish | salted fish | livestock |
|---|---|---|---|---|---|---|
| 30-79 | 17/8 | 18/13 | 33/19 | 19/12 | 24/22 | 2/2 |
| 80-129 | 37/26 | 32/22 | 44/21 | 24/18 | 35/34 | 3/3 |
| 130-179 | 57/43 | 39/23 | 55/23 | 35/25 | 47/42 | 4/4 |
| 180-200 | 77/50 | 51/22 | 59/21 | 51/36 | 59/45 | 6/6 |

Seed 42, same windows, bread 28/14, 39/14, 43/14, 51/14 (flat at 14 loaves a turn while the poor's ask almost doubles); grain 48/35 to 91/70; flour 17/8 to 60/29; salted fish 23/21 to 64/55. Cured meat is zero for the poor (their mix has none, `config.py:523`).

Why not more, by value of the shortfall (seed 1700, a turn, windows in the same order): supply 196, 257, 370, 507; purse 0, 5, 25, 36; other (price curve) 1, 0, 1, 9. Seed 42: supply 267, 422, 519, 528; purse 0, 9, 62, 44; other 1 to 5. Bread alone is 143, 204, 286, 340 of the supply column on seed 1700 (and 180, 303, 367, 388 on seed 42). "Supply" means the offers and the reserve for that good were empty when the poor's turn came (`market.py:1164-1186`); bread is sold out in 34, 39, 39 and 20 of 21 turns. Salted fish is the one good with stock left over (51 to 81 units unsold) and there the purse does bind, a little (17 to 53 a turn in value).
- **Other classes do not crowd the poor out.** A sold-out offer is shared among the classes by what each still wants (`market.py:1006-1029`); bread, seed 1700 turns 130-179: poor 48% of the want, 49% of what was bought.
- **The purse.** The poor start a turn with about 1,400 to 1,700 pesos and end it with 160 to 380; the purse is empty at the end in 13 to 33 of 50 turns, but staples are filled first (`config.py:472`), so what runs out is clothing and the rest, not bread. Poor purse is not binding for food; the good is sold out.
- **It gets worse with the town.** Basic food met for the poor on seed 1700: 0.69, 0.60, 0.555, 0.50 across the four windows. Supply is flat while the town grows from 8,000 to 24,600; the scorecard's 0.59 is a mean over a falling line.

## 2. The grain chain (seed 1700 at turn 200; seed 42 in brackets)
One house runs each stage; no second one is ever founded with `RULE_FOUND_ON` off.
- **Farm** Granja de Trigo: 20 fields (22) of `LAND_MAX_FIELDS = 22` (`config.py:752`), 20 hands (22), 95 grain a turn (126). It buys a field only if the price is at least 1.15 times base (`farm.py:141-149`, `config.py:753`); grain sits at 1.1 to 1.3. It reaches the land cap by turn 200.
- **Reserve and countryside:** `TOWN_GRAIN_REGEN` 4 times the tier multiplier (tier 4 = 3.0), cap 6 turns of it (`town.py:623-634`), about 10 a turn. The larger source is subsistence: `own_account * SUBSISTENCE_GRAIN_RATE` (0.004) into the reserve each turn (`town.py:398`, `config.py:1564`): about 24 a turn by turn 130. Households drew 14, 32, 37 grain a turn from the reserve in the last three windows, the houses (mill) another 11 to 13 early, 2 later.
- **Mill** Molino del Río: 39-40 hands, capacity 40 = `MAX_ABSOLUTE_WORKERS` (`config.py:707`); 1.5 x 2.0 x hands = 120 flour a turn, the most it can make. It holds about 220 grain in store, so it is limited by hands, not grain.
- **Bakery** Panadería La Hogaza: **13 hands (6 on seed 42), 38 bread (18)**, holding 152 flour (full: `BAKER_DESIRED_INVENTORY_TURNS` 4) and 11,000 to 20,000 pesos. This is the stop that matters (finding 1).
- **Prices:** grain 1.1 to 1.3 x base, flour 0.46 x, bread 0.5 to 0.65 x. A bakery prices at cost-plus on the flour price (`workshop.py:378-428`); the only upward push for a sold-out good is `clearance_adj = 1.06`, which needs the shelf at 1 loaf or less. Neither the abasto (`config.py:1926`: meat and water only) nor the tasa covers bread or grain.

## 3. Imports
- **The rule that picks what to import** is two: (a) `engine.py:1062-1170` `_merchant_import_step`, per good with unmet demand: import only if local price is above `FOB x IMPORT_MARKUP_FACTOR x (1+tariff)` by `MERCHANT_IMPORT_MIN_SPREAD` (`config.py:100,120`), at most `MERCHANT_IMPORT_MAX_QTY` = 7 a turn per good (`config.py:121`), 4 turns on the road. (b) `engine.py:1172-1250` the bodega restock: only `BODEGA_STOCK_GOODS` (`config.py:1453`), which holds bread, salted fish, cured meat but **not grain or flour**, 12 units when a bodega house is under 4 (`config.py:1460-1462`), from `IMPORT_GOOD_PORTS` (`config.py:1481`: bread, salted fish and meat from Portobelo; no grain, flour or fish).
- **What it does** (seed 1700, 200 turns): path (a) ordered grain 8 times and nothing else; seed 42: fish 2, salted fish 7, meat 13, flour 5, bread 1. Mean spread, local against import price: grain -0.13 to -0.22, flour -0.53 to -0.62, bread -0.46 to -0.58, salted fish -0.36 to -0.48 (the bar is +0.35). FOB x 2.2 puts bread at 21.6 against a local 7, and flour at 7.7 against 2.3. Units arriving a turn (windows 3 and 4): bread 2.4 to 3.3, salted fish 0.5 to 1.9, cured meat 2.6 to 3.0, grain and flour none.
- Local staples are cheap because of cost-plus and subsistence, so the import test cannot fire for them. The one staple that reaches the poor from the sea is bread, at 2 to 3 loaves a turn against a poor ask of 55.

## 4. Idle money
- Money stock and the houses' share (seed 1700): turn 1 62,763 (84%), turn 50 114,731 (80%), turn 100 190,891 (84%), turn 150 273,381 (86%), turn 200 362,788 (89%); 43 houses, none failed. Six-seed scorecard: 0.915. The houses gain about 1,400 a turn net.
- **Where it goes** (flows a turn, turns 101-200): owner draw to the high class 640 to 750 (`engine.py:1461-1480`, 25% of a gain, `config.py:1584`); works labour 70 to 89, construction 19 to 35, shop works 11 to 14, housing 16 to 28 (the Governor's), censos about 2 to 4. About 5% of the net gain goes to works. Licences: 0 (no FOUND with the rule off).
- **What keeps a rule house from founding a staple works:** `RULE_FOUND_ON = False` (`config.py:619`; the call is gated at `obras.py:522`). With it on (`agent_actions.py:4080-4132`) a house founds only if the good has averaged 1.5 x base over 6 turns (`:4101-4103`), no founding of that trade in 12 turns, the house runs no works of that kind, has the Governor's favour (60, `politics.py:37`; the gift is at most 25% of its cash, `:29`) and cash for licence + work + 6 turns of running costs. Cash is not short: a new bakery in timber is 500 licence + 500 work; the bakery owner alone holds 12,000 to 20,000. The price test is what stops it: bread, flour and grain are never dear after turn 35.
- With it on (seeds 1700 and 42) the founded works are: 1700, labranza x2 (turns 8, 35), no bakery, no mill; 42, panadería (12), molino x2 (15, 30), pesquería x2, saladero x2, labranza (126), plus smithies, cisterns, confectioners and smokehouses (the luxury founds mostly happen by turn 35). Six seeds: poor food 0.665 (from 0.590), contentment 0.676, but 3 of 6 seeds lose a house (0.50 on average at the end).

## Findings
1. **The bakery's sold-out test cannot fire for a house that keeps stock (run).** `workshop.py:181-184` counts a "sold out" turn only if sold something and the shelf is at 2 or fewer; `post_sell_orders` keeps `target_inventory` back (`workshop.py:439-444`), and the profile gives `int(1 + (1-beta)*4)` (`profile.py:130`): the bakery's is 3 (beta 0.3). So the shelf is always 3 or more, `_sold_out_streak` stays 0 (observed: `so 0` at every sample, turns 40-120), the capacity step of 7 (`config.py:709`) never comes and the price `clearance_adj` stays 1.02. It grew from 6 to 13 only in turns 10-50 while the shelf happened to be low. Bread is sold out nearly every turn the whole time. Probe: set the bakery's target to 1 (four seeds, 200 turns): poor basic food 0.591 to 0.682, bread basket 0.46 to 0.73, no house failed; flour falls (0.80 to 0.32) because the mill is the next cap. With the mill's cap doubled as well (`MAX_ABSOLUTE_WORKERS` 80): 0.707, and population ends lower (22,300 against 24,900). One direction: let the grown-bakery test read what the market was short of (`market.needs_short`/`unmet`) and not the house's own shelf. Same test in `mill.py:185-188`. (AMBER)
2. **Each stage of the chain is at a fixed ceiling (run).** Farm land 22 (`config.py:752`), mill and bakery hands 40 (`config.py:707`), fish farm the same (seed 1700: 21 of 22 fields; Saladero at 27 of 40). Probes (four seeds): `MAX_ABSOLUTE_WORKERS` 80 gives poor 0.604 (middle 0.781, high 0.693); `LAND_MAX_FIELDS` 40 gives 0.583 (no help alone: grain is not the stop). A single house per stage is also the structure: nothing starts a second bakery. (AMBER)
3. **Prices carry no scarcity signal for the staples (run).** Bread at 0.5 to 0.65 of base while sold out in 78 to 95% of turns: the price follows cost, not the queue. That is why neither the farm's expand test (1.15) nor the founding test (1.5) fires, and why imports look dear. A figure that reads "price" as "how short" is wrong for these goods. (AMBER)
4. **Grain and flour are not importable by any path (read).** Not in `BODEGA_STOCK_GOODS` (`config.py:1453`) nor `IMPORT_GOOD_PORTS` (`config.py:1481`), and the spread rule cannot fire at their prices. Probes (four seeds): spread bar at -0.7 poor 0.586 (high 0.682, one failed house); with a 30-unit order cap, 0.625 and population falls to 18,900, two failed houses; `IMPORT_MARKUP_FACTOR` 1.3, 0.570 and 8 failed houses. Imports by price spread hurt the local houses before they feed the poor. (AMBER)
5. **The stimulus food adds bread to a reserve nobody can buy from (read).** `governor.py:830` adds bread to the endowment and `:839` charges the treasury, but bread is not in `TOWN_SUPPLIES` (`resources.py:448`), so `fill` cannot draw it. Not reached in these runs (the ratchet was never in "stimulus": 126 investment, 45 normal, 29 austerity turns on seed 1700), so not harm today. (AMBER, dormant)

## Your view: the changes with the most leverage (not built)
1. **Make the staple works grow when the market is short, not when its own shelf is empty** (finding 1; probe +0.09 for the poor on four seeds). Files: `buildings/workshop.py` (and `mill.py`, same test); tests `tests/core` for workshops and capacity; touches no money rule, but moves the golden run (it holds the rule city's figures) and needs an ECONOMY_JOURNAL entry with a scorecard. No save format change if it reads existing fields. Pair with a higher hand ceiling for the staple works only (not `MAX_ABSOLUTE_WORKERS` globally) since the mill then caps at 120 flour.
2. **A second stage of the chain: let a rule house found a mill/bakery on a shortage, not on a 1.5 price** (`RULE_FOUND_ON` with a "short" test, e.g. unmet or sold-out streak for a staple). With the switch on as built: poor 0.665, but three of six seeds lose a house, mostly luxury works. Files: `orders/agent_actions.py:4080` (the dear test), `config.py:619-623`; tests for `rule_house_founds` and the licence gates; money stays inside the city (the licence goes to the treasury, `agent_actions.py:4028`), so conservation holds; the golden run moves; saves already carry licences.
3. **Add flour and bread (and grain) to the sea route** only if 1 and 2 are not enough: add them to `BODEGA_STOCK_GOODS` and `IMPORT_GOOD_PORTS` (`config.py:1453,1481`), at a price set so that it sells after the local stock, not by the spread. Weakest lever by the probes; it touches the importers' cash (EXTERIOR flow, named) and the tariff accounting.
Not a lever: the poor's purse, the fill order, other classes' crowding, or the subsistence rate (x3 gave poor 0.564: more grain, less bread, since the bakery is the stop).

## Acknowledged
None met (K-items concern servers, saves, and the golden run's reach).

## Checked and sound
Money is conserved on every run here (`unexplained` 0.0 on six seeds, baseline and with the switch on). The fill shares a sold-out offer by want, not by wealth. Reserve draws are paid to a named account (CAMPO).

## Not checked
The game UI and the chronicle's words; the 1600 default roster; the cast houses (the brain: this note is the rule houses); a run longer than 200 turns; what the bakery's low target means for the other 42 houses (only the grain, meat and fish chains were looked at: meat and fish bakeries show the same target of 3).

## Asks
- Should the staple works (grain, bread, fish) be allowed to grow past `MAX_ABSOLUTE_WORKERS` 40 and 22 fields, or should a second works be founded instead? The probes show both help; they cost different things.

## Next
Next: Bruno - the poor's basic food in the scorecard (0.590) is a mean of a falling line (0.69 to 0.50 on seed 1700); a figure at the end of the run reads 0.48 to 0.50.
Next: Tomas - the bakery's sold-out test (`workshop.py:182`) against `target_inventory` 3 (`profile.py:130`) looks like a defect.

## State I left
`logs/tracer/` in the worktree (git-ignored): my probe scripts, kept so the figures can be reproduced; delete the folder when done. No tracked file changed. Nothing in `logs/decisions.jsonl` (the clean room sends it to nowhere). Other sessions' files: none seen.

## About my brief
The brief's line "(`TOWN_SUPPLIES` regen and the countryside)" hides that the larger grain source is the subsistence draw in `town.py:398`, not the reserve regen; an ontology line for it would save the search.
