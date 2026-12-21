# c16-definitions: were the seven rulings of 2026-12-04 (PR 13 and PR 14) carried out as recorded? - 2026-12-04
**Status:** AMBER - all seven are in the code as the register says and the tests pass, but one number the rulings made false is still stated (8.2% a year), the agents' debt line does not say what the rate applies to, three builder's readings are written as if they were Daniel's, and one ruling (E21) has an open edge at housing.
**Looked at:** commit `e659af2` on `rulings-1204b` (stacked on `6943ba4`, `rulings-1204`); working tree clean (nothing of others seen).

## Bottom line
E19, E17, A14, E10 (rewrite), E18, E20 and E21 are each built or, where the ruling says "leave", left, and the Governor's briefing states the SPEND limit as the code applies it. What Daniel needs to know: (1) "8.2% a year" for the loan rate is now wrong in `config.py` and `UNITS_AND_TIME.md` (simple interest gives 8.0%); (2) the register presents three readings as rulings (interest on principal still owed, payments go to interest first, contentment shared among classes pro rata by basket); (3) under E21 housing money still buys more dwellings above the base. Nothing built contradicts a ruling.

## What I ran
- `tools/build_ontology.py --check` (the interpreter the caller named): up to date.
- `pytest tests/test_contentment_and_interest.py tests/test_governor_chest.py tests/test_guardrails.py tests/test_rent.py -q -p no:cacheprovider`: 24 passed. No simulation run (read only; the figures in the register, e.g. "open debt 11,020 to 6,758", were not re-measured).
- `git diff 16a3c3c~1..HEAD` read for code and documents; searches of the tree (not `docs/archive/reviews/`) for interest, compound, balance, rent, alquiler, idle, ocios, Desocupado, happiness, contentment, ánimo, Satisf, SPEND, full effect, `GOV_ORDER_SPEND_MAX_MULT`, `cap_mult`.

## Each ruling against the code
| Ruling | In the code | Verdict |
|---|---|---|
| E19 sales tax "leave" | Nothing changed; `UNITS_AND_TIME.md:55` row 7 and `DECISIONS.md` E19 say balance choice | Carried out (nothing to build) |
| E17 rent "keep it as is" | `town.py:208-222` `charge_rent`: pooled purses of poor and middle pay, high receives; `town.py:338-341`; `test_rent.py` | Carried out. Spanish name: none (the log key is `rent_paid`; no label for the viewer) |
| A14 "raise agents" | `agent_actions.py:659-669` `spend_order_top`: max(3x full effect, `governor.cap_mult`), escolta and garrison keep their own; `governor.py:655-659` housing clamp; `test_governor_chest.py:92-108` | Carried out |
| E10 "rewrite" | `play_server.py:2484-2489` "Vendedor Ambulante"; hacendados' letter `play_server.py:3826` ("Nuestras cosechas se quedan sin comprador"); `test_guardrails.py:69` checks "Desocupado" and "ociosos" absent | Carried out; no "Desocupado" or "peones y esclavos ... ociosos" left outside `docs/archive/reviews/` |
| E18 "stop compounding unpaid" | `politics.py:106-127` `principal_left`, `accrue`, `pay`; `engine.py:1327-1328`; `config.py:1246`; `test_contentment_and_interest.py:67,77` | Carried out, with stale statements below |
| E20 "what they got vs basket" | `town.py:702-770` `update_happiness`: bought = asked - unmet, shared by baskets, capped at 1 | Carried out; one reading unmarked (finding 3) |
| E21 "keep effect at base" | `governor.py:742-748` clamp of each effectiveness to [0,1] | Carried out for the five effectiveness ratios; edge at housing (finding 4) |

## Findings

### 1. AMBER (read). "8.2% a year" is a compound figure and the ruling removed compounding
- `config.py:1246`: "2% a turn is 8.2% a year at 4 turns ... Simple interest, on the principal still owed (E18)" - the same line says both. `docs/core/UNITS_AND_TIME.md:19` (anchor table): "A season: 8.2% a year". 1.02^4 - 1 = 8.24%; simple interest for four turns on the principal is 8.0%.
- Also `docs/archive/reviews/..._debt-against-weekly-income.md` (not touched, a dated note). Reproduce: `1.02**4` against `4*0.02`.
- Direction: Laura - say "about 8% a year" in both places (or keep 8.2% as "if it were compounded"). Daniel's rate did not change; only the annual figure.

