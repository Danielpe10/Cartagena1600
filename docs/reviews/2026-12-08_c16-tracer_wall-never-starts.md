# c16-tracer - why the city wall never starts in live runs - 2026-12-08

**Status:** AMBER - nothing is broken: the wall waits for a treasury of about 700 to 800 pesos, and a 1586 start with the Governor in the cast reaches it only at about turn 41 or later. The gap is that no run or log tells the reader why the wall is waiting.
**Looked at:** commit b3c6d25 (main), read in the live folder; probes ran in the `rq` worktree (branch `rebuild-quote`, HEAD b3c6d25, which already held three other uncommitted edits to `brain/house_memory.py`, `orders/agent_actions.py`, `sim/config.py`: not mine, left alone). The run record `20261208_095054_s1700_1586` was read only.

## Bottom line
The wall is cried (pregon) by the engine on its own, by one test of money only: `treasury >= owed + ceiling + 300` (`muralla.py:333`). In this run the treasury was 59 to 460 until turn 39 and the bar was 683 to 784, so nothing was cried. The run ended at turn 40, one turn before the first pregon: loading its final world and running turns with no cast, the pregon is made at turn 41 (run). No Governor order starts the wall and none is offered; the Governor's brain cannot do it and did not fail to.

## What I ran (all free, offline; scenario cartagena_1600 unless said; the interpreter the caller named)
- Read `turns.jsonl` of the run: treasury, market prices of piedra and cal, `muralla` (turns 1-40).
- Rule-only, no cast (`CEREBRO_PROVIDER=offline CEREBRO_ACTIONS=0 CEREBRO_CAST=`, `clean_room`), `START_1586_THIRDS=True`, a direct `SimEngine` loop printing treasury, the bar (`1.3*(30*piedra+15*cal+150)+300`), and the wall:
  - seed 1700: first pregon turn 58 (treasury 878.6); 12 stretches built by turn 100. Turns 1-45: never.
  - seed 42: first pregon turn 53 (treasury 1185.7); first stretch built turn 59, 4 by turn 70.
- Same, thirds off (the golden city, seed 1700): first pregon turn 36 (treasury 1040.9).
- `SimEngine.load(world_final.sav, force=True)` of the live run (it was saved by another code version, hence force), no cast, 6 more turns: turn 41 `MURALLA_CRIED` (ceiling 383, treasury 833 after the step), turn 42 one bid (291), turn 43 `MURALLA_AWARDED`, in_progress 1.

## Findings

**1. The only gate is the treasury (read + run).** `Muralla.step` (`muralla.py:216`) runs each turn from `obras` (`obras.py:456`, engine step near `engine.py:2321`) and calls `_cry` (`muralla.py:328`). `_cry` returns without a word if: no stretch is "planned"; two stretches are already under works (`MURALLA_MAX_UNDER_WORKS`, config.py:1087); or `governor.treasury < owed() + ceiling + MURALLA_TREASURY_FLOOR` (`muralla.py:333`). `ceiling = (30 piedra + 15 cal at today's market + 150 labour) x 1.3` (`muralla.py:109-116,332`; config.py:1082-1088). `MURALLA_ENABLED` is True (config.py:1080). Nothing else (no date, no licence, no material stock, no order, no `START_1586_THIRDS` check) is tested: `grep START_1586_THIRDS` shows it is read only in `engine.py:723` and the map view. The Governor module does not mention the wall at all.
- In the live run, run: piedra 2.0-2.1, cal 5.65-16.6 (the rise to 10-16 in turns 3-35 is in the log). Ceiling about 383 to 472, bar 683 to 784. Treasury at the end of each turn: 305, 339, 305, 272, 203 ... 92 (turn 12), 59 (turn 26) ... 249, 392, 421, 459 (turn 39), 903 (turn 40). The bar was never met at the step's own moment through turn 40.
- The snapshot's turn-40 figure (903) is after the step (alcabala, tariffs and the strata overflow are added later, `engine.py:2438-2451, 2590-2597`), so even turn 40 does not cry; turn 41 does.

**2. Why the treasury does not climb (run + read).** The Crown's situado (600) equals the garrison (600) every turn (`governor.py:361`; log `situado_received`/`garrison_spend`), so it nets zero. What is left is alcabala (about 110-150 a turn at 3%: "+112.3 PoE alcabala", turn 38) and tariffs against a budget of 126 for guards, patrols, sanitation, housing and escolta, the housing maintenance, and the depot's 4-23. That nets about zero. The rule Governor, when it is not in the cast, raised the tax from 4% to 6.5% (turn 60) and 11.5% (turn 70) and its treasury rose to 536 by turn 20 and 1044 by turn 60 (run, seed 1700). The cast Governor held TAX at 3% (`governor.tax_rate` 0.03 on every sampled turn; the journal shows 5 TAX lines in decisions and the alcabala "now 3.0%"), and spent the lines at their full-effect level (guards 30, patrols 40, escolta 60). Two reasons, not one: the cast Governor taxes less, and he spends more.

