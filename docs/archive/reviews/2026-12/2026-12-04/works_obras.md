# Review: construction-works (book of works + verbs)

Scope: `git diff 0aed41e...116db4c -- obras.py agent_actions.py agents/casa.py tests/test_obras.py config.py`
Worktree: construction-works (HEAD 116db4c)

## Findings

### F1. important: REBUILD/REPAIR text parser accepts extra and conflicting words, picks by dict order (CONFIRMED, ran)
- `agent_actions.py:253-261` (parse_action, WORKS_VERBS branch)
- Defect: building and material are found with `next(... re.search(word, rest))` over the alias dicts, so the first alias in *dict order* wins and nothing else in `rest` is checked.
- Scenario (ran): `REBUILD farm mill stone` -> farm/stone; `REBUILD mill stone thatch` -> mill/**thatch** (the agent wrote stone first); `REPAIR mill stone extra words` and `REBUILD mill stone please` accepted. Checklist item 4 requires extra words to be refused. Note `cal y canto` contains no building word, but any free text that happens to contain `campo`, `taller`, `wood` etc. is silently read as an order.
- Fix: tokenise `rest`, require exactly `<building>` (REPAIR) or `<building> <material>` (REBUILD, multi-word `cal y canto` handled first), and return None on any leftover or second match. Also refuse `material` on a JSON REPAIR (currently `{"verb":"REPAIR","where":"mill","material":"granite"}` passes silently).

### F2. important: WORKS_MATERIAL_CASH_SHARE is a per-good cap, not a cap on the work; a work posts bids for over 2x the house's cash (CONFIRMED, ran)
- `obras.py:117-129` (`want`), called once per resource from `agents/base.py:134-151` via `agents/casa.py:220`
- Defect: each good is capped at 50% of cash independently (at *base* price, while bids go up to the price ceiling), and the whole multi-turn material bill is bought at once, although the means gate (`agent_actions.py` `_works`, `first_turn_cost`) only checks one turn's share.
- Scenario (ran, seed 1700, Casa Aguirre, gold set to first-turn cost + 5 = 255, `REBUILD workshop stone`): buy orders for the work totalled 535 PoE at base price (210% of cash); gold went 255 -> 67, then 274 -> 11 two turns later. No negative gold (market.py caps fills at gold), but the house is stripped to near zero, so its wages and labour compete for the rest; a house with thinner income goes bankrupt mid-work. A stone work (5 goods) can bid 250% of cash.
- Fix: compute the cap once for all goods of the owner's works (share the WORKS_MATERIAL_CASH_SHARE budget across goods, valued at the bid price), and/or buy only what the next turn of work needs (pace purchases to `(done+1)/turns`).

### F3. important: no way to cancel or time out a work; a stalled work blocks the building, and for rule houses all works, for ever (CONFIRMED by reading; stall cause PLAUSIBLE)
- `obras.py:187-213` (`advance`), `obras.py:304` (RULE_WORKS_MAX_OPEN), `agent_actions.py` `_works` rate gate
- Defect: a work waits whenever materials are short or `owner.gold < pay`, with no age limit, no CANCEL verb and no refund/abandon path; meanwhile the rate gate refuses any other work on that building, and `rule_houses` skips a house with `RULE_WORKS_MAX_OPEN` (1) open works.
- Scenario: a rule house whose cash allowed stone opens a stone rebuild; cal is not available (the known Calera failure) or the house later cannot cover a turn's labour. The work never finishes, the building stays razed (0 output) and the house never repairs its other damaged buildings. A bankrupt owner's work is likewise skipped (`obras.py:189`) indefinitely. The materials already drawn in are sunk.
- Fix: add a `WORKS_STALL_TURNS` in config after which the work is abandoned (materials drawn stay sunk or return to inventory, building keeps its old condition, `open_works` and `b.work` cleared), and/or let rule houses fall back to a cheaper material; expose a CANCEL/ABANDON verb for agents.

### F4. important: the work consumes production inputs and counts them as available (PLAUSIBLE)
- `obras.py:126-127` (`want`: `held` = whole house inventory) and `obras.py:191-199` (`advance` takes any stock of a needed good)
- Defect: the house's stock of `piedra`, `cut_timber`, `teja` etc. is treated as free for the work, though a building of the same house may need it as input (the Calera's recipe is `piedra: 2`, resources.py:412) or as stock to sell.
- Scenario: the Calera house rebuilds in stone (23-75 piedra): `want` sees its piedra input stock and buys nothing extra; `advance` then draws that stock into the work after the market clears, and the Calera has no piedra to burn next turn, making the cal shortage that stalls stone works (F3) worse.
- Fix: subtract the buildings' own `desired_purchase`/input reserve from `held` in `want`, and in `advance` draw only stock above that reserve (or keep a separate work store that purchases go into).

### F5. nit: rule-driven houses write a refused decision to DECISIONS_FILE every turn they cannot afford a work (CONFIRMED by reading)
- `obras.py:313-321` -> `agent_actions.apply` -> `_decide` (`agent_actions.py:189-204`)
- Defect: the material fallback calls `aa.apply` up to three times (stone, timber, thatch) and each refusal is appended to the agents' decisions log as if a house had decided it.
- Scenario: under the 1586 start most rule houses have unsound buildings; a poor one logs up to three "means" refusals per turn for the whole run, swamping the AI houses' gate statistics.
- Fix: pre-check with `_DRY`/`preview` (or compute affordability with `obras.first_turn_cost`) and call `apply` only for the material that will pass, or tag rule-driven decisions so they can be filtered.

### F6. nit: HIRE/FIRE on a razed building passes its gates but has no effect (PLAUSIBLE)
- `agent_actions.py:639-644` (`_execute` HIRE/FIRE `where` filter) vs `agents/casa.py:265-270`
- Defect: no condition check, so `HIRE 4 workshop` on a razed workshop is reported as applied, and `produce_and_sell` zeroes the hands again.
- Scenario: an AI house sees "passed" and keeps hiring into a ruin.
- Fix: in the HIRE path, refuse with gate "legality" when every matching building is razed ("en ruinas: REBUILD").

### F7. nit: `work["paid"]` values materials at today's market price, not at what was paid (CONFIRMED by reading)
- `obras.py:199`, shown in the "work_done" event (`obras.py:226-227`)
- Defect: materials the house made itself or bought turns earlier are booked at the current market price, so "termina su taller ... (N pesos)" is not the house's real outlay. Reporting only; no money moves.
- Fix: label it "valor" or track the purchase cost; low priority.

### F8. nit: REBUILD accepts downgrades and full-price rebuilds of a damaged building (CONFIRMED by reading)
- `agent_actions.py` `_works` (legality gate: only "sound in that material" is refused)
- Defect: `REBUILD workshop thatch` on a sound stone workshop, or a full timber REBUILD of a damaged timber workshop (4x a REPAIR), passes. It matches the written design ("not already sound in that material"), but neither is offered in the briefing (`_works_open` only offers upgrades and REPAIR), so the agent path and the grammar differ.
- Fix: either refuse a downgrade of a sound building and point a damaged same-material REBUILD to REPAIR, or document it as intended.

### F9. important (tests): several new gates would survive their removal (CONFIRMED by reading)
- `tests/test_obras.py`
- No test that labour is withheld when `owner.gold < pay` (`obras.py:206`): removing that check lets gold go negative and every test still passes (the 60-turn money test only checks "unexplained" flows, and `owner.gold -= pay` is balanced by `ledger.household`).
- No test that labour waits for materials (the `share_in >= (done+1)/turns` pacing).
- No parser-refusal tests for extra/conflicting words (F1) or for the cash cap (F2).
- `test_rule_houses_repair_first_and_pick_material_by_cash` has two branches on `farm_or_mill is None`; with a fixed seed only one runs, so either "repair first" or "rich: stone" is never exercised. Its `a.open_works[0]` also assumes the house had no open work.
- No test that a razed building pays no overhead (`agents/casa.py:324`).
- Fix: add one test per gate: set gold below one turn of labour with materials stocked and assert `turns_left` unchanged and gold >= 0; stock only part of the materials and assert no labour paid; parser refusals; build the farm/mill case explicitly so both rule-house branches run.

## Clean on checklist
- Money: labour goes `owner.gold -=` and `ledger.household(PAY_STRATUM["construction"], ...)`, gated on `gold >= pay`; materials are bought through the market (no direct charge), and drawing them from inventory charges nothing, so no double charge. `Casa.add_building(pay_construction=True)` now raises instead of paying nobody; all callers pass False.
- No module numbers of consequence (costs, turns, shares, odds in config.py). `start_1586` uses its own `random.Random("<seed>-<salt>")`, deterministic and not moving the main generator.
- Lowercase verbs, Spanish aliases and JSON orders parse; unknown materials/buildings are refused; `order_text` round-trips; the decision schema gets a `material` enum.
- A "new" building is not attached (not in service) until `_finish`; razed buildings skip hiring, production and overhead.

## Verdict (my scope): MERGE WITH FIXES
Required before merge: F1 (strict parse), F2 (one cash cap across goods / paced buying), F3 (stall limit or abandon path, at least for rule houses), F9 (tests for the labour cash gate and the materials pacing). F4 is recommended before the next branch turns the Calera on; F5-F8 can follow.
