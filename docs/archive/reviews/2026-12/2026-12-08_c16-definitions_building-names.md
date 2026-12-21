# c16-definitions — scope: a proper name for each productive building — 2026-12-08
**Status:** AMBER — the kind word `farm`/`mill`/`workshop` is used as a place name in the agents' orders, schema, gate answers and briefing, and the Spanish forms that exist are as generic; this is a definition gap, not a bug. No code changed.
**Looked at:** origin/main f7b7f9f (read with `git grep` / `git show`). Two probes ran in the m1 worktree (branch memory-m1, 8c60703, two commits behind in documents and tests only; `resources.py` and the chains are the same): one script that builds both scenarios at turn 0 (seed 1700) and lists each building's kind, chain and output. Scenario named in every figure: `cartagena_1600` = 46 houses (the guide says 39 for the golden run; the count here is at turn 0 of a bare `SimEngine`, not re-checked against the golden file), `default` = 64 (the guide says 56). Both differ from the guide; not chased.

## Bottom line
The word is overloaded in three ways: a stage (takes nothing / one input / last stage), a licence (`GRANT ... farm`), and a place (`HIRE 4 farm` for a quarry). Almost everything the agent reads is in the place sense. Recommended: (A) now, then (B) with it: print the proper name wherever an agent or the page reads a building, derive it from `(stage, chain)` in one table, keep `where` = `farm|mill|workshop` as the stable key. (C) is not needed and moves saves and the golden run. Daniel decides the table's wording (below, several period doubts) and whether `where` should also take the proper name.

## 1. Where the kind is defined and where it reaches a reader
Defined: `c1600/buildings/farm.py:59`, `mill.py:65`, `workshop.py:64` (`building_type`), `base.py:59,69`. Output good of a kind: `resources.py:1029` (`_STAGE_GOOD`), `:1037` (`building_good`); `agent_actions.py:52-53` (`_OUTPUT_ATTR`, `_INPUT_ATTR`); `build_ontology.py:249`. Counts below are lines matching `farm|mill|workshop|hacienda|molino|taller` on origin/main (they include comments and house names, so they overstate).

(a) Order grammar and schema
- `agent_actions.py:63,65` HIRE/FIRE args `<n> [farm|mill|workshop]`; `:69` STOCK standing "has a mill or workshop".
- `:176-179` `_BUILDING_WORDS`: the parser's table. It already takes Spanish aliases: hacienda, finca, campo -> farm; molino, telar, hilandería -> mill; taller, obraje -> workshop; bodega/almacén. Note `obraje` and `telar` are cloth-making, which is the *mill* stage in the textiles chain, yet `obraje` maps to workshop.
- `:364` text parse, `:1366-1369` typed order `where`, `:1438-1445` REPAIR/REBUILD `where`, `:1640-1645` the `where` list offered, `:1829` JSON schema `"where": enum(o["where"])` (enum built per house from its own buildings), `:2382` option lines, `:3370-3469` REPAIR/REBUILD gate (`kind = act["where"]`; also `bodega`, `muralla`).
- `GRANT`/`REVOKE` licence enum `trade|industry|farm` (`:113,115,328,1474,1840,2981`), `casa.py:10,66,209`: here `farm` means the right to own estates, a third sense.
- Cabildo and player: `player_gates.py:129-130,284` (stage word `farm`/`primary` etc.), `play_server.py:4862,5504` route takes `building_type` as `stage:chain`.

(b) Gate answers and briefing (what the model reads)
- `agent_actions.py:788,796` ("la casa no tiene farm; tiene mill, workshop"), `:804,818,858` (`building_type` printed raw, fallback "taller"), `:830,835,842` (`row["where"]`: the code word starts the answer, e.g. "workshop: sus 39 brazos pueden hacer 26 ..."), `:664` "ningún taller suyo usa X", `:705` "AVISO: sin insumo el taller no produce", `:748` "no tiene talleres ni tierras", `:1671-1686` buildings table and HIRE/FIRE option lines.
- `cerebro_cartagena.py:212` `BUILDING_ROLE` (grows / processes / manufactures), `:347,524` `_STAGE_IDX`, `:998` "HIRE 6 workshop (or mill, farm)", `:1080` "your farm, mill or workshop", `:1202` `_WARN_MARKS` matches the Spanish warning text (a renamed warning must change here too), `:1353` voice line "El taller en silencio".
- `obras.py:50-51` `KIND_ES = {farm: hacienda, mill: molino, workshop: taller, bodega, muralla}` and `KIND_FEMININE`: used in works events (`:314`), REPAIR/REBUILD answers (`agent_actions.py:3374-3407`).
- `casa.py:450` `building_type[chain.name]` for text; `base.py:162` `Building.name` = `Owner·farm[textiles]`.

