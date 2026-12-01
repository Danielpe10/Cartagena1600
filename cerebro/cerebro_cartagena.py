# -*- coding: utf-8 -*-
"""
cerebro_cartagena.py  --  Cartagena 1600 agent brain v1
=======================================================
Starting point: cerebro_cid.py v7 (El Cid, Warband).  What carries over:

  - UNIFIED PROMPT: one model call yields both the strategy and the voice.
    The voice is the character expressing the strategy, not a summary of it.
  - NO RAW NUMBERS: every figure is decoded into what it MEANS before it
    reaches the model (runway, glut, scarcity, idle workers...).
  - ACTIVE FLAGS: the few facts that must dominate the answer.
  - MEMORY ANTI-REPEAT: the last lines of each speaker are fed back.
  - JOURNAL: the exact prompt and the raw answer are logged for iteration.
  - GRACEFUL FALLBACK: a failed call never stalls the game.

What is new for Cartagena:

  - MANY SPEAKERS, ONE CALL: El Cid had one mind.  Here ~56 trading houses
    plus the Governor share a city, so each turn the brain picks the few
    with the most at stake and asks for all of them in a single call.
  - NO FILE WATCHING: the brain is imported by the play server and fed the
    turn log directly.  It works on a background thread.
  - PROVIDER-AGNOSTIC, STDLIB ONLY: Gemini (as in El Cid), xAI Grok,
    Anthropic, or "offline" (rule-written lines, no key, no cost).
  - MOOD: a one-word feeling per speaker that the spectate view can draw.
  - ACTION: one order per speaker (HOLD / PRICE / DUMP / HIRE / FIRE).  The
    host applies it through agent_actions.py, i.e. the same hooks the human
    player uses.  Set CEREBRO_ACTIONS=0 for commentary only.

Environment (or a .env file in the project root):
  CEREBRO_PROVIDER   gemini | xai | anthropic | offline   (default: first key found)
  GOOGLE_API_KEY / XAI_API_KEY / ANTHROPIC_API_KEY
  CEREBRO_MODEL      model id override
  CEREBRO_SPEAKERS   speakers per turn (default 4)
  CEREBRO_LANG       language of the VOICE line (default "Spanish")

Try it without the server:
  python cerebro/cerebro_cartagena.py --turns 5
"""

from __future__ import annotations

import json
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from house_memory import HouseMemory

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL_FILE = os.path.join(ROOT, "logs", "cerebro_journal.txt")


# =============================================================================
# SECTION 1 -- CONFIG
# =============================================================================

def _load_dotenv() -> None:
    """Read KEY=VALUE lines from <root>/.env without overriding real env vars."""
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    except OSError:
        pass


_load_dotenv()

