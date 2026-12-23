# Politics, favour and debt — design

**Status:** P1–P5 **built and committed** 2026-12-02 (night): debt book, favour and the Governor's powers, Cabildo, contraband and denunciation, the residencia's integrity count. See §9–§11. The Cabildo was reworked on 2026-12-08 after the live runs (§12), which replaces the election and voting rules of §10; why a house would care for a seat is §13; Honra in the vote and the city's petition to the Governor (`RESOLVE`) are §14; a candidacy lasts until withdrawn (ruling A31, 2026-12-21) is §15. Jail is for later. **Part of:** Line B, pieces B4 (Cabildo), B6 (favour, gifts, contraband), and the debt layer of B2 in `docs/agents/AGENTS_AND_WORLD.md`. **Builds on:** the Governor as an agent, petitions, the residencia, the pair ledger, letters, intel (`docs/core/INTEL_AND_LIES.md`).

## 1. Aim

Make the city a place where *who you know and what you owe* matters as much as what you make. Houses should be able to court the Governor, owe and be owed, stand for the Cabildo, denounce a rival, smuggle, and suffer for it: fines, seizure, loss of a licence, loss of a seat. Every scene must trace to decisions in the record. The engine keeps the facts; the agents supply the motives; the chronicle tells it.

**Decisions already made (Daniel, 2026-12-02)**
1. A house can lose its seat, have goods seized, or be fined: all of it can happen.
2. The Governor's favourites **really do** get different treatment. Courting the Governor for what might come your way is the point, not only something the audit notices.
3. Debt: "we have a whole debt work done". Reviewed in §3: it is a rule-run loan system, partly built, untested, with defects. Enforcement as in §5; **jail later**.
4. The Governor hears **a few cases a turn, the most likeable to him first**.
5. Gifts are seen **only by the interested parties** (giver and receiver), not by rivals.
6. Cabildo: **one vote per house**.
7. Order: build P1 and P2 together.

## 2. What exists (reviewed)

| Piece | State | Where | Use here |
|---|---|---|---|
| Governor as an agent | Orders `TAX`, `TARIFF`, `SPEND`, `DENY`; answers petitions | `agent_actions`, `c1600/systems/governor.py` | The seat of favour; needs more powers (§4.3) |
| Petitions | A house asks for an exact order; granted, part-granted, denied or lapsed | `c1600/systems/petitions.py` | The ordinary road to the Governor; favour decides which are heard |
| Residencia | Every 12 turns the Crown audits him on garrison, guard, contentment, growth, failures, treasury; two failed counts remove him; a new Governor with a new temperament | `c1600/systems/residencia.py` | Add a corruption count (§4.5) |
| Licences | Houses carry `licenses` (`farm`, `industry`, `trade`) fixed at creation | `c1600/sim/engine.py` | A real lever to grant and revoke |
| Tariffs | Per-good almojarifazgo | `c1600/systems/trade_policy.py` | A real lever to exempt (franchise) |
| Gremios | Floor, shared market, fines, expulsion | `c1600/systems/gremios.py` | Cabildo will confirm or break them |
| Pair ledger, kin, marriage | Engine-written record between pairs | `c1600/systems/relations.py`, `c1600/systems/people.py` | Blocs and favours read from it |
| Intel | Spying, claims, audits | `c1600/systems/intel.py` | Evidence for denunciation; forged evidence |
| Seizure | Only the bodega: a defaulting tenant's goods are cleared | `c1600/buildings/bodega.py` | The one seizure precedent |
| Cabildo, gifts, contraband, denunciation | **Not built** | | §4 |

## 3. The debt work, verified

**What is there.** `engine._credit_step` is a rule-run loan system: a house whose cash is at or below zero (`CREDIT_GOLD_TRIGGER`) is lent 275 by the richest solvent merchant or bodega house (`CREDIT_LOAN_AMOUNT`), at 2% a turn (`CREDIT_INTEREST_RATE`), repaid at 8% of the balance a turn while solvent, at most two tranches. Loans live on the borrower as `_active_loans`; the brain is shown "DEBT: n loan(s) outstanding". The design (`AGENT_SYSTEM_DESIGN.md` §deals) specifies an `OFFER_LOAN` verb, default costs and `lent` / `loan_repaid` / `defaulted` events, **none of which is built**: no house can lend, borrow or choose.

**What I measured** (scratch copy, scenario `cartagena_1600`, 80 turns, three seeds):

| Seed | Loans | Peak owed | Bankrupt owing | Money unexplained (max) |
|---|---|---|---|---|
| 1700 | 1 (turn 63) | 275 | none | 0.10 |
| 7 | 1 (turn 80) | 275 | none | 0.01 |
| 42 | 5 (first turn 45) | 1,221 | La Casa Flamenca: three loans, 168 + 257 + 308 | 0.10 |

**Findings**
1. **Money is conserved** by loans (transfers only).
2. **Credit is nearly inert**: one loan in 80 turns on two of three seeds. Only houses at zero cash qualify, and the city rarely gets there.
3. **A bankrupt borrower's debt grows without end.** On seed 42 the three loans were 275 each; they now stand at 168, 257 and 308, still accruing 2% a turn with no repayment, no write-off, no seizure. The lender carries a phantom asset forever (732 owed to one house, 488 to another).
4. **No enforcement of any kind**: no seizure, licence loss, embargo or jail. Default has no consequence except the borrower's own failure.
5. **Nobody chooses**: lender and borrower are picked by rule; the pair ledger does not see loans; an agent cannot lend, borrow, refuse or forgive.
6. **No test covers it** (`grep` of `tests/` finds nothing on loans, credit or debt).
7. **The bodega's default seizure clears the tenant's goods**; as written they are not handed to the owner (`c1600/buildings/bodega.py`). Worth a second look; I did not test it.

