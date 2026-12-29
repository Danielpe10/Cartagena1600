# -*- coding: utf-8 -*-
"""
c1600/sim/config.py  --  Cartagena | Global Configuration
=======================================================
ALL magic numbers live here. Nothing else in the codebase
should contain a bare numeric literal that affects simulation
behaviour — import from here instead.

Sections
--------
  ECONOMY       price floors, tax rates (tiered alcabala), starting gold
  MARKET        price clamping, nudge sensitivity
  TOWN          population, labour fraction, endowment caps
  DEMAND        elasticity constants per good
  PRODUCTION    worker upkeep
  CAPITAL       looms, equipment efficiency
  AGRICULTURE   rainfall, land, harvest constants (CottonFarmer)
  MERCHANT      crew wages, office overhead, cargo insurance
  AGENTS        STM size, hiring sustainability horizon
  GOVERNOR      health-check thresholds, treasury, spending
  SIMULATION    default turns, random seed
"""

# ---------------------------------------------------------------------------
# ECONOMY
# ---------------------------------------------------------------------------

# ── Alcabala (Spanish colonial sales tax) ──────────────────────────────────
# Three-tier system matching historical 
#   Ordinaria  — resident merchants (Weavers, Mills)
#   Viento     — travelling / foreign merchants
#   Exempt     — first sale of agricultural produce (CottonFarmer)
ALCABALA_RATE:              float = 0.04   # backwards-compat alias → ordinaria
ALCABALA_ORDINARIA:         float = 0.04
ALCABALA_VIENTO:            float = 0.06   # foreign traders pay more
ALCABALA_EXEMPT_FIRST_SALE: bool  = True   # CottonFarmer's harvest sale is tax-free

# ── Per-product arancel overrides (Feature 12.1 / F1.1) ───────────────────
# Static default table.  These apply when the player has NOT set an explicit
# per-good override in PlayerDirectives.alcabala_rates.
# Purpose: the Governor can favour certain chains (lower rate = more activity)
# or extract more revenue from luxury goods (higher rate).
#
# Empty dict → identical to pre-12.1 behaviour: agent-type rules apply.
#
# F1.1 — PlayerDirectives.alcabala_rates is the runtime player-facing dict
# that takes precedence over PRODUCT_ALCABALA.  ALCABALA_BY_GOOD is an empty
# default alias for that runtime dict (config layer only; actual runtime state
# lives in trade_policy.PlayerDirectives and market._player_alcabala_rates).
PRODUCT_ALCABALA: dict = {
    # Staples — exempt; géneros de primera necesidad (historical 1600 practice)
    "grain":         0.00,
    "maize":         0.00,   # E80: the poor's staple, exempt as the others
    "cassava":       0.00,   # E80, S3: yuca and casabe, the poor's bread, exempt as wheat bread
    "casabe":        0.00,
    "bread":         0.00,
    "flour":         0.00,
    # Domestic manufactures — slight subsidy vs ordinaria (0.04)
    "cloth":         0.03,
    "clothing":      0.04,
    "cured_meat":    0.03,
    "salted_fish":   0.03,
    # Export cash crops (raw) — modest levy
    "tobacco_leaf":  0.06,
    "raw_cotton":    0.02,
    "sugar_cane":    0.02,
    # Luxury / sin goods — surcharge above ordinaria (F1.1 defaults)
    "rum":           0.08,
    "cigars":        0.06,
    "chocolate":     0.06,
    # Gold — light levy to encourage legal trade vs contraband
    "gold_dust":     0.02,
    "gold_bar":      0.02,
    "gold_coin":     0.02,
}

# F1.1 — Runtime-override alias (empty = PRODUCT_ALCABALA static defaults win).
# The actual runtime state is PlayerDirectives.alcabala_rates.
ALCABALA_BY_GOOD: dict = {}

# Starting gold range for each company (pieces of eight, PoE).
# Reform A1: Finisher/processor agents need more working capital to survive
# input purchase cycles before revenue arrives.  Primary producers (farmers)
# keep their own FARMER_GOLD_MIN/MAX; this range applies to stage="finisher"
# and stage="processor" Casas spawned by the engine.
STARTING_GOLD_MIN: float = 1000.0   # was 650.0
STARTING_GOLD_MAX: float = 1600.0   # was 1000.0

# Bankruptcy threshold — negative allows brief debt before collapse.
# Reform A1: Wider runway for processors caught in input-price squeezes.
BANKRUPTCY_THRESHOLD: float = -150.0    # was -100.0

# Bankruptcy recovery — Reform B1
# A bankrupt agent whose gold climbs back above this level is eligible
# to reactivate at a fraction of its pre-bankruptcy peak capacity.
BANKRUPTCY_RECOVERY_THRESHOLD: float  = 50.0   # PoE needed to clear bankrupt flag
BANKRUPTCY_RECOVERY_WORKERS_PCT: float = 0.30  # restart at 30 % of peak workers
BANKRUPTCY_RECOVERY_COOLDOWN: int      = 5     # min turns between re-activations

# ---------------------------------------------------------------------------
# IMPORT GOODS
# ---------------------------------------------------------------------------
IMPORT_MARKUP_FACTOR: float = 2.2   # was 1.5 — costlier imports protect local producers
IMPORT_FREQUENCY_TURNS: int = 10
IMPORT_SHIPMENT_SIZE: int = 3

# ── Merchant-driven imports (F9) ───────────────────────────────────────────
# Merchants (trade-licensed Casas / Bodegas) evaluate import spread each turn
# and order goods from foreign ports when profitable.  Mirrors the export
# mechanic but inverse: buy abroad cheap, sell locally at markup.
#
# Spread signal: (local_price − import_sell_price) / import_sell_price
#   import_sell_price = FOB × IMPORT_MARKUP_FACTOR × (1 + tariff)
#   Only import if spread > MERCHANT_IMPORT_MIN_SPREAD
#   Self-regulating: locally produced goods have negative spreads → no import
#
# Economics per unit:
#   Merchant pays:  FOB × MERCHANT_IMPORT_COST_FACTOR    (upfront, foreign supplier)
#   Town pays:      FOB × IMPORT_MARKUP_FACTOR × (1+tariff)
#   Governor gets:  FOB × IMPORT_MARKUP_FACTOR × tariff  (almojarifazgo)
#   Merchant earns: FOB × (IMPORT_MARKUP_FACTOR − IMPORT_COST_FACTOR)  (arbitrage profit)
MERCHANT_IMPORT_COST_FACTOR: float = 1.1   # merchant pays FOB × 1.1 to foreign supplier
MERCHANT_IMPORT_MIN_SPREAD:  float = 0.35  # was 0.10 — imports only when local price 35%+ above import price
MERCHANT_IMPORT_MAX_QTY:     float = 7.0   # was 15.0 — smaller shipments; local producers fill gaps first
MERCHANT_IMPORT_MIN_GOLD:    float = 80.0  # min importer gold to place an order
IMPORT_TRAVEL_TURNS:         int   = 4     # was 2 — slower transit gives local industry time to respond
FOB_PRICES: dict = {
    'raw_cotton': 1.4, 'cloth': 9.8, 'clothing': 28.0, 'sugar_cane': 1.05,
    'molasses': 7.0, 'rum': 19.6, 'tobacco_leaf': 1.54, 'cured_tobacco': 9.1,
    'cigars': 26.6, 'cacao_beans': 2.1, 'cacao_paste': 9.1, 'chocolate': 35.0,
    'grain': 0.7, 'flour': 3.5, 'bread': 9.8, 'livestock': 3.5, 'cured_meat': 4.9,
    'sausages': 9.8, 'fresh_fish': 1.75, 'salted_fish': 4.2, 'smoked_fish': 10.5,
    'raw_indigo': 2.45, 'indigo_cake': 11.2, 'indigo_dye': 29.4, 'quinine_bark': 3.5,
    'dried_quina': 11.2, 'quina_extract': 28.0, 'gold_dust': 56.0, 'gold_bar': 122.5,
    'gold_coin': 140.0, 'iron_ore': 5.6, 'iron_ingots': 18.2, 'tools': 28.0,
    'fine_linen': 42.0, 'wine_cask': 35.0, 'paper_bundle': 21.0
}

# ---------------------------------------------------------------------------
# MARKET
# ---------------------------------------------------------------------------

PRICE_FLOOR_MULT:          float = 0.30   # floor  = base × 0.30

# Per-resource price ceiling overrides
PRICE_CEIL_RAW_COTTON:     float = 2.00   # 2.00 × 2.00 = 4.00 PoE max
PRICE_CEIL_CLOTH:          float = 3.50   # 3.50 × 14.0 = 49.0 PoE — room for margins
PRICE_CEIL_CLOTHING:       float = 3.00   # 3.00 × 40.0 = 120 PoE — luxury ceiling
PRICE_CEIL_SUGAR_CANE:     float = 2.00   # same ratio as cotton
PRICE_CEIL_MOLASSES:       float = 2.80   # 2.80 × 10.0 = 28.0 PoE
PRICE_CEIL_RUM:            float = 3.20   # 3.20 × 28.0 = 89.6 PoE — premium export
PRICE_CEIL_GRAIN:          float = 2.50
PRICE_CEIL_MAIZE:          float = 2.50   # as grain (E80)
PRICE_CEIL_CASSAVA:        float = 2.50   # as maize (E80, S3)
PRICE_CEIL_CASABE:         float = 2.50   # 2.50 × 6.0 = 15.0 PoE (E80, S3)
PRICE_CEIL_FLOUR:          float = 3.00   # 3.00 × 5.0  = 15.0 PoE
PRICE_CEIL_BREAD:          float = 3.50   # 3.50 × 14.0 = 49.0 PoE
PRICE_CEIL_LIVESTOCK:      float = 2.50
PRICE_CEIL_CURED_MEAT:     float = 2.80
PRICE_CEIL_SAUSAGES:       float = 3.20
PRICE_CEIL_FRESH_FISH:     float = 3.00
PRICE_CEIL_SALTED_FISH:    float = 2.80
PRICE_CEIL_SMOKED_FISH:      float = 3.00
PRICE_CEIL_WATER:            float = 3.30   # 3.30 × 1.0 = 3.3 PoE: the dry season; the carriers ask 3.0 then (agua.py, E76)
# ── Indigo chain price ceilings ───────────────────────────────────────────
PRICE_CEIL_RAW_INDIGO:       float = 2.50   # 2.50 × 3.5  =  8.75 PoE max
PRICE_CEIL_INDIGO_CAKE:      float = 2.20   # 2.20 × 16.0 = 35.2 PoE max
PRICE_CEIL_INDIGO_DYE:       float = 2.00   # 2.00 × 42.0 = 84.0 PoE max
# ── Quina chain price ceilings ────────────────────────────────────────────
PRICE_CEIL_QUININE_BARK:     float = 2.50   # 2.50 × 5.0  = 12.5 PoE max
PRICE_CEIL_DRIED_QUINA:      float = 2.50   # 2.50 × 16.0 = 40.0 PoE max
PRICE_CEIL_QUINA_EXTRACT:    float = 2.20   # 2.20 × 40.0 = 88.0 PoE max
# ── Gold chain price ceilings ─────────────────────────────────────────────
PRICE_CEIL_GOLD_DUST:        float = 1.40   # 1.40 × 80.0  = 112 PoE max
PRICE_CEIL_GOLD_BAR:         float = 1.30   # 1.30 × 175.0 = 227 PoE max
PRICE_CEIL_GOLD_COIN:        float = 1.20   # 1.20 × 200.0 = 240 PoE max (precious metal)
# ── Iron & Tools chain price ceilings ────────────────────────────────────
PRICE_CEIL_IRON_ORE:         float = 2.50   # 2.50 × 8.0   =  20.0 PoE max
PRICE_CEIL_IRON_INGOTS:      float = 2.20   # 2.20 × 26.0  =  57.2 PoE max
PRICE_CEIL_TOOLS:            float = 1.80   # 1.80 × 40.0  =  72.0 PoE max (capital good)
# NOTE: tobacco and cacao ceilings are set via CommodityChain.price_ceil_mult (= 2.00)
PRICE_CEIL_MULT:           float = 2.20   # default ceiling = base × 2.20
PRICE_NUDGE_SENSITIVITY:   float = 0.15
PRICE_NUDGE_CAP:           float = 0.15
PRICE_NUDGE_SENSITIVITY_FOOD:  float = 0.20
PRICE_NUDGE_FOOD_GOODS: frozenset = frozenset({
    'grain', 'maize', 'flour', 'bread', 'fresh_fish', 'salted_fish',
    'livestock', 'cured_meat', 'sausages', 'smoked_fish',
    'water',
})

# ── Two-Market Architecture ──────────────────────────────────────────────────
# WHOLESALE_GOODS: raw + intermediate goods traded between businesses (Mercado Mayor)
WHOLESALE_GOODS: frozenset = frozenset({
    # Raw materials
    'raw_cotton', 'grain', 'maize', 'cassava', 'timber_log', 'clay', 'piedra', 'livestock',
    'tobacco_leaf', 'cacao_beans', 'sugar_cane', 'fresh_fish',
    'raw_indigo', 'quinine_bark', 'iron_ore', 'gold_dust',
    # Intermediates
    'cloth', 'flour', 'cut_timber', 'fired_brick', 'cal', 'teja', 'molasses',
    'cured_meat', 'salted_fish', 'cured_tobacco', 'cacao_paste',
    'dried_quina', 'gold_bar', 'iron_ingots', 'indigo_cake',
    'tools', 'paper_bundle',
})

# RETAIL_GOODS: finished goods sold to city population (Plaza del Pueblo)
RETAIL_GOODS: frozenset = frozenset({
    'bread', 'casabe', 'clothing', 'rum', 'chocolate', 'cigars', 'fine_linen',
    'sausages', 'smoked_fish', 'quina_extract', 'gold_coin', 'wine_cask',
    'indigo_dye', 'tools', 'water',
})

# DUAL_GOODS: appear in BOTH markets — households buy these directly
DUAL_GOODS: frozenset = frozenset({
    'grain', 'maize', 'flour', 'fresh_fish', 'salted_fish', 'cut_timber', 'fired_brick',
})

# Wholesale alcabala discount (B2B trades taxed at half the normal consumer rate)
WHOLESALE_ALCABALA_MULT: float = 0.50

# ---------------------------------------------------------------------------
# TOWN
# ---------------------------------------------------------------------------

TOWN_POPULATION:            int   = 8_000
LABOUR_FRACTION:            float = 0.35
# Endowment regen: goods covered by frontier producers get a thin backstop only
# (2–4/turn). Goods with NO local frontier producer keep higher rates.
# This prevents the endowment from flooding the market and triggering
# the overstock guard → workers fired → no expansion spiral.
TOWN_COTTON_REGEN:          int   = 3     # frontier: Hacienda produces ~12/turn; backstop only
TOWN_CLOTH_REGEN:           int   = 1     # frontier: Taller de Tejer handles this
TOWN_SUGAR_REGEN:           int   = 3     # frontier: Cañaveral produces ~10/turn; backstop only
TOWN_MOLASSES_REGEN:        int   = 1     # frontier: Trapiche handles this
TOWN_TOBACCO_REGEN:         int   = 10    # NO frontier producer → keep full inflow
TOWN_CURED_TOBACCO_REGEN:   int   = 2     # NO frontier producer → keep buffer
TOWN_CACAO_REGEN:           int   = 8     # NO frontier producer → keep full inflow
TOWN_CACAO_PASTE_REGEN:     int   = 2     # NO frontier producer → keep buffer
TOWN_GRAIN_REGEN:           int   = 0     # no wheat from the countryside: it comes by sea (E80, S2; trigo.py). 4 before
TOWN_MAIZE_REGEN:           int   = 4     # E80: the Indian towns' maize, a backstop as grain's was
GOV_STIMULUS_MAIZE_MAX:     float = 50.0  # E80: the most maize the Governor's stimulus buys a turn (grain 25 and bread 12 before)

# ── The encomiendas (E80; c1600/systems/encomienda.py; docs/core/STAPLES_DESIGN.md §8) ──
# The towns round the city paid their tribute in maize to the Spaniards who held them (LORE_1586.md §7).
# Daniel, 2026-12-21: a few landed houses and the Crown hold them; a fixed tasa sized to the city of 1586,
# milpas fill the gap as it grows; the towns shrink with sickness and recover. The towns after Turbaco, the
# holders and the sizes are the builder's first guesses.
ENCOMIENDA_ON:          bool  = True
ENCOMIENDA_CROWN:       str   = "Corona"   # the holder of the Crown's towns
ENCOMIENDAS: tuple = (
    {"town": "Turbaco",  "holder": "Hacienda San Marcos", "people": 500},
    {"town": "Turbana",  "holder": "Rancho del Norte",    "people": 400},
    {"town": "Mahates",  "holder": "Cañaveral de Ríos",   "people": 350},
    {"town": "Bayunca",  "holder": ENCOMIENDA_CROWN,        "people": 250},
)
# The tasa, a turn per tributary, by good: maize, and part in casabe (S3; Daniel, 2026-12-21: "Yes, part in casabe").
# Maize was 0.20 alone, about the 1586 city's ask; 0.15 now, a quarter less, beside 0.01 casabe (0.06 at base).
ENCOMIENDA_TASA:        dict  = {"maize": 0.15, "casabe": 0.01}
# The towns' own goods brought to the city a turn per tributary, beyond the tasa (Daniel, 2026-12-21: "Towns also
# sell surplus"; maize 0.80 before S3, 1.0 a tributary in all, 0.70 now). Casabe at 6.0: the builder's first guess,
# meant as about half the poor's casabe; measured, the towns' own bring about a sixth of what the households buy,
# a third with the tribute's (QA, 2026-12-21).
ENCOMIENDA_SURPLUS:     dict  = {"maize": 0.55, "casabe": 0.02}
# Local staples the needs leave out where no house makes them and no Indian town brings them (the frontier aldea),
# and the good their share goes to there: {staple: instead} (Daniel, 2026-12-21: "Maize only where none is made";
# 2026-12-22: "To maize alone").
STAPLES_ONLY_WHERE_MADE: dict = {"casabe": "maize"}
ENCOMIENDA_TOWNS_SPEND: dict = {"poor": 0.5, "middle": 0.5}   # where the towns' takings go: a class's share is spent in the
                                        # city (its pay: hucksters and porters, pulperos); "campo": taken home, out of the city
ENCOMIENDA_DOCTRINA:    float = 2.0     # the doctrinero's stipend a turn for each town, from its holder
ENCOMIENDA_FEVER_LOSS:  float = 0.03    # share of a town's people lost each turn a fever is abroad
ENCOMIENDA_RECOVER:     float = 0.05    # share of what it lost that a town regains each turn: about 0.9 of its people at the fevers of a usual run
ENCOMIENDA_ASK_CUT:     float = 0.10    # a holder left with most of its tribute unsold asks this much under the market next turn
ENCOMIENDA_UNSOLD_SHARE: float = 0.5   # "most of it unsold": it sold less than this share of what it offered
ENCOMIENDA_ASK_TOWARD_MARKET: float = 0.5   # having sold, it asks base plus this share of the market's premium over base
ENCOMIENDA_MIN_LOT:     float = 0.5     # less of a good than this is not taken to market
# Maize farms may hold more fields than other farms: the milpas fill what the towns cannot (E80).
LAND_MAX_FIELDS_BY_GOOD: dict = {"maize": 88}

# ── Wheat by sea (E80, step S2; c1600/systems/trigo.py; docs/core/STAPLES_DESIGN.md §4, §7.1) ──
# Each fleet from Sevilla brings a standing order of grain and flour, sized to the town: so much a turn at
# the usual town (DEMAND_SCALE_POP), for SEA_WHEAT_TURNS turns, times the middle's and the high's people
# against their usual number. Sold to the households first. The amounts are the builder's first guess.
SEA_WHEAT_ON:        bool  = True
SEA_WHEAT_PER_TURN:  dict  = {"grain": 18, "flour": 5}   # sized to what sold: flour landed in 2026-12-21 runs mostly spoiled (QA), the mill makes it cheaper from grain;
# grain 25 until 2026-12-22 piled up in store (362 to 1,337 on average, up to 3,213, three seeds) and spoiled: Daniel, "Skip it,
# trim the grain" (the river not built: grain and flour were never out together). At 18, with Holy Week eating (E81), the
# grain store holds 200 to 300 and runs out on 22 to 46 of 180 turns
SEA_WHEAT_TURNS:     int   = 6       # about the gap between fleets: one a year (4 turns) in two of three years
SEA_WHEAT_MIN_LOT:   float = 0.01    # less than this in store is not offered
# What no farm here grows while SEA_WHEAT_ON (E80, S4): a house's FOUND and the player's BUILD refuse a farm
# of it (trigo.grown_here). The mill and the bakery stay: they work what the ships bring.
SEA_WHEAT_NOT_GROWN: tuple = ("grain",)
FARMER_COMMIT_TURNS_BY_GOOD: dict = {"maize": 2}   # a milpa is cut and burned in a season, not cleared over years
LAND_INVEST_THRESHOLD_BY_GOOD: dict = {"maize": 1.0}   # the tribute holds maize near base: a milpa grows while it sells at base
TOWN_FLOUR_REGEN:           int   = 0     # no flour from the countryside: it comes by sea (E80, S2; trigo.py). 1 before
TOWN_LIVESTOCK_REGEN:       int   = 2     # frontier: Rancho del Comienzo covers this
TOWN_CURED_MEAT_REGEN:      int   = 1     # frontier: Carnicería handles this
TOWN_FRESH_FISH_REGEN:      int   = 3     # frontier: Pesquera covers this; thin backstop
TOWN_SALTED_FISH_REGEN:     int   = 1     # frontier: Saladero handles this
# ── Indigo chain backstops (Magdalena inflow) ──────────────────────────────
TOWN_RAW_INDIGO_REGEN:      int   = 8     # Magdalena valley farms supply
TOWN_INDIGO_CAKE_REGEN:     int   = 2     # small processed-cake buffer
# ── Quina chain backstops (Magdalena inflow) ───────────────────────────────
TOWN_QUININE_BARK_REGEN:    int   = 6     # forest harvest, moderate flow
TOWN_DRIED_QUINA_REGEN:     int   = 2     # small dried-bark buffer
# ── Gold chain backstops (Magdalena inflow) ────────────────────────────────
TOWN_GOLD_DUST_REGEN:       int   = 3     # alluvial gold trickle from Chocó
TOWN_GOLD_BAR_REGEN:        int   = 1     # small smelted-bar buffer
# ── Iron & Tools chain backstops (Magdalena inflow + imports) ──────────────
TOWN_IRON_ORE_REGEN:        int   = 5     # Andean ore trickle via Magdalena
TOWN_IRON_INGOTS_REGEN:     int   = 2     # small smelted ingot buffer
TOWN_TOOLS_REGEN:           int   = 1     # minimal backstop — 1 tool set per turn
# ── Construction Materials backstops (Phase 1) ──────────────────────────────
TOWN_TIMBER_LOG_REGEN:      int   = 8     # riverside forests replenish quickly
TOWN_CUT_TIMBER_REGEN:      int   = 2     # small sawn-lumber buffer (aserradero backstop)
TOWN_CLAY_REGEN:            int   = 10    # abundant Magdalena floodplain clay
TOWN_FIRED_BRICK_REGEN:     int   = 2     # small kiln-brick buffer (horno backstop)
TOWN_PIEDRA_REGEN:          int   = 4     # coral stone landed from the islands (cantera backstop)
TOWN_CAL_REGEN:             int   = 2     # small lime buffer (calera backstop)
TOWN_TEJA_REGEN:            int   = 2     # small roof-tile buffer (tejar backstop)
TOWN_ENDOWMENT_CAP_TURNS:   int   = 6
TOWN_ENDOWMENT_START_TURNS: int   = 2

