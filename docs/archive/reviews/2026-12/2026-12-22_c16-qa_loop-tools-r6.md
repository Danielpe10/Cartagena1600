# c16-qa — the agent loop's L1, the tools, fifth re-check: a probe is any order naming another house anywhere (draft PR #170) — 2026-12-22
**Status:** AMBER. Reading the roster of house names from the books closes the field-by-field holes of rounds 4 and 5. But it fails open: a Desk whose books have no row at or before its turn has an empty roster and counts nothing. There, 15 free checks found Obraje de Getsemaní's cash to within 2 pesos. The stated argument ("the gates can act only on a house the order names") is also false for four verbs, though none of them gives a figure.
**Round 6.** The approach changed after round 5's ask, from field-by-field to the whole class of names. What is left needs no new approach: the count should fail closed, and the statement needs correcting.
**Level:** 3 (asked: 3). The change itself touches `c1600/brain` only (level 2); kept at 3 as asked. **Round:** 6 on this topic. **Took:** about 16 min of commands (08:33 to 08:49), the suites in the background.
**Looked at:** commit e3b240d on `loop-tools` and 47b76e9 on `loop-providers` (the merge of it); both working trees clean.

## Bottom line
Every way I tried to name a house in a field the old counts missed is now counted. No order I built makes the gates act on a house that has a row in the books and is still not counted. What is left:
- **Empty roster** (finding 1): the count trusts the books to list the houses in play. When they list none, every order is free, and that one gives a figure. Fix: when the roster is empty, count every name that is not the house's own or the Governor's. That repair passes all 18 tests.
- **Four verbs reach houses they do not name** (finding 2): BRIBE, BID, AYE/NAY and JOIN. They cost nothing and give no figure, so the docstring and the design note should say so rather than claim the count "cannot miss one".

## What I ran
The interpreter the caller named; `PYTHONUTF8=1`; decisions sent to nowhere (`clean_room`); probes in `_crew_scratch/tomas/`; a fresh `--basetemp` subfolder for each pytest run.
- Gate: `tools/build_ontology.py --check` up to date. `tools/golden.py` "golden run unchanged". Lint not run (no ruff here). `tools/test_fast.py --all` (Docker, 182 s): 1243 passed, 4 skipped, 1 failed, the same git test as rounds 2 to 5 (the container has no git).
- Test files in reverse order, one process (7 min 56 s): 1147 passed, 42 skipped, 6 failed, all for want of Flask (the same six as rounds 4 and 5; they passed in the container). `test_loop_tools.py` alone: 18 passed.
- `r1` (`cartagena_1600` seed 1700, `default` seed 42, 30 turns each):
  - houses that joined after turn 1, or are in the city but never in `house_turn`;
  - a Desk at turn 0, and a Desk on an empty store, each searching a rival's cash with BORROW checks at room 0.
- `r2` (`cartagena_1600` seed 1700):
  - "effect alone": four houses whose input has one other maker, each projecting `STOCK` of that input at levels 1 to 1000, naming no house;
  - 100 turns, looking for houses that join or fail.
- Read, against the gates: every place a gate finds a house (`_canon` is the one resolver for `to`, `house`, `son_of`, `about`; DENY's petition lookup is the Governor's); every verb that takes a number or an obra.
- Tests tested: 8 defects put back on `test_loop_tools.py`, one at a time, plus the repair this note suggests.

## Round 5's findings
| # | Now | How I know |
|---|---|---|
| 1 | **Fixed** | GIFT with `to` the Governor and `house` a rival, DENOUNCE with `to` itself, and MARRY with `son_of` a rival all count. The round-5 count put back (`to`, then `house`) fails the test (run) |
| 2 | **Fixed** | `project`'s hook raising gives the look back; the refund removed fails `test_a_check_or_projection_that_fails_spends_no_look` (run) |

## Findings
Ranked by what they give, as asked.

**1. Gives a figure: with no roster, the count fails open** (run).
- **Where:** `loop_tools.py:96-99`, `_others()`, reads the houses at the books' last turn at or before the Desk's turn. When there is none (`last` is None, so turn 0), the roster is empty, and `probes_in` counts only ACCEPT and REJECT.
- **Repro (`r1`):**
  1. Build `Desk(me, 0, books, hooks...)`, or a Desk on a fresh `Books(":memory:")`.
  2. Set `probe_room = 0`.
  3. Bisect `check` with `OFFER Obraje de Getsemaní BORROW n`.
- **Result:**
  - `cartagena_1600`: cash 2,353.28, found between 2,351.9 and 2,353.9 in 15 checks, every one answered, `probes` 0.
  - `default`: cash 2,667.65, found between 2,667.2 and 2,669.3 in 15 checks, again with `probes` 0.
- **When it happens:**
  - a Desk woken before the play's first turn is written;
  - a store that failed to open or attach;
  - a host that hands the Desk the wrong play's store.
- **When it does not:** the turn's write that fails because another writer holds the file still leaves the last written turn's roster.
- **The same gap, smaller (read):** a house that joins the city after the Desk's turn is not in its roster, while `_canon` finds it in `sim.agents`. This matters where the city has moved on since the Desk was woken (A31 (8): a loop's answer may land at the next step). Houses can join mid-run three ways:
  - houses the Governor founds with a subsidy (`engine.py:1705`);
  - the cistern houses (`agua.py:281`);
  - a player's building houses (`engine.py:914`).

  None joined in 100 turns of `cartagena_1600` seed 1700 or in 30 of `default` seed 42 (one house, La Casa Flamenca, failed).
