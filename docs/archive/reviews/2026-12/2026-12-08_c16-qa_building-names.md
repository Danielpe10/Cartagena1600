# c16-qa — branch building-names (A23, buildings by their own name) — 2026-12-08
**Status:** AMBER — the gate is green and the claims hold in the cases a briefing offers, but the text parser now depends on `PYTHONHASHSEED` for one kind of order, an accentless name sends hands to another building without a word, a fallback the 2026-12-07 fix gave is lost for houses with two works of one stage, and the test for "a name picks the building" passes with the name ignored.
**Looked at:** commit 412c55b on `building-names` (on main 068f670); a second commit, b9f4c92 (tests/test_sim.py only, four assertions now expect `sastrería`), landed while I worked and was read, not re-run. Working tree clean apart from this note.

## Bottom line
Before merge: (1) make `_place_in` deterministic (tie-break equal lengths, or refuse a text order that names two buildings); (2) fold accents in `_place_word` / `_place_in` as `_canon` does for house names, and refuse a `where` word that names nothing instead of dropping it; (3) count the house's *stages*, not its names, for the "only kind of works" fallback; (4) make the two-of-one-stage test discriminate and add one feminine name to the gender test. The gates' reading of the wrong building's books (F2) predates the branch but the branch now advertises the case: fix it or record it as not built. The names themselves: `platería` is wrong for a gold coin; the rest are Asks.

## What I ran
Interpreter: the one the caller named, `PYTHONUTF8=1`. Scenarios `cartagena_1600` and `default`, seed 1700 unless said.
- `tools/build_ontology.py --check`: up to date (11 s). `tools/golden.py`: "golden run unchanged" (14 s).
- `tests/test_building_names.py tests/test_live_run_1207.py tests/test_obras.py -m "not slow"`: 81 passed (110 s).
- Reverse order (a plugin reversing the items) over those three plus `test_defects_1204, test_options_and_wake, test_agent_behaviour, test_live_run_1208, test_player_gates, test_contracts`: 178 passed, 3 deselected (130 s). The full suite was the caller's to run; I did not.
- Defects put back in memory with a pytest plugin (`-p`, scratch on `PYTHONPATH`), against `test_building_names.py` (and `test_obras.py`, `test_live_run_1207.py` where said): `_of_place` ignores the name: 5 pass (F6); `order_text` without `place`: 2 fail; enum without names: 1 fails; shortest name first: 1 fails; `obras.place_of` = stage word: 4 fail; every own name masculine (`place_fem` False where `PLACE_ES` has an entry), three files: 81 pass (F6).
- Probes (scripts in scratch, deleted): every house with buildings, both scenarios, with and without `START_1586_THIRDS`, at turn 3 (41 and 59 houses): every `"where":"..."` in the help and every table name (not razed) is in the schema enum; every enum word parses, and text and typed parse agree. 0 problems. The json prompt as `Cerebro` builds it for Casa Aguirre, Compañía de Algodón, Molino del Río, Cantera de Tierrabomba (`cartagena_1600`, turn 5): no stage word except the generic chains line ("Farms need land ... Mills and workshops need inputs"). The text-format prompt for the same four: F5.
- Old against new: main's `c1600` exported with `git archive` into scratch; the same gate cases run on both.
- Briefing size: help text over all houses at turn 4 grows 73,662 → 74,505 chars (`cartagena_1600`), 110,435 → 111,729 (`default`), about +1.1%; largest page 2,951 / 3,121 chars.

## Findings
**F1 (AMBER, run) — the text parser's answer depends on `PYTHONHASHSEED`.** `c1600/orders/agent_actions.py:195`: `sorted(set(_PLACE_WORDS) | set(_BUILDING_WORDS), key=len, reverse=True)`; equal lengths keep set order, which changes with the hash seed. Reproduce: `for s in 0 1 2 3 7; do PYTHONHASHSEED=$s python -c "...print(aa.parse_action('HIRE 3 farm mill'), aa.parse_action('FIRE 2 telar o tejar'), aa.parse_action('HIRE 2 vega y mina'))"; done` gives `farm`/`mill`, `telar`/`tejar`, `vega`/`mina` by seed. On main the first is `farm` for every seed (dict order). Breaks: same input, same log in any process. Direction: `key=lambda w: (-len(w), w)`, or refuse an order naming two buildings.

