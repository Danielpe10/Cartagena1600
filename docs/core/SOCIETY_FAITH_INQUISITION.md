# Society, faith and the Holy Office — workplans

**Status:** proposal, 2026-12-02 (night); decisions 1, 2, 6 (option A, upkeep chosen by the house) and 7 taken (§8). **Step 1 built** (S0, F1-F3, F6; §9); **S1 built** (§10), landed 2026-12-06. · **Owner:** Workstream A (simulation) · **Part of:** Line B in `AGENTS_AND_WORLD.md` (world and telenovela); settles **B9** (the slave trade): **option A** chosen 2026-12-02.
**Builds on:** people and families (`c1600/systems/people.py`), the pair ledger (`c1600/systems/relations.py`), politics and the Cabildo (`c1600/systems/politics.py`, `c1600/systems/cabildo.py`, `POLITICS_DESIGN.md`), intel and lies (`c1600/systems/intel.py`, `INTEL_AND_LIES.md`), the chronicle, the residencia.

**Inspiration.** The novel *Cartagena 1600. Cuando el tirano mandó* (Manuel Camacho Montoya): a century of the city told through a converso merchant fleeing the Inquisition, with epidemics, trade and resistance. Its title nods to Joe Arroyo's "Rebelión" ("No le pegue a la negra"), the story of an enslaved man who rises against the master who beat his wife. The game takes themes from both; it reproduces no text or lyrics from either.

---

## 1. Aim

Who you are counts as much as what you own. In Cartagena c. 1600 a merchant's fortune hung on his *nación* (Castilian, Portuguese, Genoese, Flemish), on whether he was an old or a new Christian, on a rumour about his grandmother, on a neighbour's whisper to the Holy Office, on the piety he could afford to show. Most of the city's labour was enslaved, and some of it ran away to the palenques.

The aim is the same as the rest of Line B: **the drama comes from the mechanics.** A secret lineage, a denunciation, a confession that names others, a marriage refused for impure blood, a house frozen by sequestration, an auto de fe, a palenque that raids and treats with the Governor. Every scene traces to the record.

**Principles carried over (unchanged):** facts, not verdicts (no "suspicion score" shown to an agent; it reads the record); engine-written facts, own dice per module, seeded; every peso through a named flow; rule houses use the same verbs and gates as agents; tables and numbers in briefings, not prose; nothing period-true is off the table for being dark; no tokens spent when nothing happens (wake on events).

## 2. What already exists (reviewed)

| Piece | State | Where | Use here |
|---|---|---|---|
| Families: head, spouse, children, ageing, death, succession, marriage with dowry | Built | `c1600/systems/people.py` | Lineage, *nación* and faith attach to people and are inherited |
| Marriage gate "same blood: the Church does not consent" | Built; uses the surname as the test of kinship | `agent_actions._terms_gate` | Becomes a real kin check plus the limpieza question (S1) |
| Foreign houses in the scenario: *Casa Flamenca*, *Genoveses*, *Casa Sevillana*, *Finca Rodrigues*, *criollo* houses | Names only | `c1600/sim/engine.py`, `people.NOT_SURNAMES` | Seed the *nación* of each house (S1, S3) |
| Event "Inquisition Investigation": the richest house fined 80 for price-fixing | Random event, 2% a turn | `c1600/sim/events.py`, `c1600/sim/chronicle.py` | **Wrong jurisdiction**: price-fixing was a matter for the Governor and Cabildo, not the Holy Office. Replace (F1) |
| Events: yellow fever, Holy Week, Portuguese carrack, Dutch contraband | Random events | `c1600/sim/events.py` | Holy Week becomes a feast calendar (S4); fever links to healers (S2 charges) |
| Denunciation to the Governor, favour, seizure, fines, Cabildo seats lost on conviction | P1-P3 built; `DENOUNCE` and contraband (P4) proposed | `c1600/systems/politics.py`, `c1600/systems/cabildo.py` | The Holy Office is a **second jurisdiction** beside the Governor's (S2) |
| Spying, claims, sold reports, lies, audits | Built, not wired | `c1600/systems/intel.py` | Evidence for a delación; a forged proof of limpieza; rumours of lineage |
| Residencia: Governors by name and temperament | Built | `c1600/systems/residencia.py` | Its names already include **Jerónimo de Zuazo** and **García Girón**, the governors in the history of Benkos Biohó (S5) |
| *Barrio Esclavo* zone, less patrolled | Built (map) | `c1600/map/city_map.py` | Where S5 people live; the zone exists, the people do not |
| Enslaved labour | **Inconsistent**: the poor stratum is "labourers, slaves" and earns wages; the *Grande Hacienda* employs "enslaved + indentured" workers who are paid wages | `c1600/sim/config.py` | Resolve with the B9 decision (F2) |
| "Esclavos" tension and "Palenque inminente" gauge | Cosmetic: computed from unemployment in the old Governor-era report | `c1600/server/export_html.py` | Retired with the report, 2026-12-21 (V20) (F3) |
| Church tithe | Only a comment on the idle-gold levy | `c1600/sim/engine.py` | Real *diezmo* as a named flow (S4) |