- **Breaks:** A32 (2), and A32 (1) by the round-3 search.
- **Direction:** fail closed. With an empty roster, count any name that is not the house's own or "El Gobernador". That repair, put in place in memory, passes all 18 tests. Better, take the roster from the city the hooks act on (the hook can list `sim.agents`), so it cannot lag the gates.

**2. Reaches a house without naming it; no figure, nothing charged** (read). These verbs act on or with a house that is not named in the order:
- **BRIBE:** the officer is taken from the acta. The rule officer answers by his traits and the fine (`agent_actions.py:2425-2432`), not his books.
- **BID:** the gate's answer cries the lowest or best bid so far, which is another house's bid. That cry is public by the auction's design (`muralla.py:217-223`, `abasto.py:158-161`, `censos.py:264-270`). On the copy, the rule bidders' bids come from the copy's own generator, so a projection does not show their real bids. Whether they bid at all depends on their cash against a cover, pooled across all bidders.
- **AYE and NAY:** they reach a motion's subject (a NOMINATE).
- **JOIN:** it reaches the members of a gremio.

ACCEPT and REJECT, which also name no house, are counted already.

So the docstring at `loop_tools.py:55-57` and the design note (`AGENT_LOOP_DESIGN.md:187`) are false: "the gates can act only on a house the order names ... this count cannot miss one". Direction: say that these four reach a house unnamed and are left free because none gives a figure (or charge them, if Daniel prefers).

**3. Two folds are not tested** (run).
- **Collapsing spaces:** the count passes all 18 tests without it. Round 5's case now uses a Desk for "Compañía de Algodón", a house not in play (`test_loop_tools.py:289`). Its line holds whatever the fold does, since that name is in no roster.
- **Lists:** a count that skips lists (claims, a name given in a list) also passes all 18.

Neither defect frees a figure today: `_canon` does not collapse spaces either, and no gate acts on a house through a list. Direction: test the fold with the Desk's own house in play written with doubled spaces, and a claim naming a rival inside a letter to the Governor.

## Acknowledged
- K4: `_PROJ` and the flags are process state. The new `_roster` lives on the Desk, one per decision.

## Checked and sound
- **The class argument holds wherever the roster exists:**
  - `_canon` is the only resolver for `to`, `house`, `son_of` and `about`, and `_plain` folds at least as loosely as it does (it also collapses spaces).
  - `_texts` reaches every value at any depth.
  - The Governor and "El Cabildo" have no `house_turn` row, so they never count.
  - A player's `PlayerCasa` (`engine.player`) is not in `sim.agents`, so no gate can reach it by name.
  - A failed house's name is still in the city; the gates that reach it check `_alive`, except DEMAND, whose case needs a debt.
  - No roster has two houses that fold to one name (round 5).
- **Effect alone (`r2`):** projecting `STOCK` of an input with one other maker gave no stock figure. Panadería La Hogaza buying flour, whose sole maker Molino del Río held 47.6, shows -227.9 at levels 100 and 1,000, about 74 units at the market price: more than the maker held, and capped by the buyer's own limits. Rancho del Norte (156.6 livestock), Carnicería El Cuchillo (3.1 cured meat) and Pesquera del Caribe (2.3 fresh fish) gave the same picture. The plaza's sales are public in the `market` tool. I found no channel that names a house's books through an order's effect alone. That is not a proof.
- Golden unchanged; no `config`, verb, `engine.run_turn`, `play_server.py` or `build_html` change. `logs/decisions.jsonl` had 4,098 lines before and after.

## Not checked
- Lint (no ruff here). The six Flask tests here (they passed in the container).
- A house founded after the Desk's turn, live: no city I ran founded one (read only).
- L2's tests on 47b76e9: not re-run. The merge brings only L1's change, and round 5's defects there fail as they should.

## Asks
- Should BRIBE, BID, AYE/NAY and JOIN, which reach houses they do not name and give no figure, stay free (my reading of A32: no figure, no charge) or cost a look?
- From round 4, still open: does a Governor with a Desk pay a look for an order on a house?

## Next
- Next: Sofia - finding 1: how L3's host builds the Desk at a play's first turn and after a failed store, before the loop reaches a model.

## State I left
- `_crew_scratch/tomas/` deleted (`r1.py`, `r2.py`, the plugins `qa_defect.py` and `qa_reverse.py`). `_crew_scratch/` itself left.
- My pytest folders (`<Projects>\_pytest_tmp\qa_r6_*`) deleted. Others there (`l1`, `l2`, `l3a` to `l3c`, `l3cases`, `lp1` to `lp4`, `lt1` to `lt6`) were seen and left.
- No test container left running at the end: the two that round 5 listed have gone too. `logs/decisions.jsonl` unchanged at 4,098 lines.
- Both branches checked out as found; nothing committed. This note is untracked.

## About my brief
- The brief asks for findings "most serious first". This round the caller asked for a ranking by whether a finding gives a figure, which is the same order here. A line in the brief saying that a figure given outranks a look lost would settle it for the guardrail reviews.
