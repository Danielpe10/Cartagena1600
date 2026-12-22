# c1600/brain: rules for a coding session

Read `docs/agents/STATE.md` first: what is built, open and next in the agent system. This file holds how the brain works and the rules that hold while you change it. Moved here from the root `CLAUDE.md` on 2026-12-21. Read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding any verb.

## How it works
- `c1600/brain/cerebro_cartagena.py`: context builders, unified prompt, parser, providers, offline writer. Stdlib only, provider-agnostic.
- Starting point was El Cid's `cerebro_cid.py` v7 (`Games/el-cid-source/cerebro/`). Kept: one unified call for strategy + voice, numbers decoded into meaning before they reach the model, active flags, anti-repeat memory, prompt journal, graceful fallback. Changed: many speakers per call, fed in-process on a background thread, stdlib HTTP, several providers.
- With no cast, one model call per turn covers `CEREBRO_SPEAKERS` houses (default 4); the Governor speaks every 4th turn. With a cast, each house that wakes gets its own call (`cerebro_cartagena.py`, the cast branch of the turn).
- Output per speaker: `PLAN / AVOID / ACTION / EXPECT / MOOD / VOICE` (`EXPECT` = cast houses' CUT/HOLD/RAISE forecast of their cheapest rival, scored after 3 turns). A cast house is judged by four ledgers and by its head's want, not by worth alone (since 2026-12-08).
- **Typed orders (Dec 2026):** a cast agent answers with one JSON object carrying up to 3 orders; `agent_actions.wire(brain, sim, GOOD_ES)` connects a brain to a sim (text orders, typed orders, preview, per-agent schema). See `docs/agents/AGENT_ARCHITECTURE_REVIEW.md`.
- `ACTION` is real: `c1600/orders/agent_actions.py` validates it (`HOLD | PRICE <good> ±N% | DUMP <good> | HIRE n | FIRE n | STOCK <input> <units to keep> [max <price>] | GREMIO <good> <floor> | JOIN <good> | LEAVE <good> | PETITION <order>`; the Governor, when in the cast: `TAX | TARIFF | SPEND | DENY`). These are examples: the full table is defined once in `agent_actions.VERBS` and listed in `studio/ontology.json` under `order_verbs` (51 on 2026-12-21; `FOUND`, a new business by licence, came on 2026-12-10, ruling E38). Orders apply through the player override hooks (`player_price_targets`, `player_worker_target`) and lift after `config.AGENT_ACTION_TTL` turns. Player-owned buildings are never touched. `CEREBRO_ACTIONS=0` turns this off.
- Every decision call's prompt and raw answer is appended to `logs/cerebro_journal.txt` (the tests move it: `tests/conftest.py`). Repair and reflection calls are not: they go only to a run's record, when `C16_RECORD_DIR` is set (the evaluation tools and the bake-off set it).

## Providers
- Chosen by `CEREBRO_PROVIDER` or the first key found: `GOOGLE_API_KEY` (gemini), `XAI_API_KEY` (xai), `ANTHROPIC_API_KEY` (anthropic). No key → `offline` (rule-written Spanish lines, free).
- `CEREBRO_PROVIDER=local` (or `--provider local`) uses a model served on this machine through the OpenAI chat format, at `CEREBRO_LOCAL_URL` (default `http://127.0.0.1:8090/v1`): no key, no cost, never picked unasked. First run 2026-12-04 with llama.cpp's server and Llama 3.1 8B: typed answers, schema held by the server. More: `docs/agents/LOCAL_MODELS.md`.
- Keys can live in a `.env` file in the project root (git-ignored). Never print or commit one.
- Live runs with xAI are recorded in `docs/agents/AGENT_SYSTEM_DESIGN.md` (§14, §23, §25, §27-29). Which other providers have been run live is not recorded there; the bake-offs are in `docs/agents/STATE.md`.

## Running it alone
```bash
python -m c1600.brain.cerebro_cartagena --turns 5 --show-prompt   # brain only, in the console
```
Tests: `python -m pytest tests/agents -m "not slow"`. An agents-only change runs the agents and whole suites in CI (ruling C17). A change to agent code alone needs GitHub's green check and no `c16-qa` note (ruling C18); a change that also touches core needs the review (root `CLAUDE.md`).