# ── Royal construction depot (engine step 0b) ───────────────────────────────
# Each turn the depot buys these goods from the houses that hold them (never a
# house's own input stock) at market price, paid from the treasury, into
# town.endowment, where the Governor's housing draws them. good → backstop regen.
# The depot holds at most regen × TOWN_ENDOWMENT_CAP_TURNS × TOWN_DEPOT_CAP_MULT
# units of a good, and spends at most TOWN_DEPOT_TREASURY_SHARE of the treasury
# in one turn (the treasury as it stands when the depot opens, shared by all lots).
TOWN_DEPOT_GOODS: dict = {
    "cut_timber":  TOWN_CUT_TIMBER_REGEN,
    "fired_brick": TOWN_FIRED_BRICK_REGEN,
    "piedra":      TOWN_PIEDRA_REGEN,
    "cal":         TOWN_CAL_REGEN,
    "teja":        TOWN_TEJA_REGEN,
}
TOWN_DEPOT_CAP_MULT:        int   = 3
# Stage 1.5 of the market: equal bids take turns at being first (market.rotate_ties).
# For these goods, the building materials a work takes unit by unit, equal bids
# also share an offer too small for all of them in proportion to what each asks
# (market.tie_share): with the 1586 start some 25 houses bid the same ceiling for
# cut_timber, and a player's work, posted last, got nothing and was abandoned.
MARKET_TIE_SHARE_GOODS: tuple = tuple(TOWN_DEPOT_GOODS)
TOWN_DEPOT_TREASURY_SHARE:  float = 0.05
DEMAND_SCALE_POP:           int   = 8_000
# Each good's usual demand at DEMAND_SCALE_POP. Since N6 (2026-12-21) the needs set what the town asks;
# these are read as the goods' baskets in contentment's log (Town.update_happiness: strata_demand), as the
# usual demand an abasto contract's duty is a share of (abasto.duty), and, for the goods of NEEDS_OTHER, as
# their demand.
BASE_CLOTHING_DEMAND:       int   = 20    # garments per turn at equilibrium
BASE_RUM_DEMAND:            int   = 18    # flagons of rum — raised (poor now included)
BASE_CIGARS_DEMAND:         int   = 8     # boxes of cigars per turn (luxury, price-elastic)
BASE_CHOCOLATE_DEMAND:      int   = 6     # chocolate tablets per turn (rarest luxury)
BASE_FINE_LINEN_DEMAND:       int   = 5
BASE_WINE_CASK_DEMAND:        int   = 8
BASE_PAPER_BUNDLE_DEMAND:   int   = 10

# ── Food chain demand — Stage 3 (finished goods) ──────────────────────────
BASE_BREAD_DEMAND:          int   = 40    # loaves of bread per turn (staple food)
BASE_SAUSAGES_DEMAND:       int   = 15    # sausages per turn
BASE_SMOKED_FISH_DEMAND:    int   = 18    # smoked fish per turn

# ── Food chain demand — Stage 2 (intermediates bought directly by town) ───
# Different socioeconomic classes consume different stages:
#   Poor households        → buy raw grain, grind at home; buy salted fish
#   Artisan/laborer class  → buy flour (skip grinding); buy cured meat
#   Wealthy households     → buy finished bread, sausages, smoked fish
# Town buys at ALL stages simultaneously, creating multi-tier demand that
# supports each level of the production chain independently.
BASE_CLOTH_DEMAND:          int   = 10    # raw cloth bought by poor to sew own clothes
BASE_FLOUR_DEMAND:          int   = 20    # flour — raised (poor now buy flour directly)
BASE_CURED_MEAT_DEMAND:     int   = 10    # cured meat bought direct from butchers
BASE_SALTED_FISH_DEMAND:    int   = 12    # salted fish — cheapest preserved protein

# ── Food chain demand — Stage 1 (raw goods bought directly by town) ───────
# Represents: home corn-grinding, live-animal markets, port fish stalls
BASE_GRAIN_DEMAND:          int   = 30    # grain for home cooking — raised (port city, large poor class)
BASE_LIVESTOCK_DEMAND:      int   = 4     # live animals for home slaughter
BASE_FRESH_FISH_DEMAND:     int   = 25    # fresh fish at port-side stalls — raised (Cartagena = port city)

# ── Water (agua.py; plan step 2, E43): every class drinks, at almost any price ──
BASE_WATER_DEMAND:          int   = 40    # units a turn for 8,000 people (a unit: ~200 people's week)
DEMAND_ELASTICITY_WATER:    float = -0.05 # people must drink: nearly none of it is given up when dear
WATER_DEMAND_FLOOR:         float = 0.60  # the least the town asks, as a share of its usual, however dear

# ---------------------------------------------------------------------------
# DEMAND AT AN OFFER'S PRICE
# ---------------------------------------------------------------------------
# How much less of a good the town buys at a dearer offer (Market._fill_consumer_demand, with
# DEMAND_AT_OFFER_PRICE): at an offer's price it wants D × (price / the price demand was reckoned at) ** e
# in all. A good not named takes DEMAND_ELASTICITY_DEFAULT. Until N6 (2026-12-21) these were each good's
# own DEMAND_ELASTICITY_<GOOD>, which also set how much the town asked; the values are the same (those of
# 2026-12-02, design doc §24). How much each class asks is the needs' (NEEDS, needs.py).
OFFER_ELASTICITY: dict = {
    "water":         DEMAND_ELASTICITY_WATER,
    "grain":         -0.10,   # very inelastic: people must eat
    "maize":         -0.10,   # E80: as grain
    "casabe":        -0.10,   # E80, S3: as maize
    "fresh_fish":    -0.20,
    "livestock":     -0.15,
    "bread":         -0.25,
    "salted_fish":   -0.20,
    "flour":         -0.15,
    "cured_meat":    -0.30,
    "sausages":      -0.80,
    "smoked_fish":   -0.70,
    "cloth":         -0.80,
    "clothing":      -1.10,
    "rum":           -1.00,
    "cigars":        -1.30,
    "chocolate":     -1.40,
    "fine_linen":    -1.50,
    "wine_cask":     -1.30,
    "paper_bundle":  -0.4,
    "indigo_dye":    -0.50,
    "quina_extract": -0.20,   # near-inelastic: a medicine
}
# ── Goods no need lists: their base demand at DEMAND_SCALE_POP (NEEDS_OTHER) ──
BASE_INDIGO_DYE_DEMAND:        int   = 3     # bolts dyed per turn (local artisans)
BASE_QUINA_EXTRACT_DEMAND:     int   = 4     # doses per turn (apothecaries + wealthy)

# ---------------------------------------------------------------------------
# STRATA DEMAND MATRIX
# ---------------------------------------------------------------------------
# Per-stratum base demand at DEMAND_SCALE_POP (8_000).
# These partition the total BASE_* demand across the strata that consume
# each good.  The strata proportions are:
#   Poor   60 % of population  — labourers, subsistence farmers (enslaved people are not modelled yet: S5)
#   Middle 30 % of population  — artisans, soldiers, minor clergy
#   High   10 % of population  — merchants, officials, large landowners
#
# For goods consumed by a single stratum the value equals 100 % of BASE_*.
# For shared goods (clothing, rum, smoked_fish) the values are weighted by
# population fraction × propensity-to-consume and must approximately sum to
# the corresponding BASE_* constant so that total market demand is unchanged.
#
# Town.update_happiness() reads each row as that class's share of a good and scales the
# rows of a good so they sum to its BASE_* demand (E20, ruled 2026-12-04): the rows below
# sum to more (bread 67 against 40), and each class is scored against its scaled basket.
STRATA_BASE_DEMAND: dict = {
    # Cumulative baskets (each stratum includes goods from all lower strata).
    # Quantities are scaled for that stratum's share of population at DEMAND_SCALE_POP.
    # Inherited goods use per-capita rates proportional to stratum size.
    #
    # ── POBRES (60 % pop) ─────────────────────────────────────────────────
    "poor": {
        "grain":       30,   # staple carb — raised (port city, large labour class)
        "fresh_fish":  25,   # cheap protein — raised (Cartagena is a port city!)
        "salted_fish": 12,   # preserved protein
        "bread":       40,   # primary baked good
        "cloth":        8,   # buy raw fabric to sew own clothes (vs. unaffordable clothing)
        "flour":        8,   # home grinding / arepas — poor buy flour directly
        "rum":          5,   # cheap cane spirit — labourer analgesic
        "clothing":    13,   # ~65 % of total 20 clothing units (when affordable)
        "water":       24,   # every class drinks the same per head: 60 % of the 40 (agua.py, WATER_ON)
    },
    # ── MEDIOS (30 % pop) ─────────────────────────────────────────────────
    # Inherits all poor goods at 30/60 = 0.5× per-capita rate, plus own exclusives.
    "middle": {
        # inherited from poor (0.5× of poor values, rounded)
        "grain":       15,
        "fresh_fish":  12,
        "salted_fish":  6,
        "bread":       20,
        "cloth":        4,   # middle still buys some cloth
        "flour":       12,   # home-baking households (own demand + inherited)
        "rum":          7,   # ~55 % of expanded rum market
        "clothing":     7,   # also middle's share of total clothing market
        # middle exclusives
        "cured_meat":   10,  # artisan diet staple
        "sausages":     15,  # processed meat
        "smoked_fish":  11,  # ~60 % of 18 total smoked fish
        "water":        12,  # 30 % of the 40
    },
    # ── ÉLITE (10 % pop) ──────────────────────────────────────────────────
    # Inherits all middle goods at 10/30 ≈ 0.33× per-capita rate, plus own exclusives.
    "high": {
        # inherited from poor (0.17× of poor values, rounded)
        "grain":        5,
        "fresh_fish":   4,
        "salted_fish":  2,
        "bread":        7,
        "cloth":        1,
        "flour":        4,
        "rum":          5,   # ~45 % of expanded rum market
        "clothing":     2,
        # inherited from middle (0.33× of middle exclusive values, rounded)
        "cured_meat":   3,
        "sausages":     5,
        "smoked_fish":  7,   # ~40 % of 18 total smoked fish
        # high exclusives
        "chocolate":    6,   # rarest luxury
        "cigars":       8,   # elite luxury
        "fine_linen":   5,   # European import
        "wine_cask":    8,   # Spanish wine
        "water":        4,   # 10 % of the 40
    },
}

DEMAND_ELASTICITY_DEFAULT: float = -0.35
# Buyers judge each offer by its own price (design doc section 24). False = the old rule: the quantity
# wanted is set from last turn's average price, then filled cheapest-first at whatever each seller asks.
DEMAND_AT_OFFER_PRICE:     bool  = True
DEMAND_OFFER_ELASTICITY_MULT: float = 1.0   # scales every good's elasticity when judging an offer

# ── The Crown buys gold ─────────────────────────────────────────────────────
# Gold has one buyer: Spain. After the market clears, the Crown buys smelted
# gold still held by solvent houses, cheapest sellers first, up to a budget
# per turn. The money enters from CORONA (ledger.py). Households never buy
# gold; the mint (later eras) bids for bars in the market before the Crown.
# Price is a multiple of the base price. The royal fifth is not modelled.
# Dust too, since ruling E65 (2026-12-21): a mine's dust left unsold goes to the
# Crown (the royal box and its foundry), after bars and coin, from the same budget,
# at four fifths of its base price (the royal fifth kept). Before it the mint was
# the dust's one steady buyer (merchants took a few dozen units in 200 turns), and
# the mine paid three quarters of its outgoings to hold it.
CROWN_BUYS: dict = {"gold_bar": 1.0, "gold_coin": 1.0, "gold_dust": 0.8}
# The licence a seller needs, by good (default "industry": the smelter and the mint).
CROWN_BUYS_LICENCE: dict = {"gold_dust": "farm"}
CROWN_GOLD_BUDGET_PER_TURN: float = 500.0   # PoE; keeps gold from dwarfing other exports (~800/turn)

# ── Needs satisfied by goods (ruling E40, docs/core/NEEDS_DESIGN.md) ──
# Each class asks for needs: each need's value is split among its goods by how cheap each is against
# its base price (c1600/systems/needs.py), and the market sells those goods to the class from its purse.
# A dear or missing good loses its part of the need to the others (needs.spill). The town's demand since
# N6 (2026-12-21): the old tables (each good's own demand, the classes' kitchens STRATA_DIRECT_DEMAND, the
# era stand-ins ERA_STANDIN_DEMAND, the substitution chain SUBSTITUTES) and the switch NEEDS_DEMAND are gone.
# The order the market fills the goods in: the staples first, so a purse spent on cloth does not leave
# bread unbought (water first while WATER_ON). Then, in an era without rum or cigars, the goods that stood in
# for them (NEEDS_FILL_STANDINS: {missing good: the good after the list}, in this order, when the era has it);
# then any other good, in name order. This is the old demand table's order to the letter (N6, E78; Daniel,
# 2026-12-21: "keep the old order"): in 1586 and 1600 molasses then cured tobacco, in 1650, 1780 and the
# blended roster cured tobacco then molasses (by name). A fixed order moved the default roster (QA, round 1).
NEEDS_FILL_ORDER: tuple = (
    "water", "maize", "casabe", "grain", "fresh_fish", "livestock", "bread", "salted_fish", "flour", "cured_meat",
    "sausages", "smoked_fish", "cloth", "clothing", "rum", "cigars", "chocolate", "fine_linen",
    "wine_cask", "paper_bundle", "indigo_dye", "quina_extract",
)
NEEDS_FILL_STANDINS: dict = {"rum": "molasses", "cigars": "cured_tobacco"}
# The goods none of a class's needs lists, asked as before N6 (Daniel, 2026-12-21: "a small table of their
# own"): {good: base at DEMAND_SCALE_POP, offer elasticity, and a class whose savings raise it (the share of
# its cap it holds times the rate)}. The town's demand for one is shared among the classes by class_shares;
# a class keeps its part only where no need of it lists the good: the high class's cloth (it has no simple
# clothing), and dyes and quina in the eras that have them (1780 on).
NEEDS_OTHER: dict = {
    "cloth":         {"base": BASE_CLOTH_DEMAND, "elasticity": -0.80},
    "indigo_dye":    {"base": BASE_INDIGO_DYE_DEMAND, "elasticity": -0.50},
    "quina_extract": {"base": BASE_QUINA_EXTRACT_DEMAND, "elasticity": -0.20, "boost": ("high", 0.40)},
}
# need: its goods and their weights, and the need's price elasticity. The order is the order a
# class buys in. A good may meet two needs. The elasticities are the value-weighted mean of the
# goods' own (then DEMAND_ELASTICITY_<GOOD>, now OFFER_ELASTICITY) in the basket of 2026-12-10 (Daniel, 2026-12-10: "nearer its goods'");
# the draft's were -0.2, -0.8, -0.3, -1.2, -0.6, -1.3, -0.8, -1.5.
# The weights are not read when buying: a class starts from the mix it buys today (NEEDS_MIX), which
# already holds what each good is worth to it. They are for N3 (how much of a need a good meets).
NEEDS: dict = {
    "water":           {"goods": {"water": 1.0}, "elasticity": DEMAND_ELASTICITY_WATER},   # first: people must drink (agua.py)
    "basic_food":      {"goods": {"maize": 1.0, "casabe": 1.0, "grain": 1.0, "flour": 1.0, "bread": 0.9, "fresh_fish": 1.0, "salted_fish": 1.0,
                                  "cured_meat": 0.8, "livestock": 0.8}, "elasticity": -0.20},
    "good_food":       {"goods": {"bread": 1.0, "smoked_fish": 1.0, "sausages": 1.0, "cured_meat": 1.0}, "elasticity": -0.65},
    "simple_clothing": {"goods": {"cloth": 1.0, "clothing": 0.8}, "elasticity": -1.05},
    "fine_clothing":   {"goods": {"clothing": 1.0, "fine_linen": 1.0}, "elasticity": -1.25},
    "drink":           {"goods": {"molasses": 1.0, "rum": 1.0, "wine_cask": 0.6}, "elasticity": -0.80},
    "fine_drink":      {"goods": {"wine_cask": 1.0, "chocolate": 1.0}, "elasticity": -1.35},
    "tobacco":         {"goods": {"cured_tobacco": 1.0, "cigars": 1.0}, "elasticity": -0.35},
    "fine_goods":      {"goods": {"paper_bundle": 1.0, "chocolate": 0.5, "fine_linen": 0.5}, "elasticity": -0.95},
}
# Goods of the table no need asks for. Empty since N2 (Daniel, 2026-12-10: paper and livestock
# are back; both are bought today).
NEEDS_LEFT_OUT: tuple = ()
# class: need: value at base prices a turn, for the class at its usual size (its share of
# DEMAND_SCALE_POP). Calibrated on what each class asks for today at base prices in the 1600 era
# (tools/needs_calibrate.py prints this table and NEEDS_MIX; tests/core/test_needs.py holds them).
NEEDS_AMOUNT: dict = {
    "poor":   {"water": 24.0, "basic_food": 601.0, "simple_clothing": 558.9, "drink": 120.0, "tobacco": 49.9},
    "middle": {"water": 12.0, "basic_food": 262.8, "good_food": 433.0, "simple_clothing": 170.3, "fine_clothing": 127.3, "drink": 72.0, "tobacco": 93.6},
    "high":   {"water": 4.0, "basic_food": 76.7, "good_food": 194.8, "fine_clothing": 222.7, "drink": 216.0, "fine_drink": 350.0, "tobacco": 62.4, "fine_goods": 600.0},
}
# class: need: good: its share of the need's value at base prices, with every good on sale: the mix
# the class buys today. A good of the need that the class's row does not name (a good of a later
# era: rum, cigars) starts from the mean share of the goods it does name; a share of 0 stays 0.
NEEDS_MIX: dict = {
    "poor": {
        "water": {"water": 1.0},
        # E80: wheat (grain, bread, flour: 0.078 + 0.556 + 0.055 before) is the better tables' food; the poor eat maize,
        # and casabe for a third of it (S3; Daniel, 2026-12-21: "A third of the starch"; maize 0.81 alone before).
        "basic_food": {"maize": 0.54, "casabe": 0.27, "grain": 0.0, "fresh_fish": 0.042, "livestock": 0.011, "bread": 0.0, "salted_fish": 0.137, "flour": 0.0, "cured_meat": 0.0},
        "simple_clothing": {"cloth": 0.154, "clothing": 0.846},
        "drink": {"wine_cask": 0.0, "molasses": 1.0},
        "tobacco": {"cured_tobacco": 1.0},
    },
    "middle": {
        "water": {"water": 1.0},
        "basic_food": {"maize": 0.13, "casabe": 0.07, "grain": 0.034, "fresh_fish": 0.104, "livestock": 0.0, "bread": 0.318, "salted_fish": 0.137, "flour": 0.304, "cured_meat": 0.102},   # maize: E80, a first guess; casabe a third of it (S3)
        "good_food": {"bread": 0.193, "cured_meat": 0.062, "sausages": 0.364, "smoked_fish": 0.381},
        "simple_clothing": {"cloth": 0.253, "clothing": 0.747},
        "fine_clothing": {"clothing": 1.0, "fine_linen": 0.0},
        "drink": {"wine_cask": 0.0, "molasses": 1.0},
        "tobacco": {"cured_tobacco": 1.0},
    },
    "high": {
        "water": {"water": 1.0},
        "basic_food": {"maize": 0.03, "casabe": 0.02, "grain": 0.039, "fresh_fish": 0.08, "livestock": 0.0, "bread": 0.381, "salted_fish": 0.125, "flour": 0.269, "cured_meat": 0.105},   # maize: E80, a first guess; casabe a third of it (S3)
        "good_food": {"bread": 0.15, "cured_meat": 0.041, "sausages": 0.269, "smoked_fish": 0.539},
        "fine_clothing": {"clothing": 0.327, "fine_linen": 0.673},
        "drink": {"wine_cask": 0.926, "molasses": 0.074},
        "fine_drink": {"chocolate": 0.429, "wine_cask": 0.571},
        "tobacco": {"cured_tobacco": 1.0},
        "fine_goods": {"chocolate": 0.25, "fine_linen": 0.25, "paper_bundle": 0.5},
    },
}
# How steeply a need's split follows price: a good's share is its share of NEEDS_MIX times
# (price / base) ** -NEEDS_SPLIT_POWER, then all shares are brought back to 1. 0: the mix never moves.
NEEDS_SPLIT_POWER: float = 2.0
# A good the class could not get loses part of its share the next turn: its share is also multiplied
# by how much of what was asked of it was bought, smoothed over turns (NEEDS_AVAIL_SMOOTH of the new
# turn's figure) and never below NEEDS_AVAIL_FLOOR, so a good that comes back is asked for again.
NEEDS_AVAIL_SMOOTH: float = 0.5
NEEDS_AVAIL_FLOOR:  float = 0.25
# Of the value a class went short of in a need, the share it then asks of the need's other goods the
# same turn (Market._fill_consumer_demand; the old chain's SUBST_AVAIL_SHARE was the same figure).
NEEDS_SPILL_SHARE: float = 0.80
# The least a need asks, as a share of its amount, however dear it is (today's staples: 0.15 to 0.30).
NEEDS_FLOOR: dict = {"basic_food": 0.30, "water": WATER_DEMAND_FLOOR}
# Step N3 (docs/core/NEEDS_DESIGN.md §4, steps 4 and 5). With the needs buying, contentment reads
# needs, not goods: each class's needs met by value against what it asks at base prices for its
# people (NEEDS_AMOUNT), each good counted by its weight in the need (config.NEEDS), so that the
# class's usual mix bought in full meets the need whole (needs.met). A dear or short good lowers
# the need met by the share of the need it carried: a shortage of the good most of the food came
# from bites hardest (Victoria 3, 1.8). The needs weigh in a class's contentment by
# NEEDS_CONTENT_WEIGHT; basic food and water most. First figures.
NEEDS_CONTENT_WEIGHT: dict = {"water": 3.0, "basic_food": 3.0, "simple_clothing": 1.5, "good_food": 1.0,
                              "fine_clothing": 1.0, "drink": 1.0, "fine_drink": 0.75, "tobacco": 0.75,
                              "fine_goods": 0.75}
