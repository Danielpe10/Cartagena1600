# -*- coding: utf-8 -*-
"""c1600/systems/obras.py -- the book of works: every building takes materials and time.

Design: docs/core/REBUILDING_SYSTEM.md (branch art-ashes) (R1 state and start, R2 the verbs) and
docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §5a (the contractor model; this slice builds
only "por administración": the owner builds with its own hired hands) and §8
(every building, new or rebuilt or repaired, goes through a work).

A building carries
    condition   razed | damaged | sound     output factor config.BUILD_CONDITION_OUTPUT
    material    thatch | timber | stone
    work        the open work on it, or None

A work is a plain dict in WorksBook.works (and in its owner's `open_works`):
    id, owner (house name), target (building kind), chain, kind (new | rebuild |
    repair), material (what it is built in), needs {good: units still to bring},
    total {good: units}, labour (PoE), turns, turns_left, paid (PoE so far),
    mode ("administracion"), started (turn)
plus "_owner" and "_building", the objects (kept out of the log).

Each turn (WorksBook.advance, after the market clears):
  1. the owner's stock of a needed good passes into the work (the house bought it
     in the market: Casa.desired_purchase asks for what its works still need);
  2. a turn of work is done when the materials in hand keep pace with it: the
     owner pays that turn's labour to the construction stratum (ledger.household);
     a work short of materials or of cash waits;
  3. when the turns are done and the materials are in, the building comes into
     service: sound, in its new material (a new building joins its owner);
  4. a work that makes no progress for WORKS_STALL_TURNS turns, or whose owner
     is bankrupt, is abandoned (WorksBook._abandon); with config.WORKS_QUEUE_ON a
     turn in which it waited its turn in the works' queue (market.queue_waits) is
     not counted, up to WORKS_QUEUE_WAIT_TURNS in a row: no money moves, except that a
     player's new building is wound up, for either reason, and the money and goods
     left in its house go back to the player (SimEngine.player_work_abandoned).

State lives on the engine (sim.obras), so a saved world carries it; nothing here
is module-level state (worldstate._collect_module_state needs no entry).
"""
from __future__ import annotations

import random
from typing import Any, Callable, Dict, List, Optional, Tuple

from c1600.sim import config
from c1600.sim import ledger
from c1600.sim.resources import BASE_PRICES
from c1600.systems import agua as _agua           # the cistern's rules (E50, E51)

CONDITIONS = ("razed", "damaged", "sound")
MATERIALS = tuple(config.BUILD_MATERIALS_LIST)
WORK_KINDS = ("new", "rebuild", "repair", "public")     # public: a stretch of the wall (muralla.py)
MATERIAL_ES = {"thatch": "paja", "timber": "madera", "stone": "piedra"}
KIND_ES = {"farm": "hacienda", "mill": "molino", "workshop": "taller", "bodega": "bodega", "muralla": "lienzo de muralla"}
KIND_FEMININE = {"farm", "bodega"}           # la hacienda, la bodega; el molino, el taller, el lienzo


def kind_es(kind: str, article: str = "") -> str:
    """The building's Spanish name with an article that agrees: article "el" (el/la) or "un" (un/una)."""
    name = KIND_ES.get(kind, kind)
    fem = kind in KIND_FEMININE
    art = {"el": "la" if fem else "el", "El": "La" if fem else "El", "un": "una" if fem else "un"}.get(article, "")
    return "{} {}".format(art, name) if art else name


def place_of(b: Any) -> str:
    """What this building is called: its own name by stage and chain (cantera, calera, panadería: resources.PLACE_ES),
    or the stage's name where it has none (a bodega; a chain without a table entry)."""
    from c1600.sim.resources import place_es
    p = place_es(kind_of(b), getattr(b, "chain", None))
    return p[0] if p else KIND_ES.get(kind_of(b), kind_of(b))


def place_fem(b: Any) -> bool:
    from c1600.sim.resources import place_es
    p = place_es(kind_of(b), getattr(b, "chain", None))
    return p[1] if p else kind_of(b) in KIND_FEMININE