These must be fixed before debt carries the weight of the politics (§6, P1).

## 4. The design

### 4.1 Principles (the same ones the agents already live by)
- Same verbs and gates for houses, the Governor and a human player. Rule-driven houses play the same game by rule.
- **Facts, not verdicts.** The engine writes who gave what, who owes whom, who was granted what. There is no "favour score" shown to an agent; it reads the record and judges. For a *rule-driven* Governor the record is turned into treatment by a plain rule (a decayed sum of recorded gifts and services weighs in his tie-breaks); it is a rule, not a number the houses can read.
- Nothing true to the period is vetoed for being dark.
- Power runs through the Governor and the Cabildo. A house cannot seize another's goods; it can **demand**, **petition**, **denounce**, and the authority decides.
- Every sanction needs an order from an authority and leaves a record; a sanction can be appealed by petition, and the Crown's residencia sees them.
- No cost in tokens when nothing is happening: houses wake on a debt due, an accusation, an election, a gift received.

### 4.2 Relationship tools (houses)

| Verb | What it does | Gates |
|---|---|---|
| `GIFT` to a house or the Governor | Pesos or goods, recorded with date and giver; the Governor's gifts are visible to the residencia | Means; a cap per turn; gifts to the Governor above a threshold are flagged |
| `OFFER` terms `LOAN` | Lend `amount` at `rate` for `due` turns, optional `pledge` (a stock, a building, a licence). Replaces the rule-run lender; the rule lender stays as lender of last resort | Lender cash with reserve; exposure at most 30% of its cash (as in the earlier design) |
| `DEMAND` payment | Calls a debt that is due; opens a case with the Governor | The debt is due and unpaid |
| `OFFER` terms `PLEDGE` | A promise with a penalty in pesos (for example, hold a floor or deliver cloth by turn N); breaking it is recorded and the penalty is paid by the engine | Both sides' means |
| `OFFER` terms `COMPADRE` | A godparent bond: kin-like standing in the record, cheaper than marriage, open to houses that cannot marry | Both consent; a limit per house |
| `FORGIVE` | Writes off a debt, recorded | The creditor |

### 4.3 The Governor's powers (his favourites are real)
New orders, available to the Governor only, each gated and recorded:

| Verb | Effect | Notes |
|---|---|---|
| `GRANT` licence / franchise | Gives a house a `licenses` entry (`trade`, `industry`, `farm`) or a tariff exemption on one good for N turns | The prize of courting him |
| `REVOKE` | Takes one away | Needs a reason in the record (a denunciation, a default, a breach) or it counts against him at the residencia |
| `SEIZE` | Takes goods or a building from a house to pay a proven debt or fine, or as punishment | Evidence in the record; the proceeds go to the creditor or the treasury |
| `FINE` / `PARDON` | Sets or lifts a fine | |
| `HEAR` | Chooses which petitions and cases to take up this turn | He has limited attention: a few cases a turn, so access is scarce |

His temperament (from the residencia) shapes how he uses these. A rule-driven Governor uses the same verbs by rule.

### 4.4 The Cabildo
- Eight seats (two alcaldes ordinarios, six regidores) filled by election at a fixed turn each year. Per the decision, **seats are elected, not bought**; wealth buys reputation (gifts, loans, compadres), and reputation wins votes.
- `STAND` for a seat; `VOTE`; `MOTION`. Motions: the bread price cap (*tasa*), confirming or breaking a guild, the local share of the alcabala, recommending a licence. The Governor presides, can veto, and can be overruled only by the Crown (which means the residencia counts it).
- A house that loses its debts case, is expelled from a guild or is convicted of a breach can **lose its seat**; a seat can also be lost by a failed house.
- Blocs are not scripted: they fall out of the ledger (who owes whom, who is kin, whose gifts were taken).

### 4.5 Contraband, denunciation, and the audit
- `SMUGGLE`: sell or land goods unregistered. Higher margin; a chance of seizure rising with the Governor's attention and with denunciations.
- `DENOUNCE` a house to the Governor with an optional `evidence` (an intel record, a spy report). A **false** denunciation is not refused; if the Governor's inquiry finds nothing, the accuser is fined, and the ledger records it.
- **Residencia, new count: integrity.** Gifts received above a threshold, seizures without a recorded reason and favourites' franchises are weighed; two failed counts still remove him. Courting him is therefore a gamble for both sides.

### 4.6 Data and contracts
- New module `c1600/systems/politics.py` (state only, like `c1600/systems/messages.py`): `DebtBook` (replaces `_active_loans`: lender, borrower, principal, rate, due, pledge, status), a favour ledger (gifts and services), the Cabildo (seats, terms, motions, votes), cases (demands, denunciations). `turn_log["politics"]`, absorbed by `c1600/systems/relations.py`, told by `c1600/sim/chronicle.py`, shown as briefing tabs: **Your debts**, **Your standing at court** (facts: gifts you gave, petitions answered, who was granted what this term; public), **The Cabildo**.
- Orders arrive through `agent_actions` (the verb table), as for intel; the ontology is regenerated.
- Everything deterministic from the seed, with its own dice (as `c1600/systems/people.py` and `c1600/systems/intel.py`).