# Growth and leaving read the basic needs (Daniel, 2026-12-10, NEEDS_DESIGN §7, answers 3 and 4): the
# town grows while the basic needs are met, by people, over NEEDS_GROWTH_MET (and there is housing);
# people leave after two turns of basic food met under NEEDS_LEAVE_MET, and a town that hungry does not
# grow. Luxuries feed contentment only. Both read the same rolling average as contentment
# (HAPPINESS_ROLL_TURNS), starting from a town fed. First figures.
# Water is a basic need (Daniel, 2026-12-21, E75: "yes very much needed"); a need with no good in the
# era or roster (water with WATER_ON off) is left out of the reckoning.
NEEDS_BASIC: tuple = ("water", "basic_food", "simple_clothing")
NEEDS_GROWTH_MET: float = 0.65     # the bar contentment has today (GROWTH_HAPPINESS_THRESHOLD)
NEEDS_LEAVE_MET:  float = 0.40
# Step N4 (NEEDS_DESIGN.md §4 step 1; Daniel, 2026-12-10, answer 2: "a class with money asks for more").
# A class keeps a reserve: NEEDS_WEALTH_COVER turns of its residents' usual spending (NEEDS_AMOUNT at their
# headcount, at base prices), or the money promotion to the class above reads, whichever is more
# (needs.reserve). Holding more, its residents ask more of each need that is not basic: by (money /
# reserve) ** NEEDS_WEALTH_POWER, at most NEEDS_WEALTH_MAX. Upward only: a class short of money asks what
# it asks today, and its purse decides what it gets. The fleet's people ask what they ask. First figures.
NEEDS_WEALTH_COVER: float = 4.0
NEEDS_WEALTH_POWER: float = 0.5
NEEDS_WEALTH_MAX:   float = 2.0

# ── Each class buys from its own purse (ruling E39, review §9) ──
CLASS_PURSES: bool = True   # False: one pooled purse for the town, as before 2026-12-09
# The goods no row of STRATA_BASE_DEMAND names, and the class that buys them. Any other good
# no class names is shared by headcount.
CLASS_BUYER: dict = {
    "livestock": "poor",        # home slaughter
    "paper_bundle": "high",
    "indigo_dye": "middle",     # dyers and tailors
    "quina_extract": "high",
}

# ── Licences to open a business (ruling E38; docs/archive/ECONOMY_REVIEW_2026-12-09.md §8) ──
# A house opens a new building with the order FOUND (orders/agent_actions.py). Each new building needs its
# own licence from the Governor: he gives it only to a house in his favour (gifts; the threshold is
# politics' GOV_RULE_FAVOUR_LICENCE), and it costs LICENCE_FEE_MULT x the building's work at base prices,
# paid at once to the Real Caja (the Governor's treasury). The buildings a world starts with hold theirs.
# No estanco (exclusive licence) in this build.
LICENCES_ON:      bool  = True    # False: FOUND is refused, as before 2026-12-10 (no house could open a business)
LICENCE_FEE_MULT: float = 1.0     # "the same as building the business" (Daniel, 2026-12-09)
# The player's licence (E38, Daniel 2026-12-09: "the player pays the same as a house"; built 2026-12-22): a new
# building pays the licence fee to the Real Caja and needs the Governor's favour as a house's FOUND does, unless it
# makes a good on the player's archetype's list (houses/player.py ARCHETYPES "licenses"; Daniel, 2026-12-22: the
# archetype's goods are licensed). The player gives gifts to win favour (POST /api/player/gift). False: the player
# pays only the work, as before.
PLAYER_LICENCE_ON: bool = True
# Revocation for cause (E38, E83; Daniel, 2026-12-22). The Governor's REVOKE takes a licence (trade, industry, farm) or
# a building only from a house with a cause: a conviction for contraband within REVOKE_CONVICTION_TURNS turns (each
# conviction answers one revocation), or a fine owed to the Crown and unpaid REVOKE_DEBT_TURNS turns past its due turn.
# A revoked building (a farm, mill or workshop: not a cistern, not pledged to the convent, no work open on it, not a
# ruin, not a player's; the smallest that covers what the house owes the Crown, else its largest) passes to the Crown,
# which cries it at a remate (censos.py: the convent's floor, turns, bids and second cries; censos must be on). The
# Crown keeps the whole price, and the house's fines to the Crown are cleared when the building is taken (Daniel,
# 2026-12-22: "Crown keeps all"). The rule-driven Governor revokes, one building a turn, from a house whose fine has
# stood unpaid REVOKE_DEBT_TURNS turns; a conviction he answers with the fine, as before. False: REVOKE takes the old
# licences at his will and no building, as before.
CROWN_REVOKE_ON:         bool = True
REVOKE_CONVICTION_TURNS: int  = 8     # two years (TURNS_PER_YEAR 4)
REVOKE_DEBT_TURNS:       int  = 6     # Daniel, 2026-12-22 ("Fine unpaid N turns")
# A model Governor's own say (E38: "a model Governor decides"; E83, Daniel 2026-12-22: "Requests on his docket",
# "Player too"). While a model holds the office, FOUND (and the player's new building) files a licence request
# instead of passing on favour: it passes every other gate when filed, and pays nothing yet. He answers it with
# GRANT <house> request (FOUND's gates are passed again, the favour excepted, and the fee paid) or DENY <house>
# request. One he has not answered within LICENCE_REQUEST_TURNS turns (he speaks every 4th turn in the usual cast)
# is decided by the rule on the favour the house stood at when it asked (Daniel, 2026-12-22, after QA: favour
# decays while it waits): granted at GOV_RULE_FAVOUR_LICENCE, refused below. A request waits for his own turn
# and does not wake him (Daniel, after QA: "Wait for his turn"). His briefing lists at most
# GOV_BRIEF_REQUESTS requests and GOV_BRIEF_CAUSES houses he may revoke from (Daniel: "Yes, capped"). False: FOUND
# passes on favour whoever the Governor is, as before.
LICENCE_REQUESTS_ON:   bool = True
LICENCE_REQUEST_TURNS: int  = 4
GOV_BRIEF_REQUESTS:    int  = 3
GOV_BRIEF_CAUSES:      int  = 3
LICENCE_REQUESTS_KEPT: int  = 30   # answered requests the politics book keeps (the record)
PLAYER_ANSWERS_SHOWN:  int  = 3    # answered requests of the player's the Construir page reads (/api/player/licence)
FOUND_MAX_OPEN:   int   = 1       # new buildings a house may have under way at once
FOUND_OFFER_MAX:  int   = 2       # FOUND lines a house's briefing lists at most (the briefing's budget: QA 2026-12-10, finding 1)
# Rule-driven houses found too (ruling A3: every verb an agent has, the house rule has), through the same
# gates (agent_actions.rule_house_founds). A good is "dear" when its price has averaged RULE_FOUND_PRICE_MULT x
# its base over RULE_FOUND_TURNS turns. One house a turn, the richest that can carry it (the licence, the work
# and RULE_WORKS_CASH_TURNS turns of its running costs), gives the Governor what his favour asks and founds the
# works that make the dearest such good; no second founding of a trade within RULE_FOUND_COOLDOWN turns, nor
# while a new works of that trade is still being built anywhere in the city (QA 2026-12-10, finding 3).
# On since 2026-12-22 (ruling E82), as built: measured against a patient form (12 turns, 24 cooldown), which did
# no better (docs/core/ECONOMY_JOURNAL.md, 2026-12-22, idle money). Off from 2026-12-10, when it doubled the houses
# that failed (journal, 2026-12-10). False: no rule house founds.
RULE_FOUND_ON:         bool  = True
RULE_FOUND_PRICE_MULT: float = 1.5
RULE_FOUND_TURNS:      int   = 6
RULE_FOUND_COOLDOWN:   int   = 12
RULE_FOUND_GIFT_MARGIN: float = 1.0   # pesos a rule house gives above what the favour still asks; keep at 0.5 or more (the gift is rounded to whole pesos)

# ── The staple works: output a hand (docs/archive/ECONOMY_REVIEW_2026-12-09.md §5) ──
# A multiple of what one hand makes in a turn, for the goods that feed the city. In a mill or a
# workshop it is batches a hand (inputs are used in step, so a busier bakery buys more flour);
# on a farm or a fishery it multiplies the harvest. No entry: 1.0, as before 2026-12-09.
# 1.5 was the best of 1.5 / 2.0 / 3.0 on six seeds (review §5): more than that did not feed the
# city better (grain stays the limit) and grew it less.
STAPLE_LABOUR_MULT: dict = {
    "grain": 1.5, "maize": 1.5, "cassava": 1.5, "casabe": 1.5, "fresh_fish": 1.5, "flour": 1.5, "bread": 1.5, "salted_fish": 1.5,
}

# ── Governor spending ratchet constants ──────────────────────────────────────
# The chest is measured in turns of the Governor's own spending in hand, the same yardstick
# the residencia judges him by (RESIDENCIA_MIN/MAX_TURNS_IN_HAND, 0.25 to 3.0). Before
# 2026-12-03 it was measured against four turns of tax: he saved until he held eight turns
# of tax while the residencia called three turns of spending idle, and spent 36 of 48 turns
# in austerity with a full chest. Below AUSTERITY he halves spending; up to NORMAL he spends
# as usual; up to INVESTMENT half as much again; above it, the chest is idle by the
# residencia's count and he spends double.
GOV_RATCHET_AUSTERITY:    float = 0.5
GOV_RATCHET_NORMAL:       float = 1.5
GOV_RATCHET_INVESTMENT:   float = 3.0    # = RESIDENCIA_MAX_TURNS_IN_HAND (a test holds them together)
GOV_STIMULUS_FOOD_BUDGET: float = 0.10
GOV_TAX_HISTORY_TURNS:    int   = 4
# The caps on his works rise with the chest (ruled 2026-12-04): what he holds above
# GOV_RATCHET_NORMAL turns of spending is spent over this many turns.
GOV_SPEND_DOWN_TURNS:     float = 4.0

# ── Mill/Baker buffer constants ──────────────────────────────────────────────
MILL_DESIRED_INVENTORY_TURNS:  int = 4
BAKER_DESIRED_INVENTORY_TURNS: int = 4

# ---------------------------------------------------------------------------
# PRODUCTION
# ---------------------------------------------------------------------------

WORKER_UPKEEP:            float = 1.5   # base wage per worker per turn (PoE)
RAW_BUFFER_TURNS:         int   = 0    # agents buy exactly what they need each turn

# ---------------------------------------------------------------------------
# CAPITAL (K)  — Looms, spinning frames, equipment
# ---------------------------------------------------------------------------
# Capital multiplies output per batch: efficiency = 1 + capital / CAPITAL_SCALE
#   0 PoE invested  → ×1.0  (bare-hands production)
#   200 PoE capital → ×2.0  (well-equipped workshop)
#   400 PoE capital → ×3.0  (major manufactory)
# Capital depreciates each turn (equipment wears out, needs replacement).
# Agents invest a fraction of surplus gold when sold-out streak triggers.
CAPITAL_SCALE:            float = 200.0  # PoE → +1.0× efficiency per 200 PoE
CAPITAL_DEPRECIATION:     float = 0.03   # 3% wear per turn → full replacement ~33 turns
CAPITAL_INVEST_FRACTION:  float = 0.12   # fraction of surplus gold invested per decision
CAPITAL_INVEST_THRESHOLD: float = 1.8    # invest if gold > reserve × this (need safety cushion)
CAPITAL_INVEST_STREAK:    int   = 2      # sold-out turns before triggering investment

# ---------------------------------------------------------------------------
# TOOLS (Capital-goods efficiency bonus — Mills & Workshops)
# ---------------------------------------------------------------------------
# Physical hand tools (axes, ploughs, chisels) produced by the Iron chain
# give a production bonus to Stage-2 and Stage-3 buildings.  Unlike monetary
# capital (K), tools are a physical inventory item: they must be bought from
# the market, wear out during production, and can be traded between cities.
#
# Bonus formula:
#   tools_held ≥ TOOLS_SATURATION_QTY  →  output × 2.0  (full ×2 at saturation)
#   tools_held = 0                      →  output × 1.0  (no bonus)
#   Linear interpolation in between.
#
# Wear: each production batch consumes TOOLS_CONSUMPTION_RATE tools.
#   1 batch, rate=0.10  →  0.1 tools consumed per turn
#   3 tools @ rate=0.10 →  ~10 productive turns before restock needed
TOOLS_BONUS_MAX:           float = 1.00  # max +100% production at saturation (×2 output vs no tools)
TOOLS_SATURATION_QTY:      int   = 3     # 3 tools in inventory → full bonus
TOOLS_TARGET_STOCK:        int   = 6     # buildings aim to keep 6 tools (2× saturation)
TOOLS_CONSUMPTION_RATE:    float = 0.10  # tools consumed per production batch

# BASE_TOOLS_DEMAND: canonical capital demand per building per turn at equilibrium.
# Used to size town endowment and in future demand-planning modules.
BASE_TOOLS_DEMAND:         int   = 2     # ~2 units restocked per active building per turn

# ── Labour market scarcity ──────────────────────────────────────────────────
LABOUR_SCARCITY_FACTOR:   float = 2.0

# ── Dynamic capacity expansion ─────────────────────────────────────────────
MAX_ABSOLUTE_WORKERS:     int   = 40   # was 22 — bigger buildings, more employment headroom
# The staple works may grow past that: the city's flour and bread came from a few big
# mills and bakeries, and at 40 hands one mill caps the whole town's flour (2026-12-21).
MAX_WORKERS_BY_GOOD:      dict  = {"flour": 80, "bread": 80}
# A turn that sold counts as sold out when the shelf is down to what the house keeps back
# (profile.target_inventory), never below this. Before 2026-12-21 the line was a flat 2, so
# a house that keeps 3 never saw a sold-out turn and its works never grew.
SOLD_OUT_SHELF_MIN:       int   = 2
CAPACITY_EXPAND_STREAK:   int   = 1   # Reform B2: was 2 — one sold-out turn unlocks expansion
CAPACITY_EXPAND_STEP:     int   = 7   # Reform B2: was 4 — bigger jump when demand is acute
CAPACITY_CONTRACT_STREAK: int   = 4   # keep slow: contraction prevents oscillation

# Reform B2 — Price-surge hiring override
# When market price ≥ PRICE_SURGE_HIRE_THRESHOLD × base price, workshops
# hire to 100 % of their current capacity ceiling regardless of gold reserve.
# This ensures surviving agents maximise output when supply is critically short.
PRICE_SURGE_HIRE_THRESHOLD: float = 3.0   # 3× base price triggers surge hiring

# ---------------------------------------------------------------------------
# AGRICULTURE  (PrimaryProducer — parametric, used by all chains)
# ---------------------------------------------------------------------------

# Rainfall: Gaussian with mean 1.0, std RAINFALL_STD, clamped to [min, max].
RAINFALL_MEAN:  float = 1.0
RAINFALL_STD:   float = 0.25
RAINFALL_MIN:   float = 0.20
RAINFALL_MAX:   float = 1.80

# Land yield — per chain raw material.
COTTON_YIELD_PER_FIELD:     float = 1.0   # raw_cotton per field per turn (base)
SUGAR_CANE_YIELD_PER_FIELD: float = 1.2   # sugar_cane slightly higher bulk yield

# Labour: each field needs this many workers to harvest at full capacity.
WORKERS_PER_FIELD: int = 1

# Farmer starting land range.
# Min=4 ensures no chain is starved of supply — a 3-field farm (1 worker, 0.8–1.0
# yield×rain) can't reliably feed a 6-worker processor needing 3+ raw/turn.
FARMER_LAND_MIN: int = 4
FARMER_LAND_MAX: int = 7

# Grande Hacienda land + capital overrides (historical colonial scale)
# In 1600 Cartagena, large encomiendas held 15-25 caballerías of land with
# dozens to hundreds of enslaved and indentured workers.
GRANDE_HACIENDA_LAND_MIN:     int   = 14    # far more land than pequeños agricultores
GRANDE_HACIENDA_LAND_MAX:     int   = 22    # capped at LAND_MAX_FIELDS ceiling
GRANDE_HACIENDA_GOLD_MIN:     float = 1800.0  # substantial capital reserves
GRANDE_HACIENDA_GOLD_MAX:     float = 4000.0  # wealthy landowning class
GRANDE_HACIENDA_MAX_WORKERS:  int   = 90    # waged hands today; enslaved gangs come with S5 (docs/core/SOCIETY_FAITH_INQUISITION.md)

# ── Land investment (dynamic expansion) ────────────────────────────────────
LAND_COST_PER_FIELD:    float = 80.0
LAND_MAX_FIELDS:        int   = 22   # was 14 — haciendas can grow larger
LAND_INVEST_THRESHOLD:  float = 1.15

# ── Farmer commitment (grow-lock) ───────────────────────────────────────────
# After planting, the farmer is committed for this many turns — no land
# purchase review until the growing season expires. Mirrors the reality that
# a colonial crop cycle takes months: you can't pivot mid-season.
FARMER_COMMIT_TURNS:    int   = 6   # turns between land-expansion decisions

# Overstock guard: block land expansion if unsold inventory exceeds this many
# turns' worth of per-turn yield at the current field count.
FARMER_OVERSTOCK_TURNS: int   = 4   # e.g. 4-turn backlog → no new fields

# Consecutive turns of zero sales before a farmer starts shedding workers.
FARMER_NOSALE_CUTBACK:  int   = 3   # 3 turns sold=0 → reduce to 1 worker

# Farmer default gold range (smaller than Weaver — agricultural capital).
FARMER_GOLD_MIN: float = 300.0
FARMER_GOLD_MAX: float = 600.0

# Price threshold: farmer holds harvest if market price < this × base_price.
FARMER_PRICE_FLOOR_MULT: float = 0.70

# Max turns a farmer holds unsold harvest before forced sale (storage costs).
FARMER_MAX_HOLD_TURNS: int = 4

# ---------------------------------------------------------------------------
# MERCHANT  (inter-city traders)
# ---------------------------------------------------------------------------
MERCHANT_CREW_SIZE:        int   = 4
MERCHANT_CREW_UPKEEP:      float = 2.0
# A merchant whose last ship pirates took embarks nothing until it buys another
# (ruling E66, 2026-12-21). It buys one when it holds the price and as much again
# to trade with; until then it pays its office and nothing else.
MERCHANT_SHIP_REPLACE_COST: float = 300.0   # a fluyt bought second-hand (SHIP_COST_TABLE's second ship)
MERCHANT_SHIP_REPLACE_KEEP: float = 300.0   # gold it keeps after buying, to trade with
MERCHANT_OFFICE_OVERHEAD:  float = 8.0
MERCHANT_CARGO_INSURANCE:  float = 0.015

# Wholesale factor: merchants pay this fraction of the current retail market
# price when buying in Stage 2.5.  1.0 = full market price (no artificial
# discount); merchants still earn arbitrage from the export price differential.
# 0.40 was the original value but created an unrealistic 60% discount that
# made merchants structurally dominant regardless of local cloth price.
MERCHANT_WHOLESALE_FACTOR: float = 1.0

# Minimum margin to ship (fraction above WHOLESALE buy-price).
MERCHANT_MIN_SPREAD:       float = 0.08

# Max gold fraction deployed per single shipment (risk management).
MERCHANT_MAX_DEPLOY_FRAC:  float = 0.35

# Max units of any single resource a merchant may buy per turn in Stage 2.5.
# Prevents merchants from draining the entire surplus of a commodity in one turn.
# Historical analogy: a single fluyt / brigantine cargo capacity.
MERCHANT_BUY_CAP_PER_RESOURCE: float = 15.0

