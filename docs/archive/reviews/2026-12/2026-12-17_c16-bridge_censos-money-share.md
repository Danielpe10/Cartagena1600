# c16-bridge — the houses' share of the money, censos off 0.807 against on 0.799 — 2026-12-17
**Status:** GREEN — both figures reproduce to the digit on every seed. The fall is the convent's fund sitting in the denominator, plus a remainder that is inside the seeds' spread. Neither side is wrong: what is open is how to define the measure, and that is Daniel's call.
**Level:** 3 (a bridge of a simulation figure; asked: none named). **Round:** 1 on this topic. **Took:** about 10 min of runs and reading (19:41 to 19:51).
**Looked at:** commit 185a7ee on `censos` (worktree `c16-censos`); working tree clean except one untracked note by another agent (see "State I left") and this note.

## Bottom line
- The scorecard divides the 43 houses' gold by `money_stock`, read once at the end of turn 200 of each seed, and averages the six ratios. With censos on, `money_stock` also holds the convent's fund. That fund is founded with the world at 3,000 (`engine.py:620`, `config.CENSO_FUND_START`) and stands at 727 to 2,263 at turn 200 (mean 1,776).
- Taking the fund out of the denominator explains **−0.0049 of the −0.0079 fall (63%)**. What is left, **−0.0029**, has a paired standard error of 0.0044 (t ≈ −0.7), so it is inside the seeds' spread, and it changes sign from one turn to another between turns 100 and 200.
- Another way to cut it: a world with censos on in which nobody borrows (`CENSO_RULE_MAX_OPEN=0`) has the off world's house gold and the off world's money, to 1e-11 on every turn. That world shows a share of 0.7990, a fall of −0.0083 (SE 0.0004). So founding the 3,000 alone accounts for **105%** of the fall. Lending and the different play that follows give back +0.0004.
- Whether the fund belongs in "the city's money" for this measure is Daniel's call (see Asks).

## What I ran
- Interpreter: the one the caller named, with `PYTHONUTF8=1`. Rule city `cartagena_1600`, `START_1586_THIRDS=True`, 200 turns, seeds 1700, 42, 7, 11, 99, 123. Each run was in its own process inside `golden.clean_room`, as `tools/econ_scorecard.py:36-48` does.
- I ran three modes: **on** (the defaults); **off** (`CENSOS_ON=False`); and **nolend** (`CENSO_RULE_MAX_OPEN=0`: the fund is founded and no rule house ever borrows).
- Each turn I recorded, from the live engine:
  - `money_stock()` and each of its parts (`engine.py:958-963`): houses, agents without buildings, treasury, housing fund, strata, pending pay, fund;
  - the houses' gold, as the scorecard sums it;
  - the fund, the principal still owed on open censos, and arrears;
  - unexplained money.
- Eighteen runs, about one minute in parallel. Every run's parts summed to `money_stock()`. The log's rounded `money_stock` was within 0.005 of the live figure. Unexplained money was 0.0 on every turn.
- **Reproduced:** on 0.778 / 0.938 / 0.726 / 0.778 / 0.795 / 0.782 and off 0.791 / 0.952 / 0.736 / 0.791 / 0.803 / 0.769, the same as `scriptoutputs/eval_econ_censos.md` and `eval_econ_censos-off.md` (written at 715d78a). The changes from 715d78a to 185a7ee in `c1600/` touch the briefing and name two literals (`CENSO_BID_STEP` = 1.0, which was 1.0 before). No figure moved.

## Q1: how the scorecard computes the share (read, and confirmed by reproducing it)
- **Numerator:** `tools/econ_scorecard.py:80,84`, the sum of `a.gold` over agents with a `buildings` attribute. That is the 43 `Casa` of the 1586 world, bankrupt houses and houses left with no building included. The merchants (no `buildings`, about 3,460 on seed 1700) are left out. Live value, not rounded.
- **Denominator:** `:83`, `log["flows"]["money_stock"]` of the last turn, which is `round(self.money_stock(), 2)` at `c1600/sim/engine.py:2899`, the last thing the turn does. `money_stock` (`engine.py:955-963`) has included `self.censos.fund` since this branch (`:963`).
- **When:** one moment only, the end of the last turn (200). There is no averaging over turns.
- **Across seeds:** `:92` rounds each seed's ratio to 3 places. `:98` and `:115` print the mean of the six rounded ratios: a mean of ratios, not a ratio of sums.

## Bridge (means of six seeds, end of turn 200; per-seed values from the runs above)
Cut A, the one asked for: the fund taken out of the on world's denominator.

| Step | Amount | Running | Evidence |
|---|---|---|---|
| Censos off, as published | — | 0.80722 (0.807) | reproduced on each seed |
| What censos change apart from the fund: borrowing, seizures, remates, different failures | −0.00291 | 0.80431 | on's houses ÷ (on's money − fund). Per seed −0.0078, −0.0082, −0.0053, −0.0115, −0.0031, +0.0184; sd 0.0108, SE 0.0044 |
| The fund in the denominator (727 to 2,263 at turn 200) | −0.00494 | 0.79937 | per seed −0.0053, −0.0067, −0.0045, −0.0019, −0.0049, −0.0063; SE 0.0007 |
| Censos on, as published | — | 0.79937 (0.799) | residual **0.00000** |

Cut B: a counterfactual with nothing lent.

| Step | Amount | Running | Evidence |
|---|---|---|---|
| Censos off | — | 0.80722 | |
| The 3,000 founded, never lent (nolend) | −0.00827 | 0.79896 | houses' gold equal to off on every turn (largest gap 0.0), money − fund equal to off (largest gap 3e-11); per seed −0.0072 to −0.0096 |
| The convent lends, and the world plays on | +0.00041 | 0.79937 | on − nolend |
| Censos on | — | 0.79937 | residual **0.00000** |

