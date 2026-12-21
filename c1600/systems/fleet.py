# -*- coding: utf-8 -*-
"""c1600/systems/fleet.py  —  F3.1 + F3.2  Fleet navigation & pirate attack system
====================================================================
Manages visual Fleet entities that shadow active CargoShipments and
drives the per-turn pirate attack resolution system.

Public API
----------
Fleet             — dataclass: position, state, cargo mirror
FleetManager      — registry of all active fleets; syncs from Merchant cargo
zone_risk_mult    — lat/lon → pirate zone multiplier
pirate_attack_risk — compute per-turn pirate_risk for a fleet
resolve_pirate_attack — roll severity, return attack result dict
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from c1600.sim import config

# ── Fleet states ────────────────────────────────────────────────────────────
IN_PORT  = "in_port"
SAILING  = "sailing"
ATTACKED = "attacked"

# ── Port coordinates (lat, lon) — mirrors maps.py / world.py ────────────────
PORT_COORDS: Dict[str, Tuple[float, float]] = {
    "cartagena":   (10.390, -75.520),
    "havana":      (23.136, -82.359),
    "portobelo":   ( 9.553, -79.658),
    "maracaibo":   (10.671, -71.613),
    "port_royal":  (17.958, -76.861),
    "veracruz":    (19.173, -96.134),
    "sto_domingo": (18.473, -69.931),
}

# ── Pirate high-risk zones ───────────────────────────────────────────────────
# Each zone: bounding box (lat_min, lat_max, lon_min, lon_max) + risk multiplier
PIRATE_ZONES: List[Dict] = [
    {
        "name": "Bocas del Toro",
        "lat": (7.5, 11.0), "lon": (-84.0, -77.0),
        "mult": config.PIRATE_ZONE_BOCAS,
    },
    {
        "name": "Corriente del Golfo",
        "lat": (22.0, 27.0), "lon": (-85.0, -75.0),
        "mult": config.PIRATE_ZONE_GULF,
    },
    {
        "name": "Canal de Yucatán",
        "lat": (18.5, 24.0), "lon": (-91.0, -83.5),
        "mult": config.PIRATE_ZONE_YUCATAN,
    },
]

# ── Pirate zone lookup ───────────────────────────────────────────────────────
def zone_risk_mult(lat: float, lon: float) -> Tuple[float, str]:
    """
    Return (multiplier, zone_name) for a position.
    Returns (1.0, "") if not in any named pirate zone.
    """
    for z in PIRATE_ZONES:
        la, lo = z["lat"], z["lon"]
        if la[0] <= lat <= la[1] and lo[0] <= lon <= lo[1]:
            return z["mult"], z["name"]
    return 1.0, ""


# ── Fleet dataclass ──────────────────────────────────────────────────────────
@dataclass
class Fleet:
    """
    Visual shadow of one or more CargoShipments belonging to a Merchant.

    Attributes
    ----------
    fleet_id        : stable key, set from CargoShipment.shipment_id
    merchant_name   : owner name (display)
    ships           : number of ships on this run
    state           : IN_PORT | SAILING | ATTACKED
    origin / destination : port names
    route_key       : "origin→destination"
    cargo_good      : resource being shipped
    cargo_qty       : current quantity (reduced by attacks)
    cargo_value     : qty × buy_price at embark
    turns_initial   : total turns when leg started
    turns_remaining : turns until arrival
    origin_lat/lon  : departure port coords
    dest_lat/lon    : arrival port coords
    attack_log      : list of attack result dicts this session
    """
    fleet_id:       str
    merchant_name:  str
    ships:          int
    state:          str   = SAILING
    origin:         str   = "cartagena"
    destination:    str   = ""
    route_key:      str   = ""

    cargo_good:     str   = ""
    cargo_qty:      float = 0.0
    cargo_value:    float = 0.0

    turns_initial:   int  = 0
    turns_remaining: int  = 0

    origin_lat: float = 10.390
    origin_lon: float = -75.520
    dest_lat:   float = 10.390
    dest_lon:   float = -75.520

    attack_log: List[Dict] = field(default_factory=list)

    # ── Position helpers ─────────────────────────────────────────────────────
    @property
    def progress(self) -> float:
        """0.0 = just departed, 1.0 = arrived."""
        if self.turns_initial <= 0:
            return 1.0
        return max(0.0, min(1.0, 1.0 - self.turns_remaining / self.turns_initial))

    @property
    def lat(self) -> float:
        return self.origin_lat + (self.dest_lat - self.origin_lat) * self.progress

    @property
    def lon(self) -> float:
        return self.origin_lon + (self.dest_lon - self.origin_lon) * self.progress

    @property
    def in_zone(self) -> Tuple[float, str]:
        """Current pirate zone multiplier and name."""
        return zone_risk_mult(self.lat, self.lon)

    def snapshot(self) -> Dict:
        mult, zone_name = self.in_zone
        return {
            "id":              self.fleet_id,
            "merchant":        self.merchant_name,
            "ships":           self.ships,
            "state":           self.state,
            "origin":          self.origin,
            "destination":     self.destination,
            "cargo_good":      self.cargo_good,
            "cargo_qty":       round(self.cargo_qty, 1),
            "cargo_value":     round(self.cargo_value, 1),
            "turns_initial":   self.turns_initial,
            "turns_remaining": self.turns_remaining,
            "progress_pct":    round(self.progress * 100),
            "lat":             round(self.lat, 3),
            "lon":             round(self.lon, 3),
            "pirate_zone":     zone_name,
            "zone_mult":       round(mult, 2),
            "attack_log":      list(self.attack_log),
        }


# ── FleetManager ─────────────────────────────────────────────────────────────
class FleetManager:
    """
    Registry of all active Fleet entities.

    Called each turn (after Phase C merchant decisions) to sync fleet positions
    from the current state of each Merchant's cargo list.
    """

    def __init__(self) -> None:
        self._fleets: Dict[str, Fleet] = {}   # fleet_id → Fleet

    # ── Public accessors ─────────────────────────────────────────────────────
    @property
    def fleets(self) -> List[Fleet]:
        return list(self._fleets.values())

    def get(self, fleet_id: str) -> Optional[Fleet]:
        return self._fleets.get(fleet_id)

    # ── Sync from merchant cargo ─────────────────────────────────────────────
    def sync_merchant(self, merchant: object) -> None:
        """
        Update fleet registry from *merchant*'s current cargo list.
        Creates new Fleet objects for newly embarked cargo,
        updates positions for existing ones,
        and removes fleets whose cargo has been delivered.
        """
        # Collect current shipment IDs for this merchant
        current_ids: set = set()

        for shipment in getattr(merchant, "cargo", []):
            sid = getattr(shipment, "shipment_id", None)
            if sid is None:
                continue  # old shipment without ID — skip

            current_ids.add(sid)
            qty   = shipment.quantity
            value = qty * getattr(shipment, "buy_price", 0.0)

            if sid not in self._fleets:
                # New shipment embarked — create Fleet
                origin = getattr(shipment, "origin", "cartagena")
                dest   = getattr(shipment, "destination", "cartagena")
                olat, olon = PORT_COORDS.get(origin, (10.390, -75.520))
                dlat, dlon = PORT_COORDS.get(dest,   (10.390, -75.520))
                turns_left = getattr(shipment, "turns_left", 1)

                self._fleets[sid] = Fleet(
                    fleet_id        = sid,
                    merchant_name   = getattr(merchant, "name", "?"),
                    ships           = max(0, getattr(merchant, "ships_owned", 1)),   # none: nothing to capture (E66)
                    state           = SAILING,
                    origin          = origin,
                    destination     = dest,
                    route_key       = getattr(shipment, "route_key", ""),
                    cargo_good      = getattr(shipment, "resource", ""),
                    cargo_qty       = qty,
                    cargo_value     = value,
                    turns_initial   = getattr(shipment, "turns_initial", turns_left),
                    turns_remaining = turns_left,
                    origin_lat      = olat,
                    origin_lon      = olon,
                    dest_lat        = dlat,
                    dest_lon        = dlon,
                )
            else:
                # Existing fleet — update mutable fields
                fleet = self._fleets[sid]
                fleet.cargo_qty      = qty
                fleet.cargo_value    = value
                fleet.turns_remaining = getattr(shipment, "turns_left", fleet.turns_remaining)
                fleet.ships          = max(0, getattr(merchant, "ships_owned", fleet.ships))
                # Preserve attack_log — do NOT clear it here (engine reads it after sync)

        # Remove fleets for delivered/absent shipments
        merchant_name = getattr(merchant, "name", "")
        to_remove = [
            fid for fid, f in self._fleets.items()
            if f.merchant_name == merchant_name and fid not in current_ids
        ]
        for fid in to_remove:
            del self._fleets[fid]

    def sync_all(self, merchants: list) -> None:
        """Sync all merchants at once."""
        from c1600.houses.merchant import Merchant  # local import avoids circular
        for agent in merchants:
            if isinstance(agent, Merchant):
                self.sync_merchant(agent)

    def clear_attack_logs(self) -> None:
        """Called at start of each turn before new pirate rolls."""
        for f in self._fleets.values():
            f.attack_log.clear()

    def snapshot(self) -> List[Dict]:
        return [f.snapshot() for f in self._fleets.values()]


# ── Pirate risk computation ───────────────────────────────────────────────────
def pirate_attack_risk(
    fleet: Fleet,
    route_piracy_risk: float,
    patrol_spend: float,
    population: int,
) -> float:
    """
    Compute per-turn pirate attack probability for *fleet*.

    Formula (spec):
        pirate_risk = route_piracy × (1 - patrol_factor) × cargo_value_mult × zone_mult

    patrol_factor = patrol_spend / (population × 0.01), clamped [0, 1].
    cargo_value_mult = PIRATE_HIGH_VALUE_MULT if cargo_value > threshold else 1.0.
    zone_mult = PIRATE_ZONE_* if fleet position is in a named danger zone.
    """
    patrol_factor = min(1.0, patrol_spend / max(1.0, population * 0.01))

    cargo_mult = (
        config.PIRATE_HIGH_VALUE_MULT
        if fleet.cargo_value > config.PIRATE_CARGO_VALUE_THRESHOLD
        else 1.0
    )

    z_mult, _zone_name = fleet.in_zone

    risk = route_piracy_risk * (1.0 - patrol_factor * config.GOV_PATROLS_PIRACY_REDUCTION) \
           * cargo_mult * z_mult

    return min(1.0, max(0.0, risk))


# ── Pirate attack resolution ─────────────────────────────────────────────────
def resolve_pirate_attack(
    fleet: Fleet,
    rng,
    escolta_strength: int = 0,
) -> Dict:
    """
    Roll severity and apply consequences to *fleet*.

    Parameters
    ----------
    fleet           : Fleet under attack
    rng             : random.Random instance (from merchant or engine)
    escolta_strength: number of Escolta Real guards protecting this fleet
                      (governor.escolta_real_spend / ESCOLTA_REAL_COST_PER_FLEET)

    Returns
    -------
    dict with keys: severity, msg, cargo_lost, ships_lost, treasury_cost,
                    zone_name, cargo_good
    """
    roll = rng.random()

    # Escolta reduces effective severity roll (min 0.0)
    escort_reduction = min(
        config.ESCOLTA_REAL_SEVERITY_REDUCE,
        escolta_strength * 0.05,
    )
    effective_roll = max(0.0, roll - escort_reduction)

    z_mult, zone_name = fleet.in_zone

    # ── MINOR: corsarios huyen ───────────────────────────────────────────────
    if effective_roll < config.PIRATE_SEVERITY_MINOR:
        fleet.state = ATTACKED
        msg = (
            f"Corsarios avistados cerca de {zone_name or 'alta mar'}, "
            f"pero huyeron al ver la escolta de {fleet.ships} naves."
            if escolta_strength > 0
            else f"Corsarios avistados en {zone_name or 'alta mar'} — "
                 f"huyen antes de alcanzar la flota de {fleet.merchant_name}."
        )
        result = {"severity": "minor", "msg": msg,
                  "cargo_lost": 0.0, "ships_lost": 0, "treasury_cost": 0.0}

    # ── PILLAGE: saqueo parcial ──────────────────────────────────────────────
    elif effective_roll < config.PIRATE_SEVERITY_PILLAGE:
        lost_frac  = rng.uniform(config.PIRATE_PILLAGE_CARGO_MIN,
                                 config.PIRATE_PILLAGE_CARGO_MAX)
        cargo_lost = fleet.cargo_qty * lost_frac
        fleet.cargo_qty   = max(0.0, fleet.cargo_qty - cargo_lost)
        fleet.cargo_value = fleet.cargo_value * (1.0 - lost_frac)
        fleet.state = ATTACKED
        msg = (
            f"¡SAQUEO! Filibusteros abordaron la flota de {fleet.merchant_name} "
            f"en {zone_name or 'alta mar'}: "
            f"{lost_frac:.0%} del {fleet.cargo_good} robado "
            f"({cargo_lost:.1f} unidades)."
        )
        result = {"severity": "pillage", "msg": msg,
                  "cargo_lost": round(cargo_lost, 2), "ships_lost": 0, "treasury_cost": 0.0}

    # ── CAPTURE: nave apresada ───────────────────────────────────────────────
    elif effective_roll < config.PIRATE_SEVERITY_CAPTURE:
        ships_lost = 1 if fleet.ships > 0 else 0
        fleet.ships = max(0, fleet.ships - ships_lost)
        fleet.state = ATTACKED
        msg = (
            f"¡NAVE APRESADA! Piratas capturaron un galeón de {fleet.merchant_name} "
            f"en {zone_name or 'alta mar'}. "
            f"Rescate de {config.PIRATE_CAPTURE_RANSOM:.0f} PoE exigido al Gobernador."
        )
        result = {"severity": "capture", "msg": msg,
                  "cargo_lost": 0.0, "ships_lost": ships_lost,
                  "treasury_cost": config.PIRATE_CAPTURE_RANSOM if ships_lost else 0.0}   # no ship, no ransom

    # ── SINKING: hundimiento ─────────────────────────────────────────────────
    else:
        ships_lost = 1 if fleet.ships > 0 else 0
        all_cargo  = fleet.cargo_qty
        fleet.ships    = max(0, fleet.ships - ships_lost)
        fleet.cargo_qty   = 0.0
        fleet.cargo_value = 0.0
        fleet.state = ATTACKED
        msg = (
            f"¡NAVE HUNDIDA! Un galeón de {fleet.merchant_name} "
            f"fue enviado al fondo del mar en {zone_name or 'alta mar'}. "
            f"Tripulación perdida. Todo el {fleet.cargo_good} destruido "
            f"({all_cargo:.1f} unidades)."
        )
        result = {"severity": "sinking", "msg": msg,
                  "cargo_lost": round(all_cargo, 2), "ships_lost": ships_lost,
                  "treasury_cost": 0.0}

    result["zone_name"]  = zone_name
    result["cargo_good"] = fleet.cargo_good
    result["fleet_id"]   = fleet.fleet_id
    result["merchant"]   = fleet.merchant_name

    fleet.attack_log.append(result)
    return result


# ── Convenience: lat/lon → canvas pixel (for JS rendering reference) ─────────
def latlon_to_canvas_frac(lat: float, lon: float) -> Tuple[float, float]:
    """
    Normalise (lat, lon) to fractional canvas coordinates (x_frac, y_frac)
    using the Caribbean map bounds from config.

    x_frac = (lon − lon_min) / (lon_max − lon_min)
    y_frac = (lat_max − lat) / (lat_max − lat_min)   [Y axis inverted]
    """
    lat_min, lat_max = config.CARIB_LAT_MIN, config.CARIB_LAT_MAX
    lon_min, lon_max = config.CARIB_LON_MIN, config.CARIB_LON_MAX
    x = (lon - lon_min) / (lon_max - lon_min)
    y = (lat_max - lat) / (lat_max - lat_min)
    return round(x, 4), round(y, 4)


def port_canvas_fracs() -> Dict[str, Tuple[float, float]]:
    """Return {port_name: (x_frac, y_frac)} for all known ports."""
    return {name: latlon_to_canvas_frac(lat, lon)
            for name, (lat, lon) in PORT_COORDS.items()}