def agree_b(b: Any, masculine: str) -> str:
    """An adjective in -o that agrees with this building's own name: la calera dañada, el tejar dañado."""
    return masculine[:-1] + "a" if place_fem(b) and masculine.endswith("o") else masculine


def place_art(b: Any, article: str = "") -> str:
    """This building's own name with an article that agrees (el/El/un): la calera, El telar, una sastrería."""
    fem = place_fem(b)
    art = {"el": "la" if fem else "el", "El": "La" if fem else "El", "un": "una" if fem else "un"}.get(article, "")
    return "{} {}".format(art, place_of(b)) if art else place_of(b)


def _work_place(w: dict) -> Tuple[str, bool]:
    """(name, feminine) of the building a work is on; the stage's name for a work with no building (the wall)."""
    b = w.get("_building")
    if b is not None and w.get("kind") != "public":
        return place_of(b), place_fem(b)
    t = w["target"]
    return KIND_ES.get(t, t), t in KIND_FEMININE


def agree(kind: str, masculine: str) -> str:
    """An adjective in -o that agrees with the building: dañado / dañada, nuevo / nueva."""
    return masculine[:-1] + "a" if kind in KIND_FEMININE and masculine.endswith("o") else masculine


def turns_es(n: int) -> str:
    """1 vuelta, 2 vueltas."""
    return "{} vuelta{}".format(int(n), "" if int(n) == 1 else "s")
_EPS = 1e-6


def _wind_up_players(sim: Any, w: dict, owner: Any, events: List[dict]) -> None:
    """A player's new building whose work was abandoned, for any reason (stalled, or its house
    bankrupt), is wound up: the money and goods left in its house go back to the player
    (SimEngine.player_work_abandoned). Before QA 2026-12-04 (finding 10) only "stalled" was."""
    if w["kind"] == "new" and getattr(w["_building"], "is_player_owned", False) and hasattr(sim, "player_work_abandoned"):
        sim.player_work_abandoned(owner, events)


# --------------------------------------------------------------------------- a building
def kind_of(b: Any) -> str:
    return str(getattr(b, "building_type", ""))


def material_of(b: Any) -> str:
    return getattr(b, "material", None) or config.BUILD_DEFAULT_MATERIAL.get(kind_of(b), "timber")


def condition_of(b: Any) -> str:
    return getattr(b, "condition", None) or "sound"


def output_factor(b: Any) -> float:
    """Share of its full output a building makes in its condition (where production happens)."""
    return float(config.BUILD_CONDITION_OUTPUT.get(condition_of(b), 1.0))


def open_work(b: Any) -> Optional[dict]:
    return getattr(b, "work", None)


def cooling_down(b: Any, turn: int) -> int:
    """Turns left before a building whose work was abandoned may take a new one (0: it may)."""
    return max(0, int(getattr(b, "works_cooldown_until", 0) or 0) - int(turn))


# --------------------------------------------------------------------------- costs
def plan(kind: str, material: str, work: str = "rebuild") -> dict:
    """{"materials": {good: units}, "labour": PoE, "turns": n} of one work, from config."""
    mats = dict(config.BUILD_MATERIALS[kind][material])
    labour = float(config.BUILD_LABOUR[kind][material])
    turns = int(config.BUILD_TURNS[material])
    if work == "repair":
        share = float(config.REPAIR_SHARE)
        mats = {g: max(1, int(q * share + 0.5)) for g, q in mats.items()}
        labour = round(labour * share, 2)
        turns = int(config.REPAIR_TURNS)
    return {"materials": mats, "labour": labour, "turns": max(1, turns)}


def base_price(good: str) -> float:
    return float(BASE_PRICES.get(good, 1.0))


def cost(p: dict, price: Callable[[str], float] = base_price) -> float:
    """Materials at `price` plus labour."""
    return sum(q * price(g) for g, q in p["materials"].items()) + p["labour"]


def first_turn_cost(p: dict, price: Callable[[str], float] = base_price) -> float:
    """What the first turn takes: its share of the materials and of the labour."""
    return cost(p, price) / p["turns"]


def running_cost(agent: Any) -> float:
    return max(float(getattr(agent, "_last_cost", 0.0) or 0.0), float(config.RULE_WORKS_MIN_RUNNING_COST))