## 3. The history the design rests on

Checked against published scholarship for this document. Anything shown to players as history should be checked again.

| Fact | Use |
|---|---|
| The Cartagena tribunal of the Holy Office was created by royal decree of 25 February 1610 and began work on 30 November 1610; its district covered the Caribbean and New Granada | The tribunal **arrives** in year 10 of a 1600 start (S2, decision 1) |
| Its procedure rested on denunciation; even anonymous denunciations were taken up, and witnesses were not named to the accused | The accused never learns who denounced him (S2) |
| In the 17th century it tried over 700 cases: about 30% superstition and witchcraft, 11% Protestants, 11% judaizers, the rest blasphemy, bigamy, heretical propositions | The charge mix for rule-driven denunciations (S2) |
| A 1571 decree of Philip II put Indians outside its jurisdiction in matters of faith; baptised Africans were within it | Jurisdiction gates (S2) |
| The tribunal also heard civil suits: its officials and *familiares* had a judicial privilege (*fuero*) that shaped local power | Familiatura as a prize; competing jurisdiction with the Governor (S2b) |
| The tribunal kept its own treasury from confiscations and invested it | The Holy Office as a lender (S2b) |
| Portuguese merchants, many of them New Christians, controlled the slave trade into Cartagena under the union of crowns (1580-1640); the business collapsed after 1640 | The Portuguese *nación* and its networks (S3) |
| Persecution of New Christians in Cartagena peaked in 1636-1638 (the "complicidad grande" in Lima, an auto de fe in Cartagena on 25 March 1638) | The complicity cascade: confessions name others (S2b) |
| Luís Gomes Barreto: a Portuguese New Christian, rich slave trader **and member of the Cabildo**, later tried | New Christians were not barred from office; suspicion is a risk, not a rule (S1) |
| Benkos Biohó escaped in 1599 to the Matuna marshes; in 1605 Governor Jerónimo de Suazo offered a treaty; a truce held from about 1612-1613; the Spanish broke it in 1619, and he was executed on 16 March 1621 under García Girón | The palenque as an actor: raids, treaty, betrayal (S5) |
| A Jesuit mission to the enslaved began in 1605; Alonso de Sandoval's treatise appeared in 1627; Pedro Claver worked at the port from about 1615-1616 | The Church among the enslaved (S4, S5) |

## 4. Workplans

Seven pieces. **S0** and **S1** are the foundation; **S2** is the centre; **S5** waits on a decision.

