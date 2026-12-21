# c16-qa — branch hire-glut-gate (5dee303) before merge — 2026-12-08
**Status:** AMBER — the gate does what it says in the cases tried and its two tests catch its removal, but the briefing still projects the HIRE it refuses, the document's replay gives a wrong turn, and the "one batch" floor is one piece and untested.
**Looked at:** commit 5dee303 on `hire-glut-gate` (parent f50c606 = origin/main); working tree clean apart from this note.

## Bottom line
Safe to merge for what it claims about the HIRE order itself: refusal and `orders_open` agree, FIRE is untouched, the gate is reached only by cast agents and the seat. Before or right after merge: (1) the briefing's `options()` table still plays "HIRE 4 <where>" for a house the gate refuses; (2) the document should say the sawmill is refused from turn 14, not 16; (3) the floor "never less than one batch a turn" is one piece, so a house is judged on its warm-start stock after three turns, and no test notices if the floor is removed.

## What I ran
All with the interpreter the caller named, PYTHONUTF8=1, in the branch's worktree; scratch scripts in `_crew_scratch/tomas/` (deleted at the end).
- `tools/build_ontology.py --check`: up to date (5 s). `tools/golden.py`: unchanged (6 s). Full suite not run, at the caller's request (446 passed on this commit, per the caller).
- `tests/test_live_run_1207.py` alone: 10 passed (9 s). The two new tests in reverse order: 2 passed. With `PYTHONHASHSEED=7` and `CEREBRO_CAST="Compañía de Algodón,Cañaveral de Ríos"`: 10 passed.
- Tests of the tests, defect put back in memory by a `-p` plugin (never an edit):
  - gate removed (`unsold_glut` returns None): `test_no_hands_are_hired_to_make_what_is_not_selling` fails. Caught.
  - feed exemption removed: `test_a_good_the_house_feeds_to_its_own_works_is_not_a_glut` fails. Caught.
  - `>` turned into `>=`: the "at the line" assertion fails. Caught.
  - short-log guard removed: the new test and `test_hands_into_a_ruin_are_not_offered` fail. Caught.
  - **batch floor removed** (`max(a_turn, batch)` → `a_turn`): **all 10 pass**. Not caught (finding 3).
