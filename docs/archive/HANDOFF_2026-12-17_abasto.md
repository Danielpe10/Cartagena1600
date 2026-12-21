# Handoff: the fleet's people and the abasto, 2026-12-17

**For:** the next session working on Cartagena 1600's simulation, on any machine. **From:** the session of 16–17 December 2026. **Read first:** this page, then `PLAN_FLEET_WATER_ABASTO_CENSOS.md`, then the journal entries of 2026-12-16 and 2026-12-17 in `ECONOMY_JOURNAL.md`.

## 1. Where the work is

| Pull request | Branch | What | QA | State |
|---|---|---|---|---|
| 95 | `fleet-people` | Plan step 1: the fleet brings 4,000 people with a stake from abroad (E42); a class is promoted on its money per head (E45) | AMBER twice; fixed, or accepted by Daniel (E46, E47) | Merged (00b070f) |
| _this one_ | `abasto-obligado` | Plan step 3: the obligado del abasto, meat first (E44, E48); this handoff | AMBER twice (`docs/archive/reviews/2026-12/2026-12-17_c16-qa_abasto-obligado*.md`); every finding fixed except F7 (left for c16-definitions) | Open; Daniel merges |

The plan's order was 1 → 2 → 3 → 4. Daniel asked for step 3 before step 2, so **steps 2 (water) and 4 (censos) are still to do.**

## 2. The abasto as built

`c1600/systems/abasto.py` (world layer). It holds a book on `sim.abasto`, created lazily, which old saves get on their first turn.

- **The table.** Each staple is one row of `config.ABASTO_GOODS`: its words in a `BID`, its floor and ceiling (shares of the usual price), the duty (a share of the town's usual demand) and the fine. Meat (`cured_meat`) is the only row. A second staple is a new row, not new code. The whole thing is switched by `ABASTO_ON`; when it is off, the runs match `main` turn for turn (QA hashed them).
- **The auction.** The Cabildo cries a staple for `ABASTO_TERM` turns (4). Houses that make the good bid with `BID carne <price>`: the wall's verb, through the same gates. The lowest bid wins; between equal bids, the first one given. If nobody bids, the plaza stays free until the next cry.
- **Under contract** (`prepare` and `offers`, called from `market.py`):
  - The obligado asks no more than his bid; his price is a cap.
  - The town buys his offers first among equal prices (E48). A rival cheaper than his cap sells first, and what it sells comes off his duty.
- **The duty** (`settle`, called from `engine.py` after `fleet_spent`):
  - It is counted on a running balance.
  - A turn more than one duty behind is fined, holder → `governor.treasury`. The money stays in the city, so there is no outside flow.
  - `ABASTO_STRIKES` (3) short turns forfeit the contract and bar the house for `ABASTO_BAR_TURNS` (8) turns.
  - A bankrupt holder's contract ends.
- **Rule-driven houses** bid in `agent_actions.abasto_turn`, through `apply()`. They bid only if they already sell the town the duty (`supplied_by`) and only while the plaza's price is under the ceiling.
- **Agents** see a `BID` example line while a staple they make is cried, and a line for a contract they hold (`bid_lines`, `contract_lines`).

## 3. The evidence (all in git)

- `scriptoutputs/eval_abasto_probes.md`: how the design reached its form, and meat volume and price against `main` over six seeds (1586 start) and four seeds (1600 start). The abasto is neutral for the rule-driven city: meat the town asked for and did not get is 0.193 on `main` against 0.189 here, and the mean price 7.59 against 7.56.
- `scriptoutputs/eval_econ_abasto-obligado.md` against `-off.md` (the same code with `ABASTO_ON=False`): level.
- **Why it is neutral:** 1600 has one maker of meat (Carnicería El Cuchillo), and the contract rarely binds his price. The contract matters once there are rival makers, or agents bidding.

## 4. Open questions for Daniel (plan §4; on E44)

1. One `BID` verb for every auction (not `BID_ABASTO`)?
2. Only makers of the good may bid?
3. The duty at 40% of usual demand, and bounds of 0.75–1.05 of the usual price?

## 5. Next work, in order

1. **Get this pull request merged.** *Merged.*
2. **Step 2, water** (E43, plan §3). Water as a good, the cistern (*aljibe*) as a building, a dry season, water-carriers. Its pay goes to a household stratum, through `ledger`. Water could then become the abasto's second row. *Merged (pull request 100).*
3. **Step 4, censos** (E41, plan §5). A convent lender, loans on a building, the building seized on default; verbs `CENSO` and `REDIMIR`. *Merged (pull requests 101, 102).*
4. **The Fiel Ejecutor and `INSPECT`** (plan §4): the inspecting office, Honra for a catch, Sombra for a bribe. *Merged (pull request 105, 2026-12-18; E54-E58; plan §4, as built).*
5. **Smaller items:**
   - A scripted test with a second maker of a staple (QA); the golden run never reaches that case. *Done on branch `loose-ends` (`tests/core/test_abasto.py`).*
   - The ontology's generator does not list lazy books such as `sim.abasto` and `sim.muralla`, or keys written outside `engine.py` (QA F7; for c16-definitions). *Done on branch `loose-ends`: the generator reads the whole package.*
   - A meat guild could put the obligado under its floor with no breach recorded. No meat guild can form in 1600; noted in the QA review. *Ruled 2026-12-18 (E59): the contract wins and it is no breach; a test keeps it.*

## 6. How to work here (the standing rules)

- **Read before writing.** `CLAUDE.md`, then the journal's last entries. Every change to the economy gets a journal entry with a scorecard before and after: `python tools/econ_scorecard.py --label <name> --write`. A clean baseline is the same branch with the new switch off (`--set X=False`).
- **Money.** Every peso goes through `ledger`. Probes check, every turn, that `money_stock()`'s change less `ledger.net_outside` is 0.
- **Tests run in Docker:** image `cartagena-game:latest` (Python 3.12), with the worktree mounted writable. One laptop's Python is 3.9 with no pytest. The quick suite takes about 20 minutes on a quiet machine and over an hour when scorecards run beside it.
- **Golden and ontology.** A deliberate change to the golden run needs `python tools/golden.py --update "why"`. A new module needs `python tools/build_ontology.py`.
- **Review and merge.** `c16-qa` reviews every simulation branch before its pull request. Work reaches `main` only by pull request.
- **Parallel sessions.** Other sessions share the repository: never touch their branches, worktrees, containers or the server on port 5000.

## 7. Traps met this time

- **The sim is chaotic.** One seed can show a large effect that is only a different path. Judge over six seeds.
- **The fixed contract price backfired.** Pinning the obligado's ask to his bid made the town go short, and a butcher who could not supply took contracts and was fined out of his livestock money. Both are in the probes file; read it before changing the abasto.
- **`git checkout <file>` discards uncommitted edits too.** Commit before a mutation test, or restore from a copy.
