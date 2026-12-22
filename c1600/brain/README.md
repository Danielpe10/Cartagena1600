# c1600/brain/ — the agent brain (was cerebro/)

`cerebro_cartagena.py`: briefings, the unified prompt, the parser, the providers, the offline writer, the spend counter and the run report (`run_report()`, `format_run_report()`). `house_memory.py`: what each house remembers. `behaviour.py`: how an agent behaved, counted from its saved memory (the measures of `docs/agents/AGENT_MEMORY_DESIGN.md` §6).

- Standard library only; providers are plain HTTP. Run alone: `python -m c1600.brain.cerebro_cartagena --turns 5`.
- The brain never touches the world: it returns orders, and `agent_actions.wire` puts them through the gates.
- Every list a briefing reads is capped in config; the briefing's bound is `BRIEFING_TOKEN_BUDGET` (ruling A18).
- Start with `docs/agents/AGENTS_AND_WORLD.md`; read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding a verb.