**F2 (AMBER, run) — with two works of one stage, a HIRE into the named one is judged on the other's books, and the answer prints those figures under the named building.** `agent_actions.py:862` takes the first `buildings_table` row whose `where` is the stage; `hands_used` (`:495`) takes the first turn-log building of that stage. Reproduce: in `cartagena_1600` at turn 6, append to any house a copy of its workshop on `IRON_CHAIN` with 0 hands, preview `{"verb":"HIRE","n":4,"where":"herrería"}`: every one of 8 houses is refused with "herrería: en las últimas 3 vueltas sus brazos hicieron 0 de las 16 piezas que podían" (the herrería never had a hand); with 500 iron ingots in store it is still refused. Same for a second mill (`ferrería`), 17 houses. Main does the same for "workshop"; the branch now says "a name picks the building where a house has two of one stage" (commit, `docs/agents/AGENTS_AND_WORLD.md`), which holds for whose target moves but not for the gates. Direction: find the row and the log row by the building (stage and chain, or its index), not the stage.

**F3 (AMBER, run) — the "only kind of works" fallback now counts names, so a house with two works of one stage loses it.** `agent_actions.py:828` `kinds = sorted({_name(x) for x in own})`. Reproduce: Molino del Río (`cartagena_1600`, turn 4) plus a copy of its mill on the cacao chain; `apply_order(..., {"verb":"FIRE","n":1,"where":"workshop"})`. Main: applied, "despide brazos en mill: 6 → 5". Branch: refused, "la casa no tiene workshop; tiene molino de cacao, molino de harina". No test covers it. Direction: test the stages for the fallback and use the names only in the answer.

**F4 (AMBER, run) — a name written without its accent is dropped without a word, and the order goes to another building.** `_place_word` (`:185`) and `_place_in` (`:193`) match exact lowercase; `order_from_json` (`:1413`) keeps an unknown `where` as no `where`. Compañía de Algodón, turn 4: typed `{"verb":"FIRE","n":2,"where":"sastreria"}` and text `FIRE 2 sastreria` both apply as "despide brazos en algodonal: 7 → 5"; with the accent it is the sastrería. `HIRE 2 obraje de anil` parses as `workshop` (the stage word `obraje`), not the mill `obraje de añil`. 16 of the 40 names carry an accent or ñ. A strict schema stops the typed form; text orders and providers that do not hold the enum do not. `_canon` (`:1963`) already folds accents for house names. My view on the leniency asked about: falling back from a known name the house lacks to its works of that stage is fine; turning an unknown word into "unnamed" is not, for FIRE above all. Direction: fold accents as `_canon` does; refuse a `where` that names nothing.

