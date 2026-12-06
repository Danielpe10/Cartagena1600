# agents/ — the rule-driven houses

What lives here: the houses and merchants the rules play (`casa.py`, `merchant.py`, `dye_importer.py`), their shared base (`base.py`) and the personality space (`profile.py`).

- A house changes the world only through `agent_actions` (ruling A4): a rule house uses the same verbs and gates as a model-run house and the player.
- Money moves only through `ledger` (E2, E9).
- A new house kind is one file here. Phase 1 of `docs/STRUCTURE.md` renames this folder `c1600/houses/`.
