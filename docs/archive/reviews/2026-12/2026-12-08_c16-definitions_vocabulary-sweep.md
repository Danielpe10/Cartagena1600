# c16-definitions (Danilo) - vocabulary sweep: words with two meanings or two names - 2026-12-08

**Status:** AMBER - nothing breaks a run; two things a viewer reads are false against ruling E13 and the Spanish tables, and one token an agent must write is ambiguous.
**Looked at:** origin/main f7b7f9f, read with `git show` and `git grep`; nothing run (no code executed, no tests). The m1 worktree was used only to hold this note. Scenario named for every figure below: config values, not a run.

## Bottom line
All twelve seeds are confirmed in some form except two: `worth` (it counts stock at half price, not market price) and the house counts (CANNOT TELL without a run). Fix now: F1 the spectator calendar (a 52-turn year the sim does not keep), F2 the Spanish names of goods (cloth, grain), F3 the "PRICE +0%" answer. New beyond the seeds: F4 (`GOLD` token), the "Contento" double use, the scenario inversion in F7.

## What I ran
Nothing executed. `git grep` / `git show` on f7b7f9f. Counts are by grep and config arithmetic, not by a run. The building-names note (2026-12-08_c16-definitions_building-names.md) is not re-scoped here; where a finding touches `farm/mill/workshop` it is marked "with the building rename".

## Findings (ranked)

### FIX NOW

**F1. The spectator page counts a year as 52 turns; the sim counts 4. (seed 12; read)** Viewer reads it.
- `static/spectate.html:1432-1433`: for a start without `s.year` (the 1600 start) the HUD computes `year = 1600 + floor((turn-1)/52)` and `semana = ((turn-1)%52)+1`. The 1586 branch (`:1427-1429`) uses the server's year. `c1600/sim/config.py:1697` `TURNS_PER_YEAR = 4` ("the calendar moves a season each turn (ruling E13)"); `c1600/map/ashes_view.py:121` uses it; ages, offices and interest use it (`agent_actions.py:2484`, `engine.py:1830`); the briefing says "four turns make a year" (`cerebro_cartagena.py:623-625`).
- Goes wrong: a viewer of the 1600 start sees "Anno Domini 1600 · semana 14" while the house's own plan, the residencia and ages run on seasons. The page and the speech disagree on what a turn is. The page also prints "turno" while the speech linter turns every "turno" into "vuelta" (`cerebro_cartagena.py:1206-1211`), and a 409 says "turno" (`spectate.py:980`).
- Smallest fix: the server sends `year` and `season` for both starts (the 1586 branch already does); the page prints them; one word for the turn ("vuelta") on the page. Moves: `spectate.html`, `spectate.py`. Not golden, saves, ontology or prompts.
- Daniel: E13 is ruled, so only a presentation choice remains: show the week-of-market (what a turn is for the market) or the season (what it is for the calendar), or both, labelled. Recommend season plus year, as the 1586 page does.

