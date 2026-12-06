# -*- coding: utf-8 -*-
"""
c1600/systems/trade_policy.py  --  Cartagena | Trade Policy & Player Directives
=========================================================================
Two dataclasses that give the human player control over the economy's
outer-loop policy levers — the Crown's trade & fiscal instruments.

  TradePolicy     — per-good import tariff rates (almojarifazgo).
                    A tariff on good X inflates every import shipment of X
                    by (1 + rate) × FOB_price.  Imports become more expensive,
                    local producers can compete, and the Crown collects customs
                    revenue (added to treasury after market clearing).

  PlayerDirectives — the full set of player-controlled policy overrides.
                    Passed to Governor.act() each turn.  Unset / None fields
                    leave the AI Governor in charge of that lever.

Historical context
------------------
The almojarifazgo (customs duty) was collected by Crown officials at
the Puerto de Cartagena on all goods arriving from Spain or other ports.
Typical rates early colonial era: 7.5% on Spanish goods, 15–30% on goods from
other origins.  The player can set rates from 0 (free trade) to 150%
(effectively prohibitive).

  0.00 = free trade   — Crown gets nothing; imports compete freely
  0.10 = 10% levy     — modest protection; slight price boost
  0.30 = 30% levy     — significant protection; local industry boosted
  0.75 = 75% levy     — near-prohibitive; heavy treasury gain if goods sell
  1.50 = 150% levy    — effectively bans that import (maximum rate)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


# ---------------------------------------------------------------------------
# TRADE POLICY
# ---------------------------------------------------------------------------

@dataclass
class TradePolicy:
    """
    Per-good tariff schedule applied to incoming foreign shipments.

    import_tariffs : Dict[str → float]
        Rate is added on top of the FOB × MARKUP import price.
        Example: good="clothing", rate=0.30 means clothing imports arrive
        at fob_price × MARKUP × 1.30 — 30 % more expensive than free trade.
        Rate 0.0 (default for all goods) = no tariff.

    export_tariffs : Dict[str → float]   (reserved — Phase D)
        Future: levy on goods exported out of Cartagena.
    """
    import_tariffs: Dict[str, float] = field(default_factory=dict)
    export_tariffs: Dict[str, float] = field(default_factory=dict)

    def import_tariff(self, good: str) -> float:
        """Return the import tariff rate for `good` (0.0 if not set)."""
        return max(0.0, min(1.50, self.import_tariffs.get(good, 0.0)))

    def export_tariff(self, good: str) -> float:
        """Return the export tariff rate for `good` (0.0 if not set)."""
        return max(0.0, min(1.00, self.export_tariffs.get(good, 0.0)))

    def summary(self) -> str:
        """Human-readable summary of active tariffs."""
        active = [
            f"{g}={r:.0%}"
            for g, r in sorted(self.import_tariffs.items())
            if r > 0
        ]
        return ("Tariffs: " + ", ".join(active)) if active else "Tariffs: none"


# ---------------------------------------------------------------------------
# PLAYER DIRECTIVES
# ---------------------------------------------------------------------------

@dataclass
class PlayerDirectives:
    """
    Human player policy overrides fed to Governor.act() each turn.

    All fields default to None / empty dict, meaning the AI Governor
    uses its own rules for that lever.

    trade_policy
        Import (and future export) tariff rates.  Applied unconditionally
        whenever a foreign shipment arrives — the AI cannot override tariffs.

    tax_rate_override
        If set, the Governor's automatic tax-adjustment logic is bypassed
        and the alcabala is pinned to this exact rate.
        Valid range enforced: 0.01 – 0.15.
        None = AI adjusts tax based on revenue trends and profitability.

    spending_caps
        Maximum PoE per turn per spending category.  The Governor's
        priority AI still allocates within these caps — it never exceeds
        them, but may spend less if priorities are low.
        Keys: "guards", "patrols", "sanitation", "housing".
        Example: {"guards": 10.0} caps guards at 10 PoE/turn regardless
        of how many bankruptcies the AI observed.
        Empty dict = AI uses its own configured maxima.
    """
    trade_policy:      TradePolicy      = field(default_factory=TradePolicy)
    tax_rate_override: Optional[float]  = None
    spending_caps:     Dict[str, float] = field(default_factory=dict)
    # The Governor's own orders: PoE per turn he commands for a line (guards, patrols,
    # sanitation, housing, escolta). An ordered line ignores the rule and any cap.
    spending_orders:   Dict[str, float] = field(default_factory=dict)
    # F1.1 — per-product alcabala overrides (good → rate 0.0-0.25).
    # Empty dict = static config.PRODUCT_ALCABALA defaults apply.
    # When a good key is present here it takes precedence over both the
    # config defaults AND the agent-type tier, matching the roadmap spec.
    alcabala_rates:    Dict[str, float] = field(default_factory=dict)

    # ── Factory ──────────────────────────────────────────────────────────

    @staticmethod
    def default() -> "PlayerDirectives":
        """
        Return PlayerDirectives with baseline protective tariffs.

        Bread (pan) and clothing are the two goods most vulnerable to
        import undercutting: local production costs exceed the free-trade
        import price, so without tariff protection domestic producers
        cannot compete and demand goes unmet.

        Rates chosen to give local industry a ~20-30 % cost advantage
        without completely closing the port:
          bread    0.20 — local bread ~13 PoE vs import ~8.40→~10.1 PoE
          clothing 0.25 — tilts balance toward Telares workshops

        alcabala_rates is left empty so config.PRODUCT_ALCABALA defaults
        are used; the player can override individual goods via the UI.
        """
        return PlayerDirectives(
            trade_policy=TradePolicy(
                import_tariffs={"bread": 0.20, "clothing": 0.25},
            )
        )

    # ── Serialisation ────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Serialise to a plain dict for the JSON API / snapshot."""
        return {
            "import_tariffs":    dict(self.trade_policy.import_tariffs),
            "export_tariffs":    dict(self.trade_policy.export_tariffs),
            "tax_rate_override": self.tax_rate_override,
            "spending_caps":     dict(self.spending_caps),
            "spending_orders":   dict(self.spending_orders),
            "alcabala_rates":    dict(self.alcabala_rates),
        }

    @staticmethod
    def from_dict(d: dict) -> "PlayerDirectives":
        """
        Deserialise from a JSON-derived dict (e.g. from POST /directives).

        Validates types and clamps ranges so bad API input can't crash the sim.
        """
        try:
            import_tariffs = {
                str(k): max(0.0, min(1.50, float(v)))
                for k, v in d.get("import_tariffs", {}).items()
            }
            export_tariffs = {
                str(k): max(0.0, min(1.00, float(v)))
                for k, v in d.get("export_tariffs", {}).items()
            }
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Bad tariff data: {exc}") from exc

        tx = d.get("tax_rate_override")
        if tx is not None:
            try:
                tx = max(0.01, min(0.15, float(tx)))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Bad tax_rate_override: {exc}") from exc

        try:
            caps = {
                str(k): max(0.0, float(v))
                for k, v in d.get("spending_caps", {}).items()
            }
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Bad spending_caps: {exc}") from exc

        # F1.1 — per-product alcabala rates: clamped 0–25 %
        try:
            alcabala_rates = {
                str(k): max(0.0, min(0.25, float(v)))
                for k, v in d.get("alcabala_rates", {}).items()
            }
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Bad alcabala_rates: {exc}") from exc

        return PlayerDirectives(
            trade_policy      = TradePolicy(
                import_tariffs = import_tariffs,
                export_tariffs = export_tariffs,
            ),
            tax_rate_override = tx,
            spending_caps     = caps,
            spending_orders   = {str(k): max(0.0, float(v)) for k, v in (d.get("spending_orders") or {}).items()},
            alcabala_rates    = alcabala_rates,
        )
