# Cartagena 1600 — the agent's memory, second version

**Status:** proposal of 2026-12-08, ruled the same day: Daniel said yes to all six rulings of §8 (`DECISIONS.md` A22) and gave the direction recorded in §10. M0 and M1 are built (2026-12-08, §7); M2 to M4 are not. **Owner:** Daniel.

**Why now.** Four live runs on 2026-12-07 and 12-08 (seed 1700, start 1586, a cast of seven houses and the Governor, 40 turns each) showed agents that repeat an order the gates have just refused, cut a price many times running, and rewrite their plan at almost every decision. Each of these could be patched with one more line in the briefing. Daniel, 2026-12-08: "the agent problem on the refused orders needs to be something more holistic, i.e. memory work for an agent, not random one-liners as we find issues." This document is that work: what the memory is today, why it fails, what it should be, and how we will know it worked.

**Read with:** `AGENT_SYSTEM_DESIGN.md` §15 (the first version, built 2026-12-01) and §19 (rivals and forecasts); `c1600/brain/house_memory.py`.

---

## 1. What the memory is today

One `HouseMemory` per cast house, shown to the model at every decision as a page of tabs.

| Tab | Written by | What it holds |
|---|---|---|
| Record, Earlier, Trend | The engine | Career figures, older turns folded ten to a line, the last ten turns as a table |
| What the numbers show | The engine | Up to seven computed findings (did price cuts raise takings, idle hands, unsold stock) |
| Rivals, Forecasts | The engine | Each rival's price path; the house's own forecasts, scored |
| Your last orders | The engine | The last five orders, done or refused, and what the next turn's books showed |
| Lessons | The agent, in reflection every ten turns | Up to six rules "WHEN ... DO ... BECAUSE ..."; the engine marks each tested or untested |
| Plan | The agent, at any decision | One paragraph with an UNTIL condition |
| Creed | The agent, in reflection | Two lines of temper |

A briefing was about 6,200 tokens in the fourth run (904,800 tokens in over 146 calls). How much of that is the memory page has not been measured; step M0 measures it.

## 2. What the fourth run shows

The facts were on the page. The agents did not act on them. Figures are from `logs/runs/20261208_095054_s1700_1586` (decisions, journal and saved memory).

| House | What it did | What its own page said at the time |
|---|---|---|
| Casa Aguirre | Sent HIRE for its workshop on six decisions running (turns 30 to 40); each was refused for want of cloth | "Your last orders" showed the refusal each time. Its first lesson, inherited, said: when everything sells three turns running, hire |
| Obraje de Getsemaní | Its only workshop lay in ruins from turn 2 to turn 33. In those turns it gave about 18 orders that had nothing to act on, seven of them the price of clothing | The trend table showed zero made and zero sold. Nothing on the page said "you are waiting for lime" |
| Cañaveral de Ríos | Cut the cane price five times running, from 1.50 to 0.54 | "Price cuts so far: N. Takings rose after M of them" |
| Taller Moreau | Cut its cloth price six times, from 10.1 to 5.0; hired four hands on turn 35 and dismissed four on turn 36 | Its one lesson, drawn at turn 30 from two turns of figures: when stock piles up for two turns, cut the price |
| All seven | 46 plans written in 76 decisions. Casa Aguirre: 9 plans in 17 decisions | "Your plan (set turn 36, kept 0 turns)" |

Counted over the seven houses: the longest run of one refused order was 6; five houses cut a price three or more times running.

## 3. Why the first version fails

Five causes, each visible in the code and in the run.

