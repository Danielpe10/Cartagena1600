# Token economy — audit and workplan

**Status:** audit 2026-12-02 (night); decisions 1-2 taken (§6); T1 built (not yet checked against a live call: the xAI limit was hit). T7 partly built 2026-12-05 (branch `run-cost-report`): `Cerebro.run_report()` gives cost per decision, per agent with its HOLD share, and per 100 live turns, printed by `agent_trial` and summed on the score sheet. Not yet: HOLD share and per-agent cost on the score sheet, and a test that holds cost per decision under a ceiling (needs O14). · **Owner:** Workstream A · **Part of:** A5 (noise and cost) in `AGENTS_AND_WORLD.md`.

**Aim.** Agentic capability for many characters, not three. The city has 39 houses, a Governor, a Cabildo, and soon a Holy Office, a palenque and families. That only works if a decision costs a fraction of a cent and most turns cost nothing.

## 1. What the records say

From the 71 agent runs recorded in `scriptoutputs/eval_*.json`:

| Measure | Value |
|---|---|
| Model calls | 6,344 |
| Input tokens | 29.2 M, of which **cached 5.5 M (19%)** |
| Output tokens | 1.67 M |
| Estimated cost (grok-4.20 prices) | **≈ 50.8 USD** |
| Per call | ~4,600 in, ~260 out: **input is ~94% of the tokens** |
| Latest score sheet (`eval_20261202_224255`) | 10 calls, **380 errors**: the provider limit |

**What the money bought.** In the latest sheet: Casa Aguirre answered HOLD in 115 of 121 decisions, Compañía de Algodón 113 of 122, the Governor 116 of 122. **About 94% of paid decisions changed nothing.**

## 2. Where a call's tokens go (measured on the journal)

| Part | Tokens | Changes | Today |
|---|---|---|---|
| World, verbs, task, rules (first in the prompt) | ~1,300-1,650 | Per role, almost never | Should be cached; mostly was not |
| Answer schema (`response_format`) | up to 1,350 | Per agent, rarely | Sent on every call |
| City state, prices, news | ~250-300 | Every turn | |
| The agent's briefing and memory tabs | ~1,500-3,500 | Every turn | Grows with every new system (guild, politics, intel, Cabildo; next: lineage, Holy Office, upkeep) |

**Why so little was cached:** xAI caches per server, and only the `x-grok-conv-id` header keeps calls on one server. The brain never sent it.

## 3. The levers, ranked by gain