(c) Turn log, saves, golden, ontology
- Turn log: each agent's `buildings[]` carries `building_type` and `chain` (`base.py:427`); events and `agent_actions` messages carry the strings above. Saves keep the class and `building_type`.
- Golden: `tools/golden.py:79-91` keeps the size of every turn-log key *including characters of strings* (`acc["chars"]`). So any changed message text that appears in the log moves the `chars` figures of the scripted run (15 orders through gates) and of the rule city wherever works events print `KIND_ES`. `tests/golden/rule_city.json` has the word only in notes (2 lines). CANNOT TELL (not run): which figures move; `python tools/golden.py --check` after the change shows it.
- Ontology: `studio/ontology.json` `building_kinds` (`farm:textiles` ... `farm:tile`, 15 per stage, keyed `stage:chain`, with `makes`, `era_from`): 107 matching lines. Generated by `build_ontology.py:249-259`; a new field there changes the file and the check must be re-generated.

(d) Spectator and map data
- `studio/world.json:70-73` `house_buildings`: a table keyed **`building_type:chain`** -> sprite (`mill:grain` -> molino, `workshop:grain` -> panaderia, `workshop:iron` -> taller, `farm:*` null), plus a `pending` list of every stage:chain still without art (`:77-125`). Marked "NOT WIRED YET". Also `:26,35` zone sprite lists.
- `static/buildings.json`: sprite names `taller, panaderia, molino, hacienda, granero, rancho, pesquera, trapiche, secadero, saladero, tinas, sastreria, destileria, confiteria, ahumadero, mina, fundicion, aserradero, botica, casa_moneda` (+ `ruina_molino`). `spectate.py:198` `_home_class` tests `btype == "farm"` (home in the fields); `:414-417` zone lists. `static/spectate.html` has no kind word (two comments).
- `tools/art/assets.json` 18, `build_tileset.py` 10, `studio/README.md` 14, `ashes.py` 4: art-side, sprite names.

(e) Player UI
- `play_server.py` 33 lines: `BLDG_TYPE_LABELS` (`:2177`: "Hacienda / Granja", "Molino / Taller (proc.)", "Taller (acabado)"), `TYPE_CSS`, `:2128-2134`, `:2216-2238`, `:2989`, build route `:4862,5504` (`building_type: stage+':'+chain`, so the player already picks a stage and a chain); `CHAIN_NAMES` (`:2184`) is a hand table of chain labels in the page.

(f) Tests (lines matching): `test_obras.py` 86, `test_sim.py` 26, `test_live_run_1207.py` 26, `test_defects_1204.py` 22, `test_live_run_1208.py` 8, `test_player_gates.py` 5, `test_contracts.py` 4, others 1 each. Under (A) the ones that assert answer text change; under (B) the `where` tests stay.
Other: `engine.py` 51 (house rosters and comments, `Farm/Mill/Workshop` classes), `config.py` 25 (`BUILD_*`, `WAGE_STRATUM_BY_BUILDING`, `SKILL_LEARN`, keyed by kind: these keys are the internal stage and stay).

## 2. Is a name already there as data?
Yes, in four places, none complete.
1. **`resources.CHAINS` (name, label, raw, intermediate, finished)** gives the key `(stage, chain)` and the good made. `RESOURCES`/`GOOD_ES` (`cerebro_cartagena.py:158`; `chronicle.py:15`, `GOOD_ES`) give Spanish good names. So `(stage, chain)` is the right key and the output good is derivable; the place name is not.
2. **`studio/world.json` `house_buildings`** already is a `stage:chain` -> name table, in sprite ids; it names the sprite, not the place, and says it is not wired. Sprite ids already include most of the names wanted: trapiche, secadero, saladero, ahumadero, pesquera, destileria, sastreria, panaderia, mina, fundicion, aserradero, tinas, molino, confiteria, rancho. Missing as sprites: cantera, calera, tejar, ladrillar/barrero, cañaveral/cacaotal, hato, tabaquería.
3. **House names** in `engine.py:120-200` (`_FRONTIER_ROSTER`, `_DEFAULT_ROSTER`) are the author's own names for the places ("Cantera de Tierrabomba", "Calera de la Bahía", "Tejar de Turbaco", "Aserradero del Río", "Horno de Ladrillo", "Arcillares del Pueblo", "Saladero del Mar", "Trapiche del Pueblo"). Not usable as a table (a house is not its building; "Taller Moreau" and "Taller de Tejer" are cloth *mills*), but they show the intended vocabulary, and `config.py:252-257` comments already say aserradero, cantera, calera, tejar.
4. **`KIND_ES`** (stage-level only) and `_BUILDING_WORDS` (aliases).