- Replay of the real `unsold_glut` on `<Projects>\Cartagena_1600\logs\runs\20261207_160801_s1700_1586\` (turns.jsonl + decisions.jsonl, read only), with the log cut at each HIRE's turn and the store as the log has it at the end of that turn.
- Rule-driven city, `cartagena_1600`, seed 1700, no cast, 12 and 40 turns: which works the gate would refuse each turn.
- Default roster (56 houses), seed 1700, 4 turns: an integrated house with its workshop's good glutted, HIRE by kind.
- `agent_actions.options()` on `cartagena_1600`, seed 1700, after 4 turns, for Cañaveral de Ríos.
- `--speed` formatting for 0, -5, 12.5, nan, inf; PowerShell `-Speed 12.5` under the es-CO culture.
- The commit scanned for home paths, user names, e-mail addresses.

## Findings
1. **The briefing projects a HIRE the gate refuses (run).** `c1600/orders/agent_actions.py:2226` and `:2243` copy the world with the log cut to its last two turns; `unsold_glut` (`:513`) needs `AGENT_HIRE_USE_TURNS` (3) turns, so in the copy it answers None and the HIRE passes. `options()` (`:2314`, move list `:2333`) therefore shows "HIRE 4 farm" with its projected figures next to an `orders_open` line that says "No HIRE for the farm". Reproduction: `cartagena_1600`, seed 1700, clean room, 4 `run_turn()`; for Cañaveral de Ríos `unsold_glut` = (183, 7.5, 3) and `apply(... "HIRE 4 farm")` is refused, while `options(sim, "Cañaveral de Ríos")` prints `HIRE 4 farm  made 170 sold 61 ... unsold at end 249 hands 21`. Breaks the document's "refused, and not offered" (`docs/agents/AGENTS_AND_WORLD.md`, third live run). The idle-hands gate (`hands_used`, `:447`) has the same blind spot in the copy, older than this change. Direction: drop or mark the HIRE move in `options()` when the gate refuses it on the real world, or keep `AGENT_HIRE_USE_TURNS` turns of log in the copy.
2. **The document's replay is wrong for the sawmill (run).** `docs/agents/AGENTS_AND_WORLD.md` (third live run) says the gate refuses "the sawmill's from turn 16". The real function, run on that run's log, refuses Aserradero del Río's HIRE at turn 14 already: 43.8 boards in store against 5.4 sold a turn (line 21.6); then 16, 17 and 25. The cane hires at 4, 6, 9 and 14 are right. (Cutting the log one turn early, turns T-3..T-1, gives exactly the document's "16", so the replay probably read the log one turn off. The log is right: a HIRE recorded at turn T shows its hands in the log of turn T+1.) Direction: say "from turn 14".
3. **The "one batch" floor is one piece, and no test covers it (run).** `agent_actions.py:524` takes `output_qty` from `RECIPES`. No farm good has a recipe, so the floor is 1 for every farm and 1 or 2 for mills. The docstring (`:505`, "so a house that has not begun to sell is not judged on a first stock") and the commit message say more than that. In the rule-driven `cartagena_1600` city (seed 1700) the gate would refuse 11 works at turn 3, 7 of them with no sale at all, on warm-start stock: Madereros del Río 52 timber_log, Horno de Ladrillo 10 bricks, Calera 10 cal, Tejar 12 teja. In the live log Cañaveral de Ríos sold nothing in turns 2-4 and is refused at turn 4 on 267 cane, 179 of them there at turn 1. The rule's own glut test (`c1600/buildings/base.py:280`) measures against what the hands make a turn, not one piece. The mutant without the floor passes all 10 tests. Direction: measure the floor against the building's own turn of output, or let the docstring and the document say "one piece"; add a test either way.
4. **Sales the gate does not count (read; not reproduced).** The gate counts only `sold_last_turn`, which only the market writes. Two paths take the good out of the store without writing it: a private sale by letter (`agent_actions.py:2012`, `_execute_terms`) and the Crown buying wall materials (`c1600/systems/muralla.py:367`). A house that sells that way is counted at 0 a turn, and its line drops to 4 pieces. A 40-turn rule run of `cartagena_1600` (seed 1700) had no Crown buys, so this is not shown in a run. Goods held for the house's own open works (`c1600/systems/obras.py:168`) also count as unsold, but those are small (21 boards for a timber rebuild). Direction: count those outflows as sales, or measure what leaves the store.
5. **An integrated house hires upstream of its own glut (run).** Default roster, seed 1700, 4 turns. Compañía de Algodón has a farm, a mill and a workshop; 10,000 clothing put in its store. `HIRE 2 workshop` is refused, but `HIRE 2 farm` and `HIRE 2 mill` pass, and `orders_open` offers both. The feed exemption is why: cotton and cloth go to its own works. So the hands that feed the glutted good are never gated. Whether that is meant is for Daniel (Asks).
6. **The same gate, three measures (read).** Only agents get this gate. Rule houses use `staffing_cap` (`c1600/buildings/base.py:266-289`), which applies only to mills and workshops, measures the store against what the hands make, and always lets one crew in. The agent gate also covers farms, measures against sales and can refuse a first crew. The player's route (`c1600/orders/player_gates.py:115`, `PATCH /api/player/building/<idx>/workers`) has no glut gate. The config comment at `c1600/sim/config.py:1673` ("as STAFF_GLUT_TURNS for the rule") reads as if the measure were the same. Rulings A3/A4 are recorded but not yet built; this change widens the gap. Direction: say so in the config comment, or share one definition.
7. **`--speed` takes values the page cannot use (read; formatting run). Minor.** `c1600/server/play_server.py:5778` adds `?speed=` only when the value is truthy, so `--speed 0` is ignored without a word (the page stays at 12). `-5` gives `?speed=-5`, which the page clamps to 3. `nan` and `inf` pass argparse's `float` and reach the page as `?speed=nan` / `?speed=inf`. At `static/spectate.html:124`, `Math.max(3, NaN)` is NaN, and the +/- keys cannot bring it back. Text such as `abc` is refused by argparse. Direction: refuse values that are not finite and positive at argparse.

## Acknowledged
- K4: the cast and the order table live in the module. The new tests rely on the `sim` fixture and `DECISIONS_FILE` → devnull. They pass under a different `CEREBRO_CAST` too.
- K5: the golden run does not reach a glut refusal. Its scripted "HIRE 2" at turn 5 passes, so golden is unchanged.
- K10: `play_server.py` grows by 4 lines, for the new flag.

## Checked and sound
- Refusal and `orders_open` give the same figures (183 sugar cane against 7.5 sold a turn in the run, 10,000 clothing against 6). Both call the same function. No roster here has two works of one kind, so the first-of-kind (`orders_open`) and most-room (`_execute`) choices cannot differ.
- FIRE is never stopped. A HIRE that adds no hands never reaches the gate (`:768`). The refusal is recorded under gate "means".
- No state outside the engine. The gate reads `sim.log` and the store, and both are in a save.
- The cast seat (`tools/seat_desk.py`) and the brain (`spectate._apply_action`, `cerebro` `on_action`) reach the gate through `agent_actions.apply`. That is right. Rule houses do not reach it.
- Document figures re-counted from the run record: 208 orders applied and 15 refused for the cast; 18,363 pesos for the seven houses; 20 → 70 hands at the cane estate; 3 → 23 at the sawmill; 474 boards left; 661 sawn and 156 sold; 1,687 cane made and 830 sold ("half found no buyer"); 0.88 USD.
- `-Speed 12.5` prints and passes as `12.5` under es-CO.
- No home path, user name or e-mail in the commit. The author line is `Daniel <daniel@local>`.

## Not checked
- The full suite, at the caller's request.
- A live or `--spectate` run at 25 s a turn: the server was not started.
- The document's "answered for 27 of 40 turns": `run.json` says `turns_seen` 26 and `turns_skipped` 13. 27 is 40 − 13; CANNOT TELL which count the document means.
- Finding 4 in a run that has Crown works or private sales.

## Asks
- Should a glut in a house's last good also stop hiring in the works upstream of it that feed it (finding 5)? Options: yes, gate the whole chain; or no, upstream hands stay free.
- Should the agent's glut measure be the rule's, stock against what the hands make (finding 6)? Options: the rule's measure; or keep sales, and write down that the two differ.

## Next
- Next: Danilo - "glut": `staffing_cap` (stock against what the hands make; mills and workshops only; one crew always allowed) against `unsold_glut` (stock against sales; farms too; a first crew can be refused).
- Next: Walter - trace the briefing's `options()` table against `orders_open` for a refused HIRE in a live briefing.

## State I left
- `_crew_scratch/tomas/` (plugins and scripts) deleted at the end; `_crew_scratch/` left.
- My runs wrote nothing to `logs/`: decisions went to devnull, no brain was built. Daniel's run folder was only read.
- The only new file in the worktree is this note, uncommitted.

## About my brief
- The caller fixed the note's file name with the date 2026-12-07. The review ran on 2026-12-08, and the heading says so.
- My brief says to run the whole suite and the suite in reverse order. The caller ruled that out for time, so I ran the new test file alone, in reverse order and against mutants.