### 2. AMBER (read). The agent is told a rate with no word on what it applies to
- `politics.py:266,270`: "You owe X 130 (#3; 2% a turn ...)" and "Y owes you 130 (...)". The amount shown is the balance (principal plus interest unpaid); the 2% now applies to the principal still owed only. A reader (or a model) will compute 2% of 130. `cerebro/cerebro_cartagena.py:539` says only "DEBT: n loan(s) outstanding".
- Also the lender's page: `politics.py:334,358` ("al 2%") has the same gap.
- Question for Daniel: should the line show the principal still owed ("owes 130, of which 100 principal; 2% of the principal a turn")? Builder cannot choose what an agent is told about its debt unseen.
- Related, small: `docs/core/POLITICS_DESIGN.md:35` "repaid at 8% of the balance a turn" is still true (the repayment was not touched) but sits next to "at 2% a turn" with no mention of the simple-interest rule.

### 3. AMBER (read). Three builder's readings are in the register as if they were part of the ruling
- E18 (`DECISIONS.md:33`): Daniel said "stop compounding unpaid". "Charged on the principal still owed" (so interest falls as principal is repaid, rather than staying on the original principal) and "a payment goes to interest owed first, then principal" (`politics.py:121-124`) are the builder's readings; neither is marked. The first changes the cost to a borrower who repays.
- E20 (`DECISIONS.md:35`, `town.py:722-737`): what was bought is shared among classes "by their baskets" pro rata. The market does not track who bought, so some split is needed, but it is a choice: with it a rich class's wine fills at the same share as a poor class's bread of the same good, whatever each could pay. Not marked. Marked correctly: the thresholds not moved (growth 0.65, emigration 0.35).
- A14 headline (`DECISIONS.md:53`, "may order what the rule Governor may spend"): not exactly so for the escolta (agent up to 3x, rule at 1x, `agent_actions.py:666-669`, test `test_governor_chest.py:108`) and the garrison; the body of the row lists both. Daniel named the escolta exception, so this is wording only. Housing in investment or stimulus mode: the rule's cap is multiplied by 1.25 (`governor.py:611-612`); the agent's top is not (`agent_actions.py:665-669`), so the agent may order slightly less than the rule can pay on housing in those modes.
- Direction: Laura - mark the three as "builder's reading"; Daniel - one line each if he wants a different one.

### 4. AMBER (read). E21 "effect stays at base" and housing
- `governor.py:742-748` clamps `housing_effectiveness` too, but nothing reads it (`grep housing_effectiveness *.py`: set only). Housing's effect is dwellings built from `housing_build_fund`; more pay fills the fund faster (up to `GOV_HOUSING_FUND_MAX`), so for housing more pay does buy more effect. `DECISIONS.md:36` says "Nothing to build: the clamp ... already does it" and `DECISIONS.md:31` (E16) says "A work's effect still stops at its base: more pay buys more paid hands, not more effect".
- Question for Daniel: should housing's extra money also stop at the base (the rest to the other works), or is dwellings built the one effect that rises with pay?

