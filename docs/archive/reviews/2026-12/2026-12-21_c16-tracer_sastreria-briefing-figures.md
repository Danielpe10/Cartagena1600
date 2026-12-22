# c16-tracer — the sastreria briefing page: "hands can make 8", "each takes 1.67 cloth", the projection — 2026-12-21
**Status:** AMBER — the path reproduces hop by hop; two lines mislead a reader (the building table's "can make / each takes", and the projection's "cash change"). No gate reads a wrong figure for the decision it takes.
**Level:** 1 (trace, no change). **Round:** 1. **Took:** about 25 min.
**Looked at:** commit d17855d on briefing-budget-review; tree has other sessions' edits (docs/project/DECISIONS.md, tools/agent_quiz.py), left alone.

## Bottom line
The engine's production multiplies by the owner's tools (x1.88 at turn 23); the building table and the hire gates leave tools out, so "hands can make 8 / each takes 1.67" are the no-tools figures, while the house really made 15 at 0.93 cloth a piece (the margin line is the true one). The cash column of the projection counts the input store the rule buys up (4 turns of use), so FIRE looks best and HIRE worst when by worth the order is reversed.

## What I ran
Free run, the one the caller named for Python: 1586 start, seed 1700, scenario cartagena_1600, cast Casa Aguirre / Compania de Algodon / El Gobernador on `agent_eval.scripted`, to turn 23, before the turn's orders (scratch scripts, clean_room, decisions file and journal to devnull). The projection table matched the briefing line for line (33/+261, 37/+225, 31/+314).

## Findings
1. **Table says 8 and 1.67; the engine does 15 and 0.93** (run).
   - Production: `c1600/buildings/workshop.py:333-348`: batches = 22 // 3 = 7 (recipe clothing: 2 cloth, 3 workers, 1 out); `fin_made = int(batches * output_qty * total_eff)`, `total_eff = capital_eff(1.0) * tools_eff * NPC_PRODUCTIVITY_MULT(2.0) * skill_mult(1.0) * damage(0.6)` (`:346`). `tools_eff` (`base.py:430-467`) = 1 + min(tools_held_after_wear/3, 1); Casa Aguirre held 2.63 tools after wear: x1.876. 7 x 1.2 x 1.876 = 15.76 -> 15. Cloth used 7 x 2 = 14.
   - Table: `agent_actions.py:633-643` and `hands_used` `:592`: eff = capital * 2.0 * skill * 0.6 = 1.2, **no tools**, so can_make = 7 x 1.2 = 8; takes = 2/1.2 = 1.67; enough_for = int(56/2) x 1.2 = 33. The margin line (`cerebro_cartagena.py:430-435`) divides by the made/batches yield actually seen (15/7 = 2.14): 2 x 9.17 / 2.14 = 8.6. The comment there (`:426-429`) says the bare recipe once misled; the table repeats the half-fix (skill, damage, capital, but not tools).
   - Left out of the table: tools (the owner's stock is shared by every building of the house and wears 0.1 a batch, so it swings from turn to turn: held 2.6 then 1.8 then 0.8 over turns 23-25). Not left out: damage (0.6 counted), skill (1.0, no effect here), batches (counted). `STAPLE_LABOUR_MULT` has no entry for clothing.
2. **Gates (read, and run for the figures)**: the HIRE input gate (`agent_actions.py:1006-1007`) compares enough_for (33) with can_make (8); both leave tools out, so the ratio 4.1 matches the real one (60 pieces of cloth against 15) and the decision is right. Wording of its refusal ("sus N brazos pueden hacer X") would carry the no-tools figure. The use gate (`hands_used` `:608-610`) caps `made` at the no-tools `could`, so tools lifting output 1.88x hide up to 47% idle hands from `AGENT_HIRE_MIN_USE` (0.8): hands starved of input down to 4 of 7 batches (8.6 pieces) still read as 100% used. The input gate catches that case first, so this is a latent gap, not a wrong refusal seen. The Input line is true: "uses 14 now" = 2 x 7 (`cerebro_cartagena.py:472-473`), "26 at full strength" = 2 x (40 // 3 = 13).
3. **Why the marginal hand is poor in the projection** (run, three turns each from `_project`, `agent_actions.py:2587-2613`):
   - **Batches**: 22 hands = 7 batches with 1 hand left over (so "all busy" is slightly false); 26 = 8, 18 = 6. Four hands buy exactly one batch (3 would too).
   - **Tools**: made falls 13, 11, 9 with no change and 15, 12, 10 with HIRE: tools held 1.9 -> 1.2 -> 0.5 and are not restocked inside the projection. The extra batch gives only +2, +1, +1 pieces.
   - **Cash column counts stock**: the cloth store is held at 4 turns of use (`workshop.py:134`, `BAKER_DESIRED_INVENTORY_TURNS` = 4): 56 (do nothing), 64 (HIRE), 48 (FIRE). 8 cloth x 9.17 = ~73 PoE is cash tied up (HIRE) or released (FIRE). Worth, not cash: HIRE about -36 + 73 = +37, FIRE about +53 - 73 = -20 against change nothing. The table ranks FIRE 4 first (+314) and HIRE last (+225); by worth HIRE gains and FIRE loses. `unsold at end` shows the sale side (1 and 2), not the store of inputs.
   - **Damage** scales every batch by 0.6 but costs the extra batch nothing extra; **demand** is not the limit (sold = made each turn, price 24 -> 28).
   - "Room to hire 18 more" (`cerebro_cartagena.py:357`) is cap 40 minus 22, the hiring ceiling `_capacity_top`; it says nothing about output at 60% or about batches (18 more hands = 6 batches, 12 more cloth a turn). Honest as a ceiling, misleading as an invitation.

## Which briefing line is false or misleading
- Building table "hands can make 8 / each takes 1.67 cloth / enough for 33" (and the gate message built from it): no-tools figures; the engine made 15 for 14 cloth. Misleading.
- Projection "cash change": counts the input store; misranks HIRE and FIRE here. Misleading.
- "all busy" at 22 hands of a 3-hand batch: 21 are busy. Slightly false.
- Margin, Output, Input lines: true.

## What a change would take (not made)
`buildings_table` and `hands_used`: include the tools factor the engine applies (the owner's tools_eff, or the made/batches yield seen last turn, as `_economics` does). Covered by `tests/agents` (briefing and gates) and `tests/core` golden for the gates; touches the order gates (level 3 file, `c1600/orders`). The projection: add worth (cash + stock) beside cash in `_measure` (`:2575-2584`) and the table at `:2707`; the briefing budget test (`tests/agents/test_briefing_bound.py`) covers its size.

## Acknowledged / Checked and sound / Not checked
Acknowledged: none met. Sound: Margin, Output, Input figures; the gates' ratio. Not checked: other seeds, scenario default, other buildings, the effect of tools restocking in the live run.

## Next
Next: Bruno - the building table says 8 can be made and the same page says 15 were made.
Next: Tomas - FIRE 4 ranks first in "cash change" because 8 cloth of store is not bought; no worth column.

## State I left
Scratch `_crew_scratch/walter/` deleted. Nothing written in logs/ (decisions file and journal sent to nowhere). Others' files seen and left: docs/project/DECISIONS.md (modified), tools/agent_quiz.py (untracked).

## About my brief
The brief's line number for the full text (109) was not needed; the run reproduces the page.
