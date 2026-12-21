# c16-definitions: one word for contentment, the street encounter, a sweep for other doubles, 2026-12-04
**Status:** AMBER: the score has six names in what people read; the encounter's option text names an effect it does not have; several other doubles are real but small.
**Looked at:** worktree `_wt_Cartagena_chest`, branch `rulings-1204b`, head b992580; read only. Nothing was run (no simulation, no tests).

## Bottom line
1. English "contentment", Spanish "contento". Keep the code identifier `happiness` and the log key `town.happiness`; change only what people and agents read (list below).
2. Encounter: "Oficial Sin Tienda". Do not use "regaton" (a reseller) or "buhonero" (itinerant); both contradict the case.
3. Sweep: 12 items, most important first, below.

## 1. Contentment
Names today for one score (`Town.happiness`, town.py:116, composite of per-stratum fill of the basket, E20):
- `happiness` in code, config (`HAPPINESS_*`, config.py:1298-1322), the turn log, the ECON/WORKSTREAM/AGENT_SYSTEM docs.
- "contentment" in agent-facing text (house_memory.py:656,673,720,729; cerebro_cartagena.py:930; residencia.py:152), tools (agent_eval.py, agent_trial.py:109, skill_effect.py:51,60), `RESIDENCIA_MIN_CONTENTMENT` (config.py:1484), tests, DECISIONS, UNITS_AND_TIME, AGENTS_AND_WORLD.
- Spanish on pages: "Felicidad" (export_html.py:1441,1458,1476,1544,1574,1604,1623,1669,1679,1689; play_server.py:3328; engine.py:2886), "Satisfacción"/"Satisf" (play_server.py:552,611,2487,2746,3166; export_html.py:1658,2371), "Ánimo"/"ánimo" (spectate.html:84; spectate.py:263), "contento"/"descontento" (cerebro_cartagena.py:1123 lint; residencia.py:118).
- English briefing: "Mood of the city" (cerebro_cartagena.py:823), and `mood` is already a house's own state (`MOODS`, cerebro_cartagena.py:202).

Recommendation: "contentment" / "contento".
- Most entrenched in English where agents read (house_memory, residencia, tools, 10+ docs, one constant, test file name); "happiness" is code and dated findings tables only.
- It is the word the repository already chose for the Spanish side: the speech lint turns "contentment" into "contento" (cerebro_cartagena.py:1123) and residencia.py:118 says "descontento de la ciudad". "El contento del pueblo" is natural period prose (sure of the idiom, not of a citation).
- "Satisfacción" would name what the score measures (basket filled), but it is used for the stratum fill figure too and would need 5 other places changed to nothing gained; "Felicidad" and "ánimo" are modern or mean mood.
- One word means one English word and one Spanish counterpart, never mixed in one text. Pages and stream: contento. Briefing and docs: contentment.
- Known collision: house mood "contento" (cerebro_cartagena.py:202, spectate.html:61,138). A house is content or not; the city has contento. Different object, same word; I judge it tolerable (AMBER only if a card shows both side by side). Option for Daniel: leave, or rename the house mood "satisfecho".

Rename of the code name: do not now. A rename would touch: town.py (about 32 lines: attributes `happiness`, `strata_happiness`, `happiness_history`, method `update_happiness`, log keys 1129-1130), engine.py (20 lines), export_html.py (22, reads `tl["town"]["happiness"]`), play_server.py (JS reads 1553,1554,1698,2746,3166,3182), spectate.py:326 and spectate.html:1331 (`s.city.happiness`), chronicle.py:108, governor.py:867, tools (golden.py:117, econ_ledger.py:61, agent_trial.py:109, skill_effect.py:51), cerebro (463-464, 577, 603, 1877), config constants (16), tests (test_contentment_and_interest.py:36,53,95; test_worldstate.py:331-338), `tests/golden/rule_city.json` (keys at lines 12, 98, 184, regenerate), `studio/ontology.json` (generated: `town.update_happiness`, turn_log_keys), and old saves: the save pickles the engine (worldstate.py:125), so attribute names and the config snapshot are part of every save; a renamed attribute breaks any save made before. All that for a name no player reads. Cost high, benefit nil. Instead put one line in the glossary and in town.py:116: "`happiness` in code is the contentment of the city".

Exact places to change (what people and agents read):
- cerebro_cartagena.py:823 "Mood of the city:" to "Contentment of the city:". Optional: add `\bhappiness\b` to the lint at :1123.
- engine.py:2253 "satisfacción pobres" to "contento de los pobres"; engine.py:2824,2838,2842,2850 event text "(happiness=...)" to "(contentment=...)" (these reach the turn log; grep tests for the old strings first); engine.py:2886 "Felicidad" (console) to "Contento"; engine.py:3331-3332 "hap=" to "cont=".
- play_server.py:552, 611, 2487, 2746, 3166, 3328 (labels "Satisfacción", "Satisf", "Felicidad" to "Contento").
- export_html.py:1441, 1458, 1476, 1544, 1574, 1604, 1623, 1658, 1669, 1679, 1689, 2371 ("Felicidad"/"Satisfacción"/"Índice de satisfacción" to "Contento"/"Índice de contento").
- spectate.py:263 "el ánimo está bajo" to "el contento está bajo"; spectate.html:84 chip "Ánimo" to "Contento".
- Docs: AGENT_SYSTEM_DESIGN.md:123,181; WORKSTREAM_ECONOMY_REVIEW.md:148,205; FOUNDATION_PLAN.md:99 (names a constant, leave). ECON_REVIEW_FINDINGS_2026-12-01.md table headers are a dated record: leave.
- Code comments (config.py:1298-1322, town.py, housing.py:26): leave, covered by the glossary line.

