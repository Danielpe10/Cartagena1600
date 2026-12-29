# c16-qa — is `rule-openers` (pull request #222) fit to merge? — 2026-12-29
**Status:** RED — a loan case whose loan is already paid is never closed, so in 3 of 30 runs of the 1586 start (one of them the journal's own seed 11) old cases take both of the rule Governor's hearing places and nearly everything behind them waits, with no error.
**Level:** 3 (asked: 3). **Round:** 1 on this topic. **Took:** about 25 min.
**Looked at:** commit b35f390 on `rule-openers`, against 1d40c30 (`main`); working tree clean.

## Bottom line
Do not merge with `RULE_BORROW_ON` on until a paid debt's case closes (F1); with that switch off, none of the four jammed runs I repeated jams. The openings do what the journal says otherwise: books balance, saves carry on exactly, every count and both scorecards reproduce. The worse scorecard is real, and the guilds carry most of it (F2): whether they stay on is Daniel's to say.

## What I ran
The interpreter the caller named, `PYTHONUTF8=1`. "1586" is `cartagena_1600` with the 1586 start; "default" is the default roster.
- GitHub's check on b35f390: every job green. Locally: ontology check, `ruff`, `tools/golden.py` (unchanged); `tests/core` with its files in reverse order, slow tests included (949 passed); `tests/whole` (93 passed, 1 skipped); the new file alone (9 passed).
- Hash of every turn log, switches off against an export of `main`, 8 worlds. Save and load halfway under another `PYTHONHASHSEED`, 3 worlds. Two engines interleaved in one process.
- Both scorecards again; then 10 combinations of switches on 30 seeds (the journal's six and 201-224), 1586, 200 turns.
- Probes of 60 to 300 turns: orders, landings, cases, docket; a cast of Minas del Chocó, with and without a model Governor; briefings with the offline scripted model.
- 13 defects put back in memory over the new test file, and a 50-peso leak in the slow test.

## Findings

**F1. RED (run). Paid debts leave their case open and jam the rule Governor's docket.** `c1600/orders/agent_actions.py` (SEIZE in `_gov_politics`; `rule_governor`), `c1600/sim/credit_steps.py:162`, reached through `rule_house_openers` (loans).
- A rule lender demands an overdue loan. If the borrower then pays by instalments, or is wound up, the loan closes and the case does not. SEIZE works out 0 owed and is refused ("no tiene caja ni géneros que embargar") every turn. The Governor hears two matters a turn (`GOV_HEAR_PER_TURN`), oldest first at equal favour, so two such cases hold both places.
- 1586, seed 11, 300 turns: cases from turns 97 and 112 with 0 owed are still open at turn 300; SEIZE refused 259 times on those two; 14 cases open; 20 inquiries, against 37 with loans off. Default, seed 42, 300 turns: the last inquiry is at turn 199, 14 cases open.
- 1586, 200 turns: 3 of 30 seeds jam. Seed 11 has both places held by old cases for 27 turns; on 209 and 216 the last inquiry is at turns 90 and 135, with 10 cases open. The other 27 show no such stall. `RULE_BORROW_ON=False` clears seeds 11, 209, 216 and default 42.
- Breaks: the claim that the openings wake DEMAND, SEIZE and INQUIRE. In `main`'s rule-only runs I tried there are no cases, so this never showed. Seed 11's scorecard includes the jam.
- Reproduce: `golden.clean_room()`, `START_1586_THIRDS=True`, `SimEngine(seed=11, scenario="cartagena_1600")`, 300 turns; list `politics.cases` with status open beside `politics.owed_to(by, against)`.
- Direction: close a debt case when nothing overdue is left between the two houses; add a test that pays the loan while the case is open; then measure the scorecards again.

**F2. AMBER (run). The scorecard's loss is real, and guilds carry most of it.** 30 seeds, 1586, 200 turns, difference from all off, paired:

| On | Failed at the end (0.97 off) | Contentment (0.701 off) | Hands ÷ room (0.217 off) |
|---|---|---|---|
| All five | 1.63 (+0.67 ± 0.23) | 0.684 (−0.017 ± 0.002; worse on 29 of 30) | 0.191 |
| Guilds only | 1.13 (+0.17 ± 0.20) | 0.681 (−0.021 ± 0.002; worse on 30 of 30) | 0.193 |
| All but guilds | 1.00 (+0.03 ± 0.18) | 0.700 (−0.002 ± 0.002) | 0.211 |
| Loans only | 0.93 (−0.03 ± 0.13) | 0.701 | 0.214 |
| Contraband and denunciations | 1.30 (+0.33 ± 0.25) | 0.701 | 0.223 |
| Petitions only | 1.10 (+0.13 ± 0.14) | 0.700 | 0.210 |

- Precedent: the journal has accepted rises of this size (0.17 to 0.67 with the staples by sea, 1.67 to 2.00 with the water abasto), mostly beside a gain elsewhere. Here only spending ÷ asked rises on the six seeds (0.305 to 0.310), and on 30 it does not (0.315 both). No target that was met is lost.
- The journal names "guild floors and tariffs" as what moves it. On 30 seeds tariffs alone do not move contentment.
- Direction: `RULE_GREMIO_ON` off by default, or kept with Daniel's word on this table.

**F3. AMBER (run). Contraband by a cast house or the person's seat is now found about four times as often as its briefing says.** `rule_house_openers` part 4; the SMUGGLE line in `_house_open`; the seat's card in `c1600/server/seat_cards.py`.
- Casa Aguirre in the cast, 20 cloth every 10 turns, six seeds: of 54 landings, 4 found with the openings off, 33 on. The briefing says 15% caught. The seat's card adds that any house may denounce; the model's briefing does not.
- The rule reads the hidden landings themselves, which the book calls "known only to the smuggler until found" (`c1600/systems/politics.py`), so it accuses only houses that did land; an agent has to guess and risks the 60-peso fine. That bends "the same gates for all".
- 0.03 is a chance per neighbour, per landing, per turn for 8 turns: 27 of the 64 landings not caught on arrival were denounced on seed 7.
- Direction: say it in the briefing, or have the rule accuse on something a house could know.

**F4. AMBER (run). A model Governor is asked more often, which costs money in a live run.** Offline scripted model, 80 turns, cast of two houses and the Governor: his calls go from 31 to 47 (1586, seed 1700), 30 to 53 (1586, seed 7), 29 to 45 (default, seed 42), each briefing about 11 to 16% longer. The petitioners' gifts wake him (`politics_news`). When he grants nothing, houses give and ask again every 12 turns (44 gifts, 47 petitions in 100 turns, seed 7), and 10 to 17 matters wait at the end. The scripted model never rules on a case, so the queue is a worst case. Not in the journal's "What it costs". Direction: say it there; stop asking after a petition lapses.

**F5. AMBER (run). "With the switches off the run equals `main`" fails when a case is open.** The new docket condition in `engine.py` has no switch. Rule-only, prologue, player and scripted-cast worlds match `main` turn for turn. With two houses in the cast and one DENOUNCE at turn 5 (1600 start, seed 1700, 40 turns) the logs differ. The change looks right and the journal describes it; only the equality is too wide. Direction: word it "in a rule-only city".

**F6. AMBER (run). Nine of 13 defects put back pass all nine new tests:** the player as lender; no limit on stock; no cash kept back when smuggling; asking again while an offer is open; asking while in debt; `_its_turn` ignored; the guild ban ignored; the engine's new docket condition removed; more than one guild a turn. (Caught: a cast house moving, no gift, no cooldown, a second accusation.) Direction: a line each, first the docket condition and the player as lender.

**F7. AMBER (read). Small errors in the records.**
- The journal's "Open" says the player may receive a loan offer; the code leaves `is_player` out. The person's seat can, as a cast house.
- The reason in `tests/golden/rule_city.json` is entered twice.
- Both scorecards are stamped 1d40c30, which has no such switches; they reproduce at b35f390.

## The caller's seven questions
1. Size: within precedent. Cause: guilds (F2).
2. Not good evidence as it stands: old chance, six seeds, and it credits petitions with failures that 30 seeds do not show. The table in F2 is measured at 0.03 and can replace it.
3. The cooldown holds: no house landed twice within 9 turns (seeds 7 and 1700, 1586; seed 42, default). The count is high because 10 to 14 houses take turns, one landing a turn in the city.
4. Nothing breaks. At most 2 such offers were open to the cast lender; briefings peaked at 6,177 of 10,000 tokens, schemas at 1,495 of 1,550. Unanswered, the houses ask again about every 5 turns.
5. It always fires, exactly once in 12 turns, for all 47 goods on 300 seeds and with no seed. Up to 13 goods can share a turn; one passes and the others wait 12 turns.
6. Yes, hash for hash.
7. Real: 60 turns are played, the key exists, and a 50-peso leak at turn 30 fails it.

## Acknowledged
K4 (cast and order table live in the process), K5 (what the golden run does not reach).

## Checked and sound
Unexplained money 0 in every run. The engine's dice are untouched by the openers. At most one of each kind a turn; no cast or player house moved. The journal's order counts for seeds 7 and 1700, guilds, tariffs and landings found all match. 53 verbs. A cast maker asking the ceiling price did not drag a guild's floor up (cloth, seed 1700).

## Not checked
- A live model run (costs money). `tests/agents` and `tests/view` in reverse order (GitHub ran them forward).
- The seat with its town: `c1600/server/seat_town.py` already makes rule houses smuggle, denounce, borrow and propose guilds at its own rates, so a seat now gets both. Read only.

## Asks
- Daniel: do the rule houses' guilds stay on at 0.02 less contentment, or start switched off?
- Daniel: may a rule house denounce from the hidden book, or only on what a house could know?

## Next
Next: Danilo - the 15% of SMUGGLE's briefing line against what now happens.

## State I left
My scratch subfolder and `logs/_pt` deleted. Test runs added to `logs/` (`decisions.jsonl`, `cerebro_journal.txt`, `_test_runs`). The author's `logs/score_*.txt` and `logs/tests.txt` seen and left. The `main` worktree was not touched. This note is the only new file.

## About my brief
Nothing wrong. The six-seed scorecard cannot tell a change of half a house; 30 seeds took about 15 seconds a setting.