DEFAULT_MODELS = {
    "gemini":    "gemini-2.5-flash",      # same model El Cid uses
    "anthropic": "claude-haiku-5-5",
    "xai":       "",                      # discovered from the account at first call
}
KEY_ENV = {
    "gemini":    "GOOGLE_API_KEY",
    "xai":       "XAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}
HTTP_TIMEOUT = 45


def pick_provider() -> str:
    forced = (os.environ.get("CEREBRO_PROVIDER") or "").strip().lower()
    if forced in ("gemini", "xai", "anthropic", "offline"):
        return forced
    for name, env in KEY_ENV.items():
        if os.environ.get(env):
            return name
    return "offline"


# =============================================================================
# SECTION 2 -- LOOKUP TABLES
# =============================================================================

GOOD_ES = {
    "raw_cotton": "algodón", "cloth": "tela", "clothing": "ropa",
    "sugar_cane": "caña", "molasses": "melaza", "rum": "ron",
    "tobacco_leaf": "hoja de tabaco", "cured_tobacco": "tabaco curado", "cigars": "cigarros",
    "cacao_beans": "cacao", "cacao_paste": "pasta de cacao", "chocolate": "chocolate",
    "grain": "grano", "flour": "harina", "bread": "pan",
    "livestock": "ganado", "cured_meat": "cecina", "sausages": "embutidos",
    "fresh_fish": "pescado", "salted_fish": "pescado salado", "smoked_fish": "pescado ahumado",
    "raw_indigo": "añil", "indigo_cake": "pan de añil", "indigo_dye": "tinte de añil",
    "quinine_bark": "quina", "dried_quina": "quina seca", "quina_extract": "extracto de quina",
    "gold_dust": "oro en polvo", "gold_bar": "lingotes de oro", "gold_coin": "moneda de oro",
    "iron_ore": "mineral de hierro", "iron_ingots": "hierro", "tools": "herramientas",
    "timber_log": "troncos", "cut_timber": "madera", "clay": "arcilla",
    "fired_brick": "ladrillo", "fine_linen": "lino fino", "wine_cask": "vino",
    "paper_bundle": "papel",
}

# Engine archetype label -> who this person is.  Kept short: persona is
# repeated for every speaker in the batch.
PERSONAS = {
    "Indigo Specialist":
        "Dyer who knows one trade better than anyone. Exacting, secretive about his "
        "vats, proud of his blue. Watches cloth prices and the weather on the river.",
    "Grande Hacienda":
        "Old-family landowner. Proud, patient, thinks in harvests and generations. "
        "Despises merchants but needs them. Fears a bad season and idle hands.",
    "Pequeño Agricultor":
        "Smallholder who works the land himself. Frugal, superstitious, one bad "
        "harvest from ruin. Talks about rain, bread and the price of grain.",
    "Efficient Producer":
        "Master artisan who runs a tight workshop. Counts every real, hates waste, "
        "trusts tools and trained hands over luck.",
    "Cautious Merchant":
        "Careful trader. Keeps a reserve, hates debt, would rather miss a profit "
        "than take a loss. Watches the prices every morning.",
    "Aggressive Speculator":
        "Gambler in a merchant's coat. Buys the dip, corners what he can, brags "
        "when it works and blames the Crown when it does not.",
    "Royal Monopolist":
        "Holder of a royal licence. Entitled, well connected, speaks of the King's "
        "interest when he means his own. Fears losing favour at the palace.",
    "Smuggler":
        "Contrabandist. Dry humour, trusts no one, knows every cove on the coast. "
        "Taxes and patrols are his weather.",
    "Gobernador":
        "Governor of Cartagena de Indias for the Crown. Balances the treasury, the "
        "garrison and a restless city. Formal, weary, answerable to Seville.",
}
DEFAULT_PERSONA = "Colonial trader of Cartagena. Practical, guarded, lives by the market."

# Sprite the spectate view should use for each archetype.
SPRITE_KIND = {
    "Grande Hacienda": "hacendado", "Pequeño Agricultor": "campesino",
    "Efficient Producer": "artesano", "Cautious Merchant": "mercader",
    "Aggressive Speculator": "mercader", "Royal Monopolist": "monopolista",
    "Smuggler": "contrabandista", "Gobernador": "gobernador",
    "Indigo Specialist": "artesano",
}

MOODS = ("triunfante", "contento", "calculador", "preocupado", "furioso", "desesperado")

BUILDING_ROLE = {
    "farm": "grows", "mill": "processes", "workshop": "manufactures",
    "bodega": "warehouses", "finisher": "finishes",
}


# =============================================================================
# SECTION 3 -- READING HELPERS
# =============================================================================

def _num(d: dict, key: str, default: float = 0.0) -> float:
    try:
        return float(d.get(key, default) or default)
    except (TypeError, ValueError):
        return default


def _base_prices() -> Dict[str, float]:
    try:
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        import resources
        return dict(resources.BASE_PRICES)
    except Exception:
        return {}


_BASE = _base_prices()


def _price_of(market: dict, good: str) -> Optional[float]:
    v = market.get(good)
    if isinstance(v, dict):
        v = v.get("price")
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# =============================================================================
# SECTION 4 -- NARRATIVE BUILDERS  (numbers -> meaning)
# =============================================================================

def _treasury_desc(gold: float, cost: float, bankrupt: bool) -> str:
    if bankrupt:
        return "BANKRUPT -- the house has failed"
    if cost <= 0.5:
        return "{:,.0f} PoE -- no running costs right now".format(gold)
    runway = gold / cost
    if runway >= 40:
        return "{:,.0f} PoE -- comfortable (~{:.0f} turns of costs in hand)".format(gold, runway)
    if runway >= 15:
        return "{:,.0f} PoE -- adequate (~{:.0f} turns of costs)".format(gold, runway)
    if runway >= 6:
        return "{:,.0f} PoE -- tight (~{:.0f} turns of costs)".format(gold, runway)
    return "{:,.0f} PoE -- CRITICAL, about {:.0f} turns from ruin".format(gold, max(runway, 0))


def _flow_desc(flow: float, revenue: float) -> str:
    if revenue <= 0 and flow < 0:
        return "sold nothing this turn, bleeding {:.0f} PoE".format(-flow)
    if flow > 150:
        return "excellent turn, +{:.0f} PoE net".format(flow)
    if flow > 20:
        return "profitable, +{:.0f} PoE net".format(flow)
    if flow >= -20:
        return "roughly break-even ({:+.0f} PoE)".format(flow)
    return "losing money, {:.0f} PoE net".format(flow)


def _price_desc(good: str, price: Optional[float], role: Optional[str] = None) -> str:
    """role: "sell" (the house makes this), "buy" (it is the house's input) or None.
    The words say whether the price is low or high and, when the role is known,
    whether that is good or bad FOR THIS HOUSE.  A cheap input is good news."""
    if price is None:
        return "{}: no market price".format(good)
    base = _BASE.get(good)
    if not base:
        return "{}: {:.2f} PoE".format(good, price)
    pct = 100.0 * (price - base) / base
    if pct <= -40:
        label, low, high = "FAR BELOW usual -- plentiful", True, False
    elif pct <= -15:
        label, low, high = "below usual", True, False
    elif pct < 15:
        label, low, high = "normal", False, False
    elif pct < 60:
        label, low, high = "above usual", False, True
    else:
        label, low, high = "FAR ABOVE usual -- the city is short", False, True
    note = ""
    if role == "buy":
        note = " [your INPUT: cheap is GOOD for you]" if low else (" [your INPUT: dear is BAD for you]" if high else " [your input]")
    elif role == "sell":
        note = " [you SELL this: judge by Margin below, not by this]"
    return "{}: {:.2f} PoE ({:+.0f}% vs usual) -- {}{}".format(good, price, pct, label, note)


def _happiness_desc(h: float) -> str:
    if h >= 0.75:
        return "content ({:.0%})".format(h)
    if h >= 0.55:
        return "uneasy but calm ({:.0%})".format(h)
    if h >= 0.40:
        return "discontented ({:.0%}) -- growth has stalled".format(h)
    return "ANGRY ({:.0%}) -- unrest is possible".format(h)


def _workers_desc(workers: int, cap: int) -> str:
    if cap <= 0:
        return "employs no one (pure trader)"
    if workers <= 0:
        return "NO ONE EMPLOYED -- nothing is being made (room for {})".format(cap)
    if workers >= cap * 0.8:
        return "{} hands employed, all busy -- nearly at the limit of {}".format(workers, cap)
    return "{} hands employed, all busy -- room to hire {} more".format(workers, cap - workers)


def _sim_tables() -> Tuple[dict, float, float]:
    try:
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        import resources, config
        return dict(resources.RECIPES), float(config.WORKER_UPKEEP), float(config.NPC_PRODUCTIVITY_MULT)
    except Exception:
        return {}, 1.5, 2.0


_RECIPES, _UPKEEP, _NPC_YIELD = _sim_tables()
_STAGE_IDX = {"farm": 0, "mill": 1, "workshop": 2}


def _output_of(b: dict) -> Optional[str]:
    keys = list((b.get("ask_prices") or {}).keys())
    idx = _STAGE_IDX.get(str(b.get("building_type", "")))
    return keys[idx] if idx is not None and idx < len(keys) else None


def _economics(agent: dict, tl: dict) -> Tuple[List[str], Dict[str, str]]:
    """What one more unit earns this house, whether buyers took everything, and
    who else sells the same thing.  Returns (lines, role of each good)."""
    market = tl.get("market") or {}
    inv = agent.get("inventory") or {}
    sold = agent.get("sold_last_turn") or {}
    lines: List[str] = []
    roles: Dict[str, str] = {}
    for b in agent.get("buildings") or []:
        out = _output_of(b)
        if not out:
            continue
        roles[out] = "sell"
        ask = float((b.get("player_price_targets") or {}).get(out)          # an order in force
                    or (b.get("ask_prices") or {}).get(out) or _price_of(market, out) or 0.0)
        recipe = _RECIPES.get(out) or {}
        per = max(1.0, float(recipe.get("output_qty", 1) or 1))
        made = float((b.get("production_this_turn") or {}).get(out, 0.0) or 0.0)
        hands = int(_num(b, "workers"))
        # Units actually made per batch of inputs: skill and tools multiply the
        # recipe's output, so the input cost of one unit is well below the recipe's.
        # (Until Dec 2026 this used the bare recipe and reported losses on a
        # house that was earning 400 PoE a turn.)
        batches = hands // max(1, int(recipe.get("workers", 1) or 1))
        yield_mult = made / (batches * per) if (made > 0 and batches > 0) else _NPC_YIELD
        in_cost, parts = 0.0, []
        for g, q in (recipe.get("inputs") or {}).items():
            roles.setdefault(g, "buy")
            c = float(q) * float(_price_of(market, g) or _BASE.get(g, 0.0)) / (per * max(0.5, yield_mult))
            in_cost += c
            parts.append("{} {:.1f}".format(g, c))
        wage = hands * _UPKEEP / made if made > 0 else float(recipe.get("workers", 1) or 1) * _UPKEEP / per
        margin = ask - in_cost - wage
        verdict = ("EVERY UNIT SOLD IS PROFIT: making and selling more pays" if margin > 0.15 * max(ask, 0.01)
                   else "thin: barely worth making" if margin > 0 else "LOSES MONEY on every unit at this price")
        lines.append("Margin:     one {} sells for {:.1f}; costs {}wages {:.1f} -> {:+.1f} PoE each. {}".format(
            out, ask, (", ".join(parts) + ", ") if parts else "", wage, margin, verdict))
        left, got = float(inv.get(out, 0.0) or 0.0), float(sold.get(out, 0.0) or 0.0)
        if made <= 0 and hands <= 0:
            lines.append("Output:     made 0 {} this turn (no hands). Sold {:.0f}, {:.0f} left in store.".format(out, got, left))
        elif got > 0 and (left < 1.0 or left < 0.15 * max(made, got)):
            lines.append("Output:     made {:.0f} {}, sold {:.0f}, {:.0f} left -> SOLD OUT: buyers would have taken more.".format(made, out, got, left))
        elif got > 0:
            lines.append("Output:     made {:.0f} {}, sold {:.0f}, {:.0f} left unsold -> buyers did not take all of it at this price.".format(made, out, got, left))
        else:
            lines.append("Output:     made {:.0f} {}, sold NONE, {:.0f} in store -> price too high, or no buyers.".format(made, out, left))
        rivals = []
        for other in tl.get("agents") or []:
            if other.get("name") == agent.get("name") or other.get("bankrupt"):
                continue
            for ob in other.get("buildings") or []:
                if _output_of(ob) == out:
                    rivals.append((float((ob.get("ask_prices") or {}).get(out) or 0.0), other.get("name", "?")))
        rivals.sort()
        lines.append("Rivals:     " + ("; ".join("{} asks {:.1f}".format(n, a) for a, n in rivals[:3])
                                       if rivals else "nobody else sells {} -- you set the price".format(out)))
    return lines, roles


def _worth(agent: dict, market: Optional[dict] = None) -> float:
    """Cash plus stock at today's market price (not the usual price: unsold gluts are not riches)."""
    def px(g):
        p = _price_of(market or {}, g)
        return float(p) if p is not None else _BASE.get(g, 0.0)
    return _num(agent, "gold") + sum(float(q or 0) * px(g) for g, q in (agent.get("inventory") or {}).items())


# =============================================================================
# SECTION 5 -- CONTEXT BUILDERS
# =============================================================================

def build_city_context(tl: dict) -> Dict[str, Any]:
    town = tl.get("town") or {}
    gov = tl.get("governor") or {}
    market = tl.get("market") or {}
    agents = tl.get("agents") or []

    movers = []
    for good in market:
        p = _price_of(market, good)
        base = _BASE.get(good)
        if p is None or not base:
            continue
        movers.append((abs(p - base) / base, good, p))
    movers.sort(reverse=True)

    events = []
    for ev in (tl.get("events") or [])[:8]:
        name = str(ev.get("name", "")).strip()
        desc = str(ev.get("description", "")).strip()
        if name in ("CROWN", "IMPORT") and len(events) >= 3:
            continue
        events.append("{}: {}".format(name, desc[:160]))

    fleets = tl.get("fleets") or []
    at_sea = sum(1 for f in fleets if f.get("state") == "sailing")
    attacked = sum(1 for f in fleets if f.get("attack_log"))

    return {
        "turn": tl.get("turn", 0),
        "population": int(_num(town, "population")),
        "tier": town.get("tier_name", "city"),
        "happiness": _happiness_desc(_num(town, "happiness")),
        "happiness_raw": _num(town, "happiness"),
        "idle_workers": int(_num(town, "available_workers")),
        "tax": "{:.1%}".format(_num(gov, "tax_rate")),
        "treasury": "{:,.0f} PoE".format(_num(gov, "treasury")),
        "treasury_raw": _num(gov, "treasury"),
        "bankrupt_houses": sum(1 for a in agents if a.get("bankrupt")),
        "houses": len(agents),
        "movers": [_price_desc(g, p) for _, g, p in movers[:6]],
        "events": events[:6],
        "ships_at_sea": at_sea,
        "ships_attacked": attacked,
    }


def build_agent_context(agent: dict, tl: dict) -> Dict[str, Any]:
    market = tl.get("market") or {}
    gold = _num(agent, "gold")
    cost = _num(agent, "cost_this_turn")
    rev = _num(agent, "revenue_this_turn")
    flow = _num(agent, "true_cash_flow")
    bankrupt = bool(agent.get("bankrupt"))
    workers = int(_num(agent, "workers"))
    cap = int(_num(agent, "worker_cap"))
    buildings = agent.get("buildings") or []

    # What the house does, and which goods it cares about.
    goods: List[str] = []
    trade_parts = []
    nosale = overstock = 0
    for b in buildings:
        btype = str(b.get("building_type", ""))
        chain = str(b.get("chain", ""))
        trade_parts.append("{} ({})".format(BUILDING_ROLE.get(btype, btype), chain or btype))
        for g in (b.get("production_this_turn") or {}):
            if g not in goods:
                goods.append(g)
        nosale = max(nosale, int(_num(b, "nosale_streak")))
        overstock = max(overstock, int(_num(b, "overstock_streak")))
    inv = agent.get("inventory") or {}
    for g, q in sorted(inv.items(), key=lambda kv: -float(kv[1] or 0)):
        if g not in goods:
            goods.append(g)
    sold = agent.get("sold_last_turn") or {}
    for g in sold:
        if g not in goods:
            goods.append(g)
    goods = goods[:4]

    # What it can set a price on: the output good of each building.
    outputs: List[str] = []
    sells = []
    for b in buildings:
        keys = list((b.get("ask_prices") or {}).keys())
        idx = {"farm": 0, "mill": 1, "workshop": 2}.get(str(b.get("building_type", "")))
        if idx is not None and idx < len(keys) and keys[idx] not in outputs:
            outputs.append(keys[idx])
            _order = (b.get("player_price_targets") or {}).get(keys[idx])
            sells.append("{} (asking {:.2f}{})".format(
                keys[idx], float(_order or b["ask_prices"][keys[idx]]), ", by your order" if _order else ""))

    inv_str = ", ".join("{:.0f} {}".format(q, g) for g, q in
                        sorted(inv.items(), key=lambda kv: -float(kv[1] or 0))[:5]) or "empty"
    sold_str = ", ".join("{:.0f} {}".format(q, g) for g, q in sold.items()) or "nothing"
    actions = [str(a)[:110] for a in (tl.get("agent_actions") or {}).get(agent.get("name"), [])][:4]

    flags = []
    runway = gold / cost if cost > 0.5 else 999
    if bankrupt:
        flags.append("CRITICAL: the house is bankrupt. Everything is lost or about to be.")
    elif runway < 6:
        flags.append("EMERGENCY: about {:.0f} turns of money left. Cash before ALL else.".format(runway))
    if nosale >= 3 and not bankrupt:
        flags.append("GLUT: nothing sold for {} turns running. Stock is rotting in the yard.".format(nosale))
    if overstock >= 3:
        flags.append("OVERSTOCK: warehouse over target for {} turns.".format(overstock))
    if cap > 0 and workers == 0 and not bankrupt:
        flags.append("IDLE: every worker has been let go.")
    if agent.get("active_loans"):
        flags.append("DEBT: {} loan(s) outstanding.".format(len(agent["active_loans"])))
    if flow > 150:
        flags.append("WINDFALL: an unusually good turn (+{:.0f} PoE).".format(flow))

    archetype = str(agent.get("archetype") or "")
    _econ_lines, _roles = _economics(agent, tl)
    return {
        "name": agent.get("name", "?"),
        "archetype": archetype,
        "kind": "mercader" if agent.get("agent_type") == "merchant" and archetype not in SPRITE_KIND
                else SPRITE_KIND.get(archetype, "mercader"),
        "persona": PERSONAS.get(archetype, DEFAULT_PERSONA),
        "trade": "; ".join(trade_parts) or ("ship-owning merchant" if agent.get("agent_type") == "merchant" else "trader"),
        "treasury": _treasury_desc(gold, cost, bankrupt),
        "flow": _flow_desc(flow, rev),
        "workers": _workers_desc(workers, cap),
        "inventory": inv_str,
        "sold": sold_str,
        "prices": [_price_desc(g, _price_of(market, g), _roles.get(g)) for g in goods],
        "economics": _econ_lines,
        "actions": actions,
        "flags": flags,
        "sells": sells,
        "_outputs": outputs, "_workers": workers, "_cap": cap,
        # raw values for the offline writer and for speaker selection
        "_gold": gold, "_flow": flow, "_rev": rev, "_runway": runway,
        "_bankrupt": bankrupt, "_nosale": nosale, "_idle": cap > 0 and workers == 0,
        "_goods": goods,
        "_ships": int(_num(agent, "ships_owned")),
    }


def build_governor_context(tl: dict, city: dict) -> Dict[str, Any]:
    gov = tl.get("governor") or {}
    flags = []
    if city["happiness_raw"] < 0.40:
        flags.append("DANGER: the city is angry. Bread and order before revenue.")
    if city["treasury_raw"] < 300:
        flags.append("EMERGENCY: the royal treasury is nearly empty.")
    if city["bankrupt_houses"] > 0:
        flags.append("TENSION: {} trading house(s) have failed.".format(city["bankrupt_houses"]))
    if city["ships_attacked"] > 0:
        flags.append("THREAT: pirates have struck {} of our fleets.".format(city["ships_attacked"]))
    return {
        "name": "El Gobernador",
        "archetype": "Gobernador",
        "kind": "gobernador",
        "persona": PERSONAS["Gobernador"],
        "trade": "governs the city and the royal treasury",
        "treasury": "royal treasury " + city["treasury"],
        "flow": "sales tax at {}; guards {:.0f}, patrols {:.0f}, sanitation {:.0f} PoE this turn".format(
            city["tax"], _num(gov, "guards_spend"), _num(gov, "patrols_spend"), _num(gov, "sanitation_spend")),
        "workers": "{:,} idle workers in a city of {:,}".format(city["idle_workers"], city["population"]),
        "inventory": "n/a",
        "sold": "n/a",
        "prices": city["movers"][:3],
        "actions": [],
        "flags": flags,
        "sells": [], "_outputs": [], "_workers": 0, "_cap": 0,
        "_gold": city["treasury_raw"], "_flow": 0.0, "_rev": 0.0, "_runway": 999,
        "_bankrupt": False, "_nosale": 0, "_idle": False, "_goods": [], "_ships": 0,
        "_governor": True, "_angry": city["happiness_raw"] < 0.40,
    }


# =============================================================================
# SECTION 6 -- WORLD KNOWLEDGE
# =============================================================================

WORLD_KNOWLEDGE = """
================================================================================
CARTAGENA DE INDIAS, c. 1600 -- HOW THIS WORLD WORKS
================================================================================
Walled Spanish port on the Caribbean. Money is the peso de ocho (PoE).

--- THE ECONOMY ---
Chains run raw -> processed -> finished: cotton -> cloth -> clothing;
cane -> molasses -> rum; tobacco leaf -> cured -> cigars; cacao -> paste ->
chocolate; grain -> flour -> bread; livestock -> cured meat -> sausages;
fish -> salted -> smoked; indigo, quina, gold and iron likewise.
Farms need land, rain and hands. Mills and workshops need inputs, hands and tools.
Every worker costs upkeep each turn whether or not anything sells.
One open market clears each turn. A glut collapses the price; scarcity spikes it.
Merchants ship goods to Havana, Portobelo, Veracruz, Lima and Seville for a
premium, at the risk of pirates. The Crown's escort lowers that risk.

--- THE CITY ---
The Governor sets the sales tax and spends on guards, patrols, sanitation and
housing. Hungry or crowded people grow unhappy; an unhappy city stops growing.
Bread, fish and meat are what the poor buy first.

--- WHAT A HOUSE CAN ACTUALLY DO ---
Hire or dismiss hands. Raise or cut its asking price. Dump stock. Or change nothing.
Nothing else: a house cannot yet buy inputs by order, build, borrow or send ships.
More hands make more goods, but only up to what the inputs and the buyers allow.
================================================================================
"""


# =============================================================================
# SECTION 7 -- UNIFIED PROMPT BUILDER  (one call, many speakers)
# =============================================================================

def build_unified_prompt(city: dict, speakers: List[dict], memory: Dict[str, deque], lang: str) -> str:
    lines = [WORLD_KNOWLEDGE.strip(), ""]
    lines.append("=" * 80)
    lines.append("CITY STATE -- TURN {} -- LIVE DATA".format(city["turn"]))
    lines.append("=" * 80)
    lines.append("City:             {} of {:,} souls".format(city["tier"], city["population"]))
    lines.append("Mood of the city: {}".format(city["happiness"]))
    lines.append("Idle workers:     {:,}".format(city["idle_workers"]))
    lines.append("Crown:            sales tax {}, treasury {}".format(city["tax"], city["treasury"]))
    lines.append("Trading houses:   {} active, {} bankrupt".format(
        city["houses"] - city["bankrupt_houses"], city["bankrupt_houses"]))
    lines.append("Ships at sea:     {} ({} attacked by pirates)".format(city["ships_at_sea"], city["ships_attacked"]))
    lines.append("")
    lines.append("-- PRICES FURTHEST FROM USUAL --")
    lines.extend(city["movers"] or ["(market is quiet)"])
    lines.append("")
    lines.append("-- NEWS THIS TURN --")
    lines.extend(city["events"] or ["(nothing of note)"])
    lines.append("")
    lines.append("=" * 80)
    lines.append("SPEAKERS")
    lines.append("=" * 80)
    for sp in speakers:
        lines.append("### {}".format(sp["name"]))
        lines.append("Who:        {} -- {}".format(sp["archetype"], sp["persona"]))
        lines.append("Business:   {}".format(sp["trade"]))
        lines.append("Money:      {}".format(sp["treasury"]))
        lines.append("This turn:  {}".format(sp["flow"]))
        lines.append("Labour:     {}".format(sp["workers"]))
        lines.append("In store:   {}".format(sp["inventory"]))
        lines.append("Sold:       {}".format(sp["sold"]))
        lines.append("Can price:  {}".format(", ".join(sp["sells"]) if sp["sells"] else "nothing (no ACTION but HOLD)"))
        for p in sp["prices"]:
            lines.append("Price:      {}".format(p))
        lines.extend(sp.get("economics") or [])
        if sp.get("_score"):
            lines.append("Standing:   {}".format(sp["_score"]))
        for a in sp["actions"]:
            lines.append("House log:  {}".format(a))
        lines.append("FLAGS:      {}".format(" | ".join(sp["flags"]) if sp["flags"] else "none"))
        if sp.get("_cast"):
            # Echoing old lines back made the model copy them. Give openings to avoid instead.
            used = sorted({" ".join(v.split()[:3]) for v in list(memory.get(sp["name"], []))[-5:]})
            lines.append("Voice:      do not open with: {}".format("; ".join(used) if used else "(nothing yet)"))
            lines.append("")
            lines.extend(sp.get("_tabs") or [])
        else:
            recent = list(memory.get(sp["name"], []))[-3:]
            lines.append("Do NOT repeat: {}".format(" / ".join(recent) if recent else "none -- fresh thoughts welcome"))
        lines.append("")
    lines.append("== YOUR TASK ==")
    lines.append("For EACH speaker you are both their steward and the person themself.")
    lines.append("First decide the correct move. Then express it as that person.")
    lines.append("")
    lines.append("Output EXACTLY this block for every speaker, in the order given, no other text:")
    lines.append("")
    lines.append("### <speaker name exactly as written above>")
    if any(sp.get("_cast") for sp in speakers):
        lines.append("PLAN: [KEEP -- if 'Your plan' still stands. Otherwise a NEW plan in one line: the goal, the")
        lines.append("       steps over the coming turns, then 'UNTIL' and the fact that would make you drop it.]")
    else:
        lines.append("PLAN: [One specific move for the next 1-3 turns. Name goods, prices, head counts.]")
    lines.append("AVOID: [The single biggest risk right now. One sentence.]")
    lines.append("ACTION: [exactly one order, in this grammar, nothing else on the line:")
    lines.append("         HOLD  |  PRICE <good> <+N or -N>%  |  DUMP <good>  |  HIRE <n>  |  FIRE <n>")
    lines.append("         <good> must be one listed under 'Can price' for that speaker, written as shown.")
    lines.append("         Price moves are capped at 30%, head-count moves at 10. It must match the PLAN.]")
    lines.append("MOOD: [exactly one of: {}]".format(", ".join(MOODS)))
    lines.append("VOICE: [In {}. First person, one sentence, max 18 words, no quotation marks.".format(lang))
    lines.append("        Spoken to a clerk, a rival, the workers, or God. NOT a summary of the plan --")
    lines.append("        how this person FEELS about the most pressing thing.]")
    lines.append("")
    lines.append("Rules:")
    lines.append("- A FLAG outranks everything else for that speaker.")
    lines.append("- If money is CRITICAL the plan is about cash: cut hands, dump stock, or borrow.")
    lines.append("- Judge by 'Margin' and 'Output', not by a price being below usual. A positive margin that")
    lines.append("  SELLS OUT means hire and make more. Cut hands only if units lose money or pile up unsold.")
    lines.append("- A house with no hands makes nothing and earns nothing. Firing everyone is ruin, not thrift.")
    lines.append("- A price cut is only worth it if total takings rise. If you cut and takings did not rise,")
    lines.append("  the city cannot absorb more: stop cutting, and make less or raise the price instead.")
    if any(sp.get("_cast") for sp in speakers):
        lines.append("- GOAL: end with more worth than your rivals. 'Standing' shows how you are doing.")
        lines.append("- Your orders STAY IN FORCE until you change them. HOLD means: change nothing.")
        lines.append("- Read YOUR MEMORY before deciding. The Trend table and 'What the numbers show' are facts.")
        lines.append("  Follow your own Lessons unless the Trend now contradicts one.")
        lines.append("- Keep your plan (PLAN: KEEP) until its UNTIL condition is met or the Trend proves it wrong.")
        lines.append("  Changing plan every turn is how houses fail.")
        lines.append("- VOICE: speak of something new each turn -- a rival by name, the workers, the Governor,")
        lines.append("  the weather, God, a debt, a ship. Never the same complaint twice.")
        lines.append("- One ACTION per turn. The PLAN may span several turns; the ACTION is its next step only.")
    else:
        lines.append("- The ACTION is really carried out and lasts about three turns. HOLD is a fine answer.")
    lines.append("- Speakers know each other. They may name a rival or the Governor.")
    lines.append("- Period voice, c. 1600. No modern words. No numbers in the VOICE unless natural.")
    i_city = next(i for i, l in enumerate(lines) if l.startswith("CITY STATE --")) - 1
    i_task = lines.index("== YOUR TASK ==")
    ordered = lines[:i_city] + lines[i_task:] + [""] + lines[i_city:i_task]
    ordered.append("Answer now, for: {}".format(", ".join(sp["name"] for sp in speakers)))
    return "\n".join(ordered)


# =============================================================================
# SECTION 8 -- OUTPUT PARSER
# =============================================================================

_FIELDS = ("PLAN", "AVOID", "ACTION", "MOOD", "VOICE")


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9áéíóúñü]+", "", name.lower())