### S0 Presentation and guardrails (cross-cutting, do first) · Small
Period categories of lineage, faith and colour are dangerous material for a language model and for a stream.
- **Glossary** (`studio/ontology.json` or a new `glossary` block): the period terms the engine may write as record (*cristiano viejo / nuevo*, *nación portuguesa*, *judaizante*, *reconciliado*, *relajado al brazo secular*, *cimarrón*, *palenque*, *bozal*, *ladino*, *libre*). Each has a neutral gloss for the briefing.
- **Agent speech lint** (extends the register lint): no slurs or contempt for any group; lineage of others only as what the record says ("se dice", "consta"); no invented accusations in speech (an accusation is an order, `DELATAR`, not a line of dialogue).
- **Chronicle**: sentences reported, never described (no torture or execution scenes).
- **Stream**: an opening card naming the period's violence; the song is a motif in original lines only.
- Credits line for the novel and the song as inspiration.
- **Tests**: lint rejects a set of bad lines; chronicle templates contain no graphic terms.

### S1 Calidad: nación, faith and limpieza de sangre · Medium
The foundation: who each family is.
- **Data** (on each household in `PeopleBook`, inherited by children):
  - `nacion`: castellana, andaluza, vizcaína, canaria, criolla, portuguesa, genovesa, flamenca. Public. Seeded from the house name where it says so (Flamenca, Genoveses, Rodrigues), else drawn by config shares.
  - `linaje`: `viejo` | `nuevo` (New Christian descent). **Truth, private to the house.**
  - `fama`: what the city believes of the lineage (`limpio` | `se murmura` | `nuevo`). **Public, and may be wrong.** A false rumour can stain an old Christian; a New Christian can pass as clean.
  - `secreto`: practises Judaism in secret (only some New Christian households; a config share). Private.
  - `probanza`: a proof of limpieza on file (turn made, genuine or forged).
  - A child of a New Christian parent is a New Christian: **a marriage is a lineage decision.**
- **Verbs**: `PROBANZA` (commission a proof of limpieza: pesos, N turns; the result follows the truth, unless the house also bribes the witnesses, which yields a forged proof that intel or a trial can expose later). Rumour uses intel's existing `claim` (a claim about a house's lineage, true or false, audited later).
- **Effects, as facts and rules, not scores**: rule houses weigh *fama* when answering a marriage offer (a dowry premium or a refusal); rule voters in the Cabildo weigh it (no bar: Gomes Barreto sat in the Cabildo); a familiatura (S2b) needs a probanza; *fama* and *secreto* feed the tribunal (S2).
- **Briefing tab "Linaje y nación"**: own truth, own fama, own probanza; others' nación and fama only.
- **Fix F5**: the marriage gate checks kinship in the people book (first cousins need a dispensation, S4) instead of comparing surnames.
- **Tests**: inheritance through marriage; a forged probanza is exposed by an audit; a briefing never shows another house's `linaje` or `secreto`; deterministic per seed; the economy's dice untouched.

### S2 The Holy Office · Large, in two phases
A third authority beside the Governor and the Cabildo, with its own rules: secret accusers, slow trials, frozen fortunes.

**S2a The tribunal, the delación, the sentence**
- **Module** `inquisicion.py` (state only, own dice), `turn_log["santo_oficio"]`. Two inquisitors and a prosecutor with a temperament (zealous, venal, cautious), drawn like the residencia's Governors. Rule-driven first; an agent later through role profiles (A4).
- **Arrival** (decided: **from turn 1**). The tribunal sits from the first turn, ten years earlier than history; the game says so in its credits, not in play.
- **Edicto de fe**, once a year: for a few turns denunciations are invited. Rule households denounce by rule (the charge mix in §3, weighted by *fama*, enmity in the pair ledger, foreigners for Protestantism, healers for witchcraft).
- **`DELATAR <house> <charge> [evidence]`**, any house: charges `judaizante`, `blasfemia`, `bigamia`, `hechiceria`, `luterano`, `proposicion`. Evidence is an intel record. No cost in pesos; the accuser is recorded for the tribunal and the replay, **never shown to the accused**. A false witness is rarely found out (decision 3), and is then penanced and fined.
- **Jurisdiction gates**: no case against Indians (1571); baptised Africans can be tried (mostly witchcraft and blasphemy); foreigners for Protestantism.
- **The pipeline**:

