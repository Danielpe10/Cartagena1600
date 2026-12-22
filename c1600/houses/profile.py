# -*- coding: utf-8 -*-
"""
c1600/houses/profile.py  --  Cartagena | Agent Profile
=========================================================
Defines the personality space that shapes every agent's decisions.

Two systems live here:

1. AgentProfile dataclass
   Concrete per-agent configuration used directly by rule-based
   decision methods in Weaver, CottonFarmer, etc.

2. (α, β) parameter space  (from MMO Economist WWW '24)
   A 2-D continuous space that maps onto AgentProfile values.
   α = monetary sensitivity  (0=time-rich, 1=money-willing)
   β = time preference       (0=patient/stockpiler, 1=impatient/flipper)

   from_params(name, α, β) generates an AgentProfile by interpolating
   across the parameter space.  In Phase 2, the LLM system prompt is
   built from the same (α, β) values — no hand-written voice_template
   needed.

3. ARCHETYPE_PRESETS
   Named shortcuts mapping historical merchant archetypes to
   pre-set (α, β) coordinates.  Used by SimEngine and tests.
   Any agent can also be constructed with arbitrary (α, β) values
   to sample a continuous distribution (Phase 3+).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Tuple


# ---------------------------------------------------------------------------
# AGENT PROFILE DATACLASS
# ---------------------------------------------------------------------------

@dataclass
class AgentProfile:
    """
    Static personality that governs an agent's rule-based decisions.

    In Phase 2 this feeds directly into the LLM system prompt via
    cerebro.build_context().  Every field has a docstring-quality
    comment explaining its role.

    Parameters
    ----------
    name            : display name of the trading house
    archetype       : human-readable label (shown in logs + UI)
    alpha           : monetary sensitivity  α ∈ [0, 1]
                      0 = prefers time investment (grinds production)
                      1 = prefers spending gold to solve problems
    beta            : time preference  β ∈ [0, 1]
                      0 = patient, builds stockpiles, holds price firm
                      1 = impatient, flips inventory fast, undercuts
    price_markup    : target margin above cost basis  (e.g. 0.30 = 30%)
    price_aggression: blend weight for cost-plus vs. competitor-undercut
                      0.0 = always undercut cheapest rival by 3%
                      1.0 = always use own cost-plus price
    preferred_good  : "cloth" or "luxury_cloth" — main production target
    target_inventory: units to hold in reserve before posting sell orders
    max_workers     : hiring ceiling
    reserve_gold    : always keep this much gold; triggers scale-back
    risk_tolerance  : 0=cautious (fire quickly), 1=reckless (hire anyway)
    voice_template  : one-sentence character brief for LLM in Phase 2
    """
    name:             str
    archetype:        str
    alpha:            float   # monetary sensitivity  α
    beta:             float   # time preference       β
    price_markup:     float
    price_aggression: float
    preferred_good:   str
    target_inventory: int
    max_workers:      int
    reserve_gold:     float
    risk_tolerance:   float
    voice_template:   str


# ---------------------------------------------------------------------------
# (α, β) → AgentProfile FACTORY
# ---------------------------------------------------------------------------

def from_params(
    name:          str,
    alpha:         float,
    beta:          float,
    preferred_good: str = "cloth",
) -> AgentProfile:
    """
    Generate an AgentProfile by interpolating the (α, β) parameter space.

    Mapping rules (derived from MMO Economist archetypes):

      price_markup     : high α → willing to pay more → charges more
                         0.15 + α × 0.35  →  [0.15, 0.50]

      price_aggression : high β (impatient) → undercuts rivals
                         1.0 - β × 0.90    →  [0.10, 1.00]

      target_inventory : low β (patient) → keeps more back when it sells
                         int(1 + (1-β) × 4)  →  [1, 5]

      max_workers      : high α → more investment in labour
                         int(4 + α × 8)   →  [4, 12]

      reserve_gold     : low α (cautious with money) → bigger reserve
                         50 + (1-α) × 250  →  [50, 300]

      risk_tolerance   : mirrors α directly
                         α                 →  [0, 1]

    Parameters
    ----------
    name           : trading house name
    alpha          : monetary sensitivity  ∈ [0, 1]
    beta           : time preference       ∈ [0, 1]
    preferred_good : "cloth" or "luxury_cloth"
    """
    alpha = max(0.0, min(1.0, alpha))
    beta  = max(0.0, min(1.0, beta))

    price_markup     = round(0.15 + alpha * 0.35, 3)
    price_aggression = round(1.0  - beta  * 0.90, 3)
    target_inventory = int(1 + (1.0 - beta) * 4)   # was 5+(1-β)×20 — caused 23-unit hoarding
    max_workers      = int(6 + alpha * 6)   # min 6 so thread→cloth chain always works
    reserve_gold     = round(50.0 + (1.0 - alpha) * 250.0, 1)
    risk_tolerance   = round(alpha, 3)

    # Derive archetype label from quadrant
    archetype = _quadrant_label(alpha, beta)

    # Voice template: terse strategic brief for LLM Phase 2
    voice_template = _voice_brief(alpha, beta, preferred_good)

    return AgentProfile(
        name             = name,
        archetype        = archetype,
        alpha            = alpha,
        beta             = beta,
        price_markup     = price_markup,
        price_aggression = price_aggression,
        preferred_good   = preferred_good,
        target_inventory = target_inventory,
        max_workers      = max_workers,
        reserve_gold     = reserve_gold,
        risk_tolerance   = risk_tolerance,
        voice_template   = voice_template,
    )


def _quadrant_label(alpha: float, beta: float) -> str:
    """Map (α, β) quadrant to a descriptive archetype label."""
    if alpha >= 0.5 and beta >= 0.5:
        return "Aggressive Speculator"
    if alpha >= 0.5 and beta < 0.5:
        return "Efficient Producer"
    if alpha < 0.5 and beta >= 0.5:
        return "Opportunistic Trader"
    return "Cautious Merchant"


def _voice_brief(alpha: float, beta: float, preferred_good: str) -> str:
    """Generate a one-sentence strategic brief from (α, β)."""
    good_label = "luxury cloth" if preferred_good == "luxury_cloth" else "cloth"
    if alpha > 0.7 and beta > 0.7:
        return f"Spend freely, undercut rivals, and move {good_label} fast."
    if alpha > 0.7 and beta <= 0.7:
        return f"Invest in workers, maintain quality {good_label}, price firmly."
    if alpha <= 0.7 and beta > 0.7:
        return f"Minimise costs, undercut competitors, turn {good_label} quickly."
    return f"Preserve gold, stockpile {good_label}, and wait for the right price."


# ---------------------------------------------------------------------------
# ARCHETYPE PRESETS
# ---------------------------------------------------------------------------
# Named (α, β) coordinates for the five canonical merchant types.
# Each maps to a specific point in the parameter space and carries
# a hand-tuned preferred_good and display name template.
#
# Use these as SimEngine defaults.  Phase 3+ samples continuously.

@dataclass
class _ArchetypeSpec:
    alpha:          float
    beta:           float
    preferred_good: str
    name_template:  str    # {0} is replaced with the house name


ARCHETYPE_PRESETS: Dict[str, _ArchetypeSpec] = {

    # High α (money-willing), high β (impatient) → aggressive undercut
    "Aggressive Speculator": _ArchetypeSpec(
        alpha=0.85, beta=0.90,
        preferred_good="cloth",
        name_template="{0}",
    ),

    # High α, low β → invest in capacity, hold price
    "Efficient Producer": _ArchetypeSpec(
        alpha=0.50, beta=0.45,
        preferred_good="cloth",
        name_template="{0}",
    ),

    # Very high α, very low β → high margins, small volumes, patient
    "Royal Monopolist": _ArchetypeSpec(
        alpha=0.25, beta=0.10,
        preferred_good="luxury_cloth",
        name_template="{0}",
    ),

    # Very high β, moderate α → fast-moving smuggler, low reserve
    "Smuggler": _ArchetypeSpec(
        alpha=0.90, beta=0.85,
        preferred_good="luxury_cloth",
        name_template="{0}",
    ),

    # Low α, low β → cautious, big reserve, patient stockpiler
    "Cautious Merchant": _ArchetypeSpec(
        alpha=0.15, beta=0.30,
        preferred_good="cloth",
        name_template="{0}",
    ),

    # ── Farmer archetypes ─────────────────────────────────────────────────

    # Large landowner, patient, price-seeking, bets on best crop
    "Grande Hacienda": _ArchetypeSpec(
        alpha=0.70, beta=0.20,
        preferred_good="cloth",    # preferred_good unused for farmers
        name_template="{0}",
    ),

    # Small subsistence farmer, sells fast, price-taker
    "Pequeño Agricultor": _ArchetypeSpec(
        alpha=0.20, beta=0.80,
        preferred_good="cloth",
        name_template="{0}",
    ),

    # Medium land, bets heavily on indigo cash crop
    "Indigo Specialist": _ArchetypeSpec(
        alpha=0.75, beta=0.40,
        preferred_good="cloth",
        name_template="{0}",
    ),
}


def make_preset(archetype_key: str, name: str) -> AgentProfile:
    """
    Construct an AgentProfile from a named archetype preset.

    Parameters
    ----------
    archetype_key : key from ARCHETYPE_PRESETS
    name          : trading house name

    Example
    -------
    >>> p = make_preset("Smuggler", "Taller Moreau")
    """
    if archetype_key not in ARCHETYPE_PRESETS:
        raise KeyError(
            f"Unknown archetype '{archetype_key}'. "
            f"Valid keys: {list(ARCHETYPE_PRESETS)}"
        )
    spec    = ARCHETYPE_PRESETS[archetype_key]
    profile = from_params(name, spec.alpha, spec.beta, spec.preferred_good)
    # Preserve the canonical archetype name from the preset key — the
    # quadrant label from from_params() may differ for edge coordinates.
    profile.archetype = archetype_key
    return profile