**F2. One good, three Spanish names; the tables disagree. (seed 1; read)** Agent, viewer and player read it.
- `GOOD_ES` in `cerebro_cartagena.py:145-162` (the brain's `spoken_es`), `GOOD_ES` in `chronicle.py:15` (11 goods), `GOOD_NAMES` in `play_server.py:52-70` (the UI's `label_es`), and a third `GOOD_ES` in the game page's JS at `play_server.py:3235` (14 goods).
- Disagreements found by reading: cloth = "tela" (brain) / "paño" (chronicle; and the brain's own speech rules `cerebro_cartagena.py:1072,1086,1117` and `house_memory.py:48` tell the model to say "paño") / "Tela" (UI). Grain = "grano" / "trigo" (chronicle) / "Grano". `indigo_cake` = "pan de añil" / UI "Índigo cake" (English word in a Spanish label); `raw_indigo` "añil" / "Índigo crudo"; `gold_bar` "lingotes de oro" / "Barra de oro"; `iron_ingots` "hierro" / "Lingotes de hierro"; `fresh_fish` "pescado" / "Pescado fresco"; `cacao_beans` "cacao" / "Granos de cacao". Only the first two are clashes of meaning; the rest are short form against long form, which `build_ontology.py:13-14` allows by design.
- Where it bites: the spectator ticker (`spectate.py:340`) says "tela"; the model's bubble, following the speech rules, says "paño"; the chronicle says "paño". The gate answers label goods through the brain's table (`agent_actions.py:626`, `label`), so the model reads "baja tela: 7.75 → 7.75" and is told to say "paño". Text orders resolve a good by id or by an exact alias (`agent_actions.py:398-408`): "PRICE paño -5%" is refused ("paño" is not an alias); typed orders use ids and are safe.
- Period: "trigo" (wheat) for `grain` is wrong for Cartagena; `UNITS_AND_TIME.md` makes the unit a fanega of maize, and wheat does not grow there. "Granja de Trigo" (`engine.py:189`) is the same slip in a house name. About 80% sure; I know maize was the staple and flour came from Castile.
- Smallest fix: one table (the brain's) feeding chronicle and the page; choose "paño" or "tela" once; add to `build_ontology.py --check` a test that the chronicle table is a subset of the brain's with equal values. Moves: ontology (`spoken_es`), chronicle text, golden only if chronicle text enters it (it does not, as far as I read), prompt text if "paño" is kept. Daniel: "paño" or "tela" for `cloth` (period: "paño" is woollen cloth, "tela" is the general word; cotton cloth in the Indies was "lienzo" or "tela de algodón").

**F3. "PRICE x +0%" is answered "baja ... 7.75 -> 7.75". (seed 6; read)** Agent reads it.
- `agent_actions.py:777-778`: `verb = "liquida" if DUMP else ("sube" if new > current else "baja")`. An unchanged price (a +0%, or a move clamped by `_price_bounds` or the step cap) is reported as "baja". The same line prints "PoE" (`:780`), which the briefing forbids the model to say.
- Goes wrong: the model is told its price fell when it did not; the next briefing and the memory page disagree with the answer. Tomas saw it in a live run.
- Fix: when `new == current` say "sin cambio: {price}"; when clamped say so. Moves: tests that match the answer text, the decisions log text; not golden figures. No ruling needed.

### FIX WHEN TOUCHED

**F4. `GOLD` is the order token for a house's cash, and a good family is `gold_dust / gold_bar / gold_coin`. (new; read)** Agent reads it.
- `agent_actions.py:1794,1855,1863`: `"fact":"PRICE|STOCK|GOLD"` with a `"good"` field beside it; `intel.py:34` `FACTS = {"GOLD": "caja"}`; `turn_log["agents"][i]["gold"]` is cash everywhere in the code. The money word is "caja" in speech, "PoE/pesos" in figures, "gold" in the data.
- Goes wrong: a model reading `fact: GOLD, good: <good>` may take it for the metal and name `gold_bar`. The engine ignores `good` when the fact is GOLD (`intel.py:146`), so the claim passes but is not what the model meant.
- Fix: rename the token to `CAJA` (or `CASH`), accept the old one on load. Moves: saves (intel book stores the fact), the schema, tests, prompts. Needs Daniel only because of the saves.

**F5. Houses and goods whose name states a kind they are not. (seed 7; read)** Agent and viewer read house names (rivals are named in the briefing; the spectator labels them).
- `engine.py:175` "Taller Moreau": a cloth weaver, whose building is a `mill`; "taller" is also the Spanish of `workshop` and of the gate text "sin insumo el taller no produce". `:210` "Bodega Castillo": a cloth processor, while `bodega` is a building kind (`BUILDING_ROLE`, `cerebro_cartagena.py:211`, `agent_actions.py:179`). `:189` "Granja de Trigo": a grain farm, with the wheat slip of F2. `:250` "Casa de Moneda": the `gold_bar` smelter (`resources.py:114,194,373,566`), next to "Real Casa de la Moneda" (`:251`, era 1650 by `HOUSE_ERA_OVERRIDES`, `resources.py:1009-1012`); that table's own comment says "'Casa de Moneda' smelts bars (a casa de fundición): 1600".
- Period: a mint in the New Kingdom's trade is a Bogota or Popayan matter of the 1620s, not Cartagena in 1586 or 1600; what was there is the Caja Real, where gold was assayed and the quinto taken. About 80% sure. "Casa de Moneda" for the smelter contradicts `resources.py:1011` itself, so the repository already says the name is wrong.
- The houses are used by tests as the cast (`tests/test_cabildo.py:12`, `test_intel_wired.py:54`, `test_mvp_acceptance.py:105`), and the golden run's key sizes depend on the roster order, not the names. A rename is cheap in code, noisy in tests.
- Fix: rename "Casa de Moneda" to a smelter ("Casa de Fundición" or "Caja Real de Fundición"); "Bodega Castillo" to a cloth name; "Taller Moreau" waits for the building rename (with the building rename). Moves: tests that name them, intel/people seed text, maybe golden if names are hashed (not found, CANNOT TELL). Daniel: yes, because the period call is his.

**F6. Chain ids `stone` / `timber` and `madera` / `piedra` collide with building materials. (seeds 1, 2; read)** Agent reads it.
- Materials are `thatch|timber|stone` (`agent_actions.py:164-166`, REBUILD args at `:147`); the chains are `timber`, `masonry`, `stone`, `tile` (`resources.py:768,784,800,816`, a chain called "masonry" holding brick). The briefing prints the chain id in every house's trade line: `cerebro_cartagena.py:502-503` gives "processes (stone)" beside an order menu that offers `REBUILD ... stone`.
- Same word, two senses: `piedra` is the good (`GOOD_ES`) and a material word that resolves to `stone` (`:166`); `madera` is the spoken name of `cut_timber` (`cerebro_cartagena.py:157`) and a material word that resolves to `timber` (`:165`). `STOCK stone` is refused (no good `stone`), `REBUILD x piedra` works. The grammar tells them apart by verb, so I found no case of a wrong order that passed; the risk is a refused one.
- Half Spanish, half English good ids in one list (`piedra`, `cal`, `teja` beside `cut_timber`, `fired_brick`, `timber_log`; `resources.py:75-140`, `config.py:188-192`) is real, and confirmed that the ids the model must write are these as they stand (the typed schema's `good` enum is the id list). Harm: only that a model writing in Spanish may try "madera" (works as alias) or "ladrillo" (works as alias), and that `STOCK stone` or `PRICE lime` fail. No run showed it.
- Fix: leave good ids (renaming `piedra`, `cal`, `teja` moves saves, golden key sizes, config, tests). Cheaper: show the chain's Spanish name in the briefing's trade line, never the id. O29's two options (rename chains or record both senses): record both senses now, rename later. Daniel: confirm O29 as "record".

**F7. The scenario names. (seed 9; read)** Developer, and the person who starts a run.
- `config.py:1647`: `cartagena_1600 = default + era=1600` (older content filtered). `play_server.py:5185-5193`: `--start 1586` picks `cartagena_1600`; any other start picks `default`, which is era `None`, "blended": it spawns the 1650 and 1780 houses ("Real Casa de la Moneda", "Compañía Real", "Cía. Real del Cacao", `resources.py:1009`). The 1586 start thus plays the era-1600 city and the 1600 start plays the blended one. The name and the content are inverted for a reader who picks `--start 1600`.
- House counts: `DEFAULT_COMPANIES = 57` (`config.py:1582`, `engine.py:165-283` has 57 entries) plus `n_merchants = 5` (`config.py:1616`). CLAUDE.md:127-128 and `crew/GUIDE.md:19` say 56 for default and 39 for `cartagena_1600`; you counted 64 and 46. None of the four numbers matches 57 or 62 by my arithmetic. CANNOT TELL which is right without a run (`len(sim.agents)` per scenario); the era filter and the merchants and the player are the likely differences. A document figure that nobody re-counts is the finding.
- Fix: count once with a run and put the count in `studio/ontology.json` (generated), then quote it. Rename the scenario `epoca_1600` or make `--start 1600` use the era scenario: a behaviour change that moves the golden run only if the golden uses `default` (it does not; it uses `cartagena_1600`). Daniel: should the 1600 start play the era city, as the 1586 one does? (This is the 2026-12-04 ruling extended; he decided only for 1586.)

**F8. "Standing", "oficiales", "Contento": one word, two readers. (seeds 4, 10, 11; read)** Mostly viewer and agent.
- Hands: briefing "Labour" (`cerebro_cartagena.py:934`), "HANDS" rule (`:1080`), words `oficiales`/`brazos` (`:1085`), gate text "brazos" (`agent_actions.py:790`), config "workers", recipe "workers" (hands per batch), `_crew` (`agent_actions.py:810`, hands per batch), `MERCHANT_CREW_*` (sailors, `config.py:1365,1427`). Five names, but the briefing already defines the one that matters (house total against one building). Weak point: `oficiales` is also the officers of the garrison (`agent_actions.py:864`, `_LINE_ES["garrison"]`); in the period "oficiales" are skilled journeymen, "peones/jornaleros" the unskilled. Leave unless a model confuses them (not seen).
- "Standing" is the briefing's score line (`cerebro_cartagena.py:943,1045`) and the gate field in `VERBS` ("standing": who may give an order); `GATES = shape, standing, legality, means, rate` (`agent_actions.py:186`). The model never sees the gate names (I found no prompt line printing them), so developer-only. Leave.
- "Contento": the spectator chip for the city's happiness (`spectate.html:84`) and a house's MOOD value (`:149-151`, `contento`). Two meanings on one page. Code calls the first "happiness", the briefing "contentment", the speech linter "contento". Fix when the page is touched: label the chip "Ánimo de la ciudad".
- Licence kinds `trade|industry|farm` (`politics.py:20`, `agent_actions.py:113`): "farm" and "industry" will not match the building words after the rename. With the building rename.
- Strata `poor/middle/high` (`build_ontology.py:284-286`) have `label_es` pobres/medios/élite; the period words (vecinos, gente de oficio, la élite; "plebe" is derogatory) are nowhere shown to a reader. Leave.

### LEAVE (developer-internal, no error caused)

**L1. "player" hooks that carry a model's orders; "agent" for a house; `Casa` for every house. (seed 3)** `player_price_targets` (42 hits in 15 files), `player_worker_target` (55, 16), `player_input_orders` (19, 8), `is_player_owned` (18, 11). The hooks are set by `agent_actions.py:765` on a non-player house's buildings; `is_player_owned` (`engine.py:864`) means "built by the human's `PlayerCasa`" and is what stops the brain touching it (`agent_actions.py:438`). So "player" means two things: the channel (any outside controller) and the owner (the human). `turn_log["agents"]` and `sim.agents` hold houses; the model's prompt says "speaker" and "house", and I found no "agent" in text it reads. `Casa(Agent)` at `houses/casa.py:58`. Nothing wrong today. It becomes a fault with multiplayer (a human and a model on one house). Rename the hooks to `*_override` when that is built; the rename moves saves (`worldstate`) and many tests.

**L2. Money words. (seed 5)** `gold` (data) = cash = `caja` (speech); `PoE` in the briefing figures and in several gate answers (`agent_actions.py:780`, `player_gates.py:112,180-181`, `spectate.py:261`, `spectate.html:1439` "PoE" on the treasury chip) against "pesos" elsewhere and the model told "Say pesos, never PoE" (`cerebro_cartagena.py:1075`); `_LINT` rewrites PoE to pesos in speech (`:1210`). The viewer sees "PoE" on a chip and "pesos" in a bubble. Cheap when touched: the chip and `spectate.py:261` to "pesos". `worth`: the seed says it counts unsold stock at market price. It counts cash plus HALF the stock (`config.AGENT_WORTH_STOCK_FACTOR = 0.50`, `config.py:1784`; `cerebro_cartagena.py:432`) and the briefing says so (`:1047`). Only the docstring at `:427` says "market price" (stale, developer-only), and `SEIZE` (`agent_actions.py:2809,2829`) has its own "worth" at full value. The score line (`:2088`) says "(cash + stock)" without "half"; the goal line does say it. `takings`/`revenue`/`lo cobrado` is a mapping done on purpose by the linter. Dismissed as an error; two docstring fixes when touched.

**L3. The town's stock and the outside sellers. (seed 8)** `Town.endowment` (goods; `town.py:44`), `CROWN_ENDOWMENT_*` (money, the situado; `config.py:1306-1313`), the "royal construction depot" that fills `town.endowment` (`config.py:261-267`), sellers `ENDOWMENT` / `IMPORT` / `MERCADO` / `TOWN` in trades (`market.py:629,1074,1117`), ledger accounts `EXTERIOR`/`CORONA`/`CAMPO` (`ledger.py:31-33`), and the event name `CROWN` (`engine.py:1922`) against the account `CORONA`. `MERCADO` means both "import order filled" and "merchant's export purchase" (`play_server.py:1783`), and `IMPORT` is a seller and an event name. The viewer is shielded: `spectate.py:274` translates them ("la subsistencia", "la Corona", "el mercado"); the briefing prints event names raw ("CROWN: ...", "IMPORT: ...", `cerebro_cartagena.py:455-460`), so the model reads English capitals in an English briefing, which it is told not to borrow. Leave; the one cheap fix is "ENDOWMENT" seller label "la subsistencia" while it also sells the depot's construction goods (`config.py:264`), which are not subsistence.

## Acknowledged
None met.

## Checked and sound
Gate token set (`shape/standing/legality/means/rate`) is used consistently in 103 assignments and is a closed tuple (`agent_actions.py:186`). `failed`/`bankrupt` is one flag, worded "failed" in the briefing and "BANKRUPT" in the treasury line (`cerebro_cartagena.py:257,539`) and never shown on the spectator page: one concept, two words, no harm. The typed-order schema takes goods as ids only, so Spanish aliases matter only on the text path.

## Not checked
Whether the house counts are 57, 62, 64 or 46 (needs a run). Whether any live-run journal shows a refused `STOCK stone` or `PRICE paño` (journals not read). `docs/` figures other than CLAUDE.md and GUIDE. `studio/world.json` names.

## Asks (Daniel)
1. `cloth` in Spanish: "paño", "tela", or "lienzo"? (one table, then the others follow)
2. Should the 1600 start use the era-1600 city, as the 1586 start does, and should the scenario be renamed?
3. House "Casa de Moneda" (a smelter, and no mint in Cartagena before the 1620s elsewhere): rename it, and to what?
4. The `GOLD` intel token: rename to `CAJA` (touches saves)?
5. O29: record both senses of `stone`/`timber` (recommended) or rename the chains?

## Next
Next: Laura - CLAUDE.md:127-128 and `crew/GUIDE.md:19` (house counts: re-count once, then quote); `docs/project/DECISIONS.md` O29 once ruled; the scenario sentence in CLAUDE.md "Running" for the 1600 start.
Next: Tomas - recheck F3 (unchanged price answered "baja") when it is fixed.

## State I left
No scratch folder made. Nothing written but this note. No other session's worktree touched.

## About my brief
The seeds were exact enough to check in minutes. The 64 and 46 counts in seed 9 could not be tied to code by reading; a note that quotes house counts should say which call produced them.
