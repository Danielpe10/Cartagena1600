# c1600/brain/ — the agent brain (was cerebro/)

`cerebro_cartagena.py`: briefings, the unified prompt, the parser, the providers, the offline writer, the spend counter and the run report (`run_report()`, `format_run_report()`). `house_memory.py`: what each house remembers. `behaviour.py`: how an agent behaved, counted from its saved memory (the measures of `docs/agents/AGENT_MEMORY_DESIGN.md` §6). `books.py`: the books of one play, a SQLite store every house's figures and every gated order are written to, for the agent loop's tools (`docs/agents/AGENT_LOOP_DESIGN.md` §4). `loop_tools.py`: the tools a house reaches for before it orders (`Desk`: read the books, check orders, project them), step L1 of the same design. `loop_providers.py`: one decision as a conversation in looks, the model calling those tools and then `decide` (Anthropic, the local server, xAI, a scripted provider), step L2. `loop_brain.py`: what the loop's model reads in a play (the head, the house's page, its agenda of what is owed, the one fix note), step L3; `Cerebro.loop_decision` runs it behind `CEREBRO_LOOP=tools`. `run_log.py`: the record of one play.

- Standard library only; providers are plain HTTP. Run alone: `python -m c1600.brain.cerebro_cartagena --turns 5`.
- The brain never touches the world: it returns orders, and `agent_actions.wire` puts them through the gates.
- Every list a briefing reads is capped in config; the briefing's bound is `BRIEFING_TOKEN_BUDGET` (ruling A18).
- Start with `docs/agents/AGENTS_AND_WORLD.md`; read `docs/agents/AGENT_SYSTEM_DESIGN.md` before adding a verb.