| Stage | What happens | Record |
|---|---|---|
| Calificación | Charge × evidence × fama × truth: filed away, or the case opens | Private to the tribunal |
| Prisión y secuestro | The head is jailed; the house's cash and goods are **sequestered** into the tribunal's holding account; a steward runs the buildings by rule; no orders from the house except its defence; creditors' claims are registered | Public: "El Santo Oficio prende a…" |
| Proceso | Lasts several turns (the tribunal is slow) | Turns in prison |
| Sentencia | **Absuelto**: goods back minus costs. **Penitenciado / reconciliado**: fine, partial confiscation, *sambenito* (fama to `nuevo`, barred from office for N years, loses a Cabildo seat). **Relajado** (decided: possible): the head is executed by the secular arm, told as one record line; full confiscation; succession | Public at the auto |
| Auto de fe | When sentences gather: a public day; the chronicle's headline; a crowd (demand shock) | Public |

- **Money**: a new named account `SANTO_OFICIO` (inside the city). Sequestration moves cash and goods there; acquittal returns them; confiscation keeps them; the tribunal pays its officials to the households (named flow). Unexplained ≈ 0 still holds.
- **Briefing tab "El Santo Oficio"**: public facts (edict open, who is in prison, sentences); own exposure (your own secret, the delaciones you made); never who denounced you.
- **Wake triggers**: the edict opens; a house is arrested (its kin and partners wake); a sentence.
- **Replaces** the "Inquisition Investigation" random event (F1).
- **Tests**: an accuser is never visible to the accused; money conserved through sequestration, acquittal and confiscation; no case against an Indian; rule runs over 3 seeds × 80 turns stay within a ceiling of arrests a year and do not wipe out a *nación*; deterministic.

**S2b Confession, familiares, the tribunal's money, the clash of jurisdictions**
- **The defence, an order of the accused house**: `NEGAR` (deny), `CONFESAR` (confess), `CONFESAR` naming others (`nombra: [houses]`). Confession lightens the sentence; naming others lightens it more and opens cases against them. **This is the complicity cascade of 1636-1638**: one arrest can unravel a network. A cap per year keeps it from emptying the city (tuned in tests). An agent's choice here is the strongest scene the game can produce: save your house, or your friends.
- **`FAMILIATURA`**: a house with a probanza applies (fee, gifts to the tribunal). A *familiar* gets the **fuero**: his civil cases go to the tribunal, not the Governor, so the Governor's `SEIZE` and `DEMAND` hearings cannot reach him. He also hears of arrests a turn early.
- **Competencia**: when the Governor acts against a *familiar*, a jurisdiction conflict opens; the Crown settles it at the next residencia (a count for or against him).
- **The tribunal as lender**: its surplus is lent as *censos* (fixed rate, long term) through the debt book (`politics.DebtBook`), lender of record "Santo Oficio". Persecution moves capital from accused houses to its debtors.
- **Tests**: a confession naming others opens their cases; the cap holds; a familiar's debt cannot be seized by the Governor; a competencia reaches the residencia; censos conserve money.

### S3 The Portuguese nation and the converso networks · Medium
The novel's world: merchants with a correspondent in Lisbon, a cousin in Lima, a factor in Luanda.
- **Correspondents**: houses of the Portuguese *nación* belong to a network. Membership gives cheaper imports (a discount on the outside price) and credit from abroad (a line in the debt book from `EXTERIOR`).
- **Contagion**: when a member is arrested, credit across the network tightens for N turns, and members may be named in confession (S2b). The network that made them rich is the thread that pulls them down.
- **Composición de extranjeros**: foreign houses must pay to regularise their residence or face expulsion. Governor verbs `COMPONER <house> <pesos>` and `DESTERRAR <house>` (exile: the house is sold off, the family leaves). Composed houses are recorded.
- **Era events**: the 1636 persecution wave and the 1640 separation of Portugal (Portuguese houses suspect, network credit cut). A 1600 start reaches them only in long runs; decision 9 proposes a second scenario start.
- **The asiento** (only if B9 option A or B): the Portuguese houses run the licensed trade.
- **Tests**: network discount and credit show in the ledger; an arrest tightens credit for the others; an exiled house leaves no money unaccounted.

