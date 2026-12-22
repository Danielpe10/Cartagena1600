# Intel and lies — spying, sold reports, claims that may be false

**Status:** module built and tested (`c1600/systems/intel.py`, `tests/core/test_intel.py`, 16 tests). **Wired** into the engine, verbs, briefing, relations and chronicle (applied 2026-12-02; `tests/core/test_intel_wired.py`). The patch it was delivered as is no longer needed.
**Part of:** Line B, piece **B10** in `docs/agents/AGENTS_AND_WORLD.md` · **Builds on:** the letters (`c1600/systems/messages.py`) and the relationship ledger (`c1600/systems/relations.py`).

## 1. The idea in one paragraph

Letters already let agents trade, form guilds and break them. What they cannot yet do is *know* anything about each other that the market does not show, or *say* anything the engine could check. This adds both. A house can pay to have another house's books looked into (**SPY**), can state a fact about a house (**CLAIM**), and can sell a fact for pesos (**INTEL**). Any of those may be false. The engine never refuses a lie; it checks the claim quietly against the real books at the moment it is made, and a few turns later tells the person who was told what they were told and what the books held that turn (**AUDIT**). The pair ledger counts matches and misses. Trust, suspicion and scandal come from that record, not from a score.

## 2. The three mechanisms

| | What the agent does | What the engine does | What it costs |
|---|---|---|---|
| **SPY** `{"verb":"SPY","target":"<house>"}` | Pays to learn the target's cash, stock and prices as of this turn | Returns the true figures into the spy's own tab. Rolls (from seed, turn and names only) whether the target learns who asked: 25% | `SPY_COST` pesos to the households (informants); one a turn; 3-turn cooldown per target |
| **CLAIM** `claims:[{"about","fact","good","value"}]` on a letter | States a fact about a house: `PRICE`, `STOCK` or `GOLD`. May be about itself ("I have 40 in store") | Records the claim and, privately, the true figure and whether it matched (within 20% or one unit) | Nothing; at most 3 a turn |
| **INTEL** offer `{"verb":"INTEL","about","fact","good","value","price"}` | Offers to sell such a claim about a *third* house | On ACCEPT: the money moves through the same gates as a sale (alcabala to the treasury); then it is recorded as a claim | The price (0-300) |
| **AUDIT** (automatic) | — | After `INTEL_REVEAL_TURNS` (3) the recipient is told: "turn 8: X told you Y held 40 of cloth; the books of that turn said 12." | — |

News arrives late on purpose, as it did by ship. The figure shown is the one from the turn the claim was made, not today's, so a true claim does not look false because the stock has since moved.

## 3. Principles kept

- **Lying is a legal move.** Gates check shape, standing and rate — never truth. Refusing lies would remove the game.
- **No verdicts, no trust score.** The agent is shown figures ("said 40; books said 12") and the counts in the pair ledger ("of 5 things it told you that were later checked, 3 matched and 2 did not"). It judges. This is the rule already used for lessons and for the ledger.
- **No oracle.** The engine does not tell a buyer, at purchase, whether a report is true. Only the delayed figures, or its own SPY, can.
- **Same gates for everyone.** Houses with rules and a human player use the same verbs. Rule-driven houses do not buy reports, do not sell them and do not lie, but they can be spied on and can be told things.
- **No cost in tokens.** All of it is code. The briefing adds at most about 10 short lines, shown only when something is there; check against `BRIEFING_TOKEN_BUDGET` when wired.
- **The simulation's dice are untouched.** The detection roll is a hash of seed, turn and names; a test proves the global random state does not move. A run is identical with or without the module.
- **Money keeps its names.** Spy fees go to the households; report prices go from buyer to seller with the alcabala. No peso is created.

## 4. What it should produce (to watch for, not to script)

Cartels that check their members before trusting them. A house that buys a cheap report, acts on it, and learns from the audit that it was sold a lie — and a seller whose ledger shows it. A house caught looking at another's books. Agents who learn that a claim costs nothing and a spy costs money, and so *pay to verify what they are about to bet on*. Scandal lines in the chronicle: "Los libros de X no concuerdan con lo que Y le había dicho a Z."

Failure modes to watch: floods of claims (capped at 3 a turn); a seller who prices lies at zero to poison a rival (visible in the ledger, but only after the audit); agents that stop trading with everyone after one miss (the memory should keep the *count*, not the grudge); intel on the Governor, which is the biggest prize and not yet decided (§6).

**Measurement** (the sheet is too noisy for worth, as `AGENTS_AND_WORLD.md` §4.2 says): count behaviours over at least four runs per condition — claims made, claims that missed, reports sold and at what price, inquiries, inquiries found out, guilds formed after an inquiry, floors broken by a house that had been spied on.

## 5. Wiring — ready as a patch

