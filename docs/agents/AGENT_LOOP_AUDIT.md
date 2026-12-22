# The agent loop, audited stage by stage

**Status:** written 2026-12-21 for Daniel, after the briefing budget's review (A30, PR #162) asked whether the prompt is right for an LLM that plays. The answer had to cover the whole agent, not the prompt alone. Findings measured as stated; the fixes in §3 are proposed, none built · **Owner:** the agents area · **Evidence kept in:** `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_sastreria-briefing-figures.md`, `tools/agent_quiz.py`, `tools/agent_briefings.py`, and the analysis of the bake-off records (§2.3 to §2.7; scripts and tables in the private records repository under `scriptoutputs/audit_20261221/`).

## 1. The question and the answer in short

An LLM house is a loop: it is **shown** a briefing, **remembers** its books, plan and lessons, **decides** an answer, the **gates** let orders through or not, it **learns** from what happened, it is **woken** when something matters, and it **deals** with other houses. A good prompt cannot save a loop that fails at another stage, so each stage was measured on its own.

Over 100 turns the model houses lose to the same houses played by rule on every ledger (`bakeoff_20261216_long100`, seeds 2002 to 2005): Haiku 5.5 without thinking -68% of worth, -150 Mando points; with thinking -9% and -132. With thinking the houses lead by +62% and +68% at turn 20 and give it back from turn 20 to 60. **The losses come from five behaviours, and four of them are caused or fed by what the briefing tells the house**, not by the model's limits:

1. **Politics left undone** (Mando, most of Honra). The rule houses stand and vote at every election by code; the model houses must order STAND each time, mostly do not, and when they stand they vote for a rival: the VOTE form's example names the first candidate, and the brain's no-call "standing vote" repeats the last vote even when the house now stands itself.
2. **Capacity never built** after one early refusal (Haiku): a HIRE dropped in the repair at turn 1 (no cloth yet) was never asked again; the house kept 3 hands for 100 turns against 40 on rules.
3. **Price cuts the books do not call for**, chasing the other model house: 72% of Haiku's cuts came after a sold-out turn.
4. **The menu's example figures become the orders**: HIRE 4 in 187 of 194 hires, PRICE -10% in 67% of price orders, STOCK max 9 (under the cloth market, so nothing arrives) in 88 of 109.
5. **Plans, lessons and forecasts do not steer**: thinking writes a new plan in 55% of decisions; no lesson in the starving games ever said to hire; the rival forecasts score no better than always saying HOLD.

And the briefing itself contradicts its own figures and advice (§2.2): the decision aid the house should trust most, the books' three-turn projection, ranks moves by cash alone and so ranks firing above hiring when hiring is worth more.

## 2. The stages

### 2.1 Reading: does the model read the briefing right?
*Instrument:* `tools/agent_quiz.py`, new. Real briefings (from `tools/agent_briefings.py`) end with questions instead of "Answer now"; each answer is scored by rule against the briefing's own text. Local Qwen 4 35B-A3B, no thinking.

44 briefings a side (every fourth house briefing of the worlds bound, run1586, run1600 and letters), up to 16 questions each, on `main`'s briefings and on PR #162's:

| Question | main | PR #162 | Reading |
|---|---|---|---|
| Cash, hands, asking price, rank, plan, the head's want, election turn, may STAND | 92 to 95% | 95 to 98% | read right |
| Open offers awaiting an answer | 90% | 93% | read right |
| Cheapest rival; sold out or not | 81%, 83% | 90%, 87% | misses are houses that make several goods (below) |
| Which move the projection rates best; HIRE against changing nothing | 83%, 82% | 79%, 91% | one in five misreads the table |
| Turns of input in store (a division) | 73% | 87% | derived figures are weaker |
| Margin a piece | 69% | 73% | several goods: which is "your good"? |
| **How many PRICE cut orders the house has given** | **39%** | **39%** | the model gives the count of price falls: the three "cuts" of §2.2 |
| All questions, briefings answered | 86% (481 of 560) | 89% (486 of 547) | |