# ── Raw-good export bonus (Feature 12.2) ───────────────────────────────────
# Multiplier applied to the effective destination price in desired_purchase()
# when the resource being evaluated is in RAW_MATERIALS.
# This compensates for the naturally low spread on cheap raw goods vs. refined
# goods, making it viable for Merchants to export Stage-1 raws directly —
# critical when downstream processors (Mills, Workshops) are absent or
# over-supplied.
#
# 1.0  = no bonus   (raw goods compete on equal footing — hard to export)
# 1.20 = 20% boost  (mild incentive; raws become viable in strong markets)
# 1.40 = 40% boost  (default — robust incentive for hacienda direct export)
# 1.60 = 60% boost  (aggressive; raw export may crowd out processed goods)
HACENDADO_EXPORT_BONUS: float = 1.40

# F1.2 — Raw-material export revenue discount.
# When a Merchant delivers a RAW_MATERIALS shipment to a foreign port, the
# effective sell price is multiplied by this factor to represent freight
# losses, spoilage, and broker fees on bulk cargo.
# 0.85 = 15% haircut on gross FOB revenue for raw exports.
# Processed / finished goods are NOT discounted (they travel packaged).
EXPORT_RAW_DISCOUNT: float = 0.85

# ---------------------------------------------------------------------------
# AGENTS
# ---------------------------------------------------------------------------

STM_SIZE:                  int   = 5
HIRE_SUSTAINABILITY_TURNS: int   = 1   # was 3 — faster response to demand signals
REENTRY_GOLD_MULT:         float = 1.2

# ── Worker commitment (hire-lock) ───────────────────────────────────────────
# After any hire/fire decision, processors and finishers cannot change
# workforce size for this many turns. Prevents erratic 6→3→6→3 oscillation.
WORKER_COMMIT_TURNS:        int   = 4   # turns between workforce changes
# Maximum workers hired or fired in a single decision (rate limiter).
MAX_WORKER_CHANGE_PER_TURN: int   = 3
# A processor or finisher holding more of its own output unsold than this many
# turns of what its target hands would make hires nobody; if its inputs in hand also cannot
# keep its hands busy, it sheds the idle hands (Building.staffing_cap). Before
# Dec 2026 the hiring rule looked only at the capacity ceiling: the Aserradero
# hired up to 26 hands with 100+ cut_timber unsold and no logs, and failed.
STAFF_GLUT_TURNS:           int   = 4
# A processor or finisher makes what it sells (Daniel, 2026-12-21, needs step N6): it keeps a running
# mean of what leaves its store each turn (what its house sold of the good, and what left otherwise:
# the depot, the wall, its own works, private deals, contracts; buildings.base.note_out), and while
# more of its own output is unsold (what it made less what went out, at most what the house holds in
# its store and the bodegas) than STAFF_SELL_STOCK_TURNS turns of that mean, it holds its hands to what makes the mean less the
# surplus spread over STAFF_SELL_CLEAR_TURNS turns, so the stock comes down. Before,
# the glut guard above waited for 4 turns of output unsold, which a mill whose store fills at about
# a turn's output never reached: Saladero El Ancla kept 40 hands making 120 salted fish a turn while
# about 60 went out, and failed with the needs on (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_saladero-needs-on.md).
STAFF_MAKE_WHAT_SELLS:      bool  = True
STAFF_SELL_EMA:             float = 0.3    # weight of the latest turn in the mean of what goes out
STAFF_SELL_STOCK_TURNS:     float = 1.0    # unsold stock past this many turns of the mean holds the hands
STAFF_SELL_CLEAR_TURNS:     float = 8.0    # the surplus past that is worked off over this many turns
# A building both glutted and starved (its hands can neither work nor sell) lays
# off the idle hands at once, past the hire-lock and the per-turn limit: they are
# day hands. Hiring stays slow. Before 2026-12-21 the idle hands went 3 at a time
# every 4 turns, and a tile or brick house paid 53-70% of its wages in turns with
# no output after the repair wave (docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md §6; E67).
IDLE_HANDS_GO_AT_ONCE:      bool  = True

# ── Processor/Finisher starting inventory (warm-start) ──────────────────────
# Processors spawn with this many turns of intermediate output pre-made, so
# finishers can buy immediately and the chain flows from turn 1.
AGENT_STARTING_INTER_TURNS: int   = 3   # turns of intermediate goods
AGENT_STARTING_FIN_TURNS:   int   = 2   # turns of finished goods for finishers

# ── VerticalCasa configuration ──────────────────────────────────────────────
# Worker ceiling for an integrated house — must cover farm + mill + finish
# simultaneously. Roughly: land(5) + mill_crew(6) + finish_crew(9) = 20 min.
VERTICAL_CASA_MAX_WORKERS:  int   = 22
VERTICAL_CASA_GOLD_MIN:     float = 900.0   # integrated casas need deeper pockets
VERTICAL_CASA_GOLD_MAX:     float = 1400.0

# ---------------------------------------------------------------------------
# GOVERNOR
# ---------------------------------------------------------------------------

GOVERNOR_GINI_HIGH:         float = 0.40
GOVERNOR_GINI_LOW:          float = 0.15
GOVERNOR_TAX_DECLINE_TURNS: int   = 3

# ── Governor treasury and spending budget ───────────────────────────────────
# Spending categories:
#   guards     — reduces crime event penalty severity
#   patrols    — reduces piracy risk on trade routes
#   sanitation — boosts effective labour pool
#   housing    — residential development; accumulates into build fund for new structures
GOV_TREASURY_RESERVE:           float = 0.20
GOV_BUDGET_FRACTION:            float = 0.80
GOV_GUARDS_MAX:                 float = 30.0
GOV_PATROLS_MAX:                float = 40.0
GOV_SANITATION_MAX:             float = 20.0
GOV_HOUSING_MAX:                float = 20.0   # Reform C1: was 35.0 — lower fund accumulation rate
# Cap on how much the housing build fund may accumulate (PoE).
# Excess housing_spend above this cap is redirected to the governor treasury
# instead of sitting idle when pop_ratio is far below the build threshold.
# 2100 = 3 × 700 PoE (three Casas Grandes — the most expensive tier).
GOV_HOUSING_FUND_MAX:           float = 2100.0

GOV_GUARDS_CRIME_REDUCTION:     float = 0.55
GOV_PATROLS_PIRACY_REDUCTION:   float = 0.50
GOV_SANITATION_LABOUR_BOOST:    float = 0.20

GOV_PRIORITY_GUARDS:    float = 1.0
GOV_PRIORITY_PATROLS:   float = 1.2
GOV_PRIORITY_SANITATION:float = 0.8
GOV_PRIORITY_HOUSING:   float = 1.3   # baseline housing priority — rivals patrols

# Build trigger: Governor builds new housing when pop / capacity exceeds this ratio.
# Reform C1: raised from 0.80 → 0.95.  Build only when 95 % of existing capacity
# is occupied.  Eliminates the overbuilding spiral that consumes treasury while
# the city starves — governor must see genuine scarcity before constructing.
GOV_HOUSING_BUILD_THRESHOLD: float = 0.95   # was 0.80
# The town's dwellings wear (ruling E72, 2026-12-21): each turn the housing stock wants
# HOUSING_WEAR_RATE of its build materials in repairs (roofs, walls, timber; a full rebuild
# in about 25 years), drawn from the royal depot like new building. The stock is counted by
# tier from what the Governor built, the rest as Casas Comunes. What the depot cannot supply
# is housing lost to ruin, which the building loop then replaces. Before, nothing wore, and
# once the town stopped growing nothing wanted timber, brick or tile.
HOUSING_WEAR_RATE: float = 0.01

# ── Phase 1: Material requirements per housing construction event ───────────
# Governor must buy these from the market before each HousingTier build.
# Units = physical units of cut_timber / fired_brick consumed per build event.
# Casas Comunes (poor): modest wood frame + adobe brick
# Mesones (middle):     heavier timber frame + fired brick walls
# Casas Grandes (high): solid timber + fired brick throughout
GOV_HOUSING_TIMBER_CASAS_COMUNES:  float = 8.0   # cut_timber units
GOV_HOUSING_BRICK_CASAS_COMUNES:   float = 12.0  # fired_brick units
GOV_HOUSING_TIMBER_MESONES:        float = 15.0
GOV_HOUSING_BRICK_MESONES:         float = 25.0
GOV_HOUSING_TIMBER_CASAS_GRANDES:  float = 25.0
GOV_HOUSING_BRICK_CASAS_GRANDES:   float = 40.0

# Stone, lime and tile (Dec 2026, docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §4 option B):
# Casas Comunes (poor):  a tiled roof
# Mesones (middle):      tiled roof, lime mortar
# Casas Grandes (high):  coral-stone walls in lime mortar, tiled roof
GOV_HOUSING_TEJA_CASAS_COMUNES:    float = 6.0   # teja units
GOV_HOUSING_TEJA_MESONES:          float = 10.0
GOV_HOUSING_CAL_MESONES:           float = 6.0   # cal units
GOV_HOUSING_PIEDRA_CASAS_GRANDES:  float = 20.0  # piedra units
GOV_HOUSING_CAL_CASAS_GRANDES:     float = 10.0
GOV_HOUSING_TEJA_CASAS_GRANDES:    float = 15.0

# Map tier name → {good: units drawn from the depot per build} for governor.act()
GOV_HOUSING_MATERIAL_COSTS: dict = {
    "casas_comunes": {
        "cut_timber":  GOV_HOUSING_TIMBER_CASAS_COMUNES,
        "fired_brick": GOV_HOUSING_BRICK_CASAS_COMUNES,
        "teja":        GOV_HOUSING_TEJA_CASAS_COMUNES,
    },
    "mesones": {
        "cut_timber":  GOV_HOUSING_TIMBER_MESONES,
        "fired_brick": GOV_HOUSING_BRICK_MESONES,
        "teja":        GOV_HOUSING_TEJA_MESONES,
        "cal":         GOV_HOUSING_CAL_MESONES,
    },
    "casas_grandes": {
        "cut_timber":  GOV_HOUSING_TIMBER_CASAS_GRANDES,
        "fired_brick": GOV_HOUSING_BRICK_CASAS_GRANDES,
        "piedra":      GOV_HOUSING_PIEDRA_CASAS_GRANDES,
        "cal":         GOV_HOUSING_CAL_CASAS_GRANDES,
        "teja":        GOV_HOUSING_TEJA_CASAS_GRANDES,
    },
}

GOV_TREASURY_SEED:              float = 200.0
GOV_PAPER_BUNDLE_MAX_EFFECT:    float = 0.1
GOV_PAPER_BUNDLE_SATURATION:    int   = 50

# ---------------------------------------------------------------------------
# F2.2 — HOUSING PRESSURE / SLUM SYSTEM
# ---------------------------------------------------------------------------
# slum_index = max(0, population − housing_capacity) / population
# rent_pressure = population / housing_capacity
#
# Thresholds drive cascading penalties on happiness, labour, and factions.
SLUM_THRESHOLD_LOW:    float = 0.10   # >10% overflow → -5% poor satisfaction/turn
SLUM_THRESHOLD_MED:    float = 0.20   # >20% → disease risk window opens
SLUM_THRESHOLD_HIGH:   float = 0.30   # >30% → labour pool reduced by SLUM_WORKER_PENALTY
SLUM_THRESHOLD_CRISIS: float = 0.50   # >50% → slum crisis level

SLUM_SATISFACTION_PENALTY: float = 0.05  # happiness debuff per threshold exceeded (poor)
SLUM_WORKER_PENALTY:       float = 0.10  # fraction of labour pool lost at HIGH threshold

# Rent model
# Charged since 2026-12-04: one rent a turn for each waged household, poor and middle to high.
# 0.08 against a wage of 1.69 a turn is 4.7% of a week's pay; the family budget in the sources
# allows 5% for rent (docs/archive/reviews/2026-12/2026-12-03_sources_benchmarks-read.md, S8 p. 8-9).
RENT_BASE:             float = 0.08   # PoE per household per turn at normal pressure
RENT_MAX_SHARE_OF_PURSE: float = 0.25 # a turn's rent never takes more than this share of what the payers hold
RENT_PRESSURE_EXPONENT: float = 1.5   # rent_per_turn = RENT_BASE × pressure^1.5
VIVIENDA_COST_PER_UNIT: int   = 15    # PoE per housing unit (one resident)

# ---------------------------------------------------------------------------
# F2.3 — SANITATION, DISEASE, SLUM DECAY
# ---------------------------------------------------------------------------
# Sanitation spend bracket → disease risk per turn (flat probability)
DISEASE_RISK_ZERO:  float = 0.15    # 15% risk/turn at 0 PoE sanitation spending
DISEASE_RISK_LOW:   float = 0.05    # 5%  risk at < 10 PoE
DISEASE_RISK_MED:   float = 0.01    # 1%  risk at 10–25 PoE
DISEASE_RISK_GOOD:  float = 0.001   # 0.1% risk at > 25 PoE (still possible, rare)

DISEASE_DURATION_MIN: int   = 3     # min turns active
DISEASE_DURATION_MAX: int   = 8     # max turns active
DISEASE_WORKER_PENALTY: float = 0.15  # fraction of labour pool lost during outbreak

# Slum decay: sanitation keeps slums from worsening or can improve them.
# Applied each turn as a delta to housing_capacity equivalent pressure:
# positive = worsening (capacity effectively shrinks), negative = improving.
# Represented as a multiplier on housing_capacity: +N% / -N% per turn.
SLUM_DECAY_ZERO:    float = 0.02    # +2%  slum pressure/turn at 0 spending
SLUM_DECAY_LOW:     float = 0.005   # +0.5% at < 10 PoE
SLUM_DECAY_STABLE:  float = 0.0     # 0%   at 10–25 PoE (maintenance)
SLUM_DECAY_GOOD:    float = -0.01   # −1%  at > 25 PoE (active improvement)

# ---------------------------------------------------------------------------
# F2.4 — GOVERNOR MAP / ENCOUNTER SYSTEM
# ---------------------------------------------------------------------------
# Guard spend → escort strength (1 guardia per GUARD_COST_PER_ESCORT PoE/turn)
GUARD_COST_PER_ESCORT:    float = 10.0
# Zone safety = (patrol × 0.4 + guard × 0.2) / max(1, slum_index × pop)
ZONE_SAFETY_THRESHOLD_SAFE:     float = 0.8   # no hostile encounters
ZONE_SAFETY_THRESHOLD_UNSAFE:   float = 0.3   # high turba probability

# Combat outcomes
COMBAT_TREASURY_LOSS_RATE:  float = 0.10   # 10% treasury lost on combat defeat
COMBAT_FACTION_SUPPORT_WIN: float = -10.0  # faction support loss on governor victory
COMBAT_FACTION_SUPPORT_LOSE: float = 5.0  # faction support gain on defeat

# ---------------------------------------------------------------------------
# F3.1 — FLEET NAVIGATION (fleet.py)
# ---------------------------------------------------------------------------
# Caribbean map geographic bounds (must match maps.py LAT/LON limits)
CARIB_LAT_MIN: float = 6.0
CARIB_LAT_MAX: float = 27.0
CARIB_LON_MIN: float = -98.0
CARIB_LON_MAX: float = -58.0

# Fleet display
FLEET_SPRITE_MIN_PX: int   = 6    # minimum sprite radius in pixels
FLEET_SPRITE_MAX_PX: int   = 18   # max radius (scales with cargo value)
FLEET_HIGH_VALUE_THRESHOLD: float = 500.0   # PoE — scales up sprite size

# ---------------------------------------------------------------------------
# F3.2 — PIRATE SYSTEM (fleet.py)
# ---------------------------------------------------------------------------
# Base per-turn pirate attack probability while in transit
PIRATE_BASE_RISK: float = 0.05   # 5%/turn before modifiers

# cargo_value_mult: applied when cargo value exceeds threshold
PIRATE_CARGO_VALUE_THRESHOLD: float = 500.0
PIRATE_HIGH_VALUE_MULT:       float = 1.5

# Attack severity thresholds (uniform roll 0–1, lower = milder)
PIRATE_SEVERITY_MINOR:   float = 0.30   # < 0.30 → corsarios huyen
PIRATE_SEVERITY_PILLAGE: float = 0.60   # 0.30–0.60 → saqueo
PIRATE_SEVERITY_CAPTURE: float = 0.85   # 0.60–0.85 → apresamiento
# > 0.85 → hundimiento (sinking)

# Pillage: fraction of cargo taken
PIRATE_PILLAGE_CARGO_MIN: float = 0.30
PIRATE_PILLAGE_CARGO_MAX: float = 0.60

# Capture: governor treasury cost for ransom
PIRATE_CAPTURE_RANSOM: float = 200.0

# Reputation penalty on merchant gold (sinking trauma)
PIRATE_SINKING_REP_PENALTY: float = 0.10  # 10% of merchant gold lost

# Zone-specific risk multipliers (applied on top of route's base piracy_risk)
# Bocas del Toro coastline, Gulf Stream, Yucatan Channel
PIRATE_ZONE_BOCAS:   float = 1.8
PIRATE_ZONE_GULF:    float = 1.5
PIRATE_ZONE_YUCATAN: float = 1.6

# ---------------------------------------------------------------------------
# F3.2 — ESCOLTA REAL (Royal Naval Escort)
# ---------------------------------------------------------------------------
# Governor can pay for naval escorts protecting high-value merchant fleets
ESCOLTA_REAL_MAX:              float = 60.0   # max PoE/turn governor can spend
ESCOLTA_REAL_SEVERITY_REDUCE:  float = 0.35   # max roll reduction from escort
ESCOLTA_REAL_COST_PER_FLEET:   float = 15.0   # PoE/turn per fleet covered

# ---------------------------------------------------------------------------
# SMUGGLING  (Phase 3 — stubbed)
# ---------------------------------------------------------------------------

SMUGGLING_BASE_DETECTION:    float = 0.08
SMUGGLING_ENFORCEMENT_COST:  float = 20.0
SMUGGLING_FINE_MULTIPLIER:   float = 3.0
BLACK_MARKET_DISCOUNT:       float = 0.85

# ---------------------------------------------------------------------------
# BUILDINGS  (physical assets owned by Casas)
# ---------------------------------------------------------------------------
# Construction costs — what a building of each type costs in timber (the
# calibration of the works below: materials and labour add up to these).
FARM_CONSTRUCTION_COST:      float = 150.0   # land clearing, irrigation, tools
MILL_CONSTRUCTION_COST:      float = 350.0   # press, rollers, millstone, shed
WORKSHOP_CONSTRUCTION_COST:  float = 500.0   # looms, frames, finishing equipment
BODEGA_CONSTRUCTION_COST:    float = 250.0   # stone warehouse near the port

# Demolition return — share of a building's materials (obras.plan, in its material)
# salvaged in kind into its house's store when torn down (Casa.remove_building).
DEMOLISH_RETURN_RATE:        float = 0.40

# ---------------------------------------------------------------------------
# WORKS  (obras.py; docs/core/REBUILDING_SYSTEM.md (branch art-ashes) R1/R2, docs/core/CONSTRUCTION_ECONOMY_REVIEW.md (branch art-ashes) §5a, §8)
# ---------------------------------------------------------------------------
# Every building takes materials and time: a new building, a rebuild and a
# repair are each a work in the book of works. Mode "administracion": the
# owner buys the materials on the market and pays the hands itself.
#
# Calibration. A building's cost = its materials at base prices + its labour.
# Timber is today's flat *_CONSTRUCTION_COST; thatch half of it; stone twice.
# Per 100 PoE of today's cost (base prices: cut_timber 6, fired_brick 6,
# piedra 2, cal 8, teja 5):
#   thatch  3 cut_timber (18)                                            + labour 32 =  50
#   timber  6 cut_timber, 4 teja (56)                                    + labour 44 = 100
#   stone  15 piedra, 5 cal, 3 fired_brick, 4 teja, 3 cut_timber (126)   + labour 74 = 200
# scaled by the kind's size (farm 1.5, mill 3.5, workshop 5, bodega 2.5) and
# rounded to whole pieces; the labour then takes up the rounding, so each
# total is exactly BUILD_COST_SHARE × the kind's *_CONSTRUCTION_COST.
BUILD_MATERIALS_LIST: tuple = ("thatch", "timber", "stone")
BUILD_COST_SHARE: dict = {"thatch": 0.5, "timber": 1.0, "stone": 2.0}
BUILD_MATERIALS: dict = {
    "farm": {
        "thatch": {"cut_timber": 5},
        "timber": {"cut_timber": 9, "teja": 6},
        "stone":  {"piedra": 23, "cal": 8, "fired_brick": 5, "teja": 6, "cut_timber": 5},
    },
    "mill": {
        "thatch": {"cut_timber": 11},
        "timber": {"cut_timber": 21, "teja": 14},
        "stone":  {"piedra": 53, "cal": 18, "fired_brick": 11, "teja": 14, "cut_timber": 11},
    },
    "workshop": {
        "thatch": {"cut_timber": 15},
        "timber": {"cut_timber": 30, "teja": 20},
        "stone":  {"piedra": 75, "cal": 25, "fired_brick": 15, "teja": 20, "cut_timber": 15},
    },
    "bodega": {
        "thatch": {"cut_timber": 8},
        "timber": {"cut_timber": 15, "teja": 10},
        "stone":  {"piedra": 38, "cal": 13, "fired_brick": 8, "teja": 10, "cut_timber": 8},
    },
}
# Labour in PoE (paid to PAY_STRATUM["construction"] over the work's turns):
# target − materials at base prices. E.g. workshop timber: 500 − (30×6 + 20×5) = 220.
BUILD_LABOUR: dict = {
    "farm":     {"thatch": 45.0,  "timber": 66.0,  "stone": 100.0},
    "mill":     {"thatch": 109.0, "timber": 154.0, "stone": 248.0},
    "workshop": {"thatch": 160.0, "timber": 220.0, "stone": 370.0},
    "bodega":   {"thatch": 77.0,  "timber": 110.0, "stone": 174.0},
}
BUILD_TURNS: dict = {"thatch": 1, "timber": 2, "stone": 4}     # turns of work (design §5)
BUILD_DEFAULT_MATERIAL: dict = {"farm": "thatch", "mill": "timber", "workshop": "timber", "bodega": "stone"}
BUILD_NEW_MATERIAL:   str   = "timber"      # a new building when its builder names no material
# A repair (damaged → sound, same material): this share of the materials and
# the labour of building it new in its material, in REPAIR_TURNS.
REPAIR_SHARE:         float = 0.25
REPAIR_TURNS:         int   = 1
# Output by condition, where production happens (farm, mill, workshop), and a
# bodega's storage capacity (Bodega.capacity_working).
REBUILD_DAMAGED_OUTPUT: float = 0.6
BUILD_CONDITION_OUTPUT: dict = {"razed": 0.0, "damaged": REBUILD_DAMAGED_OUTPUT, "sound": 1.0}
# A house's open works, all goods together, bid each turn for materials worth (at base
# prices) at most this share of its cash; the share is split across the goods by value.
WORKS_MATERIAL_CASH_SHARE: float = 0.5
# A work that makes no progress (no material drawn in, no turn of labour paid) for
# this many turns, or whose owner goes bankrupt, is abandoned: struck from the book,
# the building keeps what it had (a new one never comes into service), materials
# drawn in are sunk. Rule-driven houses then rebuild it in a cheaper material.
WORKS_STALL_TURNS: int = 6
# After a work is abandoned, its building takes no new work (REPAIR or REBUILD) for
# this many turns: rule-driven houses wait, an agent's order is refused with the
# turn it may try again. Without it a stalled repair was reopened at once and
# abandoned again, 2-4 times on one building (PR #12 note, finding 5), each time
# sinking the materials drawn in. Four turns lets the market refill.
WORKS_ABANDON_COOLDOWN_TURNS: int = 4
# Rule-driven houses (obras.rule_houses): one open work a house at a time;
# repair what produces first, then rebuild; stone when cash covers the stone
# work plus RULE_WORKS_CASH_TURNS turns of the house's running costs, timber
# when it covers the timber work the same way, else thatch.
RULE_WORKS_MAX_OPEN:   int = 1
RULE_WORKS_CASH_TURNS: int = 6
RULE_WORKS_MIN_RUNNING_COST: float = 20.0   # running cost assumed when the house has no last-turn figure