1. **Nothing lasts between decisions except prose.** What the house wants lives in the plan, a paragraph the model rewrites whenever it likes. There is no object that says "this house wants more hands and has wanted them since turn 30". So each decision starts from the books and the model arrives at the same wish again.
2. **A refusal is a line of text, cut short.** The answer is stored as a sentence and shown to 80 characters; "primero insumo, después brazos" arrives as "pri". The memory does not know *what* was lacking, so it cannot say when that has changed, and neither can the model.
3. **The orders tab is too short and tied to the wrong thing.** Five orders are shown and a decision gives up to three, so the tab holds less than two decisions. The outcome ("then: sold 12...") is attached to the last order of the decision whatever it was, so a price cut's result can sit under a HIRE.
4. **Lessons are drawn from little and judged on the wrong measure.** A lesson comes from one reflection over a few turns. The engine then tests it against *worth*, which counts unsold stock at market price (noted as open in §15 of the design document on 2026-12-01). The briefing does show the margin on a piece each turn (its "Margin" line), but the memory kept no history of it: the trend, the orders and the test of a lesson never saw it. A house can cut below its cost and its lesson still looks sound. *(Corrected 2026-12-08: this paragraph first said the margin was never shown.)*
5. **Everything is shown always.** All lessons, all findings, every turn. Nothing brings forward the one fact that bears on the order about to be given.

The preview that checks an answer before it is carried out does catch refusals (30 answers were sent back once in this run), but it is one retry inside one decision. It leaves no trace for the next decision.

## 4. The design in one paragraph

Give each house a short list of **undertakings**: the things it is trying to do, each with a measure, a state the engine keeps, and the orders and outcomes that belong to it. An order is given *for* an undertaking. A refusal becomes a **blocker** on that undertaking, typed so the engine can tell when it lifts. Outcomes are judged on cash and on margin per piece. Reflection works over undertakings that have ended, and the lessons it draws carry a condition the engine can check, so a lesson is shown when its situation holds. The page gets shorter, not longer.

## 5. The parts

### 5.1 Undertakings (empeños)

An undertaking is one thing the house is trying to bring about.

| Field | Who writes it | Example |
|---|---|---|
| What | The agent, one line | "More hands in the workshop" |
| Measure | The agent, from a fixed list the engine can check | hands in workshop ≥ 43 |
| Give up when | The agent, same list | cash < 2,000, or 8 turns without progress |
| State | The engine | open, **blocked**, met, given up, stale |
| Since | The engine | turn 30 |
| Its orders and what followed | The engine | see 5.3 |

Rules:
- At most three open at once (ruling 1). A fourth must replace one, and the agent says which it gives up.
- The measures come from a small vocabulary the engine already computes for the books: stock of a good, hands in a works, cash, own price, takings, margin per piece, a building's condition, a seat held, a debt paid. A measure the engine cannot check is refused when the undertaking is opened.
- The engine closes an undertaking when its measure is met or its give-up condition holds, and marks it stale when no order has been given for it in a set number of turns.
- The **plan** tab goes. It is replaced by the list of undertakings; the creed stays.

This is what makes a wish last. Casa Aguirre's six HIRE orders become one undertaking opened at turn 30.

### 5.2 Blockers

Every gate already knows why it refuses. Today it returns a sentence. It will also return a typed reason: which gate, which thing was lacking, how much was needed and how much there was. For Casa Aguirre: gate *means*, lacking *cloth in store*, needed 26, had 0.

- A refused order sets its undertaking to **blocked**, with the reason.
- The engine checks the blocker each turn. When it lifts, the undertaking returns to open and the house is woken (the wake gate already exists).
- While an undertaking is blocked, the briefing shows it once, as a state: "blocked since turn 30: the workshop's cloth feeds 0 of the 26 pieces its hands can make". The order that would be refused is not offered for it (ruling 2). This follows what the glut check did for hiring on 2026-12-08: the order was withheld, and the cane estate dismissed hands instead of hiring 50.
- The natural next step is an undertaking for the blocker itself ("40 cloth in store"). The agent opens it; the engine does not.

The Obraje's thirty turns in ruins become one undertaking, "the workshop rebuilt in stone", blocked by lime, with nothing else to order until it lifts or the agent gives it up and rebuilds in thatch.

### 5.3 Orders and outcomes