### 5. AMBER (read). Words for one thing: five of them, and the briefing's bands contradict the growth rule
- The same score is `happiness` (code, turn-log key), "contentment" (documents, `tools/agent_trial.py:109`, `residencia.py` count name), "Satisfaccion"/"Satisf" (both pages: `play_server.py:552,2487,2746,3166`; `export_html.py:1658,2371`), "ánimo" (`spectate.py:263`), "Mood of the city" (the agents' briefing, `cerebro_cartagena.py:820`). `export_html.py:1661` adds "felicidad".
- The bands the briefing gives (`cerebro_cartagena.py:303-310`): "content" from 0.75, "uneasy but calm" 0.55-0.75, "discontented -- growth has stalled" 0.40-0.55. The growth rule stalls below 0.65 (`config.py:1320`), and under E20 the mean fell to about 0.635 (register: 0.661 to 0.635; 79 of 160 turns under 0.65). So the agent is told "uneasy but calm" while the town is not growing, and "growth has stalled" only well below where it does. Not changed by this range, but E20 made it bite.
- Direction: Daniel - one word for the score in the briefing and pages; Laura - state it in `ontology` source / `glossary.py`.

### 6. AMBER (read). Old rule still stated, in a spec paragraph
- `docs/agents/AGENT_SYSTEM_DESIGN.md:672`: "Limits: twice the line's level of full effect". Line 683, eleven lines later, corrects it twice (three times, then "or the rule's own cap"). Line 728 ("well above their level of full effect (20)") is dated narrative and fine. Direction: Laura - add the pointer at 672.

### 7. Period sense (read; confidence medium-low)
- `play_server.py:2484-2489`: "Vendedor Ambulante" with "sitio en la plaza para su tablero" and "Pagarle el puesto". An itinerant ("ambulante", a modern word) asks for a fixed stall: the two ideas pull against each other. Period words would be "vendedor" / "regatón(a)" / "pregonero" for a street seller, "tabla" or "puesto" for the stand. Daniel decides; the pages elsewhere say "por cuenta propia" for own-account people, the encounter uses a paraphrase ("vive de lo que él mismo hace y vende"): same sense, other words.

## Stale statements searched for and not found (so GREEN)
Compound / "interest on the balance" in code, `cerebro/`, `play_server.py`, `export_html.py`, `docs/*.md` (the one hit, `DECISIONS.md:33`, is the ruling). "Desocupado", "ociosos", "peones y esclavos" outside reviews and the test. "Unmet" / "shortfall" against the basket in docs (`DECISIONS.md:140` is the question with the "Ruled" tag). Rent charged to the poor only or "no rent" in code or docs. The agent Governor's SPEND limit: `agent_actions.py:89` (the verb table), `:1342-1349` (the per-line "at most N" and "paid only what the building fund has room for (X now)" shown in the briefing's help), `cerebro_cartagena.py:899-901` (no number, points at the table); they agree with `spend_order_top` and the housing clamp. `studio/ontology.json:1035` matches the verb table.

## Acknowledged
None met (K1 to K11 concern the server, saves and file length).

## Not checked
No simulation run, so the register's before/after figures (debt 11,020 to 6,758; contentment 0.661 to 0.635; idle turns 36 to 56) are claims. Not read: `docs/archive/reviews/` other notes of the day, besides the debt note's headline.

## Asks (for Daniel)
1. Should the debt line an agent reads say what the rate applies to (the principal still owed), or stay as "2% a turn"?
2. E18: interest on the principal still owed (falls as it is repaid) or on the original principal until repaid; payments to interest first or to principal first?
3. E20: is sharing what was bought among classes by their baskets acceptable, or should a class's fill follow what it could pay?
4. E21: does "effect at base" include housing (dwellings built), so housing money above the base goes elsewhere?
5. One word for the score, and does it follow the growth rule's 0.65 in the briefing's bands?

## Next
Next: Laura - `config.py:1246` and `UNITS_AND_TIME.md:19` ("8.2% a year" to about 8%), `AGENT_SYSTEM_DESIGN.md:672` (pointer to 683), mark the three builder's readings in `DECISIONS.md` E18, E20 and the A14 headline once Daniel rules.
Next: Tomas - `cerebro_cartagena.py:303-310` bands against `GROWTH_HAPPINESS_THRESHOLD` after E20 on a run.

## State I left
No scratch subfolder made of mine except this note's folder `_crew_scratch/reviews/`. The test run appended to `logs/` (git-ignored) in the worktree. No tracked file edited.

## About my brief
The brief says Danilo checks the ontology and rulings; it names no place for a word that appears under five names in code and pages (finding 5). Worth a line in the brief on whether Danilo reports the pages' Spanish labels or leaves them to Vera.