# ── Wear (obras.wear; contracts slice, step A). Each turn every sound building of a
# live house that is not under works draws once from the engine's generator and
# becomes damaged with this chance, by its material: thatch wears fastest, stone
# slowest. A damaged building is repaired with REPAIR (rule-driven houses repair
# their producers first). Player-owned buildings do not wear: the player has no
# REPAIR path yet. Damaged does not wear further on its own.
# About one in 50 turns for thatch, one in 80 for timber, one in 250 for stone.
WEAR_ENABLED: bool = True
WEAR_ODDS_PER_TURN: dict = {"thatch": 0.02, "timber": 0.0125, "stone": 0.004}

# ── The wall by auction (muralla.py; contracts slice, step D) ───────────────────
# The Governor's muralla line: MURALLA_STRETCHES stretches, each a work of stone
# (piedra and cal; since E74 some brick and timber too) and labour. The Crown cries one stretch at a time when the
# treasury holds what it owes on the line + the ceiling + MURALLA_TREASURY_FLOOR,
# with up to MURALLA_MAX_UNDER_WORKS stretches under works at once.
MURALLA_ENABLED:            bool  = True
# Since ruling E74 (2026-12-21) the line is Antonelli's whole works (the bastions, Getsemaní's wall):
# 48 stretches, which take some brick (vaults, garitas) and timber (scaffolding) with the stone and lime.
# It was 24 of stone and lime, done by about turn 150, after which nothing wanted lime or stone.
MURALLA_STRETCHES:          int   = 48
MURALLA_STRETCH_MATERIALS:  dict  = {"piedra": 30, "cal": 15, "fired_brick": 6, "cut_timber": 3}
# A standing stretch wants repair (salt, storms) every MURALLA_REPAIR_EVERY turns, a work of the
# Crown por administración of MURALLA_REPAIR_SHARE of a stretch's bill (E74). First guesses.
MURALLA_REPAIR_EVERY:       int   = 40      # ten years
MURALLA_REPAIR_SHARE:       float = 0.25
MURALLA_REPAIR_MAX_OPEN:    int   = 3       # repairs under works at once, the most overdue first (QA F2)
MURALLA_REPAIR_RETRY:       int   = 8       # turns a stalled repair waits before it is cried again
MURALLA_STRETCH_LABOUR:     float = 150.0                          # paid to PAY_STRATUM["construction"]
MURALLA_STRETCH_TURNS:      int   = 4
MURALLA_CEILING_MARGIN:     float = 1.3     # ceiling = (materials at market + labour) x this
MURALLA_AUCTION_TURNS:      int   = 2       # bids taken for this many turns after the pregón
MURALLA_MAX_UNDER_WORKS:    int   = 2
MURALLA_TREASURY_FLOOR:     float = 300.0
# Who may BID until the builders' guild (step F) gives a builder's licence: a live
# house with this licence (masonry is an industry), with cash of at least
# MURALLA_BID_MIN_CASH and MURALLA_BID_CASH_SHARE of its bid (it buys the materials
# before the instalments catch up). A bid under MURALLA_BID_FLOOR_SHARE of the
# ceiling is not a sound bid.
MURALLA_BID_LICENCE:        str   = "industry"
MURALLA_BID_MIN_CASH:       float = 300.0
MURALLA_BID_CASH_SHARE:     float = 0.3
MURALLA_BID_FLOOR_SHARE:    float = 0.5
# Payment of the winning bid (treasury -> the builder house): an advance at the award,
# the middle pro rata to the turns of work done, the retention when the stretch stands.
MURALLA_ADVANCE_SHARE:      float = 0.2
MURALLA_RETENTION_SHARE:    float = 0.2
# A winner that has not finished by award + MURALLA_STRETCH_TURNS + this many turns,
# or whose work the book abandons, loses the contract and pays this share of its bid.
MURALLA_GRACE_TURNS:        int   = 6
MURALLA_PENALTY_SHARE:      float = 0.25
# A builder whose contract failed may not bid for any stretch for this many turns (two
# years), nor ever again for the stretch it failed (QA 2026-12-04, finding 2: the same
# Calera failed one stretch three times, each time sinking its materials).
MURALLA_FAILED_BAR_TURNS:   int   = 8
# No bidder: the Crown builds por administración, dearer: materials and labour x this;
# it buys the materials from the houses that hold them, at most this share of the
# treasury a turn.
MURALLA_ADMIN_COST_FACTOR:  float = 1.4
MURALLA_ADMIN_TREASURY_SHARE: float = 0.10
# Rule-driven houses of the builders' trades bid: cost (own-made materials at
# MURALLA_RULE_OWN_COST_SHARE of the price) x (1 + a margin drawn in MURALLA_RULE_MARGIN),
# when cash covers MURALLA_RULE_CASH_COVER of that cost (and the BID gates pass).
MURALLA_RULE_BIDDER_CHAINS: tuple = ("timber", "masonry", "stone", "tile")
MURALLA_RULE_MARGIN:        tuple = (0.05, 0.25)
MURALLA_RULE_OWN_COST_SHARE: float = 0.7
MURALLA_RULE_CASH_COVER:    float = 0.5
# The example bid in a house's briefing while a stretch is cried (muralla.bid_line):
# its cost x this, at most the ceiling. The middle of MURALLA_RULE_MARGIN.
MURALLA_BRIEFING_BID_MARKUP: float = 1.15

# ── The 1586 start (design §3): a seeded third of buildings razed, a third
# damaged, a third sound. OFF by default so the golden run stays comparable.
START_1586_THIRDS:     bool  = False
START_1586_SEED_SALT:  int   = 1586        # its own generator: the main one is not disturbed
# Daniel, 2026-12-04: only the producers of building materials are spared: the
# farms and mills of the timber, masonry (brick), stone and tile chains (timber
# camps, clay pits, the quarry; the sawmill, brick kiln, lime kiln, tile works).
# Without them the city has nothing to rebuild with. Every other farm takes the
# thirds like the town's buildings (START_1586_SPARED_KINDS is empty).
START_1586_SPARED_KINDS:  tuple = ()
START_1586_SPARED_CHAINS: tuple = ("timber", "masonry", "stone", "tile")
# Weight of being drawn razed, by material. History (Daniel): the Governor counted
# 248 houses burned or pulled down in 1586, two thirds of them of stone and tile:
# Drake's men pulled down the good houses to press the ransom, so stone is not
# spared. Stone weighs 4, thatch and timber 1.
START_1586_RAZE_WEIGHT: dict = {"thatch": 1.0, "timber": 1.0, "stone": 4.0}
# Material at the start, by building kind. Daniel, 2026-12-04 (E32): the houses' own
# town buildings round the Plaza (mills, workshops, bodegas) start mostly stone and tile;
# farms keep thatch and timber; the spared producers are not drawn and keep theirs.
# Measured over seeds 1-40 of each roster: stone is 42% / 43% of the drawn buildings
# and 64% / 71% of the razed (cartagena_1600 / default), about the history's two
# thirds; a stone building is razed about half the time (0.51 / 0.55). Before (mill
# 0.1, workshop 0.2, bodega 0.6 stone) stone was 11-12% of the drawn and 22-27% of the razed.
START_1586_MATERIAL_ODDS: dict = {
    "farm":     {"thatch": 0.7,  "timber": 0.3, "stone": 0.0},
    "mill":     {"thatch": 0.05, "timber": 0.3, "stone": 0.65},
    "workshop": {"thatch": 0.0,  "timber": 0.4, "stone": 0.6},
    "bodega":   {"thatch": 0.0,  "timber": 0.2, "stone": 0.8},
}

# ── The same 1586 start for every house (docs/world/PROLOGUE_1585.md §6-§7, rulings N3-N10,
# Daniel 2026-12-08). Read only when START_1586_THIRDS is on. OFF by default: the golden
# run and today's --start 1586 stay as they are until the restart is measured (step P2).
# On: the damage is drawn by house (obras._thirds_by_house), every house's stock is taken,
# every house holds the same purse and owes the same share of the ransom (rescate.py).
START_1586_SAME_FOR_ALL:  bool  = False
# What every house holds after the raid: what was carried to Turbaco (ruling N9). Provisional,
# set by measurement in P2. Before the raid the cartagena_1600 roster holds from 160 to about
# 3,400-3,700 (median about 1,230). Measured 2026-12-08 (seeds 1700 and 42, 40 turns, before
# the sea purse): at 600 five or six houses fail, the merchant houses and the mint among them
# (a cargo or a mint's gold needs far more working cash than a farm); at 1,200 one or two.
# Lowered to 800 (Daniel 2026-12-13, Q12): the city must come out of the fire poorer than it went
# in. Houses' cash on seed 1700 is 58,747 before the fire; after it 41 x 800 + 5 x 2,400 = 44,800
# (76%). At this purse a merchant house with no buildings can fail for want of goods to trade,
# whatever its purse; the Seville cargo (SEVILLA_1586_CARGO) answers that.
START_1586_PURSE:         float = 800.0
# A house that trades by sea (a merchant house, rescate.purse_for) holds this instead: its
# trade needs the cash for a cargo (Daniel 2026-12-08, Q9 option 3). The five merchant houses
# start between about 1,050 and 2,260 before the raid. Provisional, set in P2.
START_1586_SEA_PURSE:     float = 2400.0
# Each house's equal share of the ransom (ruling N6), owed to the Real Caja: the city's royal
# treasury, which is the Governor's treasury here, so repayments stay in the city and the
# Crown's own wall works can spend them. Provisional, set in P2.
RANSOM_1586_SHARE:        float = 300.0
# The lenient terms (ruling N10): nothing is paid in the first RANSOM_1586_GRACE_TURNS turns
# (two years); after that a house pays at most RANSOM_1586_SURPLUS_SHARE of the cash it gained
# in the turn, nothing in a turn it gains nothing, and never below its working cash
# (rescate.working_cash): RANSOM_1586_KEEP_TURNS turns of what a bad turn costs it, the more of
# its running costs (obras.running_cost) and its worst fall in cash over the last
# RANSOM_1586_LOOKBACK_TURNS turns. The fall counts the inputs it buys, which running costs do
# not (Tomas's review, 2026-12-08: with running costs alone the mint, which loses 165-325 in a
# bad turn, paid between them and failed). What is still owed on RANSOM_1586_FORGIVE_TURN
# (1596) is forgiven by royal order.
RANSOM_1586_GRACE_TURNS:  int   = 8
RANSOM_1586_SURPLUS_SHARE: float = 0.25
RANSOM_1586_KEEP_TURNS:   float = 4.0
RANSOM_1586_LOOKBACK_TURNS: int = 8
RANSOM_1586_FORGIVE_TURN: int   = 40

# ── The prologue of 1585 (docs/world/PROLOGUE_1585.md §2-§4, rulings N1, N2, N12; prologo.py and
# sim/prologue.py). A world made with SimEngine(prologue=True) is the city before the fire:
# PROLOGUE_TURNS turns of half a month (1 Oct 1585 to 15 Feb 1586) with the slow clock held,
# then the reset to the 1586 start. Only such a world reads these.
PROLOGUE_TURNS:       int   = 10
# Food that keeps, which the city lays in when the rumours come (§4: "powder, lead, arms and
# food stores rise"; the game has no powder or arms, so food).
PROLOGUE_STORES:      tuple = ("salted_fish", "cured_meat", "maize", "casabe", "flour")   # E80, S4: maize and casabe
# for grain (Daniel, 2026-12-22, "Maize and casabe for grain"); casabe was the bread that kept, flour came from Sevilla
# Prologue turn: what the households' demand for each of PROLOGUE_STORES is multiplied by when that
# turn's news arrives (town.consumer_demand reads town.hoard; Daniel 2026-12-13, Q13: real demand,
# paid to the sellers, so the price rises only if the stores run short). The rumours of Vigo (P4),
# Cape Verde (P6) and sails off Hispaniola (P8) some; the warning that Santo Domingo has fallen
# (P9) most; the eve (P10) less, as the money has gone to Turbaco. Proposed, to tune in play.
PROLOGUE_HOARD:       dict  = {4: 1.3, 6: 1.5, 8: 1.5, 9: 2.0, 10: 1.6}
# The one Cabildo election of the prologue: P7, 1 January 1586, the day the council was chosen
# (Daniel 2026-12-13, Q11). The book's later elections follow every CABILDO_TERM turns from it,
# so none falls before the raid; Act I is a new world on the ordinary calendar.
PROLOGUE_ELECTION_TURN: int = 7

# ── The Seville cargo (Daniel 2026-12-13, Q12 option 2). After the fire the burned city has little
# to spare for export, so a merchant house (rescate.purse_for) has nothing to ship and bleeds its
# upkeep. Its correspondents in Seville send it a cargo on credit: these goods per merchant house,
# arriving in Cartagena on SEVILLA_1586_ARRIVE_TURN, sold there consigned to the house as any import
# (engine._deliver_pending_imports; unsold units go to its stockroom). It owes Seville what the goods
# cost there (FOB_PRICES x MERCHANT_IMPORT_COST_FACTOR), repaid on the ransom's lenient terms (after
# the ransom's payment of the turn) to the outside account EXTERIOR; what is still owed on
# RANSOM_1586_FORGIVE_TURN is written off. Castilian goods: cloth and clothing, wine, flour.
SEVILLA_1586_CARGO:   dict  = {"clothing": 10, "cloth": 10, "wine_cask": 3, "flour": 15}
SEVILLA_1586_ARRIVE_TURN: int = 2

# Per-turn maintenance overhead (in addition to worker upkeep).
# Represents equipment wear, oil, repairs, foreman salary.
FARM_OVERHEAD_PER_TURN:      float = 0.0     # farm overhead = worker wages only
MILL_OVERHEAD_PER_TURN:      float = 2.0     # mechanical upkeep, millstone dressing
WORKSHOP_OVERHEAD_PER_TURN:  float = 3.0     # loom maintenance, finishing supplies
BODEGA_OVERHEAD_PER_TURN:    float = 1.5     # locks, night-watchman, repairs

# ---------------------------------------------------------------------------
# STORAGE & DECAY
# ---------------------------------------------------------------------------
# Decay is applied every turn to all agent inventories before agents act.
# Goods inside a Bodega decay at BODEGA_DECAY_DISCOUNT × open-air rate.

STORAGE_DECAY_ENABLED:    bool  = True

# Free-tier grace period: no overhead charge for goods held ≤ this many turns.
# Represents normal working stock — a mill needs a few turns of raw_cotton
# on hand without paying warehouse rent.  Charged only on aged surplus.
STORAGE_FREE_TIER_TURNS:  int   = 2

# ---------------------------------------------------------------------------
# BODEGA  (physical warehouse — Gap 5)
# ---------------------------------------------------------------------------
# A Bodega is a distinct agent that stores goods for multiple tenants and
# earns fee income.  Modelled on the bodegas near Puerto del Reloj, Cartagena.

BODEGA_BASE_CAPACITY:     float = 300.0   # max units storable (all tenants combined)
BODEGA_STORAGE_FEE_RATE:  float = 0.008   # fraction of stored goods' base value per turn
BODEGA_UPGRADE_COST:      float = 120.0   # PoE spent to expand capacity
BODEGA_UPGRADE_STEP:      float = 50.0    # capacity added per upgrade
BODEGA_UPGRADE_THRESHOLD: float = 0.80    # upgrade when utilisation > this fraction
BODEGA_UPGRADE_MIN_RESERVE: float = 400.0 # gold the owner keeps after paying for an expansion
# A house that owns a bodega keeps its own goods there: no open-air storage charge.
BODEGA_OWNER_STORAGE_EXEMPT: bool = True
# A tenant who cannot pay its fee loses what it stored to the bodega's owner, who sells
# it from stock at the market's price times BODEGA_SEIZED_ASK_MULT (ruling E69, 2026-12-21).
# Before, the goods vanished: 1,470 units of tobacco once (docs/archive/reviews/2026-12/2026-12-21_c16-tracer_plantations.md).
BODEGA_KEEPS_SEIZED:     bool  = True
BODEGA_SEIZED_ASK_MULT:  float = 0.90    # a forced sale, a little under the plaza. First guess
# A farm's hiring counts its house's stock in the bodegas with the stock in hand: the
# house grows what sells (ruling E68, 2026-12-21). Before, it saw only the stock in hand,
# kept at about three turns of yield by the deposits, and rehired a full crew on any sale.
FARM_COUNTS_STORED_STOCK: bool = True

# ── The fleet's return cargo (retornos.py; ruling E70, 2026-12-21) ──────────
# On its last turn in port the fleet's merchants buy the country's export goods for the
# run home: first what the market left unsold, cheapest first at the sellers' asks, then the
# stock waiting in the bodegas at the market's price; up to RETORNO_BUDGET a visit, shared
# evenly among the goods first. Money from abroad (ledger EXTERIOR). Raw cane is not shipped.
RETORNO_ON:      bool  = True
RETORNO_GOODS:   list  = ["tobacco_leaf", "cured_tobacco", "cacao_beans", "molasses", "indigo_cake"]
RETORNO_BUDGET:  float = 1_500.0   # about twice a year's unsold surplus of the three estates in Dec 2026. First guess
# F1.3 — Well-capitalised bodegas from turn 1 (2 main bodegas).
BODEGA_STARTING_GOLD_MIN: float = 800.0
BODEGA_STARTING_GOLD_MAX: float = 1500.0

# ── Bodega labour reform (Phase 6) ─────────────────────────────────────────
# Bodegas employ two types of workers:
#   Estibadores (dockworkers) — poor stratum, scale with stored volume
#   Escribanos  (clerks)      — middle stratum, scale with dock headcount
#
# Estibadores formula:
#   n_dock = clamp(BODEGA_DOCK_WORKERS_BASE + capacity_used * BODEGA_DOCK_WORKERS_PER_UNIT,
#                  BODEGA_DOCK_WORKERS_BASE, BODEGA_DOCK_WORKERS_MAX)
# Escribanos formula:
#   n_clerk = clamp(BODEGA_CLERK_BASE + floor(n_dock * BODEGA_CLERK_PER_DOCK_RATIO),
#                   BODEGA_CLERK_BASE, BODEGA_CLERK_MAX)   [1 clerk per 5 dockworkers]
# Paper consumption: each clerk uses BODEGA_PAPER_PER_CLERK bundles/turn (ledgers, manifests).
#
# Legacy constant kept for backward-compat (unused after Phase 6 migration):
BODEGA_DOCK_WAGE_RATE:         float = 0.05   # (legacy — superseded by explicit formulas below)
BODEGA_DOCK_WORKERS_BASE:      int   = 4      # minimum estibadores per bodega
BODEGA_DOCK_WORKERS_PER_UNIT:  float = 0.02   # +1 worker per 50 units stored
BODEGA_DOCK_WORKERS_MAX:       int   = 12     # cap on estibadores
BODEGA_CLERK_BASE:             int   = 2      # minimum escribanos per bodega
BODEGA_CLERK_PER_DOCK_RATIO:   float = 0.20   # 1 clerk per 5 dock workers
BODEGA_CLERK_MAX:              int   = 5      # cap on escribanos
BODEGA_CLERK_WAGE_MULT:        float = 1.5    # clerk wage premium over WORKER_UPKEEP
BODEGA_PAPER_PER_CLERK:        float = 0.20   # paper_bundle units consumed per clerk/turn

