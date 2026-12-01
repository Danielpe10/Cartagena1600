# agents/__init__.py
"""
agents  --  Cartagena agent package.

Two-layer Casa / Building architecture (v6):
  Casa          — economic actor: holds gold, owns one or more Buildings.
  Building      — physical asset: holds workers, runs production.
                  See buildings/ package for Farm, Mill, Workshop, Bodega.

Casa archetypes (by license set):
  {"farm"}           → Hacendado   (Stage-1 primary producer)
  {"industry"}       → Industrial  (Stage-2 processor or Stage-3 finisher)
  {"farm","industry"} → Vertical   (all three stages in one Casa)
  {"trade"}          → Merchant    (storage / arbitrage)

Standalone agents (not yet migrated to Casa):
  Merchant  — long-range trade between cities

Convenience imports:
    from agents import Casa, Agent, AgentProfile
    from agents import TEXTILES_CHAIN, SPIRITS_CHAIN, CHAINS
"""

from agents.profile        import AgentProfile, ARCHETYPE_PRESETS
from agents.base           import Agent
from agents.casa           import Casa
from agents.merchant       import Merchant
from resources             import CommodityChain, TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN, CHAINS

__all__ = [
    "AgentProfile",
    "ARCHETYPE_PRESETS",
    "Agent",
    # Casa / Building architecture
    "Casa",
    # Standalone agents
    "Merchant",
    # Chain objects
    "CommodityChain",
    "TEXTILES_CHAIN",
    "SPIRITS_CHAIN",
    "TOBACCO_CHAIN",
    "CACAO_CHAIN",
    "CHAINS",
]