## 5. Proposed rule for debt enforcement (to confirm)
A creditor `DEMAND`s a debt that is due. The Governor hears it (limited attention; favour decides how soon) and may: order payment from cash; `SEIZE` goods or the pledge up to the debt; `REVOKE` a licence until paid; or let it lie. An unpaid debt at bankruptcy is settled from what the house owns in a fixed order (goods, buildings, pledge) and the remainder is **written off and recorded**, so no phantom asset stays on a lender's books. A favoured debtor is protected by the Governor's choice, and that is recorded for the residencia. Jail (a head of house out of play for N turns) is a later option.

## 6. Order of work

| Phase | Content | Tests that must pass |
|---|---|---|
| **P1 Debt book** | `DebtBook`; migrate `_credit_step` onto it; interest stops on bankruptcy and the debt is settled and written off; the pair ledger sees loans; `LOAN` offers and `FORGIVE`; fix or confirm the bodega seizure | Money conserved over 3 seeds × 80 turns with loans; a bankrupt borrower's debt is settled and written off; a dry run leaves nothing; credit fires under a forced-distress scenario |
| **P2 Favour and the Governor's powers** | `GIFT`, `GRANT`, `REVOKE`, `SEIZE`, `FINE`, `PARDON`, `HEAR`; the favour ledger; rule Governor's use of the record; the briefing tab | A gift is recorded and visible; a favoured and an unfavoured house with the same petition are treated differently under a rule Governor; every sanction leaves a record; money conserved |
| **P3 Cabildo** | Election, `STAND`, `VOTE`, `MOTION`, veto, loss of seat | Elections are deterministic from the seed; a motion changes the tasa; a seat is lost on conviction |
| **P4 Contraband and denunciation** | `SMUGGLE`, `DENOUNCE`, inquiry, false-denunciation fine; intel as evidence | Seizure proceeds go where the rule says; no goods vanish |
| **P5 Residencia integrity count** | The new count and its removal rule | A corrupt scripted Governor is removed; an honest one is confirmed |

**Measurement** (behaviours over at least four runs per condition, not worth): gifts given, petitions granted to givers against others, debts called, seizures, licences revoked, seats lost, denunciations and how many were false, Governors removed.

## 7. Risks
- **Snowballing power**: a favoured house can be made nearly untouchable. The residencia, the Crown's removal, and the Governor's limited attention are the checks; watch for a run where one house wins everything and tune the integrity count.
- **Token cost** of more verbs: kept down by wake triggers, a short list of verbs per role (the schema is narrowed per agent), and houses that do nothing costing nothing.
- **The era**: ranks, offices and the practice of buying posts are from general knowledge and should be checked before any of it is presented as history.
- **Governor-as-agent dependence**: with a weak model the Governor may ignore his powers; the rule-driven Governor is the fallback and the baseline for measuring.

## 8. Decisions for Daniel (answered 2026-12-02; see §1)
1. **Enforcement** as in §5? In particular, do you want jail (a head of house out for N turns) now or later?
2. **Governor's attention**: a few cases a turn (scarce access, so courting matters), or all of them?
3. **How visible is favour?** Proposed: the record of what the Governor granted this term is public; the gifts a house gave are visible to the Governor and the residencia, not to rivals. Or should rivals see them too (more scandal)?
4. **A Cabildo vote**: one vote per house, or weighted by standing (vecino status, kin, wealth)?
5. **Order**: P1 (debt) first as proposed, or start with the Governor's powers (P2) because it is the more visible to a viewer?

## 9. Built: P1 and P2 (2026-12-02, night)

**Files.** New `c1600/systems/politics.py` (the book: loans, gifts, cases, grants, goods held by the Crown; briefing lines, pair-ledger counts, chronicle lines) and `tests/core/test_politics.py` (13 tests). Changed: `c1600/sim/engine.py` (credit step on the book; rule creditors and the rule Governor each turn; `turn_log["politics"]`), `c1600/orders/agent_actions.py` (verbs, gates, order menus, schema, dry run), `c1600/systems/messages.py` (loan terms text), `c1600/systems/relations.py`, `c1600/sim/chronicle.py`, `c1600/brain/cerebro_cartagena.py` (briefing tab for houses, docket for the Governor; `SCHEMA_TOKEN_BUDGET` 1250 → 1350). Ontology regenerated. Full suite: 96 passed.

**Verbs.** Houses: `GIFT <house|Governor> <pesos>`, `REPAY <creditor> <pesos>`, `DEMAND <debtor>`, `FORGIVE <debtor>`; offers `LOAN` / `BORROW` (amount, rate a turn, turns). Governor: `GRANT` / `REVOKE <house> <trade|industry|farm>`, `SEIZE <house> <pesos>`, `FINE <house> <pesos>`, `PARDON <house>`, `DISMISS <house that demanded>`; at most 3 such acts a turn.

