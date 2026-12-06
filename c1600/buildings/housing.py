# -*- coding: utf-8 -*-
"""
c1600/buildings/housing.py  —  Cartagena | Housing Tiers
==========================================================
Housing is NOT a Building subclass — it carries no workers, no inventory,
and no production logic.  Instead it is a Governor-managed capacity
infrastructure:  the Governor accumulates a build fund from treasury
spending each turn and "constructs" a tier when the fund crosses the
tier's construction cost.

The built structures are tracked in Governor.built_structures and their
combined capacity is added to Town.housing_capacity.

Three tiers correspond to the three wealth strata
--------------------------------------------------
  Casas Comunes   — basic worker tenements (serves poor stratum)
  Mesones         — artisan lodgings / inns  (serves middle stratum)
  Casas Grandes   — merchant manors          (serves high stratum)

Each tier has:
  construction_cost : one-time PoE deducted from the Governor's housing
                      build fund when the structure is completed.
  capacity_units    : population slots added to Town.housing_capacity.
  maintenance       : PoE deducted from treasury each turn while the
                      structure stands.
  strata_served     : which happiness bucket benefits most (used by the
                      Governor to prioritise which tier to build next).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from c1600.sim import config


@dataclass(frozen=True)
class HousingTier:
    """
    Immutable descriptor for one housing tier.

    Attributes
    ----------
    name              : internal key (snake_case)
    label             : Spanish display name shown in logs / HTML
    construction_cost : one-time PoE from Governor build fund
    capacity_units    : population slots added to Town.housing_capacity
    maintenance       : PoE/turn deducted from treasury while standing
    strata_served     : "poor" | "middle" | "high" — primary beneficiary
    timber_required   : units of cut_timber consumed per build (Phase 1)
    brick_required    : units of fired_brick consumed per build (Phase 1)

    The full bill of materials per build (timber, brick, stone, lime, tile)
    is `materials`, read from config.GOV_HOUSING_MATERIAL_COSTS.
    """
    name:              str
    label:             str
    construction_cost: float
    capacity_units:    int
    maintenance:       float
    strata_served:     str
    timber_required:   float = 0.0   # cut_timber units; 0 = no material check (legacy)
    brick_required:    float = 0.0   # fired_brick units; 0 = no material check (legacy)

    @property
    def materials(self) -> dict:
        """{good: units} drawn from the town depot per build."""
        return dict(config.GOV_HOUSING_MATERIAL_COSTS.get(
            self.name, {"cut_timber": self.timber_required, "fired_brick": self.brick_required}))


# ---------------------------------------------------------------------------
# TIER REGISTRY — ordered cheapest first (Governor builds in this priority)
# ---------------------------------------------------------------------------

HOUSING_TIERS: List[HousingTier] = [
    HousingTier(
        name              = "casas_comunes",
        label             = "Casas Comunes",
        construction_cost = 200.0,
        capacity_units    = 300,
        maintenance       = 1.0,
        strata_served     = "poor",
        timber_required   = config.GOV_HOUSING_TIMBER_CASAS_COMUNES,
        brick_required    = config.GOV_HOUSING_BRICK_CASAS_COMUNES,
    ),
    HousingTier(
        name              = "mesones",
        label             = "Mesones",
        construction_cost = 400.0,
        capacity_units    = 500,
        maintenance       = 2.0,
        strata_served     = "middle",
        timber_required   = config.GOV_HOUSING_TIMBER_MESONES,
        brick_required    = config.GOV_HOUSING_BRICK_MESONES,
    ),
    HousingTier(
        name              = "casas_grandes",
        label             = "Casas Grandes",
        construction_cost = 700.0,
        capacity_units    = 400,
        maintenance       = 3.5,
        strata_served     = "high",
        timber_required   = config.GOV_HOUSING_TIMBER_CASAS_GRANDES,
        brick_required    = config.GOV_HOUSING_BRICK_CASAS_GRANDES,
    ),
]

# Lookup by name for serialisation / deserialisation
HOUSING_TIER_BY_NAME: dict = {t.name: t for t in HOUSING_TIERS}


def cheapest_affordable(build_fund: float) -> HousingTier | None:
    """Return the cheapest tier the build fund can cover, or None."""
    for tier in HOUSING_TIERS:
        if build_fund >= tier.construction_cost:
            return tier
    return None


def tier_for_stratum(stratum: str) -> HousingTier:
    """Return the tier that primarily serves a given stratum."""
    for tier in HOUSING_TIERS:
        if tier.strata_served == stratum:
            return tier
    return HOUSING_TIERS[0]   # fallback: cheapest tier
