# Handoff — the economy, 2026-12-10

**For:** the next session working on Cartagena 1600's economy · **From:** the session of 9–10 December 2026 · **Read first:** this page, then the last entries of `docs/core/ECONOMY_JOURNAL.md`

## 1. Where the work is

Three pull requests are stacked. All are pushed, pass the tests and can merge cleanly. **Merge them in order: #58, then #59, then #60.** After #58 merges, change #59's base to `main`, and likewise #60 after #59.

| PR | Branch (head) | Base | What | QA |
|---|---|---|---|---|
| [#58](https://github.com/Danielpe10/cartagena1600/pull/58) | `economy-demand-review` (22d75db) | `main` | Substitution that works (`config.SUBSTITUTES`); staple works at 1.5 a hand (`STAPLE_LABOUR_MULT`); `docs/archive/ECONOMY_REVIEW_2026-12-09.md`; `tools/staples_probe.py` | AMBER twice, all findings fixed (`docs/archive/reviews/2026-12/2026-12-09_c16-qa_economy-demand-review*.md`) |
| [#59](https://github.com/Danielpe10/cartagena1600/pull/59) | `class-purses` (bdbbdda) | `economy-demand-review` | Each class buys from its own purse (E39); `docs/core/ECONOMY_JOURNAL.md`; `tools/econ_scorecard.py`; three scorecards in `scriptoutputs/eval_econ_*.md` | AMBER; six of seven fixed, finding 4 open (`docs/archive/reviews/2026-12/2026-12-09_c16-qa_class-purses.md`) |
| [#60](https://github.com/Danielpe10/cartagena1600/pull/60) | `needs-scope` (this page) | `class-purses` | Docs only: `docs/core/NEEDS_DESIGN.md` (E40), rulings E38 and E40, this handoff | Not reviewed (docs only) |

`main` is still at b47e923. The other open PRs (#57 run review, #56 ransom, #53 prologue, #44, #38) are not part of this work. #57 holds `docs/archive/RUN_REVIEW_2026-12-08.md`, the review of the 100-turn live run that started this work.

The summary document for Daniel is [Cartagena 1600 — The economic simulation](https://claude.ai/artifact/E198gBDVRzGhjR1SjndPt7), a Claude doc. It covers standing, work done, what is needed, the plan, and the comparison with Virtonomics, Victoria 3, Patrician, Anno and EVE. Keep it in step if the figures change.

## 2. The standing rules (Daniel, 9 Dec)

- **The economic simulation is the base of the game; every change needs evidence.**
  - Read the journal's last entries before changing the economy.
  - Write an entry for each change, with a scorecard before and after: `python tools/econ_scorecard.py --label <name> --write`. That is six seeds × 200 turns, about 4 minutes on two cores, written to `scriptoutputs/eval_econ_<name>.md`, which is kept in git.
  - Every figure must come from a run.
- `c16-qa` reviews every simulation branch before its PR (`CLAUDE.md`). QA has found real problems three times this week: hand it the claims and let it try to break them.
- New switches stay off-able. Today's: `CLASS_PURSES`, `SUBST_DEPTH`, `SUBST_AFTER_ALL`, `STAPLE_LABOUR_MULT`. Check that "off" gives the previous build's run exactly: QA hashes the turn log.
- Probes run inside `golden.clean_room()`, so that runs neither write to `logs/decisions.jsonl` nor pick up an agent cast.

## 3. Where the economy stands (scorecards, six seeds × 200 turns, `cartagena_1600`, 1586 start)

| | `main` | #58 | #59 class purses |
|---|---|---|---|
| Houses failed (all six runs) | 25 | 31 | 18 |
| Contentment from turn 50 | 0.687 | 0.775 | 0.701 (stricter measure) |
| Households' spending ÷ what they ask (target 0.6) | 0.34 | 0.32 | 0.33 |
| Hands ÷ room (target 0.6) | 0.46 | 0.44 | 0.47 |
| Bread / fresh fish basket | 0.33 / 0.54 | 0.44 / 0.88 | 0.46 / 0.83 |
| Unexplained money | 0 | 0 | 0 |

A lone baker at 3.5× base still makes about 67,000 pesos in 100 turns, against about 8,000 by its rules. Bread is inelastic and nobody can enter the trade. Supply, not demand, is the limit. The full analysis is in `ECONOMY_REVIEW_2026-12-09.md`.

## 4. Rulings this week (`docs/project/DECISIONS.md`)

- **E37.** Substitution for every good that has one; the staple works more productive.
- **E38, licences.**
  - One licence per building or shop. It costs the same as building the business, paid to the Governor's treasury.
  - It needs good relation with the Governor, meaning gifts (`politics.favour`).
  - It comes first of the three grants (before the obligado del abasto and the encomienda).
  - The Governor can revoke a licence; the building then passes to the Crown.
  - The player pays the same as a house.
  - **Open:** is the estanco (an exclusive licence) in the first build?
- **E39.** Each class buys from its own purse.
- **E40.** Demand rebuilt as needs satisfied by goods (Victoria 3). Scoped in `NEEDS_DESIGN.md`, not built.

## 5. Next work, in order

1. **Get #58 → #59 → #60 merged.** Daniel merges, or asks you to.
2. **Licences and new businesses (E38).** Rulings are in, except the estanco: build without it unless Daniel says otherwise.
   - **The verb.** A `FOUND <building kind> <good>` order in `c1600/orders/agent_actions.VERBS` and `studio/ontology.json` `order_verbs`. Read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding a verb (`CLAUDE.md`).
   - **The same gate for everyone.** The player and rule houses pass it too.
   - **Cost.** The building's work at `player.new_building_work_cost`, plus a licence fee of the same amount to the Real Caja, as a named ledger flow.
   - **Grant.** The Governor grants only to houses in his favour. A rule Governor uses a favour threshold: `GOV_RULE_FAVOUR_LICENCE` already exists (60). A model Governor decides.
   - **What exists.** `Casa.licenses` and `has_license`, and the Governor's `GRANT` and `REVOKE` (`c1600/systems/politics.py`).
   - **Revocation.** The building passes to the Crown. Design what the Crown does with it: sits idle, or is re-granted.
   - **Rule houses.** They ask for a licence when a trade's margin is fat and its demand unmet. Bread is the test case: `tools/staples_probe.py --baker 3.5` and the scorecard.
   - **Watch for.** Money conservation, the golden run, and saves and loads (add any new module state to `worldstate._collect_module_state`).
3. **Needs (E40).** Wait for Daniel's answers to `NEEDS_DESIGN.md` §7, then N1: calibrate the needs to today's spending within 5%, behind `config.NEEDS_DEMAND`.
4. **Then:** the Cabildo's tasa on staples, moved by rule houses; the obligado del abasto; grain; staples by sea; investment of idle profit; the construction makers' failures (12 of the 18).

## 6. Open, not yet traced

- **The middle class's money sits idle under class purses** (QA finding 4 on #59). Its purse peaks at 7,000 to 28,000 between turns 30 and 150. The goods it wants are short. Supply should cure it; confirm with N4 of the needs work or after licences.
- **Two export merchants fail before turn 100 with class purses:** La Casa Flamenca (seeds 42 and 7) and El Armador Criollo (seed 123). Suggested for Bruno (`c16-bridge`): seed 42, turns 10 to 80, purses on against off.
- **Clothing demand swings from 9 to 61 a turn** in the guild test's run, on both the pooled purse and the class purses.
- **A guild cap reckoned on full want instead of what the classes can pay** has no test (QA #59, finding 2).
- **The estanco question** (E38).

## 7. Asked by Daniel and waiting on his laptop

On 9 December Daniel asked to see the agents' behaviour across the 100-turn live run of 8 December: actions, plans, wants and ledgers, turn by turn. The run's folder is only on his laptop (`logs/runs/20261208_194433_s1700_1586/`), and the laptop was not reachable from the cloud session. When the laptop is connected, build that as a Data dashboard artifact from the run folder.

## 8. How to start

```bash
git clone https://github.com/Danielpe10/cartagena1600 && cd cartagena1600
git switch needs-scope                       # the top of the stack: everything above
python -m pytest -q                          # 535 tests, about 5 minutes
python tools/golden.py                       # no change expected
python tools/econ_scorecard.py --seeds 1700,42 --turns 60   # a quick look
```