def rule_material(agent: Any, kind: str, price: Callable[[str], float] = base_price) -> str:
    """The rule-driven house's choice: stone when cash covers the stone work and
    RULE_WORKS_CASH_TURNS turns of running costs, timber when it covers the timber
    work the same way, thatch otherwise (poor)."""
    gold = float(getattr(agent, "gold", 0.0) or 0.0)
    keep = running_cost(agent) * int(config.RULE_WORKS_CASH_TURNS)
    for m in ("stone", "timber"):
        if gold >= cost(plan(kind, m), price) + keep:
            return m
    return "thatch"


# --------------------------------------------------------------------------- what a house buys
def input_reserve(owner: Any, good: str) -> float:
    """Units of `good` the owner's standing buildings burn in one turn's production run
    (the batches their hands can work, at least one batch each): kept out of its works,
    so a Calera rebuilding in stone does not wall its own piedra into the work."""
    from c1600.sim.resources import RECIPES, building_good, building_inputs
    keep = 0.0
    for b in getattr(owner, "buildings", None) or []:
        per = float(building_inputs(b).get(good, 0.0) or 0.0)
        if per <= 0 or condition_of(b) == "razed":
            continue
        crew = int((RECIPES.get(building_good(b)) or {}).get("workers", 1) or 1)
        keep += per * max(1, int(getattr(b, "workers", 0) or 0) // max(1, crew))
    return keep


def held_for_works(owner: Any, good: str) -> float:
    """Units of `good` in the owner's store that its works may count and draw: all of it
    but its buildings' input_reserve."""
    held = float((getattr(owner, "inventory", None) or {}).get(good, 0.0) or 0.0)
    return max(0.0, held - input_reserve(owner, good))


def short_of(owner: Any) -> Dict[str, float]:
    """{good: units} the owner's open works still need beyond what it holds for them."""
    out: Dict[str, float] = {}
    for w in getattr(owner, "open_works", None) or []:
        for g, q in w["needs"].items():
            out[g] = out.get(g, 0.0) + float(q)
    short = {g: q - held_for_works(owner, g) for g, q in out.items()}
    return {g: q for g, q in short.items() if q > _EPS}


def want(owner: Any, good: str) -> float:
    """Units of `good` the owner's open works still need beyond what it holds.
    One cap for all of them: WORKS_MATERIAL_CASH_SHARE of the house's cash, shared
    across the goods it is short of in proportion to their value at base prices
    (so the works' buy orders together are worth at most that share).
    Casa.desired_purchase adds this."""
    short = short_of(owner)
    if short.get(good, 0.0) <= _EPS:
        return 0.0
    value = sum(q * base_price(g) for g, q in short.items())
    cap = max(0.0, float(getattr(owner, "gold", 0.0) or 0.0)) * float(config.WORKS_MATERIAL_CASH_SHARE)
    return short[good] * min(1.0, cap / value) if value > _EPS else 0.0


def serve_key(w: dict) -> Tuple[int, float, int]:
    """The order a house's own works are served in, with config.WORKS_QUEUE_ON: a repair before the rest
    (WORKS_QUEUE_RANK), then the work that still lacks least (its materials to come, at base prices), then
    the older."""
    return (int(config.WORKS_QUEUE_RANK.get(w["kind"], max(config.WORKS_QUEUE_RANK.values()))),
            sum(float(q) * base_price(g) for g, q in w["needs"].items()), int(w["id"]))


def lots(owner: Any, good: str) -> List[List[float]]:
    """What the owner's bid for `good` carries for the works' queue (config.WORKS_QUEUE_ON): one lot for
    each of its open works that lacks the good, [rank, units the work lacks beyond the house's store,
    units asked for it this turn, the work's number]. The number is the lot's tag: the market hands it
    back for a lot that waited its turn (market.queue_waits) and reads nothing in it. The store is counted to the works in the order they are served
    (serve_key, the order WorksBook.advance draws in); the units asked add up to want(owner, good).
    Empty with the switch off: the bid then shares in proportion, as before."""
    if not config.WORKS_QUEUE_ON:
        return []
    short = short_of(owner).get(good, 0.0)
    if short <= _EPS:
        return []
    scale = want(owner, good) / short
    held = held_for_works(owner, good)
    out: List[List[float]] = []
    for w in sorted(getattr(owner, "open_works", None) or [], key=serve_key):
        q = float(w["needs"].get(good, 0.0) or 0.0)
        if q <= _EPS:
            continue
        from_store = min(q, held)
        held -= from_store
        if q - from_store > _EPS:
            out.append([serve_key(w)[0], q - from_store, (q - from_store) * scale, w["id"]])
    return out


# --------------------------------------------------------------------------- the book
class WorksBook:
    abandoned: int = 0          # class default: a book saved before works could be abandoned

    def __init__(self) -> None:
        self.works: List[dict] = []
        self.next_id: int = 1
        self.done: int = 0
        self.abandoned: int = 0
        self.pending_events: List[dict] = []     # opened between turns; written to the next turn's log

    # ---------------------------------------------------------------- queries
    def of_owner(self, owner: Any) -> List[dict]:
        return [w for w in self.works if w["_owner"] is owner]

    def pending_new(self, owner: Any, kind: str = "") -> List[dict]:
        return [w for w in self.of_owner(owner) if w["kind"] == "new" and (not kind or w["target"] == kind)]

    # ---------------------------------------------------------------- open
    def open(self, owner: Any, building: Any, work: str, material: str, turn: int,
             mode: str = "administracion", p: Optional[dict] = None) -> dict:
        """Open a work on `building` (already the owner's, or, for "new", not yet).
        `p` gives the bill ({"materials", "labour", "turns"}) of a work that is not a
        building of config.BUILD_MATERIALS (a stretch of the wall, muralla.py)."""
        assert work in WORK_KINDS and material in MATERIALS, (work, material)
        if work != "public":
            material = _agua.rebuild_material(building, material)      # a cistern is stone, by whatever path (E51)
        kind = kind_of(building)
        p = p or plan(kind, material, work)
        w = {
            "id": self.next_id, "owner": getattr(owner, "name", "?"), "target": kind,
            "chain": getattr(getattr(building, "chain", None), "name", None),
            "kind": work, "material": material,
            "from": None if work == "new" else {"condition": condition_of(building), "material": material_of(building)},
            "needs": dict(p["materials"]), "total": dict(p["materials"]),
            "labour": p["labour"], "turns": p["turns"], "turns_left": p["turns"],
            "paid": 0.0, "mode": mode, "started": int(turn), "last_progress": int(turn), "waiting": 0,
            "_owner": owner, "_building": building,
        }
        self.next_id += 1
        self.works.append(w)
        if not isinstance(getattr(owner, "open_works", None), list):
            owner.open_works = []
        owner.open_works.append(w)
        building.work = w
        if work == "new":
            building.condition = "sound"
            building.material = material
        self.pending_events.append(_event("work_started", w, (
            "{} {} {} en {}: {:.0f} pesos y {} de obra, con los materiales en mano.".format(
                w["owner"], {"new": "levanta", "rebuild": "reconstruye su", "repair": "repara su", "public": "levanta para la Corona"}[work],
                kind_es(kind, "un") if work == "public" else place_art(building, "un") if work == "new" else place_of(building), MATERIAL_ES[material], cost(p), turns_es(p["turns"])))))
        return w

    # ---------------------------------------------------------------- each turn
    def advance(self, sim: Any, turn: int, turn_log: dict) -> None:
        """Bring materials in, do a turn of work where it can be done, finish what is finished."""
        events = turn_log.setdefault("events", [])
        events.extend(self.pending_events)
        self.pending_events = []
        stratum = config.PAY_STRATUM["construction"]
        price = lambda g: float(sim.market.get_price(g)) if getattr(sim, "market", None) is not None else base_price(g)
        waited = (getattr(getattr(sim, "market", None), "queue_waited", None) or ()) if config.WORKS_QUEUE_ON else ()
        for w in self._in_turn():
            owner = w["_owner"]
            w.setdefault("last_progress", int(turn))     # a work from a world saved before the stall limit
            if getattr(owner, "bankrupt", False):
                self._abandon(w, events, "bankrupt", turn)
                _wind_up_players(sim, w, owner, events)
                continue
            progress = False
            inv = owner.inventory
            for g, q in list(w["needs"].items()):
                if q <= _EPS:
                    continue
                take = min(q, held_for_works(owner, g))
                if take > _EPS:
                    inv[g] = inv.get(g, 0.0) - take
                    from c1600.buildings.base import note_out
                    note_out(owner, g, take)                # left its store, not by a sale (Building.sell_cap)
                    w["needs"][g] = q - take if q - take > _EPS else 0.0
                    w["paid"] += take * price(g)
                    progress = True
            if w["turns_left"] > 0:
                total = sum(q * base_price(g) for g, q in w["total"].items())
                left = sum(q * base_price(g) for g, q in w["needs"].items())
                share_in = 1.0 if total <= 0 else 1.0 - left / total
                done = w["turns"] - w["turns_left"]
                pay = w["labour"] / w["turns"]
                if share_in + _EPS >= (done + 1) / w["turns"] and float(owner.gold) >= pay:
                    owner.gold -= pay
                    owner.cost_this_turn = getattr(owner, "cost_this_turn", 0.0) + pay
                    ledger.household(stratum, pay, "works labour")
                    w["paid"] += pay
                    w["turns_left"] -= 1
                    progress = True
            if w["turns_left"] == 0 and all(q <= _EPS for q in w["needs"].values()):
                self._finish(w, events)
            elif progress:
                w["last_progress"] = int(turn)
                w["waiting"] = 0
            else:
                # A turn in which the work waited its turn in the works' queue is not a stalled turn
                # (Daniel, 2026-12-28): it asked, with cash, and works ahead of it took the offer
                # (market.queue_waits). Any other turn with nothing drawn and nothing paid counts as
                # before. WORKS_QUEUE_WAIT_TURNS is the most a work waits in a row.
                if w["id"] in waited:
                    w["waiting"] = int(w.get("waiting", 0) or 0) + 1
                idle, waiting = int(turn) - int(w["last_progress"]), int(w.get("waiting", 0) or 0)
                if idle - waiting >= int(config.WORKS_STALL_TURNS) or waiting >= int(config.WORKS_QUEUE_WAIT_TURNS):
                    self._abandon(w, events, "stalled", turn)
                    _wind_up_players(sim, w, owner, events)

    def _in_turn(self) -> List[dict]:
        """The works in the order of the book; with config.WORKS_QUEUE_ON each house's own works change
        places among themselves so that its store goes first to the work its bid was served for
        (serve_key): materials bought ahead of others for a repair do not go into the house's rebuild."""
        works = list(self.works)
        if not config.WORKS_QUEUE_ON:
            return works
        own: Dict[int, List[dict]] = {}
        for w in works:
            own.setdefault(id(w["_owner"]), []).append(w)
        nxt = {k: iter(sorted(v, key=serve_key)) for k, v in own.items()}
        return [next(nxt[id(w["_owner"])]) for w in works]

    def _abandon(self, w: dict, events: List[dict], why: str, turn: Optional[int] = None) -> None:
        """Strike a work from the book: nothing more is bought or paid for it. Materials
        already drawn in are sunk and nobody pays anything back. A building under
        repair or rebuild keeps the condition and material it had; a new building
        that never finished is not put in service. The building may take a new work
        after WORKS_ABANDON_COOLDOWN_TURNS turns (cooling_down)."""
        owner, b = w["_owner"], w["_building"]
        b.work = None
        b.works_abandoned = w["material"]          # rule-driven houses build cheaper next time
        if turn is not None:
            b.works_cooldown_until = int(turn) + int(config.WORKS_ABANDON_COOLDOWN_TURNS)
        self.works.remove(w)
        if w in (getattr(owner, "open_works", None) or []):
            owner.open_works.remove(w)
        self.abandoned += 1
        t = w["target"]
        # the turns it stood with nothing drawn and nothing paid: WORKS_STALL_TURNS, and the turns it waited
        # its turn in the works' queue besides (none with config.WORKS_QUEUE_ON off)
        idle = int(config.WORKS_STALL_TURNS) if turn is None else int(turn) - int(w.get("last_progress", turn))
        place, fem = _work_place(w)
        what = {"new": "{} {} {}".format("la" if fem else "el", "nueva" if fem else "nuevo", place),
                "rebuild": "la reconstrucción de su " + place, "repair": "la reparación de su " + place,
                "public": kind_es(t, "el")}[w["kind"]]
        # A founded building's licence is not returned (Daniel, 2026-12-10): the fee stays in the
        # Real Caja and is counted with what the house lost.
        fee = float((getattr(b, "licence", None) or {}).get("fee", 0.0)) if w["kind"] == "new" else 0.0
        events.append(_event("work_abandoned", w, "{} abandona {} de {}: {} ({:.0f} pesos perdidos).".format(
            w["owner"], what, MATERIAL_ES[w["material"]],
            {"bankrupt": "la casa quebró", "late": "pasó el plazo del remate", "comiso": "la Real Hacienda tomó el edificio"}.get(why, "{} sin avanzar".format(turns_es(idle))),
            w["paid"] + fee)) | {"why": why} | ({"licence_fee": fee} if fee else {}))

    def _finish(self, w: dict, events: List[dict]) -> None:
        owner, b = w["_owner"], w["_building"]
        b.condition = "sound"
        b.material = w["material"]
        b.work = None
        b.works_abandoned = None
        if w["kind"] == "new":
            owner.add_building(b, pay_construction=False)
        self.works.remove(w)
        if w in (getattr(owner, "open_works", None) or []):
            owner.open_works.remove(w)
        self.done += 1
        events.append(_event("work_done", w, "{} termina su {} de {} ({:.0f} pesos).".format(
            w["owner"], _work_place(w)[0], MATERIAL_ES[w["material"]], w["paid"])))

    # ---------------------------------------------------------------- log
    def snapshot(self) -> List[dict]:
        return [work_view(w) for w in self.works]


def work_view(w: Optional[dict]) -> Optional[dict]:
    """What the log shows of a work (no objects)."""
    if not w:
        return None
    return {"id": w["id"], "owner": w["owner"], "target": w["target"], "kind": w["kind"], "material": w["material"],
            "turns_left": w["turns_left"], "turns": w["turns"], "needs": {g: round(q, 2) for g, q in w["needs"].items() if q > _EPS},
            "paid": round(w["paid"], 2), "mode": w["mode"], "started": w["started"]}


def _event(kind: str, w: dict, text: str) -> dict:
    return {"name": kind.upper(), "kind": kind, "house": w["owner"], "building": w["target"],
            "material": w["material"], "work": w["kind"], "description": text}


def rebuilt_share(agents: List[Any]) -> float:
    """Sound buildings / all buildings the houses own."""
    blds = [b for a in agents for b in (getattr(a, "buildings", None) or [])]
    return round(sum(1 for b in blds if condition_of(b) == "sound") / len(blds), 4) if blds else 1.0


# --------------------------------------------------------------------------- wear
def wear(sim: Any, turn: int, turn_log: dict) -> int:
    """Sound buildings wear (contracts slice, step A): each sound building of a live
    house, not player-owned and not under works, draws once from the engine's generator
    (sim.rng) and becomes damaged with config.WEAR_ODDS_PER_TURN[its material].
    Returns how many were damaged this turn; each is an event of kind "worn"."""
    if not config.WEAR_ENABLED:
        return 0
    rng = sim.rng
    odds = config.WEAR_ODDS_PER_TURN
    events = turn_log.setdefault("events", [])
    n = 0
    for a in getattr(sim, "agents", None) or []:
        if getattr(a, "bankrupt", False):
            continue
        for b in getattr(a, "buildings", None) or []:
            if getattr(b, "is_player_owned", False) or condition_of(b) != "sound" or open_work(b) is not None:
                continue
            if rng.random() < float(odds.get(material_of(b), 0.0)):
                b.condition = "damaged"
                n += 1
                kind = kind_of(b)
                events.append({"name": "WORN", "kind": "worn", "house": a.name, "building": kind,
                               "material": material_of(b),
                               "description": "{} de {} ({}) se deteriora: pide reparación.".format(
                                   place_art(b, "El"), a.name, MATERIAL_ES.get(material_of(b), material_of(b)))})
    return n


# --------------------------------------------------------------------------- the 1586 start
def spared_1586(b: Any) -> bool:
    """A producer of building materials (a farm or mill of START_1586_SPARED_CHAINS,
    Daniel 2026-12-04): it is not drawn and stays sound. Other farms take the thirds."""
    return (kind_of(b) in config.START_1586_SPARED_KINDS
            or getattr(getattr(b, "chain", None), "name", None) in config.START_1586_SPARED_CHAINS
            or _agua.spared_1586(b))                     # a cistern (E51)


def _thirds_by_house(blds: List[Any], rng: random.Random) -> Tuple[List[int], List[int]]:
    """The same damage for every house (docs/world/PROLOGUE_1585.md §6, ruling N3): each house's own
    buildings by thirds, as near as its count allows (a third razed, a third damaged, rounded
    half up), and at least one damaged, so no house comes through untouched. Stone is likelier
    to be razed inside the house (START_1586_RAZE_WEIGHT). A house of one building has it damaged.
    Returns the indexes into `blds` of the razed and the damaged."""
    by_house: Dict[int, List[int]] = {}
    for i, (a, _b) in enumerate(blds):
        by_house.setdefault(id(a), []).append(i)
    razed: List[int] = []
    damaged: List[int] = []
    for idx in by_house.values():                     # in the order of sim.agents: seeded, repeatable
        n = len(idx)
        n_razed = int(n / 3.0 + 0.5)
        n_damaged = min(int(n / 3.0 + 0.5), n - n_razed)
        if n_razed + n_damaged == 0:
            n_damaged = 1
        keyed = sorted(idx, key=lambda i: -(rng.random() ** (1.0 / float(config.START_1586_RAZE_WEIGHT[material_of(blds[i][1])]))))
        razed += keyed[:n_razed]
        rest = keyed[n_razed:]
        rng.shuffle(rest)
        damaged += rest[:n_damaged]
    return razed, damaged


def start_1586(sim: Any) -> Dict[str, int]:
    """A seeded third of the houses' buildings razed, a third damaged, a third sound
    (docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §3); the producers of building materials are spared
    (spared_1586). Stone is likelier to be razed (START_1586_RAZE_WEIGHT: the good
    houses were pulled down).
    Uses its own generator, so the main one is not moved. Returns the counts."""
    rng = random.Random("{}-{}".format(getattr(sim, "seed", None), config.START_1586_SEED_SALT))
    blds = [(a, b) for a in sim.agents for b in (getattr(a, "buildings", None) or [])
            if not getattr(b, "is_player_owned", False) and not spared_1586(b)]
    for _a, b in blds:
        odds = config.START_1586_MATERIAL_ODDS.get(kind_of(b))
        if odds:
            r, acc = rng.random(), 0.0
            for m in MATERIALS:
                acc += float(odds.get(m, 0.0))
                if r < acc:
                    b.material = m
                    break
    n = len(blds)
    if config.START_1586_SAME_FOR_ALL:
        razed, damaged = _thirds_by_house(blds, rng)
    else:
        third = int(round(n / 3.0))
        # weighted draw without replacement (key u^(1/w)): the razed third
        keyed = sorted(range(n), key=lambda i: -(rng.random() ** (1.0 / float(config.START_1586_RAZE_WEIGHT[material_of(blds[i][1])]))))
        razed, rest = keyed[:third], keyed[third:]
        rng.shuffle(rest)
        damaged = rest[:third]
    book = sim.obras
    for i in razed:
        a, b = blds[i]
        b.condition = "razed"
        b.workers = 0
        book.pending_events.append({"name": "RAZED", "kind": "razed", "house": a.name, "building": kind_of(b),
                                    "material": material_of(b),
                                    "description": "El incendio de 1586 dejó en ruinas {} de {}.".format(place_art(b, "el"), a.name)})
    for i in damaged:
        blds[i][1].condition = "damaged"
    # what burned and how, kept with the world (a save carries it): the 1586 map ties its houses to these
    # (ashes_view.py).  Nothing in the simulation reads it.
    sim.burned_1586 = [(b, condition_of(b)) for _a, b in blds]
    return {"razed": len(razed), "damaged": len(damaged), "sound": n - len(razed) - len(damaged)}


# --------------------------------------------------------------------------- the engine's two calls
def rule_turn(sim: Any, turn: int) -> int:
    """Engine, before the turn's log: the book of works (a world saved before it gets one),
    then the rule-driven houses' REPAIR / REBUILD orders (rule_houses), and, with
    config.RULE_FOUND_ON, the founding of a new business where a good has stayed dear
    (agent_actions.rule_house_founds; ruling E38)."""
    if getattr(sim, "obras", None) is None:
        sim.obras = WorksBook()
    n = rule_houses(sim, turn)
    if config.RULE_FOUND_ON and config.LICENCES_ON:
        from c1600.orders import agent_actions as aa
        n += aa.rule_house_founds(sim, turn)
    return n


def step(sim: Any, turn: int, turn_log: dict) -> None:
    """Engine step 10, after the market clears: materials bought pass into the works and a
    turn of work is paid where they keep pace (WorksBook.advance); sound buildings wear by
    material (wear); then the wall (muralla.Muralla.step: instalments, the remate, the Crown's
    own works)."""
    sim.obras.advance(sim, turn, turn_log)
    wear(sim, turn, turn_log)
    sim.muralla.step(sim, turn, turn_log)


# --------------------------------------------------------------------------- rule-driven houses
def rule_houses(sim: Any, turn: int) -> int:
    """Rule-driven houses order REPAIR / REBUILD through the same verbs and gates as agents.
    Repair what produces first; then rebuild what produces; then the bodega. Material by
    rule_material(). One open work a house at a time (RULE_WORKS_MAX_OPEN)."""
    from c1600.orders import agent_actions as aa
    from c1600.houses.casa import Casa
    n = 0
    for a in list(getattr(sim, "agents", None) or []):
        if not isinstance(a, Casa) or getattr(a, "bankrupt", False) or a.name in aa.PERSISTENT_HOUSES:
            continue
        blds = [b for b in a.buildings if not getattr(b, "is_player_owned", False)]
        todo = [b for b in blds if condition_of(b) != "sound" and open_work(b) is None
                and not cooling_down(b, turn)]                  # after an abandoned work, wait
        own_works = [w for w in (getattr(a, "open_works", None) or []) if w["kind"] != "public"]   # a wall contract is not its own fabric
        if not todo or len(own_works) >= int(config.RULE_WORKS_MAX_OPEN):
            continue
        produces = lambda b: kind_of(b) in ("farm", "mill", "workshop")
        order = ([b for b in todo if produces(b) and condition_of(b) == "damaged"]
                 + [b for b in todo if produces(b) and condition_of(b) == "razed"]
                 + [b for b in todo if not produces(b)])
        b = order[0]
        kind = kind_of(b)
        if condition_of(b) == "damaged":
            ok, _ = aa.apply(sim, a.name, "REPAIR {}".format(kind), turn)
        else:
            price = lambda g: aa._market_price(sim, g)
            first = rule_material(a, kind, price)
            gave_up = getattr(b, "works_abandoned", None)        # a work in this material was abandoned
            if gave_up in MATERIALS:
                first = MATERIALS[min(MATERIALS.index(first), max(0, MATERIALS.index(gave_up) - 1))]
            # the choice, then anything cheaper: the gates are asked dry, and only the
            # outcome is applied and written down (the first that passes, else the cheapest's refusal)
            allowed = _agua.materials_for(b)                     # a cistern only in stone (E51)
            tries = ["REBUILD {} {}".format(kind, m) for m in MATERIALS[MATERIALS.index(first)::-1] if m in allowed] \
                or ["REBUILD {} {}".format(kind, m) for m in allowed]
            order = next((t for t in tries if aa.would_pass(sim, a.name, t, turn)), tries[-1])
            ok, _ = aa.apply(sim, a.name, order, turn)
        n += int(bool(ok))
    return n