**How it behaves**
- Loans live in one book. The old rule lender still lends to houses that run dry, on the same terms as before. Offered loans are paid in full from the due turn while the borrower has more than 20 in cash.
- A bankrupt borrower pays its creditors from cash, then goods at the market price, largest debt first; interest stops; the rest is **written off** and recorded. Seed 42: the three loans to La Casa Flamenca are settled (one paid in full, two written off, 265 lost) instead of growing forever.
- An overdue loan may be demanded; a rule creditor demands one turn after due and waits 4 turns after a dismissal before demanding again.
- The docket: open cases and petitions, ordered by the filer's gifts to the Governor (fading with an 8-turn half-life), then the oldest. He takes up 2 a turn; the rest wait. The Governor's briefing shows only those 2 and how many wait.
- A rule Governor grants a heard petition when the filer has given him 25 or more (decayed); dismisses a demand when the debtor stands 10 or more better with him than the creditor, else seizes for the creditor; grants a trade licence to a house that has given him 60 or more. With no gifts, runs are as before (petitions lapse).
- An agent Governor replaces the rule Governor from his first decision.
- Gifts to the Governor are paid to the notables' households (named flow `high:regalos al gobernador`); gifts between houses are transfers. Gifts appear only in the giver's and receiver's briefings and pair ledger; the chronicle does not tell them. Fines go to the treasury; what a house cannot pay becomes a debt to the Crown. A Crown seizure takes cash to the treasury and holds goods; `PARDON` forgives Crown debts and returns the goods.
- Money conserved: unexplained at most 0.10 over 80 turns on seeds 1700, 7 and 42.

**Scripted scene** (seed 1700): Casa Aguirre lends 300 to Compañía de Algodón, which gives the Governor 200. Next turn the Governor grants it a trade licence. When the loan is overdue, Casa Aguirre demands three times; each time the Governor lets it lie.

**Differences from §4**
- No `HEAR` verb: attention is the docket order.
- `DISMISS` added.
- Gifts are pesos only.
- Pledges, `PLEDGE`, `COMPADRE`, tariff franchises and buildings in a settlement are not built.
- Credit is still sparse in rule runs (one loan in 80 turns on seeds 1700 and 7). Agent houses are expected to make loans happen; measure that in the next live run.

## 10. Built: P3 the Cabildo (2026-12-02, night)

**Files.** New `c1600/systems/cabildo.py` and `tests/core/test_cabildo.py` (8 tests). Changed: `c1600/sim/engine.py` (the Cabildo sits each turn; `turn_log["cabildo"]`), `c1600/systems/market.py` (the tasa caps asking prices before clearing, after the guild floor), `c1600/orders/agent_actions.py`, `c1600/systems/relations.py`, `c1600/sim/chronicle.py`, briefing. Full suite: 104 passed.

**Verbs.** Any house: `STAND`, `VOTE <candidate>`. Seated houses: `TASA <good> <cap>`, `BREAK <good>`, `NOMINATE <house>` (for a trade licence), `AYE <n>`, `NAY <n>`. Governor: `VETO <n>`.

**Rules**
- Eight seats (two alcaldes, six regidores), elected every 4 turns from turn 5. One vote per house; the two with most votes are alcaldes; ties go to the richer.
- A motion is carried by a majority of the seated, waits one turn for the Governor, then takes effect: a tasa lasts 8 turns, a broken guild is dissolved, a nominated house receives a trade licence. A motion fails on half the seats against or after 2 turns.
- A seat is lost on bankruptcy, a seizure for debt, a fine from the Governor, or expulsion from a guild.
- Rule houses: the 10 richest stand; a candidate votes for itself; others vote for the candidate the record favours (kin, gifts received, deals, votes given; breaches, defaults and demands count against), else the richest. Councillors vote against a tasa on what they make and for one on what they use; otherwise by their record with the mover. A rule councillor moves a tasa on an input selling at 1.3 times base, once a year per good. A rule Governor vetoes what would hurt a house that has given him 25 or more.
- Seats, candidates and how each councillor voted on motions are public; a house sees only its own ballot (the candidate it voted for learns it through the pair ledger).

**Seen in rule runs** (seeds 1700 and 42, 40 turns): elections every year, seats lost and won, tasas moved by rule councillors and voted down; money conserved (unexplained at most 0.10).

**Known weakness.** With little record between houses, voters fall back on the richest candidate, so the richest house is always alcalde. Agent houses (gifts, deals, kin) are what should change that; measure it in a live run. *(Measured 2026-12-08 and changed: §12.)*

## 11. Built: P4 contraband and denunciation, P5 the integrity count (2026-12-02, night)

**Verbs.** Houses: `SMUGGLE <good> <qty>`, `DENOUNCE <house>`. Governor: `INQUIRE <denounced house>` (and `DISMISS` for a denunciation).

**Contraband**
- **Smuggling.** A house lands a good that comes by sea and that it makes, uses or sells, at the foreign price (FOB) with no customs; legally it would pay FOB × 2.2 × (1 + tariff). Limits: at most 40 pieces and half the house's cash, once a turn. The money leaves the city as a named flow (`EXTERIOR:contrabando`).
- **Officers.** They catch a landing with probability 0.15 / (1 + favour/50), so the Governor's favourites are caught less. If caught, the goods are taken for the Crown and the house is fined what they cost. Rolls use their own die from the seed, never the simulation's random stream.
- **Secrecy.** Only the smuggler sees its landings (in its briefing). The chronicle tells only catches, convictions and denunciations.

**Denunciation**
- A denunciation goes on the Governor's docket like a debt case (2 a turn, most generous first).
- `INQUIRE` checks the real record for the last 8 turns. If it finds landings, what remains of those goods is taken and the house is fined their cost. If it finds nothing, the accuser pays 60.
- A rule Governor dismisses a denunciation when the accused has given him 10 or more than the accuser, and inquires otherwise.
- A convicted or caught councillor loses the seat.

**P5 integrity count.** The residencia has a seventh count: the Governor fails it if gifts received in the term exceed 300 or he did more than 2 favours for givers. A favour is a petition granted, a licence granted, a debt or denunciation against a giver dismissed, or a veto shielding a giver. Two failed counts still remove him. Rule-only runs have no gifts, so their residencias are unchanged (seeds 1700, 7 and 42, 60 turns). A test shows a rule Governor who takes three gifts of 150 and grants the petitions failing the count.