# Pre-stocked warehouse: Bodega Casas open with a buffer stock of imported luxury
# and processed goods so consumers have supply from turn 1.  The Bodega then
# restocks proactively based on inventory threshold rather than unmet_demand.
BODEGA_STOCK_GOODS: list = [
    # Luxury / processed goods that have no local production chain in frontier
    "fine_linen", "wine_cask", "cigars", "chocolate",
    "paper_bundle", "indigo_dye", "quina_extract",
    # Processed food that supply chains often lag on
    "bread", "salted_fish", "cured_meat",
]
BODEGA_INITIAL_STOCK_QTY:    float = 12.0   # units pre-loaded per good at game start
BODEGA_RESTOCK_THRESHOLD_QTY: float = 4.0   # reorder when Casa inventory falls below this
BODEGA_RESTOCK_ORDER_QTY:    float = 12.0   # units per restock order

# ── Phase 5: Merchant-chartered imports ────────────────────────────────────
# Bodegas commission merchant fleets to carry import cargo on return legs.
# Charter is more expensive than own-import but uses real fleet capacity and
# ties bodega restocking to merchant activity.
#
# Economics:
#   Charter upfront  = FOB × IMPORT_COST_FACTOR × MERCHANT_CHARTER_FEE_MULT × qty
#   Own import upfront = FOB × IMPORT_COST_FACTOR × qty  (cheaper baseline)
#   Merchant earns   = FOB × IMPORT_COST_FACTOR × (CHARTER_FEE_MULT - 1.0) × qty
#   Delivery: same mechanics as abstract import (market.post_import_sell_order)
#
# Fallback: if no merchant sails to the right port within BODEGA_CHARTER_FALLBACK_TURNS,
#   order converts to abstract pending_import at standard (cheaper) cost.
MERCHANT_CHARTER_FEE_MULT:     float = 1.20  # +20 % premium for using a merchant fleet
BODEGA_CHARTER_FALLBACK_TURNS: int   = 3     # wait N turns for merchant, else go abstract

# Which port(s) supply each BODEGA_STOCK_GOOD (first = preferred source).
IMPORT_GOOD_PORTS: dict = {
    "fine_linen":    ["portobelo", "havana"],    # European cloth via trade fair
    "wine_cask":     ["portobelo", "havana"],    # Spanish wine
    "cigars":        ["havana"],                  # Cuban tobacco product
    "chocolate":     ["maracaibo"],               # Venezuelan cacao
    "paper_bundle":  ["portobelo", "havana"],     # Peninsular administrative supply
    "indigo_dye":    ["maracaibo"],               # Venezuelan / Guatemalan dye
    "quina_extract": ["maracaibo"],               # Andean bark via Maracaibo
    "bread":         ["portobelo"],               # Panamanian provision
    "salted_fish":   ["portobelo"],               # Pacific-caught preserved fish
    "cured_meat":    ["portobelo"],               # Dried beef from Panamanian interior
    "tools":         ["portobelo"],               # Biscayan iron goods (era scenarios before local smithing)
}

# Decay discount inside a Bodega: sealed storage, shade, professional handling.
# e.g. sugar_cane decays at 2.5% open-air but only 2.5×0.40 = 1.0% in bodega.
BODEGA_DECAY_DISCOUNT:    float = 0.40

# Deposit trigger: agents dump excess inventory to a bodega when they hold
# more than this many turns of per-turn-yield above the free tier threshold.
BODEGA_DEPOSIT_EXCESS_TURNS: int = 3   # deposit if inventory > 3 × weekly yield
BODEGA_KEEP_FLOOR_RAW: float = 4.0            # a house keeps at least this much of a crop before depositing
BODEGA_KEEP_FLOOR_INTERMEDIATE: float = 6.0   # ... and of a milled good

# ---------------------------------------------------------------------------
# POPULATION STRATA
# ---------------------------------------------------------------------------
# Three wealth tiers.  Shares must sum to 1.0.
# Used by Town.update_happiness() to weight each stratum's contribution.
STRATA_POOR_SHARE:          float = 0.60   # waged labourers, subsistence farmers
STRATA_MIDDLE_SHARE:        float = 0.30   # artisans, soldiers, minor clergy
STRATA_HIGH_SHARE:          float = 0.10   # merchants, officials, large landowners

# ---------------------------------------------------------------------------
# STRATA CONSUMER SPENDING — Option B: Per-Strata Gold Pools
# ---------------------------------------------------------------------------
# Each stratum has a gold pool that fills from specific income sources each
# turn and is drawn down by consumer purchases.  This models colonial
# Cartagena circular flow: wages → poor spending → agent revenue → reinvestment.
#
# Income sources per stratum:
#   Poor   — wages paid by production buildings + Crown situado endowment
#   Middle — portion of guards/patrols budget (garrison soldiers) + Crown supplement
#   High   — portion of agent net profits (owner households) + Crown patronage
#
# Timing: income is allocated at END of turn (after pay_workers).
# Spending happens next turn during market.clear().  This creates a 1-turn
# wage-lag which is historically realistic (earn Friday, spend Saturday).

# Crown endowment (situado) added every turn regardless of wages — models
# Spain's silver remittance to colonial garrisons & Crown provisions. Paid every turn: a turn's
# share, a week's worth of flow under the two clocks (E13), not a yearly sum.
# Raised from 15/10/5 on 2026-12-01. Tested on cartagena_1600, 3 seeds × 100
# turns: share of household wants met 0.47 → 0.57, workers 336 → 486,
# bankruptcies 3.7 → 2.7. Wage rises were tested and rejected (findings,
# session 6). Amounts are for a city of DEMAND_SCALE_POP and scale down
# (never up) with population — see CROWN_ENDOWMENT_SCALES_DOWN.
CROWN_ENDOWMENT_POOR:       float = 200.0  # PoE/turn  (fortification labourers, rations)
CROWN_ENDOWMENT_MIDDLE:     float = 300.0  # PoE/turn  (garrison pay, church stipends)
CROWN_ENDOWMENT_HIGH:       float = 100.0  # PoE/turn  (officials' salaries, patronage)
# The Crown's money for the plaza (the situado) is paid into the Governor's treasury, and he pays the
# garrison, the fortification labourers and the officials from it (design doc section 26). False = the
# old rule: the Crown pays households directly and the treasury never sees it.
SITUADO_VIA_TREASURY:       bool = True
CROWN_ENDOWMENT_SCALES_DOWN: bool = True   # a town smaller than DEMAND_SCALE_POP gets a proportional share

# Subsistence income floor for the poor who live on their own account, not on a house's
# payroll (Victoria 3–style). Most of the town does: this is not unemployment (ruling E10).
# P1 FIX: Instead of giving pure PoE (which inflates demand without supply), people on
# their own account produce a small quantity of grain and fresh_fish each turn, which is
# added directly to Town.endowment.  A small residual PoE floor is retained so
# the poor stratum maintains some monetary purchasing power for market goods.
#
# Old behaviour (removed): SUBSISTENCE_INCOME_RATE = 0.30 → 481 PoE/turn at T61
# New behaviour: each own-account person produces SUBSISTENCE_MAIZE_RATE maize (grain before E80) and
# SUBSISTENCE_FISH_RATE fish (informal gathering / subsistence farming), plus
# SUBSISTENCE_INCOME_FLOOR PoE (keeps circular flow alive at a low level).
#
# With 1,604 on their own account:
#   maize  ≈ 1,604 × 0.004 = 6.4 units/turn  (grain before E80)
#   fish   ≈ 1,604 × 0.003 = 4.8 units/turn  (direct supply)
#   PoE    ≈ 1,604 × 0.05  = 80 PoE/turn     (vs. 481 before — −83% inflation pressure)
SUBSISTENCE_INCOME_FLOOR:   float = 0.05  # PoE per own-account person per turn (residual)
SUBSISTENCE_MAIZE_RATE:     float = 0.004 # maize per own-account person per turn: their plots grow maize (E80; grain before)
SUBSISTENCE_FISH_RATE:      float = 0.003 # fresh_fish units per own-account person per turn
SUBSISTENCE_LIVESTOCK_RATE: float = 0.002 # livestock units per own-account person per turn (husbandry)
SUBSISTENCE_SUGARCANE_RATE: float = 0.002 # sugar_cane units per own-account person per turn (small plots)
# Legacy alias kept for any code paths that still reference the old name
SUBSISTENCE_INCOME_RATE:    float = SUBSISTENCE_INCOME_FLOOR

# ---------------------------------------------------------------------------
# AGENT PRODUCTIVITY MULTIPLIERS
# ---------------------------------------------------------------------------
# Applied per production batch in Farm / Mill / Workshop.produce().
# NPC agents are boosted ×2 to increase economic dynamism and supply variety.
# Player buildings get ×1.5 — meaningful advantage without trivialising the
# economy (player still benefits from tools, capital, and worker optimisation).
NPC_PRODUCTIVITY_MULT:    float = 2.0  # NPC agents: output × 2.0 per batch
PLAYER_PRODUCTIVITY_MULT: float = 1.5  # Player buildings: output × 1.5 per batch

# Fraction of governor guards+patrols spend that flows to middle as wages
MILITARY_PAY_MIDDLE_FRAC:   float = 0.25  # UNUSED since 2026-12-01: see WHO GETS PAID below

# Fraction of each profitable agent's net profit that flows to high strata
# (models the merchant/owner household drawing living expenses from the casa)
AGENT_PROFIT_HIGH_FRAC:     float = 0.25  # 25% of agent profits → owner household → high
# Losses carried forward (engine._owner_draws): the owner draws only on a gain past the house's earlier losing turns.
# Off: the draw is taken from every winning turn and nothing comes back on a losing one, which drains a house whose
# income comes in lumps (a merchant's deliveries, a harvest). Built for the study of why houses fail (2026-12-18);
# on by Daniel's ruling E64 (2026-12-21), in the form built: every fall in gold is carried, and the carry does not decay.
OWNER_DRAW_CARRIES_LOSSES:  bool  = True

# ── WHO GETS PAID (ledger.py) ──────────────────────────────────────────────
# Every payment that used to vanish now reaches a household stratum or a named
# outside account. Stratum that receives each kind of payment:
WAGE_STRATUM_BY_BUILDING: dict = {"farm": "poor", "mill": "middle", "workshop": "middle"}
PAY_STRATUM: dict = {
    "storage":        "poor",    # porters, watchmen
    "overhead":       "poor",    # upkeep hands
    "dock_wages":     "poor",    # estibadores
    "clerk_wages":    "middle",  # escribanos
    "crew":           "poor",    # sailors
    "merchant_office":"middle",  # clerks of the trading house
    "construction":   "middle",  # masons, carpenters, shipwrights (capital, bodega works, ships)
    "guards":         "middle",  # soldiers: guards, patrols, escort
    "public_works":   "poor",    # sanitation, housing works and upkeep
}

# Bootstrap: starting strata_gold (one turn of Crown endowment as seed)
STRATA_GOLD_SEED_POOR:      float = 30.0
STRATA_GOLD_SEED_MIDDLE:    float = 20.0
STRATA_GOLD_SEED_HIGH:      float = 10.0

# Savings cap: maximum strata_gold each stratum may hold (prevents unlimited hoarding)
# Since 2026-12-01 these are REFERENCE savings levels, not caps: nothing is
# skimmed. They only scale the demand boost and the promotion trigger
# (pool / level). The old 400/300/600 caps sent every wage above ~1,300 PoE
# to the treasury, which pinned household spending near 1,000 PoE/turn.
STRATA_SAVINGS_CAP_POOR:    float = 20_000.0
STRATA_SAVINGS_CAP_MIDDLE:  float = 10_000.0
STRATA_SAVINGS_CAP_HIGH:    float = 15_000.0

# ── Stratum promotion thresholds ────────────────────────────────────────────
# When a stratum's money per head is at least STRATA_PROMOTE_FULLNESS × its cap's money
# per head at the town's usual size (the cap over its share of DEMAND_SCALE_POP), for
# STRATA_PROMOTE_STREAK consecutive turns, STRATA_PROMOTE_RATE of that stratum's share of
# population graduates to the next stratum up, and takes its share of the money with it.
# Per head since 2026-12-16 (Daniel): a pool read whole made a shrinking class look ever
# richer and promoted it again (ECONOMY_JOURNAL.md, 2026-12-16). The fleet's stake is not counted.
STRATA_PROMOTE_FULLNESS:    float = 0.90   # money per head must be ≥ 90 % of the cap's money per head to trigger
STRATA_PROMOTE_STREAK:      int   = 3      # consecutive turns needed before promoting
STRATA_PROMOTE_RATE:        float = 0.02   # fraction of stratum that promotes per event
STRATA_PROMOTE_MIN_FRAC:    float = 0.05   # minimum fraction any stratum may shrink to
STRATA_PROMOTE_MAX_HIGH:    float = 0.25   # maximum elite share (hard cap)

# ---------------------------------------------------------------------------
# GOLD RECIRCULATION — Bodega investment & Merchant fleet expansion
# ---------------------------------------------------------------------------
# Wealthy Casas (Bodega landlords, export Merchants) donate a fraction of their
# surplus gold to civic infrastructure each turn, preventing infinite accumulation.

# Bodega Casas: donate surplus above this threshold to governor.housing_build_fund
BODEGA_INVEST_THRESHOLD:    float = 600.0    # PoE — below this, conserve capital
BODEGA_INVEST_RATE:         float = 0.08     # donate 8% of surplus each turn

# Merchant: reinvest surplus above threshold into crew/cargo expansion
MERCHANT_INVEST_THRESHOLD:  float = 1200.0   # PoE — below this, save for cargo purchases
MERCHANT_INVEST_RATE:       float = 0.06     # donate 6% of surplus to housing fund
MERCHANT_CREW_UPGRADE_COST: float = 400.0    # PoE to hire +1 permanent crew member
MERCHANT_MAX_CREW:          int   = 25       # cap on crew size

# ── Idle-gold levy (was hard-coded in engine.run_turn) ─────────────────────
# Each turn a house pays RATE × (gold − reserve_gold × MULT) to the treasury.
# Measured Dec 2026, seed 1700: 23,522 PoE moved from houses to the treasury
# in 30 turns — the largest single transfer in the economy. Values unchanged
# from the engine literals; whether the levy stays is an open design decision.
IDLE_GOLD_LEVY_RESERVE_MULT: float = 5.0   # levy applies above reserve × this
IDLE_GOLD_LEVY_RATE:         float = 0.0   # OFF (decided 2026-12-01). Was 0.04: it fed a treasury that only hoards.

# ---------------------------------------------------------------------------
# F1.3 — MERCHANT FLEET ECONOMY
# ---------------------------------------------------------------------------
# Each "ship" is a licensed trade vessel (nave mercante) that grants:
#   +1 concurrent shipment slot (max_shipments += 1)
#   +upkeep cost per turn (crew wages + rigging + port fees)
#   +spread bonus on all routes while this ship is active
#
# Ship index: 1-based.  Ship #1 is always free (the starting fluyt).
# Buying ship N costs SHIP_COST_TABLE[N-1] PoE; additional ships beyond
# the table use the formula: SHIP_N_COST_BASE + SHIP_N_COST_STEP × (n − 3).
#
# Upkeep table (PoE per turn per ship):
SHIP_UPKEEP_TABLE: list = [8.0, 10.0, 14.0]   # ships 1, 2, 3
SHIP_N_UPKEEP_BASE: float = 20.0               # ship 4+ base upkeep
SHIP_N_UPKEEP_STEP: float = 2.0                # +2 PoE upkeep per additional ship

# Purchase cost table (ships 2 and 3; ship 1 is always free):
SHIP_COST_TABLE: list = [0.0, 300.0, 700.0]   # index = ship number − 1
SHIP_N_COST_BASE: float = 1200.0               # ship 4 base cost
SHIP_N_COST_STEP: float = 500.0                # +500 PoE per additional ship beyond 3

# Cargo capacity table (max units per shipment, by ship number):
SHIP_CAPACITY_TABLE: list = [15.0, 18.0, 22.0]  # ships 1, 2, 3
SHIP_N_CAPACITY_BASE: float = 26.0              # ship 4+ base capacity

# Spread bonus: applied to all route evaluation when fleet has ≥N ships.
# Represents better contacts, charter agreements, and insurance leverage.
SHIP_SPREAD_BONUS: dict = {2: 0.10, 3: 0.15, 4: 0.20}

# F1.3 — Starting fleet sizes for the two principal merchants.
MERCHANT_STARTING_SHIPS_1: int = 2    # El Contrabandista + La Casa Flamenca → 2 ships
MERCHANT_STARTING_SHIPS_2: int = 1    # remaining merchants → 1 ship (standard)

# ---------------------------------------------------------------------------
# CREDIT SYSTEM — inter-agent loans
# ---------------------------------------------------------------------------
# Reform A2: Loan system retuned for distressed-economy rescue.
# Previous values were designed for a healthy economy; they triggered too late
# (-50 PoE), lent too little (150 PoE), charged too much (5%/turn = ~260%/yr),
# and demanded repayment too fast (15%/turn), consuming all recovery capital.
CREDIT_ENABLED:             bool  = True
CREDIT_LOAN_AMOUNT:         float = 275.0    # was 150.0 — covers 8-10 turns of losses
CREDIT_INTEREST_RATE:       float = 0.02     # was 0.05. Interest follows the calendar (E13): 2% a turn is 8% a year at 4 turns (simple interest). The legal censo rate was 7.14% until 1608. Simple interest, on the principal still owed (E18)
CREDIT_REPAY_RATE:          float = 0.08     # was 0.15 — slower repayment keeps capital with borrower
CREDIT_GOLD_TRIGGER:        float = 0.0      # was -50.0 — fire before the agent is deep in crisis
CREDIT_MIN_LENDER_GOLD:     float = 500.0    # unchanged — merchant houses remain the lender pool
# Max outstanding debt = CREDIT_LOAN_AMOUNT * CREDIT_MAX_TRANCHES
CREDIT_MAX_TRANCHES:        int   = 2        # two tranches before cut-off (was hardcoded as 2×150)

# ---------------------------------------------------------------------------
# CHAIN RESPAWN  (4.2 Item 3 — agent re-spawn system)
# ---------------------------------------------------------------------------
# When every finisher agent in a supply-chain stage is bankrupt, the governor
# seeds a new NPC to break the deadlock.  One respawn per chain per cooldown.
CHAIN_RESPAWN_COOLDOWN:    int   = 8       # turns between respawns per chain
CHAIN_RESPAWN_CAPITAL:     float = 250.0   # starting gold for respawned agent
CHAIN_RESPAWN_GOV_SUBSIDY: float = 150.0   # additional governor treasury subsidy

# ---------------------------------------------------------------------------
# PLAYER SHIPS  (4.2 Item 5 — ship dispatch)
# ---------------------------------------------------------------------------
SHIP_TRANSIT_TURNS:        int   = 5       # turns at sea before cargo sold + return (default/fallback)
SHIP_FOB_SELL_MARKUP:      float = 1.30    # FOB price × markup = sale price abroad (default/fallback)
SHIP_BASE_CAPACITY:        float = 200.0   # cargo units per basic brigantine
SHIP_DEED_PRICE:           float = 500.0   # cost to purchase a brigantine

# Sailing from Cartagena, one way, in turns. A turn is a week of market (ruling E13), so
# these are weeks at sea. ONE table for the merchant houses (world.TRADE_ROUTES) and the
# player's ships (EXPORT_PORTS below, there and back = twice this). Before 2026-12-04 there
# were two: Havana was 4 turns one way for a merchant house and 4 there and back for the player.
# Read in the sources (docs/archive/reviews/2026-12/2026-12-03_sources_benchmarks-read.md): Cartagena to
# Havana about two weeks; Spain to Cartagena about seven weeks. Not sourced, kept as they
# were: Portobelo, Maracaibo, Veracruz, Lima.
SAILING_TURNS: dict = {
    "portobelo": 2,
    "havana":    2,
    "maracaibo": 3,
    "veracruz":  3,
    "lima":      5,
    "sevilla":   7,
}

# Export ports — each port has transit_turns (round trip) and price_mult (vs FOB).
# price_mult stacks on top of the base FOB price (not SHIP_FOB_SELL_MARKUP).
EXPORT_PORTS: dict = {
    "havana":     {"label": "La Habana",      "transit_turns": 2 * SAILING_TURNS["havana"],    "price_mult": 1.25},
    "portobelo":  {"label": "Portobelo",      "transit_turns": 2 * SAILING_TURNS["portobelo"], "price_mult": 1.20},
    "veracruz":   {"label": "Veracruz",       "transit_turns": 2 * SAILING_TURNS["veracruz"],  "price_mult": 1.35},
    "sevilla":    {"label": "Sevilla",        "transit_turns": 2 * SAILING_TURNS["sevilla"],   "price_mult": 1.65},
    "lima":       {"label": "Lima (Callao)",  "transit_turns": 2 * SAILING_TURNS["lima"],      "price_mult": 1.50},
}

# ---------------------------------------------------------------------------
# HAPPINESS
# ---------------------------------------------------------------------------
# Overall happiness is a rolling weighted average across the three strata.
# It feeds back into the labour pool (hungry workers are less productive)
# and gates population growth.

HAPPINESS_HIGH_THRESHOLD:   float = 0.80   # above → labour bonus
HAPPINESS_LOW_THRESHOLD:    float = 0.60   # below → labour penalty
HAPPINESS_CRIT_THRESHOLD:   float = 0.40   # below → critical penalty + unrest
HAPPINESS_LABOUR_HIGH:      float = 0.10   # +10% labour pool when very happy
HAPPINESS_LABOUR_LOW:       float = -0.10  # -10% labour pool when unhappy
HAPPINESS_LABOUR_CRIT:      float = -0.25  # -25% labour pool in crisis
HAPPINESS_ROLL_TURNS:       int   = 3      # exponential rolling average window

