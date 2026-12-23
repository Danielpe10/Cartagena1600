# -*- coding: utf-8 -*-
"""
c1600/sim/engine.py  --  Cartagena | Simulation Engine
=====================================================
SimEngine orchestrates the turn loop. It owns no business logic —
every decision, price calculation, and policy action lives in the
module it belongs to. The engine's only job is to call them in the
right order and record what happened.

Turn sequence
-------------
  1.  Governor health check + policy act (housing / tax adjust)
  2.  Draw world event → apply one-time penalties
  3.  Aggregate active-event modifiers
  4.  Town regenerates endowment  (cotton_mult, dye_mult from mods)
  5.  Town adjusts labour pool    (labour_mult from mods)
  6.  Agents: decide_hiring
  7.  Agents: produce
  8.  Agents: decide_pricing
  9.  Agents: post_sell_orders
  10. Market clears               (demand_mult from mods)
  11. Agents: pay_workers
  12. Agents: check_bankruptcy
  13. End-of-turn accounting + Town tax snapshot
  14. Tick down active-event durations
  15. Record turn log

What changed vs the original monolithic engine
-----------------------------------------------
  - _aggregate_mods   → events.aggregate_mods()
  - _apply_event_penalties → events.apply_penalties()
  - duration ticking  → events.tick_durations()
  - monkey-patch demand → market.clear(demand_mult=...)
  - _print_turn / _print_final_report → reporter.py (Step 8 split)
    (kept inline here as private methods until reporter.py is built)
  - Governor.health_check + act wired in at top of each turn
  - company._companies_ref → town.agents (clean attribute name)
"""

from __future__ import annotations

import json
import os
import random
import sys
from typing import Any, Dict, List, Optional

# Imports are absolute from the c1600 package (docs/project/STRUCTURE.md, phase 1): the repository
# root must be on sys.path, as it is for `python play_server.py`, the tools and the tests.

from c1600.sim import config
from c1600.sim import ledger
from c1600.systems import gremios as _gremios
from c1600.systems import petitions as _petitions
from c1600.systems import messages as _messages
from c1600.systems import relations as _relations
from c1600.systems import laurels as _laurels
from c1600.sim import chronicle as _chronicle
from c1600.systems import people as _people
from c1600.systems import intel as _intel
from c1600.systems import politics as _politics
from c1600.systems import cabildo as _cabildo
from c1600.systems import residencia as _residencia
from c1600.systems import obras as _obras
from c1600.systems import muralla as _muralla
from c1600.systems import abasto as _abasto
from c1600.systems import censos as _censos
from c1600.systems import encomienda as _encomienda
from c1600.systems import trigo as _trigo
from c1600.systems import fiel as _fiel
from c1600.systems import agua as _agua
from c1600.systems import rescate as _rescate
from c1600.systems import prologo as _prologo
from c1600.sim.resources import BASE_PRICES, RECIPES, TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN, GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN, INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN, IRON_CHAIN, TIMBER_CHAIN, BRICK_CHAIN, STONE_CHAIN, TILE_CHAIN, WATER_CHAIN, MAIZE_CHAIN, CASSAVA_CHAIN, building_inputs
from c1600.sim.events import draw_event, calendar_events, aggregate_mods, apply_penalties, tick_durations, handle_import_arrival
from c1600.systems.town import Town
from c1600.systems.market import Market, set_alcabala_rate as _set_alcabala_rate, set_alcabala_rates as _set_alcabala_rates
from c1600.systems.governor import Governor
from c1600.systems.trade_policy import PlayerDirectives
from c1600.houses.base import Agent
from c1600.houses.profile import make_preset, ARCHETYPE_PRESETS, from_params
from c1600.houses.casa import Casa
from c1600.houses.merchant import Merchant, CargoShipment
from c1600.houses import merchant as _merchant_mod
from c1600.buildings.farm import Farm
from c1600.buildings.mill import Mill
from c1600.buildings.workshop import Workshop
from c1600.buildings.bodega import Bodega
from c1600.buildings import bodega as _bodega_mod
from c1600.buildings.base import note_out as _note_out
from c1600.systems import retornos as _retornos
from c1600.systems import tiendas as _tiendas
from c1600.buildings.aljibe import make_farm
from c1600.systems.world import World, CITY_PROFILES, TRADE_ROUTES
from c1600.sim.resources import TEXTILES_CHAIN, SPIRITS_CHAIN  # kept for backwards-compat
from c1600.systems.fleet import FleetManager  # F3.1 — fleet registry + F3.2 pirate system
from c1600.houses.player import PlayerBuilding, PlayerCasa, _PLAYER_ID_BASE    # Phase B.1 — player economic actor


# ---------------------------------------------------------------------------
# DEFAULT AGENT ROSTER
# ---------------------------------------------------------------------------
# Five named trading houses with fixed (α, β) personalities.
# SimEngine uses this when no custom agent list is provided.

_TC  = TEXTILES_CHAIN
_SC  = SPIRITS_CHAIN
_TBC = TOBACCO_CHAIN
_CC  = CACAO_CHAIN
_GC  = GRAIN_CHAIN
_MZ  = MAIZE_CHAIN   # E80: the poor's staple, grown here
_CV  = CASSAVA_CHAIN # E80, S3: yuca and casabe, the poor's bread
_MC  = MEAT_CHAIN
_FC  = FISH_CHAIN
_IC  = INDIGO_CHAIN
_QC  = QUINA_CHAIN
_GOC = GOLD_CHAIN
_IRC = IRON_CHAIN

# Interleaved roster: ordered so any n_agents ≥ 4 gives at least 1 agent per active chain,
# and n_agents ≥ 12 gives a complete viable simulation (1 per stage × 4 chains).
# Round 1 (positions 0–3):  1 primary per chain
# Round 2 (positions 4–7):  1 processor per chain
# Round 3 (positions 8–11): 1 finisher per chain
# Round 4 (positions 12–15): 2nd primary per chain
# Round 5 (positions 16–19): 2nd processor per chain
# Round 6 (positions 20–23): 2nd finisher per chain
# ---------------------------------------------------------------------------
# FRONTIER ROSTER  (5 agents — single textile chain + grain food backstop)
# ---------------------------------------------------------------------------
# Represents a nascent settlement: one large hacienda growing cotton,
# one mill spinning cloth, one workshop weaving clothing.
# A grain farm and bakery keep workers fed without external imports.
# This is just enough to bootstrap the textile chain from scratch.

_WATER_ROSTER = _agua.ROSTER                 # the city's cisterns: agua.ROSTER (plan step 2, E43)

_FRONTIER_ROSTER = [
    # (name, archetype, stage, chain)
    # ── Textile chain (complete 3-stage) ──────────────────────────────────
    # Satisfies: poor (clothing) + middle (clothing)
    ("Hacienda El Comienzo",   "Grande Hacienda",    "primary",   _TC),  # cotton farm
    ("Taller de Tejer",        "Efficient Producer", "processor", _TC),  # cloth mill
    ("Sastrería del Puerto",   "Cautious Merchant",  "finisher",  _TC),  # clothing workshop
    # ── Grain → Bread chain (complete 3-stage) ────────────────────────────
    # Satisfies: poor (bread, grain) + middle (flour)
    ("Granja Comunal",         "Pequeño Agricultor", "primary",   _MZ),  # maize farm (E80; a grain farm before)
    ("Molino de Harina",       "Efficient Producer", "processor", _GC),  # flour mill
    ("Panadería La Aurora",    "Cautious Merchant",  "finisher",  _GC),  # bakery
    # ── Fish chain (complete 3-stage) ─────────────────────────────────────
    # fresh_fish (poor basket) + salted_fish (poor) + smoked_fish (middle basket).
    ("Pesquera El Comienzo",   "Pequeño Agricultor", "primary",   _FC),  # fishing boat
    ("Saladero del Mar",       "Cautious Merchant",  "processor", _FC),  # salt curer
    ("Ahumadero El Caribe",    "Efficient Producer", "finisher",  _FC),  # smokehouse
    # ── Meat chain (complete 3-stage) ─────────────────────────────────────
    # cured_meat (middle basket) + sausages (middle basket).
    # Full chain ensures both mid-tier meat goods are locally available.
    ("Rancho del Comienzo",    "Grande Hacienda",    "primary",   _MC),  # livestock ranch
    ("Carnicería La Frontera", "Cautious Merchant",  "processor", _MC),  # curing house → cured_meat
    ("Charcutería Fronteriza", "Efficient Producer", "finisher",  _MC),  # sausage maker
    # ── Spirits chain (complete 3-stage) ──────────────────────────────────
    # rum is in BOTH middle and high demand baskets.
    # Without rum the middle stratum reaches ~67% fill and high ~17%.
    # With rum: middle ~83%, high ~33% → overall happiness ~0.80, well above
    # the 0.65 growth threshold for sustained Aldea → Villa growth.
    ("Cañaveral Fronterizo",   "Grande Hacienda",    "primary",   _SC),  # sugar-cane farm
    ("Trapiche del Pueblo",    "Efficient Producer", "processor", _SC),  # sugar → molasses
    ("Destilería La Aurora",   "Cautious Merchant",  "finisher",  _SC),  # molasses → rum
    # ── Timber chain (Phase 1 — construction materials) ───────────────────
    # Provides cut_timber for Governor housing + future shipyard/fortifications.
    ("Madereros del Río",      "Pequeño Agricultor", "primary",   TIMBER_CHAIN),  # timber logging
    ("Aserradero del Río",     "Efficient Producer", "processor", TIMBER_CHAIN),  # log → cut_timber
    # ── Masonry chain (Phase 1 — construction materials) ──────────────────
    ("Arcillares del Pueblo",  "Pequeño Agricultor", "primary",   BRICK_CHAIN),   # clay harvesting
    ("Horno de Ladrillo",      "Efficient Producer", "processor", BRICK_CHAIN),   # clay → fired_brick
    # ── Stone and lime chain (coral stone; the quarry also sells building stone)
    ("Cantera de Tierrabomba", "Pequeño Agricultor", "primary",   STONE_CHAIN),   # coral stone quarry
    ("Calera de la Bahía",     "Efficient Producer", "processor", STONE_CHAIN),   # piedra → cal
    # ── Tile chain (buys the same clay as the brick kiln; no clay pit of its own)
    ("Tejar de Turbaco",       "Efficient Producer", "processor", TILE_CHAIN),    # clay → teja
]

_DEFAULT_ROSTER = [
    # (name, archetype, stage, chain)

    # ── Round 1: Primary Producers (1 per chain) ──────────────────────────
    ("Hacienda San Marcos",    "Grande Hacienda",       "primary",   _TC),
    ("Cañaveral de Ríos",      "Grande Hacienda",       "primary",   _SC),
    ("Vega de Torquemada",     "Grande Hacienda",       "primary",   _TBC),
    ("Cacao del Orinoco",      "Grande Hacienda",       "primary",   _CC),

    # ── Round 2: Processors (1 per chain) ─────────────────────────────────
    ("Taller Moreau",          "Smuggler",              "processor", _TC),
    ("Trapiche Hernández",     "Cautious Merchant",     "processor", _SC),
    ("Secadero Bermúdez",      "Cautious Merchant",     "processor", _TBC),
    ("Molino Cacao Pérez",     "Cautious Merchant",     "processor", _CC),

    # ── Round 3: Finishers (1 per chain) ──────────────────────────────────
    ("Casa Aguirre",           "Aggressive Speculator", "finisher",  _TC),
    # A third maker of clothing (Dec 2026): with two there is a duel, with three there are sides to take.
    ("Obraje de Getsemaní",    "Cautious Merchant",     "finisher",  _TC),
    ("Casa Rondón",            "Aggressive Speculator", "finisher",  _SC),
    ("Fábrica Cienfuegos",     "Aggressive Speculator", "finisher",  _TBC),
    ("Confitería Porras",      "Smuggler",              "finisher",  _CC),

    # ── Round 4: Grain Chain (1 of each) ──────────────────────────────────
    ("Milpa de Turbaco",       "Pequeño Agricultor",    "primary",   _MZ),   # E80: maize (the Granja de Trigo before)
    ("Molino del Río",         "Efficient Producer",    "processor", _GC),
    ("Panadería La Hogaza",    "Cautious Merchant",     "finisher",  _GC),

    # ── Round 5: Meat Chain (1 of each) ───────────────────────────────────
    ("Rancho del Norte",       "Grande Hacienda",       "primary",   _MC),
    ("Carnicería El Cuchillo", "Cautious Merchant",     "processor", _MC),
    ("Charcutería La Salchicha", "Efficient Producer",  "finisher",  _MC),

    # ── Round 6: Fish Chain (1 of each) ───────────────────────────────────
    ("Pesquera del Caribe",    "Pequeño Agricultor",    "primary",   _FC),
    ("Saladero El Ancla",      "Cautious Merchant",     "processor", _FC),
    ("Ahumadero El Humo",      "Efficient Producer",    "finisher",  _FC),

    # ── Round 7: 2nd Primary Producers ────────────────────────────────────
    ("Finca Rodrigues",        "Pequeño Agricultor",    "primary",   _TC),
    ("Plantación Morcillo",    "Pequeño Agricultor",    "primary",   _SC),
    ("Granja Alcántara",       "Pequeño Agricultor",    "primary",   _TBC),
    ("Chacra Narváez",         "Pequeño Agricultor",    "primary",   _CC),

    # ── Round 8: 2nd Processors ───────────────────────────────────────────
    ("Bodega Castillo",        "Cautious Merchant",     "processor", _TC),
    ("Ingenio Balboa",         "Efficient Producer",    "processor", _SC),
    ("Tabaquería Valverde",    "Efficient Producer",    "processor", _TBC),
    ("Tahona Espinoza",        "Efficient Producer",    "processor", _CC),

    # ── Round 9: 2nd Finishers ────────────────────────────────────────────
    ("Compañía Real",          "Royal Monopolist",      "finisher",  _TC),
    ("Destilería Pedraza",     "Efficient Producer",    "finisher",  _SC),
    ("Casa Cubillana",         "Royal Monopolist",      "finisher",  _TBC),
    ("Dulcería de Ibarra",     "Cautious Merchant",     "finisher",  _CC),

    # ── Round 10: Vertically Integrated Casas (1 per chain) ───────────────
    # A VerticalCasa owns farm + mill + finish for its chain in one entity.
    # Competing against the specialist chain above creates market tension:
    # integrated casas absorb supply internally; specialists must buy on
    # the open market.  Either archetype can dominate depending on market
    # conditions — this is intentional.
    ("Compañía de Algodón",    "Efficient Producer",    "integrated", _TC),
    ("Casa del Caribe",        "Grande Hacienda",       "integrated", _SC),
    ("Empresa Tabacalera",     "Aggressive Speculator", "integrated", _TBC),
    ("Cía. Real del Cacao",    "Royal Monopolist",      "integrated", _CC),

    # ── Round 11: Indigo Chain (1 of each) ────────────────────────────────
    # Magdalena valley indigo farms → vat processors → dye refiners.
    # The dye is primarily an export good (Sevilla textile industry).
    ("Hacienda del Magdalena",  "Grande Hacienda",       "primary",   _IC),
    ("Tinas de Índigo Vargas",  "Efficient Producer",    "processor", _IC),
    ("Refinería de Tinte",      "Aggressive Speculator", "finisher",  _IC),

    # ── Round 12: Quina Chain (1 of each) ─────────────────────────────────
    # Forest harvesting → bark drying → medicinal extract.
    # Quina extract has small local medical demand and strong export value.
    ("Bosque de Quina Andina",  "Pequeño Agricultor",    "primary",   _QC),
    ("Secadero de Quina Mora",  "Cautious Merchant",     "processor", _QC),
    ("Botica de Extractos",     "Cautious Merchant",     "finisher",  _QC),

    # ── Round 13: Gold Chain (1 of each) ──────────────────────────────────
    # Alluvial gold from Chocó / Antioquia → Casa de Moneda smelting → minting.
    # Gold coin is the primary hard-currency Merchant export good.
    ("Minas del Chocó",         "Grande Hacienda",       "primary",   _GOC),
    ("Casa de Moneda",          "Royal Monopolist",      "processor", _GOC),
    ("Real Casa de la Moneda",  "Royal Monopolist",      "finisher",  _GOC),

    # ── Round 14: Iron & Tools Chain (1 of each) ──────────────────────────
    # Andean iron ore → smelting at Casa de Fundición → blacksmith workshop.
    # Tools are a CAPITAL GOOD: Mills and Workshops buy them to boost output.
    ("Minas de Hierro Andes",   "Grande Hacienda",       "primary",   _IRC),
    ("Fundición del Río",       "Efficient Producer",    "processor", _IRC),
    ("Herrería de Herrera",     "Efficient Producer",    "finisher",  _IRC),

    # ── Round 15: Timber Chain (Phase 1 — construction materials) ─────────
    # Magdalena riverside logging → Aserradero sawmill → cut_timber for Governor.
    # Governor consumes cut_timber + fired_brick to build housing — this chain
    # directly gates population capacity growth.
    ("Madereros del Río",       "Pequeño Agricultor",    "primary",   TIMBER_CHAIN),
    ("Aserradero del Río",      "Efficient Producer",    "processor", TIMBER_CHAIN),

    # ── Round 16: Masonry Chain (Phase 1 — construction materials) ────────
    # Magdalena floodplain clay → Horno de Ladrillo kiln → fired_brick.
    ("Arcillares del Pueblo",   "Pequeño Agricultor",    "primary",   BRICK_CHAIN),
    ("Horno de Ladrillo",       "Efficient Producer",    "processor", BRICK_CHAIN),

    # ── Round 17: Stone and lime chain (construction materials) ───────────
    # Coral stone quarried on Tierrabomba → Calera lime kiln → cal.
    # The quarry also sells piedra itself as building stone (Casas Grandes).
    ("Cantera de Tierrabomba",  "Pequeño Agricultor",    "primary",   STONE_CHAIN),
    ("Calera de la Bahía",      "Efficient Producer",    "processor", STONE_CHAIN),

    # ── Round 18: Tile chain (construction materials) ─────────────────────
    # Clay → Tejar roof tiles. No clay pit of its own: it buys from the
    # Arcillares del Pueblo (BRICK_CHAIN primary) in competition with the
    # brick kiln, and from the town's clay backstop.
    ("Tejar de Turbaco",        "Efficient Producer",    "processor", TILE_CHAIN),

    # ── Round 19: Casabe (E80, S3; docs/core/STAPLES_DESIGN.md) ───────────
    # Yuca grown by Ternera → baked into casabe in Getsemaní → the poor's bread.
    # At the roster's end so no house before it changes its place (Daniel, 2026-12-21: "Two new small houses").
    ("Yucal de Ternera",        "Pequeño Agricultor",    "primary",   _CV),
    ("Casabería de Getsemaní",  "Cautious Merchant",     "processor", _CV),
]


def depot_call_order(agents, turn: int) -> list:
    """The order in which the royal depot (engine step 0b) calls on houses this turn.

    The depot: the Governor's construction works only if its materials (cut_timber,
    fired_brick, piedra, cal, teja) are in town.endowment. Agents who produce these
    sell to the market, but if nobody buys the endowment stays empty. Step 0b acts as
    the "town depot" buyer: it drains agent inventories of those goods at market
    price, charging the Governor's treasury and refilling the endowment; what it buys
    is the Crown's (Town.crown_stock), kept for his housing and never sold to houses,
    beside the countryside's backstop units, which are. It is one buyer among several
    for the Aserradero, Horno de Ladrillo, Cantera, Calera and Tejar (the works and the
    wall are the others); it does not by itself keep them solvent: the depot spends
    ~1,700-2,200 PoE over 100 turns of cartagena_1600 (docs/ECON_REVIEW_FINDINGS,
    2026-12-04, the contracts slice). A house's own input stock is never bought (the
    Calera's piedra stays with the Calera), nor a good its own open works still need
    (obras.py: the Aserradero rebuilding keeps its timber). One budget per turn, shared
    by every lot: TOWN_DEPOT_TREASURY_SHARE of the treasury as it stands when the
    depot opens. (Moved here from run_turn's comment, QA 2026-12-04 finding 9.)

    The houses holding a depot good are called in roster order from a start that
    rotates with the turn number (Daniel, 2026-12-04): each holder has the first call
    in its turn, so no house's place in the roster decides who the one budget pays.
    Deterministic: the turn number is the only input. Houses holding none have
    nothing to sell and are left out, as are bankrupt houses."""
    holders = [a for a in agents if not getattr(a, "bankrupt", False)
               and any(a.inventory.get(g, 0.0) >= 1.0 for g in config.TOWN_DEPOT_GOODS)]
    k = int(turn) % len(holders) if holders else 0
    return holders[k:] + holders[:k]


# ---------------------------------------------------------------------------
# SIM ENGINE
# ---------------------------------------------------------------------------

