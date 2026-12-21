# c16-tracer (Walter) — why Minas del Chocó loses its income to storage and fails — 2026-12-18
**Status:** AMBER — the path reproduces hop by hop; the mine has one buyer that takes 0.3 to 1.5 units a turn of what it makes, and it pays a holding fee on the rest.
**Level:** 1 (a trace; no diff reviewed). **Round:** 1 on this topic. **Took:** about 45 min.
**Looked at:** commit c0ce051 on branch `house-failures` (main aac6ffc plus a docs commit). The working tree is NOT clean: `c1600/sim/config.py`, `c1600/sim/engine.py`, `tools/water_probe.py` were modified by someone else during my work (a switch `OWNER_DRAW_CARRIES_LOSSES`, default False, and the owner draw moved into `engine._owner_draws`), plus `tools/failure_probe.py` and two `scriptoutputs/eval_econ_owner-draw-carry.*` files. I left them alone. My first traces ran on the committed engine (the draw at `engine.py:2677`); my later runs ran on the edited one with the switch off. Seed 1700 ended at the same -157 gold in both, so the switch off changes nothing I saw.

## Bottom line
In seed 1700 the mine is bankrupt at turn 77 (gold -36 at the end of turn 76) because it holds about 280 to 350 units of gold dust (about 23,000 PoE at base price) that nobody will buy, and it pays a holding fee on them every turn: storage and bodega fees are 7,177 of its 9,716 PoE of outflows (74%). Wages are 3%, the owner draw 16%. The dust cannot be sold because the only regular buyer is one mill (Casa de Moneda), the Crown does not buy dust, and merchants bought it once (turn 1). In the other failing seed I looked at (123) the same chain stops the sales a different way: the mill's own bars back up behind the Crown's 2-bar-a-turn purchase.

## What I ran
All with the interpreter the caller named, `PYTHONUTF8=1`, inside `golden.clean_room()`, `config.START_1586_THIRDS = True`, `SimEngine(seed=..., verbose=False, scenario="cartagena_1600")` (39 houses), rule-only (no cast). Scripts and outputs are in this worktree's `logs/` (`_tr_*.py`, `_tr_*.json`, `_tr_sum_*.txt`): a per-turn trace of the mine (a hook on `Agent.__setattr__("gold")` that attributes each change to file:function:line, as `tools/failure_probe.py` does), the trade log for gold dust, and a summary over seeds 1700, 55, 123, 42, 7, 11 for 200 turns. `tools/failure_probe.py --seeds 1700 --turns 120` agrees with my trace: Minas del Chocó fails at turn 77.

**A figure that disagrees with yours:** on this tree I get failures at 1700: turn 77, 123: turn 136, and seed 55 does not fail at all (gold 605 at turn 200; `failure_probe.py --seeds 55,123 --turns 200` also shows no row for 55). Your 103 / 150 / 192 I could not reproduce. Seeds 42, 7, 11 survive in mine as in yours. I do not know what differs (a different start, a `--set`, an older tree?). Check before quoting turn numbers.

