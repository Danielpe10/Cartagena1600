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
| **T2** | **Wake gate in code** | No call when nothing woke the agent: no trigger fired, standing orders hold, no letter, no case, no crisis. A HOLD is the default, not a paid answer | Calls ÷ 3 to 5 | Small |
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
2. **T2** wake gate: the largest saving, no loss of capability.
3. **T3** model tiers, with a second provider (Gemini Flash-Lite or local) as the fallback when one provider's limit is hit.
4. **T4** cast tiers and the director: the step that lets the Society and Holy Office work (S1-S5) give voice to many families.
5. **T5** and **T6**.
6. **Bake-off** of the cheap tiers in the score sheet (needs the second provider's key).

## 6. Decisions for Daniel

1. ~~The cheap tier?~~ **Decided 2026-12-02: grok-4-1-fast** (non-reasoning), with other tiers compared (table above).
   1b. **Open:** the fallback provider when xAI's limit is hit: Haiku 5.5 or Gemini Flash-Lite (both already wired), DeepSeek Flash, or local. Proposed: whichever wins the bake-off.
2. ~~How many protagonists?~~ **Decided 2026-12-02: three** on the strong model at once.
3. **A spend ceiling** per 100-turn run (today `CEREBRO_BUDGET_USD`, default 2 USD per brain).