# ---------------------------------------------------------------------------
# CITY GROWTH
# ---------------------------------------------------------------------------
# Population grows when all four conditions hold:
#   1. treasury solvent (above reserve floor)
#   2. happiness above GROWTH_HAPPINESS_THRESHOLD
#   3. housing capacity > population   (enforced in Phase B; stubbed as True here)
#   4. trade balance non-negative      (enforced in Phase C; stubbed as True here)

GROWTH_HAPPINESS_THRESHOLD: float = 0.65   # minimum happiness for growth
EMIGRATION_THRESHOLD:       float = 0.35   # happiness below this triggers emigration
EMIGRATION_RATE:            float = 0.02   # 2% leave per consecutive crisis turn
GROWTH_POP_CAP:             int   = 25_000 # absolute population ceiling
MIN_POPULATION:             int   = 500    # city never shrinks below this
GROWTH_RATE_BY_TIER: dict = {              # per-turn fractional population gain
    0: 0.040,   # Aldea     < 1,500  — fast early growth
    1: 0.030,   # Villa     1,500–4,000
    2: 0.020,   # Ciudad    4,000–8,000
    3: 0.015,   # C. Mayor  8,000–15,000
    4: 0.008,   # Metrópoli > 15,000 — slow saturation
}

# Starting housing capacity for the default (full) game (population 8,000).
# Ratio = 8000 / 9500 ≈ 0.84, just above the 0.80 build threshold, so the
# Governor will start accumulating a build fund from turn 1.
# Frontier scenario overrides this to 1,800 (Phase D).
TOWN_HOUSING_CAPACITY_DEFAULT: int = 9_500

# City tier population thresholds (lower bounds)
CITY_TIER_THRESHOLDS: tuple = (0, 1_500, 4_000, 8_000, 15_000)

# ---------------------------------------------------------------------------
# SIMULATION DEFAULTS
# ---------------------------------------------------------------------------

DEFAULT_TURNS:     int = 50
DEFAULT_COMPANIES: int = 59   # full 59-entry engine._DEFAULT_ROSTER: 17 chains
                              # (original 7 + indigo + quina + gold + iron/tools,
                              #  plus 2nd-gen producers and integrated casas for the
                              #  original 4 chains, plus timber, brick, stone and tile,
                              #  plus casabe: 57 before E80, S3).
                              # Was 49 while the roster grew to 54, so the herrería
                              # and the timber and brick houses never spawned.
                              # Use a lower --agents value for a leaner simulation
DEFAULT_SEED:      int = 1700

# ---------------------------------------------------------------------------
# SCENARIO CONFIGS
# ---------------------------------------------------------------------------
# Each scenario is a dict of overrides applied to SimEngine at init.
# Keys match SimEngine / Town / Governor constructor parameters.
#
#   population        — starting town population
#   housing_capacity  — starting housing capacity (Town.housing_capacity)
#   treasury_seed     — Governor starting treasury (PoE)
#   n_agents          — roster size (overrides CLI --agents if scenario is set)
#   roster            — "default" | "frontier" (selects which roster list to use)
#   turns_hint        — suggested turn count for the scenario (informational)
#
# Frontier scenario:
#   Tiny aldea of ~650 souls on a single textile chain.
#   Player must grow to Villa (1,500 pop) within 80 turns by managing
#   tariffs, tax rate, and governor spending priorities.

SCENARIO_CONFIGS: dict = {
    "default": {
        "era":              None,   # None = blended content (see resources.ERAS); 1600 / 1650 / 1780 to filter
        "population":       TOWN_POPULATION,           # 8,000
        "housing_capacity": TOWN_HOUSING_CAPACITY_DEFAULT,  # 9,500
        "treasury_seed":    GOV_TREASURY_SEED,         # 200.0
        "n_agents":         DEFAULT_COMPANIES,         # 59
        "n_merchants":      5,      # F1.3 — five Merchant Casas with starting fleets
        "roster":           "default",
        "turns_hint":       DEFAULT_TURNS,
    },
    "frontier": {
        "population":       650,    # tiny aldea
        "housing_capacity": 700,    # immediately tight (93% full)
        "treasury_seed":    500.0,
        "n_agents":         22,     # full _FRONTIER_ROSTER (19 + cantera, calera, tejar)
        "n_merchants":      2,
        "roster":           "frontier",
        "turns_hint":       80,
    },
}

# ---------------------------------------------------------------------------
# Additional scenario: Ciudad (large city start)
# ---------------------------------------------------------------------------
SCENARIO_CONFIGS["ciudad"] = {
    "population":       4_500,
    "housing_capacity": 5_000,
    "treasury_seed":    5_000.0,
    "n_agents":         DEFAULT_COMPANIES,         # whole default roster (59)
    "n_merchants":      8,
    "roster":           "default",
    "turns_hint":       150,
}

# Era scenario: the default city with only content tagged 1600 or earlier
# (resources.GOOD_ERA_FROM). Later houses are not spawned, later goods are
# neither demanded, stocked nor imported, and tools arrive only as imports.
SCENARIO_CONFIGS["cartagena_1600"] = dict(SCENARIO_CONFIGS["default"], era=1600)

# ---------------------------------------------------------------------------
# LLM AGENT ACTIONS  (agent_actions.py)
# ---------------------------------------------------------------------------
# The brain may issue one ACTION per speaking house.  It is applied through the
# player override hooks and lifted again after AGENT_ACTION_TTL turns.
AGENT_ACTION_TTL:                int   = 3     # turns an agent override stays in force
AGENT_ACTION_MAX_PRICE_STEP:     float = 0.30  # largest single price move (fraction)
AGENT_ACTION_MAX_HEADCOUNT_STEP: int   = 10    # most workers hired/fired by one action

# ── Skill of the hands, per building (buildings/base.py). Off until its effect on the whole city is accepted. ──
SKILLS_ENABLED:          bool  = False
SKILL_MIN:               float = 1.0
SKILL_MAX:               float = 5.0
SKILL_START:             float = 2.0    # every building starts here: at this level output and wages are as before
SKILL_NEW_HAND:          float = 1.5    # the level of a hand just hired: hiring fast lowers the building's average (at 1.0 rule houses never gain skill)
SKILL_OUTPUT_PER_LEVEL:  float = 0.10   # output per hand: +10% per level above SKILL_START, -10% per level below
SKILL_WAGE_PER_LEVEL:    float = 0.06   # wage per hand: +6% per level above SKILL_START
SKILL_OUTPUT_FLOOR:      float = 0.1    # the least output per hand against SKILL_START; with levels 1-5 it never binds (lowest 0.9)
SKILL_WAGE_FLOOR:        float = 0.5    # the least wage per hand against SKILL_START; with levels 1-5 it never binds (lowest 0.94)
QUALITY_PREMIUM:         float = 0.10   # what buyers give for quality: a good one level above SKILL_START may ask 10% more and rank the same
QUALITY_FACTOR_FLOOR:    float = 0.5    # the least a price is divided by for quality; with levels 1-5 and the premium above it never binds (lowest 0.9)
SKILL_LEARN: dict = {"farm": 0.03, "mill": 0.05, "workshop": 0.04}   # levels gained in a turn of work (a year is 4 turns)
AGENT_HIRE_MIN_USE:              float = 0.8   # ...or where the hands already there made less than this share of what they could
AGENT_HIRE_USE_TURNS:            int   = 3     #    over this many turns
AGENT_HIRE_GLUT_TURNS:           int   = 4     # a HIRE is refused where the unsold stock is more than this many turns of what the house has been selling (the rule's own measure, STAFF_GLUT_TURNS, is against what the hands make and spares farms)
AGENT_HIRE_MIN_INPUT_COVER:      float = 1.0   # a HIRE is refused where the input on hand feeds less than this share of what the present hands can make
AGENT_ACTION_DUMP_DISCOUNT:      float = 0.85  # DUMP asks market price × this
AGENT_PROJECT_MAX_TURNS:         int   = 3     # the agent loop's `project` tool plays orders at most this many turns ahead (AGENT_LOOP_DESIGN.md §5)
LOOP_READ_MAX_TURNS:             int   = 20    # the furthest back one of the loop's read tools looks in one call
LOOP_ROWS_MAX:                   int   = 12    # the most rows of orders, sellers or letters one tool answer carries
LOOP_FORM_CHARS:                 int   = 150   # the longest line of an order's form on the loop's page
LOOP_ANSWER_MAX_TURNS_LATE:      int   = 2     # in the live server a loop's answer this many turns behind the city is still carried out; one later is dropped (A31, 8)
LOOP_AFFAIRS_LINES_MAX:          int   = 30    # the most lines the loop's `affairs` tool gives of one subject

# ── Gremios (gremios.py; design doc section 20) ──────────────────────────────
GREMIO_MIN_MEMBERS:       int   = 2     # below this a gremio dissolves
GREMIO_PROPOSAL_TTL:      int   = 6     # turns an unanswered proposal stays open
GREMIO_BREACH_FINE_RATE:  float = 0.50  # share of takings made under the floor, to the treasury
GREMIO_MAX_BREACHES:      int   = 3     # breaches before expulsion
GREMIO_BAN_TURNS:         int   = 12    # turns an expelled house may not rejoin
GREMIO_RULE_JOIN_MIN:     float = 0.95  # a rule-driven house joins if floor >= its own ask × this

# The rule houses' opening moves (ruling A3; Daniel, 2026-12-29: "okey we can do this"). Until now a rule house only
# answered: it joined a guild, lent, and the rule Governor heard cases and petitions, but no rule house proposed a
# guild, asked to borrow, landed contraband, denounced or petitioned, so those answers never fired in a rule-driven
# city. Each opening is given through the same verb and gates as an agent's (agent_actions.rule_house_openers), at
# most one of each kind a turn, and has its own switch. A draw is agent_actions._roll, never the engine's dice.
RULE_GREMIO_ON:          bool  = False  # off until Daniel rules: the guilds alone cost the city about 0.02 of contentment (journal, 2026-12-29)
RULE_GREMIO_PRICE_MULT:  float = 0.80   # a good is "cheap" when its price has averaged this x base or less ...
RULE_GREMIO_TURNS:       int   = 6      # ... over this many turns: its richest rule maker proposes a guild at the makers' dearest ask
RULE_OPENER_EVERY:       int   = 12     # a good's makers (a guild, a petition) try once in this many turns, each good on its own turn
RULE_BORROW_ON:          bool  = True
RULE_BORROW_AMOUNT:      float = 150.0  # what a rule house short of cash (politics RULE_BORROW_CASH) asks of the richest house ...
RULE_BORROW_TURNS:       int   = 8      # ... for this many turns, at the middle of the rule's lending and borrowing rates
RULE_SMUGGLE_ON:         bool  = True
RULE_SMUGGLE_MARGIN:     float = 0.20   # a head who may cheat (fiel.would_cheat) lands an input when contraband is this much under the plaza
RULE_SMUGGLE_QTY:        int   = 20
RULE_SMUGGLE_STOCK_TURNS: float = 2.0   # ... and only while its store holds fewer than this many landings' worth,
#                                         and no landing of its own is within the inquiry's reach (politics SMUGGLE_MEMORY)
RULE_DENOUNCE_ON:        bool  = True
RULE_DENOUNCE_CHANCE:    float = 0.03   # each turn, that a rule maker or user of a good denounces a house with a hidden landing of it
RULE_PETITION_ON:        bool  = True
RULE_PETITION_PRICE_MULT: float = 0.80  # a maker of a good that also comes by sea asks a higher tariff when its price is this cheap
RULE_PETITION_CASH_TURNS: int  = 6      # it gives for the Governor's favour first, keeping this many turns of its costs
RULE_PETITION_TARIFF_MAX: float = 0.30  # ... and asks no more once the tariff on its good stands this high

# ── The Governor's orders and the petitions put to him (petitions.py; design doc section 22) ──
GOV_ORDER_TAX_STEP:     float = 0.01   # largest move of the alcabala in one order (one point)
GOV_ORDER_TAX_MIN:      float = 0.01
GOV_ORDER_TAX_MAX:      float = 0.15
GOV_ORDER_TARIFF_STEP:  float = 0.15   # largest move of one import tariff in one order
GOV_ORDER_TARIFF_MAX:   float = 1.50
GOV_PETITION_TTL:       int   = 8      # turns an unanswered petition stays open
GOV_ORDER_SPEND_MAX_MULT: float = 3.0   # an order's floor of limits; a full chest raises it to the rule's cap (A14)

# ── The obligado del abasto (abasto.py; PLAN_FLEET_WATER_ABASTO_CENSOS.md §4; ECONOMY_REVIEW_2026-12-09.md §8b) ──
# The Cabildo auctions, for a term, the only right and the duty to sell a staple to the town at the price bid.
# The lowest bid at or under the council's ceiling wins; only a house that makes the good may bid (BID <good> <price>).
# Under contract the obligado asks no more than his price and the town buys his before any offer at the same
# price; a rival cheaper than his cap sells first, and what it sells is off his duty. Each turn he owes the
# duty (a share of the town's usual demand for the good, by its buyers, the fleet's people too), on a running
# balance (a shortfall may be made up the next turn); more than a turn's duty behind is a short turn,
# fined (to the Governor's treasury: the money stays in the city), and ABASTO_STRIKES short turns in a term forfeit it.
# One row per staple (Daniel, 2026-12-16, E44: meat first, the machinery for any staple). First guesses.
ABASTO_ON:             bool  = True
ABASTO_GOODS:          dict  = {
    # words: what BID accepts for it; ceiling/floor: the bids allowed, in times its usual price; duty: the share
    # of the town's usual demand (BASE_<GOOD>_DEMAND by buyers) owed each turn; fine: the fine per unit short, in
    # times the contract price.
    # ceiling 1.05: the council's postura is the usual price, so the contract is a brake (at 1.20 the lone bidder
    # fixed meat dearer than the free plaza, 2026-12-17 probe)
    "cured_meat": {"name": "carne", "words": ("carne", "meat", "cured_meat", "tasajo"), "ceiling": 1.05, "floor": 0.75,
                   "duty": 0.40, "fine": 1.00},   # 0.40: the one butcher of 1600 sells the town ~7 a turn (2026-12-17 probe)
    # Water (E60, 2026-12-18): two prices, the bid in the rains and `dry` times it in the dry season
    # (WATER_DRY_SEASONS). With one price the holder sold his cistern dry by the second season and water never grew
    # dear enough for the cisterns to be enlarged. Probe, five seeds x 60 turns: the town's shortfall and the
    # cisterns' sizes level with no contract (what the weather moves), water cheaper in the rains (about 0.67
    # against 0.87 in the third season). dry 2.0 with floor 0.60 made the dry cap 1.20, over the 1.15 at which an
    # owner enlarges his cistern (LAND_INVEST_THRESHOLD). Since E76 (2026-12-21) dry is 3.0, with the dry season's
    # carriers: at the floor the dry cap is 1.80.
    "water":      {"name": "agua", "words": ("agua", "water", "aljibe"), "ceiling": 1.05, "floor": 0.60,
                   "duty": 0.40, "fine": 1.00, "dry": 3.0, "switch": "ABASTO_WATER_ON"},   # 3.0 with the carriers (E76)
}
ABASTO_WATER_ON:       bool  = True   # water's row (E60); off, the abasto is meat's alone, as before (a row's "switch")
ABASTO_TERM:           int   = 4      # turns a contract runs (a year, E13)
ABASTO_CRY_TURNS:      int   = 2      # an auction is open this many turns; while a contract runs it closes the turn it ends
ABASTO_FIRST_CRY:      int   = 2      # the turn the first auction opens
ABASTO_STRIKES:        int   = 3      # short turns in one term that forfeit the contract
ABASTO_BAR_TURNS:      int   = 8      # a forfeited obligado may not bid for that staple for this many turns
ABASTO_RULE_UNDERCUT:  float = 0.05   # a rule-driven maker bids its good's recent price less this share, inside the bounds
# What a house has lately sold the town of a staple, smoothed (the share of this turn in the running figure).
# A rule-driven maker bids only if that covers the duty, and only while the plaza is under the ceiling: one that
# cannot supply took the contract, was fined for empty stalls and lost the gold for his livestock (2026-12-17 probe).
ABASTO_SUPPLY_SMOOTH: float = 0.25

# ── The Fiel Ejecutor (fiel.py; PLAN_FLEET_WATER_ABASTO_CENSOS.md §4; rulings E54-E57) ──
# The tasa and the abasto's contract price are law, not a clamp (E54): a house that OVERCHARGEs a good asks over its
# cap in the plaza, and sells only after the cheaper offers. The regidores take the office in turn, one a turn (E55);
# each turn the officer inspects one seller of a capped good, and a sale over the cap that turn is caught. The fine is
# FIEL_FINE_MULT times what was taken over the cap, to the Governor's treasury (E56), collected FIEL_GRACE_TURNS turns
# after the catch, unless the caught house offers the officer a bribe and he takes it (E57). Pesos.
FIEL_ON:                 bool  = True
FIEL_FINE_MULT:          float = 2.0    # E56: what was taken over the cap, and as much again
FIEL_GRACE_TURNS:        int   = 2      # the fine is collected this many turns after the catch: time to offer a bribe, and to answer it
FIEL_OVERCHARGE_TURNS:   int   = 3      # turns an OVERCHARGE stands (as an agent's PRICE does, AGENT_ACTION_TTL)
# Rule-driven houses, by their head's traits (character.py): a "codicioso" or "astuto" head who is neither "piadoso"
# nor "leal" overcharges a capped good when the plaza went short of it last turn by FIEL_RULE_SHORT of what the town
# asked or more, and, caught, offers the officer FIEL_RULE_BRIBE_SHARE of the fine. A "codicioso" officer who is
# neither takes a bribe of FIEL_RULE_TAKE_SHARE of the fine or more. First guesses, to be tuned by play.
FIEL_RULE_SHORT:         float = 0.10
FIEL_RULE_BRIBE_SHARE:   float = 0.5
FIEL_RULE_TAKE_SHARE:    float = 0.4
FIEL_BRIEF_MAX:          int   = 3      # sellers of capped goods named in the officer's briefing
FIEL_PENNY:              float = 0.005  # a sale over its cap by less than half a centavo is rounding, not a breach
FIEL_RESERVE_AT_TASA:    bool  = True   # the town's reserve sells at no more than the tasa while the office is on (QA 2026-12-18, F2)

# ── The city's water (agua.py, buildings/aljibe.py; PLAN_FLEET_WATER_ABASTO_CENSOS.md §3; ruling E43) ──
# Water is a good. Cisterns (aljibes) catch the rains of the wet season and are sold down through the dry
# one (seasons 1-2, January to June, a turn being a season, E13; the real dry months, December to April, fall mostly there); water-carriers bring dearer water from
# the mainland, and their pay goes to the poor. Every class buys it first, at almost any price
# (BASE_WATER_DEMAND, DEMAND_ELASTICITY_WATER above; a row of each class's basket and a need of its own).
# Off: no water is asked, sold or caught, and the aljibe houses are not founded. First guesses, 2026-12-17.
WATER_ON:               bool  = True
WATER_DRY_SEASONS:      tuple = (1, 2)    # January-June by the turn's season: the dry months and the first rains' wait
WATER_RAIN_ROLL_SEASON: int   = 3         # the year's rain is drawn when the rains begin
WATER_YEAR_RAIN_MEAN:   float = 1.0       # one draw a year for the whole city: a dry year fills every cistern less
WATER_YEAR_RAIN_STD:    float = 0.30
WATER_YEAR_RAIN_MIN:    float = 0.30
WATER_YEAR_RAIN_MAX:    float = 1.60
# The cistern. `land` is its size: it holds UNITS_PER_SIZE and catches CATCH_PER_SIZE a year of usual rain
# for each unit of size, by season in the shares of FILL_BY_SEASON (seasons 1..4).
ALJIBE_UNITS_PER_SIZE:  float = 10.0
ALJIBE_CATCH_PER_SIZE:  float = 25.0
ALJIBE_FILL_BY_SEASON:  tuple = (0.0, 0.10, 0.40, 0.50)
ALJIBE_HANDS_PER_SIZE:  float = 0.5       # hands to draw and carry its water
ALJIBE_START_FULL:      float = 0.80      # how full a founded cistern starts (turn 1 is in the dry season)
# A rule-driven owner keeps back this share of the cistern after selling, by season: full going into the dry
# season, the rest through it, nothing on its last turn.
ALJIBE_KEEP_BY_SEASON:  tuple = (0.45, 0.0, 0.30, 0.85)
ALJIBE_DRY_MARKUP:      float = 1.0       # in the dry season its ask rises by this share as the cistern empties
ALJIBE_GLUT_CUT:        float = 0.40      # rain that will run off unsold is offered up to this share cheaper
# The houses of the 1600 city that own a cistern (agua.ROSTER), each of this size.
ALJIBE_ROSTER_SIZE:     int   = 4
# While water is dear (LAND_INVEST_THRESHOLD) and the cistern under half full, its owner enlarges it by one unit of size,
# paid to the masons (construction), at most LAND_MAX_FIELDS, then waits FARMER_COMMIT_TURNS: a city that grows needs
# more cistern. False: the cisterns keep the size they were founded with.
ALJIBE_GROWS:           bool  = True
ALJIBE_GROW_COST:       float = 80.0   # one unit of size: as LAND_COST_PER_FIELD, but paid in the city
ALJIBE_MATERIAL:        str   = "stone"   # a cistern is a stone tank, whoever builds it (Daniel, 2026-12-17, E50)
ALJIBE_GROW_BELOW:      float = 0.5    # ...and only while the cistern holds less than this share of its size
# A year's rain under WATER_DRY_YEAR of the usual is a dry year, over WATER_WET_YEAR a wet one (the briefing's words).
WATER_DRY_YEAR:         float = 0.8
WATER_WET_YEAR:         float = 1.2
# A house that holds only cisterns hands this share of each turn's profit to its owner household (high stratum), in
# place of AGENT_PROFIT_HIGH_FRAC: it has no inputs to buy, and the money it kept left circulation (agua.profit_draw_frac).
ALJIBE_PROFIT_DRAW:     float = 0.85
# The water-carriers (aguadores): at most AGUADOR_SHARE of the town's usual demand a turn, at AGUADOR_PRICE_MULT
# of water's usual price; what they sell is paid to the poor stratum (ledger.household).
AGUADOR_SHARE:          float = 0.50
AGUADOR_PRICE_MULT:     float = 2.0
# The dry season (Daniel, 2026-12-21, E76: "water should be way scarcer on dry season"): the mainland's springs and wells
# run low too, so in WATER_DRY_SEASONS the carriers bring AGUADOR_DRY_SHARE of the usual demand at AGUADOR_DRY_PRICE_MULT,
# and a cistern loses ALJIBE_DRY_LOSS of what it holds each dry turn (evaporation, leaks, its owners' own households).
# Aimed at the poor getting about 70% of their water in the driest turn of a usual year (E76): season 1, January to
# March, as season 2 has the first rains (ALJIBE_FILL_BY_SEASON). The loss is large because the owners enlarge their
# cisterns while water is dear (ALJIBE_GROWS, to LAND_MAX_FIELDS): at 0.15 the poor still got 0.99; 0.42 gives about
# 0.63-0.74 in a usual year and 0.41-0.51 in a dry one, with the needs on (six seeds, QA; ECONOMY_JOURNAL.md). First figures.
AGUADOR_DRY_SHARE:      float = 0.25
AGUADOR_DRY_PRICE_MULT: float = 3.0
ALJIBE_DRY_LOSS:        float = 0.42
# The ships' water (aguada; Daniel, 2026-12-18, E61): on its last turn in port the fleet takes water for the run to
# Havana, where the fleets watered again: AGUADA_WEEKS weeks for its FLEET_PEOPLE at the town's rate a head
# (BASE_WATER_DEMAND for DEMAND_SCALE_POP a week) -- 60 units for 4,000; the town buys about 80 a turn (seed 1700, 1586 start). It buys
# after the town, what the market left, cheapest first at each seller's ask, cisterns and carriers alike, with money
# from abroad. It is not the town's water: no part of an obligado's duty.
AGUADA_ON:              bool  = True
AGUADA_WEEKS:           float = 3.0

