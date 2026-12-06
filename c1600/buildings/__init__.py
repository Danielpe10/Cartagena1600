# c1600/buildings/__init__.py
"""
buildings  --  Cartagena | Physical Asset Package
=========================================================
Buildings are physical infrastructure owned by Casa agents.
They hold no gold of their own — all economic accounting
lives on the owning Casa.  Buildings encapsulate production
logic, worker management, and overhead; the Casa handles
decisions about what to build, trade, and price.

Architecture
────────────
  Building (base)        ← abstract base, this package
    ├── Farm             ← Stage-1 production  (was CottonFarmer)
    ├── Mill             ← Stage-2 processing  (was Mill agent)
    ├── Workshop         ← Stage-3 finishing   (was Weaver agent)
    └── Bodega           ← Storage for hire    (was Bodega agent)

Ownership model
───────────────
  building.owner  →  Casa (back-reference set by Casa.add_building())
  building.inventory  →  property → owner.inventory  (shared pool)
  building.gold       →  property → owner.gold        (read)
  building._deduct(n) →  owner.gold -= n; owner.cost_this_turn += n

Licence model
─────────────
  Casa.licenses: Set[str]
    "farm"      → may own Farm buildings
    "industry"  → may own Mill and Workshop buildings
    "trade"     → may own cargo and ship goods inter-city
  Any Casa may own a Bodega regardless of other licences.

Convenience imports
───────────────────
  from buildings import Building, Farm, Mill, Workshop, Bodega
"""

from c1600.buildings.base import Building

# Subclasses imported lazily when defined (Steps 2–5).
from c1600.buildings.farm import Farm
from c1600.buildings.mill import Mill
from c1600.buildings.workshop import Workshop
from c1600.buildings.bodega import Bodega

__all__ = [
    "Building",
    "Farm",
    "Mill",
    "Workshop",
    "Bodega",
]