- Every order carries the undertaking it is for. An order for none is allowed (ruling 1) and is kept under "other".
- Orders are kept per undertaking and grouped by kind: "PRICE clothing: 4 cuts since turn 23, 30.0 to 25.5" is one line with its result, not four lines that push each other off the page.
- The result is measured for that order's own concern: a price move by takings and margin over the turns it stood; a hiring by pieces made and sold per hand; a stock order by turns the works stood idle for want of input. It is measured over the turns the order was in force, not only the turn after.
- A reversal (hire then dismiss, cut then raise, within a few turns) is recorded as one entry with its cost.

### 5.4 The right measures

- **Margin per piece** enters the memory: the figure the briefing already reckons each turn (the price asked less what the inputs and hands for one piece cost at today's prices) is kept in the memory's rows. The trend table gains the column; a finding says when the price asked is under cost.
- Lessons are tested against cash and margin, not worth (ruling 3).
- The findings stay computed by the engine and stay few. Those that describe a run of the same move ("five cuts running; takings fell after four") are written once, generally, for any kind of order, in place of the special cases added so far.

### 5.5 Reflection and lessons

- Reflection is called when an undertaking ends (met, given up or stale) and on the present ten-turn cadence, whichever comes first, within the cost ceiling.
- It is shown the ended undertakings with their orders and results, and asked what it would do differently. This is evidence over many turns, where today a lesson is drawn from a glance at the trend.
- A lesson keeps its shape (WHEN, DO, BECAUSE) but its WHEN must be a condition from the same vocabulary as the measures. The engine then knows when the lesson applies.
- **Lessons are shown by relevance.** A lesson is on the page when its WHEN holds this turn, with the engine's tally of how it has gone. The others are not shown.
- An inherited lesson (a succession) starts as untested for the heir, as now.

### 5.6 The page

| Today | Second version |
|---|---|
| Creed | Creed |
| Record, Earlier | Record, Earlier (unchanged) |
| Trend, ten rows | Trend, ten rows, with margin per piece |
| What the numbers show, up to seven | The same, with runs of one move described generally |
| Rivals, Forecasts | Unchanged |
| Your last orders, five | **Your undertakings**, up to three: state, blocker, orders grouped, results |
| Lessons, all six | Lessons that apply this turn |
| Plan | Gone (it is the undertakings) |

The memory part of the briefing must not grow (ruling 6). The orders tab and the plan are replaced, and fewer lessons are shown.

### 5.7 What stays as it is

- Fact tabs are written only by the engine. Nothing the model writes can change them.
- No free diary, and no search over the journal by likeness of text. Relevance comes from conditions the engine checks.
- The Governor's memory (`OfficeMemory`) has the same tabs with the city's books. Whether he gets undertakings in the same step is ruling 4.
- Saving and loading memory between runs (built 2026-12-07) carries undertakings as it carries the rest.

## 6. How we will know it worked

The four behaviours of §2 become measures in `tools/agent_eval.py`, counted from the run's saved memory, so any run can be scored, live or with the local model.

Scored by `c1600/brain/behaviour.py` from a run's saved memory (`python tools/agent_eval.py --score-run <run folder>`). The figure is the worst house's.

| Measure | Third live run (12-07, 16:08) | Fourth live run (12-08) | Target |
|---|---|---|---|
| Longest run of one order refused | 4 | 6 | 2 or less |
| Orders given with no hands at work, other than to rebuild or repair | 18 | 21 | 2 or less |
| Longest run of price cuts none of which was followed by higher takings | 3 | 3 | 3 or less |
| Hire undone by dismiss (or the reverse) in the same works within two turns | 0 | 1 | 0 |
| Plans written per ten decisions | 10 | 10 | 2 or less |
| Memory page, characters (mean over the seven houses at turn 40) | not measured | 4,702 before M1, 4,610 after (six houses shorter, Taller Moreau 173 longer) | the mean no more than before: ruling (6) is about the cast's mean page (Daniel, 2026-12-08). The longest page grew by about 300 characters (QA: up to about 6,950 against 6,650 for the same memories). Nothing cuts a page at run time; a test keeps the longest pages it can build under 7,000 as a tripwire |
| Cast houses' gold after 40 turns | 18,363 | 22,393 | not a target: recorded, since one run of a seed says little |

The figures first written here on 2026-12-08 were counted by hand from the decisions file and differ a little (21 for 18, 4 for 5, 10 for 6): the scorer reads the memory's own orders, counts a cut only when takings did not rise after it, and takes the worst house, not the mean. A cut whose turn or next turn has no row in the memory is left out (the memories have no row for 14 of 40 turns in the third run and 7 in the fourth; counting those cuts as failures gave 7 and 4, which this table first showed).

**After M0 and M1, and the Cabildo work (two runs of 2026-12-08 on `main` at `b47e923`; the worst house's figure).** Evening run, 40 turns: 3, 61, 8, 2 and 7.2 plans per ten decisions. Full run, 100 turns: 10, 46, 5, 5 and 6.1. Plans are kept longer; nothing else is better. Two faults of the measures themselves showed: the second counts votes, candidacies and gifts as orders with no hands at work, and all five are worst-case counts, so a longer run scores worse. The review is `RUN_REVIEW_2026-12-08.md` (section 5).

One run proves little (four runs of one seed with the local model spread over more than 100 points of worth, pull request 38). The comparison is three runs before and three after on the local model, which costs nothing, and then one live run each.

## 7. Order of work

Each step lands by its own pull request with tests, and each is useful without the next.

| Step | What | Moves the briefing? | Cost |
|---|---|---|---|
| M0 | The measures of §6 in `agent_eval.py`, and the "before" runs | No | **Built 2026-12-08**: `c1600/brain/behaviour.py`, `agent_eval.py --score-run`, the measures on every score sheet, the page's bound. The two live runs are scored (§6). The three "before" runs on the local model are not yet run |
| M1 | Typed refusal reasons from the gates; orders grouped by kind with results over the turns they stood; margin per piece in the books | Yes: the orders tab changes shape | **Built 2026-12-08.** "Your orders of late, by kind": one line a kind, a refusal's reason whole with how many times running, what passed judged by what it is for (a price by takings, pieces sold and margin; hands by what they made, sold and left unsold; a stock order by turns without input; the Governor's, and a house's guild, letter and works orders, by the books the turn after). The memory's rows hold the house's main good and the whole house's hands and nothing finer, so a price on another good gets no figures, a run of cuts is judged from its first cut and not together with a rise before it, and the hands line says it is the whole house's. An order to hold is one short line. Four kinds are shown, a reason up to 150 characters. Margin kept in the rows and shown in the trend. Typed reasons so far from the hiring gate only (input, use, unsold stock, a ruin); the other gates still answer in words. Not yet seen in a live run |
| M2 | Undertakings: the answer's new field, the lifecycle, measures checked by the engine, blocked and unblocked, the wake on unblocking; the plan tab retired | Yes | Large: the answer format, the parser, the offline writer and saved memory all change |
| M3 | Reflection over ended undertakings; lessons with checkable conditions, shown by relevance, tested on cash and margin | Yes | Medium |
| M4 | The "after" runs, the score sheet, and what to change | No | Small, plus one or two live runs (about 1 USD each at 40 turns) |

M1 alone should already shorten the repeat of refused orders, because the reason will be on the page whole and grouped. M2 is the step that changes how an agent holds a purpose.

**Against the MVP plan.** The plan freezes new features on 2026-12-24 and asks for two model houses to finish 100 turns by 12-21. M0 and M1 fit before that gate. M2 changes the answer format, so it should either land before the 100-turn cost run or wait until after the release; landing it between the two would make the cost figure stale (ruling 5).

## 8. Rulings asked of Daniel

**Ruled 2026-12-08: yes to all six, as proposed.**

1. **How many undertakings, and must every order belong to one?** Proposed: three open at most; an order may belong to none.
2. **Is an order withheld while its undertaking is blocked?** Proposed: yes, as with hiring into unsold stock. The other choice is to offer it with a warning.
3. **Lessons judged on cash and margin, no longer on worth?** Proposed: yes. This also answers the question left open on 2026-12-01 about worth counting unsold stock, for lessons only; the ranking by worth is not touched.
4. **Does the Governor get undertakings in the same step?** Proposed: yes for the lifecycle and blockers, with measures from the city's books (treasury, contentment, a wall stretch cried). It is also the natural place for him to hold "the wall" as a purpose, whatever the Cabildo's part in it becomes.
5. **M2 before the 100-turn cost run, or after the release?** Proposed: before, if M0 and M1 are in by 2026-12-14; otherwise after.
6. **The memory part of the briefing may not grow.** Proposed: yes, measured in M0 and checked by a test.

## 9. Risks

- **The model fills the form and ignores it.** An undertaking could become one more paragraph. The guard is that the engine owns the state: a blocked order is not offered, a met undertaking is closed. The measures of §6 show whether behaviour changed.
- **Too rigid.** A house that may hold only three purposes could miss a chance. An order for no undertaking stays allowed for that reason.
- **The vocabulary of measures is too small.** Then agents cannot say what they want and open vague undertakings. Start with the list in 5.1 and add from what the journal shows agents trying to write.
- **Cost.** Reflection on each ended undertaking adds calls. It stays under `CEREBRO_BUDGET_USD`, and the wake on unblocking replaces wakes that today end in a repeated refusal.
- **The local model.** A smaller model may not hold the new answer format. The format is checked by the server's schema, as typed orders are; the "before" and "after" runs include it.

## 10. Direction: an agent that plays the game (Daniel, 2026-12-08)

With the rulings Daniel gave the aim the memory serves: "we need to have an agent that understands both that it is a house and how to play the game, strategize", working as agents that reason, act and then evaluate do, "going for frontier agent development".

Read against that aim, sections 4 to 7 build two of the three parts of such a loop and leave one open.

| Part of the loop | Today | With M0 to M4 | Still open |
|---|---|---|---|
| **Act** | Typed orders through the gates, a preview and one retry | Unchanged | |
| **Evaluate** | "Your last orders", five lines; lessons judged on worth | Outcomes by order over the turns it stood, on cash and margin; blockers the engine tracks; reflection over ended undertakings | |
| **Reason** | One call writes plan, orders and speech together from the whole page | Undertakings give the reasoning something to hold between turns | The agent still decides in a single pass. It is never asked to look at a forecast, think, and then order |
| **Knowing the game** | The briefing lists the verbs with one line each. Nothing says how a house wins or what a sound opening is | Lessons carry what one house learnt in one run | What every house should know before turn 1 |

Two pieces of work follow from the open column. They are named here so they are not lost; neither is designed, and both come after M1.

- **M5, a decision in steps.** The house may look before it orders: ask the books a question (what a price change, a hiring or a stock order would bring; what a rival has done; what a rebuilding would wait for), read the answer, and then give its orders. The forecasts table (`agent_actions.options`) and the gates' preview are the first two tools and exist already. Each look costs a call, so the number of looks per decision is capped and counted in the run's cost.
- **M6, how the game is played.** A short standing text, the same for every house: what the goal is, how the chain from field to shop makes money, what the usual ways to lose are (making what does not sell, hands without input, a price under cost, waiting on a material nobody makes). It is written from what the runs show, kept under a fixed length, and placed in the unchanging head of the briefing, where the provider bills it at the cached rate. Lessons a house proves over several runs are the candidates for it.

The measures of §6 score the loop whatever its shape, so M5 and M6 can be judged by the same sheet.
