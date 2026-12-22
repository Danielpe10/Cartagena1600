# c16-qa — the briefing budget's review (A30), re-check after the fix — 2026-12-21
**Status:** AMBER — round 1's RED is fixed (every answer form carries its offer's terms, run); left are a narrower case of the same gap (an offer past the letters' cap is named in the wake line by number only and can still be accepted through the gates), a bound-test check that passes with the old defect, and the tool still writing to `logs/` through its `cases` world.
**Level:** 3 (asked: 3; `c1600/orders/agent_actions.py`, `c1600/systems/cabildo.py`, `c1600/sim/config.py`). **Round:** 2 on this topic. **Took:** about 25 min (first command 19:32, last 19:53).
**Looked at:** commit d17855d on `briefing-budget-review` (draft PR #162), against c9167ac (round 1) and db2c9de (the branch point). Working tree: not clean, another session's work (see State I left).

## Bottom line
F1, F2, F3, F4, F6 and F7 are fixed, and F5 is fixed for the journal and for the run worlds. The simulation is unchanged, the saved world differs only by the new config key, and the gate is green. Before merging, three small things: (1) when an offer is named in the wake line but is not among the newest three, put its terms in the wake line, or refuse an ACCEPT for a ref the house's forms did not offer; (2) tighten the bound test's regex for the form (it matches the old text); (3) make the tool's `cases` world keep `DECISIONS_FILE` at `os.devnull`.

## What I ran
Interpreter: the one the caller named (the machine's allowed venv), with `PYTHONUTF8=1`; the full suite in the Docker image through `tools/test_fast.py`. Base and head exported with `git archive` into `_crew_scratch/tomas/`.
- GitHub's check for d17855d: all seven jobs green (areas, lint and ontology, whole, view, core, agents, pytest).
- `python tools/build_ontology.py --check`: up to date. `python tools/golden.py`: unchanged. `ruff` is not installed in this interpreter; the check's lint job is green.
- Whole suite, the 97 test files in reverse order, `tools/test_fast.py --all` (12 processes, `--dist loadfile`): 1,165 passed, 4 skipped, 1 failed (the known `test_run_log.py::test_the_git_state_names_new_files_and_is_one_hash`), 179 s. This packs the worktree as it is on disk, so it included the other session's uncommitted files (listed below).
- Round 1's reproduction, rebuilt as `probe_offers.py` (`cartagena_1600`, 1586 start, seed 1700, cast Casa Aguirre, Compañía de Algodón, the Governor; each cast house offers the other `LOAN 50 / 5% / 6` every turn; 6 turns), on head and base. Then a second world: four rule houses post a loan offer to Compañía de Algodón before turn 4 runs (Finding 1).
- `probe_save.py`: a cast of three houses and the Governor on the scripted stand-in, 16 turns, a save and load at turn 8, a random `PYTHONHASHSEED` per process; `default` seed 7 (1600 start) and `cartagena_1600` seed 1700 (1586 start); base and head. Then base's save loaded on head.
- `tools/agent_briefings.py write` on base (with head's tool copied in) and on head, about 2.5 and 4 min; `compare`.
- Six losses planted into copies of head's after-file, each compared (`plant_losses.py`).
- Round 1's defects put back in memory with a pytest plugin (`tomas_plant.py`, `-p`), over `test_briefing_review.py`, `test_briefing_bound.py`, `test_briefing_budget.py` (13 tests): none, terms, vote, width, gremio.

## Round 1's findings
- **F1 (RED): fixed (run).** On head, 18 ACCEPT forms in 22 briefings, none without terms; the two forms whose offer has no letter (turn 1 #1, turn 6 #4, Compañía de Algodón, the same two as round 1) now read `answers #1 from Casa Aguirre: LOAN 50 pesos al 5% por vuelta, a 6 vueltas`, as base does. The live server's path (read): `spectate.py` wraps `order_help`, which reads the live book through `messages_open`; the form now carries `terms_text` whatever the letters say. A narrower case remains: Finding 1.
- **F2: fixed (run).** The VOTE form is base's text again and the Honra sort is gone; `cabildo.py` differs from base only in B1 (motion votes counted). B1 and B3 stay open for Daniel (Asks).
- **F3: fixed (run), with one weak check.** Each defect put back fails a test: terms, `test_the_answer_form_carries_the_offers_terms`; vote, `test_the_vote_form_names_every_candidate`; width, both bound variants; guild names at six, `test_the_guilds_lists_name_three_and_count_the_rest`. Clean: 13 passed. But the bound's new form check does not catch the terms defect: Finding 2.
- **F4: fixed (run).** Each loss I planted in round 1 now shows as links gone, with the line it stood on: offer terms cut from the letters (114 briefings) +502 and +140 on the `#N from <house> (turn N): OFFER ...` lines; debts' due and overdue turns (67) +540, +240, +24, +18 on the debt lines; the worth rank (174) +644 on `Standing: worth N PoE ..., rank N of N houses`. New plants are caught too: the forms' terms cut (+768, +355), the VOTE form cut to six (house names gone 254 -> 524), a debt's rate (figure 60). Every world's turns are hashed (bound and cases too); the per-world counts are compared; `compare` exits 1. My compare reproduces the author's figures: 213 briefings each, worlds the same turn for turn, bound worst 9,981 -> 9,478, facts gone altogether only house names (254).
- **F5: partly fixed (run).** Finding 3.
- **F6: fixed (read).** The A30 row says (1), (2) built, (3) open, and no longer says "likeliest by Honra".
- **F7: fixed (run).** `config.BRIEFING_MAX_GREMIO_NAMES = 3`, read through `_brief_cap`; `_GREMIO_NAMES` is gone.

## Findings
**1. AMBER (run). An offer past `BRIEFING_MAX_OPEN_OFFERS` is named in the wake line by number only, with its terms nowhere in the briefing, and the gates still accept it.** `c1600/brain/cerebro_cartagena.py:974` (`inbox_news`: `"{} sends you an offer (#{})"`, comment "its terms: in the letters"); the letters (`inbox_lines`, line 792) and the forms (`agent_actions.py:2048`) show the newest three only; the ACCEPT gate (`agent_actions.py:2336-2340`) takes any open offer addressed to the house. Only the answer schema's `ref` enum (`agent_actions.py:2088`) keeps the ref to the three on the form, and only when the provider holds the schema: not in text format, and not after a provider refused the schema (`_schema_refused`). Reproduction (`probe_offers.py`, deleted): the world above, and before turn 4 runs, `e.messages.post(e.turn, "OFFER", o, "Compañía de Algodón", {"verb":"LOAN","amount":30,"rate":0.03,"turns":4})` for four rule houses (ids 1 to 4). On head, its prompt reads `You are being asked now because: ...; Hacienda San Marcos sends you an offer (#1); Cañaveral de Ríos sends you an offer (#2); ...`; #1 has no letter and no form; `agent_actions.apply(e, "Compañía de Algodón", "ACCEPT 1", e.turn, GOOD_ES)` returns `True, "acepta la oferta de Hacienda San Marcos: ... presta 30 ... al 3% por vuelta"`. On base the same wake line carried `(#1): LOAN 30 pesos al 3% por vuelta, a 4 vueltas`. It takes four or more offers to one cast house in one turn; the tool's three ordinary worlds have none, so it is rare. Breaks the round's own claim that A4 loses nothing a house can act on, and the wake line's comment. Direction: keep the terms in the wake line for an offer the letters do not carry, or refuse in the brain an ACCEPT whose ref was not on the house's forms.

**2. AMBER (run). The bound test's new check on the form passes with the defect it was added for.** `tests/agents/test_briefing_bound.py:287`: `'"ref":{0}\}} +answers #{0} from [^:]+: \S+'` matches c9167ac's `answers #12 from Casa Aguirre (its terms: in the letters)`, because `[^:]+` takes `Casa Aguirre (its terms` and `\S+` takes `in`. With the old text put back (plugin "terms"), both bound variants pass; only `test_briefing_review.py::test_the_answer_form_carries_the_offers_terms` fails. Reproduction: `re.search(r'"ref":12\} +answers #12 from [^:]+: \S+', '  {"kind":"ACCEPT","ref":12} or {"kind":"REJECT","ref":12}   answers #12 from Casa Aguirre (its terms: in the letters)')` is a match. Direction: check that the form carries the same terms text as its letter, or that `(its terms` is absent.

**3. AMBER (run). `tools/agent_briefings.py write` still writes to `logs/decisions.jsonl` (round 1's F5, partly).** `golden.clean_room` points `DECISIONS_FILE` at `os.devnull`, but the `cases` world calls `seat_desk.setup` (`tools/seat_desk.py:51`), which runs `importlib.reload(agent_actions)` and so sets `DECISIONS_FILE` back to `logs/decisions.jsonl` inside the clean room. Each of my two runs (base and head exports) left `logs/decisions.jsonl` in its export: 60 rows, 22,165 bytes, seed 1700, `cartagena_1600`, turns 1 to 5, written in the run's last seconds (the `cases` world). The journal (`JOURNAL_FILE = os.devnull`) wrote nothing. Run in the worktree, this goes into the owner's `logs/`. Direction: set `aa.DECISIONS_FILE = os.devnull` again after the case is built, or have `_cases` point `C1600_DECISIONS_FILE` at `os.devnull`.

**4. AMBER (read). `docs/agents/STATE.md:31`: "The tool's compare also writes a world where the cast houses send each other offers".** It is `write` that runs the `letters` world; `compare` reads the two files. Direction: "The tool also writes ...".

## Acknowledged
- K4 (the cast and order table in modules): my probes used `golden.clean_room`.

## Checked and sound
- The simulation is unchanged (claim 3): golden unchanged; `probe_save.py`, base and head, the same 16 turn-log hashes on `default` seed 7 and on `cartagena_1600` seed 1700 (1586 start), each with a save and load at turn 8 and its own hash seed; largest `flows.unexplained` 0.0 in all four runs. The tool's own compare: worlds the same turn for turn in all five worlds.
- The new config key (question 3): `worldstate.config_values()` on head has 722 keys, base 721; the one extra is `BRIEFING_MAX_GREMIO_NAMES`, and no value differs. A save from base is refused on head first by the code version (the change touches `c1600/orders`, `systems`, `sim`, so `code_version` moves anyway: `4a1f26caa9` -> `dce48eed02`); with that check passed by hand, the config check names `BRIEFING_MAX_GREMIO_NAMES was None now 3`. That is how every new constant behaves (N5's `BRIEFING_MAX_NEEDS` did the same), and config is where the house rule puts a cap. Nothing else in the save moved. I see no reason to keep it out of config.
- Numbers in the documents: 9,981 -> 9,478 and 522 (5.2%) left (reproduced: 10,000 - 9,478); "9,417 without them" is round 1's figure; "ordinary turns are 3% shorter": measured -2.9% (run1586), -3.0% (run1600), -2.8% (letters), -3.1% (cases).
- Question 4, what the fix broke: nothing found. `cabildo.lines_for` and the VOTE help equal base apart from B1; the guild lines read the cap from config; the reverse-order suite and the check are green.
- The tool: deterministic (base and head writes pair one for one, 213 each); `compare` reports per-world counts and parts.

## Not checked
- A model asked before and after (no paid calls; the local model run in Docker belongs to the caller and I left it alone).
- Which providers hold the `ref` enum in practice (Finding 1 depends on it): read, not run.
- How often a cast house gets four offers in one turn in a long live run: CANNOT TELL from the tool's worlds.
- The PR's per-trim token figures.

## Asks
- B1 and B3 (from round 1, not yet ruled): keep the counted motion votes and the three guild names, or give the names back for the house's own motions and its own rivals?
- The tool's compare exits 1 on every loss, including the ones a change means to make (house names here), so its exit code cannot tell a planted loss from an accepted one; a reader has to diff two compare outputs, as I did. Keep it so, or give it a list of accepted losses?

## Next
- Next: Walter - trace an offer that arrives as the fourth in one turn to a cast house in the live server: the wake line, the letters, the form and the schema the provider gets.

## State I left
- `_crew_scratch/tomas/` deleted at the end (the base and head exports, the probes, the briefing files, the plugin).
- I wrote nothing to the worktree's `logs/`: my probes in the worktree ran in `golden.clean_room` with the journal at `os.devnull`; the briefing tool and the tests ran in the exports. `logs/decisions.jsonl` grew while I worked (2,188,112 -> 2,407,714 bytes). That is the container `c16-ab-review`, which bind-mounts this worktree read-write at `/src` (its rows: seed 1700, turn 8, rule houses), not my runs.
- Seen and left (another session's, uncommitted): `docs/project/DECISIONS.md` modified (the A30 row), `tools/agent_quiz.py`, `docs/archive/reviews/2026-12/2026-12-21_c16-tracer_sastreria-briefing-figures.md`.
- I did not touch the containers `c16-ab-review`, `c16-ab-main` or the server on port 8090; `test_fast` started and removed its own container.

## About my brief
- The caller asked for the note uncommitted next to round 1; the guide's naming (`-r2`) is followed.
- The reverse-order run through `test_fast` packs the worktree as it is on disk, other sessions' uncommitted files included. For a review of a commit, a run from `git archive <sha>` would be cleaner; `test_fast` has no option for it.