## The path, seed 1700
1. **What it makes.** One farm of the gold chain, `Casa` with licence `farm` (`engine.py:259`, built `engine.py:~500-517`): land 22, `yield_per_field` 0.4 (`resources.py:749`), `NPC_PRODUCTIVITY_MULT` 2.0 (`config.py:1575`), times rain and crew (`buildings/farm.py:281-290`). Observed `production_this_turn`: 20.0 (turn 38, 22 hands), 14.6 (t39), 10.0 (t43, 17 hands), 19.0 (t44); 158 units in 120 turns in all. It makes nothing for 37 turns: the farm is `razed` in the 1586 start (condition `razed` until turn 37, `casa.py:276-279`, `obras.py:126`), so it has 0 hands; it also starts with 270 dust in the store (`engine.py:508-517`, preload). From turn 47 the hands are cut to 1 (nosale streak 3 plus stock over twice the weekly yield, `farm.py:206-220`), so output is about 1 a turn after that. Wages are small: `base._deduct` 33 to 21 a turn with 22 to 14 hands, then 2 (1.5 a hand, `config.py` `WORKER_UPKEEP`).
2. **Who buys it (turns 1-80, trade log for gold dust).**
   - Merchants (Stage 2.5, `market.py:617`, paid at `last_price` 80, `MERCHANT_WHOLESALE_FACTOR` 1.0): 24.3 units, 1,942 PoE, all on turn 1, never again. After turn 1 `Merchant.desired_purchase("gold_dust")` reads 0.0 to 0.1 for all five merchants at the end of turns 1-12 (`merchant.py:693-760`: the spread after losses and tax is under the minimum). I did not trace why turn 1 differs: CANNOT TELL.
   - Casa de Moneda (the gold chain's only mill; id 46), through `_fill_raw_agent_trades` (`market.py:778`, settle at 897-902): 52 units, 4,531 PoE, on turns 38 (8), 39-42 (2 each), 43 (12), 57 (24). Its bid is `per_turn x MILL_DESIRED_INVENTORY_TURNS (4, config.py:708) - held`, where `per_turn = max(2, batches x 2)` and `batches = workers // 2` (`mill.py:135-146`): 3 hands bid for 2 to 8, 6 hands for 24. It bids nothing at all before turn 38 (its mill is razed too) and nothing on turns 44-56, because its own bars (10 to 31) are over the back-pressure line `batches x output x 4` (`mill.py:141-144`).
   - The Town's free dust (`TOWN_GOLD_DUST_REGEN` 3 a turn, `config.py:246`) also fills the mill's bids: 18 units to Casa de Moneda in 80 turns.
   - The Crown: 0 units of dust. `CROWN_BUYS = {"gold_bar", "gold_coin"}` (`config.py:520`); the Crown buys the mill's bars (173 in 120 turns, paid at 175 under `CROWN_GOLD_BUDGET_PER_TURN` 500, `config.py:521`, `market.py:436`: `floor(500/175)` = 2 bars a turn at most). The mine also lacks the `industry` licence `crown_purchases` asks for (`market.py:432`).
   - Unsold: the stock goes 245.7 (turn 1) -> 261 (t40) -> 300 (t50) -> 303 (t56) -> 289 (t77), plus 27 to 56 units in a bodega. The mine posts an ask of 80 (`farm.py:337-338`, `359`), under the mill's bid ceiling of 112 (`config.py:168`): price is not what blocks the sale; there is no bid.
3. **Why the fees are large.**
   - Open-air stock: `pay_storage_costs` (`houses/base.py:187-226`) charges `qty x BASE_PRICES x RESOURCE_STORAGE_VALUE_RATE` on every unit held more than `STORAGE_FREE_TIER_TURNS` (2, `config.py:1403`) turns. For dust: 80 (`resources.py:199`) x 0.005 (`resources.py:993`) = **0.40 PoE per unit per turn**. Observed -98 a turn on 245.7 units (turns 5-31), -116 to -121 on about 300 (turns 47-55, 61-77). Total over turns 1-76: **-6,550**. Any sale of the good resets the hold counter for the whole stock (`base.py:290-294`), which is why turns 38-46 show no storage charge, and why the charge restarts at turn 47.
   - Bodega: `Bodega.collect_fees` (`buildings/bodega.py:293-307`) charges `qty x BASE_PRICE x BODEGA_STORAGE_FEE_RATE` (0.008, `config.py:1412`) = **0.64 PoE per unit per turn**, with no free tier, on whatever the house deposited. A house deposits what is over `land x yield x BODEGA_DEPOSIT_EXCESS_TURNS` (3), about 26 units for this mine (`engine.py:2965-2985`, `config.py:1498`). Observed -17 a turn on 26.9 units, -35 on 54. Total -627. A bodega unit costs 60% more than an open-air unit; the owner exemption (`config.py:1418`) only helps a house that owns a bodega, and the mine owns none.
   - The fee is on value, not on bulk: dust is 80 PoE a unit, so 0.5% a turn of 23,000 PoE of unsold stock is 116 a turn, about as much as the mine earns in a good week. RESOURCE_STORAGE_VALUE_RATE for dust (0.005) is higher than for bars (0.004) and coin (0.003) (`resources.py:993-995`), although all three have the "negligible storage cost" comment.
4. **What `engine:run_turn` takes.** The owner draw: 25% (`AGENT_PROFIT_HIGH_FRAC`, `config.py:1583`) of the gold a house gained in the turn, with no memory of losing turns (`engine.py:2671-2678` committed; now `_owner_draws`, ~`engine.py:1446`). On the mine it fell only on the sale turns: t1 446, t38 152, t43 295, t57 480; total **-1,535**, which is 24% of its 6,473 of sales. Before the turn-57 sale (+1,920) the mine had lost about 2,000 to fees over 13 turns with nothing drawn back.
5. **Is there a stop in the Crown or another buyer that explains the early peak?** No. The peak (3,590 at turn 1) is the one-off merchant sale (+1,942, `market.py:617`), less 446 owner draw, 124 spent on inputs (`market._fill_raw_buys`, `market.py:746`) and 25 for the rebuild (`obras:advance`). The Crown never bought dust at any turn. After turn 1 nothing sold until turn 38: mine and mill are both razed, and then the fees run: gold 3,590 (t1), 3,340 (t6), 917 (t30), 72 (t37).

Money: sales 6,473 + three loans of 275 (`CREDIT_LOAN_AMOUNT`, `config.py:1710`; turns 56, 72, 74) = 7,298 in; out 9,716 (storage 6,550, draw 1,535, bodega 627, wages 305, loan repayments 308, rebuild 100, inputs 124, other 167). 2,251 + 7,298 - 9,716 = -167; observed -157.

## Which cause dominates
**The holding fee on unsold dust**, in seed 1700: 74% of outflows, against 16% draw and 3% wages. It takes 3,000 PoE (3,590 -> 72) before the mine has had one chance to sell, because mine and mill are razed together until turn 37 in the 1586 start. Revenue never catches up because the mine can make 10 to 20 units a turn when staffed and its one buyer takes 2 to 6.

## Seeds that survive, and seed 123 (200 turns; `logs/_tr_sum_*.txt`)
| seed | fails | production | sold to mill | sale revenue | storage | bodega | draw | gold at 200 |
|---|---|---|---|---|---|---|---|---|
| 1700 | t77 | 158 (t1-200) | 52 | 4,532 | -6,556 | -627 | -1,535 | -157 |
| 123 | t136 | 233 | 115 | 9,607 | -3,054 | -7,100 | -2,755 | -154 |
| 42 | no | 326 | 141 | 11,740 | -5,154 | -6,298 | -3,430 | 200 |
| 55 | no | 284 | 214 | 17,595 | -9,065 | -7,724 | -5,283 | 605 |
| 11 | no | 405 | 208 | 17,041 | -4,016 | -11,830 | -5,073 | 275 |
| 7 | no | 268 | 310 | 26,857 | -1,743 | -10,594 | -7,198 | 12,152 |

Fees (storage + bodega) are 60% to 70% of what the mine takes in sales in every seed except 7. Survivors end near zero too (42: gold 8 at turn 100; 20 at turn 120), so they shrink as well, as you saw. In seed 123 the sales stop at turn 61 (13 units in turns 61-100, 0 after): the mill's bars are 44 (t62), 100 (t100), 40 (t130), over its back-pressure line (`mill.py:141-144`), so it posts no bid for dust (observed: no dust bid at turns 62-130); the Crown clears 2 bars a turn (`market.py:436`) while the mill's bar output is larger. The mine, on 1 hand, still pays about 8 a turn on its 19 units of open stock and bleeds out by turn 136.

## Findings
1. **AMBER, read and run.** The gold chain has one dust buyer and its intake is set by the Crown's bar budget: `CROWN_GOLD_BUDGET_PER_TURN` 500 / bar price 175 = 2 bars a turn (`config.py:521`, `market.py:436`) = 4 dust a turn at most in steady state, against 10 to 20 a turn from the mine staffed (`farm.py:281-290`). Dust is never bought by the Crown (`config.py:520`). Repro: `logs/_tr_chain.py`, `logs/_tr_123.py`. Direction: the mine's sale depends on a downstream budget it cannot see; the sizes (mine yield, mill capacity, Crown budget) were never set against each other.
2. **AMBER, run.** A holding fee on a stock the house cannot sell: 0.40 a unit a turn open-air, 0.64 in a bodega with no free tier, on an 80 PoE good (`base.py:213-221`, `bodega.py:303-306`, `resources.py:993`, `config.py:1403,1412`). The farm also hires 22 hands into a stock of 245 (`farm.py:206-231`: the gate counts nosale turns, but the first turn of a sale resets it, and the stock is only 'critical' at more than twice the weekly yield after 3 no-sale turns). Direction: bodega costs more than open air for the same unit.
3. **AMBER, run.** The owner draw takes 25% of every winning turn and nothing comes back for the losing turns before it (`engine.py:2671-2678`; 1,535 in seed 1700, 24% of sales). Someone is already testing a carry switch in this tree. Not the main cause here (16%).
4. **AMBER, run.** In the 1586 start the mine and the mill are razed until turn 37 (seed 1700), 26 (seed 7), 18 (seed 55), 1 (42, 123, 11); the mine pays 98 a turn for stock it cannot sell for 32 turns. Seeds are differently hit by this; 1700 is the worst I ran. Not the cause in seed 123.
5. **AMBER, run.** Turn numbers I get (77 / none / 136) differ from yours (103 / 150 / 192) on the same seeds. See "What I ran".
6. **Small, read.** `RESOURCE_STORAGE_VALUE_RATE` comments say gold storage is "negligible" (`resources.py:993-995`), yet the value-based fee makes dust the costliest good to hold per unit among the three gold goods.

## Acknowledged
None met (I read `crew/ACKNOWLEDGED.md`'s scope only for the gold chain; nothing named it).

## Checked and sound
The fee arithmetic: 245.7 x 80 x 0.005 = 98.3 (observed -98); 54.1 x 80 x 0.008 = 34.6 (observed -35); the money sum above closes to 10 PoE. Every flow on the path has a named site; no unnamed money moved.

## Not checked
Why merchants bought dust only on turn 1 (the spread inputs). Why seed 55 does not fail here though it does for you. Seeds other than 1700 and 123 turn by turn. A run with the brain or a player. The effect of any change (you asked for the mechanism only). `docs/project/DECISIONS.md` and `crew/ACKNOWLEDGED.md` were not read in full.

## Asks
- Which run gave 103 / 150 / 192? (Options: a different `--start`, a `--set`, an older tree.)

## Next
Next: Bruno - the Crown's gold budget (500 a turn, 2 bars) against the mine's 10 to 20 dust a turn and the mill's 3 to 21 hands: three figures that do not meet.
Next: Tomas - the mine hires 22 hands at turn 38 with 245 units unsold and sheds them one a turn; looks like a defect in `farm.decide_hiring`.

## State I left
Scratch is in this worktree's git-ignored `logs/` as you asked (`_tr_*.py`, `_tr_*.json`, `_tr_sum_*.txt`, `_tr_probe1700.json`); I did not delete it, you may want it. Other people's changes seen and left: the three modified files and two `scriptoutputs/eval_econ_owner-draw-carry.*`. No code edited; git used read-only.

## About my brief
The brief says scratch goes in `_crew_scratch/`; the caller named `logs/`, which I followed. The brief gave no way to know that the tree may change under a run; a checked-in commit id in the probe's output would have told me.