**F5 (AMBER, run) — the text-format prompt still teaches `HIRE <n> [farm|mill|workshop]`.** The grammar line comes from `VERBS["HIRE"/"FIRE"]["args"]` (`agent_actions.py:63,65`, also `studio/ontology.json` `order_verbs`), printed in the same block as the new "HIRE and FIRE may name the building as your table names it (HIRE 6 telar)". The text-format prompt has no buildings table (grep of the four houses' prompt: no own name at all), so "your table" points at nothing and the example `telar` goes to every house. Text format is used when `CEREBRO_FORMAT=text` or a speaker's help fails. Direction: change the args to say "the building's name" and make the text line say it only where the table is shown.

**F6 (AMBER, run) — two tests pass with their defect put back.** (a) `test_a_name_picks_the_building_among_two_of_one_stage` passes with `_of_place = lambda buildings, act: buildings`: the herrería copy has 6 hands, so "most hands" picks it with or without the name. (b) No test pins a feminine own name: with `place_fem` False for every `PLACE_ES` entry, 81 tests pass across the three files (the only feminine case tested is the bodega, which has no own name). Direction: give the name a building that the default choice would not pick; assert one of "la calera dañada", "una sastrería", "la nueva vega".

**F7 (AMBER, run, small) — the reversals measure reads the third word.** `c1600/brain/behaviour.py:126` `split()[2]`: `HIRE 4 molino de harina` then `FIRE 2 molino de cacao` a turn later scores 1 reversal (`behaviour.score`), two works counted as one; the same for `mina`/`mina de hierro`, `secadero`/`secadero de quina`. Only a house with two works sharing a first word. Direction: take everything after the number.

**F8 (AMBER, read) — statements that are not quite so.**
- `docs/agents/AGENTS_AND_WORLD.md` (new paragraph): "the order as memory keeps it say telar ... farm, mill and workshop are ... written back by the name". True for typed orders; a text order is recorded as written (`c1600/brain/cerebro_cartagena.py:2017`, `record_order(..., action, ...)`).
- `c1600/sim/resources.py` comment over `PLACE_ES`: "the name an agent, a player and the page read" (the player's page and the spectator page are not changed, by the commit's own list) and "by Danilo's table; (?) marks a name he could not vouch for" (`platería`, `secadero de quina`, `confitería` are not his entries; A23 says the (?) names are Claude's choice).
- Gate answers lack the article that `obras.place_art` now offers: "contrata brazos en telar", "despide brazos en sastrería" read as code in a Spanish sentence; "en el telar", "en la sastrería".

## Names (read; general knowledge, no archive: CANNOT TELL beyond that)
- `platería` for `gold_coin` ("moneda de oro"): wrong in metal and in work; a platero works silver plate, coin is struck at a casa de moneda (none in Cartagena c. 1600, A24 (4)). Either the good changes or the place does.
- `chorizería` for "embutidos": narrower than its good and of later sound; `chacinería` (from `chacina`) is the older word, if a word is wanted.
- `tasajería` makes what the brief calls "cecina" (`GOOD_ES`): name and good disagree; harmonise one way.
- `destilería` for rum (era 1650): a later word; `alambique` is the period one.
- `confitería` for chocolate, `tabaquería` for cigars (era 1780), `botica` for quina extract (1780), `labranza`, `vega` (tobacco, Cuban usage, fits the 1780 tag): acceptable to me. `sastrería` is fine; c. 1600 would rather say "tienda de sastre".
- Gender of all 40 (feminine flag) checked by reading: correct. Events sampled in a `default` 1586 run read well: "dejó en ruinas la sastrería de Casa Aguirre", "termina su vega de paja", "El corte de madera de Madereros del Río (paja) se deteriora", "su calera no está dañada".

## Acknowledged
K4 (cast and order table shared per process): my probes reset them by hand.

## Checked and sound
Typed schema: the `where` enum holds every name the briefing shows, for every house in both scenarios, with and without the 1586 start; each enum word parses the same as text and typed. Longest name first works (`obraje de añil`, `molino de harina`, `secadero de quina`, `mina de hierro`); `(?<!\w)` keeps `cantera_2` and `trapiches` out (and lets `pre-mina` in, harmless). Only `obraje` names two stages (workshop as a word, mill inside `obraje de añil`); no name collides with a material word or another verb's word. REBUILD/REPAIR text with multi-word names and materials (`corte de madera madera`, `molino de harina cal y canto`) parse right. Razed: a named ruin is refused by its name; the enum does not offer a stage that is all ruins. Player: `_npc_buildings` still keeps the player's buildings out of agent orders ("no dirige una casa"); obras walks the houses' own building objects, which carry stage and chain. Preview and apply re-parse the order each time, so the `place` the gate writes does not carry over. No new state outside the engine (`PLACE_ES`, `_PLACE_WORDS` are constants); golden unchanged; ontology current; `name_es` is null only for the two-stage chains' nonexistent workshops, the bodega and the merchant.

## Not checked
The full suite (the caller's). b9f4c92 run. A live or long cast run (how often a house reaches two works of one stage). The spectator and player pages (not changed). Period sources for the names.

## Asks
1. `platería` for the gold coin: rename the place (casa de moneda, with its era) or rename the good?
2. A `where` word that names nothing: refuse the order (my view), or keep "unnamed" as today?
3. Two works of one stage in two chains and a stage word the house lacks: refuse (branch) or send to the works of that stage by most room (main)?

## Next
Next: Danilo - `tasajería`/"cecina", `chorizería`/"embutidos", `platería`/"moneda de oro": the place and the good name the same thing differently.

## State I left
Scratch `_crew_scratch/tomas/` (probes, a plugin, main's tree exported with `git archive`) deleted. Four prompt dumps that one probe wrote at the worktree root were deleted the same minute. `logs/` in the worktree holds `decisions.jsonl` and `_test_decisions.jsonl` and `_test_runs/`, written by test runs (the caller's suite runs there too; I cannot tell whose lines are whose). This note is the only file I leave.

## About my brief
Nothing wrong. The guide's "write the note early" and the caller's "do not run the full suite" fit; the reverse-order step was done over nine related files rather than the whole suite.