| # | Lever | What it does | Expected gain | Size |
|---|---|---|---|---|
| **T1** | **Sticky cache header** | `x-grok-conv-id` on every xAI call (`CEREBRO_CACHE_ID`, default `cartagena-1600`). **Built.** | Fixed prefix and schema at the cached price (0.20 vs 1.25 on grok-4.20): roughly a third off input | Done |
| **T2** | **Wake gate in code** | No call when nothing woke the agent: no trigger fired, standing orders hold, no letter, no case, no crisis. A HOLD is the default, not a paid answer. **First step built 2026-12-02 (night), see §7** | Calls ÷ 3 to 5 | Small |
| **T3** | **Model tiers** | Routine decisions on a fast model; a strong model only for what matters: offers and letters, reflection, the Governor in a crisis, a trial or a confession (S2) | ~6× cheaper per routine call | Small |
| **T4** | **Cast tiers and a director** | *Protagonists* (strong model, full memory), *supporting* (fast model, short briefing, wake on events only), *extras* (rules and the offline writer: no tokens). A director in code picks who is on stage each turn under a token budget for the turn, and promotes a house into a scene (an arrest, a marriage, a guild war), then demotes it | Lets the cast grow from 3 to the whole city | Medium |
| **T5** | **Briefing diet** | A tab is sent only when it bears on the decision (the guild tab to a guild member, the Holy Office tab to the accused or the edict's turn); a "since your last decision" delta instead of the full trend; the schema's stable part moved into the cached prefix | 30-50% off the variable part | Medium |
| **T6** | **Batching** | Several supporting houses in one call over a shared cached city prefix (the original El Cid design did 4 speakers a call); the provider's Batch API for score sheets that need not run live | Fewer calls; batch discount on evaluations | Small |
| **T7** | **Measure cost as behaviour** | The score sheet reports cost per decision, cached share, HOLD share and USD per agent per 100 turns; a test keeps cost per decision under a ceiling, as the briefing budget does today | Keeps every later system honest | Small |

### Models and prices (per 1 M tokens; check before relying on them)

| Model | Input | Cached | Output | Use |
|---|---|---|---|---|
| grok-4.20 (used so far) | 1.25 | 0.20 | 2.50 | Protagonists, scenes |
| grok-4-1-fast-non-reasoning | 0.20 | 0.05 | 0.50 | Routine decisions |
| Gemini 2.5 Flash-Lite | 0.10 | 0.01 | 0.40 | Second cheap provider (the brain already speaks Gemini) |
| A local model (Ollama is installed on the laptop) | 0 | 0 | 0 | Triage ("does this house need to decide?"), extras' lines; a second provider when an API limit is hit |

### Comparison of tiers (looked up 2026-12-02; list prices per 1 M tokens, short prompts)

Cost per decision assumes the measured call (4,600 in, 260 out) with 40% of the input cached, which T1 and T5 should reach.

| Tier | Model | Input | Cached | Output | Per decision | Notes |
|---|---|---|---|---|---|---|
| Strong (today) | grok-4.20 non-reasoning | 1.25 | 0.20 | 2.50 | ~0.0045 USD | What the runs used |
| Strong (alt.) | Claude Sonnet 5.5 | 2.00 | 0.10 | 10.00 | ~0.0083 USD | Dearer; worth trying only for the Governor or a trial |
| **Cheap (chosen)** | **grok-4-1-fast non-reasoning** | 0.20 | 0.05 | 0.50 | **~0.0008 USD** | Same key, same code path, schema support as today |
| Cheap (alt.) | Claude Haiku 5.5 | 0.10 | 0.01 | 0.50 | ~0.0004 USD | The brain already speaks Anthropic (default model `claude-haiku-5-5`); rates ×5 above 100K-token prompts, far above ours |
| Cheap (alt.) | Gemini 2.5 Flash-Lite | 0.10 | 0.01 | 0.40 | ~0.0004 USD | The brain already speaks Gemini |
| Cheap (alt.) | DeepSeek Flash (off-peak) | 0.15 | 0.003 | 0.60 | ~0.0006 USD | OpenAI-compatible: a small provider to add; cheapest cache; peak hours cost double |
| Free | Local model (Ollama) | 0 | 0 | 0 | 0 | Triage and extras' lines; quality to be tested |

**Price is not quality.** grok-4-1-fast is chosen as the cheap tier; Haiku 5.5, Gemini Flash-Lite and DeepSeek Flash cost about half as much per decision on this workload. They become the **fallback provider** (decision 1b) and a **bake-off** in the score sheet decides whether one should replace it: same seeds and cast, compared on worth against the rules, orders passed, answers in the schema, speech repairs and cost per decision.

## 4. What scale would cost (estimates, to be checked by T7)

| Case | Per decision | 40 agents × 100 turns |
|---|---|---|
| Today: grok-4.20, 19% cached, asked ~63% of turns | ~0.0064 USD | ~2,500 calls, **~16 USD** |
| T1 + T3: fast model, ~40% cached | ~0.0008 USD | |
| T1-T4: woken ~15% of turns, 5 protagonists on the strong model | | ~600 fast calls + ~150 strong calls, **~1.5 USD** |

## 5. Order of work

1. **T1** (built) and **T7** (measure first, so every later step is judged by numbers).
2. **T2** wake gate: the largest saving, no loss of capability. *First step built (§7).*
3. **T3** model tiers, with a second provider (Gemini Flash-Lite or local) as the fallback when one provider's limit is hit.
4. **T4** cast tiers and the director: the step that lets the Society and Holy Office work (S1-S5) give voice to many families.
5. **T5** and **T6**.
6. **Bake-off** of the cheap tiers in the score sheet (needs the second provider's key).

## 7. Built: wake gate (first step) and a faster options table (2026-12-02, night)

**Measured first.** The simulation runs at 53 ms a turn for 39 houses. Building one house's prompt took about 1 s without the profiler (1.6 s with a stub model and the whole brain), almost all of it the options table: 7 moves, each a deep copy of the city plus 3 turns played ahead. At 100 agents asked every turn that is minutes of CPU per turn, so it had to fall before the cast could grow.

**Options table** (`agent_actions.options`). Output is unchanged: 10 of 10 tables identical to the old code on seed 1700.
- The city is pickled once per state and unpickled for each move: 20 ms against 79 ms for a deep copy, with identical results.
- The "change nothing" run is played once per state and shared by every house asked in that state. The state moves with `STATE_VERSION`, which every passed order bumps (a standing HOLD does not).
- Optional worker processes: `CEREBRO_OPTIONS_WORKERS=N`. Off by default; check that the launching script is import-safe on Windows before turning it on.
- Result: about 1.0 s a house before, 0.54 s now, 0.34 s with 4 workers on the 2-core test machine. More cores should do better.

**Wake gate** (`cerebro_cartagena`)
- The check-in after the last order is now 8 turns instead of 3 (`CEREBRO_DECIDE_EVERY`).
- The business triggers already in `HouseMemory.wake_reasons` are kept (sales or output fell, a rival moved 10%, cash fell, stock piling up, an order refused).
- New political triggers (`politics_news`). A house is woken when one of its debts falls due or is overdue, a case it is party to is heard, it receives a gift, it is fined or has goods taken, its licence is granted or revoked, it is sued or denounced, candidates have declared for the Cabildo and it has not voted (asked once, on the turn the names come out; since 2026-12-08, before that the eve of the election, which never fired. Since 2026-12-13 (ruling A27) the election alone seldom buys a decision: when the names come out, the brain casts again the last vote of a house that has voted before, if that candidate stands (no call); since 2026-12-21 a house that stands itself votes for itself instead (no call), unless it has voted since the last election (the agent loop's audit, fix 1); a house whose man does not stand, or that has never voted, is asked once then; a house woken for another reason is told then. A gift to the Governor is told at his next decision and asks for none (`cerebro_cartagena._news_that_wakes`)), it wins or loses a seat at an election, a motion awaits its vote, or it loses its seat. The Governor is woken by cases on his docket, a carried motion awaiting his veto, or a gift.
- `stats` now counts `woken_by_event` and `woken_by_checkin`.
- Result, stub model, 3 houses and the Governor, 24 turns: **51 calls → 39** and **42.7 s → 19 s**. Of 31 wakes, 3 were the check-in; 18 were "sales fell" or "a rival moved", the existing business triggers.

**Next steps for T2**
1. Standing policies that code executes every turn (keep N in stock, never sell under X, lend at Y%), so that business triggers within a policy's bounds do not wake the house.
2. Raise the rival-move trigger from 10% to about 15% if its wakes keep ending in HOLD.
3. Measure the HOLD share again on a live run.

## 6. Decisions for Daniel

1. ~~The cheap tier?~~ **Decided 2026-12-02: grok-4-1-fast** (non-reasoning), with other tiers compared (table above). *It is not on the xAI account (found 2026-12-14, §8), so no cheap tier is in use; no other has been ruled (noted 2026-12-21).*
   1b. **Open:** the fallback provider when xAI's limit is hit: Haiku 5.5 or Gemini Flash-Lite (both already wired), DeepSeek Flash, or local. Proposed: whichever wins the bake-off (§8). Run 2026-12-14: Haiku 5.5 with thinking leads on worth at a seventh of grok-4.20's cost, though three seeds cannot yet tell it from grok-4.20 or Sonnet with thinking.
2. ~~How many protagonists?~~ **Decided 2026-12-02: three** on the strong model at once.
3. **A spend ceiling** per 100-turn run (today `CEREBRO_BUDGET_USD`, default 2 USD per brain).

## 8. The bake-off (built 2026-12-14, branch `bake-off`; smoke run on all three providers; full run on the local 8B, Claude and xAI; a second Haiku sitting on new seeds; the local Qwen models)

`tools/bake_off.py` plays the same cast (Casa Aguirre, Compañía de Algodón, El Gobernador), seeds (1700, 7, 42), repeats (2) and turns (30) with every contestant in `tools/bake_off_contestants.json`, each through `agent_eval.py` in its own process with its own model, thinking setting and prices, and writes one `comparison.md` beside the sheets: play (worth against the rules with its spread, orders passed, forecasts, the longest run of one move), answers (typed, fallbacks, repairs, errors, cut off, refused, schema refused, the model that actually answered) and cost and speed (per decision, per 100 turns, p95 seconds, tokens a call, cached share, budget stops).

**Contestants.** Core: the local 8B; grok-4.20, with and without reasoning (grok-4-1-fast was planned too, but it is not on the xAI account, which offers grok-4.20-0309, 4.3, 4.5, 4.6 and 4.7: taken out 2026-12-14); Haiku 5.5 and Sonnet 5.5, each with thinking off and adaptive; Opus 5.5 at low effort (it cannot turn thinking off). Optional: the local 3B, Opus 5.5 at medium, Fable 5.2, and four local Qwen settings added 2026-12-14 (`local-qwen35-9b` and `local-qwen4-35b`, each with and without thinking; the local caller's thinking is switched by `CEREBRO_LOCAL_THINKING` and `CEREBRO_LOCAL_EFFORT`, sent only when set). The estimate (`bake_off.py list`) for the core set is about 73 USD for six runs each, two thirds of it Opus and Sonnet with thinking; the cheap tiers are under 1 USD each. The reasoning figure in the estimate is a guess until the smoke run measures it.

**What had to change first** (the comparison would have been unfair without it):
- `call_anthropic` now reports its usage (input with cache reads and writes, cached, output) and why it stopped; before, the ledger guessed four characters a token at grok-4.20's prices.
- Thinking on Anthropic models is set by `CEREBRO_THINKING` (off | adaptive) and `CEREBRO_EFFORT`; unset is the model's own default, which on Haiku 5.5 is to think. Thinking is billed as output and counts against `max_tokens`, so a model that may think now gets 16,000 tokens of room (1,200 with thinking off; `CEREBRO_MAX_TOKENS` to change).
- xAI, Claude and the local server report why an answer ended (Gemini does not yet); answers cut off at the token limit and refusals are counted on the score sheet.
- Each run's spend ceiling is 2.5 times that contestant's estimate, so a dear model is not stopped half way and finished by the offline writer (`--budget` sets one ceiling for all).

**Not done, on purpose.** No refusal fallback to another model: it would mix two models in one contestant; refusals are counted instead. No prompt caching on Anthropic calls: the briefing is one block, so there is no stable prefix to mark; splitting it is lever T1 for Anthropic, worth doing only if Claude wins.

**Order.** `check` (free) → `run --smoke` (about 1.6 USD for the core set, most of it Opus and Sonnet; measures tokens, including reasoning) → `run --only` the cheap tiers and the local model → the strong tiers once the smoke figures confirm the estimate.

**Smoke run, 2026-12-14** (`scriptoutputs/bakeoff_smoke_20261214/`: seed 1700, 4 turns, one run each; one run proves nothing about play, it checks that every setting answers and measures its tokens). The local 8B and the five Claude settings went through on this laptop, grok-4.20 with and without reasoning on the second; Claude's part cost about 0.60 USD in all, including two runs thrown away while the schema below was found.

| Contestant | Calls | Typed | Cost a call USD | Out tokens a call | p95 s |
|---|---|---|---|---|---|
| local 8B | 12 | 100% | 0 | 515 | 17.3 |
| Haiku, thinking off | 8 | 100% | 0.0009 | 315 | 3.4 |
| Haiku, adaptive (medium) | 6 | 100% | 0.0017 | 2,043 | 14.2 |
| Sonnet, thinking off | 8 | 62.5% (3 text) | 0.0195 | 434 | 6.0 |
| Sonnet, adaptive (medium) | 7 | 85.7% (1 text) | 0.0187 | 345 | 4.6 |
| Opus, low effort | 6 | 100% | 0.043 | 704 | 8.6 |
| grok-4.20 | 13 | 100% | 0.0071 | 422 | 4.5 |
| grok-4.20, reasoning | 11 | 100% | 0.0235 | 6,618 | 102.4 |

- **Anthropic refuses the decision schema**, so Claude answers with JSON asked for in the prompt, while xAI and the local server are held to the schema. First refusal: a type list beside an enum (`{"type": ["string", "null"], "enum": [...]}`). Rewritten as `anyOf`, it is refused again: 35 nullable or union-typed fields, more than Anthropic compiles. A schema Claude takes needs another shape (optional fields instead of required-and-nullable, fewer of them), which is a change to the order format: worth doing only if Claude wins. The score sheet shows the refusal in its own column; Sonnet's text fallbacks above are its cost.
- **Adaptive thinking is not always thinking:** Sonnet at medium wrote fewer tokens with it than without; Haiku wrote six times more.
- **The estimate was high:** about 6-8 calls in 4 turns (perhaps 45-60 in 30, not 90), and Claude's prompts measure about 7,400 tokens (its tokenizer, and the JSON instructions that stand in for the schema). Scaled from these calls, the Claude core set is about 28 USD for six runs each (Opus about 14) and the whole core set about 45, not 73, of which grok-4.20 with reasoning is about 12. The first full runs will tell.
- **grok-4.20 with reasoning writes about 6,100 reasoning tokens a call**, four times the estimate's guess: its smoke run spent 0.258 USD against a 0.30 ceiling, and a 30-turn run comes to about 1.9 USD against a ceiling of about 2.2. Run it alone with an explicit ceiling, `run --only grok-4.20-reasoning --budget 3`, so a long run is not stopped half way and finished by the offline writer. Its p95 is about 100 seconds a call: a 30-turn run takes about an hour and a half.
- **xAI cannot be reached from this laptop** (`api.x.ai` fails the TLS handshake, `api.anthropic.com` connects): its contestants run from another machine, into the same folder (`run --dir scriptoutputs/bakeoff_smoke_20261214`, which refuses a run played otherwise), and the folder is committed so both machines fill one comparison.

**Full run, local against Claude, 2026-12-14** (`scriptoutputs/bakeoff_20261214/`: seeds 1700, 7, 42, one run each, 30 turns; Claude held to Daniel's 5 USD of credit, so three runs rather than six and no Opus; xAI played from the second laptop into the same folder, with `--repeats 1`, on the same code version).

| Contestant | Worth vs rules, mean of the two houses | Spread (sd), Aguirre / Algodón | Cost, 3 runs | Per 100 turns | p95 s | Text fallbacks | Longest same move |
|---|---|---|---|---|---|---|---|
| Haiku 5.5, adaptive thinking | **+43.5%** | 16 / 25 | 0.28 USD | 0.31 USD | 15.0 | 0 | 8 |
| Sonnet 5.5, adaptive thinking | +38.6% | 44 / 13 | 3.15 USD | 3.50 USD | 4.6 | 20 | 6 |
| grok-4.20 | +26.6% | 37 / 22 | 2.06 USD | 2.29 USD | 5.1 | 0 (57 repairs) | 14 |
| grok-4.20, reasoning | +23.7% | 38 / 13 | 5.96 USD | 6.62 USD | 85.8 | 0 (34 repairs) | 11 |
| Local Llama 3.1 8B | +3.6% | 85 / 59 | 0 | 0 | 29.1 | 6 (and 6 cut off, 96 repairs) | 25 |
| Haiku 5.5, thinking off | -2.5% | 45 / 19 | 0.14 USD | 0.16 USD | 2.9 | 0 | 8 |

- **Thinking is what pays**, not the bigger model: Haiku with thinking beats Haiku without by more than either spread; Sonnet with thinking is no better than Haiku with thinking (the gap is inside the spread) at eleven times the cost, and it fell back to text 20 times without the schema.
- **grok-4.20 does not beat Haiku with thinking**, at about seven times its cost: it trails on every seed (by 27, 16 and 8 points), though three seeds cannot show the gap. Reasoning does not help it: three times the cost, thirteen times the time (232 minutes for three runs) and no better a score, with its two houses far apart (Compañía de Algodón +65%, Casa Aguirre -18%). Its runs spent at most 0.89 and 2.21 USD against ceilings of 1.39 and 3.0; nothing was cut off and no money went unexplained.
- **The local 8B is a coin toss:** its mean is near the rules, but its spread is the widest (85 points on Aguirre), it repeated one move 25 decisions running, needed 96 repairs and was cut off 6 times.
- Three runs a contestant: the spreads are wide, and only the differences larger than them stand (thinking against none; Claude with thinking against the local 8B).
- "Typed %" on the sheet counts every call, reflections included; the text-fallback column is the measure of answers lost.
- The local sheet was first stamped with another code version: an uncommitted edit (a Qwen local contestant) was saved to the brain while the run was going. The run imported the brain before it; the sheet carries a `code_version_note` saying the committed code hashes to ec5fa82e16. That holds only for the working copy's own line endings: a clean checkout of the commit stamps otherwise (see "After main is merged" below).

**QA review, 2026-12-14** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off.md`, RED). Fixed on the branch: the eval's help text that broke a guardrail test; a contestant that crashed, or none of whose calls was answered, is now a failure (exit 1), not "done"; a `CEREBRO_*` setting in `.env` stops the run (the brain loads `.env` into every contestant that leaves the setting unset); `plan.json` is written only after the readiness check, and a sheet already in the folder keeps the ceiling it was played under; `list` follows `--turns`; sheet paths use `/` on every machine; `--out` leaves `latest_eval.md` alone; the comparison shows the provider's own message for a refused schema. Two findings wait, with reasons:
- *Any HTTP 400 or 422 is filed as "schema refused"* by the brain (`_with_schema`), whatever its cause, such as a bad thinking or effort setting. The fix belongs in `cerebro_cartagena.py`, which then held another session's uncommitted work (the Qwen contestants). That work is now committed (97da1be), so the fix can be made; it is not made yet. Until it is, the comparison says so beside the column, and shows the provider's message.
- *The code-version stamp hashes the files as checked out* (so CRLF and LF checkouts of one commit differ) *and leaves out the engine and economy files.* Changing the stamp now would give the second laptop's xAI sheets another stamp than this laptop's sheets in the same folder, and the comparison would flag them all as different code. It changes after the bake-off.

**QA re-check, 2026-12-14** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off_recheck.md`, AMBER: fit to merge). Fixed after it: an `--out` on another drive or a share no longer loses a paid-for run at the end (the eval raised on the path); a lower-case `cerebro_*` line in `.env` is caught too (Windows reads names in any case); a sheet left in the folder whose calls all, or mostly, failed is a failure on resume as well, and so is one with more failed calls than answered; the comparison names a planned contestant with no sheet; the eval no longer points to `latest_eval.md` after an `--out` run; the committed comparisons were rebuilt.

**grok-4-1-fast is not on the xAI account** (it offers grok-4.20-0309, 4.3, 4.5, 4.6 and 4.7; found 2026-12-14 from the second laptop), so its two contestants are out of the bake-off. Decision 1 above chose it as the cheap tier: that decision needs another look, and the bake-off's answer to it is Haiku 5.5 with thinking against grok-4.20.

**The four ledgers, and how sure a figure is (2026-12-14).** The brief tells a cast house it is judged by four ledgers (Caudal, Mando, Honra, Sombra: GAME_CONCEPT.md §5), but the bake-off scored Caudal alone, so a model that married well, held a seat or kept a guild floor got no credit for it. Now `agent_trial.py` records each house's Mando, Honra and Sombra points (the engine's own count, `laurels.py`) and the deeds behind them, for the model's play and for the rules' play of the same seed; `agent_eval.py` scores them against the rules in points (the rules' play often has none, so a % would not do), and adds each house's *place* in the city on every ledger (0 last, 100 first) and its *balance*, the lowest of its places on Caudal, Mando and Honra (ruling A28, below). The sheets made before this have Caudal alone: they cannot be scored again, since the games are not kept. Each sheet now also keeps the houses' memories (plans, lessons, creed), the only record of why they played as they did.

`comparison.md` gains two sections (`tools/bake_off_stats.py`, stdlib): each contestant's four ledgers against the rules with 95% intervals (Student's t; the unit is the seed, the repeats of a seed averaged into one figure, which is the mean over the houses the model played), and each contestant against the leader *seed by seed*, which cancels each seed's luck, with the number of runs that would find the difference seen 80% of the time. On the full run (three seeds, six contestants): Haiku with thinking is above the rules (+43.4 [+23.9, +63.0]), and nothing else stands. Against it, seed by seed and held to 99% for five comparisons with a leader picked from the same runs (below): Haiku without thinking -46.0 [-143.1, +51.2], Sonnet with thinking -4.8 [-51.5, +41.9], the local 8B -39.9 [-300.2, +220.4], grok-4.20 -16.8 [-72.4, +38.7], grok-4.20 with reasoning -19.7 [-138.6, +99.2], all within noise; about 5, 37, 19, 8 and 17 seeds would show those gaps if they are real. A first reading at 95% without the correction had Haiku without thinking "behind, and it stands"; that was the leader's own luck counted twice. A traced replay of seed 1700, kept out of the repository (`scriptoutputs/_trace/`, git-ignored), moved Haiku's run figure for that seed by about 21 points against its first play, so one run, even of one seed, can mislead.

**QA review of the ledgers and statistics, 2026-12-14** (`docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off_ledgers.md`, AMBER: fit to merge). Fixed after it: a house ruined by the end scores 0 on Mando, Honra and Sombra by the game's own rule ("a ruined house is remembered for nothing"), now on purpose and from the engine's count over every house, not by its absence from the last turn's log; the repeats of a seed are averaged into one figure, so the unit is the seed; seeds needed is the smallest number whose power, counted with t, reaches 80% (Guenther's formula promised 80% at three seeds where the power was 68%); the comparison is against a reference named in the plan before the runs (`bake_off.py run --reference`) or, failing that, against the leader with a warning, at a Bonferroni level for the number of comparisons; new tests fail when the ledgers are not read, the deeds not recorded, the two plays swapped or the rules' figures shown as the model's. **Ruled by Daniel, 2026-12-14 (`DECISIONS.md` A28):** balance is the lowest of a house's places on Caudal, Mando and Honra, with Sombra reported beside it (option (c) of QA's ask: nobody in the city had scored on Sombra in any play when it was ruled, so with Sombra in it every house tied at the middle and balance could not pass 50 until a house smuggled, spied, denounced or bribed). And the bake-off is decided on **Caudal**, with Mando, Honra, Sombra and balance reported beside it.

**Second Haiku sitting, 2026-12-14** (`scriptoutputs/bakeoff_haiku_20261214/`: new seeds 1701, 1702 and 1703, one run each, 30 turns, Haiku 5.5 with and without thinking, the test (with thinking against without) named in the plan before the runs; 0.41 USD). With thinking it beat the rules again (+47.5 [+17.6, +77.5]); without, -3.0 [-71.0, +65.0]. Seed by seed with thinking was ahead by +50.5 [-47.2, +148.2]: not shown on three seeds (about 7 would show it), though thinking won on all six seeds played both ways. These are the first sheets with all four ledgers and each watched house recorded turn by turn: both Haiku settings end below the rules on balance, Mando and Honra, though none of those intervals clears zero.

**After main is merged into this branch**, the rules' own play of seed 1700 changes (Casa Aguirre ends worth 3,937.1 where these sheets have 3,855.8; seeds 7, 42 and 1701-1703 are unchanged; QA, `docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off-pr.md`). So the committed folders are closed: a new sitting starts a new folder on one code version. `run` does not yet refuse a contestant whose code differs from the folder's before it spends; it only flags the mix in the comparison afterwards. The stamp itself, ec5fa82e16, hashes the files as one working copy held them (eight files CRLF, `config.py` LF): a clean checkout of the same commit stamps 76e105af7c here (CRLF) and c21617dfe2 on Linux (LF). Both wait for the stamp's fix after the bake-off (above).

**Local Qwen models, 2026-12-14** (on this laptop through llama.cpp; smoke runs in `scriptoutputs/bakeoff_smoke_qwen_20261214/`, `bakeoff_smoke_qwen_budget_20261214/` and `bakeoff_smoke_qwen4_20261214/`, the full run in `bakeoff_qwen4_full_20261214/`). Qwen4 35B-A3B without thinking, the best local smoke setting, played the full run's seeds (1700, 7, 42, one run each, 30 turns), with Haiku with thinking named as the bar before the runs. It scored +24.7 [-18.5, +67.9] against the rules, not shown above them; seed by seed it trails Haiku with thinking by -18.7 [-50.6, +13.2] at 95%, within noise, though it trails on all three seeds. Free, 110 minutes for the three runs, 214 calls, 87.4% typed (the 27 reflections take no order format), 24 repairs, none cut off, no money unexplained. The rules' play in its sheet matches `bakeoff_20261214`'s on every seed and house, so it played the same game; only the local caller differed (stamp b6bdd9e890, the same mixed line endings as ec5fa82e16: a clean checkout of 97da1be stamps f2b878b58f with CRLF, 067ce75b76 with LF).
- *Its balance in the committed comparison is scored by the rule A28 replaced.* The run began before A28 was committed and counted balance over all four ledgers, Sombra included: -34.1 [-52.5, -15.7], which reads as "below, and it stands". By A28, from the places the sheet stored, it is -44.5 [-90.4, +1.5]: within noise. A rebuild of that comparison keeps the stored figures (the scoring is not in the stamp), so the folder's `comparison.md` carries a note, and the review page recomputes balance by A28 from the stored places.
- *The second Qwen 3.5 thinking sitting cannot be repeated from the repository.* Uncapped, every one of its 12 calls was cut off; the sitting in `bakeoff_smoke_qwen_budget_20261214/` answered, but its `plan.json` is the same as the first sitting's, the server setting that capped the thinking (3,000 tokens) is recorded nowhere in the folder, and its stamp, ca5b2bf5b3, matches no commit.

**Small findings left for the stamp fix after the bake-off** (QA, `docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off-pr.md` and its re-check, `docs/archive/reviews/2026-12/2026-12-14_c16-qa_bake-off-pr-recheck.md`): `CEREBRO_LOCAL_THINKING` ignores `true`, `1` and `no`, and sends `off` with an effort although Qwen4 refuses that (the refusal would then be filed as "schema refused"); the local-provider tests pass a switch sent only on calls without a schema, while the bake-off's calls carry one; a one-contestant comparison prints "With 0 comparisons" over an empty table; the turn-by-turn record's last row is not the scored worth when a gift is paid on the last turn; no test fails when the Bonferroni level is dropped; and the repository has no `.gitattributes`, so the second laptop commits CRLF.

**A bake-off that settles it** (proposed; the first point is Daniel's to decide):
1. *One score decided before the runs.* Decided 2026-12-14: Caudal (worth against the rules) decides, with the other ledgers and balance reported beside it. Choosing after seeing the results would have let chance pick the winner.
2. *Seeds, not repeats.* The question is how a model plays across many worlds, so a second play of one world adds less than a play of a new one (and the comparison now averages the repeats of a seed into one figure): one run on each of many seeds, the same seeds for every contestant, fixed in advance and new (not only 1700, 7 and 42, which earlier evaluations used and the prompts may have been shaped on).
3. *Two stages.* Screening: every contestant on 10 seeds. Final: the leader and whoever is within noise of it on about 25 more seeds, the number the paired spread asks for.
4. *One code version for the whole sitting*, on both laptops; the comparison flags a mix.
5. *Many comparisons breed a false winner.* QA simulated equal contestants: with the leader picked from the same runs and each comparison at 95%, at least one false "stands" turned up in about one sitting in three (five against the leader). So the reference is named before the runs (for the final, the screening's leader, with `--reference`), and the comparison holds each interval to a Bonferroni level (95% split over the comparisons); the report says when the reference was picked afterwards.

Cost of the screening at the prices measured (a 30-turn run): Haiku with thinking about 0.09 USD, without 0.05, Sonnet with thinking 1.05, grok-4.20 about 0.70, grok-4.20 with reasoning about 1.95, the local 8B free but about 30 minutes. Ten seeds each: Claude about 12 USD (10.5 of it Sonnet), xAI about 26 USD, the local 8B about five hours. The Claude credit left is about 0.70 USD: the screening needs a top-up, or Sonnet left out (Claude then about 1.40 USD).