**Briefing budget.** It was kept under 5,800 tokens by shortening the new menu lines and the Cabildo tab (the other thread's building table had used most of the room).

## 12. The Cabildo after the live runs (2026-12-08, branch `cabildo-work`)

**What the live runs showed.** Two runs from the server with a cast of seven houses and the Governor (`logs/runs/20261207_160801_s1700_1586` and `20261208_095054_s1700_1586`: seed 1700, start 1586, 40 turns). Counted from `decisions.jsonl` and `turns.jsonl` of the second:

| Fault | Figure | Cause |
|---|---|---|
| The cast took no part | 0 Cabildo orders from the seven cast houses in 40 turns; 60 STAND and 351 VOTE, all by rule | Rule houses declared and voted inside the election's own step, so a briefing never showed a candidate (`standing: nobody`) and `VOTE` was never on a cast house's menu. The wake "the election is next turn and you have not voted" needed candidates and so never fired. `STAND` was offered with the note "for the Cabildo" and nothing on what a seat does |
| One house swept every election | 28-31 of about 39 votes to one house in all nine elections; every other candidate had its own vote | A voter with no record of any candidate chose the richest |
| Seats stood empty | 8 seats filled at turn 5, 6 from turn 21 | Only rule houses among the ten richest stood; cast houses took places in that ten and gave no order |
| Motions vanished | 7 motions moved, 2 counted (both failed); 5 were moved on the eve of an election and dropped with no event and no line in the chronicle | A new council ended every open motion silently. Councillors with no stake voted by their record with the mover, which is empty, so a motion with one interested party failed 1 to 7 |

**What changed**

- **Candidates declare ahead.** The `CABILDO_RULE_STAND_TOP` (12) richest *rule-driven* houses stand `CABILDO_CANVASS_TURNS` (2) turns before the election; they still vote on election day. The names are in the turn log, the Cabildo tab and the chronicle ("Se presentan a la elección del Cabildo: ..."), and `VOTE` is on every house's menu for those turns. Twelve stand for eight seats, and a cast house's wealth no longer takes a place in the count.
- **A cast house is asked once**, on the turn the names come out ("candidates have declared for the Cabildo: the election is turn N and you have not voted"), and is told when it wins or loses a seat at an election. The wake on the eve is gone: a house that does not care to vote is not asked twice a year. Since 2026-12-13 (ruling A27) the election alone seldom buys a decision: when the names come out, the brain casts again the last vote of a house that has voted before, if that candidate stands (no call); since 2026-12-21 a house that stands itself votes for itself instead (no call), unless it has voted since the last election (the agent loop's audit, fix 1); a house whose man does not stand, or that has never voted, is asked once then; a house woken for another reason is told then. A gift to the Governor is told at his next decision and asks for none (`cerebro_cartagena._news_that_wakes`).
- **The tab and the menu say what a seat is.** The Cabildo tab opens with the council's size, term and powers, and shows the last election's three highest tallies and the house's own. `STAND` names the election turn and, for a house without a seat, the goods it buys with their plaza and usual price. A councillor's `TASA` example is on a good it buys, at `CABILDO_RULE_TASA_AT` times the usual price, with the plaza price and the bounds; before, the example capped the house's own product at its usual price.
- **A rule voter votes its record, then its trade, and otherwise not at all.** `agent_actions._interest`: per good, +1 for a candidate that makes what the voter makes or buys what it buys (it would vote as the voter would on a cap), -1 for one that buys what the voter makes or makes what it buys (`CABILDO_RULE_INTEREST`). This is added to the record's leaning (kin, deals, gifts, votes given; breaches, defaults and demands against; fama). Wealth decides only between two candidates a voter leans to alike. A voter that leans to nobody does not vote: the module's rule, and ruling P2, is that wealth wins votes only through the record. Period ground: the regidores of 1586 set the posturas and "were accused of setting prices to suit themselves" (`LORE_1586.md`, the offices table).
- **A motion outlives an election when its mover keeps a seat**; the new council votes on it. When the mover is out it falls, as an event (`lapsed`) and a line in the chronicle.
- **The abasto.** A rule councillor with no stake in a good agrees to a cap on it when the good is on the poor's table (every good with a share in the poor's needs as the needs give them in that world, `agent_actions._poor_table`, since E80 S3; the old demand table's poor row, `STRATA_BASE_DEMAND["poor"]`, before), the plaza sells it above `CABILDO_RULE_TASA_TRIGGER` (1.3) times its usual price, and the cap is no lower than the usual price. Makers, and an encomendero who sells the good as tribute, still vote against and users for. Period ground: from 1586 two regidores set the prices of provisions (`LORE_1586.md`, "Prices set by the Cabildo"; the water and meat tariffs). Since 2026-12-13 (ruling A27) the council also moves such a cap itself, on the poor's loaf alone (`CABILDO_ABASTO_GOODS`): bread until E80 S3, casabe since (Daniel, 2026-12-21: "Casabe"). When the plaza sells it above `CABILDO_ABASTO_TRIGGER` (2.0) times its usual price, the most honoured rule councillor who neither makes it nor sells it as tribute moves a tasa at `CABILDO_ABASTO_AT` (1.3) times the usual price, and moves it again before it lapses while the plaza has quoted 0.95 of the cap or more in the last term. The council keeps its own cap and no other: a tasa in force above it counts as none, and one under it is left to its mover. On a good the council brakes itself, a cap under the council's own (less than 0.95 of it) is refused at the gate unless the plaza sells the good past the trigger (Daniel, 2026-12-14): one councillor refiling a cap at the usual price had held bread there for a run. No cap on grain or flour is moved under what Sevilla's fleet lands it at (E80 S3; Daniel, 2026-12-22): the shippers would sell at a loss. A cap in force, on any good, is lowered or left to lapse, never raised: the gate refuses a motion for a higher one, and a higher cap carried beside a lower one has no effect. As the council's business a councillor with no stake agrees to a cap on a staple sold dear: under the plaza's price when none is in force, no higher than the one in force when there is one; otherwise he votes by the mover's name and record. A cap carried again at the same price does not wake a model Governor, and takes effect the next turn: he can veto it only if he is deciding that turn for another reason. Evidence and limits: `ECONOMY_JOURNAL.md`, 2026-12-13.

**Seen in rule runs after the change** (seed 1700, 40 turns)

| Run | Seats filled | Highest tally | Votes cast | Motions |
|---|---|---|---|---|
| 1600 start, every house on its rules | 8 at all nine elections | 2-3 | about 16 an election (46 before) | none moved |
| 1586 start, the seven cast houses silent | 8 at all nine elections | 2-3 | about 17 an election | the fish tasa moved at turn 9, carried 8 to 0, in force turns 11-19 |

The alcaldes change between elections (six different houses over the 1600 run; before, the richest house was alcalde every time). Money unexplained: 0.00 in both.

**What this leaves**

- **Turnout is low** (true of this section's rules only; since §14 a house with no tie votes for an honoured name and 45-46 of 46 houses vote): the twelve candidates vote for themselves and four or five other houses lean to one of them. Two or three votes make an alcalde, and among candidates with one vote the richer sits. A cast house that stands, votes for itself and wins one other vote is level with the leaders; a gift of 20 pesos to a house with no other leaning wins its vote (`_score`: regard / 20). Whether that is too cheap is for a live run to show.
- **No live run yet.** Everything above is from rule runs and tests. The first run with a model will show whether the cast stands and votes now that it is asked.
- **The golden run.** None of its headline figures moved (the 1600 start moves no motion in 40 turns). The sizes of three turn-log keys did: `cabildo` and `relations` are smaller (the pair ledger held a record for every vote given to the richest house: about 780,000 characters over 40 turns on seed 1700, now about 253,000), `chronicle` is longer (the candidates' line). Recorded in `tests/golden/rule_city.json` with the reason.
- **A carried tasa does move prices** where one is moved: in the 1586 run above the fish cap held for eight turns. That run is not in the golden file; its effect on the fishing houses was not measured.
- Not built, as before: the local share of the alcabala as a motion, confirming a guild, a ban on re-forming a broken guild, the two-monthly price deputies as an office.
- Rule houses still do not canvass: they neither give gifts nor write for votes.

## 13. Why a house would stand: wants and the ledgers (2026-12-08, same branch)

**The review.** §12 made it possible for a model-played house to stand and vote. It gave it no reason to. What the council had done in two live runs was nothing: 15 motions moved, none carried, no tasa in force on any turn. And the brain's GOAL rule read "make your own house as rich as you can": a seat that caps a price now and then is not worth an order to a house judged by its worth alone. The game's own design already answers this (`GAME_CONCEPT.md` §5: a house is remembered by four ledgers, Mando among them; §17, answer 3: a model-played house weighs a want of its own), but both lived only in the human seat's tools.

**What changed** (the detail is in `GAME_CONCEPT.md` §19)

| | Before | Now |
|---|---|---|
| What a model-played house is judged by | Its worth | Four ledgers, named in the GOAL rule with what earns each; a "Remembered:" line shows its Mando and Honra with rank and leader |
| What its head wants | Nothing (the seat's tools added a want for the houses the seat started) | Every head has two traits and a want; ten of 46 want an office on seed 1700. A new head is a new man with his own want |
| What the Cabildo pays | Mando for a turn in a seat and a motion carried, counted only at a person's desk | The same, counted for every house, plus Mando for an election won and Honra for a vote given (in an election, on a motion) |
| Who stands, by rule | The richest | The heads who want an office, then the richest, twelve in all |
| Whom a rule voter refuses | Nobody | The rival whose fall its head wants (`CABILDO_RULE_FOE`) |

**Seen in a rule run** (seed 1700, 1600 start, 40 turns): eight seats at every election; the alcaldes are seven different houses over nine elections. No figure of the economy moved (money in the houses and the treasury are to the peso those of the run before the change).

**Open, for Daniel**
1. **The points are proposals** (`laurels.POINTS`): is a vote worth Honra at all, and is 1 right against a marriage's 20?
2. **Honra for voting is the only pay for the many** who will never hold a seat. Other pay was considered and not built because each moves the economy or a ruling: a councillor's petition heard first on the Governor's docket (ruling 4 orders the docket by his liking), a stipend for office, the alcaldes hearing debt cases in place of the Governor.
3. **What the council can decide is still small.** The motions that would make it matter to every house are designed and not built: the local share of the alcabala and the tax for the walls (`GAME_CONCEPT.md` §6: "the tax for them is a Cabildo vote"), the city's own petition to the Governor, confirming a guild. Each moves money, and the MVP plan freezes rules that move the golden figures.
4. **Rule houses still do not canvass** (a gift or a letter for a vote). It would make elections move between years; a gift is a transfer between houses, so it moves the golden figures a little.

## 14. A good name wins votes, and the city petitions the Governor (2026-12-08, same branch)

Daniel's answers to §13's open points: Honra should help the house that proposes and the house that stands (point 1); build one of the motions that move money (point 3). Point 4 is explained at the end and not built. The Governor's want, and a want that moves a rule house's prices, loans or marriages, are left for now by his word.

**Honra in the vote** (`agent_actions._honra`: a house's Honra divided by `CABILDO_RULE_HONRA_PER` = 10, held within ±`CABILDO_RULE_HONRA_MAX` = 3; all in `cabildo.DEFAULTS`)

| | Before | Now |
|---|---|---|
| A rule voter with a tie or an interest | Votes its record and its trade | The same; a candidate's dishonour counts against him, his honour is only the tiebreak |
| A rule voter with neither | Does not vote | Votes for an honoured name: a draw among the candidates with Honra above zero, weighted by their Honra; nobody honoured, no vote |
| A rule councillor with no stake in a motion | AYE if its record with the mover is good | AYE if its record with the mover plus the mover's Honra is above zero: a good name carries a motion among neutrals, a bad one sinks it |
| What a model-played house is shown | Candidates and movers by name | "Name (Honra N)" beside each that has any, and a line saying that Honra wins votes and ayes |

Honra is not a flat bonus on the tally. That was tried first and one house took 30 of 45 votes at every election.

**The city's petition: `RESOLVE`** (verb 45; `GAME_CONCEPT.md` §6 names it among what the Cabildo decides)

- A councillor moves `RESOLVE TAX <rate>%`, `RESOLVE TARIFF <good> <rate>%` or `RESOLVE SPEND <line> <amount>`: the same asks a house may PETITION. One city petition or motion at a time.
- Carried and not vetoed, it is filed in the petition book in the name of "El Cabildo" and heard **first** on the Governor's docket, ahead of any house (`politics.docket`). This is the one exception to ruling 4's order by his liking.
- A model-played Governor answers it as any petition. A rule Governor grants what costs him nothing, and grants what costs him (a lower alcabala, more spending) only with `CABILDO_RULE_CHEST_TURNS` = 2 turns of his spending in the chest; else it lies and lapses as petitions do.
- A grant of the alcabala or of a line of spending by a rule Governor holds `CABILDO_ASK_TURNS` = 8 turns, then he goes back to his rule (chronicle: "Cumplido el plazo de lo concedido a la ciudad, el Gobernador vuelve a su regla"). The end of the term undoes only the grant's own order: if a later order has replaced it, that order stands. It answers no petition: what a house or the city asked meanwhile stays open. A granted tariff has no term, because there is no rule to return it to.
- By rule, the most honoured councillor who does not court the Governor moves a cut of one point when the alcabala is at or above `CABILDO_RULE_TAX_TRIGGER` = 8%. A councillor whose head wants the Governor's favour votes NAY to a cut; a maker votes for a higher tariff on its good and a user for a lower one.
- Money: nothing new is paid. The petition changes a rate the Governor already sets, through the directive he already has.

**Seen in rule runs** (1600 start, 60 turns, no cast; unexplained flow 0.000 on both)

| | Seed 1700 | Seed 42 |
|---|---|---|
| Seats filled at every election | 8 | 8 |
| Ballots cast, of 46 houses | 45-46 | not counted |
| Largest tally, first election / later ones | 30 / 7 to 13 | not counted |
| Tasas carried and in force | 3 (cured meat twice, fresh fish) | 3 (fresh fish) |
| City petitions moved, carried | 3, 3 | 3, 3 |
| Governor's answer | 1 met in part and booked as "denied" (asked 7% at 9.5%; his rule raised it to 12%, then he cut to 11% for a term), 1 granted for a term, 1 still open at turn 60 | 1 lapsed, 1 granted, 1 not yet filed at turn 60 |
| Alcabala at turn 60 | 10.5% | 11% |

- **The first election is a sweep.** At turn 5 only one house has any Honra, so every voter without a tie votes for it (30 votes). From the second election on the largest tally is 7 to 13.
- **Every motion that carried did so 8-0.** A cut of the alcabala suits every house, and a mover with any Honra gets the neutrals' ayes. No motion has yet divided a rule council; the courtiers who would vote NAY held no seat in these runs.
- **The petition does not hold the alcabala down.** The rule Governor raises it from 4% to about 11% over 60 turns with or without the Cabildo; a grant takes one point off for eight turns.
- **The relations record is four times larger** (golden run, seed 1700, 40 turns: 10,784 to 49,548 entries), because each ballot is written to the pair ledger and nearly every house now casts one (before, a house with no tie did not vote). A ballot adds one point to the voter's leaning toward that house at the next election.
- The golden file was updated: money in the houses 79,554 to 79,610, household gold 2,952 to 2,950, contentment 0.733 to 0.735.
- Not yet run with a model. Whether a model-played house moves a RESOLVE, and what a model-played Governor answers, is not known.

**What "rule houses do not canvass" means** (§13 point 4). A house the computer plays never campaigns: it sends no gift and writes no letter to win a vote. So between two elections nothing a rule candidate does changes who votes for it; only its record (deals, kin, breaches) and now its Honra do. A model-played house can already give a gift before an election, and the gift counts with the voter. Giving rule candidates the same habit would move small sums between houses each election.

**Open, for Daniel**
1. ~~Honra weighs only in the Cabildo.~~ Answered the same day ("yes"): a rule house now weighs the offerer's name in every offer it answers. Each point of the name (Honra / 10, at most 3 either way) eases or tightens the term it accepts by `config.MSG_RULE_HONRA_STEP` = 5%: the price of a sale or a purchase, a guild's floor, a loan's rate, a dowry. So Honra 30 buys 15% of grace and Honra -30 costs 15%. The golden run did not move: no offer between rule houses in it turned on the name. A plain letter (`SAY`) is not answered by rule houses at all, so there is nothing for Honra to weigh there.
2. Is eight turns the right term for a grant, and should a rule Governor ever refuse the city outright (today he grants or lets it lie)?
3. **Heard first.** The city's petition goes ahead of every house on the docket. That is an exception to ruling 4 (the docket runs by the Governor's liking) that nobody ruled on (QA, 2026-12-08). Ruled the same day: keep it (`DECISIONS.md` A26).
4. The other motions of §13 point 3 (the local share of the alcabala, the tax for the walls, confirming a guild) are still not built.

**After QA** (`docs/archive/reviews/2026-12/2026-12-08_c16-qa_cabildo-work.md`, RED on first review). Fixed: a slow test that the election's wake broke; the end of a term wiping a later order and closing open petitions as denied; a tariff grant given a term that never ended; tests added for the term holding, the city heard first and the rule councillor's motion. The Cabildo page was shortened. On the re-check (AMBER, `2026-12-08_c16-qa_cabildo-work-recheck.md`): the worst-case test now seats the cast and shows the want, the last election, Honra and the Remembered line; the GOAL rule and the head's line were shortened, and it measures 8,911 of 9,000 tokens; the debt-wake test and the mover test were tightened. Left open: 1% of the briefing budget is left; the schema is at 1,435 of 1,450 (QA measured 1,442 with the cast seated); the petition book calls an answer "denied" when the Governor moved toward the ask but ended further from it than where the rate stood at filing, while the Cabildo gives that same answer a term; `laurels.POINTS` is a table in its module, not in config; the Governor's menu lists "El Cabildo" among houses and the gate refuses it for GRANT, REVOKE, FINE and SEIZE.

## 15. A candidacy lasts until withdrawn (ruling A31 (7), 2026-12-21)

**Why.** The audit of the whole agent loop (`docs/agents/AGENT_LOOP_AUDIT.md`, fix 8) counted, over 60 recorded house-runs, Haiku standing in 6 of 192 elections it could have stood in. `STAND` held for one election only, so a house that wanted a seat had to remember to stand again every four turns, and a model forgets. Daniel ruled (2026-12-21, "yes candidacy lasts until withdrawn"; ruling A31 (7), with the agent loop's design) that a candidacy lasts until the house withdraws it or loses its standing.

**What it does**
- `STAND` by a model-played house (the cast, the player's house) puts it on the list for the next election and keeps it there: at each canvass, before the rule houses declare, every lasting candidacy stands again (`CabildoBook.redeclare`). The book keeps them in `lasting`; the turn log's Cabildo entry shows `lasting` when it is not empty.
- Only a live house not played by the rules keeps one: a house that leaves the cast, or dies, decides again at each canvass as the rule houses do.
- **Lost with its standing.** The events that cost a councillor his seat end a lasting candidacy too: bankruptcy, goods seized for a debt, a fine from the Governor, contraband (convicted or caught), expulsion from a guild (`CabildoBook.lose_standing`, a `lasting_ended` event). The house stays a candidate for the election under way, as a rule house would, and is not declared again after. It is told at its next decision, without a call of its own ("your candidacy for the Cabildo has ended with your standing; STAND to stand again").
- `WITHDRAW` (verb 52, no argument) ends it: the house leaves the list of the coming election, and the ballots already cast for it are void. The `withdrew` event names those voters; each is woken and asked once, as a house whose candidate does not stand is (A27). The chronicle says "<house> retira su candidatura al Cabildo." `WITHDRAW` is on the menu only for a house that stands or whose candidacy lasts; `STAND` only for one that does neither.
- `STAND` by a house that already stands, or whose candidacy lasts, is refused with the reason ("ya se presenta a la elección: su candidatura sigue hasta que la retire").
- A rule-driven house decides again at each canvass, as before (`CABILDO_RULE_STAND_TOP`): its `STAND` does not last.
- The Cabildo tab says it: "You stand (until you WITHDRAW).", "Your candidacy lasts: you stand again when the names come out (WITHDRAW ends it).", "You may STAND (it lasts until you WITHDRAW)." The seat desk takes `withdraw`; `tools/politics_count.py` counts `WITHDRAW` (and a redeclared candidacy is no order, so `STAND` there counts decisions, not candidacies).

**What moved.** Rule-only worlds play turn for turn as before (the fingerprint of nine worlds, 310 turns: every turn log the same). The golden run moved in its scripted world only: the cast house A, which orders `STAND` at turn 5, now stands at every canvass, so the Cabildo log is longer and the relations record shorter; no money figure moved. The briefing bound now holds, turn about, the cast's candidacies lasting and their heads wanting an office: its worst case is 9,395 tokens (main 9,367 the same day); in the other four worlds of `tools/agent_briefings.py` nothing was lost, each briefing about 15 tokens longer.

**Reviews.** `docs/archive/reviews/2026-12/2026-12-21_c16-qa_candidacy-lasts.md` (AMBER): five behaviours had no test that failed when broken, a voter whose candidate withdrew lost its vote untold, the chronicle line was claimed and missing, a house that left the cast stood forever, and the bound did not hold a lasting house. All answered in the same pull request.