**3. The wall's start is not an order, so the Governor cannot start it (read + journal).** `agent_actions.py` has `BID` for houses only (`:155-160`, `:1406`, `:1667` offers it through `muralla.bid_line` only while an auction is open and the house holds the `industry` licence; `muralla.bid` refuses a non-Casa at `muralla.py:177`). The Governor's open orders (`agent_actions.py:1568-1592`: TAX, TARIFF, SPEND per line, DENY, VETO, `_gov_open`) have no wall verb. `grep -i muralla|lienzo|remate` in the run's `brain_journal.txt`: 0 hits (`Walled Spanish port` is the only "wall"); `decisions.jsonl` 0; `summary.md` has the row "Wall stretches built 0 of 24". So the briefing says nothing of the wall, and no BID was ever offered to any house, because no auction ever opened.

**4. Cost against means (read from config + run).**
- Ceiling at base prices about 429 (330 x 1.3; the config comment says 60 + 120 + 150), at this run's prices 383-472. The pregon needs that plus 300 plus what is owed: 683-784.
- The winning bid in the continuation was 291 (a rule house, about 76% of the ceiling). Treasury pays 20% at the award, 60% over 4 turns of work, 20% at completion (`MURALLA_ADVANCE_SHARE`/`RETENTION_SHARE`, `muralla.py:255-259`). Treasury fell 833 to 245 over turns 41-46 in the continuation, with the other spending included (read from the continued run, not separated).
- If nobody bids, the Crown builds it: 1.4 x materials (42 piedra, 21 cal) and 210 labour, buying at most 10% of the treasury a turn (`MURALLA_ADMIN_TREASURY_SHARE`), so a 400-peso treasury moves 40 pesos of stone a turn.
- Money has to come from the treasury alone (alcabala, tariffs, the overflow levy); there is no loan or Crown grant for the wall.

**5. The wall is a long-run feature; 40 turns is shorter than its start (run).** Rule-only: turn 36 on the golden city, 53 and 58 on the 1586 start (seeds 42 and 1700). The tests that see a stretch built: `tests/test_contracts.py:568` (seed 42, thirds on, 70 turns, `built() > 0`), and the ones that set the treasury to 5000 before `_cry` (`:225`, `:531`). The golden figures count `log.muralla.*` sizes (rule_city.json:63-65, 161), and the golden city cries at turn 36 of 40.

## Smallest options (I change nothing)
A. Run longer: the watched run of about 41+ turns with the same cast opens the wall around turn 41; no code. Moves nothing.
B. Lower `MURALLA_TREASURY_FLOOR` (config.py:1088, 300): the bar falls by that much; the 1586 start would cry at turn 1-5 only if floor 0 and treasury 305 (bar about 390-480): not enough alone. Moves golden `log.muralla.*`, `treasury`, `money_stock`, `houses_gold` (the golden city cries at turn 36 and would cry earlier), and the 1700/42 rule runs. Needs `tools/golden.py --update "why"` and a ruling on what the treasury must keep in reserve.
C. Tell the Governor: add one line to his briefing and orders (near `agent_actions.py:1587`/`_gov_open`) saying "the wall is cried when the treasury holds N: raise TAX or lower SPEND". No new verb; touches the prompt and `tests` on the briefing, no golden figure unless the rule path changes. Tomas to check that the model does not then starve the garrison.
D. A new Governor verb (a standing PRIORITY or "wall line" like SPEND) that sets aside part of the alcabala for the wall. Touches `agent_actions.VERBS` (the ontology and the 40-verb table in CLAUDE.md, the ontology check), the gates, `governor.py`, the golden figures and a ruling (Daniel's, on whether the Governor owns the wall).
E. Show the wait: put `waiting_for` (the bar and the treasury) in `turn_log["muralla"]` (`muralla.py:383`), so the stream and `summary.md` say why 0 of 24. Adds a key, so `log.muralla.leaves/chars` in the golden file move.

## Acknowledged
None met (read `crew/ACKNOWLEDGED.md` not re-listed: no line on the wall).

## Checked and sound
The remate itself works: pregon, bid, award, instalments, completion (continuation turns 41-46; tests above). Money stays explained in the wall tests (`unexplained` < 1.0).

## Not checked
Why the treasury jumps 459 to 903 at turn 40 of the live run (the strata overflow or levy at `engine.py:2590-2697` is my guess, not traced). Whether the Governor model would have taken a wall hint well. The continuation ran on the `rq` code (a different version from the live run's) with no cast: it shows the gate, not the model's play. The `run_turn` step order for `muralla.step` against the treasury top-ups is read, not stepped.

## Next
Next: Tomas - the cast Governor holds TAX at 3% for 40 turns while spending every line at full effect; decide whether that is the intended play or a briefing gap.
Next: Bruno - the 1586 start's first pregon is turn 53/58 rule-only and 36 on the golden city; two cities, one wall clock.

## State I left
Scratch scripts in the session scratchpad (`wallprobe/`), outside the repository. No `_crew_scratch`. The live folder was only read (`world_final.sav` loaded with force). This note is the only file written in the `rq` worktree, uncommitted.

## About my brief
It named `START_1586_THIRDS` and `orders_open` as places to look; neither gates the wall, which is useful to know.