def parse_output(raw: str, names: List[str]) -> Dict[str, dict]:
    """
    Split the model's answer into {speaker name: {plan, avoid, mood, voice}}.
    Tolerates numbering, bold marks and missing speakers.
    """
    wanted = {_norm(n): n for n in names}
    out: Dict[str, dict] = {}
    current = None
    last_field = None
    for line in raw.splitlines():
        s = line.strip().strip("*").strip()
        if not s:
            continue
        if s.startswith("#"):
            key = _norm(re.sub(r"^#+\s*\d*[.)]?\s*", "", s))
            current = wanted.get(key)
            if current is None:
                for k, n in wanted.items():
                    if k and (k in key or key in k):
                        current = n
                        break
            if current is not None:
                out[current] = {"plan": "", "avoid": "", "action": "", "mood": "", "voice": ""}
            last_field = None
            continue
        if current is None:
            continue
        m = re.match(r"^\**(PLAN|AVOID|ACTION|MOOD|VOICE)\**\s*:\s*(.*)$", s, flags=re.I)
        if m:
            last_field = m.group(1).lower()
            out[current][last_field] = m.group(2).strip().strip("[]").strip()
        elif last_field in ("plan", "voice", "avoid"):
            out[current][last_field] += " " + s
    for name, d in out.items():
        mood = _norm(d["mood"])
        d["mood"] = next((m for m in MOODS if m in mood), "calculador")
        d["voice"] = d["voice"].strip().strip('"').strip("“”").strip()
    return {n: d for n, d in out.items() if d["voice"]}