### S4 The Church, piety and brotherhoods · Medium
Piety was public, costly and useful: it bought standing, credit and protection from suspicion.
- **Diezmo**: a tithe on farm output to a named account `IGLESIA`; the Church pays the clergy (the middle stratum's "church stipends", today paid by the Crown endowment, move to this flow).
- **Obras pías**: `CAPELLANIA <pesos>` endows a chaplaincy. The capital goes to the Church, which lends it as *censos* (like the tribunal). The house gains a recorded act of piety, which the tribunal's calificación and rule voters read.
- **Cofradías**: brotherhoods by trade, by *nación*, and the African *cabildos de nación* (Arará, Carabalí, Congo, Mina: S5). `JOIN_COFRADIA`; members count in the pair ledger; a *mayordomo* pays for the feast and gains standing.
- **Compadrazgo**: build the `COMPADRE` offer already designed in `POLITICS_DESIGN.md` §4.2: a kin-like tie cheaper than marriage.
- **The feast calendar** (F4): Holy Week, La Candelaria, Corpus by season (4 turns a year), instead of Holy Week as a 4% random event. Each feast moves demand (wax, cloth, food) and halts work.
- **Dispensations**: marriage between cousins needs one from the bishop (pesos), for S1.
- **Later**: the bishop as an office (A4); ecclesiastical asylum.
- **Tests**: tithe and endowments conserve money; a capellanía's capital is lent; piety on record changes a rule tribunal's calificación.

### S5 Bondage, castas and resistance (settles B9) · Large · **option A chosen**
**Today the game half-shows slavery and half-hides it** (§2: a slave quarter with no people in it, enslaved workers paid wages, a cosmetic palenque gauge). That is the worst of both. Three ways forward:

| Option | What it is | Gains | Costs |
|---|---|---|---|
| **A. In the economy, as people with agency** | Houses hold enslaved labour gangs (*cuadrillas*) as capital: bought once from the asiento (money to `EXTERIOR`), upkeep instead of wages. **No market where houses trade individual people.** The enslaved act: flight (*cimarronaje*) driven by conditions and the palenque's pull; manumission and self-purchase (*coartación*) creating free people of colour as a growing stratum; cabildos de nación (S4); the palenque as an actor | True to the period and to the song; the economy's labour becomes right (ECON review §6); strong drama | The player optimises a system built on human beings; stream and audience risk; needs S0 first |
| **B. Off-screen** | The trade is an outside money flow (the asiento's ships bring silver and demand); labour stays waged; the palenque still acts | Simpler; keeps the resistance story | Labour model stays late-colonial; the city's main business is unseen |
| **C. Abstract** | No mechanic; the chronicle and the music carry it; palenque as random events | Cheapest | Least honest; the song's story has no place in the mechanics |

**Chosen: A** (Daniel, 2026-12-02), with the line "people, never inventory": no buying or selling of persons between houses, no per-person prices in any table, flight and resistance as real outcomes. **Decided (6b, 2026-12-02): a house sets the upkeep of the people it holds.** Low upkeep saves money; flight rises and revolt becomes possible, so the song's outrage and revolt come out of the mechanics. Upkeep is an order (`MANTENER <level>`), gated and recorded like any other; the chronicle tells revolts and flights, never the treatment itself.

Pieces of S5 once an option is chosen:
- **Labour regimes**: free wage labour, enslaved gangs (A), Indians under *encomienda* tribute and hired labour (*concierto*) from nearby towns (tribute as a named flow from `CAMPO`; outside the Inquisition).
- **Flight and the palenque** (A and B): a palenque grows with flights; raids hit haciendas and roads; it trades with the poor. Governor verbs `ENTRADA` (an armed expedition: cost, may fail) and `PACTAR` (a treaty: autonomy, no more runaways accepted, peace on the roads); breaking a pact is recorded and judged at the residencia. This is the arc of Benkos Biohó (1599-1621), built from mechanics, with **fictional stand-ins** (decided): an invented palenque leader and invented governors, so the game claims no real person's words or deeds.
- **The afrenta** (the song): an outrage on a holding (a house with low upkeep and a harsh overseer) can set off a revolt and flight from that house, told in the chronicle. Vengeance comes from the system, not from a script.
- **Manumission**: `MANUMITIR` (free a gang member, recorded as piety) and self-purchase over time; free people of colour join the middle stratum and the militia.
- **Tests**: no order can transfer people between houses; flight rates respond to conditions; the palenque's raids and the treaty conserve money; replay identical per seed.

### S6 Small fixes found in the review · Small
| # | Fix | Where |
|---|---|---|
| F1 | Remove the "Inquisition Investigation" price-fixing fine (wrong jurisdiction); until S2, relabel it as a Governor's *visita* | `c1600/sim/events.py`, `c1600/sim/chronicle.py` |
| F2 | Enslaved workers paid wages: settled by option A (S5); until S5 lands, rename the stratum comment to "labourers" so the code does not claim what it does not do | `c1600/sim/config.py` |
| F3 | Retire the cosmetic "Esclavos / Palenque inminente" gauge, or rebuild it on S5. *Done 2026-12-21: retired with the report (V20)* | `c1600/server/export_html.py` |
| F4 | Holy Week from a random event to the calendar | `c1600/sim/events.py` → S4 |
| F5 | Kinship check from surnames to the people book | `agent_actions._terms_gate` → S1 |
| F6 | Replace the real governors in the residencia's name list (Jerónimo de Zuazo, García Girón and the others) with invented names (decision 7) | `c1600/systems/residencia.py` |

## 5. Order of work

| Step | Piece | Why here |
|---|---|---|
| 1 | **S0** guardrails, **F1-F3** | Before any model speaks about lineage or faith |
| 2 | **S1** calidad | Everything else reads it |
| 3 | **S2a** tribunal, delación, sentence, auto | The centre; the first scenes (arrests, sequestration, autos) |
| 4 | **S4** Church and piety | Piety is the counterweight to suspicion; censos give the tribunal and Church money somewhere to go |
| 5 | **S2b** confession, familiares, competencia, censos | The cascade and the clash with the Governor |
| 6 | **S3** Portuguese networks | Needs S1 and S2b to matter |
| 7 | **S5** bondage and resistance | Any time after the decision and S0; the palenque part can come first |

**Intel** is wired (2026-12-02), as step 3 needs: delaciones, rumours and forged proofs all use it.

## 6. Measurement
Behaviours over at least four runs per condition, as in `POLITICS_DESIGN.md`: delaciones made (true and false), arrests, confessions and names given, houses ruined by sequestration, sentences by kind, marriages refused or priced up on *fama*, forged proofs exposed, familiaturas, competencias, capellanías, flights and palenque size (S5). Always: money unexplained ≈ 0; the economy alive (no wave of failures that the persecution alone explains, unless that is the scene being tested).

## 7. Risks
- **Persecution that eats the economy**: the cascade can empty a *nación* in a few turns. The annual cap, the tribunal's slowness and its temperament are the brakes; watch for it in the measurement.
- **Model behaviour**: providers may refuse, moralise or drift into slurs when prompts carry lineage and faith. S0 first, then a live xAI run with the lint on and the decisions file checked.
- **Stream and audience**: Inquisition and slavery content on a public stream needs the opening card and the speech lint; check platform rules before going live.
- **Token cost**: more tabs and wake triggers. Keep tabs to tables; wake only on the triggers listed.
- **History**: §3 is checked against scholarship; names, dates and offices shown to players should be checked again. Benkos Biohó is semi-legendary in parts of the record.
- **Parallel work**: `c1600/orders/agent_actions.py`, `c1600/sim/engine.py` and the briefing are edited by other sessions; land each piece small, with its tests.

## 8. Decisions for Daniel
1. ~~When does the tribunal exist?~~ **Decided 2026-12-02: from turn 1.**
2. ~~Relajación as a sentence?~~ **Decided 2026-12-02: possible**, told only as a record line.
3. **False witnesses**: rarely found out (true to the period; denunciation becomes a cheap weapon) or often (a balance brake)?
4. **Confession naming others** (the complicity cascade): in from S2a, or held for S2b?
5. **Shares**: how many Portuguese houses are New Christians, and how many of those practise in secret? (Proposed: 60% and 30%.)
6. ~~B9: option A, B or C?~~ **Decided 2026-12-02: A** (people with agency, never inventory).
   6b. ~~Upkeep set by the house?~~ **Decided 2026-12-02: yes**, with flight and revolt as consequences.
7. ~~Real people?~~ **Decided 2026-12-02: fictional stand-ins** for Benkos Biohó and the governors (F6).
8. **Glossary**: approve the period terms the engine may write, and those agents may never use.
9. **Later eras**: the 1636 wave and the 1640 break as events in long runs, or a second scenario starting in 1636?

## 9. Built: step 1 (2026-12-02, night)

**Files.** New `c1600/sim/glossary.py` (period terms the engine may write, with glosses; `scrub()` for agent speech; the prompt rule; the stream card text), `tests/whole/test_guardrails.py` (9 tests), `CREDITS.md`. Changed: `c1600/brain/cerebro_cartagena.py` (`fill_and_lint` runs `scrub`; the rule is in the house and Governor registers; `BRIEFING_TOKEN_BUDGET` 5800 → 5820), `c1600/sim/events.py` and `c1600/sim/chronicle.py` and `studio/world.json` (F1), `c1600/sim/config.py` comments (F2), `c1600/server/export_html.py` (F3), `c1600/systems/residencia.py` (F6). Uncommitted: other sessions have work in progress in the same tree.

**S0, as built**
- Agent speech loses any sentence that accuses anyone of a faith crime, speaks of blood, lineage, descent, colour or casta, or insults a people. "Negro/negra" is caught only as a noun with an article or determiner ("los negros"), so "paño negro" and "tinta negra" pass; "indio(s)" is caught, "las Indias" is not. Each struck sentence counts as a speech repair in the brain's stats.
- The prompt rule is one short line (~17 tokens) because it is sent on every call.
- The word lists are a proposal: decision 8 (the glossary) is still open.
- **Not done:** the stream's opening card. Its text is `glossary.STREAM_CARD`; showing it belongs to the spectator view (`static/spectate.html`, the art workstream).

**Fixes**
- F1: the random event is now "Governor's Visita" (same weight and fine); the Holy Office no longer fines price-fixing.
- F2: config comments no longer call waged workers enslaved.
- F3: the report's "Esclavos" gauge and its "Palenque inminente" warning are gone; the card says enslaved people are not modelled yet.
- F6: the residencia's ten Governors have invented names (same count, so seeded draws are unchanged).

**Tests.** 9 new; full suite green when run in parts (the whole suite exceeds one shell call on this machine). One failure seen mid-run (`test_typed_orders_narrowed_schema_preview_and_gates`) came from another session's edit in progress and passed on rerun with these changes in place.

## 10. Built: S1 calidad (2026-12-02, night; landed on `main` 2026-12-06)

**Files.** Changed: `c1600/systems/people.py` (nación, lineage, fama, secret practice, probanza, cousins; the "blood and name" briefing lines), `c1600/orders/agent_actions.py` (verb `PROBANZA`: table, text and JSON forms, gates, dry run, menu; marriage gate; rule houses weigh fama; spying can expose a bought proof; yearly rule probanza), `c1600/sim/engine.py` (proofs read each turn; rule probanzas once a year), `c1600/sim/config.py` (the S1 constants), `studio/ontology.json` (regenerated). New: `tests/core/test_calidad.py` (22 tests). `tests/core/test_politics.py` as on `main` (its stricter loan test still holds with S1).

**As built**
- **Every household** has a *nación* (public; from the house name where it says so: Flamenca, Genoveses, Sevillana, Criollo, Rodrigues; else drawn), a **true lineage** (old or New Christian; only the house itself sees it), a **fama** (what the city believes: `limpio`, `se murmura`, `nuevo`; public, and may be wrong) and, for some New Christian houses, **secret practice** (private). Shares use the proposed values of decision 5 (60% of Portuguese houses New Christian, 30% of those in secret), as config constants.
- **Its own dice.** The lineage is drawn from a separate random stream; a test proves the families' births and deaths are unchanged.
- **Blood passes through marriage.** A wife keeps her lineage and her house of origin; a child of a New Christian parent is a New Christian and remembers its mother's house. A marriage into a house of doubtful fama stains the other house's fama to at least `se murmura`.
- **F5:** the Church refuses one family, and first cousins (a mother from the other house) need a dispensation (to come with the bishop, S4). The surname test is gone.
- **`PROBANZA [pesos to the witnesses]`.** 60 pesos to the notary and witnesses (middle households), read in 2 turns. Old Christian blood is proved; New Christian blood fails (fama becomes `nuevo`) unless 120+ pesos bought the witnesses (poor households): then the proof stands and is marked bought, privately. A bought proof is **found out** with a 35% chance when another house spies on the books; the scandal is public and fama becomes `nuevo`. The public record is the same for an honest and a bought proof.
- **Rule houses** ask a dearer dowry of a doubted bride's house (×2 `se murmura`, ×4 `nuevo`), pay less to marry into a doubted groom's house, and weigh a candidate's fama in Cabildo votes (−1 / −3) unless their own fama is doubted. Once a year a rule house of clean blood that the city doubts has it proved; rule houses never buy witnesses.
- **The briefing** ("Your blood and name") shows a house its own truth, its secret, its probanza and the fama of its kin, with the rule in one line. It is **sent only when it bears on a decision** (a doubted fama, New Christian blood, a Portuguese house, a proof under way), so clean houses pay no tokens. The marriage menu notes nación and fama only for a foreign nación or a doubted fama. The briefing's bound is `BRIEFING_TOKEN_BUDGET` (9,000, A18); S1's worst case is about 8,440. Kin listed in the blood lines are capped (`BRIEFING_KIN_MAX`, 6).
- **Money**: every peso named. Measured 2026-12-06 after landing (Tomas): unexplained 0.0 in every turn of 100, both scenarios, seeds 1700 and 42, the 1586 start on and off. On `cartagena_1600` no house fails; on `default` 1-3 houses fail, as on `main`.
- **Happiness:** a single turn-40 reading falls (0.768 → 0.733 on seed 1700): probanza payments and fama-weighted dowries put the city on another path. Averaged over 9 seeds and 100 turns it is 0.6925 against 0.6949 on `main`.
- **Gates added on landing (QA 2026-12-06):** the text order is read exactly (`PROBANZA` or `PROBANZA <pesos>`; a sign or a second number is not an order); `PROBANZA` alone is an honest proof (0 pesos); a negative or endless sum, or a JSON amount that is not a number, is refused at shape; **a proof that failed or was found bought cannot be redone** (provisional, question 1 below).
- **Questions for Daniel:** (1) may a house whose proof failed or was exposed order another one? Today: no. (2) Decision 5 (60% and 30%) is still open; S1 runs on the proposed values. (3) A rule house asks four times the dowry of a `nuevo` bride's house, which no house pays, so `nuevo` daughters never marry into rule houses: intended?

**Seen in rule runs (80 turns, 2026-12-02, before landing):** 3-5 New Christian houses per seed, 1-2 practising in secret; 4-5 proofs, all of clean blood; 10-25 marriages; fama mostly `limpio`, 2-6 houses doubted.

**Not yet:** rumours of lineage as intel claims; exposure at trial (S2); the dispensation (S4).