# ── Censos: the convent as lender (censos.py; PLAN_FLEET_WATER_ABASTO_CENSOS.md §5; rulings E41, E52) ──
# A house borrows from the convent's fund against one of its buildings (CENSO <building> <pesos>). Interest without
# end, no due date, until the house redeems the principal (REDIMIR <building>). CENSO_ARREARS_TURNS turns with interest
# unpaid, or the house's quiebra, and the convent takes the building and sells it at auction (remate): the highest bid
# wins; the convent keeps what it is owed and the rest goes back to the old owner. Unsold, it stands idle in the
# convent's hands and is cried again, cheaper. The interest pays the clergy (middle stratum) and church works (their
# hands: poor stratum). The fund is the convent's, not a house's: it never trades, hires or fails (E52).
# Off: no censo is offered, taken or collected, and the fund is not founded. First guesses, 2026-12-17.
CENSOS_ON:                  bool  = True
CENSO_LENDER:               str   = "Convento de San Francisco"   # (?) the Franciscans, in the city since the 1550s; as lender a game choice
CENSO_FUND_START:           float = 3000.0   # the convent's fund at the start of a world (E52): counted in the money stock
CENSO_RATE:                 float = 0.0714 / 4   # a turn: the legal censo, 7.14% a year until 1608 ("a 14 el millar"); 4 is TURNS_PER_YEAR, set below (a test holds them together)
CENSO_MIN:                  float = 25.0     # the smallest censo the convent takes
CENSO_MAX_SHARE:            float = 0.50     # of the building's appraisal
CENSO_FIELD_VALUE:          float = 50.0     # a farm's field in the appraisal (its works are valued as the licence values them)
CENSO_DAMAGED_SHARE:        float = 0.50     # a damaged building's works count at this share; a razed one is not taken in pledge
CENSO_FUND_KEEP:            float = 0.0      # the convent lends down to this much in its fund
CENSO_PAY_RESERVE:          float = 0.0      # a censo is a charge on the building: paid before the house keeps a float (20, as LOAN_RESERVE: 7.50 houses a seed failed or left with none, against 6.17; tools/censo_probe.py)
CENSO_ARREARS_TURNS:        int   = 4        # a year of interest unpaid (arrears of 4 turns' interest) and the convent takes the building
CENSO_CLERGY_SHARE:         float = 0.50     # of the interest, to the clergy (middle stratum); the rest to church works (poor)
# The remate of a seized building: cried for CENSO_REMATE_TURNS turns, from a floor of CENSO_REMATE_FLOOR_SHARE of its
# appraisal (two thirds, as in an execution sale). Unsold, it waits CENSO_RECRY_TURNS and is cried again with the floor
# lowered by CENSO_REMATE_FLOOR_STEP, down to CENSO_REMATE_FLOOR_MIN of the appraisal.
CENSO_REMATE_TURNS:         int   = 2
CENSO_REMATE_FLOOR_SHARE:   float = 2.0 / 3.0
CENSO_RECRY_TURNS:          int   = 4
CENSO_REMATE_FLOOR_STEP:    float = 0.80
CENSO_REMATE_FLOOR_MIN:     float = 0.25
# Rule-driven houses, through the same gates: a house under CENSO_RULE_CASH in hand takes a censo on its best unpledged
# building (one open censo a house), if over the last CENSO_RULE_INCOME_TURNS turns its cash grew on average by at least
# the censo's interest: a censo bridges a dip, it is not given to a house that loses money (six seeds without that test:
# 7 houses a seed lost their only building for interest unpaid, tools/censo_probe.py, 2026-12-17). A house redeems when
# it holds what it owes and CENSO_RULE_REDEEM_KEEP more. The richest
# rule house with the floor and RULE_WORKS_CASH_TURNS of its running costs in hand bids the floor at a remate: one that
# already runs that trade, or else one that runs a building of that kind.
CENSO_RULE_CASH:            float = 100.0
CENSO_RULE_MAX_OPEN:        int   = 1
CENSO_RULE_INCOME_TURNS:    int   = 8        # two years
CENSO_RULE_REDEEM_KEEP:     float = 800.0
CENSO_OFFER_MAX:            int   = 2        # remates offered in one house's briefing
CENSO_BID_STEP:             float = 1.0      # pesos: the least a briefing offers above the best bid, and a remate's least floor
CENSO_BRIEF_MAX:            int   = 2        # censos a briefing shows, the nearest to seizure first (with their REDIMIR); the rest are counted (QA 2026-12-17, F1)

# ── People and families (people.py; docs/agents/AGENTS_AND_WORLD.md section 10) ─────────────────────
# The calendar's clock (ruling E13). Read by the people module, the Cabildo, the residencia, the yearly
# marriage round in the engine and the calendar's events.
TURNS_PER_YEAR:          int   = 4      # the calendar moves a season each turn (ruling E13)

# ── The calendar's own events (events.py). Ruled 2026-12-04: scheduled by the year, not
# drawn at random each turn. Seasons count 1..TURNS_PER_YEAR; turn 1 is season 1. ──
CALENDAR_HOLY_WEEK_SEASON: int   = 2      # spring: every year
# Holy Week halts work and trade, not eating (Daniel, 2026-12-22: "Halts work, not eating"): what the
# households ask of the needs in EVENT_FOOD_NEEDS is multiplied by this, not by the week's demand cut (0.3).
# Before, the cut fell on food too, and the needs counted it as hunger: basic food met 0.3 one turn in four.
HOLY_WEEK_FOOD_MULT:       float = 1.0
EVENT_FOOD_NEEDS:          tuple = ("basic_food",)   # the needs an event's food_mult governs (water follows the bodies)
CALENDAR_FLEET_SEASON:     int   = 3      # left Spain mostly April-May, about seven weeks out, left Cartagena June-August:
                                          # in port in summer (sources note, S19 p. 21-22). It was 4 until the review of
                                          # 2026-12-04: that rested on a summary nobody had read. Daniel may move it
CALENDAR_FLEET_ODDS:       float = 0.65   # the Tierra Firme fleet made 64 round trips in the 98 years 1550-1647
# ── The fleet's people (E42; town.py, events.py; PLAN_FLEET_WATER_ABASTO_CENSOS.md §2) ──
# While the fleet is in, its sailors, soldiers, passengers and merchants are ashore: they buy as their
# class, lodge, and sail with what they did not spend. The city of c. 1600 had 4,000-6,000 settled people
# and 10,000-15,000 with the galleons in; the game's town is 8,000 and the fleet brings 4,000 (Daniel, 2026-12-16).
FLEET_PEOPLE:          int   = 4_000
FLEET_PEOPLE_SHARE:    dict  = {"poor": 0.80, "middle": 0.15, "high": 0.05}   # sailors and soldiers; officers and passengers; fleet merchants. First guess
# Money each visitor brings for each turn of the stay, by class. First guess, from a rule run (seed 1700,
# 40 turns, 2026-12-16): a resident spends about 0.15 a turn if poor, 0.25-0.35 if middle, 0.9 if high.
FLEET_PURSE_PER_HEAD:  dict  = {"poor": 0.20, "middle": 0.40, "high": 1.20}
FLEET_LODGED_SHARE:    float = 0.50   # the share who sleep ashore (the rest aboard): they press on housing and rents
FLEET_FEVER_CHANCE:    float = 0.15   # chance the fleet's landing starts a yellow-fever outbreak, times (1 + slum index). First guess
MAJORITY_AGE:            int   = 20     # a son may head the house
MARRIAGE_AGE_MEN:        int   = 18
MARRIAGE_AGE_WOMEN:      int   = 15
# Yearly chance of death by age (upper bound of the band, chance). First guesses, to be tuned.
MORTALITY_BY_AGE:        list  = [(14, 0.015), (39, 0.01), (54, 0.02), (64, 0.05), (200, 0.12)]
MORTALITY_FEVER_MULT:    float = 3.0    # in a year of yellow fever
BIRTH_CHANCE_PER_YEAR:   float = 0.22   # per wife of forty or under
MARRIAGE_MAX_DOWRY_CASH: float = 0.50   # a dowry may take at most this share of the bride's house's cash
MARRIAGE_RULE_DOWRY_MIN: float = 0.05   # a rule-driven groom's house wants a dowry of at least this share of its own cash
MARRIAGE_RULE_DOWRY_MAX: float = 0.20   # a rule-driven bride's house pays at most this share of its cash

MARRIAGE_RULE_PROPOSE_CHANCE: float = 0.35   # yearly chance that a rule-driven house with a son of age seeks a bride
MARRIAGE_RULE_DOWRY_ASK:  float = 0.10       # the dowry it asks, as a share of the bride's house's cash
BOOK_MAX_ENTRIES:         int   = 20    # the latest entries each list of the family's book keeps (marriages,
                                        # successions, probanzas); its counts are never capped (A29 (3), 2026-12-22)
                                        # Also the lines a house's card keeps of what it seeks (cards.py, A29 (2))
CARD_SEEK_MAX_CHARS:      int   = 140   # a house's line on its public card, what it seeks (SEEK; cards.py, A29 (2))

# ── Calidad: nación, lineage and limpieza de sangre (people.py; docs/core/SOCIETY_FAITH_INQUISITION.md, S1). First guesses. ──
# Drawn with the lineage's own dice: the families' births and deaths are unchanged.
NACION_SHARES:          dict  = {"castellana": 0.40, "andaluza": 0.25, "vizcaína": 0.10, "canaria": 0.08, "criolla": 0.12, "portuguesa": 0.05}
NUEVO_SHARE_PORTUGUESA: float = 0.60   # households of New Christian descent among the Portuguese nación (decision 5, proposed)
NUEVO_SHARE_OTHER:      float = 0.06   # among the rest
SECRETO_SHARE:          float = 0.30   # of New Christian households, those that keep Jewish practice in secret (decision 5, proposed)
FAMA_START_NUEVO:       list  = [("nuevo", 0.45), ("se murmura", 0.35), ("limpio", 0.20)]   # what the city believes at the start
FAMA_START_VIEJO:       list  = [("limpio", 0.92), ("se murmura", 0.08)]                    # a false rumour can stain an old Christian
PROBANZA_COST:          float = 60.0   # notary and witnesses, paid to the middle households
PROBANZA_TURNS:         int   = 2      # turns before the proof is read
PROBANZA_BRIBE_MIN:     float = 120.0  # pesos to the witnesses that make them swear to a clean line that is not
PROBANZA_EXPOSE_ON_SPY: float = 0.35   # chance that looking into a house's books uncovers a bought proof
PROBANZA_RULE_CASH_TIMES: float = 3.0  # a rule house has its blood proved only with this many times the cost in cash
BRIEFING_KIN_MAX:       int   = 6      # kin by marriage listed in a house's "blood and name" lines (A18: every list capped)
MARRIAGE_FAMA_DOWRY_MULT: dict = {"limpio": 1.0, "se murmura": 2.0, "nuevo": 4.0}   # a rule house asks this much more dowry of a bride's house
CABILDO_FAMA_PENALTY:   dict  = {"limpio": 0.0, "se murmura": 1.0, "nuevo": 3.0}    # weight against a candidate in a rule voter's leaning

# ── The Governor's residencia (residencia.py; docs/agents/AGENTS_AND_WORLD.md B5). First guesses. ──
RESIDENCIA_EVERY_YEARS:        int   = 3      # with 4 turns a year: an audit every 12 turns
RESIDENCIA_FAILS_TO_REMOVE:    int   = 2
RESIDENCIA_MIN_GARRISON_PAID:  float = 0.90
RESIDENCIA_MIN_GUARD:          float = 0.40
RESIDENCIA_MIN_CONTENTMENT:    float = 0.50
RESIDENCIA_MAX_FAILED_HOUSES:  int   = 2
RESIDENCIA_MIN_TURNS_IN_HAND:  float = 0.25   # a treasury that cannot pay a quarter of a turn is empty
RESIDENCIA_MAX_TURNS_IN_HAND:  float = 3.0    # more than three turns of spending lying in the chest is idle money

# ── Messages between agents (messages.py; docs/agents/AGENT_ARCHITECTURE_REVIEW.md step 4) ──
MSG_OFFER_TTL:          int   = 4      # turns an unanswered offer stays open
MSG_MAX_OPEN_OFFERS:    int   = 3      # open offers one agent may have out at once
MSG_MAX_PER_TURN:       int   = 3      # messages one agent may send in one turn
# The letters section of a briefing lists at most this many of the open offers to the
# house (the newest), as it lists at most 3 answers and 3 words: any number of houses
# may each have MSG_MAX_OPEN_OFFERS out, so without a cap the briefing had no bound.
BRIEFING_MAX_OPEN_OFFERS: int = 3
# Every other list in a briefing that can grow is capped too (QA 2026-12-04, finding 4: the
# debts and cases had no cap, and 45 open debts took the briefing over its budget). Each list
# shows at most this many items and says how many more there are (glossary.capped / names):
BRIEFING_MAX_DEBTS:   int = 3   # loans the house owes, and again loans it made (the largest first)
BRIEFING_MAX_CASES:   int = 2   # cases before the Governor that name the house
BRIEFING_MAX_RECORDS: int = 3   # other lines of one kind: contraband landings, licences granted or revoked,
                                # Cabildo motions and tasas, goods held by the Crown, inquiries after its books,
                                # daughters married out; the Governor's goods held, by house
BRIEFING_DEALINGS_PUBLIC: int = 1   # lines of "Who you deal with" that candidates and movers may take from the recent (relations.lines_for)
BRIEFING_DEALINGS_COUNTS_CHARS: int = 340   # characters of one dealings line's counts; the counts past it are named, not counted
                                # ("also, not counted: sales, gifts"). Live lines reach 324 (the bake-offs of 14 December); QA 2026-12-22, PR 92 r4
BRIEFING_DEALINGS_LAST_CHARS: int = 100    # characters of the last event a dealings line tells (live up to 88); cut with "..."
BRIEFING_MAX_NAMES:   int = 6   # names in one line: Cabildo candidates, kin, children; the Governor's donors and waiting list
BRIEFING_MAX_GREMIO_NAMES: int = 3   # names in each of the guild tab's lists (members, breaches, a motion's
                                # supporters), the rest counted; a motion's ayes and nays are counted (A30, 2026-12-21)
BRIEFING_MAX_NEEDS:   int = 2   # the town's needs one good meets, in its Need line (N5)
BRIEFING_MAX_NEED_LINES: int = 2   # Need lines in one briefing, one a good, the house's first buildings (N5, QA F1: the bound reaches it)

# ── Intel and lies (intel.py; docs/core/INTEL_AND_LIES.md) ──
INTEL_REVEAL_TURNS:     int   = 3      # turns before a recipient is shown what the books held when it was told
INTEL_TOLERANCE:        float = 0.20   # a claim within this share of the figure (or one unit) matches
INTEL_MAX_CLAIMS_PER_TURN: int = 3     # claims one agent may make in a turn
INTEL_MAX_PRICE:        float = 300.0  # the most a report may be sold for
SPY_COST:               float = 40.0   # pesos, paid to the households (informants), to look into one house's books
SPY_DETECT:             float = 0.25   # chance the target learns who asked
SPY_COOLDOWN:           int   = 3      # turns before the same house may look at the same target again
MSG_DEAL_MAX_CASH_FRACTION: float = 0.5   # a buyer may commit at most this share of its cash to one deal
MSG_RULE_HONRA_STEP:    float = 0.05   # each point of the offerer's name (agent_actions._honra, at most 3 either way) eases or tightens every term a rule-driven house accepts by this share
MSG_RULE_SELL_MIN:      float = 0.95   # a rule-driven seller accepts a price >= its ask × this
MSG_RULE_BUY_MAX:       float = 1.05   # a rule-driven buyer accepts a price <= market × this  # an ordered spending line may reach this × the line's full-effect level
# BUY <input> <stock>: the order may not ask for more than this many turns of
# full-capacity use, nor commit more than this share of the house's cash at
# today's price. Larger asks are cut down to the limit, not refused.
AGENT_BUY_MAX_TURNS_OF_USE:      float = 6.0
AGENT_BUY_MAX_CASH_FRACTION:     float = 0.50
# Standing of a house = cash + stock at today's price × this. Stock is not money
# until it sells: at 1.0 an agent could climb the table by filling its warehouse.
AGENT_WORTH_STOCK_FACTOR:        float = 0.50

# ── The view and the run's record (not the simulation: nothing here changes a turn) ──
# A stretch of wall under works is drawn as a building site: a stake every this many picture tiles (ashes_view.py).
ASHES_WORKS_STAKE_EVERY:         float = 3.0
# A building's work goes through its houses on the map a few at a time: this share of them is under works at once,
# those already done stand, the rest keep their fire damage until the works reach them (Daniel 2026-12-07: mix the
# burnt and the works over the whole town, not one or the other).
ASHES_WORKS_AT_ONCE:             float = 0.35
# Chimney smoke in the stream view (spectate.py _smoke, docs/view/FX_PLAN.md stage 2): a plume's strength runs from the
# floor to 1 on the log of the value made over a fire, full at this many PoE; a good with neither price nor base
# price is counted at the last figure.
SMOKE_STRENGTH_FLOOR:            float = 0.15
SMOKE_FULL_PLUME_POE:            float = 1000.0
SMOKE_UNPRICED_POE:              float = 1.0
# The stream view's townsfolk follow the city (spectate.py _crowd, FX plan stage 2).  The market fills against the
# city's usual trade: the mean value of the last CROWD_TRADE_MEMORY turns' trades; a turn at the usual reads 0.5,
# twice the usual or more reads 1.  CROWD_FLEETS_FULL fleets home in one turn fill the wharf.
CROWD_TRADE_MEMORY:              int   = 8
CROWD_FLEETS_FULL:               float = 8.0
# The stream view's weather (spectate.py _weather, FX plan stage 4): picture only, the simulation never reads it.
# A turn is a season (ruling E13), season 1 being January-March. Cartagena is dry from December to April and wet
# from May to November, wettest in October-November, with a drier spell (veranillo) about July. First guesses from
# that pattern: the odds that a turn's day has a squall, by season, then how long a squall lasts as a share of the
# turn's day.
RAIN_ODDS_BY_SEASON:             tuple = (0.05, 0.35, 0.55, 0.75)
RAIN_SQUALL_LENGTH:              tuple = (0.10, 0.30)
RAIN_SECOND_SQUALL_ODDS:         float = 0.3
# The run's record (run_record.py) saves the whole world every this many turns (0: only at the end).
RECORD_SAVE_EVERY:               int   = 10

# ── Shops (tiendas.py; ruling E73, 2026-12-21) ─────────────────────────────────
# The well-off build shops to rent as the town grows, one for TIENDAS_PEOPLE_PER_SHOP people,
# paid from the high stratum's purse: the materials bought from what the market left unsold,
# at the sellers' asks, and the builders' labour. Shops wear like dwellings. Money moves inside
# the city. The town starts with its share of shops standing. First guesses.
TIENDAS_ON:               bool  = True
TIENDAS_PEOPLE_PER_SHOP:  int   = 200
TIENDAS_BILL:             dict  = {"cut_timber": 1.0, "fired_brick": 2.0, "teja": 2.0, "cal": 1.0}
TIENDAS_LABOUR:           float = 15.0     # paid to PAY_STRATUM["construction"]
TIENDAS_NEW_PER_TURN:     int   = 1        # new shops under way at once
TIENDAS_WEAR_RATE:        float = 0.01     # a shop's bill a turn in repairs: rebuilt in about 25 years
TIENDAS_PURSE_SHARE:      float = 0.10     # most of the high purse spent on shops in one turn
TIENDAS_RUIN_BACKLOG:     float = 4.0      # repair bills owed past which a shop falls to ruin