# =============================================================================
# SECTION 9 -- OFFLINE WRITER  (no key, no cost; also the fallback)
# =============================================================================

def _g(good: str) -> str:
    return GOOD_ES.get(good, good.replace("_", " "))


def offline_thought(sp: dict, city: dict, rng: random.Random, recent: List[str]) -> dict:
    good = _g(sp["_outputs"][0]) if sp.get("_outputs") else (_g(sp["_goods"][0]) if sp["_goods"] else "género")
    if sp.get("_governor"):
        if sp.get("_angry"):
            mood, plan, avoid = "preocupado", "Subir el gasto en sanidad y vivienda antes de tocar la alcabala.", "Un motín por el pan."
            voices = ["El pueblo murmura en la plaza; que no falte el pan o faltará la paz.",
                      "Sevilla pide cuentas y Cartagena pide pan; hoy atiendo a Cartagena.",
                      "Doblad la guardia en el mercado, y que nadie alce la voz ni el precio."]
        elif sp["_gold"] < 300:
            mood, plan, avoid = "preocupado", "Recortar patrullas un turno y sostener la alcabala.", "Dejar la costa sin escolta."
            voices = ["Las arcas del Rey suenan a hueco; cada peso ha de rendir por dos.",
                      "Sin plata no hay guardia, y sin guardia no hay ciudad."]
        else:
            mood, plan, avoid = "calculador", "Mantener la alcabala y reforzar la escolta de la flota.", "Confiarse con los piratas."
            voices = ["La ciudad respira; aprovechemos la calma para reforzar las murallas.",
                      "Que salga la flota bien escoltada: lo que llega a La Habana vuelve en plata.",
                      "Orden en el puerto y cuentas claras, así se sirve a Su Majestad."]
    elif sp["_bankrupt"]:
        mood, plan, avoid = "desesperado", "Liquidar existencias y buscar quien compre la casa.", "Deber más de lo que se tiene."
        voices = ["Todo lo que levantó mi padre cabe hoy en un baúl.",
                  "Cerrad las puertas; ya no queda qué vender ni a quién.",
                  "Dios me dio la casa y el mercado me la quitó."]
    elif sp["_runway"] < 6:
        mood, plan, avoid = "desesperado", "Despedir brazos y vender {} al precio que den.".format(good), "Quedarse sin caja en pocas semanas."
        voices = ["Vended {} a como paguen; prefiero poco hoy que nada mañana.".format(good),
                  "Me quedan semanas de plata, no meses; cada jornal me pesa.",
                  "Que nadie fíe a nadie: en esta casa se cobra al contado.",
                  "Cuento las monedas dos veces y siempre salen menos.",
                  "Si la flota no trae comprador para {}, cierro antes de Pascua.".format(good),
                  "El prestamista ya me saluda por mi nombre; mala señal."]
    elif sp["_nosale"] >= 3:
        mood, plan, avoid = "furioso", "Bajar el precio de {} y recortar la producción.".format(good), "Seguir llenando el almacén sin comprador."
        voices = ["Tres semanas con existencias de {} y ni un comprador; esto no es mercado, es castigo.".format(good),
                  "Bajad el precio de {}, que se pudre antes de venderse.".format(good),
                  "Mis almacenes revientan y la plaza me da la espalda.",
                  "Hasta los ratones se cansan de tanto {} sin vender.".format(good),
                  "Quien quiera {}, que venga: hoy se regatea.".format(good)]
    elif sp["_idle"]:
        mood, plan, avoid = "preocupado", "Volver a contratar en cuanto suba el precio de {}.".format(good), "Perder a los mejores oficiales."
        voices = ["El taller en silencio me cuesta más sueño que el jornal.",
                  "Mandé a todos a casa; volverán cuando el precio de {} valga la pena.".format(good)]
    elif sp["_flow"] > 150:
        mood, plan, avoid = "triunfante", "Reinvertir la ganancia en más {} y otra nave.".format(good), "Creer que la racha dura siempre."
        voices = ["¡Buena semana! Que corra el vino y se doblen los pedidos de {}.".format(good),
                  "La plaza paga lo que pido; así da gusto madrugar.",
                  "Anotad esta semana en el libro con tinta buena.",
                  "Hoy invito yo en la taberna: {} se vendió hasta el último fardo.".format(good),
                  "Pedid otro almacén, que este se nos queda chico."]
    elif sp["_flow"] > 20:
        mood, plan, avoid = "contento", "Sostener el precio de {} y contratar dos brazos más.".format(good), "Sobreproducir y hundir el precio."
        voices = ["Se vende {} y entra la plata; no pido más.".format(good),
                  "Negocio tranquilo, cuentas limpias. Sigamos así.",
                  "Ni mucho ni poco: lo justo para dormir en paz.",
                  "La semana cierra con saldo a favor; demos gracias y sigamos.",
                  "Buen género, buen precio, buen cliente: hoy tocaron los tres."]
    elif sp["_flow"] < -20:
        mood, plan, avoid = "preocupado", "Recortar jornales y revisar el precio de {}.".format(good), "Sangrar plata turno tras turno."
        voices = ["Otra semana pagando jornales sin ver un peso de vuelta.",
                  "Con {} no saco ni para el sebo de las velas.".format(good),
                  "Habrá que apretar el cinto, y el de los mozos también.",
                  "El libro de cuentas sangra; algo hay que cortar.",
                  "Mucho trajín en la casa y poca plata en el arca."]
    else:
        mood, plan, avoid = "calculador", "Esperar y vigilar el precio de {}.".format(good), "Moverse antes de tiempo."
        voices = ["Ni gano ni pierdo; observo la plaza y espero mi hora.",
                  "Paciencia: el que corre en este puerto tropieza.",
                  "Veamos qué trae la flota antes de mover un real.",
                  "Hoy escucho más de lo que hablo; en la plaza se aprende.",
                  "Ni compro ni vendo hasta ver por dónde sopla el viento."]
    heads = {r[:16] for r in recent}                        # the same opening from another mouth is still a repeat
    fresh = ([v for v in voices if v not in recent and v[:16] not in heads]
             or [v for v in voices if v not in recent])
    if not fresh:                                           # everything was said lately: take what was said longest ago
        last = lambda v: max(i for i, r in enumerate(recent) if r == v)
        oldest = min(last(v) for v in voices)
        fresh = [v for v in voices if last(v) == oldest]
    return {"plan": plan, "avoid": avoid, "action": offline_action(sp), "mood": mood, "voice": rng.choice(fresh)}


