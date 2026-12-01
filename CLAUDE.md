# Cartagena 1600 — Claude Code Guide

## Project Summary
Historical economic simulation game set in 1600s Cartagena (Spanish colonial Caribbean). Turn-based, web-served via Flask. Players act as colonial governor making trade and fiscal policy decisions.

## Tech Stack
- **Backend:** Python (Flask) — `play_server.py` (main server)
- **Simulation:** Pure Python, discrete turn-based — `engine.py` (orchestrator)
- **Frontend:** HTML/JS served by Flask — `static/`
- **State:** JSON logs (no database)

## Key Files at a Glance
| File | Role |
|------|------|
| `play_server.py` | Flask server + REST API endpoints |
| `engine.py` | Turn orchestrator (hire → produce → price → market → tax) |
| `config.py` | All magic numbers (tax rates, prices, elasticity, caps) |
| `market.py` | Market clearing, price calculations, demand aggregation |
| `town.py` | Town state: treasury, labour, taxation |
| `governor.py` | Governor AI: health checks, policy, spending |
| `player.py` | Player directives and trade policy |
| `agents/casa.py` | Merchant house agents |
| `buildings/` | Production buildings: farm, mill, workshop, bodega, housing |
| `resources.py` | Production chains (cotton→cloth, sugar→rum, grain→bread…) |
| `events.py` | Random world events (drought, shipwreck, plague) |
| `trade_policy.py` | Tariff, import/export, tax rate structures |

## Architecture Notes
- **Config is the source of truth** for all numeric constants — never hardcode magic numbers elsewhere.
- **Engine is orchestrator-only** — business logic lives in domain modules, not in `engine.py`.
- Each production chain, building type, and decision layer (governor, market, agents) is isolated by module.
- Turn sequence: `hiring → production → pricing → market clearing → taxation`

## Key Constants (always verify in `config.py` before assuming)
| Constant | Value | Location |
|----------|-------|----------|
| `TOOLS_BONUS_MAX` | 1.00 (+100%, ×2 at saturation) | `config.py:519` |
| `TOOLS_SATURATION_QTY` | 3 | `config.py:520` |
| `TOOLS_TARGET_STOCK` | 6 | `config.py:521` |
| `TOOLS_CONSUMPTION_RATE` | 0.10 | `config.py:522` |
| `WORKER_UPKEEP` | 1.5 PoE/turn | `config.py` |
| Tools base price | 28.0 PoE | `config.py:132` |

## Player Building Accounting (player.py)
- `PlayerBuilding._last_income` = actual net gold delta (revenue − costs − input buys)
- `agent._last_revenue` = sales income tracked by agent
- `agent._last_cost` = wages + storage costs tracked by agent
- **Input purchases are NOT tracked in `_last_cost`** — they're gold debits from market fills
- Implied input spend = `_last_revenue − _last_cost − _last_income`

## Known UI/API Contracts (play_server.py)
- `/api/player/inventory` → returns `{"items": [...], "total_value": N, "standing_sells": [...]}`
  - Each item: `{good, name, qty, base_price, market_price, est_value}`
  - Frontend reads `d.items` (not `d.inventory`)
- `/end_run` POST → saves `.txt` + `.html` to `logs/` — button label "Guardar Log"
- Empresas card shows: `revenue_last_turn`, `cost_last_turn` from `PlayerBuilding.to_dict()`

## Running the Game
```bash
python play_server.py
# or
python runs/main.py --play
```
Then open the web UI in a browser (default Flask port 5000).

> **Log saving**: In interactive mode, logs are only saved when the user clicks "Guardar Log" (calls `/end_run`). Uses `_ROOT`-based absolute path so it works from any CWD (PowerShell, VSCode, etc.). Headless `runs/main.py` auto-saves on completion.

> **Tools — player buildings**: Player-owned mills and workshops do NOT auto-buy tools from the market. Tools must be supplied manually via Almacén. NPC buildings still auto-buy. This is enforced in `mill.py` and `workshop.py` via `self.is_player_owned` gate.

## Memory & Context Guidelines for Claude

### When starting a session
1. Check `MEMORY.md` in `.claude/projects/.../memory/` for project context.
2. Read this file (`CLAUDE.md`) to orient to the codebase.
3. For any module you haven't read yet, use Read before suggesting changes.

### When to update memory
- New architectural decisions or patterns adopted
- Bugs with non-obvious root causes that took time to find
- User preferences about how to approach this codebase
- External dependencies or quirks discovered

### What NOT to put in memory
- Things already in this file
- Code patterns derivable from reading the source
- Temporary task state (use TodoWrite instead)

### Good practices for this codebase
- Always read `config.py` before adding any numeric constant
- Check `engine.py` turn order before adding side effects to any module
- When touching `market.py`, verify price calculation doesn't break elasticity assumptions
- Production chain changes in `resources.py` must be reflected in `buildings/` and `config.py`