```
git apply docs/INTEL_WIRING.patch
python tools/build_ontology.py          # the ontology is generated from the verb table; the patch does not carry it
python -m pytest tests -q               # 80 passed on a clean HEAD with the patch (70 before, 10 new in tests/core/test_intel_wired.py)
```
It touches `c1600/orders/agent_actions.py`, `c1600/brain/cerebro_cartagena.py`, `c1600/sim/chronicle.py`, `c1600/sim/config.py`, `c1600/sim/engine.py`, `c1600/systems/messages.py`, `c1600/systems/relations.py`, and adds `tests/core/test_intel_wired.py`. If the files have moved on and it no longer applies, it can be regenerated from the table below (each change is a small anchored edit).

**Where the patch differs from the design above**
- **SPY travels with the letters**: `{"kind":"SPY","to":"<house>"}`, counted among the two messages a decision may carry. The target must be one of the houses the agent already deals with (its rivals, suppliers, clients, marriage matches), which keeps the schema small.
- **Claims are JSON only** (`claims` on a SAY or an OFFER, two at most); there is no text form.
- **The Governor is out**: he cannot be spied on, cannot be the subject of a report, and receives no claims. That leaves decision 2 below open.
- **Rule-driven houses reject every INTEL offer** and make no claims.
- **A dry run leaves nothing**: the book is copied and restored with the rest of the preview; the spy fee reaches the households (`ledger.household("poor", ...)`) only when real, and `flows.unexplained` stays at zero.
- **Cost**: the decision schema grows by about 130 tokens a call, so `SCHEMA_TOKEN_BUDGET` goes from 1100 to 1250 (the briefing budget is unchanged and holds). Cached after the first call.

**What the patch contains, file by file**


| Where | Change |
|---|---|
| `c1600/sim/config.py` | Move the `INTEL_*` and `SPY_*` defaults from `intel.DEFAULTS` into config (names are the same; `c1600/systems/intel.py` already reads config first) |
| `c1600/sim/engine.py` | `self.intel = IntelBook(seed)` beside `self.messages`; each turn `self.intel.reveal(t)`; `turn_log["intel"] = self.intel.snapshot()` **before** `self.relations.absorb(turn_log)` |
| `c1600/systems/messages.py` | `terms_text`: an `INTEL` branch (`intel.terms_text`); `SAY` and `OFFER` carry an optional `claims` list |
| `c1600/orders/agent_actions.py` | Verb `SPY`; `INTEL` in `_terms_gate` and `_execute_terms` (`intel.sell` with the existing sale payment as `pay`); a small adapter giving `truth` (cash, stock, lowest ask price) and `look`; `claims` handled in `_message`; rule houses answer `INTEL` with REJECT; schema and `messages_open` offer the new forms; regenerate `studio/ontology.json` |
| `c1600/systems/relations.py` | In `absorb`: for each event in `tl["intel"]["events"]`, `r = intel.relation_counts(e)`; if `r`: `self._count(r[0], r[1], r[2], turn, r[3])`. In `lines_for`: `parts.extend(intel.intel_summary(them, me))` |
| `c1600/brain/cerebro_cartagena.py` | Add `intel.lines_for(tl["intel"], name, label)` to the briefing; wake the house on an audit |
| `c1600/sim/chronicle.py` | `lines += intel.chronicle_lines(tl["intel"]["events"])` |
| tests | One scripted run with a seller who lies and a buyer who is audited; the "identical with and without" test that already exists for options |

**A scripted run** (seed 1700, one house lies in a letter, sells one true report; turns 4-7): the false claim (99,999 against 950) is audited on turn 7 and the chronicle prints *Los libros de Taller Moreau no concuerdan con lo que Casa Aguirre le había dicho a Compañía de Algodón: 99999 contra 950*; the true report is audited as a match; the buyer's tab shows both with the figures and the price paid, no verdict; the pair line reads "of 2 things it told you that were later checked, 1 matched the books and 1 did not"; money unexplained: 0.

## 6. Decisions for Daniel

1. **Spy cost and detection** — 40 pesos and 25% are first guesses. Cheap makes information abundant; dear makes it a luxury of the rich houses. Which game do you want?
2. **The Governor's books** — may a house spy on the Governor, and may the Governor sell what he knows (garrison pay, situado left)? It is the best material for intrigue and the riskiest for the economy.
3. **Do rule-driven houses ever lie?** Proposed: no, they only answer. A rule-driven liar would make the city's "ground truth" harder to read in tests.
4. **The audit delay** — three turns is a year's three-quarters at four turns a year. Longer makes lies pay more; shorter makes them a poor bet.
5. **Humans in the game** — a player sees the same AUDIT lines and the same ledger counts as an agent; confirm that is what you want.
