# c16-qa — the briefing budget's review (A30), branch `briefing-budget-review` — 2026-12-21
**Status:** RED — the answer forms no longer carry an offer's terms, and an offer posted after the turn's snapshot (by an earlier cast house in the same round, run; by the player or a later turn in the live server, read) is answerable with its terms nowhere in the briefing; claim A2 "no fact lost" is false there.
**Level:** 3 (asked: 3; `c1600/systems/politics.py`, `cabildo.py`, `c1600/orders/agent_actions.py`). **Round:** 1 on this topic. **Took:** about 45 min.
**Looked at:** commit c9167ac on `briefing-budget-review` (draft PR #162), base db2c9de (`origin/main` at the branch point; the local `main` is behind it); worktree clean apart from git-ignored files.

## Bottom line
The simulation is untouched and the bound still bounds (9,417 on the worst case, reproduced byte for byte). But A2 moves an offer's terms out of the form and into the letters, and the two are built from different moments: the letters from the turn log handed to the brain, the forms from the live book at each house's decision. Keep the terms in the form for any offer the letters do not carry (or build both from one source) before merging. Separately, B2's VOTE form hides half the candidates in every election seen (12 stand, 6 shown), including houses the deciding house has ties to; I would revert that part of B2. The tests do not pin A2, A5 or B2's form, and the new tool's "facts gone" count cannot see a lost figure that appears elsewhere in the briefing.

## What I ran
Interpreter: the Docker image `cartagena-game:latest` (pytest-xdist added inside a throwaway container, as `tools/test_fast.py` does). Base exported with `git archive db2c9de` into `_crew_scratch/tomas/base`.
- GitHub's check for c9167ac: all seven jobs green (lint and ontology, areas, core, view, agents, whole, pytest).
- `ruff check .` passed; `python tools/build_ontology.py --check` up to date; `python tools/golden.py` unchanged.
- Whole suite, test files in reverse order, `-n 12 --dist loadfile`, slow tests included: 1,163 passed, 4 skipped, 1 failed (the known `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`), 3 min 45 s.
- `tools/agent_briefings.py write` on base and branch (about 64 s each): 167 briefings each (bound 80, run1586 48, run1600 38, cases 1), both byte-identical to the author's `scriptoutputs/briefings_before.jsonl` and `briefings_after.jsonl` (each in its own container, so another hash seed). `compare`: worlds the same turn for turn; bound worst 9,981 -> 9,417; ordinary means -3.1% to -3.5%; facts gone altogether: house names only (564).
- `_crew_scratch/tomas/probe_cross_offer.py`: `cartagena_1600`, 1586 start, seed 1700, cast Casa Aguirre and Compañía de Algodón, a provider that makes each house offer the other a LOAN; 6 turns, on branch and base (Finding 1).
- `_crew_scratch/tomas/probe_hash.py`: `default` scenario, seed 7, cast of three houses and the Governor on the scripted stand-in, 16 turns, a `worldstate` save and load at turn 8, a random `PYTHONHASHSEED` per run: the 16 turn-log hashes are the same on branch and base; largest `flows.unexplained` 0.0.
- Tests against the trims put back in memory (`_crew_scratch/tomas/tomas_plant.py`, loaded with `-p`), over `test_briefing_review.py`, `test_briefing_bound.py`, `test_briefing_budget.py` (11 tests): see Finding 3.
- Lost facts planted into copies of the after-file, then `compare` (Finding 4).

## Findings
**1. RED (run). An offer a house can ACCEPT is shown with no terms when it reached the book after the turn's snapshot.** `c1600/orders/agent_actions.py:2050` now writes `answers #N from X (its terms: in the letters)`. The letters (`c1600/brain/cerebro_cartagena.py:789`, `inbox_lines`) read `tl["messages"]["open"]`, built in `_brief_cast` (line 1950) before any cast house decides; the forms (`order_help`, line 1978) read the live book, which each earlier cast house's letters have already changed (`apply_orders` -> `book.post`). Reproduction (the probe, since deleted): `SimEngine(seed=1700, scenario="cartagena_1600")` with `config.START_1586_THIRDS = True`, `agent_actions.PERSISTENT_HOUSES` = the two houses, a `Cerebro(provider=..., background=False, cast=[both], governor_every=0)` wired with `agent_actions.wire`, and a provider that answers each house with `"messages":[{"kind":"OFFER","to":<the other>,"terms":{"verb":"LOAN","amount":50,"rate":5,"turns":6}}]`; run 6 turns and, in every prompt, look for each `{"kind":"ACCEPT","ref":N}` whose `#N from .*: OFFER` line is missing. On the branch, 2 of 20 briefings (turn 1 #1, turn 6 #4, Compañía de Algodón) carry `{"kind":"ACCEPT","ref":1} ... answers #1 from Casa Aguirre (its terms: in the letters)` and no letter at all; on base the same form read `answers #1 from Casa Aguirre: LOAN 50 pesos al 5% por vuelta, a 6 vueltas`. Read, not run: the live server's brain runs in the background (`c1600/server/spectate.py:74`, `Cerebro()` defaults to `background=True`) and wraps `order_help` in the step lock on the live simulation (lines 105-114), so a player's offer or a turn that ran while the brain thought gives the same gap. Breaks: claim A2 ("the letters list the same offers"; "none lost"). The bound test's new check passes because its world posts no offer inside the round. Direction: in the form, keep the terms for a ref the letters do not carry (or give both lists one source), and add a cast-to-cast offer to the bound or a test.

**2. AMBER (run). B2's VOTE form hides candidates a house has reason to back; "likeliest by Honra" is not what decides a vote.** `c1600/orders/agent_actions.py:3813`, `c1600/systems/cabildo.py:259`. In the tool's own runs, every one of the 42 election briefings outside the bound has 12 standing and 6 hidden (`CABILDO_RULE_STAND_TOP` 12). Among the hidden: the house's marriage matches (Rancho del Norte, Vega de Torquemada, Tejar de Turbaco), its direct rivals (Obraje de Getsemaní, Hacienda San Marcos), the mover of an open motion (Saladero El Ancla). At the first election every Honra is 0, so the six shown are the first six by name (`Aljibe de los Portales, Almacén del Barrio, ...`). Rule houses vote by the record between the two and their interest; Honra only counts against a dishonoured candidate, breaks ties, or decides a voter with no leaning (`agent_actions.py:3620-3633`), so Honra order is not "the likeliest". The form's own example (`others[0]`, standing order) is often one of the hidden six. A30 (3)'s line for "the candidate the house last dealt with" is on PR #92, not here. Reproduction: write both sets with the tool; for each before-briefing outside the bound with `one vote; candidates:`, list the names missing from the paired after-briefing's `standing:` line and the other lines of that briefing that name them. Direction: revert the VOTE form's list (about 80 tokens, on election turns only; 583 are free), or name beyond the six the candidates the house is tied to. B1 (motion voters counted; at most 8 seated voters in play) and B3 (three guild names) take less: a house loses who voted against it and whether a given rival is in its guild. I would keep them, but that is Daniel's call (Asks).

**3. AMBER (run). The tests would not fail if A2, A5 or B2's VOTE form were undone.** Each put back in memory, the 11 tests of `test_briefing_review.py`, `test_briefing_bound.py`, `test_briefing_budget.py` all pass (A2: 11 passed; B2 form: 11 passed; A5: 11 passed). Caught: the candidate order put back (1 failed); the letters' terms dropped (both bound variants fail, `('Casa Aguirre', '10')`); the letters showing one offer fewer than the forms (3 bound tests fail). Breaks claim 5 ("pins each trim"). Direction: one assertion each on the form text, the VOTE help and the rule width.

**4. AMBER (run). `tools/agent_briefings.py` counts a figure as gone only when it is gone from the whole briefing, so it misses lost figures that appear anywhere else.** `tools/agent_briefings.py:138-157,193-199`. Planted into copies of the after-file and compared: every offer's terms cut from the letters (81 briefings) -> "facts gone altogether: none" (161 "said fewer times", against 471 for the real change); every debt's due or overdue turn (64) -> none; the worth rank (148) -> none. Every debt's rate (64) was caught, as `figure:25%`. The masked line list shows all four, to a reader who looks. Its worlds hold one answerable offer outside the bound in 167 briefings, and no offer posted within a round, so "no fact lost" for A2 rests on almost no cases. Also: `compare` always exits 0; the hashes cover run1586 and run1600, not the bound or the cases; `zip` stops silently at the shorter list. Direction: compare facts per masked line, not per briefing; add a world where cast houses write to each other.

**5. AMBER (run). `tools/agent_briefings.py write` writes into `logs/`.** `_run` (lines 56-81) leaves `agent_actions.DECISIONS_FILE` and `cerebro_cartagena.JOURNAL_FILE` where they are and does not clear `agent_actions._overrides`. My base run created `_crew_scratch/tomas/base/logs/` with a 3.3 MB journal and 0.4 MB of decisions; the branch run appended to the worktree's `logs/`. Direction: use `golden.clean_room` and point the journal away, as the guide asks of a probe.

**6. AMBER (read). `docs/project/DECISIONS.md:127` (A30) says "Built 2026-12-21" for the whole ruling, but part (3) is not done.** `origin/memory-long-run` (PR #92) does not contain `origin/main` (`git merge-base --is-ancestor` fails), and `docs/agents/STATE.md` lists the same work as next step 3. The row's "the six likeliest by Honra" repeats Finding 2's wording. Direction: mark (1) and (2) built and (3) open.

**7. AMBER (read). `c1600/brain/cerebro_cartagena.py:728`: `_GREMIO_NAMES = 3` is a cap outside `config`.** The budget's own comment says every list a briefing reads is capped in config (`BRIEFING_MAX_*`). Direction: `config.BRIEFING_MAX_GREMIO_NAMES`.

## Acknowledged
- K4 (the cast and order table in modules): my probes set the cast and cleared `_overrides` by hand.

## Checked and sound
- Claim 3: the simulation is unchanged. Only the brain calls `politics.lines_for` and `cabildo.lines_for` (grep); golden unchanged; the tool's world hashes equal; a cast run on `default` seed 7 with a save and load in the middle and another hash seed gives the same 16 hashes before and after; unexplained money 0.0.
- The bound: 9,981 -> 9,417 (the tool's measure, characters / 4); 583 left is 5.8%. Ordinary turns 3.1-3.5% shorter, means about 5,470/5,260 -> 5,290/5,080.
- A1: the removed section was false; its one true sentence (hands bounded by inputs and buyers) is in the rules (`cerebro_cartagena.py:1165-1168`).
- A3: the heading carrying "a share a turn of the principal still owed" is always the first line of the same section as the debt lines; debt lines appear nowhere else.
- A4: an offer named in the wake line comes from this turn's events and is in the next letters unless more than `BRIEFING_MAX_OPEN_OFFERS` arrived at once, in which case it has no form either.
- The bound test's new check fails when the letters lose an offer's terms or show fewer offers than the forms (both planted), inside the worlds it builds.
- The tool is deterministic across processes and hash seeds (byte-identical files).

## Not checked
- A model asked before and after (no paid calls; no local model).
- The live server's gap (Finding 1) was read, not run.
- The PR table's per-trim token figures (A2 -80, A3 -60 and so on).

## Asks
- B1 and B3: keep the counted motion votes and the three guild names, or give the names back for the house's own motions and its own rivals?
- B2: revert the VOTE form's full list, or keep six and add the candidates the house is tied to (kin, a match, a guild fellow, its last trade)?

## Next
- Next: Walter - trace an offer from the player's route to a cast house's answer form in the live server, and whether its terms reach the briefing.
- Next: Danilo - "likeliest by Honra" in A30 and `cabildo.py:259` against how a rule house votes (`agent_actions.cabildo_step`).

## State I left
- `_crew_scratch/tomas/` deleted at the end.
- My runs appended to the worktree's `logs/` (git-ignored): the briefing tool's journal and decisions, and the reverse-order suite's own files.
- Seen and left: `scriptoutputs/trim.py`, `scriptoutputs/briefings_before.jsonl`, `briefings_before2.jsonl`, `briefings_after.jsonl` (the author's).

## About my brief
- The guide puts scratch in `_crew_scratch/<name>/`; the caller said `scriptoutputs/`. Both are git-ignored; I used the guide's.
- The image has no pytest-xdist; the reverse-order run needed it installed inside the throwaway container, as `tools/test_fast.py` does.