Proposed table, one entry per `(stage, chain)` that exists in `CHAINS` (`resources.py:583-815`). Chains timber, masonry, stone, tile have no workshop (finished = intermediate). Era per `building_kinds` in the ontology. Confidence: H high, M medium, L low.

| chain | farm (raw) | mill (intermediate) | workshop (finished) |
|---|---|---|---|
| textiles | hacienda de algodón (M; "algodonal") | telar (M; period "obraje" is a weaving shop, see note) | sastrería (H) |
| spirits | cañaveral (H; "hacienda de caña") | trapiche (H) | destilería (M; "ron" is itself late for 1600, aguardiente de caña, "alambique" L) |
| tobacco | vega (M, period word for a tobacco plot) | secadero (M) | tabaquería (L; "cigars" are doubtful for c.1600, era tag 1600) |
| cacao | cacaotal (H) | molienda / molino de cacao (M) | chocolatería (L; confitería is the sprite name, a sweet-shop) |
| grain | sementera / labranza (M; "granja" is peninsular-modern, L) | molino de harina (H) | panadería (H; "tahona" combines mill and oven) |
| meat | hato (H for Caribbean cattle; the "rancho" sprite means a hut) | tasajería (M; "carnicería" is the butcher's shop) | embutidos / "chorizería" (L; "charcutería" is a French borrowing, L) |
| fish | pesquería (H; sprite "pesquera") | saladero (H) | ahumadero (M) |
| gold | placer / mina (H for alluvial gold; sprite "mina") | fundición (H; the royal assay and quinto) | casa de moneda (L, **not 1586 or 1600 for Cartagena**: no mint here; none in the 1586 city) |
| iron | mina de hierro (M; era 1650) | ferrería (M) | herrería / fragua (M) |
| indigo | añilar (L; era 1780) | obraje de añil (L) | tintorería (L) |
| quina | monte de quina (L; era 1780, cinchona is not known to Europeans before the 1630s) | secadero (L) | botica (L) |
| timber | monte / corte de madera (M; "Madereros") | aserradero (H) | - |
| masonry | barrero (M; house name "Arcillares" is a coinage) | ladrillar / horno de ladrillo (M) | - |
| stone | cantera (H) | calera (H) | - |
| tile | barrero (shares clay with masonry) | tejar (H) | - |

Period doubts to put to Daniel (flag only): the whole indigo and quina rows and iron are outside both the 1586 and 1600 eras anyway (era_from 1780/1780/1650), so their names can wait. In the 1586 city only 1600-era chains are built, and the table above covers them; the doubtful ones there are the **tobacco** and **cacao** and **spirits** workshops and the **meat** workshop (L). Not checked against an archive; these are from general knowledge of the period.

## 3. Earlier rulings that bear on this
- **C6** (`docs/project/DECISIONS.md:132`, standing, 2026-12-04, "One thing, one name"): requires exactly this kind of sweep; the first sweep (`docs/archive/reviews/2026-12/2026-12-04_c16-definitions_one-word.md`) did not cover building kinds. This is C6 applied.
- **A5** (`:60`) speech and reasons in Spanish; **A6** (`:61`) briefing in English, speech in Spanish. So the model's *reasons* and gate answers are Spanish already (the answer "workshop: sus 39 brazos..." is the code word leaking into a Spanish sentence); the briefing's `where` is English-code. This favours Spanish names in answers and keeping the English key in the briefing's grammar.
- The ontology policy (`build_ontology.py:13-14`): `label_es` is the page's name, `spoken_es` the short form the brain speaks. A proper name for a building fits these two fields exactly, under `building_kinds`.
- **E13/E4** (turn clocks), **O29** (chain ids `stone`, `timber` also name materials: the same overload, open): the proper-name table would not settle O29 but should not use `stone`/`timber` as place names.
- The `studio/world.json` note "NOT WIRED YET" for `house_buildings` and the 2026-12-03 "era-tagged content" ruling (E-series): names are era-tagged by the chain's `era_from`; nothing here forbids the change.
- Nothing forbids it and nothing already requires it. B-series ruling (enslaved people with agency) is not touched.

## 4. Options
**(A) Display only** (smallest). A single function `building_name(kind, chain)` in one module, reading a table keyed `(stage, chain)` (put the table beside `CHAINS` in `resources.py`, with `label_es`/`spoken_es`, and let `build_ontology.py` emit it into `building_kinds`). Gate answers (`agent_actions.py:788-858,664,705,748`) and the briefing's buildings table (`:1671`) and `cerebro_cartagena.py:998,1080` print the name; the page's `BLDG_TYPE_LABELS` takes it from the ontology/ turn log. `where` stays `farm|mill|workshop`; JSON schema and parser unchanged. Touches: 3 files plus ontology (regenerate), `KIND_ES` use in obras either left alone or routed through the same table. Moves: golden `chars` figures of the scripted run and of events with `KIND_ES` (read, to confirm with `golden.py --check`); saves no; ontology yes (new field); prompt tokens a little (the table row names the building, e.g. "cantera (farm) makes piedra", not shorter but clearer); tests that assert answer text (`test_live_run_1207`, `test_obras`, `test_defects_1204`, around 20 to 30 lines).
**(B) Alias in `where`.** Add the proper names to `_BUILDING_WORDS` (the table already holds Spanish aliases) so "HIRE 4 cantera" resolves to `farm`; keep the enum at the kinds, or enum the proper names per house (then the schema fixes the vocabulary the model sees). Touches the parser and schema only; golden no; saves no; tests: new alias cases. Needed also: remove the contradictory aliases (`obraje`, `telar`, `taller`) or decide them: `taller -> workshop` while "Taller de Tejer" is a cloth mill.
**(C) Per-building kind.** The kind itself becomes `cantera` etc. Touches `building_type` (saves, `config.py` keyed tables, ontology keys, spectate `_home_class`, player route, 400+ lines in tests). Moves: saves (breaks old ones), golden, ontology. Not warranted: the stage still drives behaviour (`_OUTPUT_ATTR`, wages, skill).

Recommendation: **A + B together**, A first. A alone cures the half-code-word answers and the page; B lets the model use the word it has just read and removes the "HIRE 2 workshop" refusals seen live on 2026-12-07 (`agent_actions.py:793-794`). Use the proper name as the primary form in the schema enum (per house), accept `farm|mill|workshop` as aliases. Keep the licence word `farm` out of this and rename it separately if Daniel agrees (`GRANT house farm` reads as "estates").
Decide by Daniel: (1) wording of the table, especially the L entries and whether a 1586 city should say "casa de moneda"; (2) whether the page shows the proper name only or "name (stage)"; (3) whether the licence `farm` is renamed (hacienda / tierras); (4) A+B or A alone.

## 5. Two buildings of one kind in one house
- At turn 0 no house in `cartagena_1600` (46) or `default` (64) has two buildings of the same kind (run, seed 1700, `_crew_scratch` probe). The integrated archetype gets one of each (`engine.py:545-547`).
- Later it can: `obras.py:329` adds a new building on a finished "new" work, and the player route builds by `stage:chain` with no limit (`play_server.py:5504`, `player.py:665`). A long run was not checked: CANNOT TELL how often a cast house reaches two.
- Today the HIRE gate picks "the building with most room" among those of the kind (`agent_actions.py:808`); FIRE the one with most hands (`:845`); REPAIR/REBUILD address a kind (`:3370`, two buildings: not resolvable).
- A proper name solves it whenever the two differ in chain (cantera and a second `farm` for timber; two estates of cotton and cane are told apart by "algodonal" / "cañaveral"). It does **not** when stage and chain repeat (two cotton estates): then an index or an ordinal is needed ("algodonal 2"), or the house's own building name. `Building.name` (`base.py:162`) is `Owner·kind[chain]` and has no ordinal. Suggest: the proper name plus an ordinal only when a house has two of the same pair, generated, not stored.

## Acknowledged
None met.

## Checked and sound
`build_ontology.py --check` not run (no code changed, and the m1 tree differs from origin/main in documents and tests only). Chains in `resources.py` match the table's rows. `building_kinds` in the ontology holds 15 farm entries at least (era_from listed); the table above is per pair.

## Not checked
Golden `--check` effect of A (read only). Whether a long cast run builds a second building of one kind. Period of the L entries (no archive consulted). The play route's page code beyond `BLDG_TYPE_LABELS`.

## Asks
1. Wording of the table (section 2), especially the L entries: accept, or give your own?
2. A alone, A + B, or leave the kind as it is?
3. Shall the licence `GRANT ... farm` be renamed so that `farm` means one thing?
4. Two buildings of one pair: name plus ordinal, or does the house name serve?

## Next
Next: Laura - when Daniel rules, bring in step `docs/agents/AGENT_SYSTEM_DESIGN.md` order grammar (HIRE/FIRE/REPAIR/REBUILD `where`), `studio/README.md` (house_buildings sprite table: it is already a `stage:chain` table), `docs/project/DECISIONS.md` (a C6 follow-up line).
Next: Tomas - the tests listed in (f) and `golden.py --check` after (A).

## State I left
`_crew_scratch/danilo/` in the m1 worktree (one probe script) deleted below. No other file touched; this note is the only file written in m1 and is uncommitted.

## About my brief
The brief says 56 houses for the default scenario and 39 for the golden city; a bare engine at turn 0 gave 64 and 46. Possibly the counts include or exclude merchants or the player; not chased.