- **The model reads plain facts well; it misreads where the briefing is ambiguous.** The worst question is the one the briefing answers three ways. A house that makes three goods (Compañía de Algodón) has a margin, an output and a rival line for each, while its memory calls one of them "your good"; the model answers for that one, the test for the first, so part of those misses is the test's, and part is the briefing's.
- **The briefing's trims (PR #162) cost no reading**: 86% before, 89% after.
- 2 and 3 briefings of 44 got no quiz answer: three times the model answered with its decision (plan, orders) instead, the pull of the instructions at the top.

### 2.2 Coherence: does the briefing agree with itself?
*Instrument:* a checker over the 174 house briefings of `tools/agent_briefings.py`'s worlds, and Walter's trace of one page (Casa Aguirre, turn 23, 1586 start, seed 1700).

| What the briefing says | How often | The truth (traced) |
|---|---|---|
| "Standing: worth N (cash + stock)" against GOAL's "cash in full, stock at half" | every briefing | Worth is cash plus half the stock (`cerebro_cartagena._worth`, `_STOCK_FACTOR`): the Standing label is wrong |
| "Price cuts so far: 12" (findings), "0 price cuts" (record), "after your 6 cuts" (rivals) | 151 of 151 where they meet | Three different counts under one word: every price fall of 1.5% (`house_memory.findings`), PRICE orders given, falls of `MOVE` or more |
| Building table "hands can make 8, each takes 1.67 cloth" beside "made 15" | 54 of 156 building rows | The table leaves out tools (`buildings_table`, `hands_used`); the engine multiplies output by up to 1.9 for tools held (`buildings/base.py`). The margin line, from the yield seen, is right |
| "22 hands employed, all busy -- room to hire 18 more" in a building at 60% | 112 briefings | The label is fixed text; hands come in batches of 3, so one stands idle; the room is the ceiling, not what hiring yields |
| The projection's "cash change" puts FIRE 4 first (+314) and HIRE 4 last (+225) | the traced page; by construction elsewhere | Input bought for the store is counted as money lost. By worth, HIRE is about +37 against changing nothing and FIRE about -20: the ranking is backwards |
| Rule: "A positive margin that SELLS OUT means hire" | contradicts the projection in 10 of 17 such briefings | Written when the game was simpler; the projection reckons batches, tools and input |
| World text: "Merchants ship goods to Havana, Portobelo and Maracaibo" | every briefing | No order lets a house ship |