**The convent's lent money.** Principal still owed at turn 200 is 737 to 2,273 (mean 1,205). Fund plus principal is 3,000, or 2,942 on seeds 1700 and 99, where one remate each sold at 117 against 175 owed.
- Houses' gold net of that principal, over money less the fund: 0.80014 (−0.0071 against off, SE 0.0046).
- The convent's whole stake taken from both sides, (houses − principal) ÷ (money − fund − principal): 0.80344 (−0.0038, SE 0.0045).
- Neither remainder is outside the spread.

**Where the sides part.** Turn 0, at world construction, before any phase: `engine.py:620` founds the book with 3,000 when `CENSOS_ON`. With the same houses' gold (59,138 total stock off, 62,138 on, seed 1700), the share starts lower. The houses' gold first differs at the first censo, which falls on turn 46 to 88 depending on the seed. It happens in the credit step: `_credit_step` → `agent_actions.censo_collect` → `rule_house_censos` → `CensoBook.take` (`censos.py:210-211`, fund to the house).

**It is not a single-turn accident.** Mean gap, fund term and remainder (SE), turn by turn:

| Turn | Gap | Fund term | Remainder (SE) |
|---|---|---|---|
| 25 | −0.031 | −0.031 | 0 (no censo yet) |
| 50 | −0.024 | −0.024 | +0.0004 (0.0002) |
| 100 | −0.017 | −0.013 | −0.0044 (0.0052) |
| 125 | −0.003 | −0.010 | +0.0064 (0.0059) |
| 150 | −0.005 | −0.008 | +0.0024 (0.0035) |
| 175 | −0.004 | −0.005 | +0.0019 (0.0051) |
| 200 | −0.008 | −0.005 | −0.0029 (0.0044) |

The fund term shrinks as the stock grows: 3,000 is 4.8% of the stock at turn 0 and about 1% at turn 200. The remainder changes sign and never exceeds about 1.1 SE.

## Findings
**B1 (definition, run): "the city's money" in the scorecard now holds a fund that is neither a house, a household nor the Crown.**
- Where: `tools/econ_scorecard.py:83-84,92` against `engine.py:963`.
- Effect: in every world with censos on, the measure loses the fund's share of the stock. That is 0.008 at turn 200 if nothing is lent, and more early in a run (0.031 at turn 25).
- No figure is wrong. The off 0.807 and the on 0.799 are each correct under the scorecard's definition, and the journal's table (`docs/core/ECONOMY_JOURNAL.md:739`) quotes them correctly.
- What a reader is not told: the 0.008 fall is the fund, not less circulation.
- Direction: Daniel's call (Asks). If the definition stays, one line under the journal's table would say so.

**B2 (small, read): the fund's range in the QA note's hand-off.**
- `docs/archive/reviews/2026-12/2026-12-17_c16-qa_censos.md:146` gives "about 1,800 to 3,000". At turn 200 the fund is 727 to 2,263 (seed 11 lends out 2,273). The hypothesis holds anyway.

## Checked and sound
- Both scorecards reproduce on today's head.
- Money stock = the sum of its parts on every turn of the 18 runs.
- Unexplained money 0.0.
- The nolend world is identical to the off world apart from the fund. That confirms the fund, while it sits idle, touches nothing else, which is claim 2 seen from the other side.

## Not checked
- The 1600 start and other scenarios. The question was about the 1586 six-seed scorecard.
- More seeds to narrow the remainder's error. The remainder's sign changes from turn to turn, so six seeds give no reason to suspect an effect.

## Asks
- How should the scorecard's "houses' share of the city's money" treat the convent's fund? These are the options, with what each gives on today's six seeds (on against off 0.807):
  - **(a)** Keep it in the denominator, as money in the city that the houses do not hold (as the treasury is): 0.799.
  - **(b)** Leave it out of the denominator, the money stock less the fund: 0.804.
  - **(c)** Take the convent's whole stake from both sides, the fund from the money and the principal from the houses: 0.803.
  - **(d)** Keep (a) and add a row or a note for the fund, as review §10's table splits merchants, households and the treasury.

## Next
- Next: Danilo - "the city's money" and `money_stock`: since `censos`, it holds the convent's fund (`engine.py:963`). The scorecard (`econ_scorecard.py:83`), its docstring (`:15`) and the journal use it as "money in the city". Say whether the fund is in that word, so that the share does not change meaning when the switch does.

## State I left
- `_crew_scratch/bruno/` (two scripts, a runner, 18 run records) was deleted at the end.
- My runs wrote nothing to `logs/`: `clean_room` sends decisions to `os.devnull`, and no brain was built. No file under `logs/` is newer than my first script.
- Others' files seen and left:
  - `docs/archive/reviews/2026-12/2026-12-17_c16-tracer_censos-seized-building.md` (untracked, Walter's);
  - `logs/_probe_*.txt`, `logs/_test_runs`, `logs/decisions.jsonl`, `logs/pr_censos_body.md`.

## About my brief
- The brief says to bisect by turn and then by phase. Here the sides part at world construction, turn 0, before any phase, so there was no line to trace. Saying "turn 0 is a possible answer" would save a reader the search.
- A counterfactual switch that keeps the definition and removes the behaviour (here `CENSO_RULE_MAX_OPEN=0`) closed the bridge exactly and more cheaply than a line tracer. That approach could be named in the brief.
