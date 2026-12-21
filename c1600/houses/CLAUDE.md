# c1600/houses: rules for a coding session

The core area's rules are in `c1600/sim/CLAUDE.md`; this file adds what holds for the houses. Moved here from the root `CLAUDE.md` on 2026-12-21.

## Gotchas
- `Casa.workers` is a read-only aggregate: set `agent.buildings[i].workers`.
- Large edits to `c1600/houses/player.py` have truncated the file before: make small targeted replacements and check the file still parses.

## Player building accounting (`player.py`)
- `PlayerBuilding._last_income` = actual net gold delta (revenue − costs − input buys).
- `PlayerBuilding.working_balance` = the float its house keeps (operating budget + `fund_building` top-ups); `building_income` pays the player only the house's cash above it (`_last_paid_out`), and nothing while the building's work is open (Daniel, E33).
- `agent._last_revenue` = sales income; `agent._last_cost` = wages + storage.
- **Input purchases are NOT in `_last_cost`**: implied input spend = `_last_revenue − _last_cost − _last_income`.
- Player-owned mills and workshops do NOT auto-buy tools; the player supplies them via the Almacén (`is_player_owned` gate). Player-owned buildings are never touched by an agent's order.