None of these moves an order through a gate wrongly (the HIRE gate's ratio leaves tools out on both sides and decides right). They mislead the model, which must choose between figures that disagree.

### 2.3 Decision: does the house pursue what it is judged by?
*Instrument:* the bake-off records (every decision, its orders and gate results, its plan and memory; 30 seed-runs, 60 house-runs; the prompts themselves are not recorded).

- **Elections.** Rules: 192 votes in 192 elections, 94 won, 1,204 Mando (85% of it seats and wins). Haiku: stood in 6 of 192, won none, Mando 0 in all 8 house-runs, although 198 of its decisions were woken by "candidates have declared for the Cabildo" and 190 of them did neither STAND nor VOTE. Haiku with thinking: stood in 49, voted for itself 4 times and for a rival 29 times (14 of them the brain's no-call standing vote), won about 12 seats.
- **The house whose head wants an office** (Casa Aguirre, seeds 2002 and 2003): Haiku never stood in 2002; at turn 3 it was woken by the election and ordered STOCK.
- **Honra.** Haiku's gap of 31.6 points is 23.1 uncast votes, 6.0 motions it never sat to vote on, 2.5 marriages; thinking rejected two marriage offers (+20 Honra each).
- **The local Qwen 4 35B** (30 turns) stood in 18 to 24 of 42 elections, gave gifts, petitioned, and beat the rules on Mando in 6 of 12 house-runs: the gap is not forced by the game.

### 2.4 Gates: what passes?
- The score sheet's "orders passed 100%" measures nothing: the brain previews every answer and asks once for a repair, so only repaired orders are committed, and **the preview's refusal reasons are not recorded**.
- The commonest drop: HIRE into the sastrería at turn 1 or 3 with no cloth yet (5 of 8 Aguirre runs, main set).
- A STOCK cap under the market is warned ("puede no llegar nada") once; a warning kept is not asked again, so 18 such orders went through for Haiku.
- The before-and-after of PR #162 (local model, 11 cases, 88 answers each side): main 86 passed and 2 broke; the trims as first committed 83 and 5, three of them votes for El Gobernador once the VOTE form stopped listing the candidates (reverted).

### 2.5 Feedback and memory: does it learn?
- A refusal hidden in a repair is not learnt from: Haiku's dropped HIRE was never asked again in about 50 decisions (seeds 2002 and 2004, worth -87% and -93%). The small local models do the opposite and repeat (31% at the next decision).
- Plans: thinking writes a new plan in 55% of decisions (median life 3 turns); of 14 dropped plans judged, 6 went before their own HASTA QUE was met; some were written with the exit condition already true.
- Lessons: 218 written; in the three starving games none said to hire. Most standing lessons are "hold": SOLD_OUT -> HOLD 8, GLUT -> HOLD 6.
- `expect` (the rival forecast): right 61% and 50%, against 63% and 52% for always HOLD. It costs output tokens and steers attention to the cheapest rival.

### 2.6 Waking: is it asked when it matters?
Not a cause. No gap over 3 turns; the election news reached the houses. The waste is the other way: 90 Haiku calls woken by the timer alone changed nothing.

### 2.7 Other houses: letters
0 to 4 letters a 100-turn game for Haiku, 13 to 44 in 30 turns for Qwen. No spying, claims, loans or purchases. The one guild two model houses could have formed (thinking 2005, at 20 pesos) was refused, and the two then priced each other down to 14.5 against a rule clothier at 21.

## 3. The fixes, ranked by what they should recover

Each is small; each is proved on the frozen cases and the reading test with the local model (free) before a paid sitting. "Level 3" needs a `c16-qa` review.

| # | Fix | Stage | Where | Expected effect | Proof |
|---|---|---|---|---|---|
| 1 | The standing vote: never re-cast a vote for a rival when the house itself stands (ask it, or vote for itself) | decision | `cerebro_cartagena._standing_vote` (brain) | Mando and Honra for every house that stands | test; case replay |
| 2 | The VOTE form's example names the house itself when it stands, a placeholder otherwise; the STAND line says when the head's want is an office | reading | `agent_actions._cabildo_open` (level 3) | votes for self; candidacies | frozen election case, before/after |
| 3 | The projection ranks by worth: a worth column (cash plus stock at half, as the ledger), and the input store not counted as a loss | decision aid | `agent_actions._measure`, the table header (level 3) | hiring and buying input judged right; fewer needless cuts | tracer's page; projection test |
| 4 | Menu examples without bait: placeholders or the house's own sensible figures (STOCK max at or above the market; HIRE sized to the batch and the input) | reading | `agent_actions` order help (level 3) | the 187/194 HIRE 4 and the starving STOCK max 9 | order-size spread in the cases |
| 5 | Rules of thumb that agree with the projection: drop or reword the hiring and cutting rules; one count of price cuts, named by what it counts; the worth label; tools in the building table; no shipping in the world text; a house of several goods told which one its memory follows, and no "making more pays" on a good left unsold | coherence | `cerebro_cartagena` rules, `house_memory`, `buildings_table` (level 3 for the table) | the contradictions of §2.2 gone | the checker reads 0; reading test |
| 6 | A refusal is told, not hidden: the preview's reason is kept in the record and the next briefing says "your HIRE of turn 1 was refused: no cloth; you now hold 35" | feedback | `_typed_orders`, `house_memory` | capacity built after an early refusal | case replay; records show reasons |
| 7 | The plan's HASTA QUE checked by the books, like the lessons; `expect` dropped or kept only where scored | memory | `house_memory` | plans that last; tokens back | plan life in a long run |
| 8 | Ruling for Daniel: does a candidacy last until withdrawn, as a rule house's does in effect? | game rule | `cabildo` (level 3) | removes the per-election STAND chore | ruling first |

Then one paid sitting settles it: the bake-off plan's "one score named before the runs", 100 turns, Haiku with thinking, new seeds, against the record of 16 December.

## 4. What this audit could not see
- The prompts of the recorded plays and the models' thinking are not kept (only sizes); what a house was shown is inferred from the code.
- The preview's refusal reasons are not recorded.
- The rule houses' play keeps no orders or prices, only the per-turn ledgers.
- Four seeds a contestant in the main set; the behaviour counts are firmer than the worth figures.
