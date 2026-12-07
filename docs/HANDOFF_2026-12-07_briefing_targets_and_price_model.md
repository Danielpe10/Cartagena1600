# Handoff, 2026-12-07: briefing targets, the local-model evaluation, and the price model question

**Written for:** the next session. Read this first, then the two score sheets named under "Evidence".

## Where the work stopped

Daniel's ruling at the end of the session: stop tuning the model's briefing and take a step back. The price model and the demand side, the basis of the game's economy, need a proper look before more agent work. That review has **not been started**. Nothing below is a finding about the price model; it is the evidence that led to the question.

## Branch

`briefing-targets`, cut from `main` at `4b2d37c`. **Local only: not pushed, no pull request.** Opening one needs Daniel's say.

| Commit | What |
|---|---|
| `9a63a5b` | Shared typed orders: with no cast, each speaker is shown, and can write, only its own orders |
| `a00ea89` | Rule bidder sends no bid the gates must refuse (177 refused before, 0 after; outcomes identical in six runs) |
| `ade66d6` | Shared briefing: blanks where a number is chosen; the list starts elsewhere each turn |
| `fbfe4ab` | Candidate lists capped (`BRIEFING_MAX_NAMES`), long examples blanked, tests against the real order reader |
| `5add64b` | Local answers get 1400 tokens (`LOCAL_MAX_TOKENS`, env `CEREBRO_LOCAL_MAX_TOKENS`); the books say when the price has moved the same way several times running (`STREAK_SHOWN`, env `CEREBRO_STREAK`, 0 hides it); stat `answers_cut_short` |
| this commit | The four score sheets and this handoff |

Review state: Tomas (c16-qa) reviewed up to `fbfe4ab` and called it fit to open. **`5add64b` has not been reviewed.** The full test suite was last run before the final test fix (449 pass, 1 fail in `tests/test_local_provider.py`); after the fix only the two affected files were rerun (29 pass). Run the whole suite before any pull request.

Left open from Tomas's notes:

- The step lock is held about 0.6 s per cast house when a cast runs in the server.
- `rule_bids` has no test for the bid floor.
- The Governor's "at most N acts" line would be misplaced if he were ever not speak-only.
- ruff has not been run locally.

## What was measured

Tool: `tools/agent_eval.py --provider local` (Llama 3.1 8B Q4_K_M under llama.cpp, port 8090). Cast: Casa Aguirre, Compañía de Algodón, El Gobernador. 30 turns. "Worth vs rules" is the house's final worth against the same house under rules on the same seed. One run takes 20 to 26 minutes on the laptop.

Long runs, seed 1700, 1586 start (model orders refused): 45% on `main`, then 0.8% and 3.7% on this branch.

Evaluation passes:

| Pass | Setup | Casa Aguirre | Compañía de Algodón | Unreadable answers |
|---|---|---|---|---|
| 1 | seeds 1700, 7; 700 tokens | +20.7, −15.9 | −9.7, −6.6 | 24 of 164 |
| 2 | seeds 1700, 7, 42; 700 tokens | +53.6, +56.9, −11.3 | +30.1, +35.2, +4.4 | 32 of 208 |
| A | seed 1700 × 4; 1400 tokens; streak line off | −28.5, −19.3, +36.4, +84.1 (mean +18.2, sd 52.5) | −65.8, +9.7, −5.9, −21.3 (mean −20.8, sd 32.5) | 14 of 367 |
| B | seed 1700 × 4; 1400 tokens; streak line on | +25.3, +31.2, +38.6, +19.8 (mean +28.7, sd 8.1) | −6.6, −10.0, −10.8, −33.5 (mean −15.2, sd 12.3) | 3 of 353 |

What this supports:

1. **The 700-token cut-off was real and is fixed.** A probe found 4 of 19 schema answers ended `finish_reason=length`; complete answers ran 350 to 690 tokens. Unreadable answers fell from 15% to 1–4%.
2. **Run-to-run noise is very large.** Four identical runs of one seed spread over more than 100 points. Single runs say nothing; passes 1 and 2 should not be read as results.
3. **The model repeats one move.** It locks into a run of PRICE cuts or PRICE rises (direction varies by run). Telling it so in the books did not stop it: Aguirre's longest same-move run fell from 10.5 to 7.0 decisions, Algodón's rose from 11.2 to 15.5 (worst 25).
4. **The streak line may steady outcomes** (Aguirre's sd 52.5 → 8.1) but four repeats a side cannot settle it.
5. **Compañía de Algodón lost to its rule-driven self in seven of the eight A and B runs.**

Not measured: any xAI model (no key was available; the eval caps spend at 0.75 USD a run by default). Rerun 2 of the long run was taken at `ade66d6`, before the STOCK blank fix.

## The open question: the price model and demand

Why it came up: PRICE is by far the model's most used verb (about 80 to 160 a house over four runs), outcomes swing wildly on it, and a house that only moves its price can beat or lose to the rules by tens of points. Whether that reflects a sound market or a fragile one is unknown.

Where the code lives, as a starting map (not yet read for this purpose):

- `c1600/systems/market.py`: `_nudge_price`, `_universal_price_nudge`, `_fill_consumer_demand`, `_update_prices`, `_clamp_price`.
- `c1600/systems/town.py`: `consumer_demand` and its `elastic_qty`, `_apply_food_substitution`, `update_happiness`.
- `c1600/orders/player_gates.py`: `price` and `_clamp_price` (what a house may set).
- `c1600/orders/agent_actions.py`: `_price_bounds`, `_market_price` (what the model is shown).
- `c1600/systems/gremios.py`: `shares` (how a guild splits demand).
- Earlier reviews: `docs/ECON_REVIEW_FINDINGS_2026-12-01.md`, `docs/WORKSTREAM_ECONOMY_REVIEW.md`, `docs/TOKEN_ECONOMY.md`.

Questions worth answering first:

- How does a house's own posted price turn into its share of sales, and how steep is that?
- What does a 10% cut or rise do to takings for a house in a guild, and outside one?
- Do the rule-driven houses price well, or is "worth vs rules" a weak yardstick?
- Where does money pile up, and what can a house do with it? (Also open: more agent verbs.)

Suggested crew: Walter (c16-tracer) to trace one sale from posted price to takings; Danilo (c16-definitions) for what "price", "demand" and "worth" mean in each place; Bruno (c16-bridge) if two figures disagree.

## Evidence

Committed in `scriptoutputs/`:

- `eval_20261207_030222` (pass 1), `eval_20261207_080848` (pass 2), `eval_20261207_100151` (A), `eval_20261207_113240` (B); each as `.md` and `.json`.

Local only (git-ignored, on the laptop that ran them): run records under `logs/runs/` (`20261206_225848_s1700_1586` on `main`; `20261207_002051_s1700_1586` and `20261207_012700_s1700_1586` on this branch) and probes in `_crew_scratch/`.

## To rerun the comparison

```
python tools/agent_eval.py --provider local --seeds 1700 --repeats 4 --turns 30 --label "<what changed>" --compare scriptoutputs/eval_20261207_113240.json
```

The local model must be listening on port 8090 first (see `docs/DOCKER.md` and the runner, Rafa). Allow about an hour and a half for four repeats.