## 2. The encounter (play_server.py:2484-2489)
Finding: option 1 text says "+Satisfacción" but its effect is faction standing only (`fac:'trabajadores', fd:3`; the result line is built from treasury and faction, play_server.py:2549-2550, read). It does not move contentment. Say "+Trabajadores", as the fugitive encounter does (:2481).

Proposal (period Spanish, same costs and effects, own-account sense):
- name: `Oficial Sin Tienda`
- desc: `Un oficial que vive de lo que hace con sus manos, sin tienda ni amo, pide al Gobernador un puesto en la plaza donde poner su tabla.`
- opt 1: `Darle el puesto y pagarle la tabla (−20 PoE, +Trabajadores)` (treasury -20, fac 'trabajadores', fd 3)
- opt 2: `Prometerle un puesto en la plaza (sin costo)` (treasury 0, fd 1)

Why: "oficial" for a craftsman (maestro, oficial, aprendiz) is the guild vocabulary of the time; sure of it, medium-high because "oficial" also means an officer, which "sin tienda" and "con sus manos" disambiguate. "Puesto" in a plaza and "tienda" are plain period; sure. "Tabla" for a seller's board: plausible, medium.
Alternatives: (a) name `Hombre de Oficio`, desc `Un hombre de oficio, que vive de su obra y no tiene tienda, pide...` (period phrase, medium-high); (b) name `Artesano de la Plaza` (artesano is attested but less used in 1600; medium).
Avoid: "regatón" (period, but a reseller who buys to resell, so not own-account); "buhonero" (period, itinerant); "negro de ganancia" (an enslaved person working for his owner's income; contradicts E10 and B9); "palenquera" (later).

## 3. Sweep (real ones only, most important first)
1. Failed / bankrupt in the agents' briefing: "the house is bankrupt" (cerebro_cartagena.py:532), "have failed" (:582), "N bankrupt" (:827); tools say "Failed houses". Pick "failed" (already the register word per the guide); keep `bankrupt` as the code flag.
2. Money unit: pages show "PoE" (play_server.py:654,662,737,805-845; export_html.py:1127,1297), agents' Spanish speech is rewritten PoE to "pesos" (cerebro_cartagena.py:1121). "PoE" is an English abbreviation. One term for Spanish pages: "pesos".
3. Turn: pages say "Turno" (play_server.py:549,556,1096; export_html.py:555,1224,1382,2028,2479 and many more), the speech lint forces "vuelta" (cerebro_cartagena.py:1116-1121). UNITS_AND_TIME rules the code stays time-agnostic; one Spanish word needed for pages: "vuelta" or "turno" (Daniel decides; the lint only forbids "turno" in speech).
4. Stratum: pages say "Estrato" (play_server.py:611,621,3346-3348; export_html.py:1458,1658 etc.) and "Estamento"/"Bolsas Estamentales" (play_server.py:737,740,1740). "Estrato" is a modern sociological word and "estamento" a later historians' term; the period word is "calidad" (the glossary and ontology use it). Flag; one name, either way. Medium confidence.
5. "Trades" in a Spanish page: export_html.py:1402,2115 ("Trades este turno", "Sin trades"); use "ventas" or "tratos".
6. "P&L" (play_server.py:1092 "P&amp;L por Turno") modern accounting abbreviation: "Ganancia y pérdida por vuelta".
7. "Gobernador IA" (export_html.py:1322) and "Agente"/"Jugador" (play_server.py:653,579): a house is "casa" everywhere else. One term: "casa" for what the cast plays; "Jugador" only for the human.
8. "Salarios" (play_server.py:741 tooltip): the ledger and glossary say wage; period "jornales" or "soldadas". Low confidence on which fits an enslaved/free mix; flag only.
9. "Tesorería" (export_html.py:1127,1294-1297) and "Saldo" (play_server.py:743) for the same treasury: keep Tesorería; the household balance may keep "Saldo" only if named as the stratum's own.
10. Encounter "Esclavo Fugitivo" (play_server.py:2478) against B9 and the glossary (STREAM_CARD says "personas esclavizadas"): period record term "cimarrón" is attested in the Indies; I am medium sure; Daniel's call whether a record term or the neutral gloss shows in play.
11. Mood word "mood": `mood` for a house (cerebro_cartagena.py:202,1109) and, until item 1 of section 1 is done, for the city (:823). Done by the contentment change.
12. "slum" (config.py:795, play_server.py:2594 `slum_index`): internal; check what the visible label says before treating it as a defect. Not verified (read only).

## Acknowledged
None met.

## Not checked
The result line code for the encounter in full (only grep lines 2549-2550). Whether any test matches the engine.py event strings "(happiness=...)". Docs other than the lines listed. The page text of the slum label.

## Asks
- Daniel: confirm "contentment" / "contento" (or choose "satisfacción")? Keep the house mood "contento" or rename it "satisfecho"?
- Daniel: Spanish pages say "PoE" or "pesos", and "Turno" or "vuelta"?
- Daniel: stratum on pages: keep "Estrato" or use "calidad"?

## Next
Next: Laura - AGENT_SYSTEM_DESIGN.md:123,181 and WORKSTREAM_ECONOMY_REVIEW.md:148,205 ("happiness" to "contentment"); add the one glossary line ("happiness" in code = contentment of the city).

## State I left
No scratch subfolder made; only this note written. No logs written.

## About my brief
The brief's graph-query rule came with the tool hooks of the other project and did not apply here; I searched by pattern.