class SimEngine:
    """
    Orchestrates one full simulation run.

    Parameters
    ----------
    n_agents  : number of Weaver agents to create (max = len(_DEFAULT_ROSTER))
    seed      : RNG seed for reproducibility (default: config.DEFAULT_SEED)
    verbose   : print turn-by-turn output to stdout
    agents    : optional pre-built agent list; overrides n_agents if supplied
    """

    def __init__(
        self,
        n_agents:      int             = config.DEFAULT_COMPANIES,
        seed:          Optional[int]   = config.DEFAULT_SEED,
        verbose:       bool            = True,
        agents:        Optional[list]  = None,
        active_cities: Optional[list]  = None,
        n_merchants:   int             = 0,
        scenario:      str             = "default",
        prologue:      bool            = False,
    ) -> None:
        self.rng      = random.Random(seed)
        self.seed     = seed          # stored so play_server can log it
        self.verbose  = verbose
        self.turn     = 0
        self.scenario = scenario

        # ── Scenario config lookup ─────────────────────────────────────────
        # Load scenario overrides (defaults to "default" if key not found).
        sc = config.SCENARIO_CONFIGS.get(scenario, config.SCENARIO_CONFIGS["default"])

        # n_agents: scenario sets the roster size unless caller overrides explicitly.
        # We detect "explicit override" by checking if caller passed a non-default value.
        # Since default is DEFAULT_COMPANIES, we use scenario value only if still at default.
        if n_agents == config.DEFAULT_COMPANIES and scenario != "default":
            n_agents = sc["n_agents"]

        # n_merchants: apply from scenario config when caller passes the default (0).
        if n_merchants == 0:
            n_merchants = sc.get("n_merchants", 0)

        # Core objects — apply scenario population + housing capacity
        self.market     = Market()
        self.gremios    = _gremios.GremioBook()   # guilds of one trade (gremios.py)
        self.market.gremios = self.gremios
        self.petitions  = _petitions.PetitionBook()   # what houses ask of the Governor
        self.messages   = _messages.MessageBook()     # what agents say to one another
        self.relations  = _relations.RelationBook()   # what has passed between each pair of agents
        self.laurels    = _laurels.Ledgers()          # the deeds each house is remembered by (laurels.py)
        self.people     = _people.PeopleBook(seed)        # the families behind the houses
        self.intel      = _intel.IntelBook(seed)          # what agents know of one another, and whether it was true
        self.politics   = _politics.PoliticsBook()        # debts, gifts, cases before the Governor, licences granted
        self.cabildo    = _cabildo.CabildoBook()          # the city council: seats, elections, motions, tasas
        self.market.tasas = self.cabildo.tasas
        self.residencia = _residencia.Residencia(seed)    # the Crown's audit of the Governor
        self.obras      = _obras.WorksBook()              # the book of works: every building takes materials and time
        self.muralla    = _muralla.Muralla()              # the wall by auction: stretches let by remate (muralla.py)
        self.town       = Town(population=sc["population"])
        self.tiendas    = _tiendas.Tiendas(self.town.population)   # the town's shops, built by the well-off (tiendas.py, E73)
        self.town.housing_capacity = sc["housing_capacity"]
        self.governor   = Governor()
        self.governor.treasury = sc["treasury_seed"]
        self.world        = World(active_cities=active_cities or ["cartagena"], seed=seed or 1700)
        self.directives   = PlayerDirectives.default()   # no overrides until player acts
        self.n_merchants  = n_merchants
        # F3.1 — fleet registry; synced each turn after Phase C merchant decisions.
        self.fleet_manager = FleetManager()
        self.ledger = ledger.Ledger()   # named money flows (ledger.py)
        ledger.use(self.ledger)

        # Track city tier for transition events
        self._last_city_tier: int = self.town.city_tier

        # Scenario-relative treasury reserve floor for growth check.
        # Default scenario: 0.20 × 200 = 40 PoE.
        # Frontier scenario: 0.20 × 120 = 24 PoE — proportional to smaller purse.
        self._treasury_reserve_floor: float = (
            config.GOV_TREASURY_RESERVE * sc["treasury_seed"]
        )

        # Build agents
        Agent._id_counter = 0
        self.shipment_ids = _merchant_mod.ShipmentIds()     # this world's own counter (see agents/merchant.py)
        _merchant_mod.use_ids(self.shipment_ids)
        if agents is not None:
            self.agents: List[Agent] = agents
        else:
            # Parametric multi-chain spawn: iterate roster up to n_agents.
            # Each entry is (name, archetype, stage, chain).
            # Frontier scenario uses a shorter specialized roster.
            active_roster = (
                _FRONTIER_ROSTER
                if sc.get("roster") == "frontier"
                else _DEFAULT_ROSTER
            )
            roster_slice = active_roster[:n_agents]

            built: List[Agent] = []

            for name, archetype, stage, chain in roster_slice:
                profile = make_preset(archetype, name)

                if stage == "finisher":
                    # Hacendado Casa with one Workshop building (Stage-3 finisher)
                    casa = Casa(
                        profile       = profile,
                        starting_gold = self.rng.uniform(
                            config.STARTING_GOLD_MIN,
                            config.STARTING_GOLD_MAX,
                        ),
                        licenses = {"industry"},
                    )
                    workshop = Workshop(chain=chain)
                    casa.add_building(workshop, pay_construction=False)
                    # Pre-load finished goods so the Casa can sell from turn 1
                    # and finishers can signal demand to upstream processors early.
                    fin_recipe  = RECIPES.get(chain.finished, {})
                    fin_workers = fin_recipe.get("workers", 3)
                    fin_output  = fin_recipe.get("output_qty", 1)
                    fin_batches = max(1, profile.max_workers // max(1, fin_workers))
                    fin_qty     = fin_batches * fin_output * config.AGENT_STARTING_FIN_TURNS
                    casa.inventory[chain.finished] = float(fin_qty)
                    built.append(casa)

                elif stage == "processor":
                    # Industrial Casa with one Mill building (Stage-2 processor)
                    casa = Casa(
                        profile       = profile,
                        starting_gold = self.rng.uniform(
                            config.STARTING_GOLD_MIN,
                            config.STARTING_GOLD_MAX,
                        ),
                        licenses = {"industry"},
                    )
                    mill = Mill(chain=chain)
                    casa.add_building(mill, pay_construction=False)
                    # Pre-load intermediate goods so finishers can buy immediately
                    # and the chain has momentum from turn 1.
                    inter_recipe  = RECIPES.get(chain.intermediate, {})
                    inter_workers = inter_recipe.get("workers", 2)
                    inter_output  = inter_recipe.get("output_qty", 1)
                    inter_batches = max(1, profile.max_workers // max(1, inter_workers))
                    inter_qty     = inter_batches * inter_output * config.AGENT_STARTING_INTER_TURNS
                    casa.inventory[chain.intermediate] = float(inter_qty)
                    built.append(casa)

                elif stage == "primary":
                    # Hacendado Casa with one Farm building (Stage-1 producer).
                    # Grande Hacienda archetype gets colonial-scale land + capital:
                    # historically these encomiendas held dozens of caballerías
                    # and employed scores of enslaved + indentured labourers.
                    is_grande = (archetype == "Grande Hacienda")
                    if is_grande:
                        land = self.rng.randint(
                            config.GRANDE_HACIENDA_LAND_MIN,
                            config.GRANDE_HACIENDA_LAND_MAX,
                        )
                        profile.max_workers = config.GRANDE_HACIENDA_MAX_WORKERS
                        gold = self.rng.uniform(
                            config.GRANDE_HACIENDA_GOLD_MIN,
                            config.GRANDE_HACIENDA_GOLD_MAX,
                        )
                    else:
                        land = self.rng.randint(
                            config.FARMER_LAND_MIN,
                            config.FARMER_LAND_MAX,
                        )
                        gold = self.rng.uniform(
                            config.FARMER_GOLD_MIN,
                            config.FARMER_GOLD_MAX,
                        )
                    casa = Casa(
                        profile       = profile,
                        starting_gold = gold,
                        licenses = {"farm"},
                    )
                    farm = make_farm(chain, land, rng=self.rng)
                    casa.add_building(farm, pay_construction=False)
                    # Pre-load raw crop inventory so the hacienda can sell
                    # from turn 1 and signal supply to downstream processors.
                    if is_grande:
                        raw_recipe = RECIPES.get(chain.raw, {})
                        raw_workers = raw_recipe.get("workers", 1)
                        raw_output  = raw_recipe.get("output_qty", 1)
                        raw_batches = max(1, profile.max_workers // max(1, raw_workers))
                        raw_qty     = raw_batches * raw_output * config.AGENT_STARTING_INTER_TURNS
                        casa.inventory[chain.raw] = float(raw_qty)
                    built.append(casa)

                elif stage == "integrated":
                    # Vertically integrated Casa: Farm + Mill + Workshop
                    # Override profile's max_workers so it can staff all three
                    # stages simultaneously.
                    # Grande Hacienda integrated casas get colonial-scale land too.
                    is_grande_int = (archetype == "Grande Hacienda")
                    if is_grande_int:
                        profile.max_workers = max(
                            config.VERTICAL_CASA_MAX_WORKERS,
                            config.GRANDE_HACIENDA_MAX_WORKERS,
                        )
                        land = self.rng.randint(
                            config.GRANDE_HACIENDA_LAND_MIN,
                            config.GRANDE_HACIENDA_LAND_MAX,
                        )
                    else:
                        profile.max_workers = config.VERTICAL_CASA_MAX_WORKERS
                        land = self.rng.randint(
                            config.FARMER_LAND_MIN,
                            config.FARMER_LAND_MAX,
                        )
                    _int_gold_min = (
                        config.GRANDE_HACIENDA_GOLD_MIN if is_grande_int
                        else config.VERTICAL_CASA_GOLD_MIN
                    )
                    _int_gold_max = (
                        config.GRANDE_HACIENDA_GOLD_MAX if is_grande_int
                        else config.VERTICAL_CASA_GOLD_MAX
                    )
                    casa = Casa(
                        profile       = profile,
                        starting_gold = self.rng.uniform(_int_gold_min, _int_gold_max),
                        licenses = {"farm", "industry"},
                    )
                    farm_b     = make_farm(chain, land, rng=self.rng)
                    mill_b     = Mill(chain=chain)
                    workshop_b = Workshop(chain=chain)
                    casa.add_building(farm_b,     pay_construction=False)
                    casa.add_building(mill_b,     pay_construction=False)
                    casa.add_building(workshop_b, pay_construction=False)
                    # Pre-load warm-start inventory so the Casa can sell
                    # finished goods from turn 1 while the farm ramps up.
                    inter_recipe  = RECIPES.get(chain.intermediate, {})
                    fin_recipe    = RECIPES.get(chain.finished, {})
                    inter_batches = max(1, config.VERTICAL_CASA_MAX_WORKERS //
                                        max(1, inter_recipe.get("workers", 2)))
                    fin_batches   = max(1, config.VERTICAL_CASA_MAX_WORKERS //
                                        max(1, fin_recipe.get("workers", 3)))
                    casa.inventory[chain.intermediate] = float(
                        inter_batches * inter_recipe.get("output_qty", 1)
                        * config.AGENT_STARTING_INTER_TURNS
                    )
                    casa.inventory[chain.finished] = float(
                        fin_batches * fin_recipe.get("output_qty", 1)
                        * config.AGENT_STARTING_FIN_TURNS
                    )
                    built.append(casa)

                else:
                    # Guard: unknown stage in roster definition — fail loudly
                    # Valid roster stages: "primary", "processor", "finisher", "integrated"
                    raise ValueError(
                        f"[Roster] Unknown stage '{stage}' for '{name}'. "
                        f"Valid values: primary, processor, finisher, integrated."
                    )

            # ── Phase 3A: optional Merchant agents (F1.3 — 5 entries) ──────
            # First two are well-capitalised casas with 2-ship starting fleets.
            # Tuples: (name, alpha, beta, gold_mult, starting_ships)
            merchant_names = [
                ("El Contrabandista",   0.90, 0.80, 1.4, config.MERCHANT_STARTING_SHIPS_1),
                ("La Casa Flamenca",    0.60, 0.55, 1.3, config.MERCHANT_STARTING_SHIPS_1),
                ("El Armador Criollo",  0.45, 0.40, 1.0, config.MERCHANT_STARTING_SHIPS_2),
                ("La Compañía Sevillana", 0.55, 0.50, 1.1, config.MERCHANT_STARTING_SHIPS_2),
                ("Casa de los Genoveses", 0.70, 0.35, 1.2, config.MERCHANT_STARTING_SHIPS_2),
            ]
            for i in range(min(n_merchants, len(merchant_names))):
                m_name, alpha, beta, gold_mult, n_ships = merchant_names[i]
                from c1600.houses.profile import from_params as _fp
                m_prof  = _fp(m_name, alpha, beta)
                m_gold  = self.rng.uniform(
                    config.STARTING_GOLD_MIN * 0.9 * gold_mult,
                    config.STARTING_GOLD_MAX * 1.1 * gold_mult,
                )
                merch = Merchant(
                    profile        = m_prof,
                    starting_gold  = m_gold,
                    home_city      = "cartagena",
                    world          = None,   # wired after World created below
                    rng            = random.Random((seed or 1700) + 100 + i),
                    starting_ships = n_ships,
                )
                built.append(merch)

            # The cisterns (agua.py): a house each, of size ALJIBE_ROSTER_SIZE, ALJIBE_START_FULL of it held.
            if config.WATER_ON and sc.get("roster") != "frontier":
                built.extend(_agua.found_cisterns(self.rng, _WATER_ROSTER))

            self.agents = built

        self.water_founded = bool(config.WATER_ON)   # the cisterns are founded (or none, frontier) once a world (agua.adopt)
        self.censos = _censos.found() if config.CENSOS_ON else None   # the convent's fund, founded with the world (E52; censos.book)
        # ── Era filter (scenario key "era"; None = blended, nothing dropped) ──
        from c1600.sim.resources import goods_in_era, house_era, import_only_goods
        self.era = sc.get("era")
        self.goods_allowed = None if self.era is None else set(goods_in_era(self.era))
        self.stock_goods = [g for g in config.BODEGA_STOCK_GOODS
                            if self.goods_allowed is None or g in self.goods_allowed]
        self.stock_goods += [g for g in import_only_goods(self.era)
                             if g in config.IMPORT_GOOD_PORTS and g not in self.stock_goods]
        if self.era is not None and agents is None:
            self.agents = [a for a in self.agents
                           if not isinstance(a, Casa) or house_era(a.name, a.buildings) <= self.era]
        self.town.allowed_goods = self.goods_allowed
        self.town.staples_absent = _encomienda.staples_absent(self)   # E80, S3: casabe where no one makes it
        if self.goods_allowed is not None:
            for _g in list(self.town.endowment):
                if _g not in self.goods_allowed:
                    self.town.endowment[_g] = 0.0

        # ── Bodega Casas (always spawned regardless of n_agents) ──────────
        # Two bodegas: one near the Puerto del Reloj (port-side), one in
        # the commercial barrio.  Each is owned by a Merchant-licensed Casa.
        # Always present so agents always have a viable deposit target from turn 1.
        _bodega_defs = [
            ("Bodega del Puerto",  "puerto", config.BODEGA_BASE_CAPACITY),
            ("Almacén del Barrio", "barrio", config.BODEGA_BASE_CAPACITY * 0.75),
        ]
        for _bname, _bloc, _bcap in _bodega_defs:
            _bprof = from_params(_bname, alpha=0.30, beta=0.30)
            _bgold = self.rng.uniform(
                config.BODEGA_STARTING_GOLD_MIN,
                config.BODEGA_STARTING_GOLD_MAX,
            )
            _bcasa = Casa(
                profile       = _bprof,
                starting_gold = _bgold,
                licenses      = {"trade"},
            )
            _bod_building = Bodega(
                capacity = _bcap,
                location = _bloc,
                rng      = random.Random((seed or 1800) + 200 + len(self.agents)),
            )
            _bcasa.add_building(_bod_building, pay_construction=False)
            self.agents.append(_bcasa)

        # Quick-access list of Bodega Building objects — used by turn loop
        self.bodegas: List[Bodega] = [
            b
            for a in self.agents
            if isinstance(a, Casa)
            for b in a.bodegas_owned
        ]

        # ── Pre-stock Bodega Casas with buffer inventory ────────────────
        # Gives consumers access to luxury/import goods from turn 1.
        # Bodega Casas sell from this stock via their normal sell-order
        # mechanism; the stock is replenished by _bodega_restock_step().
        _bod_casas = [
            a for a in self.agents
            if isinstance(a, Casa) and a.bodegas_owned
        ]
        for _bcasa in _bod_casas:
            for _good in self.stock_goods:
                _bcasa.inventory[_good] = (
                    _bcasa.inventory.get(_good, 0.0) + config.BODEGA_INITIAL_STOCK_QTY
                )
            # Deduct approximate FOB cost from starting gold
            _stock_cost = sum(
                config.FOB_PRICES.get(g, 0.0) * config.MERCHANT_IMPORT_COST_FACTOR
                * config.BODEGA_INITIAL_STOCK_QTY
                for g in self.stock_goods
                if config.FOB_PRICES.get(g)
            )
            _bcasa.gold = max(config.MERCHANT_IMPORT_MIN_GOLD * 2,
                               _bcasa.gold - _stock_cost)

        # Wire town → agents (needed by available_workers())
        self.town.agents = self.agents
        # Wire world + governor → merchant agents
        for a in self.agents:
            if isinstance(a, Merchant):
                if a.world is None:
                    a.world = self.world
                a.governor = self.governor   # enables patrol effectiveness in route evaluation

        # Active event list (events with duration > 0 remaining)
        self.active_events = []

        # F9: Merchant-driven import queue (abstract — demand-driven).
        # Each entry: {good, qty, sell_price, tariff_rate, arrive_turn, importer_id, upfront_cost}
        # Populated by _merchant_import_step(); delivered by _deliver_pending_imports().
        self._pending_imports: List[dict] = []

        # Phase 5: Bodega charter queue — bodegas commission merchant fleets.
        # Each entry: {good, qty, ports, sell_price, tariff_rate, upfront_paid,
        #              bodega_owner_id, bodega_owner_name, queued_turn,
        #              assigned, merchant_id, merchant_name}
        # Populated by _bodega_restock_step(); matched by _assign_charter_cargo();
        # fallback to _pending_imports after BODEGA_CHARTER_FALLBACK_TURNS.
        self.bodega_import_queue: List[dict] = []

        # Master log: one dict per turn
        self.log: List[dict] = []

        # ── Phase B.1 — Player entity ─────────────────────────────────────
        # Starts as None (simulation mode).  Set via engine.add_player() or
        # directly via engine.player = PlayerCasa(...) before run_turn().
        self.player: Optional[PlayerCasa] = None

        # ── The 1586 start (obras.py): a third razed, a third damaged, a third sound;
        # with START_1586_SAME_FOR_ALL, the same for every house and the ransom owed (rescate.py)
        self.rescate: Optional[_rescate.RansomBook] = None
        self.sevilla: Optional[_rescate.RansomBook] = None   # merchant houses' cargo on credit from Seville
        # ── The prologue of 1585 (prologo.py, sim/prologue.py): the city before the fire, so no
        # 1586 start; while it lasts the slow clock is held (ruling N12; see slow_clock_held).
        self.prologue: bool = bool(prologue)
        if config.START_1586_THIRDS and not self.prologue:
            _obras.start_1586(self)
            if config.START_1586_SAME_FOR_ALL:
                _rescate.start(self)
        if self.prologue:
            _prologo.start(self)          # the Cabildo's one election of the prologue (Q11)
        self._agent_id_high: int = Agent._id_counter      # this world's own house-ID counter (see _use_counters)

    def _next_turn(self) -> int:
        """The turn about to run; a prologue world refuses a turn past its eve (prologo.check_turn)."""
        _prologo.check_turn(self)
        self.turn += 1
        return self.turn

    @property
    def slow_clock_held(self) -> bool:
        """True while a prologue runs (ruling N12): ageing, deaths and births, the yearly marriages and
        proofs, interest, the city's growth and the yearly calendar (Holy Week, the fleet) wait for Act I.
        A world saved before the prologue existed has no flag: it is not a prologue."""
        return bool(getattr(self, "prologue", False))

    def _age_the_people(self, t: int) -> None:
        """The people module's yearly tick (people.People.tick), except while the slow clock is held."""
        if not self.slow_clock_held:
            self.people.tick(t, {a.name for a in self.agents if not a.bankrupt},
                             fever=any("Fever" in str(getattr(ev, "name", "")) for ev in self.active_events))

    def _use_counters(self) -> None:
        """Put this world's counters in use. Shipment IDs and house IDs are drawn from
        module- and class-level counters; another engine built, run or loaded in the
        same process moves them. Called at the start of every turn and before a house
        is made outside a turn, so no world ever draws from another's counter."""
        _merchant_mod.use_ids(self.shipment_ids)
        high = max([self._agent_id_high] + [a.id for a in self.agents if a.id < _PLAYER_ID_BASE])   # players count from the base up
        self._agent_id_high = high
        Agent._id_counter = high

    def add_player(
        self,
        name:      str = "El Jugador",
        archetype: str = "comerciante",
    ) -> PlayerCasa:
        """
        Create and register a PlayerCasa for this engine session.
        Must be called before run_turn() for the player to participate.

        Returns the PlayerCasa so the caller can post buy/sell orders.
        """
        self.player = PlayerCasa(name=name, archetype=archetype)
        return self.player

    def add_player_building(
        self,
        chain_name:     str,
        stage:          str,
        operating_budget: float = 0.0,
        custom_name:    Optional[str] = None,
        material:       Optional[str] = None,
        _granted:       bool = False,
    ) -> "PlayerBuilding":
        """
        Have the player acquire a production building.
        `_granted`: a model Governor granted its licence request (player_build_granted): no favour asked (E83).

        The building is a real Agent that joins engine.agents and runs the
        same production/hiring/market logic as every NPC.  Its gold revenue
        is collected each turn and routed to player.gold via building_income().

        Parameters
        ----------
        chain_name       : commodity chain key, e.g. "grain", "textiles", "fish"
        stage            : "primary" | "processor" | "finisher"
                           ("farm" is accepted as an alias for "primary")
        operating_budget : gold seeded into the building (deducted from player)
        custom_name      : override building label (optional)
        material         : thatch | timber | stone (default config.BUILD_NEW_MATERIAL).
                           The building is a work (obras.py): it comes into service
                           when its materials are bought and its turns are done.

        Raises
        ------
        ValueError  if player is None, chain_name/stage/material is unknown, or
                    the player can't pay the work's cost (materials at base
                    prices + labour) + operating_budget, which both go to the
                    building's house.
        """
        from c1600.houses.player import PlayerBuilding, BUILDING_CATALOGUE
        from c1600.houses.profile import make_preset
        from c1600.houses.casa import Casa
        from c1600.buildings.farm import Farm
        from c1600.buildings.mill import Mill
        from c1600.buildings.workshop import Workshop

        if self.player is None:
            raise ValueError("Call add_player() before add_player_building().")

        catalogue_key = f"{stage}:{chain_name}"
        spec = BUILDING_CATALOGUE.get(catalogue_key)
        if spec is None:
            raise ValueError(
                f"Unknown building type '{catalogue_key}'. "
                f"Valid keys: {list(BUILDING_CATALOGUE.keys())}"
            )

        # Look up the commodity chain object
        from c1600.sim.resources import COMMODITY_CHAINS
        chain = COMMODITY_CHAINS.get(chain_name)
        if chain is None:
            raise ValueError(f"Commodity chain '{chain_name}' not found.")

        from c1600.houses.player import STAGE_KIND, new_building_work_cost
        kind = STAGE_KIND.get(stage)
        if kind is None:
            raise ValueError(
                f"Unknown stage '{stage}'. "
                f"Valid player stages: primary (alias: farm), processor, finisher. "
                f"Note: 'integrated' is reserved for NPC-only roster entries."
            )
        material = _agua.material(chain_name, material)          # a cistern in stone (E50)
        if material not in _obras.MATERIALS:
            raise ValueError(f"Unknown material '{material}'. Valid: {list(_obras.MATERIALS)}.")

        # The building is a work (obras.py) that its house pays for: materials on
        # the market and labour each turn. The player pays the house the work's
        # cost (materials at base prices + labour) on top of the operating budget,
        # so the work can be done; both sums go player -> the building's house,
        # inside the city. The work's cost is what the building counts for in the
        # player's worth (PlayerBuilding.cost_paid); the page shows the same figure.
        deed_price = spec["deed_price"]
        work_cost  = new_building_work_cost(stage, material)
        total_cost = work_cost + operating_budget
        # The licence (E38; config.PLAYER_LICENCE_ON): the fee to the Real Caja and the Governor's favour, as a
        # house's FOUND, unless the good is on the archetype's list (player.licence_due).
        fee = self.player.licence_due(catalogue_key, material)
        if fee > 0 and not _granted and self.player_licence_asks(catalogue_key):
            raise ValueError("No licence yet: a model Governor decides it; ask him (player_request_licence).")
        if fee > 0 and not _granted:
            need_f = float(_politics._cfg("GOV_RULE_FAVOUR_LICENCE"))
            has_f = self.politics.favour(self.player.name, self.turn)
            if has_f < need_f:
                raise ValueError(f"No licence: the Governor's favour is {has_f:.0f}, he asks {need_f:.0f} (gifts).")
        if self.player.gold < total_cost + fee:
            raise ValueError(
                f"Insufficient gold. Need {total_cost + fee:.0f} PoE "
                f"(the work {work_cost:.0f}, {kind} in {material}, + licence {fee:.0f} + budget {operating_budget:.0f}), "
                f"have {self.player.gold:.0f}."
            )
        self.player.gold -= total_cost + fee
        self.governor.treasury += fee                 # to the Real Caja: inside the city, as a house's licence

        # Build the agent object (NPC-quality production logic)
        label    = custom_name or spec["label"]
        arch     = spec["archetype"]
        profile  = make_preset(arch, label)
        self._use_counters()

        if stage in ("farm", "primary"):
            land = self.rng.randint(
                config.FARMER_LAND_MIN,
                config.FARMER_LAND_MAX,
            )
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"farm"})
            _new = make_farm(chain, land, rng=self.rng)

        elif kind == "mill":
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"industry"})
            _new = Mill(chain=chain)

        else:
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"industry"})
            _new = Workshop(chain=chain)

        # Bootstrap worker capacity for player buildings.
        # NPC buildings grow _capacity_top slowly from 1; for a player building
        # we seed it immediately from the profile so the player can hire freely.
        # Also mark as player-owned so the productivity multiplier applies.
        _new._capacity_top = profile.max_workers
        _new.is_player_owned = True
        if fee > 0:                                   # the building's own licence (E38), as FOUND records it
            _new.licence = {"turn": int(self.turn), "fee": fee, "house": self.player.name}
            self.politics.grant(self.turn, self.player.name, "negocio: " + label,
                                why="licencia de {:.0f} pesos".format(fee))
        # Not in service until its work is done (obras.py)
        self.obras.open(agent, _new, "new", material, self.turn)

        # Register in engine.agents so it ticks normally every turn
        self.agents.append(agent)

        # Wrap in PlayerBuilding tracker
        pb = PlayerBuilding(
            agent      = agent,
            chain_key  = chain_name,
            stage      = stage,
            label      = label,
            deed_price = deed_price,
            cost_paid  = work_cost,
            working_balance = float(operating_budget),
        )
        self.player.acquire_building(pb)

        return pb

    def player_gift(self, amount: float) -> float:
        """The player gives the Governor a gift (the gates are player_gates.gift): the same move as a house's GIFT, its
        favour counted in the politics book; his purse is spent with the city's notables (the high households).
        Returns the player's favour after it."""
        p = self.player
        if p is None or amount <= 0 or amount > p.gold:
            raise ValueError("no such gift")
        p.gold -= amount
        # this world's ledger, not the process's current one (QA F1); named in the next turn's flows (F2)
        self.ledger.household_between("high", amount, "regalos al gobernador")
        self.politics.gift(self.turn, p.name, _politics.GOVERNOR, amount)
        return self.politics.favour(p.name, self.turn)

    def _model_licences(self) -> bool:
        from c1600.orders import agent_actions as _aa
        return _aa._model_licences(self)

    def player_licence_asks(self, catalogue_key: str) -> bool:
        """This building's licence waits for a model Governor's answer (E83: "Player too"): it is not the archetype's own
        trade and a model holds the office (agent_actions._model_licences)."""
        from c1600.orders import agent_actions as _aa
        from c1600.systems import agua as _agua
        if self.player is None or ":" not in str(catalogue_key) or not _aa._model_licences(self):
            return False
        return self.player.licence_due(catalogue_key, _agua.material(catalogue_key.split(":", 1)[1])) > 0

    def player_request_licence(self, catalogue_key: str, operating_budget: float = 0.0) -> dict:
        """File the player's licence request (E83): what the grant will build, and the fee it will charge then.
        The gates were passed (player_gates.building); nothing is paid now."""
        from c1600.houses.player import BUILDING_CATALOGUE
        from c1600.systems import agua as _agua
        stage, chain_name = catalogue_key.split(":", 1)
        spec = BUILDING_CATALOGUE[catalogue_key]
        material = _agua.material(chain_name)
        fee = self.player.licence_due(catalogue_key, material)
        if self.politics.open_request(self.player.name) is not None:
            raise ValueError("A licence request already waits for the Governor: one at a time.")
        return self.politics.request(self.turn, self.player.name,
                                     {"catalogue_key": catalogue_key, "chain": chain_name, "stage": stage,
                                      "budget": float(operating_budget), "material": material, "place": spec["label"]},
                                     fee, "fundar " + spec["label"])

    def player_build_granted(self, r: dict) -> "PlayerBuilding":
        """The Governor (or the rule) granted the player's request: build it now, the fee and the work paid now."""
        w = r["what"]
        return self.add_player_building(w["chain"], w["stage"], operating_budget=float(w.get("budget", 0.0)),
                                        material=w.get("material"), _granted=True)

    def player_licence(self) -> dict:
        """What the Construir page needs of the licence: the player's favour and what the Governor asks, the
        gifts' limits, and the goods the archetype holds licensed."""
        p, c = self.player, _politics._cfg
        return {"on": bool(config.PLAYER_LICENCE_ON and config.LICENCES_ON),
                "favour": round(self.politics.favour(p.name, self.turn), 1) if p is not None else 0.0,
                "need": float(c("GOV_RULE_FAVOUR_LICENCE")), "half_life": float(c("FAVOUR_HALF_LIFE")),
                "gift_max": round(max(0.0, float(p.gold)) * float(c("GIFT_MAX_SHARE")), 2) if p is not None else 0.0,
                "gifts_left": int(c("GIFTS_PER_TURN")) - (self.politics.gifts_this_turn(p.name, self.turn) if p is not None else 0),
                "licensed_goods": list(getattr(p, "licenses", []) or []),
                "by_request": bool(p is not None and config.PLAYER_LICENCE_ON and config.LICENCES_ON
                                   and self._model_licences()),                              # a model Governor decides (E83)
                "request": dict(self.politics.open_request(p.name) or {}) or None if p is not None else None,
                "answered": [dict(r) for r in self.politics._requests().values()
                             if p is not None and r["house"] == p.name and r["status"] != "open"][-int(config.PLAYER_ANSWERS_SHOWN):]}

    def player_work_abandoned(self, house, events: list) -> float:
        """A player's new building whose work was abandoned (obras.py) is wound up: the
        money and goods left in its house go back to the player (house -> player, both
        inside the city), the building leaves the player's list (and so the player's
        worth), and the empty house leaves the roster. Returns the money handed back."""
        p = self.player
        pb = next((b for b in getattr(p, "buildings", []) if b.agent is house), None) if p is not None else None
        if pb is None:
            return 0.0
        back = max(0.0, float(house.gold))
        house.gold -= back
        p.gold += back
        for g, q in list(house.inventory.items()):
            if q > 0:
                p.inventory[g] = p.inventory.get(g, 0.0) + q
                house.inventory[g] = 0.0
        p.buildings.remove(pb)
        if house in self.agents:
            self.agents.remove(house)
        events.append({"name": "PLAYER_WORK_WOUND_UP", "kind": "player_work_wound_up", "house": house.name,
                       "description": "{} recupera {:.0f} pesos de la obra abandonada de {}.".format(
                           p.name, back, pb.label)})
        return back

    def money_stock(self) -> float:
        """All PoE inside the city: houses, player, treasury, housing fund,
        household pools and pay not yet credited to households."""
        return (sum(a.gold for a in self.agents)
                + (self.player.gold if self.player is not None else 0.0)
                + self.governor.treasury + self.governor.housing_build_fund
                + sum(self.town.strata_gold.values())
                + sum(self.ledger.pending.values())
                + (self.censos.fund if getattr(self, "censos", None) is not None else 0.0))   # the convent's fund (censos.py)

    def get_log(self) -> List[dict]:
        """Return the current simulation log."""
        return self.log

    def set_directives(self, directives: PlayerDirectives) -> None:
        """
        Apply player policy directives that take effect from the next turn.
        Called by the server's POST /directives endpoint.
        Thread-safe enough for single-worker Flask (GIL-protected assignment).
        """
        self.directives = directives

    # ------------------------------------------------------------------
    # Governor-triggered import purchase
    # ------------------------------------------------------------------

    def governor_import(self, good: str, quantity: int) -> dict:
        """
        Governor spends treasury to buy `quantity` units of `good` from
        foreign markets at FOB × IMPORT_MARKUP × (1 + current tariff).
        Goods are immediately posted to the local market as sell orders.
        Returns a result dict suitable for JSON serialisation.
        """
        if good not in config.FOB_PRICES:
            return {"ok": False, "error": f"Producto desconocido: {good}"}
        quantity = max(1, int(quantity))
        fob           = config.FOB_PRICES[good]
        tariff        = self.directives.trade_policy.import_tariff(good)
        cost_per_unit = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)
        total_cost    = cost_per_unit * quantity
        if self.governor.treasury < total_cost:
            return {
                "ok":    False,
                "error": (
                    f"Tesoro insuficiente: se necesitan {total_cost:.1f} PoE, "
                    f"disponibles {self.governor.treasury:.1f} PoE."
                ),
            }
        self.governor.treasury -= total_cost
        ledger.outside(ledger.EXTERIOR, -total_cost, "governor import")
        self.market.post_import_sell_order(-1, good, quantity, cost_per_unit, tariff)
        return {
            "ok":                True,
            "good":              good,
            "quantity":          quantity,
            "cost":              round(total_cost, 2),
            "price_per_unit":    round(cost_per_unit, 2),
            "treasury_remaining": round(self.governor.treasury, 2),
        }

    # ------------------------------------------------------------------
    # F9: Merchant-driven import helpers
    # ------------------------------------------------------------------

    def _deliver_pending_imports(self, turn: int) -> List[str]:
        """
        Deliver matured pending imports to the local market.
        Called BEFORE market.clear() so goods are available in this turn's
        consumer-demand fill.

        Economics per delivery:
          - Sell order posted with agent_id=-1 (foreign source) at
            FOB × IMPORT_MARKUP_FACTOR × (1+tariff).  Market fills it,
            town pays, governor collects almojarifazgo tariff (as usual).
          - Importing Casa is credited FOB × IMPORT_MARKUP_FACTOR × qty
            (their gross revenue net of tariff — they already paid their
            upfront cost when the order was placed).
          - Net profit to Casa = FOB × (IMPORT_MARKUP_FACTOR − IMPORT_COST_FACTOR) × qty.
        """
        msgs: List[str] = []
        still_pending: List[dict] = []
        agent_by_id = {a.id: a for a in self.agents}

        for imp in self._pending_imports:
            if imp["arrive_turn"] > turn:
                still_pending.append(imp)
                continue

            good       = imp["good"]
            qty        = imp["qty"]
            sell_price = imp["sell_price"]   # FOB × MARKUP × (1+tariff)
            tariff     = imp["tariff_rate"]
            importer   = agent_by_id.get(imp["importer_id"])

            # Consigned to the importer: paid when households buy (market.py);
            # unsold units go to the importer's stockroom.
            if importer is not None and not getattr(importer, "bankrupt", False):
                self.market.post_import_sell_order(importer.id, good, qty, sell_price, tariff)
                importer_name = importer.name
            else:
                self.market.post_import_sell_order(-1, good, qty, sell_price, tariff)
                importer_name = "desconocido"

            msgs.append(
                f"Importación llegada: {qty:.0f}×{good} al mercado "
                f"(consignada a {importer_name})."
            )

        self._pending_imports = still_pending
        return msgs

    def _merchant_import_step(self, turn: int) -> List[str]:
        """
        F9: Merchant-driven import ordering.
        Mirrors the export spread logic but inverse — merchants order goods
        from foreign ports when the local price exceeds the import sell price
        by at least MERCHANT_IMPORT_MIN_SPREAD.

        Called AFTER market.clear() so unmet_demand reflects this turn's
        actual shortfalls.

        Spread signal (analogous to Merchant.desired_purchase export spread):
          import_sell_price = FOB × IMPORT_MARKUP_FACTOR × (1+tariff)
          spread = (local_price − import_sell_price) / import_sell_price
          Only order if spread > MERCHANT_IMPORT_MIN_SPREAD

        Self-regulating: goods with local producers have low/negative spread
        (their market price ≈ production cost) → no import triggered.
        Luxury goods with no local producer have high spread → always imports.
        """
        msgs: List[str] = []

        # Trade-licensed Casas (Bodegas/Almacenes) sorted by gold descending
        importers = sorted(
            [
                a for a in self.agents
                if isinstance(a, Casa)
                and "trade" in getattr(a, "licenses", set())
                and not getattr(a, "bankrupt", False)
                and a.gold >= config.MERCHANT_IMPORT_MIN_GOLD
            ],
            key=lambda a: -a.gold,
        )
        if not importers:
            return msgs

        for good, unmet in self.market.unmet_demand.items():
            if unmet < 1.0:
                continue

            # Partial-ordering: allow re-order when in-transit qty is less than
            # 50% of unmet demand (so supply can catch up without waiting full
            # travel time when demand is large relative to the shipment in flight).
            qty_in_transit = sum(
                imp["qty"] for imp in self._pending_imports if imp["good"] == good
            )
            if qty_in_transit >= unmet * 0.5:
                continue  # enough already ordered; wait for delivery
            fob = config.FOB_PRICES.get(good)
            if fob is None:
                continue

            tariff = self.directives.trade_policy.import_tariff(good)

            # Price the town would pay when import arrives at port
            import_sell_price = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)

            # Current local market price (last traded price this turn)
            local_price = self.market.last_price.get(good, import_sell_price)

            # Spread: how much above import_sell_price is the local price?
            spread = (local_price - import_sell_price) / import_sell_price \
                if import_sell_price > 0 else -1.0
            if spread < config.MERCHANT_IMPORT_MIN_SPREAD:
                continue  # not profitable to import

            # What the merchant pays to the foreign supplier
            cost_per_unit = fob * config.MERCHANT_IMPORT_COST_FACTOR

            # Pick wealthiest importer with enough gold for at least 2 units
            importer = next(
                (a for a in importers if a.gold >= cost_per_unit * 2.0),
                None,
            )
            if importer is None:
                continue

            # Quantity: cover unmet demand, capped by config and gold availability
            max_by_gold = int(importer.gold * 0.40 / cost_per_unit)
            qty = float(int(min(
                unmet,
                config.MERCHANT_IMPORT_MAX_QTY,
                float(max(1, max_by_gold)),
            )))
            if qty < 1.0:
                continue

            # Deduct upfront procurement cost from importer
            upfront = cost_per_unit * qty
            importer.gold -= upfront
            ledger.outside(ledger.EXTERIOR, -upfront, "imports")

            # Queue pending import
            self._pending_imports.append({
                "good":         good,
                "qty":          qty,
                "sell_price":   import_sell_price,
                "tariff_rate":  tariff,
                "arrive_turn":  turn + config.IMPORT_TRAVEL_TURNS,
                "importer_id":  importer.id,
                "upfront_cost": upfront,
            })

            msgs.append(
                f"Importación ordenada: {importer.name} encargó {qty:.0f}×{good} "
                f"(costo {upfront:.1f} PoE, llega vuelta "
                f"{turn + config.IMPORT_TRAVEL_TURNS}, spread {spread:.0%})."
            )

        return msgs

    def _bodega_restock_step(self, turn: int) -> List[str]:
        """
        Threshold-based Bodega restocking (Phase 5: charter queue).

        Instead of waiting for market unmet_demand, Bodega Casas proactively
        maintain buffer stock of imported/luxury goods.  When a good's Casa
        inventory falls below BODEGA_RESTOCK_THRESHOLD_QTY AND less than
        BODEGA_RESTOCK_ORDER_QTY is already in transit/queued, place a charter
        order.  The order waits in bodega_import_queue for an outbound merchant
        whose route passes through the source port; if no merchant picks it up
        within BODEGA_CHARTER_FALLBACK_TURNS, it falls back to _pending_imports.

        Charter price = FOB × IMPORT_COST_FACTOR × MERCHANT_CHARTER_FEE_MULT.
        The 20 % premium (CHARTER_FEE_MULT − 1.0) is paid to the merchant as
        commission when the cargo is assigned via _assign_charter_cargo().
        """
        msgs: List[str] = []

        bod_casas = [
            a for a in self.agents
            if isinstance(a, Casa)
            and a.bodegas_owned
            and not getattr(a, "bankrupt", False)
            and a.gold >= config.MERCHANT_IMPORT_MIN_GOLD
        ]
        if not bod_casas:
            return msgs

        for good in self.stock_goods:
            fob = config.FOB_PRICES.get(good)
            if fob is None:
                continue

            source_ports = config.IMPORT_GOOD_PORTS.get(good, ["portobelo"])

            for bcasa in bod_casas:
                on_hand = bcasa.inventory.get(good, 0.0)
                if on_hand >= config.BODEGA_RESTOCK_THRESHOLD_QTY:
                    continue  # stock healthy, no reorder needed

                # How much is already inbound? (abstract queue + charter queue)
                qty_abstract = sum(
                    imp["qty"] for imp in self._pending_imports
                    if imp["good"] == good and imp["importer_id"] == bcasa.id
                )
                qty_charter = sum(
                    e["qty"] for e in self.bodega_import_queue
                    if e["good"] == good and e["bodega_owner_id"] == bcasa.id
                )
                qty_in_transit = qty_abstract + qty_charter
                order_needed = max(0.0, config.BODEGA_RESTOCK_ORDER_QTY - qty_in_transit)
                if order_needed < 1.0:
                    continue  # enough incoming

                # Charter cost = base cost × CHARTER_FEE_MULT
                cost_per_unit  = fob * config.MERCHANT_IMPORT_COST_FACTOR
                charter_cost   = cost_per_unit * config.MERCHANT_CHARTER_FEE_MULT
                if bcasa.gold < charter_cost * 2.0:
                    continue  # can't afford even minimal charter

                qty = float(int(min(
                    order_needed,
                    bcasa.gold * 0.30 / charter_cost,  # use up to 30% of gold
                )))
                if qty < 1.0:
                    continue

                upfront   = charter_cost * qty
                tariff    = self.directives.trade_policy.import_tariff(good)
                sell_price = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)

                bcasa.gold -= upfront
                ledger.outside(ledger.EXTERIOR, -upfront, "imports")

                self.bodega_import_queue.append({
                    "good":             good,
                    "qty":              qty,
                    "ports":            list(source_ports),
                    "sell_price":       sell_price,
                    "tariff_rate":      tariff,
                    "upfront_paid":     upfront,
                    "bodega_owner_id":  bcasa.id,
                    "bodega_owner_name": bcasa.name,
                    "queued_turn":      turn,
                    "assigned":         False,
                    "merchant_id":      -1,
                    "merchant_name":    "",
                })

                msgs.append(
                    f"Reabastecimiento (flete): {bcasa.name} encargó {qty:.0f}×{good} "
                    f"de {'/'.join(source_ports)} "
                    f"(stock={on_hand:.1f}, costo {upfront:.1f} PoE)."
                )
                break  # one Bodega Casa handles each good per turn

        return msgs

    def _assign_charter_cargo(self, turn: int) -> List[str]:
        """
        Phase 5: match unassigned bodega_import_queue entries to outbound
        merchant routes.

        For each unassigned entry, scan every active Merchant's cargo for an
        outbound shipment (direction=="export") whose destination is one of the
        entry's acceptable source ports.  When a match is found:
          1. Create a return CargoShipment with direction="return_import".
             turns_left = outbound.turns_left  (remaining outbound leg)
                        + return_route.travel_turns  (inbound leg)
          2. Credit the merchant their commission (CHARTER_FEE_MULT − 1.0 of
             base cost) immediately — a signed advance note historically.
          3. Mark the queue entry as assigned.

        Return CargoShipment arrives at Cartagena.  Engine's Phase C processes
        agent.arrived_returns → posts sell order + credits bodega owner.
        """
        msgs: List[str] = []
        if not self.bodega_import_queue:
            return msgs

        merchants = [
            a for a in self.agents
            if isinstance(a, Merchant) and not getattr(a, "bankrupt", False)
            and getattr(a, "ships_owned", 1) > 0                     # no ship, no charter (E66)
        ]
        if not merchants:
            return msgs

        for entry in self.bodega_import_queue:
            if entry["assigned"]:
                continue

            good         = entry["good"]
            source_ports = entry["ports"]

            # Find first merchant with matching outbound cargo
            matched_merchant  = None
            matched_shipment  = None
            for m in merchants:
                for ship in m.cargo:
                    if ship.direction != "export":
                        continue
                    if ship.destination not in source_ports:
                        continue
                    matched_merchant = m
                    matched_shipment = ship
                    break
                if matched_merchant is not None:
                    break

            if matched_merchant is None:
                continue  # no suitable merchant this turn; will retry or fallback

            # Return route timing
            ret_key   = f"{matched_shipment.destination}→cartagena"
            ret_route = TRADE_ROUTES.get(ret_key)
            ret_turns = ret_route.travel_turns if ret_route else matched_shipment.turns_left
            total_turns = matched_shipment.turns_left + ret_turns

            # Commission = base_cost × (CHARTER_FEE_MULT − 1.0)
            fob        = config.FOB_PRICES.get(good, 1.0)
            base_cost  = fob * config.MERCHANT_IMPORT_COST_FACTOR
            commission = base_cost * (config.MERCHANT_CHARTER_FEE_MULT - 1.0) * entry["qty"]
            matched_merchant.gold              += commission
            ledger.outside(ledger.EXTERIOR, commission, "imports")   # the fee stays with the local carrier
            matched_merchant.revenue_this_turn += commission

            # Build return shipment
            return_ship = CargoShipment(
                resource       = good,
                quantity       = entry["qty"],
                origin         = matched_shipment.destination,
                destination    = "cartagena",
                turns_left     = total_turns,
                buy_price      = base_cost,
                route_key      = ret_key,
                direction      = "return_import",
                consignee_id   = entry["bodega_owner_id"],
                consignee_name = entry["bodega_owner_name"],
            )
            matched_merchant.cargo.append(return_ship)

            # Mark assigned
            entry["assigned"]     = True
            entry["merchant_id"]  = matched_merchant.id
            entry["merchant_name"] = matched_merchant.name

            msgs.append(
                f"Flete asignado: {matched_merchant.name} llevará "
                f"{entry['qty']:.0f}×{good} de {matched_shipment.destination} "
                f"para {entry['bodega_owner_name']} "
                f"(llega ~vuelta {turn + total_turns}, comisión {commission:.1f} PoE)"
            )

        return msgs

    def _gold_recirculation_step(self, turn: int) -> List[str]:
        """
        Prevent gold hoarding by Bodega Casas and Merchants.

        Each turn, any agent whose gold exceeds a threshold donates a small
        fraction of the surplus to the governor's housing build fund.  This
        models wealthy merchant families investing in civic real estate —
        historically common in colonial Cartagena.

        Additionally, Merchants may spend on crew expansion once gold crosses
        MERCHANT_INVEST_THRESHOLD, increasing their cargo capacity.
        """
        msgs: List[str] = []

        for agent in self.agents:
            if getattr(agent, "bankrupt", False):
                continue

            # ── Bodega Casa reinvestment ────────────────────────────────────
            # 60% → governor.treasury (operational: guards, health, services)
            # 40% → housing_build_fund (capacity expansion)
            if isinstance(agent, Casa) and agent.bodegas_owned:
                surplus = agent.gold - config.BODEGA_INVEST_THRESHOLD
                if surplus > 50.0:
                    donate = round(surplus * config.BODEGA_INVEST_RATE, 1)
                    agent.gold           -= donate
                    agent.cost_this_turn += donate
                    _hf_before  = self.governor.housing_build_fund
                    _hf_add     = round(donate * 0.40, 1)
                    _hf_after   = min(_hf_before + _hf_add, config.GOV_HOUSING_FUND_MAX)
                    _hf_overflow = (_hf_before + _hf_add) - _hf_after
                    self.governor.treasury           += donate - (_hf_after - _hf_before)   # the rest, to the cent: nothing is lost
                    self.governor.housing_build_fund  = _hf_after
                    msgs.append(
                        f"{agent.name} invirtió {donate:.1f} PoE "
                        f"(tesoro+{donate - (_hf_after - _hf_before):.0f}, vivienda+{_hf_after - _hf_before:.0f}) "
                        f"[excedente={surplus:.0f} PoE]."
                    )

            # ── Merchant reinvestment ───────────────────────────────────────
            elif isinstance(agent, Merchant):
                surplus = agent.gold - config.MERCHANT_INVEST_THRESHOLD
                if surplus > 100.0:
                    # Option 1: crew upgrade if under cap
                    crew = getattr(agent, "crew_size", 0)
                    if (crew < config.MERCHANT_MAX_CREW
                            and agent.gold >= config.MERCHANT_INVEST_THRESHOLD
                                              + config.MERCHANT_CREW_UPGRADE_COST):
                        agent.gold           -= config.MERCHANT_CREW_UPGRADE_COST
                        ledger.household(config.PAY_STRATUM["crew"], config.MERCHANT_CREW_UPGRADE_COST, "crew hire")
                        agent.cost_this_turn += config.MERCHANT_CREW_UPGRADE_COST
                        agent.crew_size       = crew + 1
                        msgs.append(
                            f"{agent.name} amplió tripulación a {agent.crew_size} "
                            f"(costo {config.MERCHANT_CREW_UPGRADE_COST:.0f} PoE)."
                        )
                    else:
                        # Option 2: split between treasury and housing
                        donate = round(surplus * config.MERCHANT_INVEST_RATE, 1)
                        agent.gold                       -= donate
                        agent.cost_this_turn             += donate
                        _hf_before   = self.governor.housing_build_fund
                        _hf_add      = round(donate * 0.30, 1)
                        _hf_after    = min(_hf_before + _hf_add, config.GOV_HOUSING_FUND_MAX)
                        _hf_overflow = (_hf_before + _hf_add) - _hf_after
                        self.governor.treasury           += donate - (_hf_after - _hf_before)   # the rest, to the cent: nothing is lost
                        self.governor.housing_build_fund  = _hf_after
                        msgs.append(
                            f"{agent.name} donó {donate:.1f} PoE "
                            f"(tesoro+{donate - (_hf_after - _hf_before):.0f}, vivienda+{_hf_after - _hf_before:.0f})."
                        )

        return msgs

    def _pirate_attacks(self, turn_log: dict) -> None:
        """This turn's pirate attacks on the merchants' fleets: an event each, the ships
        lost taken from the merchant (Merchant.lose_ships, E66), the ransom from the treasury."""
        _agents_by_name = {a.name: a for a in self.agents}
        for fleet in self.fleet_manager.fleets:
            for attack in fleet.attack_log:
                turn_log["events"].append({
                    "name":        f"PIRATA_{attack['severity'].upper()}",
                    "description": attack.get("msg", ""),
                })
                m_agent = _agents_by_name.get(attack["merchant"])
                if m_agent and not getattr(m_agent, "bankrupt", False) and attack.get("ships_lost", 0) > 0:
                    m_agent.lose_ships(attack["ships_lost"])
                t_cost = attack.get("treasury_cost", 0.0)
                if t_cost > 0.0:
                    t_cost = min(t_cost, self.governor.treasury)
                    self.governor.treasury -= t_cost
                    ledger.outside(ledger.EXTERIOR, -t_cost, "pirate ransom")

    def _owner_draws(self, solvent_agents: list, gold_at_start: dict) -> None:
        """Owner households draw their share of each profitable house's profit from that house (it used to be
        credited without being debited). Profit = gold actually gained this turn (input purchases are not in
        cost_this_turn, so revenue − cost would overstate it). With config.OWNER_DRAW_CARRIES_LOSSES a house's
        losing turns are carried forward: its owner draws only on gains past what it lost before (the study of why
        houses fail, 2026-12-18), so a house whose income comes in lumps is not drawn down on every good turn."""
        carry_on = bool(getattr(config, "OWNER_DRAW_CARRIES_LOSSES", False))
        for _a in solvent_agents:
            _profit = _a.gold - gold_at_start.get(_a.id, _a.gold)
            if carry_on:
                carry = float(getattr(_a, "draw_loss_carry", 0.0))
                if _profit <= 0:
                    _a.draw_loss_carry = carry - _profit
                    continue
                _a.draw_loss_carry = max(0.0, carry - _profit)
                _profit -= min(_profit, carry)
            if _profit > 0:
                _draw = min(_profit * _agua.profit_draw_frac(_a), max(0.0, _a.gold))
                _a.gold -= _draw
                ledger.household("high", _draw, "house profits")

    def _market_offices(self, trades: list, t: int, turn_log: dict) -> None:
        """The Cabildo's offices of the market, once it has cleared: the obligado's duty (abasto.py), then the Fiel
        Ejecutor's inspection and the fines due (fiel.py)."""
        _abasto.book(self).settle(self, trades, self.market.unmet_demand, t, turn_log)
        fb = _fiel.book(self) if _fiel.on(self) else None
        if fb is not None:
            from c1600.orders import agent_actions as _aa
            fb.settle(self, trades, t, turn_log, lambda name: _aa._rule_house(self, name))

    def _credit_step(self, turn: int, turn_log: Optional[dict] = None) -> List[str]:
        try:
            return self._credit_step_inner(turn)
        finally:
            for a in self.agents:
                a._active_loans = self.politics.view(a.name)
            if turn_log is not None and getattr(self, "censos", None) is not None and _censos.on(self):
                turn_log["events"].extend(dict(e, name="CENSO") for e in self.censos.take_events())
                turn_log["censos"] = self.censos.snapshot(turn)     # the convent's book into the log (censos.py)

    def _credit_step_inner(self, turn: int) -> List[str]:
        """
        Simple inter-agent credit system.

        Agents in financial distress (gold below CREDIT_GOLD_TRIGGER) may
        receive a loan from the wealthiest solvent Bodega Casa or Merchant.

        Loan repayment: each turn a solvent borrower repays
        CREDIT_REPAY_RATE × outstanding_balance, plus CREDIT_INTEREST_RATE
        interest (simple: charged on the principal still owed, E18).

        Loans are stored on the borrower as _active_loans (list of dicts).
        """
        from c1600.orders import agent_actions as _aa
        msgs: List[str] = _aa.censo_collect(self, turn)    # the convent first: remates, interest, seizures, rule orders (censos.py)
        _aa.fiel_turn(self, turn)                          # rule-driven houses before the Fiel Ejecutor: overcharge, bribe (fiel.py)
        if not config.CREDIT_ENABLED:
            return msgs

        # ── Repayment pass (on the debt book: politics.py) ──────────────────
        book = self.politics
        by_name = {a.name: a for a in self.agents}
        msgs += _aa.settle_bankrupt(self, turn)            # a broken house pays what it can; the rest is written off
        for loan in book.open_loans():
            agent = by_name.get(loan["borrower"])
            if agent is None or getattr(agent, "bankrupt", False):
                continue                                   # interest stops on a broken house
            interest = book.accrue(loan) if (loan["kind"] != "fine" and not self.slow_clock_held) else 0.0
            balance = loan["balance"]
            if loan["kind"] == "rule":
                due_now = agent.gold > 20.0
                share = round(balance * config.CREDIT_REPAY_RATE, 2)
            else:                                          # offered loans and fines: paid in full from the due turn
                due_now = (loan["due"] is None or turn >= loan["due"]) and agent.gold > _politics._cfg("LOAN_RESERVE")
                share = balance
            if not due_now:
                continue
            repay = min(share, max(0.0, agent.gold - (20.0 if loan["kind"] == "rule" else _politics._cfg("LOAN_RESERVE"))))
            if repay <= 0:
                continue
            agent.gold -= repay
            if loan["lender"] == _politics.CROWN:
                self.governor.treasury += repay
            else:
                lender = by_name.get(loan["lender"])
                if lender is not None:
                    lender.gold += repay
                else:
                    self.governor.treasury += repay        # a lender gone from the city: the Crown takes it
            book.pay(loan, repay, turn)
            if repay > 0.5:
                msgs.append(
                    f"{agent.name} pagó {repay:.1f} PoE de préstamo "
                    f"(saldo={loan['balance']:.1f} PoE, interés={interest:.1f})."
                )

        # ── New loan issuance ───────────────────────────────────────────────
        # Find the richest available lender
        lender = max(
            (
                a for a in self.agents
                if not getattr(a, "bankrupt", False)
                and a.gold >= config.CREDIT_MIN_LENDER_GOLD
                and (isinstance(a, Merchant) or
                     (isinstance(a, Casa) and a.bodegas_owned))
            ),
            key=lambda a: a.gold,
            default=None,
        )
        if lender is None:
            return msgs

        # ── Loan re-targeting (4.2 Item 4) ─────────────────────────────
        # Detect chains with zero surviving finishers and sort distressed
        # agents so those working dead-finisher chains get credit first.
        from c1600.buildings.workshop import Workshop as _WS
        dead_finisher_chains: set = set()
        chain_finisher_count: dict = {}
        for _a in self.agents:
            if not isinstance(_a, Casa):
                continue
            for _b in _a.buildings:
                if isinstance(_b, _WS) and _b.chain:
                    cname = _b.chain.name
                    if cname not in chain_finisher_count:
                        chain_finisher_count[cname] = 0
                    if not _a.bankrupt:
                        chain_finisher_count[cname] += 1
        for cname, count in chain_finisher_count.items():
            if count == 0:
                dead_finisher_chains.add(cname)

        def _agent_priority(ag: object) -> int:
            """Lower number = higher loan priority."""
            if not isinstance(ag, Casa):
                return 2
            for _b in ag.buildings:
                if isinstance(_b, _WS) and _b.chain and _b.chain.name in dead_finisher_chains:
                    return 0   # finisher in dead chain → top priority
            return 1           # everyone else

        candidates = sorted(
            (
                a for a in self.agents
                if a is not lender
                and not getattr(a, "bankrupt", False)
                and a.gold <= config.CREDIT_GOLD_TRIGGER
                and sum(ln["balance"] for ln in book.owed_by(a.name, None) if ln["kind"] == "rule")
                    <= config.CREDIT_LOAN_AMOUNT * config.CREDIT_MAX_TRANCHES
            ),
            key=_agent_priority,
        )

        for agent in candidates:
            if lender.gold < config.CREDIT_MIN_LENDER_GOLD + config.CREDIT_LOAN_AMOUNT:
                break   # lender runs low — stop issuing

            amount = config.CREDIT_LOAN_AMOUNT
            lender.gold -= amount
            agent.gold  += amount
            book.lend(turn, lender.name, agent.name, amount, config.CREDIT_INTEREST_RATE, None, "rule", lender.id)
            priority_tag = "[CADENA MUERTA] " if _agent_priority(agent) == 0 else ""
            msgs.append(
                f"CRÉDITO {priority_tag}{lender.name} prestó {amount:.0f} PoE a {agent.name} "
                f"(oro agente={agent.gold + amount:.0f}→{agent.gold:.0f} PoE, "
                f"tasa={config.CREDIT_INTEREST_RATE*100:.0f}%/t)."
            )

        return msgs

    # ------------------------------------------------------------------
    # Agent re-spawn  (4.2 Item 3)
    # ------------------------------------------------------------------

    def _respawn_dead_chains(self, turn: int, turn_log: dict) -> None:
        """
        When ALL finisher agents for a supply-chain are bankrupt, seed a new
        NPC finisher so the production chain can reconstitute.

        Respawn is rate-limited per chain by CHAIN_RESPAWN_COOLDOWN turns.
        The governor pays a CHAIN_RESPAWN_GOV_SUBSIDY from the treasury as a
        seed grant (on top of the agent's own starting capital).
        """
        from c1600.buildings.workshop import Workshop as _WS
        from c1600.buildings.mill import Mill as _ML
        from c1600.buildings.farm import Farm as _FM
        from c1600.houses.casa import Casa as _Casa
        from c1600.houses.profile import make_preset
        from c1600.houses.player import BUILDING_CATALOGUE
        from c1600.sim.resources import COMMODITY_CHAINS

        COOLDOWN = getattr(config, "CHAIN_RESPAWN_COOLDOWN", 8)
        CAPITAL  = getattr(config, "CHAIN_RESPAWN_CAPITAL",  250.0)
        SUBSIDY  = getattr(config, "CHAIN_RESPAWN_GOV_SUBSIDY", 150.0)

        if not hasattr(self, "_respawn_cooldowns"):
            self._respawn_cooldowns: dict = {}

        # Count solvent finishers per chain
        chain_solvent_finishers: dict = {}
        for agent in self.agents:
            if not isinstance(agent, _Casa):
                continue
            # a workshop still under works counts: it is on its way
            for bldg in list(agent.buildings) + [w["_building"] for w in self.obras.pending_new(agent, "workshop")]:
                if isinstance(bldg, _WS) and bldg.chain:
                    cname = bldg.chain.name
                    if cname not in chain_solvent_finishers:
                        chain_solvent_finishers[cname] = 0
                    if not agent.bankrupt:
                        chain_solvent_finishers[cname] += 1

        for chain_name, chain_obj in COMMODITY_CHAINS.items():
            # Only consider chains that originally had agents (ever seen in map)
            if chain_name not in chain_solvent_finishers:
                continue   # chain was never populated — skip
            if chain_solvent_finishers[chain_name] > 0:
                continue   # still alive

            # Cooldown check
            last_respawn = self._respawn_cooldowns.get(chain_name, -(COOLDOWN + 1))
            if turn - last_respawn < COOLDOWN:
                continue

            # Find spec in player catalogue
            catalogue_key = f"finisher:{chain_name}"
            spec = BUILDING_CATALOGUE.get(catalogue_key)
            if spec is None:
                continue

            # Governor treasury gate
            if self.governor.treasury < SUBSIDY:
                continue

            label   = f"Nueva {spec['label']}"
            profile = make_preset(spec["archetype"], label)
            agent   = _Casa(
                profile       = profile,
                starting_gold = CAPITAL,
                licenses      = {"industry"},
            )
            self.agents.append(agent)

            # Governor subsidy → agent's working capital
            subsidy_paid = min(SUBSIDY, self.governor.treasury)
            self.governor.treasury -= subsidy_paid
            agent.gold += subsidy_paid
            ledger.outside(ledger.EXTERIOR, CAPITAL, "new investor capital")
            # The workshop is a work (obras.py): built in what the house's cash allows.
            _ws = _WS(chain=chain_obj)
            self.obras.open(agent, _ws, "new",
                            _obras.rule_material(agent, "workshop", self.market.get_price), turn)

            self._respawn_cooldowns[chain_name] = turn
            turn_log["events"].append({
                "name": "RESPAWN",
                "description": (
                    f"CADENA ROTA [{chain_name.upper()}]: La Corona funda «{label}» "
                    f"con {CAPITAL + subsidy_paid:.0f} PoE para restaurar la producción "
                    f"(subsidio real: {subsidy_paid:.0f} PoE)."
                ),
            })

    # ------------------------------------------------------------------
    # Player ship ticks  (4.2 Item 5)
    # ------------------------------------------------------------------

    def _tick_player_ships(self, turn: int, turn_log: dict) -> None:
        """
        Advance at-sea player ships by one turn.  When a ship's return_turn
        is reached, sell the cargo at FOB × ship price_mult (port-specific),
        credit the player, and dock the ship.
        """
        if self.player is None:
            return
        from c1600.sim.config import FOB_PRICES as _FOB, EXPORT_PORTS as _PORTS
        default_markup = getattr(config, "SHIP_FOB_SELL_MARKUP", 1.30)

        for ship in getattr(self.player, "ships", []):
            if ship.get("status") != "at_sea":
                continue
            if turn < ship.get("return_turn", turn + 1):
                continue

            # Return resolution — use per-ship price_mult (set at dispatch time)
            good       = ship.get("cargo_good")
            qty        = ship.get("cargo_qty", 0.0)
            dest_key   = ship.get("destination", "portobelo")
            markup     = ship.get("price_mult", default_markup)
            port_label = _PORTS.get(dest_key, {}).get("label", dest_key.capitalize())

            if good and qty > 0:
                fob      = _FOB.get(good, self.market.last_price.get(good, 1.0))
                proceeds = round(qty * fob * markup, 2)
                self.player.gold += proceeds
                ship["last_proceeds"] = proceeds
                turn_log["events"].append({
                    "name": "SHIP_RETURN",
                    "description": (
                        f"Barco «{ship['name']}» regresó de {port_label} "
                        f"con {qty:.1f} u. de {good} "
                        f"vendidas @ {fob*markup:.2f} PoE/u. → +{proceeds:.1f} PoE para el jugador."
                    ),
                })
            else:
                turn_log["events"].append({
                    "name": "SHIP_RETURN",
                    "description": f"Barco «{ship['name']}» regresó de {port_label} vacío.",
                })

            # Dock ship
            ship["status"]      = "docked"
            ship["cargo_good"]  = None
            ship["cargo_qty"]   = 0.0
            ship["destination"] = None

    # ------------------------------------------------------------------
    # Supply contracts
    # ------------------------------------------------------------------

    def _execute_contracts(self, turn: int) -> None:
        """
        Execute player supply contracts before market clears.

        For each active contract the target NPC agent reserves the agreed
        qty from their inventory.  The player pays at most max_price per
        unit; the actual price is the agent's current ask_price (capped at
        max_price).  If the agent holds less than the agreed qty, the
        partial amount is transferred.

        Gold moves immediately; goods move into player.inventory.
        Both sides record the transaction in their turn accounting.
        """
        if self.player is None:
            return
        agents_by_id = {a.id: a for a in self.agents}

        for contract in self.player.contracts:
            if not contract.get("active", True):
                contract["fulfilled_last_turn"] = 0.0
                continue

            agent = agents_by_id.get(contract["agent_id"])
            if agent is None or getattr(agent, "bankrupt", False):
                contract["fulfilled_last_turn"] = 0.0
                continue

            good      = contract["good"]
            wanted    = contract["qty_per_turn"]
            max_price = contract["max_price"]

            # Agent's current ask for this good (fallback to market last price)
            from c1600.sim.resources import BASE_PRICES
            ask = agent.ask_prices.get(good, self.market.last_price.get(good,
                                       BASE_PRICES.get(good, 1.0)))
            price = min(ask, max_price)

            # How much can the agent actually supply?
            available = agent.inventory.get(good, 0.0)
            fulfilled = min(wanted, available)
            if fulfilled < 0.01:
                contract["fulfilled_last_turn"] = 0.0
                continue

            total_cost = fulfilled * price

            # Player must be able to afford it
            if self.player.gold < total_cost:
                # Partial if player has some gold
                affordable = self.player.gold / max(price, 0.001)
                fulfilled  = min(fulfilled, affordable)
                total_cost = fulfilled * price
            if fulfilled < 0.01:
                contract["fulfilled_last_turn"] = 0.0
                continue

            # Execute the transfer
            agent.inventory[good]            = agent.inventory.get(good, 0.0) - fulfilled
            _note_out(agent, good, fulfilled)                     # left its store, not by a sale (sell_cap)
            self.player.inventory[good]      = self.player.inventory.get(good, 0.0) + fulfilled
            self.player.gold                -= total_cost
            agent.gold                      += total_cost
            agent.revenue_this_turn         += total_cost

            # Track alcabala on the agent side (simplified — no extra tax here,
            # the transaction is a direct private contract, not a market trade)
            contract["fulfilled_last_turn"]  = round(fulfilled, 2)
            contract["last_price"]           = round(price, 2)

    # ------------------------------------------------------------------
    # Logistics routes
    # ------------------------------------------------------------------

    def _execute_routes(self, turn: int) -> None:
        """
        Execute player logistics routes before market clears.

        Transfers qty_per_turn units of `good` from source to dest.
        Source/dest: "almacen" (player.inventory) or a building label
        that matches one of player.buildings[i].label.

        If less than qty_per_turn is available, transfers what is there.
        """
        if self.player is None:
            return

        # Build label → building-agent inventory lookup
        label_to_agent = {}
        for pb in self.player.buildings:
            label_to_agent[pb.label] = pb.agent

        def _get_inventory(loc: str):
            """Return inventory dict for 'almacen' or a building label."""
            if loc == "almacen":
                return self.player.inventory
            ag = label_to_agent.get(loc)
            return getattr(ag, "inventory", None) if ag else None

        for route in self.player.routes:
            if not route.get("active", True):
                route["moved_last_turn"] = 0.0
                continue

            good      = route["good"]
            qty       = route["qty_per_turn"]
            src_inv   = _get_inventory(route["source"])
            dst_inv   = _get_inventory(route["dest"])

            if src_inv is None or dst_inv is None:
                route["moved_last_turn"] = 0.0
                continue

            available = src_inv.get(good, 0.0)
            move      = min(qty, available)
            if move < 0.01:
                route["moved_last_turn"] = 0.0
                continue

            src_inv[good]              = src_inv.get(good, 0.0) - move
            dst_inv[good]              = dst_inv.get(good, 0.0) + move
            route["moved_last_turn"]   = round(move, 2)

    # ------------------------------------------------------------------
    # Single turn
    # ------------------------------------------------------------------

    def _draw_characters(self, t: int) -> None:
        from c1600.orders import agent_actions as _aa      # the rivals a want may name are read in the orders layer
        _aa.characters_step(self, t)

    def _count_laurels(self, turn_log: dict, t: int) -> dict:
        """The deeds a house is remembered by, counted from this turn's log: Mando, Honra, Sombra (laurels.py)."""
        if not hasattr(self, "laurels"):          # a world saved before 2026-12-08
            self.laurels = _laurels.Ledgers()
        self.laurels.absorb(turn_log)
        live = [a.name for a in self.agents if not a.bankrupt]
        return self.laurels.points(live, {n: self.politics.favour(n, t) for n in live})

    def _fleet_people(self, t: int, turn_log: dict) -> None:
        """While the fleet's event is active its people are ashore (town.fleet_land); the turn it is
        gone they sail with what they did not spend (town.fleet_sail). Their money comes from abroad
        and goes back there, through the ledger. A landing may bring yellow fever (events.fleet_fever)."""
        from c1600.sim import events as _events
        for ev in self.active_events:                            # a world saved before E42 holds the fleet at 1.8
            if getattr(ev, "name", None) == _events.TREASURE_FLEET.name:
                ev.demand_mult = _events.TREASURE_FLEET.demand_mult
        if _events.fleet_in_port(self.active_events):
            brought = self.town.fleet_land(_events.TREASURE_FLEET.duration)
            if brought > 0:
                ledger.outside(ledger.EXTERIOR, brought, "fleet people land")
                fever = _events.fleet_fever(self.rng, self.town.slum_index, self.active_events)
                if fever:
                    self.active_events.append(fever)
                    turn_log["events"].append({"name": fever.name,
                                               "description": fever.description + " It came with the fleet."})
        else:
            taken = self.town.fleet_sail()
            if taken > 0:
                ledger.outside(ledger.EXTERIOR, -taken, "fleet people sail")

    def run_turn(self) -> dict:
        """
        Execute one complete simulation turn.
        Returns the turn log dict (also appended to self.log).
        """
        t = self._next_turn()
        ledger.use(self.ledger)
        self._use_counters()
        self.ledger.begin_turn()
        _money_before = self.money_stock()
        _gold_at_start = {a.id: a.gold for a in self.agents}
        self._open_the_turn(t)                    # the people's year, the sweeps, the rule houses, the Cabildo
        turn_log: dict = {
            "turn":           t,
            "events":         [],
            "agent_actions":  {},
            "trades":         [],
            "market":         {},
            "town":           {},
            "governor":       {},
            "agents":         [],
        }
        from c1600.orders import agent_actions                # bound in run_turn before the move; the same module
        agent_actions.abasto_turn(self, t, turn_log)   # the abasto's auctions close and are cried; rule makers bid (abasto.py)

        self._royal_depot_buys(t, turn_log)       # 0b

        self._governor_acts(t, turn_log)          # 1

        self._world_events(t, turn_log)           # 2: the turn's event, the calendar, the fleet's people, the prologue, imports

        # ── 3. Aggregate active-event modifiers ────────────────────────
        mods = aggregate_mods(self.active_events)

        self._town_regenerates(t, mods)           # 4, 5, 5b, 5c

        # ── 6-9. Agent decisions ───────────────────────────────────────
        solvent_agents = [a for a in self.agents if not a.bankrupt]

        self._houses_decide(t, turn_log, solvent_agents)   # 6-9c: the world's prices, the houses' decisions, the bodegas, imports delivered

        self._bodega_paper_needed()               # 9d

        trades = self._market_clears(t, turn_log, mods)    # 10, with the player's tick, contracts and routes

        self._after_the_market(t, turn_log, trades)        # the fleet's stake, the market's offices, water, return cargo, guilds, the Crown's gold

        self._merchants_sail(turn_log, solvent_agents)     # C, C3: cargo embarked, returns delivered, pirates

        self._import_orders(t, turn_log)                  # D1-D4

        # ── 10. Works (obras.step): materials into the works, a turn of work
        # where they keep pace, wear by material, then the wall (muralla.py).
        _obras.step(self, t, turn_log)

        # ── 10a. Update town happiness from demand fulfillment ─────────
        # Uses market.unmet_demand (set during _fill_consumer_demand above)
        # and town._last_demand (set during consumer_demand() this turn).
        self.town.update_happiness(self.market.unmet_demand)

        self._slums_and_sickness(turn_log)       # 10a-bis

        self._fund_the_treasury(turn_log)        # 10b

        self._pay_workers(turn_log, solvent_agents)       # 11

        self._strata_income(t, turn_log, solvent_agents, _gold_at_start)   # 11a

        _tiendas.step(self, t, turn_log)      # with the season's income in hand, the well-off build and mend shops (E73)

        self._storage_and_bodega_fees(turn_log, solvent_agents)   # 11b, 11c

        self._reinvest_and_lend(t, turn_log)     # 11d, 11e

        self._recoveries_and_failures(t, turn_log)   # 11f, 12, 12a

        self._end_of_turn(t, turn_log)           # 13-13c

        # ── 14. Tick event durations ───────────────────────────────────
        self.active_events = tick_durations(self.active_events)

        self._player_settles(t, turn_log)        # B.2: the player's ships and buildings

        self._snapshots(t, turn_log, _money_before)   # 15

        self.log.append(turn_log)

        if self.verbose:
            self._print_turn(turn_log)

        return turn_log



    # ── The turn's steps, in the order run_turn calls them (docs/project/PARTITION_PLAN.md, phase 5) ──

    @staticmethod
    def _bodega_headcounts(used: float):
        """A bodega's dockworkers and clerks for the stock it holds (steps 9d and 11a)."""
        n_d = int(min(config.BODEGA_DOCK_WORKERS_MAX,
                      max(config.BODEGA_DOCK_WORKERS_BASE,
                          config.BODEGA_DOCK_WORKERS_BASE
                          + used * config.BODEGA_DOCK_WORKERS_PER_UNIT)))
        n_c = int(min(config.BODEGA_CLERK_MAX,
                      max(config.BODEGA_CLERK_BASE,
                          config.BODEGA_CLERK_BASE
                          + n_d * config.BODEGA_CLERK_PER_DOCK_RATIO)))
        return n_d, n_c


    def _open_the_turn(self, t: int) -> None:
        """Before the turn log: the people's year, the sweeps (guilds, petitions, letters, news), the rule-driven houses' answers, the Cabildo's sitting, debts and the Governor's docket, the rule builders."""
        self.people.ensure(self.agents, t)
        self._age_the_people(t)                   # once a year: ageing, deaths, births; held in a prologue (N12)
        self.people.resolve_probanzas(t)          # proofs of limpieza that are due are read (S1)
        self._draw_characters(t)                  # each head's traits and want, drawn once per person (character.py)
        self.gremios.sweep(self.agents, t)
        self.petitions.sweep({a.name for a in self.agents if not a.bankrupt} | {"El Cabildo"}, t)
        self.messages.sweep({a.name for a in self.agents if not a.bankrupt} | {"El Gobernador"}, t)
        self.intel.reveal(t)                          # news of what the books held arrives, as it did by ship
        if t % max(1, config.TURNS_PER_YEAR) == 0 and not self.slow_clock_held:
            from c1600.orders import agent_actions            # once a year rule-driven houses may seek a match for a son
            agent_actions.rule_house_probanzas(self, t)     # a doubted house of clean blood has it proved
            agent_actions.rule_house_marriages(self, t)
        if self.messages.open:
            from c1600.orders import agent_actions            # rule-driven houses answer what was offered to them, through the same gates
            agent_actions.rule_house_answers(self, t)
        if self.gremios.proposals or any(g.motion for g in self.gremios.gremios.values()):
            from c1600.orders import agent_actions            # rule-driven houses answer through the same gates
            agent_actions.rule_house_orders(self, t)
        from c1600.orders import agent_actions                # the Cabildo sits: elections, motions, the Governor's veto
        agent_actions.cabildo_step(self, t)
        self.market.tasas = self.cabildo.tasas
        if self.politics.loans or self.politics.gifts or self.petitions.open:
            from c1600.orders import agent_actions            # rule creditors demand what is overdue; a rule Governor hears his docket
            agent_actions.rule_house_debts(self, t)
            agent_actions.rule_governor(self, t)
        from c1600.orders import agent_actions as _aa_req
        _aa_req.licence_requests_step(self, t)  # licence requests a model Governor left unanswered: the rule decides (E83)
        _obras.rule_turn(self, t)             # rule-driven houses repair and rebuild, through the same gates
        _muralla.rule_turn(self, t)           # rule-driven builders bid for a cried stretch, through the same gates

    def _royal_depot_buys(self, t: int, turn_log: dict) -> None:
        """Step 0b: the royal depot buys construction materials for the Crown's reserve, from the treasury."""
        # ── 0b. The royal depot buys construction materials for the Crown's
        # reserve from the treasury: one budget a turn, never a house's own
        # inputs or what its works need (what and why: depot_call_order).
        depot_budget = max(0.0, self.governor.treasury * config.TOWN_DEPOT_TREASURY_SHARE)
        depot_spent  = 0.0
        for agent in depot_call_order(self.agents, t):
            own_inputs = {g for b in (getattr(agent, "buildings", None) or [])
                          for g in building_inputs(b)}
            own_inputs |= {g for w in (getattr(agent, "open_works", None) or [])
                           for g, q in w["needs"].items() if q > 0}
            for good, regen in config.TOWN_DEPOT_GOODS.items():
                if good in own_inputs:
                    continue
                qty = agent.inventory.get(good, 0.0)
                if qty < 1.0:
                    continue
                # The depot's cap is the reserve's cap for this good (Town.depot_cap):
                # Town.regenerate keeps what the depot bought, so nothing paid for is thrown away.
                depot_cap = self.town.depot_cap(good)
                space   = max(0.0, depot_cap - self.town.endowment.get(good, 0.0))
                if space < 1.0:
                    continue
                buy_qty  = min(qty, space)
                price    = self.market.get_price(good)
                cost     = buy_qty * price
                budget   = depot_budget - depot_spent
                if cost > budget:
                    buy_qty = max(0.0, budget / max(price, 0.01))
                    cost    = buy_qty * price
                if buy_qty < 0.5:
                    continue
                agent.inventory[good]           = qty - buy_qty
                _note_out(agent, good, buy_qty)                   # left its store, not by a sale (sell_cap)
                agent.gold                      += cost
                agent.revenue_this_turn         = getattr(agent, "revenue_this_turn", 0) + cost
                self.governor.treasury          -= cost
                depot_spent                     += cost
                self.town.depot_receive(good, buy_qty)          # into the reserve, the Crown's: never sold to houses
                turn_log["events"].append({
                    "name": "DEPOT",
                    "description": (
                        f"Depósito real: compró {buy_qty:.1f} {good} "
                        f"de {agent.name} @ {price:.2f} PoE "
                        f"(total {cost:.1f} PoE). Reserva: "
                        f"{self.town.endowment[good]:.1f} unidades."
                    ),
                })
        turn_log["depot"] = {"budget": round(depot_budget, 2), "spent": round(depot_spent, 2)}

    def _governor_acts(self, t: int, turn_log: dict) -> None:
        """Step 1: the Governor's health check (of the economy), the situado, and what he does."""
        # ── 1. Governor: observe + act ─────────────────────────────────
        report = self.governor.health_check(
            turn   = t,
            agents = self.agents,
            market = self.market,
            town   = self.town,
        )
        if config.SITUADO_VIA_TREASURY:
            self.governor.receive_situado(self.town.crown_pay())
        gov_actions = self.governor.act(
            report, self.town, directives=self.directives, market=self.market
        )
        if gov_actions:
            for ga in gov_actions:
                turn_log["events"].append({"name": "CROWN", "description": ga})

    def _world_events(self, t: int, turn_log: dict) -> None:
        """Step 2: a world event is drawn, the calendar's events, the fleet's people land or sail, the prologue's news, an import arrives."""
        # ── 2. Draw world event ────────────────────────────────────────
        new_event = draw_event(self.rng)
        if new_event:
            self.active_events.append(new_event)
            turn_log["events"].append({
                "name":        new_event.name,
                "description": new_event.description,
            })
            # Apply one-time penalties (price shocks, gold fines)
            # Governor guards spending moderates crime-related penalties.
            _gold_pre = sum(a.gold for a in self.agents)
            penalty_log = apply_penalties(
                new_event, self.market, self.agents, self.rng,
                governor=self.governor,
            )
            ledger.outside(ledger.EXTERIOR, sum(a.gold for a in self.agents) - _gold_pre, "event losses")
            for pl in penalty_log:
                turn_log["events"].append({"name": "PENALTY", "description": pl})
        for cal_event in ([] if self.slow_clock_held else calendar_events(t, self.rng)):   # Holy Week, the fleet: by the year
            self.active_events.append(cal_event)
            turn_log["events"].append({"name": cal_event.name, "description": cal_event.description})
        self._fleet_people(t, turn_log)                          # the fleet's people land or sail (E42)
        if self.prologue: _prologo.step(self, t, turn_log)      # the prologue's news on its date, and the stores it moves

        import_event = handle_import_arrival(
            self.market,
            t,
            self.rng,
            trade_policy=self.directives.trade_policy,
            allowed_goods=self.goods_allowed,
        )
        if import_event:
            self.active_events.append(import_event)
            turn_log["events"].append({
                "name":        import_event.name,
                "description": import_event.description,
            })

    def _town_regenerates(self, t: int, mods: dict) -> None:
        """Steps 4 to 5c: the town's reserve regenerates, the labour pool, storage decay, the season's rain reaches the cisterns."""
        # ── 4. Town regenerates ────────────────────────────────────────
        # cotton_mult comes from world events only.
        # Housing is managed by the Governor's build fund (governor.act()).
        self.town.regenerate(
            cotton_mult              = mods["cotton_regen_mult"],
            sanitation_effectiveness = self.governor.sanitation_effectiveness,
        )
        if self.goods_allowed is not None:   # era scenario: no reserve of later goods
            for _g in self.town.endowment:
                if _g not in self.goods_allowed:
                    self.town.endowment[_g] = 0.0
        # ── 4b. The encomiendas' tribute in maize and casabe (E80; encomienda.py): founded on the first turn ──
        if not hasattr(self, "encomiendas"):
            self.encomiendas = _encomienda.found(self)
        self.encomienda_paid = _encomienda.tribute(self, t)
        self.town.staples_absent = _encomienda.staples_absent(self)

        # ── 5. Labour pool ─────────────────────────────────────────────
        # Governor sanitation spending boosts base labour pool before events.
        self.town.apply_labour_modifier(
            labour_mult              = mods["labour_mult"],
            sanitation_effectiveness = self.governor.sanitation_effectiveness,
        )

        # ── 5b. Storage decay ──────────────────────────────────────────
        # Applied BEFORE agents plan so they observe already-decayed stock
        # when evaluating planting, hiring, and purchase decisions.
        # Open-air inventories decay at full RESOURCE_DECAY_RATES.
        # Bodega-stored goods decay at BODEGA_DECAY_DISCOUNT × rate.
        if config.STORAGE_DECAY_ENABLED:
            # All agents (Casa or Merchant) decay their own open-air inventory.
            for _agent in self.agents:
                _agent.apply_storage_decay()
            # Bodega Buildings decay tenant goods separately (discounted rate).
            for _bodega in self.bodegas:
                _bodega.apply_decay()
        _agua.turn(self, t)                                      # 5c. the season and the year's rain reach the cisterns (agua.py)


    def _houses_decide(self, t: int, turn_log: dict, solvent_agents: list) -> None:
        """Steps 6 to 9c: the other cities' prices drift, each house decides (Casas whole, merchants before the market), bodega houses sell from stock and take deposits, merchants see the prices, matured imports are delivered."""
        # ── World: external city price drift ──────────────────────────────
        # Reset last-turn delivery ledger first so saturation pressure is
        # computed from THIS turn's shipments arriving (not accumulated).
        self.world.reset_deliveries()
        self.world.nudge_external_prices()
        turn_log["world"] = self.world.snapshot()
        # F1.2 — reset per-turn export counters on all Merchants.
        for _m in self.agents:
            if isinstance(_m, Merchant):
                _m.exports_this_turn = {}

        # ── Phase A+B: Casa turn dispatch ──────────────────────────────
        # Build peer lists (all buildings by type across solvent Casas).
        # Each building's decide_pricing skips itself via "p is not self".
        # Integrated Casas run all stages internally within decide_turn();
        # their farm output flows into their own shared inventory before
        # the mill consumes it — no open-market step needed internally.
        solvent_casas = [a for a in solvent_agents if isinstance(a, Casa)]
        all_farms     = [f  for a in solvent_casas for f  in a.farms]
        all_mills     = [m  for a in solvent_casas for m  in a.mills]
        all_workshops = [ws for a in solvent_casas for ws in a.workshops]
        peers_by_type = {
            "farm":     all_farms,
            "mill":     all_mills,
            "workshop": all_workshops,
        }

        _bodega_mod.note_stored(self.bodegas, solvent_agents)        # what each house holds in the bodegas (E68)
        for agent in solvent_agents:
            if isinstance(agent, Casa):
                actions = agent.decide_turn(self.market, self.town, peers_by_type)
                turn_log["agent_actions"][agent.name] = actions
            elif isinstance(agent, Merchant):
                # Merchant pre-trade decisions (buying + pricing before market clear)
                actions: List[str] = []
                if hasattr(agent, "decide_hiring"):
                    actions.append(agent.decide_hiring(self.town))
                if hasattr(agent, "produce"):
                    actions.append(agent.produce())
                if hasattr(agent, "decide_pricing"):
                    actions.append(agent.decide_pricing(self.market, solvent_agents))
                if hasattr(agent, "post_sell_orders"):
                    actions.append(agent.post_sell_orders(self.market))
                turn_log["agent_actions"][agent.name] = [a for a in actions if a]

        # ── 9a. Bodega Casa sell-from-stock ───────────────────────────
        # Bodega Casas hold pre-stocked (and import-received) goods in their
        # own inventory.  They have no production buildings, so decide_turn()
        # doesn't call post_sell_orders for them.  Post sell orders here at
        # import_sell_price so their stock flows to consumers each turn.
        for agent in solvent_casas:                                  # an encomendero's towns' maize (E80)
            if getattr(agent, "tribute_stock", None):
                _encomienda.sell_tribute(agent, self.market)
        for agent in solvent_casas:
            if not agent.bodegas_owned:
                continue
            _bodega_mod.sell_seized(agent, self.market)              # a defaulting tenant's goods (E69)
            tariff_none = 0.0
            seized = getattr(agent, "seized_stock", None) or {}
            tribute = getattr(agent, "tribute_stock", None) or {}
            for good, qty in list(agent.inventory.items()):
                qty -= seized.get(good, 0.0)          # the seized goods are offered by sell_seized (E69); its own stock here
                qty -= tribute.get(good, 0.0)         # and its towns' tribute by sell_tribute (E80)
                if qty < 0.1:
                    continue
                fob = config.FOB_PRICES.get(good)
                if fob is None:
                    continue  # only sell import goods from stock
                ask = fob * config.IMPORT_MARKUP_FACTOR  # no tariff on re-sell from stock
                self.market.post_sell_order(agent.id, good, qty, ask)

        # ── 9b. Bodega excess deposits ────────────────────────────────
        # After production agents have harvested / processed this turn,
        # push surplus perishable inventory into bodegas.
        # Deposit threshold: BODEGA_DEPOSIT_EXCESS_TURNS × weekly yield.
        # This reduces open-air decay pressure and defers storage overhead.
        if self.bodegas:
            self._process_bodega_deposits(solvent_agents)

        # ── Sync market prices to Merchants before clearing ───────────
        # Merchants need current prices to evaluate arbitrage spreads in
        # desired_purchase(). Sync once here so all merchants see live prices.
        for agent in solvent_agents:
            if isinstance(agent, Merchant) and hasattr(agent, "sync_prices"):
                agent.sync_prices(self.market)

        # ── 9c. Deliver matured merchant imports ───────────────────────
        # Post any pending import sell orders whose arrive_turn ≤ t so they
        # are available during this turn's consumer-demand fill inside
        # market.clear().  Credit importing Casas their net revenue.
        import_delivery_msgs = self._deliver_pending_imports(t)
        for msg in import_delivery_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})
        # ── 9c'. The fleet's wheat (E80, trigo.py): its cargo lands with it, offered to the households first ──
        from c1600.sim import events as _ev
        landed = _trigo.land(self, _ev.fleet_in_port(self.active_events))
        if landed:
            turn_log["events"].append({"name": "TRIGO", "description": "La flota trae el pedido de Sevilla: "
                                       + ", ".join(f"{q:.0f} {g}" for g, q in sorted(landed.items())) + "."})
        _trigo.offer(self)
        _encomienda.sell_surplus(self)                        # the Indian towns' own maize and casabe (E80)

    def _bodega_paper_needed(self) -> None:
        """Step 9d: each bodega's paper for its clerks, set before the market so the bodegas' demand counts it."""
        # ── 9d. Pre-compute bodega paper_needed for desired_purchase() ───────
        # Must run before market.clear() so Bodega.desired_purchase("paper_bundle")
        # returns the correct value when the market aggregates agent demands.
        for bod in self.bodegas:
            if not bod.bankrupt and not bod.razed:
                _, n_c = self._bodega_headcounts(bod.capacity_used)
                bod.paper_needed = round(n_c * config.BODEGA_PAPER_PER_CLERK, 2)
            else:
                bod.paper_needed = 0.0

    def _market_clears(self, t: int, turn_log: dict, mods: dict) -> list:
        """Step 10: the agents in a shuffled order, the alcabala rates, the player's tick, contracts and routes; the market clears. Returns its trades."""
        # ── 10. Market clears ──────────────────────────────────────────
        # NOTE: Phase C (Merchants embark cargo) runs AFTER market.clear()
        # because Stage 2.5 inside market.clear() purchases goods for merchants.
        # Shuffle agent order each turn so no agent always gets first pick
        # of raw materials — prevents systematic disadvantage for last agents
        shuffled_agents = list(self.agents)
        self.rng.shuffle(shuffled_agents)   # engine RNG: same seed, same run
        # Sync governor's current alcabala rate to market before clearing.
        # This ensures player slider changes (directives.tax_rate_override) take
        # effect immediately in the same turn they are applied.
        _set_alcabala_rate(self.governor.tax_rate)
        # F1.1 — sync per-product player overrides to market lookup table.
        _set_alcabala_rates(self.directives.alcabala_rates)

        # ── Phase B.1: Player tick (runs before market.clear) ───────────
        # Register player in market's buyer_registry so Stage 1.5 bilateral
        # matching can settle gold/inventory to the player object.
        if self.player is not None:
            self.player.tick(self.market, t)
            self.market._player_registry = {self.player.id: self.player}
            # Phase B.2: snapshot building agent gold before their turn so
            # net_this_turn() gives accurate profit delta after market clears.
            for _pb in self.player.buildings:
                _pb.snapshot_turn_start()
            # ── Supply contracts: NPC agents reserve goods for player ────
            self._execute_contracts(t)
            # ── Logistics routes: auto-transfer goods between locations ──
            self._execute_routes(t)
        else:
            self.market._player_registry = {}

        trades = self.market.clear(
            town        = self.town,
            agents      = shuffled_agents,
            turn        = t,
            demand_mult = mods["demand_mult"],
            food_mult   = mods.get("food_mult"),             # Holy Week halts work, not eating (2026-12-22)
        )
        _trigo.settle(self)                                   # the fleet's wheat unsold stays in its store (E80)
        if getattr(self, "sea_wheat", None):
            turn_log["sea_wheat"] = _trigo.snapshot(self)
        turn_log["trades"] = [
            {
                "resource": tr.resource,
                "qty":      round(tr.quantity, 1),
                "price":    round(tr.price, 2),
                "buyer":    tr.buyer,
                "seller":   tr.seller,
                "tax":      round(tr.tax_paid, 2),
            }
            for tr in trades
        ]
        return trades

    def _after_the_market(self, t: int, turn_log: dict, trades: list) -> None:
        """After the market: the fleet's people pay, the obligado and the Fiel Ejecutor, the cisterns, the fleet's return cargo, the guilds settle, the Crown buys gold."""
        self.town.fleet_spent()                                  # the fleet's people pay from their stake (E42)
        self._market_offices(trades, t, turn_log)                # the obligado's duty; the Fiel Ejecutor inspects
        _agua.record(self, t, turn_log)                          # the cisterns and the water-carriers (agua.py)
        _retornos.load(self, t, turn_log)                        # the fleet's return cargo (E70)
        self.gremios.settle(trades + list(getattr(self.market, "fleet_trades", None) or []), self.agents, self.governor, t)

        # ── The Crown buys gold (market.crown_purchases) ────────────────
        for tr in self.market.crown_purchases(self.agents, t, self.goods_allowed):
            turn_log["trades"].append({
                "resource": tr.resource, "qty": round(tr.quantity, 1), "price": round(tr.price, 2),
                "buyer": tr.buyer, "seller": tr.seller, "tax": 0.0,
            })

    def _merchants_sail(self, turn_log: dict, solvent_agents: list) -> None:
        """Phases C and C3: merchants embark what they bought, deliver return charters, the fleets are synced and the pirates strike."""
        # ── Phase C: Merchants embark purchased cargo ──────────────────
        # Runs AFTER market.clear() so Stage 2.5 has already bought goods.
        # F3.1: FleetManager is synced BEFORE decide_trade so new shipments
        # get Fleet objects; F3.2 attack_logs are cleared before new pirate rolls.
        self.fleet_manager.clear_attack_logs()
        self.fleet_manager.sync_all(self.agents)

        # Escolta Real strength = floor(escolta_spend / COST_PER_FLEET)
        _escolta_strength = int(
            getattr(self.governor, "escolta_real_spend", 0.0)
            / max(0.01, config.ESCOLTA_REAL_COST_PER_FLEET)
        )

        _agents_by_id_c = {a.id: a for a in self.agents}
        for agent in solvent_agents:
            if not isinstance(agent, Merchant):
                continue
            actions: List[str] = []
            trade_msg = agent.decide_trade(
                self.market, self.world,
                governor=self.governor,
                fleet_manager=self.fleet_manager,
                escolta_strength=_escolta_strength,
            )
            if trade_msg:
                actions.append(trade_msg)

            # C2: deliver arrived return-charter cargo
            # _tick_cargo (inside decide_trade) puts arrived returns in agent.arrived_returns.
            if agent.arrived_returns:
                delivered_keys: List[tuple] = []
                for ret_ship in agent.arrived_returns:
                    if ret_ship.quantity <= 0:
                        continue
                    # Find matching queue entry for sell_price / tariff
                    sell_p  = ret_ship.buy_price * config.IMPORT_MARKUP_FACTOR
                    tariff_ = 0.0
                    for qe in self.bodega_import_queue:
                        if (qe["assigned"]
                                and qe["good"] == ret_ship.resource
                                and qe["bodega_owner_id"] == ret_ship.consignee_id
                                and qe.get("merchant_id") == agent.id):
                            sell_p  = qe["sell_price"]
                            tariff_ = qe["tariff_rate"]
                            delivered_keys.append((qe["good"], qe["bodega_owner_id"]))
                            break

                    # Post to market as import sell order
                    self.market.post_import_sell_order(
                        ret_ship.consignee_id,
                        ret_ship.resource,
                        ret_ship.quantity,
                        sell_p,
                        tariff_,
                    )

                    # The consignee is paid as the cargo sells (market.py).
                    net_rev = ret_ship.quantity * sell_p / max(1.0, 1.0 + tariff_)

                    turn_log["events"].append({
                        "name": "IMPORT",
                        "description": (
                            f"Retorno flete: {agent.name} entregó "
                            f"{ret_ship.quantity:.1f}×{ret_ship.resource} "
                            f"para {ret_ship.consignee_name} "
                            f"(valor {net_rev:.1f} PoE, a la venta)."
                        ),
                    })

                # Remove delivered entries from charter queue
                self.bodega_import_queue = [
                    qe for qe in self.bodega_import_queue
                    if (qe["good"], qe["bodega_owner_id"]) not in delivered_keys
                    or not qe["assigned"]
                    or qe.get("merchant_id") != agent.id
                ]
                agent.arrived_returns.clear()

            # Merge into existing action log (may already have hiring notes)
            existing = turn_log["agent_actions"].get(agent.name, [])
            turn_log["agent_actions"][agent.name] = existing + [a for a in actions if a]

        # ── Phase C3: Fleet sync + pirate attack event processing ──────
        # Re-sync after decide_trade so delivered shipments are pruned and
        # fleet positions reflect the latest turns_remaining values.
        self.fleet_manager.sync_all(self.agents)

        self._pirate_attacks(turn_log)                           # events, ships lost (E66), ransoms

    def _import_orders(self, t: int, turn_log: dict) -> None:
        """Phase D: imports ordered on demand, bodegas restock, charter cargo assigned, stale charters become plain imports."""
        # ── Phase D: Import ordering ────────────────────────────────────
        # D1: Demand-driven imports — trade Casas order when local price
        #     exceeds import cost by > MERCHANT_IMPORT_MIN_SPREAD.
        import_order_msgs = self._merchant_import_step(t)
        for msg in import_order_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D2: Threshold-based Bodega restocking → charter queue.
        restock_msgs = self._bodega_restock_step(t)
        for msg in restock_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D3: Assign charter cargo — match queue entries to outbound merchants.
        charter_msgs = self._assign_charter_cargo(t)
        for msg in charter_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D4: Fallback — stale unassigned entries older than BODEGA_CHARTER_FALLBACK_TURNS
        #     convert to abstract pending imports so goods still arrive eventually.
        fallback_cut   = t - config.BODEGA_CHARTER_FALLBACK_TURNS
        still_queued: List[dict] = []
        for qe in self.bodega_import_queue:
            if not qe["assigned"] and qe["queued_turn"] <= fallback_cut:
                arrive = t + config.IMPORT_TRAVEL_TURNS
                self._pending_imports.append({
                    "good":         qe["good"],
                    "qty":          qe["qty"],
                    "sell_price":   qe["sell_price"],
                    "tariff_rate":  qe["tariff_rate"],
                    "arrive_turn":  arrive,
                    "importer_id":  qe["bodega_owner_id"],
                    "upfront_cost": qe["upfront_paid"],
                })
                turn_log["events"].append({
                    "name": "IMPORT",
                    "description": (
                        f"Flete expirado: {qe['good']} ({qe['qty']:.0f}) de "
                        f"{qe['bodega_owner_name']} → importación abstracta "
                        f"(llega vuelta {arrive})."
                    ),
                })
            else:
                still_queued.append(qe)
        self.bodega_import_queue = still_queued


    def _slums_and_sickness(self, turn_log: dict) -> None:
        """Step 10a-bis: the slums' toll on the poor's contentment, the housing crisis, the slum sickness (its countdown, or a new outbreak drawn on the engine's dice), and slum decay set by the Governor's sanitation."""
        # ── 10a-bis. F2.2+F2.3 — Slum effects, disease, sanitation decay ──────
        _slum = self.town.slum_index

        # A. Slum happiness penalty on poor stratum (−5% per threshold exceeded)
        _slum_debuff = 0.0
        for _thresh in (
            config.SLUM_THRESHOLD_LOW,
            config.SLUM_THRESHOLD_MED,
            config.SLUM_THRESHOLD_HIGH,
            config.SLUM_THRESHOLD_CRISIS,
        ):
            if _slum >= _thresh:
                _slum_debuff += config.SLUM_SATISFACTION_PENALTY

        if _slum_debuff > 0:
            self.town.strata_happiness["poor"] = max(
                0.0,
                self.town.strata_happiness.get("poor", 1.0) - _slum_debuff,
            )
            turn_log["events"].append({
                "name": "SLUM",
                "description": (
                    f"Tugurios: índice {_slum:.0%} → "
                    f"contento de los pobres −{_slum_debuff:.0%}."
                ),
            })

        if _slum >= config.SLUM_THRESHOLD_CRISIS:
            turn_log["events"].append({
                "name": "CRISIS",
                "description": (
                    f"¡Crisis de vivienda! Tugurios >{config.SLUM_THRESHOLD_CRISIS:.0%}: "
                    f"Trabajadores exigen acción inmediata del Gobernador."
                ),
            })

        # B. Disease outbreak check / countdown
        _san_spend = self.governor.sanitation_spend
        if _san_spend <= 0:
            _disease_risk = config.DISEASE_RISK_ZERO
        elif _san_spend < 10:
            _disease_risk = config.DISEASE_RISK_LOW
        elif _san_spend <= 25:
            _disease_risk = config.DISEASE_RISK_MED
        else:
            _disease_risk = config.DISEASE_RISK_GOOD

        if self.town.disease_outbreak_turns > 0:
            # Active outbreak: tick down
            self.town.disease_outbreak_turns -= 1
            if self.town.disease_outbreak_turns == 0:
                self.town.disease_penalty = 0.0
                turn_log["events"].append({
                    "name": "DISEASE",
                    "description": (
                        "La epidemia remite. "
                        "La fuerza laboral se recupera gradualmente."
                    ),
                })
        else:
            # No active outbreak: roll for new one when slums are dense
            if _slum > config.SLUM_THRESHOLD_MED and self.rng.random() < _disease_risk:
                _dur = self.rng.randint(
                    config.DISEASE_DURATION_MIN,
                    config.DISEASE_DURATION_MAX,
                )
                self.town.disease_outbreak_turns = _dur
                self.town.disease_penalty = config.DISEASE_WORKER_PENALTY
                turn_log["events"].append({
                    "name": "DISEASE",
                    "description": (
                        f"¡Brote de enfermedad en los tugurios! "
                        f"Hacinamiento {_slum:.0%}, saneamiento {_san_spend:.0f} PoE. "
                        f"Trabajadores −{config.DISEASE_WORKER_PENALTY:.0%} "
                        f"por {_dur} vueltas."
                    ),
                })

        # C. Sanitation-driven slum decay:
        #    Positive rate → housing degrades (capacity drops relative to pop).
        #    Negative rate → active improvement (capacity rises).
        if _san_spend <= 0:
            _decay_rate = config.SLUM_DECAY_ZERO
        elif _san_spend < 10:
            _decay_rate = config.SLUM_DECAY_LOW
        elif _san_spend <= 25:
            _decay_rate = config.SLUM_DECAY_STABLE
        else:
            _decay_rate = config.SLUM_DECAY_GOOD

        _decay_delta = int(_decay_rate * self.town.population)
        # Guard: capacity gain (negative delta) only applies when there is
        # real overcrowding (pop ≥ cap). Good sanitation improves existing
        # slums — it cannot conjure capacity in a town that already has
        # surplus housing. Capacity loss (positive delta) always applies.
        if _decay_delta < 0 and self.town.population < self.town.housing_capacity:
            _decay_delta = 0   # no phantom growth when housing is already surplus
        if _decay_delta != 0:
            # Negative delta (improvement) adds capacity; positive (decay) removes it
            _min_cap = max(1, int(self.town.population * 0.30))
            _max_cap = int(self.town.population * 4.0)
            self.town.housing_capacity = max(
                _min_cap,
                min(
                    _max_cap,
                    self.town.housing_capacity - _decay_delta,
                ),
            )

    def _fund_the_treasury(self, turn_log: dict) -> None:
        """Step 10b: the alcabala and the almojarifazgo into the Governor's treasury; the reserve's sales paid to it."""
        # ── 10b. Fund Governor treasury: alcabala + almojarifazgo ──────
        # Alcabala (sales tax) accumulated during market.clear().
        tax_history = self.town.tax_history
        tax_prev_cumulative = tax_history[-1] if tax_history else 0.0
        tax_this_turn = self.town.tax_collected - tax_prev_cumulative
        if tax_this_turn > 0:
            treasury_log = self.governor.fund_treasury(tax_this_turn)
            turn_log["events"].append({"name": "CROWN", "description": treasury_log})

        # Almojarifazgo (import tariff customs) collected in market.tariff_revenue.
        tariff_total = sum(self.market.tariff_revenue.values())
        self.governor.customs_revenue_this_turn = tariff_total
        if tariff_total > 0:
            self.governor.treasury += tariff_total
            goods_list = ", ".join(
                f"{g}:{v:.1f}" for g, v in self.market.tariff_revenue.items()
            )
            turn_log["events"].append({
                "name": "CROWN",
                "description": (
                    f"Almojarifazgo: +{tariff_total:.1f} PoE arancel "
                    f"({goods_list}) → tesoro {self.governor.treasury:.1f} PoE."
                ),
            })
        else:
            self.governor.customs_revenue_this_turn = 0.0

        self.town.pay_crown_sales(self.governor, turn_log)   # reserve stock the treasury paid for: its money

    def _pay_workers(self, turn_log: dict, solvent_agents: list) -> None:
        """Step 11: every solvent house pays its workers."""
        # ── 11. Pay workers ────────────────────────────────────────────
        for agent in solvent_agents:
            pw_msg = agent.pay_workers()
            if pw_msg:
                existing = turn_log["agent_actions"].get(agent.name, [])
                turn_log["agent_actions"][agent.name] = existing + [pw_msg]

    def _strata_income(self, t: int, turn_log: dict, solvent_agents: list, _gold_at_start: dict) -> None:
        """Step 11a: the bodegas' dockworkers and clerks are paid and use paper, the ransom is collected, owners draw, the strata receive the turn's income, overflow goes to the treasury, promotions."""
        # ── 11a. Strata income allocation (Option B circular flow) ────
        # Wages just paid → poor strata pool.
        # Military spend → middle strata pool.
        # Agent profits  → high strata pool.
        # These funds are available for NEXT turn's consumer purchases.
        _wages_paid = sum(
            getattr(a, "workers", 0) * config.WORKER_UPKEEP
            for a in solvent_agents
        )

        # ── Bodega labour wages (Phase 6 — explicit estibadores + escribanos) ──
        # Estibadores (dockworkers, poor strata): base + per-unit-stored, capped.
        # Escribanos  (clerks, middle strata):    base + scaled by dock headcount.
        # Paper consumption: each clerk consumes BODEGA_PAPER_PER_CLERK bundles/turn.
        _bodega_dock_wages  = 0.0
        _bodega_clerk_wages = 0.0
        for bod in self.bodegas:
            if bod.bankrupt:
                continue
            if bod.razed:                  # in ruins (obras.py): no hands, no clerks, no wages, no paper
                bod.dock_workers = bod.clerk_count = 0
                bod.labour_cost = bod.paper_needed = 0.0
                continue
            used = bod.capacity_used

            # ── Compute headcounts (reuse pre-compute helper) ────────────
            n_dock, n_clerk = self._bodega_headcounts(used)

            # Store on building for UI snapshot
            bod.dock_workers = n_dock
            bod.clerk_count  = n_clerk

            if bod.owner is None:
                bod.labour_cost = 0.0
                continue

            # ── Estibadores wages (poor strata income) ──────────────────
            dock_wage  = n_dock * config.WORKER_UPKEEP
            if bod.owner.gold >= dock_wage:
                bod.owner.gold           -= dock_wage
                bod.owner.cost_this_turn += dock_wage
                _bodega_dock_wages       += dock_wage
                ledger.household(config.PAY_STRATUM["dock_wages"], dock_wage, "wages")
            elif bod.owner.gold > 0:
                partial = bod.owner.gold
                bod.owner.cost_this_turn += partial
                bod.owner.gold            = 0.0
                _bodega_dock_wages       += partial
                ledger.household(config.PAY_STRATUM["dock_wages"], partial, "wages")
                dock_wage = partial

            # ── Escribanos wages (middle strata income) ──────────────────
            clerk_wage = n_clerk * config.WORKER_UPKEEP * config.BODEGA_CLERK_WAGE_MULT
            if bod.owner.gold >= clerk_wage:
                bod.owner.gold           -= clerk_wage
                bod.owner.cost_this_turn += clerk_wage
                _bodega_clerk_wages      += clerk_wage
                ledger.household(config.PAY_STRATUM["clerk_wages"], clerk_wage, "wages")
            elif bod.owner.gold > 0:
                partial = bod.owner.gold
                bod.owner.cost_this_turn += partial
                bod.owner.gold            = 0.0
                _bodega_clerk_wages      += partial
                ledger.household(config.PAY_STRATUM["clerk_wages"], partial, "wages")
                clerk_wage = partial

            bod.labour_cost = round(dock_wage + clerk_wage, 2)

            # ── Paper bundle consumption by escribanos ───────────────────
            paper_needed      = n_clerk * config.BODEGA_PAPER_PER_CLERK
            bod.paper_needed  = round(paper_needed, 2)   # refresh in case it changed
            paper_have        = bod.owner.inventory.get("paper_bundle", 0.0)
            paper_used        = min(paper_needed, paper_have)
            if paper_used > 0:
                bod.owner.inventory["paper_bundle"] = max(0.0, paper_have - paper_used)
                # Log as synthetic trade so Libro de Mercado Cons.Fáb. sees it
                paper_price = round(self.market.get_price("paper_bundle") or 0.0, 2)
                turn_log["trades"].append({
                    "resource": "paper_bundle",
                    "qty":      round(paper_used, 2),
                    "price":    paper_price,
                    "buyer":    bod.owner.name,
                    "seller":   "STOCK",
                    "tax":      0.0,
                })

        _wages_paid += _bodega_dock_wages + _bodega_clerk_wages
        _agent_profits = sum(
            max(0.0,
                getattr(a, "revenue_this_turn", 0.0)
                - getattr(a, "cost_this_turn",  0.0))
            for a in solvent_agents
        )
        _military_spend = (
            getattr(self.governor, "guards_spend",  0.0)
            + getattr(self.governor, "patrols_spend", 0.0)
        )
        # The ransom of 1586 (rescate.py): a debt is paid from the turn's gain before a dividend.
        if getattr(self, "rescate", None) is not None:
            _rescate.collect(self, t, _gold_at_start, turn_log)
        self._owner_draws(solvent_agents, _gold_at_start)      # owner households draw from each house's gain
        _employed = (
            sum(getattr(a, "workers", 0) for a in solvent_agents)
            + sum(getattr(b, "dock_workers", 0) + getattr(b, "clerk_count", 0)
                  for b in self.bodegas if not b.bankrupt)
        )
        _strata_overflow = self.town.allocate_strata_income(
            employed = float(_employed),
            paid     = self.ledger.take_pending(),
        )
        # ── Stratum overflow → governor treasury (Reform: saldo reinvestment) ─
        # Excess savings above each stratum's cap are recirculated as productive
        # capital via the governor treasury rather than being discarded.
        # The governor can then deploy this as production subsidies or loans.
        if _strata_overflow > 0.01:
            self.governor.treasury += _strata_overflow
            turn_log["events"].append({
                "name": "STRATA_REINVEST",
                "description": (
                    f"Excedente de ahorro estamental: {_strata_overflow:.1f} PoE "
                    f"→ tesoro (saldo={self.governor.treasury:.0f} PoE)."
                ),
            })

        # ── Stratum promotion events ───────────────────────────────────
        for promo_msg in getattr(self.town, "_last_promotions", []):
            turn_log["events"].append({
                "name": "PROMOTION",
                "description": promo_msg,
            })

    def _storage_and_bodega_fees(self, turn_log: dict, solvent_agents: list) -> None:
        """Steps 11b and 11c: storage rent on goods held in the open; the bodegas collect their fees and may expand."""
        # ── 11b. Storage overhead for aged open-air inventory ──────────
        # All solvent agents (Casa and Merchant) pay warehouse rent on goods
        # held past the free tier.  Bodega tenant fees are handled separately
        # in step 11c via Bodega.collect_fees().
        for agent in solvent_agents:
            sc_msg = agent.pay_storage_costs()
            if sc_msg:
                existing = turn_log["agent_actions"].get(agent.name, [])
                turn_log["agent_actions"][agent.name] = existing + [sc_msg]

        # ── 11c. Bodega fee collection + upgrade ───────────────────────
        # Bodega Buildings charge tenants and auto-expand when near capacity.
        # Log entries are keyed by owner Casa name (bodega is a building, not an agent).
        _agents_by_id = {a.id: a for a in self.agents}
        for bodega in self.bodegas:
            _owner_key = bodega.owner.name if bodega.owner else "Bodega"
            fee_msg = bodega.collect_fees(_agents_by_id)
            if fee_msg:
                turn_log["agent_actions"].setdefault(_owner_key, []).append(fee_msg)
            upg_msg = bodega.decide_upgrade()
            if upg_msg:
                turn_log["agent_actions"].setdefault(_owner_key, []).append(upg_msg)

    def _reinvest_and_lend(self, t: int, turn_log: dict) -> None:
        """Steps 11d and 11e: surplus gold reinvested; the convent's censos, then the loans between houses."""
        # ── 11d. Gold recirculation — Bodega/Merchant invest surplus ──────
        # Prevents infinite gold accumulation: excess gold flows to governor's
        # housing_build_fund (civic reinvestment) or crew expansion.
        for msg in self._gold_recirculation_step(t):
            turn_log["events"].append({"name": "INVEST", "description": msg})

        # ── 11e. Credit system — inter-agent loans ──────────────────────
        # Struggling Casas can borrow from wealthy Bodega/Merchant agents.
        for msg in self._credit_step(t, turn_log):          # the convent's censos first (censos.py), then the loans
            turn_log["events"].append({"name": "CREDIT", "description": msg})

    def _recoveries_and_failures(self, t: int, turn_log: dict) -> None:
        """Steps 11f to 12a: bankrupt houses that can recover do, the bankruptcy check, dead chains re-spawn."""
        # ── 11f. Bankruptcy recovery check (Reform B1) ──────────────────
        # After loans are processed, bankrupt agents whose gold has climbed
        # above BANKRUPTCY_RECOVERY_THRESHOLD may re-activate at reduced
        # capacity.  Runs BEFORE the bankruptcy check so the check below
        # won't re-flag them if they just recovered.
        for agent in self.agents:
            if getattr(agent, "bankrupt", False):
                if agent.try_recover(t):
                    turn_log["events"].append({
                        "name":        "RECOVERY",
                        "description": (
                            f"{agent.name} ha resurgido con {agent.workers} "
                            f"trabajadores (oro: {agent.gold:.0f} PoE)."
                        ),
                    })

        # ── 12. Bankruptcy check ───────────────────────────────────────
        for agent in self.agents:
            if agent.check_bankruptcy() and not self._was_bankrupt(agent, t):
                turn_log["events"].append({
                    "name":        "BANKRUPTCY",
                    "house":       agent.name,              # who: the pairs it dealt in are marked (relations, A29 (4))
                    "description": f"{agent.name} has collapsed.",
                })

        # ── 12a. Chain re-spawn (4.2 Item 3) ───────────────────────────
        # Fire AFTER the bankruptcy check so newly-bankrupted agents are
        # already flagged when we count solvent finishers per chain.
        self._respawn_dead_chains(t, turn_log)

    def _end_of_turn(self, t: int, turn_log: dict) -> None:
        """Steps 13 to 13c: each house's accounts, the turn's tax recorded, the idle-gold levy, the city's growth and its tier."""
        # ── 13. End-of-turn accounting ─────────────────────────────────
        for agent in self.agents:
            agent.end_turn_accounting(t)
        self.town.record_tax_turn()

        # ── 13a. Idle-gold reinvestment pressure ────────────────────────
        # Agents hoarding > IDLE_GOLD_MULTIPLIER × reserve pay a "forced
        # reinvestment" levy back to the treasury each turn.  This prevents
        # permanent gold pooling by wealthy Industriales while mimicking
        # real colonial reinvestment pressure (taxes on idle wealth, social
        # obligations, Church tithe, etc.).
        _IDLE_MULT   = config.IDLE_GOLD_LEVY_RESERVE_MULT
        _IDLE_RATE   = config.IDLE_GOLD_LEVY_RATE
        for agent in self.agents:
            if agent.bankrupt:
                continue
            reserve = getattr(getattr(agent, "profile", None), "reserve_gold", 200.0)
            idle_threshold = reserve * _IDLE_MULT
            if agent.gold > idle_threshold:
                idle_excess = agent.gold - idle_threshold
                levy        = round(idle_excess * _IDLE_RATE, 2)
                agent.gold -= levy
                agent.cost_this_turn += levy   # counted as a cost for accounting
                self.governor.treasury += levy

        # ── 13b. City growth check ─────────────────────────────────────
        growth_msg = "" if self.slow_clock_held else self._city_growth_check()
        if growth_msg:
            turn_log["events"].append({"name": "GROWTH", "description": growth_msg})

        # ── 13c. City tier transition ──────────────────────────────────
        new_tier = self.town.city_tier
        if new_tier != self._last_city_tier:
            tier_names = ("Aldea", "Villa", "Ciudad", "Ciudad Mayor", "Metrópoli")
            old_name   = tier_names[self._last_city_tier]
            new_name   = tier_names[new_tier]
            turn_log["events"].append({
                "name": "TIER_UP",
                "description": (
                    f"¡La ciudad asciende! {old_name} → {new_name} "
                    f"(Tier {self._last_city_tier}→{new_tier}, "
                    f"población {self.town.population:,})."
                ),
            })
            self._last_city_tier = new_tier

    def _player_settles(self, t: int, turn_log: dict) -> None:
        """Phase B.2: the player's returning ships, and each building's net into the player's gold."""
        # ── Phase B.2 (ship): Resolve returning player ships ─────────────
        self._tick_player_ships(t, turn_log)

        # ── Phase B.2: Collect building net revenue → player.gold ────────
        # Runs here (after pay_workers step 11 + idle-gold levy step 13a)
        # so that net_this_turn() includes market sales revenue MINUS all
        # operating costs deducted this turn.
        if self.player is not None:
            for _pb in self.player.buildings:
                _income = self.player.building_income(_pb)
                if abs(_income) > 0.01:
                    turn_log["events"].append({
                        "name": "BUILDING_INCOME",
                        "description": (
                            f"{_pb.label} earned {_income:+.2f}g "
                            f"(player gold now {self.player.gold:.2f})"
                        ),
                    })
            # Record P&L AFTER building income so delta includes production net
            self.player.post_market_tick()

    def _snapshots(self, t: int, turn_log: dict, _money_before: float) -> None:
        """Step 15: what the turn log carries out of the turn: prices, the town, the Governor, every house, works, fleets, imports, the systems' snapshots, the laurels, the chronicle, the named flows and the money left unexplained."""
        # ── 15. Snapshots ──────────────────────────────────────────────
        turn_log["market"]         = self.market.price_snapshot()
        # Per-good tariff (almojarifazgo) collected this turn
        turn_log["tariff_revenue"] = dict(self.market.tariff_revenue)
        # F1.2 — per-good export volumes aggregated from all Merchant deliveries
        _exports: Dict[str, float] = {}
        for _m in self.agents:
            if isinstance(_m, Merchant):
                for _g, _qty in _m.exports_this_turn.items():
                    _exports[_g] = _exports.get(_g, 0.0) + _qty
        turn_log["exports_by_good"] = _exports
        turn_log["town"]           = self.town.snapshot()
        turn_log["governor"]       = self.governor.snapshot()
        _bodega_mod.note_stored(self.bodegas, [a for a in self.agents if not a.bankrupt])   # as the turn ends: deposits, the fleet, seizures (E68; QA F1)
        turn_log["agents"]         = [a.snapshot() for a in self.agents]
        # Works (obras.py; docs/core/REBUILDING_SYSTEM.md (branch art-ashes) §7): additive keys
        turn_log["city"]           = {"rebuilt_share": _obras.rebuilt_share(self.agents)}
        turn_log["works"]          = self.obras.snapshot()
        # F3.1 — fleet positions for Caribbean map overlay
        turn_log["fleets"]         = self.fleet_manager.snapshot()
        # F9: expose pending import queue for UI display
        turn_log["pending_imports"] = [
            {
                "good":         imp["good"],
                "qty":          imp["qty"],
                "arrive_turn":  imp["arrive_turn"],
                "importer_id":  imp.get("importer_id"),
                "importer_name": next(
                    (a.name for a in self.agents if a.id == imp.get("importer_id")), "?"
                ),
                "spread":       round(
                    (self.market.last_price.get(imp["good"], imp["sell_price"])
                     - imp["sell_price"]) / imp["sell_price"] * 100, 1
                ) if imp["sell_price"] > 0 else 0,
            }
            for imp in self._pending_imports
        ]

        # Phase 5: expose bodega charter queue for UI display
        turn_log["bodega_import_queue"] = [
            {
                "good":             qe["good"],
                "qty":              qe["qty"],
                "ports":            qe["ports"],
                "assigned":         qe["assigned"],
                "merchant_name":    qe.get("merchant_name", ""),
                "bodega_owner_name": qe["bodega_owner_name"],
                "queued_turn":      qe["queued_turn"],
                "upfront_paid":     round(qe["upfront_paid"], 1),
            }
            for qe in self.bodega_import_queue
        ]

        # Named flows this turn; `unexplained` is money that moved without a name.
        turn_log["gremios"] = self.gremios.snapshot(t)
        turn_log["petitions"] = self.petitions.snapshot()
        turn_log["messages"] = self.messages.snapshot()
        turn_log["people"] = self.people.snapshot(t)
        turn_log["politics"] = self.politics.snapshot(t, self.petitions.open)
        self.cabildo.absorb(turn_log)
        turn_log["cabildo"] = self.cabildo.snapshot(t)
        self.residencia.absorb(turn_log)
        turn_log["residencia"] = self.residencia.snapshot(t)
        turn_log["intel"] = self.intel.snapshot()
        self.relations.absorb(turn_log)
        turn_log["relations"] = self.relations.snapshot()
        turn_log["laurels"] = self._count_laurels(turn_log, t)
        turn_log["chronicle"] = _chronicle.entries(turn_log, self.log[-1] if self.log else None)
        turn_log["flows"] = self.ledger.snapshot()
        turn_log["flows"]["money_stock"] = round(self.money_stock(), 2)
        turn_log["flows"]["unexplained"] = round(
            self.money_stock() - _money_before - self.ledger.net_outside, 2)



    def _process_bodega_deposits(self, solvent_agents: list) -> None:
        """
        Push surplus perishable inventory into available bodegas.

        Called after production phases each turn.  Casas holding more than
        BODEGA_DEPOSIT_EXCESS_TURNS × their per-turn output capacity in
        unsold goods will deposit the excess into the bodega with the most
        free space.

        Mechanics
        ---------
        - Farm-owning Casas: deposit raw crop above threshold (most perishable).
        - Mill-owning Casas: deposit intermediate goods above threshold.
        - Finisher / integrated Casas can sell finished goods to Town every turn
          and don't need warehousing yet (fleet-window timing comes later).
        """
        excess_turns = config.BODEGA_DEPOSIT_EXCESS_TURNS
        self._process_bodega_withdrawals(solvent_agents, excess_turns)

        # Sort by free capacity — prefer the most-available bodega
        available = sorted(
            [b for b in self.bodegas if not b.bankrupt and b.capacity_free >= 1.0],
            key=lambda b: b.capacity_free,
            reverse=True,
        )
        if not available:
            return

        for agent in solvent_agents:
            if not isinstance(agent, Casa):
                continue
            for good, threshold in self._bodega_thresholds(agent, excess_turns).items():
                excess = max(0.0, agent.inventory.get(good, 0.0) - threshold)
                if excess >= 1.0:
                    for bod in available:
                        if bod.deposit(agent.id, agent.name, good, excess, agent.inventory) >= 0.5:
                            break

    @staticmethod
    def _bodega_thresholds(agent: Any, excess_turns: int) -> Dict[str, float]:
        """The stock a house keeps of each good it grows or mills before the rest goes to a Bodega: its buildings'
        turns of yield (farms) or capacity (mills) for that good, summed, with a floor.  One figure per good, used by
        deposits and withdrawals alike, so two buildings of one good never move stock out and back (QA 2026-12-04, F2)."""
        out: Dict[str, float] = {}
        for farm in agent.farms:
            if _agua.keeps_its_stock(farm):       # a cistern's water stays in it: sold, or run off (agua.py; QA 2026-12-17, F1)
                continue
            g = farm.chain.raw
            out[g] = out.get(g, 0.0) + farm.land * farm._yield_per_field * excess_turns
        for g in list(out):
            out[g] = max(config.BODEGA_KEEP_FLOOR_RAW, out[g])
        mills: Dict[str, float] = {}
        for mill in agent.mills:
            g = mill.chain.intermediate
            mills[g] = mills.get(g, 0.0) + mill._capacity_top * excess_turns
        for g, v in mills.items():
            out[g] = max(out.get(g, 0.0), max(config.BODEGA_KEEP_FLOOR_INTERMEDIATE, v))
        return out

    def _process_bodega_withdrawals(self, solvent_agents: list, excess_turns: int) -> None:
        """Stock a house put in a Bodega comes back out when its own stock falls below the deposit threshold, so
        it is offered for sale again (TRACE 2026-12-04: Bodega.withdraw had no caller, and 566 clay, 192 cane
        and 65 leaf sat there for good).  Back up to the threshold only, so nothing goes in and out in one turn.
        Across turns some does: the turn posts its sell orders before deposits and the market clears after them, so
        a harvest that lifts the stock over the threshold goes back in before it can sell (QA 2026-12-04, F1: about a
        quarter of what is withdrawn, at no cost in money; the order of posting, depositing and clearing is the
        older question of sellers' stock, Bruno's)."""
        for agent in solvent_agents:
            if not isinstance(agent, Casa):
                continue
            for good, threshold in self._bodega_thresholds(agent, excess_turns).items():
                room = threshold - agent.inventory.get(good, 0.0)
                for bod in self.bodegas:
                    if room < 1.0:
                        break
                    room -= bod.withdraw(agent.id, good, room, agent.inventory)

    def _was_bankrupt(self, agent: Agent, current_turn: int) -> bool:
        """True if agent was already bankrupt before this turn."""
        if not self.log:
            return False
        prev = self.log[-1]
        for snap in prev.get("agents", []):
            if snap["name"] == agent.name:
                return snap.get("bankrupt", False)
        return False

    # ------------------------------------------------------------------
    # City growth check  (Phase A)
    # ------------------------------------------------------------------

    def _city_growth_check(self) -> str:
        """
        Evaluate growth conditions at end of each turn and adjust population.

        Growth is based on happiness and housing availability.

        If happiness < EMIGRATION_THRESHOLD for 2+ consecutive turns, population
        shrinks via emigration/mortality.

        Returns a log message string, or "" if nothing changed.
        """
        gov  = self.governor
        town = self.town

        # ── Evaluate growth conditions ────────────────────────────────────
        # N3: with the needs buying, growth reads the basic needs met and leaving reads basic food;
        # luxuries feed contentment only (NEEDS_DESIGN §7, answers 3 and 4).
        by_needs = getattr(town, "basic_met", None) is not None
        if by_needs:
            happy = town.basic_met > config.NEEDS_GROWTH_MET
            food = getattr(town, "food_met", None)
            crisis = food is not None and food < config.NEEDS_LEAVE_MET        # 0.0 is hunger, not "unknown" (QA F3)
            measure = "basic needs met={:.2f}".format(town.basic_met)
        else:
            happy = town.happiness > config.GROWTH_HAPPINESS_THRESHOLD
            crisis = town.happiness < config.EMIGRATION_THRESHOLD
            measure = "contentment={:.2f}".format(town.happiness)
        housed   = town.housing_capacity > town.population

        if happy and housed and not (by_needs and crisis):     # a hungry town does not grow (QA F8)
            tier  = town.city_tier
            rate  = config.GROWTH_RATE_BY_TIER.get(tier, 0.008)
            delta = max(1, int(town.population * rate))
            new_pop = min(town.population + delta, config.GROWTH_POP_CAP)

            if new_pop != town.population:
                old_tier = tier
                town.population = new_pop
                new_tier = town.city_tier
                town._emigration_turns = 0

                tier_note = ""
                if new_tier > old_tier:
                    tier_note = f" → tier up to {town.tier_name}!"
                return (
                    f"Population grew +{delta} to {town.population:,}"
                    f" ({measure}){tier_note}"
                )
            town._emigration_turns = 0
            return ""

        # ── Emigration path (happiness crisis) ─────────────────────────
        if crisis:
            town._emigration_turns += 1
            if town._emigration_turns >= 2:
                delta   = max(1, int(town.population * config.EMIGRATION_RATE))
                new_pop = max(config.MIN_POPULATION, town.population - delta)
                town.population        = new_pop
                town._emigration_turns = 0
                return (
                    f"Emigration: -{delta} people ({measure if not by_needs else 'basic food met={:.2f}'.format(town.food_met)},"
                    f" crisis turn 2). Population: {town.population:,}"
                )
            return (
                f"Unhappy population ({measure if not by_needs else 'basic food met={:.2f}'.format(town.food_met)}),"
                f" emigration imminent if sustained."
            )

        # ── No growth and no crisis — list blocking condition ───────────
        town._emigration_turns = 0
        if not happy:
            if by_needs:
                return f"Growth stalled — basic needs met too low ({town.basic_met:.2f} < {config.NEEDS_GROWTH_MET})."
            return (
                f"Growth stalled — happiness too low ({town.happiness:.2f} < "
                f"{config.GROWTH_HAPPINESS_THRESHOLD})."
            )
        if not housed:
            return f"Growth stalled — housing capacity reached ({town.population:,} / {town.housing_capacity:,})."
        return ""

    # ------------------------------------------------------------------
    # Run loop
    # ------------------------------------------------------------------

    def run(self, turns: int = config.DEFAULT_TURNS) -> None:
        """Run the simulation for `turns` turns, then print final report."""
        self._print_header(turns)
        for _ in range(turns):
            self.run_turn()
            if all(a.bankrupt for a in self.agents):
                print("\n  All agents bankrupt — simulation ended early.")
                break
        self._print_final_report()

    # ------------------------------------------------------------------
    # Final report
    # ------------------------------------------------------------------

    def _print_final_report(self) -> None:
        """Print a compact end-of-simulation summary."""
        from c1600.sim.resources import BASE_PRICES
        w = 70
        print()
        print(chr(9552) * w)
        print("  RESUMEN FINAL — Cartagena de Indias")
        print(chr(9552) * w)

        # City state
        t = self.town
        print(f"  Población : {t.population:,}  |  Contento : {t.happiness:.3f}")
        print(f"  Tesoro    : {self.governor.treasury:.1f} PoE")

        # Agent summary
        alive    = [a for a in self.agents if not a.bankrupt]
        bankrupt = [a for a in self.agents if a.bankrupt]
        print(f"  Agentes   : {len(alive)} activos  /  {len(bankrupt)} quebrados")
        if alive:
            top = sorted(alive, key=lambda a: a.gold, reverse=True)[:5]
            print("  Top 5 por oro:")
            for ag in top:
                print(f"    {ag.name:<28} {ag.gold:>8.1f} PoE")

        # Market prices vs base
        mkt = self.market
        print()
        print("  PRECIOS FINALES (PoE) vs base:")
        spot_goods = [
            "raw_cotton", "cloth", "clothing",
            "grain", "bread",
            "livestock", "cured_meat",
            "rum", "cured_tobacco", "chocolate",
        ]
        for g in spot_goods:
            p    = mkt.get_price(g)
            base = BASE_PRICES.get(g, 0)
            if p and base:
                pct = (p / base - 1) * 100
                print(f"    {g:<22} {p:>7.2f}  ({pct:+.0f}%)")

        print(chr(9552) * w)
        print()

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def save(self, path: str) -> dict:
        """Write the whole world to one file; worldstate.load(path) reads it back."""
        from c1600.sim import worldstate
        return worldstate.save(self, path)

    @staticmethod
    def load(path: str, force: bool = False) -> "SimEngine":
        """Read a world written by save(). Running on from it gives the same turns as never having stopped."""
        from c1600.sim import worldstate
        return worldstate.load(path, force=force)

    def export_json(self, path: str) -> None:
        """Write the full turn log to a JSON file."""
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.log, fh, indent=2, default=str)
        print(f"  Log exported → {path}")

    def export_txt(self, path: str) -> None:
        """
        Write a human-readable run log to a .txt file.

        Identical format to the terminal output, but written to disk
        so you can open it in any text editor after the run.
        Useful for debugging without scrolling the terminal.
        """
        import io
        buf = io.StringIO()

        # Header
        w = 70
        buf.write(f"\n{chr(9552)*w}\n")
        buf.write(f"  CARTAGENA — Clothing Industry Simulation\n")
        if self.log:
            n_agents = len(self.log[0].get("agents", []))
            n_turns  = self.log[-1]["turn"]
            buf.write(f"  Agents: {n_agents}  │  Turns: {n_turns}\n")
        buf.write(f"{chr(9552)*w}\n\n")

        # Turn-by-turn
        for tl in self.log:
            sep = chr(9472) * 70
            buf.write(f"\n{sep}\n")
            buf.write(f"  TURN {tl['turn']:>3}  │  Cartagena de Indias, Anno Domini\n")
            buf.write(f"{sep}\n")

            for ev in tl.get("events", []):
                name = ev["name"]
                desc = ev["description"]
                if name == "BANKRUPTCY":
                    buf.write(f"  [!] {desc}\n")
                elif name in ("CROWN", "PENALTY"):
                    buf.write(f"  [Crown] {desc}\n")
                else:
                    buf.write(f"  [Event] {name}  {desc}\n")
            if tl.get("events"):
                buf.write("\n")

            mp = tl.get("market", {})
            _trs = tl.get("trades", [])
            def _vol2(res):
                return sum(t["qty"] for t in _trs if t["resource"] == res)
            buf.write("  MERCADO PRICES (PoE)\n")
            _chains_log = [TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN,
                           GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN,
                           INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN,
                           IRON_CHAIN]
            for _ch in _chains_log:
                _bp_r = BASE_PRICES.get(_ch.raw, 0)
                _bp_i = BASE_PRICES.get(_ch.intermediate, 0)
                _bp_f = BASE_PRICES.get(_ch.finished, 0)
                def _pct(price, base): return f"{(price/base-1)*100:+.0f}%" if base > 0 else ""
                buf.write(
                    f"    {_ch.name:8s}  "
                    f"{_ch.raw}={mp.get(_ch.raw,0):.2f}{_pct(mp.get(_ch.raw,_bp_r),_bp_r)}  "
                    f"{_ch.intermediate}={mp.get(_ch.intermediate,0):.2f}{_pct(mp.get(_ch.intermediate,_bp_i),_bp_i)}  "
                    f"{_ch.finished}={mp.get(_ch.finished,0):.2f}{_pct(mp.get(_ch.finished,_bp_f),_bp_f)}\n"
                )
            buf.write("  MERCADO VOLUMES (units/turn)\n")
            for _ch in _chains_log:
                _vr = _vol2(_ch.raw); _vi = _vol2(_ch.intermediate); _vf = _vol2(_ch.finished)
                if _vr + _vi + _vf > 0:
                    buf.write(
                        f"    {_ch.name:8s}  "
                        f"{_ch.raw}:{_vr:.1f}  "
                        f"{_ch.intermediate}:{_vi:.1f}  "
                        f"{_ch.finished}:{_vf:.1f}\n"
                    )

            gov = tl.get("governor", {})
            buf.write(
                f"  CROWN  | tax={gov.get('tax_rate',0.04):.3f}  "
                f"gini={gov.get('gini') or '-'}  "
                f"equality={gov.get('equality') or '-'}  "
                f"tesoro={gov.get('treasury',0):.0f}PoE\n"
            )
            gspend_parts = []
            if gov.get("guards_spend", 0) > 0:
                gspend_parts.append(f"guardias={gov['guards_spend']:.1f}({gov.get('guards_effectiveness',0):.0%})")
            if gov.get("patrols_spend", 0) > 0:
                gspend_parts.append(f"patrullas={gov['patrols_spend']:.1f}({gov.get('patrols_effectiveness',0):.0%})")
            if gov.get("sanitation_spend", 0) > 0:
                gspend_parts.append(f"sanidad={gov['sanitation_spend']:.1f}({gov.get('sanitation_effectiveness',0):.0%})")
            if gov.get("housing_spend", 0) > 0:
                gspend_parts.append(
                    f"vivienda={gov['housing_spend']:.1f}"
                    f"(fondo={gov.get('housing_build_fund',0):.0f})"
                )
            if gspend_parts:
                buf.write(f"  GASTO  | " + "  ".join(gspend_parts) + "\n")

            tw          = tl.get("town", {})
            labour_pool = tw.get("labour_pool", 2800)
            avail       = tw.get("available_workers", 0)
            employed    = labour_pool - avail
            util_pct    = employed / max(1, labour_pool) * 100
            _end = tw.get('endowment', {})
            buf.write(
                f"  TOWN   | workers avail={avail}  "
                f"employed={employed} ({util_pct:.1f}%)  "
                f"grain={_end.get('grain',0):.0f}  "
                f"livestock={_end.get('livestock',0):.0f}  "
                f"fish={_end.get('fresh_fish',0):.0f}  "
                f"tax={tw.get('tax_collected',0):.1f}PoE\n"
            )

            # Compact workforce line: weavers only
            weaver_snaps = [
                ag for ag in tl.get("agents", [])
                if (not ag.get("bankrupt")
                    and ag.get("agent_type") == "resident"
                    and ag.get("worker_cap", 0) > 0)
            ]
            if weaver_snaps:
                wf_parts = []
                for ag in weaver_snaps:
                    short = ag["name"].split()[0][:8]
                    cap   = ag.get("worker_cap", ag["workers"])
                    k_eff = ag.get("capital", 0.0)
                    k_tag = f"(×{1.0+k_eff/config.CAPITAL_SCALE:.2f})" if k_eff > 0 else ""
                    wf_parts.append(f"{short}:{ag['workers']}/{cap}{k_tag}")
                buf.write(f"  WORKFORCE  | " + "  ".join(wf_parts) + "\n")
            # FARMS compact summary
            farmer_snaps = [
                ag for ag in tl.get("agents", [])
                if ag.get("agent_type") == "farmer" and not ag.get("bankrupt")
            ]
            if farmer_snaps:
                fm_parts = [
                    f"{ag['name'].split()[0][:8]}:{ag.get('land',0)}f"
                    for ag in farmer_snaps
                ]
                buf.write(f"  FARMS      | " + "  ".join(fm_parts) + "\n")
            buf.write("\n")

            buf.write("  CASAS COMERCIALES\n")
            for ag in tl.get("agents", []):
                status  = " [BANKRUPT]" if ag.get("bankrupt") else ""
                inv_str = "  ".join(
                    f"{k}:{v:.0f}" for k, v in ag.get("inventory", {}).items()
                ) or "empty"
                cap     = ag.get("worker_cap", ag["workers"])
                wk_str  = f"{ag['workers']}/{cap}" if cap != ag["workers"] else str(ag["workers"])
                # Compact extras: capital (K), land, merchant cargo
                extras = []
                k_val = ag.get("capital", 0.0)
                if k_val and k_val > 0:
                    k_eff = 1.0 + k_val / config.CAPITAL_SCALE
                    extras.append(f"K={k_val:.0f}PoE(×{k_eff:.2f})")
                land_val = ag.get("land", 0)
                if land_val:
                    extras.append(f"tierra={land_val}f")
                cargo_cnt = ag.get("cargo_count", 0)
                cargo_val = ag.get("cargo_value", 0.0)
                if cargo_cnt:
                    extras.append(f"cargo={cargo_cnt}ship({cargo_val:.0f}PoE)")
                extras_str = "  " + "  ".join(extras) if extras else ""
                buf.write(f"    {ag['name']:<22}{status}\n")
                buf.write(
                    f"      gold={ag['gold']:.1f}PoE  "
                    f"workers={wk_str}  inv: {inv_str}{extras_str}\n"
                )
                for act in tl.get("agent_actions", {}).get(ag["name"], []):
                    buf.write(f"      -> {act}\n")
            buf.write("\n")

            if _trs:
                from collections import defaultdict as _dd2
                by_res2: dict = _dd2(list)
                for _tr in _trs:
                    by_res2[_tr["resource"]].append(_tr)
                _SHOW2 = [
                    "raw_cotton", "indigo", "dye", "thread",
                    "cloth", "luxury_cloth", "foreign_cloth",
                ]
                active2 = [r for r in _SHOW2 if r in by_res2]
                if active2:
                    buf.write("  TRADES (all markets)\n")
                    for res in active2:
                        for tr in by_res2[res]:
                            buf.write(
                                f"    {tr['seller']:<22} -> {tr['buyer']:<8} "
                                f"{tr['qty']:.1f}x{tr['resource']} "
                                f"@ {tr['price']:.2f}PoE\n"
                            )

        # Final report
        buf.write(f"\n{chr(9552)*w}\n")
        buf.write(f"  FINAL REPORT — after {self.turn} turns\n")
        buf.write(f"{chr(9552)*w}\n")

        all_agents = [a.snapshot() for a in self.agents]
        survivors  = sum(1 for a in all_agents if not a["bankrupt"])
        bankrupt   = sum(1 for a in all_agents if a["bankrupt"])
        buf.write(f"  Survivors: {survivors}  |  Bankruptcies: {bankrupt}\n\n")

        ranked = sorted(self.agents, key=lambda a: a.gold, reverse=True)
        buf.write("  RANKING (by gold)\n")
        for i, a in enumerate(ranked, 1):
            status  = "BANKRUPT" if a.bankrupt else ("no building" if isinstance(a, Casa) and not a.buildings else "active")
            peak    = max(a.gold_history)    if a.gold_history    else 0
            avg_rev = (
                sum(a.revenue_history) / len(a.revenue_history)
                if a.revenue_history else 0
            )
            cap    = getattr(a, "_capacity_top", a.workers)
            wk_str = f"{a.workers}/{cap}"
            buf.write(
                f"    {i}. {a.name:<22} {a.gold:>8.1f} PoE  [{status}]  "
                f"workers={wk_str}  peak={peak:.0f}  avg_rev/turn={avg_rev:.1f}\n"
            )

        # Labour Market summary
        buf.write("\n  LABOUR MARKET\n")
        labour_pool = getattr(self.town, "labour_pool", self.town.population)
        employed    = labour_pool - self.town.available_workers()
        util_pct    = employed / max(1, labour_pool) * 100
        buf.write(f"    Pool: {labour_pool}  |  Employed: {employed} / {labour_pool} ({util_pct:.1f}%)\n\n")
        for a in self.agents:
            max_cap = getattr(a, "_capacity_top", None)
            if a.bankrupt:
                tag = "[BANKRUPT]"
            elif max_cap is None:
                tag = ""
            else:
                tag = "AT MAX" if max_cap >= config.MAX_ABSOLUTE_WORKERS else ""
            cap_str = str(max_cap) if max_cap is not None else "—"
            capital = getattr(a, "capital", None)
            k_str   = f"  capital={capital:.0f}PoE(×{1.0+capital/config.CAPITAL_SCALE:.2f})" if capital else ""
            land    = getattr(a, "land", None)
            l_str   = f"  land={land}f" if land is not None and land > 0 else ""
            buf.write(f"    {a.name:<22}  workers={a.workers}  cap={cap_str}  {tag}{k_str}{l_str}\n")

        buf.write("\n  MARKET PRICES (final)\n")
        for r, p in self.market.price_snapshot().items():
            base  = BASE_PRICES[r]
            delta = ((p - base) / base) * 100
            buf.write(f"    {r:<15} {p:.2f} PoE  (base {base:.2f}, {delta:+.1f}%)\n")

        gov = self.governor.snapshot()
        buf.write(
            f"\n  GOVERNOR  | tax={gov['tax_rate']}  "
            f"treasury={gov.get('treasury',0):.0f}PoE  "
            f"gini={gov['gini']}  "
            f"equality={gov['equality']}\n"
        )
        buf.write(f"  Crown tax revenue total: {self.town.tax_collected:.1f} PoE\n")
        buf.write(
            f"  Tesorería final: {gov['treasury']:.1f} PoE  "
            f"(guardias {gov.get('guards_effectiveness', 0):.0%}  "
            f"patrullas {gov.get('patrols_effectiveness', 0):.0%}  "
            f"sanidad {gov.get('sanitation_effectiveness', 0):.0%})\n"
        )
        convent = _censos.report_lines(self.log)             # the convent's book (censos.py); nothing with censos off
        if convent:
            buf.write("\n" + "\n".join(convent) + "\n")
        buf.write(f"{chr(9552) * w}\n")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(buf.getvalue())
        print(f"  Log exported -> {path}")

    # ------------------------------------------------------------------
    # Helpers: terminal pretty-print  (used by run())
    # ------------------------------------------------------------------

    def _print_header(self, turns: int) -> None:
        w = 70
        print(f"\n{'═' * w}")
        print("  CARTAGENA — Clothing Industry Simulation")
        print(f"  Agents: {len(self.agents)}  │  Turns: {turns}")
        print("═" * w)
        for a in self.agents:
            print(
                f"  {a.name:<22} ({a.profile.archetype:<22})  "
                f"α={a.profile.alpha:.2f}  β={a.profile.beta:.2f}  "
                f"gold={a.gold:.0f}PoE"
            )
        print(f"{'═' * w}\n")

    def _print_turn(self, snapshot: dict) -> None:
        w = 70
        print(f"{'─' * w}")
        t = snapshot.get("turn", "?")
        print(f"  TURN {t:>3}  │  Cartagena de Indias, Anno Domini")

        for ev in snapshot.get("events", []):
            tag = (
                "  ⚠  " if ev["name"] == "BANKRUPTCY"
                else "  ♔  " if ev["name"].startswith("CROWN")
                else "  ★  "
            )
            print(f"{tag}{ev['name']:<22}  {ev['description']}")

        mkt      = snapshot.get("market", {})
        all_trades = mkt.get("trades", [])

        def _vol(res):
            return sum(t["qty"] for t in all_trades if t["resource"] == res)

        def _pct2(price, base):
            if base > 0:
                return f"{(price / base - 1) * 100:+.0f}%"
            return ""

        from c1600.sim.resources import TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN, GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN, INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN, IRON_CHAIN
        chains = [
            TEXTILES_CHAIN, SPIRITS_CHAIN,
            TOBACCO_CHAIN,  CACAO_CHAIN,
            GRAIN_CHAIN,    MEAT_CHAIN,
            FISH_CHAIN,     INDIGO_CHAIN,
            QUINA_CHAIN,    GOLD_CHAIN,
            IRON_CHAIN,
        ]
        goods = []
        for ch in chains:
            for attr in ("raw", "intermediate", "finished"):
                g = getattr(ch, attr, None)
                if g and g not in goods:
                    goods.append(g)

        print("  MERCADO PRICES (PoE)")
        price_lines = []
        for g in goods:
            p    = mkt.get(g, BASE_PRICES.get(g, 0))
            base = BASE_PRICES.get(g, 0)
            pct  = _pct2(p, base)
            price_lines.append(f"    {g:8s}={p:.2f}  {pct}")
        print("  ".join(price_lines))

        print("  MERCADO VOLUMES (units/turn)")
        vol_lines = []
        for g in goods:
            v = _vol(g)
            if v > 0:
                vol_lines.append(f"    {g:8s}:{v:.1f}")
        if vol_lines:
            print("  ".join(vol_lines))

        gov = snapshot.get("governor", {})
        print(
            f"  CROWN  │ tax={gov.get('tax_rate', '?')}  "
            f"gini={gov.get('gini', '—')}  "
            f"equality={gov.get('equality', '—')}  "
            f"tesoro={gov.get('treasury', 0):.0f}PoE  "
            f"guardias={gov.get('guards_spend', 0):.0f}("
            f"{gov.get('guards_effectiveness', 0):.0%})  "
            f"patrullas={gov.get('patrols_spend', 0):.0f}("
            f"{gov.get('patrols_effectiveness', 0):.0%})  "
            f"sanidad={gov.get('sanitation_spend', 0):.0f}("
            f"{gov.get('sanitation_effectiveness', 0):.0%})  "
            f"vivienda={gov.get('housing_spend', 0):.0f}"
            f"(fondo={gov.get('housing_build_fund', 0):.0f})"
            f"(fondo={gov.get('housing_build_fund', 0):.0f})"
        )

        town = snapshot.get("town", {})
        labour_pool = town.get("labour_pool", 0)
        avail       = town.get("available_workers", 0)
        employed    = labour_pool - avail
        util_pct    = employed / max(1, labour_pool) * 100
        grain    = town.get("endowment", {}).get("grain", 0)
        livestock = town.get("endowment", {}).get("livestock", 0)
        fish     = town.get("endowment", {}).get("fresh_fish", 0)
        print(
            f"  CIUDAD │ pop={town.get('population', '?')}  "
            f"housing={town.get('housing_capacity', '?')}/{town.get('population', '?')} "
            f"({town.get('happiness_overall', town.get('happiness', 0)) * 100:.0f}%)  "
            f"cont={town.get('happiness', 0):.3f}"
        )

        agents = snapshot.get("agents", [])
        solvent  = [a for a in agents if not a.get("bankrupt")]
        bankrupt = [a for a in agents if     a.get("bankrupt")]
        print(
            f"  AGENTS │ {len(solvent)} activos  {len(bankrupt)} quebrados"
        )
        for ag in agents[:6]:
            status = (
                "BANKRUPT" if ag.get("bankrupt")
                else f"gold={ag.get('gold', 0):.0f}"
            )
            print(f"    {ag['name']:<28}  {status}")
        if len(agents) > 6:
            print(f"    … ({len(agents) - 6} más agentes no mostrados)")
        print()