def offline_action(sp: dict) -> str:
    """The order that goes with the offline writer's plan."""
    out = sp["_outputs"][0] if sp.get("_outputs") else None
    workers, cap = sp.get("_workers", 0), sp.get("_cap", 0)
    if sp.get("_governor") or sp["_bankrupt"]:
        return "HOLD"
    if sp["_runway"] < 6:
        return "FIRE {}".format(max(1, workers // 3)) if workers > 0 else ("DUMP {}".format(out) if out else "HOLD")
    if sp["_nosale"] >= 3 and out:
        return "PRICE {} -15%".format(out)
    if sp["_idle"]:
        return "HIRE 2"
    if sp["_flow"] > 150:
        return "HIRE 3" if workers < cap else ("PRICE {} +5%".format(out) if out else "HOLD")
    if sp["_flow"] > 20 and out:
        return "PRICE {} +5%".format(out)
    if sp["_flow"] < -20 and workers > 2:
        return "FIRE 2"
    return "HOLD"


# =============================================================================
# SECTION 10 -- PROVIDERS  (stdlib HTTP only)
# =============================================================================

def _http_json(url: str, headers: dict, body: Optional[dict] = None) -> dict:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        raise RuntimeError("HTTP {} from {}: {}".format(e.code, url.split("?")[0], detail))


def call_gemini(prompt: str, model: str) -> str:
    key = os.environ.get("GOOGLE_API_KEY", "")
    url = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent".format(model)
    d = _http_json(url, {"Content-Type": "application/json", "x-goog-api-key": key},
                   {"contents": [{"parts": [{"text": prompt}]}]})
    return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip()


_xai_model_cache: List[str] = []

# Tokens of the most recent model call: {"in": n, "out": n, "model": id}. Filled by
# providers that report usage (xai today); read by Cerebro for the spend ledger.
LAST_USAGE: Dict[str, Any] = {}


def _xai_default_model(key: str) -> str:
    """Ask the account which models it has; prefer a fast/cheap text model."""
    if _xai_model_cache:
        return _xai_model_cache[0]
    d = _http_json("https://api.x.ai/v1/models", {"Authorization": "Bearer " + key})
    ids = [m.get("id", "") for m in d.get("data", [])]
    text = [i for i in ids if "imag" not in i and "vision" not in i and "video" not in i] or ids
    pick = next((i for i in text if "fast" in i), None) or next((i for i in text if "mini" in i), None) or text[0]
    _xai_model_cache.append(pick)
    return pick


def call_xai(prompt: str, model: str) -> str:
    key = os.environ.get("XAI_API_KEY", "")
    model = model or _xai_default_model(key)
    d = _http_json("https://api.x.ai/v1/chat/completions",
                   {"Content-Type": "application/json", "Authorization": "Bearer " + key},
                   {"model": model, "messages": [{"role": "user", "content": prompt}]})
    u = d.get("usage") or {}
    LAST_USAGE.clear()
    LAST_USAGE.update({"in": int(u.get("prompt_tokens", 0) or 0),
                       "out": int(u.get("completion_tokens", 0) or 0), "model": model})
    return d["choices"][0]["message"]["content"].strip()


def call_anthropic(prompt: str, model: str) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    d = _http_json("https://api.anthropic.com/v1/messages",
                   {"Content-Type": "application/json", "x-api-key": key,
                    "anthropic-version": "2023-06-01"},
                   {"model": model, "max_tokens": 1200,
                    "messages": [{"role": "user", "content": prompt}]})
    return "".join(b.get("text", "") for b in d.get("content", [])).strip()


PROVIDER_CALLS = {"gemini": call_gemini, "xai": call_xai, "anthropic": call_anthropic}


# =============================================================================
# SECTION 11 -- CEREBRO CLASS
# =============================================================================

class Cerebro:
    """
    Feed it turn logs with submit(); read what the city is thinking with
    thoughts_since().  All model traffic happens on a background thread, so a
    slow or failed call never blocks the simulation.
    """

    def __init__(self, provider: Optional[str] = None, speakers_per_turn: Optional[int] = None,
                 governor_every: int = 4, seed: int = 1600, background: bool = True,
                 cast: Optional[List[str]] = None, budget_usd: Optional[float] = None):
        self.provider = provider or pick_provider()
        # Cast: when set, ONLY these houses are model-driven; they decide every
        # turn and every other house runs on its rules (design doc, decision 2).
        _env_cast = [c.strip() for c in os.environ.get("CEREBRO_CAST", "").split(",") if c.strip()]
        self.cast: List[str] = list(cast) if cast is not None else _env_cast
        # Spend guard (design doc, gate 7). Prices are USD per 1M tokens; the
        # defaults are a deliberately high estimate, so the stop comes early.
        self.budget_usd = float(budget_usd if budget_usd is not None else os.environ.get("CEREBRO_BUDGET_USD", "2.0"))
        self.price_in   = float(os.environ.get("CEREBRO_PRICE_IN",  "2.0"))
        self.price_out  = float(os.environ.get("CEREBRO_PRICE_OUT", "6.0"))
        self.model = os.environ.get("CEREBRO_MODEL") or DEFAULT_MODELS.get(self.provider, "")
        self.lang = os.environ.get("CEREBRO_LANG", "Spanish")
        self.speakers_per_turn = speakers_per_turn or int(os.environ.get("CEREBRO_SPEAKERS", "4"))
        self.governor_every = governor_every
        self.memory: Dict[str, deque] = {}
        self.last_spoke: Dict[str, int] = {}
        self.thoughts: deque = deque(maxlen=300)
        self._next_id = 1
        self._rng = random.Random(seed)
        self._lock = threading.Lock()
        self._pending: Optional[dict] = None
        self._wake = threading.Event()
        # Cast houses: what they ordered, what came of it, their plan and standing.
        self.mem: Dict[str, HouseMemory] = {}
        self.reflect_every = int(os.environ.get("CEREBRO_REFLECT_EVERY", "10"))
        self.stats = {"calls": 0, "errors": 0, "last_error": "", "last_latency_s": 0.0,
                      "turns_seen": 0, "turns_skipped": 0,
                      "actions_applied": 0, "actions_rejected": 0,
                      "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0,
                      "budget_usd": self.budget_usd, "budget_stopped": False,
                      "reflections": 0, "plans_new": 0, "plans_kept": 0}
        # Host hook: on_action(name, action_text, turn) -> (applied, message).
        # Left as None the brain only comments.
        self.on_action = None
        self.actions_enabled = os.environ.get("CEREBRO_ACTIONS", "1") != "0"
        self._background = background
        if background:
            threading.Thread(target=self._loop, name="cerebro", daemon=True).start()

    # -- public ---------------------------------------------------------------

    def submit(self, turn_log: dict) -> None:
        """Hand over the latest turn.  If the brain is still busy, the older
        pending turn is dropped: the stream should talk about now."""
        if not self._background:
            self._process(turn_log)
            return
        with self._lock:
            if self._pending is not None:
                self.stats["turns_skipped"] += 1
            self._pending = turn_log
        self._wake.set()

    def thoughts_since(self, last_id: int = 0) -> List[dict]:
        with self._lock:
            return [t for t in self.thoughts if t["id"] > last_id]

    def status(self) -> dict:
        d = dict(self.stats)
        d.update({"provider": self.provider, "model": self.model or "(auto)",
                  "speakers_per_turn": self.speakers_per_turn, "lang": self.lang,
                  "actions": bool(self.actions_enabled and self.on_action)})
        return d

    # -- internals ------------------------------------------------------------

    def _loop(self) -> None:
        while True:
            self._wake.wait()
            self._wake.clear()
            with self._lock:
                tl, self._pending = self._pending, None
            if tl is None:
                continue
            try:
                self._process(tl)
            except Exception as e:  # never let the thread die
                self.stats["errors"] += 1
                self.stats["last_error"] = "process: {}".format(e)

    def _select_speakers(self, tl: dict, city: dict) -> List[dict]:
        turn = city["turn"]
        scored = []
        if self.cast:
            return [build_agent_context(a, tl) for a in tl.get("agents") or []
                    if a.get("name") in self.cast and not a.get("bankrupt")]
        for a in tl.get("agents") or []:
            ctx = build_agent_context(a, tl)
            silence = turn - self.last_spoke.get(ctx["name"], -99)
            if silence < 3:
                continue
            score = len(ctx["flags"]) * 3.0 + min(abs(ctx["_flow"]) / 60.0, 4.0) + min(silence, 20) * 0.15
            if ctx["_bankrupt"] and self.last_spoke.get(ctx["name"], -99) > -99:
                score = 0.2          # the ruined speak once, then rarely
            scored.append((score + self._rng.random(), ctx))
        scored.sort(key=lambda sc: -sc[0])
        n = self.speakers_per_turn
        speakers = []
        if self.governor_every and turn % self.governor_every == 0:
            speakers.append(build_governor_context(tl, city))
            n -= 1
        # Variety: at most two speakers per turn with the same leading problem,
        # so a city-wide glut does not turn the feed into one complaint.
        seen_problem: Dict[str, int] = {}
        for _, ctx in scored:
            if n <= 0:
                break
            problem = ctx["flags"][0].split(":")[0] if ctx["flags"] else ("UP" if ctx["_flow"] > 20 else "CALM")
            if seen_problem.get(problem, 0) >= 2:
                continue
            seen_problem[problem] = seen_problem.get(problem, 0) + 1
            speakers.append(ctx)
            n -= 1
        return speakers

    def _process(self, tl: dict) -> None:
        self.stats["turns_seen"] += 1
        city = build_city_context(tl)
        speakers = self._select_speakers(tl, city)
        if not speakers:
            return
        names = [s["name"] for s in speakers]
        if self.cast:
            self._brief_cast(tl, city, speakers)
        prompt = build_unified_prompt(city, speakers, self.memory, self.lang)

        raw, parsed, source = "", {}, "offline"
        if self.provider in PROVIDER_CALLS:
            t0 = time.time()
            try:
                LAST_USAGE.clear()
                raw = PROVIDER_CALLS[self.provider](prompt, self.model)
                self.stats["calls"] += 1
                self._account(prompt, raw)
                self.stats["last_latency_s"] = round(time.time() - t0, 2)
                parsed = parse_output(raw, names)
                source = self.provider
            except Exception as e:
                self.stats["errors"] += 1
                self.stats["last_error"] = str(e)[:300]

        new = []
        for sp in speakers:
            name = sp["name"]
            said = getattr(self, "_said", None)
            if said is None:
                said = self._said = deque(maxlen=14)            # what anyone in town said lately
            recent = list(said) + list(self.memory.get(name, []))   # the speaker's own lines count as the most recent
            got = parsed.get(name)
            src = source if got else "offline"
            if not got:
                got = offline_thought(sp, city, self._rng, recent)
            action = (got.get("action") or "HOLD").strip()
            applied, result = False, ""
            if self.actions_enabled and self.on_action and not sp.get("_governor"):
                try:
                    applied, result = self.on_action(name, action, city["turn"])
                except Exception as e:
                    applied, result = False, "error: {}".format(e)
                self.stats["actions_applied" if applied else "actions_rejected"] += 1
            new.append({
                "turn": city["turn"], "name": name, "kind": sp["kind"],
                "archetype": sp["archetype"], "plan": got["plan"], "avoid": got["avoid"],
                "action": action, "action_applied": applied, "action_result": result,
                "mood": got["mood"], "voice": got["voice"], "source": src,
            })
            if self.cast and name in self.cast:
                m = self.mem.setdefault(name, HouseMemory(name))
                m.record_order(city["turn"], action, applied, result)
                self.stats["plans_" + m.set_plan(city["turn"], got.get("plan", ""))] += 1
                if self.reflect_every and city["turn"] % self.reflect_every == 0 and len(m.rows) >= 5:
                    self._reflect(m, sp, city["turn"])
            self.memory.setdefault(name, deque(maxlen=5)).append(got["voice"])
            said.append(got["voice"])
            self.last_spoke[name] = city["turn"]

        with self._lock:
            for t in new:
                t["id"] = self._next_id
                self._next_id += 1
                self.thoughts.append(t)
        self._journal(city["turn"], new, prompt, raw)

    def _brief_cast(self, tl: dict, city: dict, speakers: List[dict]) -> None:
        """Write this turn's facts into each cast house's memory and attach its tabs."""
        agents = [a for a in (tl.get("agents") or []) if not a.get("bankrupt")]
        _mk = tl.get("market") or {}
        ranking = sorted(agents, key=lambda a: -_worth(a, _mk))
        for sp in speakers:
            name = sp["name"]
            if name not in self.cast:
                continue
            sp["_cast"] = True
            me = next((a for a in tl.get("agents") or [] if a.get("name") == name), None)
            if me is None:
                continue
            w = _worth(me, _mk)
            rank = next((i + 1 for i, a in enumerate(ranking) if a.get("name") == name), len(ranking))
            good = (sp.get("_outputs") or [None])[0]
            price = made = 0.0
            rival = None
            for b in me.get("buildings") or []:
                if good and _output_of(b) == good:
                    price = float((b.get("player_price_targets") or {}).get(good)
                                  or (b.get("ask_prices") or {}).get(good) or 0.0)
                    made += float((b.get("production_this_turn") or {}).get(good, 0.0) or 0.0)
            for other in agents:
                if other.get("name") == name:
                    continue
                for ob in other.get("buildings") or []:
                    if good and _output_of(ob) == good:
                        ask = float((ob.get("ask_prices") or {}).get(good) or 0.0)
                        if ask > 0 and (rival is None or ask < rival):
                            rival = ask
            sold = float((me.get("sold_last_turn") or {}).get(good, 0.0) or 0.0) if good else 0.0
            m = self.mem.setdefault(name, HouseMemory(name))
            note = ""
            for line in (tl.get("agent_actions") or {}).get(name, []):
                hit = re.search(r"insufficient ([a-z_]+)", str(line))
                if hit:
                    note = "no " + hit.group(1)
            m.observe(city["turn"], good, price, made, sold, sp["_rev"], sp["_workers"], sp["_gold"], w, rank, rival, note)
            m.close_last_order()
            sp["_score"] = "worth {:,.0f} PoE (cash + stock), rank {} of {} houses".format(w, rank, len(ranking))
            sp["_tabs"] = m.tabs(city["turn"])

    def _reflect(self, m: HouseMemory, sp: dict, turn: int) -> None:
        """Every few turns the house steps back and writes lessons and a creed.
        One extra model call; on any failure the offline version runs instead."""
        prompt = m.reflection_prompt(turn, sp.get("persona", ""), self.lang)
        raw, source = "", "offline"
        if self.provider in PROVIDER_CALLS:
            try:
                LAST_USAGE.clear()
                raw = PROVIDER_CALLS[self.provider](prompt, self.model)
                self.stats["calls"] += 1
                self._account(prompt, raw)
                source = self.provider
            except Exception as e:
                self.stats["errors"] += 1
                self.stats["last_error"] = "reflect: {}".format(str(e)[:200])
        if "CREED:" not in raw.upper() and "LESSON:" not in raw.upper():
            raw, source = m.offline_reflection(turn), "offline"
        got = m.apply_reflection(turn, raw)
        self.stats["reflections"] += 1
        try:
            with open(JOURNAL_FILE, "a", encoding="utf-8") as f:
                f.write("\n[REFLECTION] TURN {} | {} | {}\n{}\n{}\nRAW\n{}\n{}\n".format(
                    turn, m.name, source, got, "-" * 60, raw, "#" * 60))
        except OSError:
            pass

    def _account(self, prompt: str, raw: str) -> None:
        """Add this call to the session's spend; stop calling the model at the cap."""
        # Providers that do not report usage are estimated at 4 characters per token.
        t_in  = LAST_USAGE.get("in")  or len(prompt) // 4
        t_out = LAST_USAGE.get("out") or len(raw) // 4
        if LAST_USAGE.get("model"):
            self.stats["model_used"] = LAST_USAGE["model"]
        self.stats["tokens_in"]  += t_in
        self.stats["tokens_out"] += t_out
        self.stats["cost_usd"] = round(self.stats["tokens_in"] * self.price_in / 1e6
                                       + self.stats["tokens_out"] * self.price_out / 1e6, 5)
        if self.stats["cost_usd"] >= self.budget_usd:
            self.stats["budget_stopped"] = True
            self.stats["last_error"] = "budget of {} USD reached; offline writer from here".format(self.budget_usd)
            self.provider = "offline"

    def _journal(self, turn: int, new: List[dict], prompt: str, raw: str) -> None:
        try:
            os.makedirs(os.path.dirname(JOURNAL_FILE), exist_ok=True)
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            with open(JOURNAL_FILE, "a", encoding="utf-8") as f:
                f.write("\n[{}] TURN {} | provider={} model={}\n".format(ts, turn, self.provider, self.model or "(auto)"))
                for t in new:
                    f.write("{name} [{mood}/{source}]: {voice}\n    PLAN: {plan}\n    AVOID: {avoid}\n"
                            "    ACTION: {action} -> {action_applied} {action_result}\n".format(**t))
                f.write("-" * 60 + "\nPROMPT SENT\n" + prompt + "\n")
                if raw:
                    f.write("-" * 60 + "\nRAW ANSWER\n" + raw + "\n")
                f.write("#" * 60 + "\n")
        except OSError:
            pass


# =============================================================================
# SECTION 12 -- CONSOLE HARNESS
# =============================================================================

def _main() -> None:
    import argparse
    import contextlib
    import io

    ap = argparse.ArgumentParser(description="Run the simulation headless and print what the city thinks.")
    ap.add_argument("--turns", type=int, default=5)
    ap.add_argument("--seed", type=int, default=1700)
    ap.add_argument("--provider", default=None, help="gemini | xai | anthropic | offline")
    ap.add_argument("--show-prompt", action="store_true")
    args = ap.parse_args()

    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from engine import SimEngine

    brain = Cerebro(provider=args.provider, background=False)
    import agent_actions
    print("El cerebro de Cartagena está pensando... ({} / {})".format(brain.provider, brain.model or "auto"))
    print("  Journal -> {}".format(JOURNAL_FILE))
    with contextlib.redirect_stdout(io.StringIO()):
        sim = SimEngine(seed=args.seed)
    seen = 0
    for _ in range(args.turns):
        with contextlib.redirect_stdout(io.StringIO()):
            tl = sim.run_turn()
        agent_actions.expire(sim, sim.turn)
        brain.on_action = lambda n, a, t: agent_actions.apply(sim, n, a, sim.turn, GOOD_ES)
        if args.show_prompt:
            city = build_city_context(tl)
            print(build_unified_prompt(city, brain._select_speakers(tl, city), brain.memory, brain.lang))
        brain.submit(tl)
        for t in brain.thoughts_since(seen):
            seen = t["id"]
            print("[T{:03d}] {:<28} {:<11} | {}".format(t["turn"], t["name"][:28], t["mood"], t["voice"]))
            print("       PLAN  | {}".format(t["plan"][:100]))
            print("       ORDEN | {} -> {} {}".format(t["action"], "OK" if t["action_applied"] else "NO", t["action_result"]))
    print(json.dumps(brain.status(), ensure_ascii=False))


if __name__ == "__main__":
    _main()
