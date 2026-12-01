# Cartagena 1600 — Claude Code Guide

## Project Summary
Pixel-art colonial economy sim set in Cartagena de Indias, c. 1600. Turn-based, pure-Python simulation served by Flask.

**Direction (since April 2026):** no longer a top-down Governor game. The player is a *hacendado-comerciante* running a trading house (`PlayerCasa`), the Governor is an NPC, and the long-term target is a multiplayer world populated by LLM-driven houses. **New features target the entrepreneur player and the agents, not the Governor.**

**Current focus (Dec 2026):** agents that play and can be watched — a stream-ready spectator view plus an LLM "brain" that gives each house a plan and a voice.

## Tech Stack
- **Simulation:** pure Python, discrete turns — `engine.py` orchestrates
- **Server:** Flask — `play_server.py` (game UI, an f-string HTML page) + `spectate.py` (spectator routes)
- **Spectator client:** `static/spectate.html` — plain HTML/JS/canvas, *not* an f-string, edit freely
- **Agent brain:** `cerebro/cerebro_cartagena.py` — stdlib only, provider-agnostic
- **State:** in memory; JSON/TXT/HTML logs in `logs/` (git-ignored)
- **Version control:** git, branch `main`. `logs/`, `__pycache__/`, `.env` are ignored.

## Key Files
| File | Role |
|------|------|
| `play_server.py` | Flask app, game UI (`GAME_HTML`), player REST API |
| `spectate.py` | `/spectate`, `/api/spectate/{map,state,step,thoughts}`; assigns homes and per-turn errands |
| `static/spectate.html` | Full-screen stream view: walking sprites, speech bubbles, thought feed, price ticker |
| `cerebro/cerebro_cartagena.py` | Agent brain: context builders, unified prompt, parser, providers, offline writer |
| `build_characters.py` | Generates placeholder `static/characters.png` + `characters.json` |
| `build_tileset.py` | Generates `static/tileset.png` (5×4 tiles, 16 px) |
| `city_map.py` | 80×48 tile city, zones, walkability, landmarks |
| `engine.py` | Turn orchestrator (hire → produce → price → market → tax) |
| `config.py` | All numeric constants |
| `market.py` / `town.py` / `governor.py` | Clearing and prices / population and tax / NPC governor |
| `player.py` | `PlayerCasa`, archetypes, building catalogue, ships |
| `agents/` , `buildings/` | NPC houses and merchants; farm, mill, workshop, bodega, housing |
| `resources.py` | Goods, chains, `BASE_PRICES` |
| `fleet.py` | Fleets on the Caribbean map, pirate risk |

## Running
```bash
python play_server.py --player "Don Diego" --archetype hacendado   # play
python play_server.py --spectate                                   # watch (opens /spectate)
python cerebro/cerebro_cartagena.py --turns 5 --show-prompt        # brain only, in the console
```
Requires `flask`, `flask-cors`, `pillow` (asset builders), `matplotlib` (Caribbean map).

**Streaming:** add `http://localhost:5000/spectate?speed=12` as an OBS browser source at 1920×1080.
URL params: `speed` (seconds per turn), `auto=0` (start paused), `panel=0`, `crowd=N`. Keys: space, →, +/−.
The spectate view advances the simulation itself — do not also click "next turn" in the game UI while streaming.

## Agent brain (cerebro)
Starting point was El Cid's `cerebro_cid.py` v7 (`Games/el-cid-source/cerebro/`). Kept: one unified call for strategy + voice, numbers decoded into meaning before they reach the model, active flags, anti-repeat memory, prompt journal, graceful fallback. Changed: many speakers per call, fed in-process on a background thread, stdlib HTTP, several providers.

- Provider is chosen by `CEREBRO_PROVIDER` or the first key found: `GOOGLE_API_KEY` (gemini), `XAI_API_KEY` (xai), `ANTHROPIC_API_KEY` (anthropic). No key → `offline` (rule-written Spanish lines, free).
- Keys can live in a `.env` file in the project root (git-ignored).
- One model call per turn covers `CEREBRO_SPEAKERS` houses (default 4); the Governor speaks every 4th turn.
- Output per speaker: `PLAN / AVOID / MOOD / VOICE`. Today these are **commentary only** — they do not change what the house does.
- Every prompt and raw answer is appended to `logs/cerebro_journal.txt`.
- **Not yet verified against a live API** — only the offline path and the parser have been exercised.

**Next step (decisions):** add an `ACTION:` line from a whitelist (set price, hire/fire, hold/dump stock, dispatch ship) and apply it through the same hooks the player uses (`player_worker_target`, `player_price_targets` on `Building`).

## Art pipeline
- `static/characters.json` describes the sprite sheet (frame size, frames, directions, kinds). The client reads it, so art at any frame size drops in: replace `characters.png`, edit the JSON.
- Kinds: hacendado, campesino, artesano, mercader, monopolista, contrabandista, gobernador, vecino.
- `tileset.png` tile → sprite mapping lives in `TILE_SPRITES` / `ZONE_BUILDING_SPRITE` (duplicated in `play_server.py` and `spectate.html`).

## Architecture Notes
- **Config is the source of truth** for numeric constants — never hardcode magic numbers elsewhere.
- **Engine is orchestrator-only** — business logic lives in domain modules.
- Turn sequence: `hiring → production → pricing → market clearing → taxation`
- `turn_log` (returned by `engine.run_turn()`, appended to `engine.log`) is the contract for everything downstream: keys `turn, events, agent_actions, trades, market, town, governor, agents, world, fleets, …`. `market[good]` is a float price. Each agent dict carries `archetype, agent_type, gold, true_cash_flow, inventory, sold_last_turn, stm, buildings[…]`.

## Player Building Accounting (player.py)
- `PlayerBuilding._last_income` = actual net gold delta (revenue − costs − input buys)
- `agent._last_revenue` = sales income; `agent._last_cost` = wages + storage
- **Input purchases are NOT in `_last_cost`** — implied input spend = `_last_revenue − _last_cost − _last_income`

## Known UI/API Contracts (play_server.py)
- `/api/player/inventory` → `{"items": [...], "total_value": N, "standing_sells": [...]}`; frontend reads `d.items`
- `/end_run` POST saves `.txt` + `.html` to `logs/` ("Guardar Log")
- Player-owned mills and workshops do NOT auto-buy tools; supply them via Almacén (`is_player_owned` gate)
- `/api/map` serves `city_map.snapshot()`

## Gotchas
- `GAME_HTML` in `play_server.py` is an f-string: JS braces must be `{{` / `}}`. Put new front-end work in `static/` instead.
- Large edits to `play_server.py` / `player.py` have truncated the file before — make small targeted replacements and check the file still parses.
- `Casa.workers` is a read-only aggregate — set `agent.buildings[i].workers`.
- Server needs `--player "Name"` for player mode; inheritance runs in `start_server()`.
- Python ≤3.11: no backslashes inside f-string `{}`.

## Open problems
- **Balance:** long runs end with several finished goods pinned near −50% of base price (glut) and others at the cap; many houses report "no sales for N turns" from turn 3. Bread chain ratios, bodega over-accumulation and easy merchant arbitrage are still on the list from the April pivot notes.
- **Housing capacity** is still a stub (timber/brick chains are the fix).
- Agents in the game UI's own city canvas are still static dots; only `/spectate` animates them.

## Good practices
- Read `config.py` before adding any numeric constant
- Check `engine.py` turn order before adding side effects
- Production chain changes in `resources.py` must be reflected in `buildings/` and `config.py`
- Commit after each working change
