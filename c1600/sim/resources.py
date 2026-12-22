# -*- coding: utf-8 -*-
"""
c1600/sim/resources.py  --  Cartagena | Resource Definitions
==========================================================
Pure data module — no classes, no logic.

Parametric multi-chain architecture (v5):

  Each CommodityChain defines a 3-stage production pipeline:
    Stage 1  PrimaryProducer  (land + labour + rainfall → raw good)
    Stage 2  Processor        (raw × conversion_s2 → intermediate)
    Stage 3  Finisher         (intermediate × conversion_s3 → finished)

Active chains
─────────────
  TEXTILES_CHAIN : raw_cotton → cloth → clothing   (existing)
  SPIRITS_CHAIN  : sugar_cane → molasses → rum     (new)
  TIMBER_CHAIN   : timber_log → cut_timber         (2-stage; Governor consumes)
  BRICK_CHAIN    : clay → fired_brick              (2-stage; Governor consumes)
  STONE_CHAIN    : piedra → cal                    (2-stage; piedra also used as stone)
  TILE_CHAIN     : clay → teja                     (2-stage; shares clay with BRICK_CHAIN)

Adding a third chain (e.g. LEATHER_CHAIN) requires only:
  1. New Commodity entries in RESOURCES + BASE_PRICES + RECIPES
  2. A new CommodityChain(...) instance in CHAINS
  3. New roster entries in engine._DEFAULT_ROSTER
  Everything else (Market, Town, Governor, HTML) is chain-agnostic.
"""

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# COMMODITY CHAIN DATACLASS
# ---------------------------------------------------------------------------

@dataclass
class CommodityChain:
    """
    Describes one 3-stage vertical production chain.

    Attributes
    ----------
    name            : internal key, e.g. "textiles"
    label           : display label for reports/HTML
    raw             : Stage-1 output commodity key, e.g. "raw_cotton"
    intermediate    : Stage-2 output commodity key, e.g. "cloth"
    finished        : Stage-3 output commodity key, e.g. "clothing"
    conversion_s2   : raw units consumed per 1 intermediate batch
    workers_s2      : workers required per Stage-2 batch
    conversion_s3   : intermediate units consumed per 1 finished batch
    workers_s3      : workers required per Stage-3 batch
    slave_intensity : 0.0–1.0 — fraction of labour supplied by enslaved workers;
                      feeds into slave-tension calculation in the HTML report
    faction_primary : faction that benefits from Stage-1 revenue (Hacendados etc.)
    """
    name:            str
    label:           str
    raw:             str
    intermediate:    str
    finished:        str
    conversion_s2:   int   = 2
    workers_s2:      int   = 2
    conversion_s3:   int   = 2
    workers_s3:      int   = 3
    slave_intensity:  float = 0.3
    faction_primary:  str   = "hacendados"
    yield_per_field:  float = 1.0    # units of raw good per field per turn (base, ×rainfall)
    price_ceil_mult:  float = 2.00   # ask_price ≤ base_price × this (prevents bubbles)


# ---------------------------------------------------------------------------
# RESOURCE REGISTRY
# ---------------------------------------------------------------------------

RESOURCES: list = [
    # ── Textiles chain ─────────────────────────────────────────────────────
    "raw_cotton",     # Stage-1: field crop — PrimaryProducer → Processor
    "cloth",          # Stage-2: woven from raw_cotton — Processor → Finisher
    "clothing",       # Stage-3: finished garment — Finisher → Town / Merchant
    # ── Spirits chain ──────────────────────────────────────────────────────
    "sugar_cane",     # Stage-1: plantation crop — PrimaryProducer → Processor
    "molasses",       # Stage-2: processed from sugar_cane — Processor → Finisher
    "rum",            # Stage-3: distilled from molasses — Finisher → Town / Merchant
    # ── Tobacco chain ──────────────────────────────────────────────────────
    "tobacco_leaf",   # Stage-1: cured leaf — PrimaryProducer → Processor
    "cured_tobacco",  # Stage-2: dried & cured — Processor → Finisher
    "cigars",         # Stage-3: rolled cigar — Finisher → Town / Merchant
    # ── Cacao chain ────────────────────────────────────────────────────────
    "cacao_beans",    # Stage-1: dried cacao pods — PrimaryProducer → Processor
    "cacao_paste",    # Stage-2: ground paste — Processor → Finisher
    "chocolate",      # Stage-3: pressed chocolate tablet — Finisher → Town / Merchant
    # ── Grain Food chain ───────────────────────────────────────────────────
    "grain",          # Stage-1: harvested wheat/corn — PrimaryProducer → Processor
    # ── Maize (E80): grown here, eaten as it comes; the poor's staple ───────
    "maize",          # Stage-1: maize — farm → Town (MAIZE_CHAIN, one stage)
    # ── Casabe (E80, S3): yuca grown here, baked into the poor's bread ──────
    "cassava",        # Stage-1: yuca root — farm → casabe-maker (CASSAVA_CHAIN)
    "casabe",         # Stage-2: the yuca flatbread — casabe-maker → Town
    "flour",          # Stage-2: ground from grain — Processor → Finisher
    "bread",          # Stage-3: baked from flour — Finisher → Town / Merchant
    # ── Meat Food chain ────────────────────────────────────────────────────
    "livestock",      # Stage-1: raised cattle/pigs — PrimaryProducer → Processor
    "cured_meat",     # Stage-2: butchered and salted — Processor → Finisher
    "sausages",       # Stage-3: preserved sausages — Finisher → Town / Merchant
    # ── Fish Food chain ────────────────────────────────────────────────────
    "fresh_fish",     # Stage-1: caught at sea — PrimaryProducer → Processor
    "salted_fish",    # Stage-2: salted and dried — Processor → Finisher
    "smoked_fish",    # Stage-3: smoked for preservation — Finisher → Town / Merchant
    # ── Indigo chain ───────────────────────────────────────────────────────
    "raw_indigo",     # Stage-1: Magdalena valley Indigofera tinctoria
    "indigo_cake",    # Stage-2: processed dye cake — Processor → Finisher
    "indigo_dye",     # Stage-3: refined dye — export good & local use
    # ── Quina chain ────────────────────────────────────────────────────────
    "quinine_bark",   # Stage-1: Cinchona officinalis, forest harvest
    "dried_quina",    # Stage-2: dried and sorted bark — Processor → Finisher
    "quina_extract",  # Stage-3: concentrated extract — medical export good
    # ── Gold chain ─────────────────────────────────────────────────────────
    "gold_dust",      # Stage-1: alluvial gold, Chocó/Antioquia/Popayán
    "gold_bar",       # Stage-2: smelted & assayed at Casa de Moneda
    "gold_coin",      # Stage-3: minted coinage — primary Merchant export
    # ── Iron & Tools chain ─────────────────────────────────────────────────
    "iron_ore",       # Stage-1: bog/mountain iron, Andean foothills
    "iron_ingots",    # Stage-2: smelted bar at Casa de Fundición
    "tools",          # Stage-3: finished hand tools — CAPITAL GOOD (bought by Mills/Workshops)
    # ── Construction Materials chain (Timber) ──────────────────────────────
    "timber_log",     # Stage-1: felled log from forests near Magdalena river
    "cut_timber",     # Stage-2: sawn lumber — Aserradero output; Governor uses for housing
    # ── Construction Materials chain (Masonry) ──────────────────────────────
    "clay",           # Stage-1: river clay from Magdalena floodplain deposits
    "fired_brick",    # Stage-2: kiln-fired brick — Horno de Ladrillo output; housing
    # ── Construction Materials chain (Stone and lime) ────────────────────────
    "piedra",         # Stage-1: coral stone quarried on Tierrabomba; also building stone
    "cal",            # Stage-2: lime burned from coral stone — Calera output; mortar
    # ── Construction Materials chain (Tile) ─────────────────────────────────
    "teja",           # Stage-2: fired roof tile from clay — Tejar output; roofs
    # ── City water (plan step 2, ruling E43) ──────────────────────────────
    "water",          # Stage-1 only: rain caught in a cistern (aljibe) — Aljibe → Town
    # ── Imports ────────────────────────────────────────────────────────────
    "fine_linen",     # European luxury good
    "wine_cask",      # Spanish wine, elite consumption
    "paper_bundle",   # Bureaucratic / printing use
]

# ---------------------------------------------------------------------------
# BASE PRICES  (pieces of eight per unit, equilibrium values)
# ---------------------------------------------------------------------------

BASE_PRICES: dict = {
    # ── City water (aljibe.py; plan step 2) ─────────────────────────────────
    # A unit is a week's drinking and cooking water of about 200 people (40 a turn for 8,000). First guess:
    # cheap while the cisterns are full; the water-carriers sell at AGUADOR_PRICE_MULT of it.
    "water":       1.0,
    # ── Textiles chain ──────────────────────────────────────────────────────
    "raw_cotton":  2.0,   # cheap at field — processing adds value
    "cloth":      14.0,   # vara of woven cloth (Mill output)
    "clothing":   40.0,   # finished garment (Weaver output)
    # ── Spirits chain ───────────────────────────────────────────────────────
    "sugar_cane":  1.5,   # bulk plantation crop (cheaper than cotton)
    "molasses":   10.0,   # sweet by-product; 3 cane → 1 molasses (was 4:1 @ 7 PoE; 0.33/w → 2.75/w)
    "rum":        28.0,   # distilled spirit; 2 molasses → 1 rum (raised to absorb new molasses cost)
    # ── Tobacco chain ───────────────────────────────────────────────────────
    "tobacco_leaf":  2.2,   # cured leaf — prized New World export
    "cured_tobacco": 13.0,  # dried & processed; 2 leaf → 1 cured (was 3:1 @ 11 PoE; 2.2/w → 4.3/w)
    "cigars":        38.0,  # luxury finished good; 2 cured → 1 box (margin 12/3 = 4.0/w)
    # ── Cacao chain ─────────────────────────────────────────────────────────
    "cacao_beans":   3.0,   # dried cacao — valuable Mesoamerican crop
    "cacao_paste":   13.0,  # ground paste; 2 beans → 1 paste (was 3:1; 2.0/w → 3.5/w)
    "chocolate":     50.0,  # luxury tablet; 2 paste → 1 chocolate (margin 24/3 = 8.0/w, luxury OK)
    # ── Grain Food chain ────────────────────────────────────────────────────
    "grain":       1.0,   # staple crop, low base value
    "maize":       1.0,   # E80: the poor's staple; the fanega of maize of E12 (UNITS_AND_TIME.md)
    "cassava":     1.0,   # E80, S3: yuca, as maize
    "casabe":      6.0,   # E80, S3: 2 cassava → 1 casabe, 1 worker (margin 4.0/w, as flour's and bread's)
    "flour":       5.0,   # 1 grain → 1 flour, 1 worker (was 2:1 @ 3 PoE; 0.5/w → 4.0/w)
    "bread":      14.0,   # 2 flour → 1 bread, 1 worker (was 8 PoE / 2 workers; 1.0/w → 4.0/w)
    # ── Meat Food chain ─────────────────────────────────────────────────────
    # Cost-up pricing (wage=1.5 PoE/w, overhead=2.0 PoE):
    #   cured_meat: (1×5.0 + 3×1.5 + 2.0) / 2 units = 5.75 cost → ~7.00 at slim margin
    #   sausages:   1×7.0 + 2×1.5 + 2.0           = 12.0 cost → ~14.0 at slim margin
    # Market confirmed: cured_meat settled ~7.6 PoE; sausages ~14.7 PoE after 50 turns.
    "livestock":   5.0,   # valuable asset
    "cured_meat":  7.0,   # 1 livestock → 2 cured_meat; cost-up ≈5.75, market ≈7.6
    "sausages":   14.0,   # 1 cured_meat → 1 sausage;  cost-up ≈12.0, market ≈14.7
    # ── Fish Food chain ─────────────────────────────────────────────────────
    "fresh_fish":  2.5,   # highly perishable
    "salted_fish": 6.0,   # preserved with salt
    "smoked_fish": 15.0,  # preserved and flavored
    # ── Indigo chain ────────────────────────────────────────────────────────
    # Cost-up (wage=1.5, overhead=2.0):
    #   indigo_cake: (3×3.5 + 2×1.5 + 2.0)/1 = 15.5 → 16 PoE
    #   indigo_dye:  (2×16  + 3×1.5 + 2.0)/1 = 40.5 → 42 PoE (export premium)
    "raw_indigo":  3.5,   # Magdalena valley field crop
    "indigo_cake": 16.0,  # 3 raw_indigo → 1 cake
    "indigo_dye":  42.0,  # 2 cakes → 1 refined dye, Catalonian mills premium
    # ── Quina chain ─────────────────────────────────────────────────────────
    # Cost-up:
    #   dried_quina:  (2×5 + 2×1.5 + 2.0)/1 = 15.0 → 16 PoE
    #   quina_extract:(2×16 + 2×1.5 + 2.0)/1 = 37.0 → 40 PoE (inelastic medical demand)
    "quinine_bark": 5.0,  # forest harvest, scarce & dangerous to collect
    "dried_quina":  16.0, # 2 bark → 1 dried (drying/sorting losses)
    "quina_extract":40.0, # 2 dried → 1 extract; near-inelastic European demand
    # ── Gold chain ──────────────────────────────────────────────────────────
    # Gold prices anchored to historical royal assay values (pesos de 8 reales):
    #   gold_dust:  ~80 PoE (raw alluvial, unstandardised, assay discount applied)
    #   gold_bar:   ~175 PoE (assayed at the Casa de Moneda, Bogotá/Popayán)
    #   gold_coin:  ~200 PoE (minted coinage at official exchange — primary export)
    "gold_dust":  80.0,  # unstandardised alluvial gold, traded by weight
    "gold_bar":  175.0,  # smelted bar, assay-stamped, Casa de Moneda output
    "gold_coin": 200.0,  # minted peso de ocho — Merchant export (3 workers; 25/3 = 8.3/w)
    # ── Iron & Tools chain ──────────────────────────────────────────────────
    # Cost-up pricing (WORKER_UPKEEP = 1.5 PoE, overhead = 2.0 PoE):
    #   iron_ore:    field/mine output; traded in bulk from Magdalena valley
    #   iron_ingots: 2× iron_ore + 2 workers → 1 ingot
    #                cost = (2×8 + 2×1.5 + 2) / 1 = 21.0 PoE → ×1.35 = 28.4  →  26.0
    #   tools:       2× iron_ingots + 3 workers → 2 tools (batch of 2)
    #                cost/tool = (2×26 + 3×1.5 + 2) / 2 = 58.5/2 = 29.25 → ×1.35 = 39.5  →  40.0
    "iron_ore":    8.0,   # bulk ore from Andean foothills via Magdalena
    "iron_ingots": 26.0,  # smelted bar, Casa de Fundición output
    "tools":       40.0,  # hand tools — ploughs, axes, chisels; capital good
    # ── Construction Materials — Timber chain ───────────────────────────────
    # Cost-up:
    #   timber_log:  forest harvest, bulk and heavy; cheaper than raw_cotton
    #   cut_timber:  3× logs → 1 timber (sawpit losses);  cost ≈ (3×1.5 + 4×1.5 + 2)/1 = 12.5 → 6.0
    #   (price intentionally low — construction material, not trade good)
    "timber_log":  1.5,  # felled log, riverside landing price
    "cut_timber":  6.0,  # sawn lumber; 2 logs → 1 (was 3:1 / 4 workers → 0.38/w; now 2:1 / 2w → 1.5/w)
    # ── Construction Materials — Masonry chain ──────────────────────────────
    # Cost-up:
    #   clay:       abundant riverside resource, very low base price
    #   fired_brick: 3× clay → 1 brick; cost ≈ (3×0.8 + 2×1.5)/1 = 5.4 → 6.0 PoE (was 4:1 / 3w → 0.43/w)
    "clay":        0.8,  # river clay, dug by hand — cheapest bulk resource
    "fired_brick": 6.0,  # kiln-fired brick; 3 clay + 2 workers (was 4:1 / 3w @ 4.5 PoE; 1.8/w now)
    # ── Construction Materials — Stone and lime chain ───────────────────────
    # Cost-up (wage = 1.5 PoE/w, same rule as fired_brick):
    #   piedra: coral stone cut on Tierrabomba and carried across the bay by
    #           lighter; dearer than a log (1.5) for the cutting and the boat
    #   cal:    2× piedra → 1 lime; cost ≈ (2×2.0 + 2×1.5)/1 = 7.0 → 8.0 PoE
    #           (fuel wood for the kiln not yet an input; the margin covers it)
    "piedra":      2.0,  # coral stone block, landed at the city
    "cal":         8.0,  # quicklime; 2 piedra + 2 workers (margin 1.0 → 0.5/w)
    # ── Construction Materials — Tile chain ─────────────────────────────────
    #   teja:   2× clay → 1 tile lot; cost ≈ (2×0.8 + 2×1.5)/1 = 4.6 → 5.0 PoE
    "teja":        5.0,  # roof tiles; 2 clay + 2 workers (margin 0.4 → 0.2/w, like brick)
    # ── Imports ────────────────────────────────────────────────────────────
    "fine_linen":   60.0,
    "wine_cask":    50.0,
    "paper_bundle": 30.0,
}

# ---------------------------------------------------------------------------
# PRODUCTION RECIPES
# ---------------------------------------------------------------------------
# Schema:
#   inputs     : {resource: units consumed per output batch}
#   workers    : minimum workers to run one batch
#   output_qty : units produced per batch
#   producer   : which agent class runs this recipe (documentation only)

RECIPES: dict = {

    # ── Textiles chain ─────────────────────────────────────────────────────
    "cloth": {
        "inputs":     {"raw_cotton": 2},
        "workers":    2,
        "output_qty": 1,
        "producer":   "Processor[textiles]",
    },
    "clothing": {
        "inputs":     {"cloth": 2},
        "workers":    3,
        "output_qty": 1,
        "producer":   "Finisher[textiles]",
    },

    # ── Spirits chain ──────────────────────────────────────────────────────
    "molasses": {
        "inputs":     {"sugar_cane": 3},   # 3 cane → 1 molasses (was 4; margin 2.75/w)
        "workers":    2,                   # was 3
        "output_qty": 1,
        "producer":   "Processor[spirits]",
    },
    "rum": {
        "inputs":     {"molasses": 2},     # 2 molasses → 1 rum
        "workers":    2,
        "output_qty": 1,
        "producer":   "Finisher[spirits]",
    },

    # ── Tobacco chain ──────────────────────────────────────────────────────
    "cured_tobacco": {
        "inputs":     {"tobacco_leaf": 2}, # 2 leaf → 1 cured (was 3; margin 4.3/w)
        "workers":    2,
        "output_qty": 1,
        "producer":   "Processor[tobacco]",
    },
    "cigars": {
        "inputs":     {"cured_tobacco": 2}, # 2 cured → 1 box of cigars
        "workers":    3,
        "output_qty": 1,
        "producer":   "Finisher[tobacco]",
    },

    # ── Cacao chain ────────────────────────────────────────────────────────
    "cacao_paste": {
        "inputs":     {"cacao_beans": 2},  # 2 beans → 1 paste (was 3; margin 3.5/w)
        "workers":    2,
        "output_qty": 1,
        "producer":   "Processor[cacao]",
    },
    "chocolate": {
        "inputs":     {"cacao_paste": 2},  # 2 paste → 1 chocolate tablet
        "workers":    3,
        "output_qty": 1,
        "producer":   "Finisher[cacao]",
    },

    # ── Grain Food chain ───────────────────────────────────────────────────
    "flour": {
        "inputs":     {"grain": 1},  # 1 grain → 1 flour (was 2:1 / 2 workers; 0.5/w → 4.0/w)
        "workers":    1,             # was 2
        "output_qty": 1,
        "producer":   "Processor[grain]",
    },
    "bread": {
        "inputs":     {"flour": 2},
        "workers":    1,             # was 2; margin (14−10)/1 = 4.0/w
        "output_qty": 1,
        "producer":   "Finisher[grain]",
    },

    # ── Meat Food chain ────────────────────────────────────────────────────
    "cured_meat": {
        "inputs":     {"livestock": 1},
        "workers":    3,
        "output_qty": 2,
        "producer":   "Processor[meat]",
    },
    "sausages": {
        "inputs":     {"cured_meat": 1},
        "workers":    2,
        "output_qty": 1,
        "producer":   "Finisher[meat]",
    },

    # ── Fish Food chain ────────────────────────────────────────────────────
    "salted_fish": {
        "inputs":     {"fresh_fish": 2},
        "workers":    2,
        "output_qty": 2, # assumes salt is a free resource for now
        "producer":   "Processor[fish]",
    },
    "smoked_fish": {
        "inputs":     {"salted_fish": 1},
        "workers":    2,
        "output_qty": 1,
        "producer":   "Finisher[fish]",
    },
    # ── Indigo chain ────────────────────────────────────────────────────────
    "indigo_cake": {
        "inputs":     {"raw_indigo": 3},
        "workers":    2,              # fermentation vats + pressing labour
        "output_qty": 1,
        "producer":   "Processor[indigo]",
    },
    "indigo_dye": {
        "inputs":     {"indigo_cake": 2},
        "workers":    3,              # grinding, refining, specialist skill
        "output_qty": 1,
        "producer":   "Finisher[indigo]",
    },
    # ── Quina chain ─────────────────────────────────────────────────────────
    "dried_quina": {
        "inputs":     {"quinine_bark": 2},
        "workers":    2,              # sorting, drying racks, bundling
        "output_qty": 1,
        "producer":   "Processor[quina]",
    },
    "quina_extract": {
        "inputs":     {"dried_quina": 2},
        "workers":    2,              # decoction and concentration
        "output_qty": 1,
        "producer":   "Finisher[quina]",
    },
    # ── Gold chain ──────────────────────────────────────────────────────────
    "gold_bar": {
        "inputs":     {"gold_dust": 2},
        "workers":    2,              # smelting + assay at Casa de Moneda
        "output_qty": 1,
        "producer":   "Processor[gold]",
    },
    "gold_coin": {
        "inputs":     {"gold_bar": 1},
        "workers":    3,              # assay clerks + mint master + guard (was 1; 25/w → 8.3/w)
        "output_qty": 1,
        "producer":   "Finisher[gold]",
    },
    # ── Iron & Tools chain ──────────────────────────────────────────────────
    "iron_ingots": {
        "inputs":     {"iron_ore": 2},
        "workers":    2,              # smelting — bellows + hammer labour
        "output_qty": 1,
        "producer":   "Processor[iron]",
    },
    "tools": {
        "inputs":     {"iron_ingots": 2},
        "workers":    3,              # blacksmith shaping + finishing (skilled)
        "output_qty": 2,              # batch of 2 tools per production run
        "producer":   "Finisher[iron]",
    },
    # ── Construction Materials — Timber chain ────────────────────────────────
    # ── Casabe (E80, S3) ─────────────────────────────────────────────────────
    "casabe": {
        "inputs":     {"cassava": 2},  # 2 yuca → 1 casabe
        "workers":    1,
        "output_qty": 1,
        "producer":   "Processor[cassava]",
    },
    "cut_timber": {
        "inputs":     {"timber_log": 2},  # 2 logs → 1 stack (was 3:1 / 4 workers → 0.38/w; now 1.5/w)
        "workers":    2,                  # was 4
        "output_qty": 1,
        "producer":   "Processor[timber]",
    },
    # ── Construction Materials — Masonry chain ───────────────────────────────
    "fired_brick": {
        "inputs":     {"clay": 3},   # 3 clay → 1 brick (was 4:1 / 3 workers → 0.43/w; now 1.8/w)
        "workers":    2,             # was 3
        "output_qty": 1,
        "producer":   "Processor[masonry]",
    },
    # ── Construction Materials — Stone and lime chain ────────────────────────
    "cal": {
        "inputs":     {"piedra": 2},  # 2 coral stone → 1 lime (burned in the calera)
        "workers":    2,
        "output_qty": 1,
        "producer":   "Processor[stone]",
    },
    # ── Construction Materials — Tile chain ──────────────────────────────────
    "teja": {
        "inputs":     {"clay": 2},    # 2 clay → 1 lot of roof tiles (same clay as brick)
        "workers":    2,
        "output_qty": 1,
        "producer":   "Processor[tile]",
    },
}

# ---------------------------------------------------------------------------
# CONVENIENCE LOOKUPS
# ---------------------------------------------------------------------------

RAW_MATERIALS: list = [
    "raw_cotton", "sugar_cane", "tobacco_leaf", "cacao_beans",
    "grain", "livestock", "fresh_fish",
    "maize", "cassava",
    "raw_indigo", "quinine_bark", "gold_dust",
    "iron_ore",
    "timber_log", "clay",                   # construction material raws
    "piedra",                               # coral stone (quarry)
]



# Goods that agents can buy from Town endowment (raw materials + early-turn backstops)
TOWN_SUPPLIES: list = [
    "raw_cotton", "cloth",
    "sugar_cane", "molasses",
    "tobacco_leaf", "cured_tobacco",
    "cacao_beans", "cacao_paste",
    "grain", "flour",
    "maize",
    "cassava", "casabe",     # E80, S3: the works' wholesale matching runs over this list (the maker buys the farm's yuca
                             # there; the town holds none); the Crown's tribute casabe sells from the reserve
    "livestock", "cured_meat",
    "fresh_fish", "salted_fish",
    # ── New chain raws flow in from Magdalena endowment ───────────────────
    "raw_indigo", "indigo_cake",
    "quinine_bark", "dried_quina",
    "gold_dust", "gold_bar",
    # ── Iron chain: ore from Magdalena; ingots and tools widely traded ────
    "iron_ore", "iron_ingots",
    "tools",    # capital good — Mills/Workshops buy from smithy or endowment
    # ── Construction materials: Governor + Aserradero/Horno buy/sell these ─
    "timber_log", "cut_timber",
    "clay", "fired_brick",
    "piedra", "cal", "teja",
]

# Goods produced by recipes
PRODUCED_GOODS: list = [r for r in RESOURCES if r in RECIPES]

# ── STAGE-2 PRODUCTS (Processor output) ──────────────────────────────────────
PROCESSOR_PRODUCTS: list = [
    "cloth", "molasses", "cured_tobacco", "cacao_paste",
    "flour", "cured_meat", "salted_fish",
    "indigo_cake", "dried_quina", "gold_bar",
    "iron_ingots",
    "cut_timber", "fired_brick",   # construction material processors
    "cal", "teja",
]

# ── STAGE-3 PRODUCTS (Finisher output) ───────────────────────────────────────
FINISHER_PRODUCTS: list = [
    "clothing", "rum", "cigars", "chocolate",
    "bread", "sausages", "smoked_fish",
    "indigo_dye", "quina_extract", "gold_coin",
    "tools",
    # Note: cut_timber, fired_brick, cal and teja have no finisher — Governor is the terminal consumer
]

# Backward-compat aliases (used by old code references)
MILL_PRODUCTS:   list = ["cloth"]
WEAVER_PRODUCTS: list = ["clothing"]

# ── FINISHED_GOODS ──────────────────────────────────────────────────────────
# Goods produced by any recipe AND not consumed as inputs to other recipes.
_all_inputs: set = {
    inp
    for recipe in RECIPES.values()
    for inp in recipe["inputs"]
}
FINISHED_GOODS: list = [
    r for r in RESOURCES
    if r in RECIPES
    and r not in _all_inputs
]

# Goods that trade on the retail market (Town buys these as consumer goods).
# Multi-tier food demand: Town buys at ALL 3 stages of each food chain,
# reflecting that poor households buy raw goods, middle class buys
# intermediates, and wealthy households buy finished food goods.
RETAIL_GOODS: list = [
    # ── Colonial luxury / export finished goods ──────────────────────────
    "clothing", "rum", "cigars", "chocolate",
    # ── Food chain Stage-3 (finished goods) ──────────────────────────────
    "bread", "sausages", "smoked_fish",
    # ── Food chain Stage-2 (intermediates bought directly by households) ─
    "flour", "cured_meat", "salted_fish",
    # ── Food chain Stage-1 (raw goods bought directly by households) ─────
    "grain", "livestock", "fresh_fish",
    "maize", "casabe",
    # ── Imported goods ───────────────────────────────────────────────────
    "fine_linen", "wine_cask", "paper_bundle",
    # ── City water (bought first: config.WATER_ON) ───────────────────────
    "water",
]

# Goods that trade on the wholesale market (Finisher buys from Processor)
WHOLESALE_GOODS: list = ["cloth", "molasses", "cured_tobacco", "cacao_paste", "flour", "cured_meat", "salted_fish"]

# Stage-1 outputs (PrimaryProducer produces these)
FARM_OUTPUTS: list = [
    "raw_cotton", "sugar_cane", "tobacco_leaf", "cacao_beans",
    "grain", "livestock", "fresh_fish",
    "maize", "cassava",
    "raw_indigo", "quinine_bark", "gold_dust",
    "iron_ore",
    "timber_log", "clay",    # construction raw materials
    "piedra",                # coral stone (quarry)
    "water",                 # rain caught in a cistern (aljibe)
]

# ── TRADEABLE_GOODS ──────────────────────────────────────────────────────────
# ALL goods Merchants can purchase locally and ship to other cities.
TRADEABLE_GOODS: list = [
    "raw_cotton",   # bulk agricultural export
    "cloth",        # intermediate textile (Cartagena → Havana)
    "clothing",     # finished garment (highest margin textiles)
    "sugar_cane",   # bulk plantation export
    "molasses",     # intermediate spirits
    "rum",          # finished spirit (high export value, Port Royal premium)
    "tobacco_leaf", # raw leaf export (high-value New World crop)
    "cured_tobacco",# processed leaf (Cartagena → Sevilla)
    "cigars",       # luxury cigar (highest margin tobacco)
    "cacao_beans",  # raw beans export
    "cacao_paste",  # intermediate cacao
    "chocolate",    # luxury tablet (most valuable finished good)
    "grain",
    "flour",
    "bread",
    "maize",
    "livestock",
    "cured_meat",
    "sausages",
    "fresh_fish",
    "salted_fish",
    "smoked_fish",
    # ── Indigo chain ──────────────────────────────────────────────────────
    "raw_indigo",   # bulk dye-crop from Magdalena valley
    "indigo_cake",  # intermediate — Cartagena → Sevilla
    "indigo_dye",   # refined dye — highest export value
    # ── Quina chain ───────────────────────────────────────────────────────
    "quinine_bark", # raw forest harvest
    "dried_quina",  # sorted bark — medical good
    "quina_extract",# concentrated extract — premium medical export
    # ── Gold chain ────────────────────────────────────────────────────────
    "gold_dust",    # alluvial gold from Chocó / Antioquia
    "gold_bar",     # assayed bar, Casa de Moneda
    "gold_coin",    # minted peso de ocho — primary hard-currency export
    # ── Iron & Tools chain ────────────────────────────────────────────────
    "iron_ore",     # bulk ore — Andean foothills via Magdalena
    "iron_ingots",  # smelted bar — export good and local capital input
    "tools",        # capital good (ploughs, axes, chisels) — bought by Mills & Workshops
    # ── Imports ────────────────────────────────────────────────────────────
    "fine_linen",
    "wine_cask",
    "paper_bundle",
]


# ---------------------------------------------------------------------------
# COMMODITY CHAIN INSTANCES
# ---------------------------------------------------------------------------

TEXTILES_CHAIN = CommodityChain(
    name             = "textiles",
    label            = "Textiles",
    raw              = "raw_cotton",
    intermediate     = "cloth",
    finished         = "clothing",
    conversion_s2    = 2,    # 2 raw_cotton → 1 cloth
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 cloth → 1 clothing
    workers_s3       = 3,
    slave_intensity  = 0.30,
    faction_primary  = "hacendados",
    yield_per_field  = 1.0,
    price_ceil_mult  = 2.00,
)

SPIRITS_CHAIN = CommodityChain(
    name             = "spirits",
    label            = "Aguardiente",
    raw              = "sugar_cane",
    intermediate     = "molasses",
    finished         = "rum",
    conversion_s2    = 4,    # 4 sugar_cane → 1 molasses (high conversion cost)
    workers_s2       = 3,
    conversion_s3    = 2,    # 2 molasses → 1 rum
    workers_s3       = 2,
    slave_intensity  = 0.80, # sugar/rum were the most slave-intensive industries
    faction_primary  = "hacendados",
    yield_per_field  = 1.2,  # sugar_cane yields more bulk per field
    price_ceil_mult  = 2.00,
)

TOBACCO_CHAIN = CommodityChain(
    name             = "tobacco",
    label            = "Tabaco",
    raw              = "tobacco_leaf",
    intermediate     = "cured_tobacco",
    finished         = "cigars",
    conversion_s2    = 3,    # 3 leaf → 1 cured (drying losses)
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 cured → 1 box of cigars
    workers_s3       = 3,
    slave_intensity  = 0.60, # significant but less than sugar
    faction_primary  = "hacendados",
    yield_per_field  = 0.9,  # leaf is lighter/less bulk than cotton
    price_ceil_mult  = 2.00,
)

CACAO_CHAIN = CommodityChain(
    name             = "cacao",
    label            = "Cacao",
    raw              = "cacao_beans",
    intermediate     = "cacao_paste",
    finished         = "chocolate",
    conversion_s2    = 3,    # 3 beans → 1 paste (roasting + grinding)
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 paste → 1 chocolate tablet
    workers_s3       = 3,
    slave_intensity  = 0.50,
    faction_primary  = "hacendados",
    yield_per_field  = 0.8,  # cacao trees yield less bulk per field
    price_ceil_mult  = 2.00,
)

GRAIN_CHAIN = CommodityChain(
    name             = "grain",
    label            = "Alimentos",
    raw              = "grain",
    intermediate     = "flour",
    finished         = "bread",
    conversion_s2    = 2,
    workers_s2       = 2,
    conversion_s3    = 2,
    workers_s3       = 2,
    slave_intensity  = 0.10, # staple food, less intensive
    faction_primary  = "hacendados",
    yield_per_field  = 1.5,  # grain is a high-yield crop
    price_ceil_mult  = 3.00, # food can have higher ceilings
)

# Maize (E80, docs/core/STAPLES_DESIGN.md, step S1): grown here and eaten as it comes, the poor's staple;
# one stage, as water's (intermediate and finished name the same good). It takes the price grain
# carried as the fanega of maize of E12 (1.0); its yield is its own (below), six times wheat's.
MAIZE_CHAIN = CommodityChain(
    name             = "maize",
    label            = "Maíz",
    raw              = "maize",
    intermediate     = "maize",
    finished         = "maize",
    conversion_s2    = 1,                  # unused
    workers_s2       = 0,
    conversion_s3    = 1,                  # unused
    workers_s3       = 0,
    slave_intensity  = 0.10,
    faction_primary  = "hacendados",
    yield_per_field  = 9.0,                # maize yields many times what wheat does; the poor's food need is
                                           # a value at base prices, and maize at 1.0 must carry what bread at 14 did
    price_ceil_mult  = 2.50,
)

# Casabe (E80, step S3): yuca grown here and baked into casabe, the flatbread of the coast's poor. Two stages,
# as timber's: the casabe-maker sells to the households (no finisher).
CASSAVA_CHAIN = CommodityChain(
    name             = "cassava",
    label            = "Casabe",
    raw              = "cassava",
    intermediate     = "casabe",
    finished         = "casabe",           # 2-stage: no finisher — the households buy it
    conversion_s2    = 2,                  # 2 yuca → 1 casabe (grated, pressed, baked on the budare)
    workers_s2       = 1,
    conversion_s3    = 1,                  # unused
    workers_s3       = 0,
    slave_intensity  = 0.10,
    faction_primary  = "hacendados",
    yield_per_field  = 9.0,                # as maize: a value at base prices carries the poor's food need
    price_ceil_mult  = 2.50,
)

MEAT_CHAIN = CommodityChain(
    name             = "meat",
    label            = "Carne",
    raw              = "livestock",
    intermediate     = "cured_meat",
    finished         = "sausages",
    conversion_s2    = 1,
    workers_s2       = 3,
    conversion_s3    = 1,
    workers_s3       = 2,
    slave_intensity  = 0.20,
    faction_primary  = "hacendados",
    yield_per_field  = 0.5, # livestock has lower "yield" per field (grazing land)
    price_ceil_mult  = 2.50,
)

FISH_CHAIN = CommodityChain(
    name             = "fish",
    label            = "Pescado",
    raw              = "fresh_fish",
    intermediate     = "salted_fish",
    finished         = "smoked_fish",
    conversion_s2    = 2,
    workers_s2       = 2,
    conversion_s3    = 1,
    workers_s3       = 2,
    slave_intensity  = 0.05,
    faction_primary  = "pescadores", # new faction
    yield_per_field  = 1.2, # Represents a standard catch per boat/crew
    price_ceil_mult  = 3.50,
)


INDIGO_CHAIN = CommodityChain(
    name             = "indigo",
    label            = "Índigo",
    raw              = "raw_indigo",
    intermediate     = "indigo_cake",
    finished         = "indigo_dye",
    conversion_s2    = 3,    # 3 raw_indigo → 1 cake (high fermentation loss)
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 cakes → 1 refined dye
    workers_s3       = 3,
    slave_intensity  = 0.50, # significant labour in vat operations
    faction_primary  = "hacendados",
    yield_per_field  = 1.0,
    price_ceil_mult  = 2.00,
)

QUINA_CHAIN = CommodityChain(
    name             = "quina",
    label            = "Quina",
    raw              = "quinine_bark",
    intermediate     = "dried_quina",
    finished         = "quina_extract",
    conversion_s2    = 2,    # 2 bark → 1 dried (weight loss in drying)
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 dried → 1 extract
    workers_s3       = 2,
    slave_intensity  = 0.20, # forest harvest, less intensive than plantation
    faction_primary  = "hacendados",
    yield_per_field  = 0.7,  # forest harvest limited by tree density
    price_ceil_mult  = 2.50,
)

GOLD_CHAIN = CommodityChain(
    name             = "gold",
    label            = "Oro",
    raw              = "gold_dust",
    intermediate     = "gold_bar",
    finished         = "gold_coin",
    conversion_s2    = 2,    # 2 gold_dust → 1 bar (assay / refining)
    workers_s2       = 2,
    conversion_s3    = 1,    # 1 bar → 1 coin (minting)
    workers_s3       = 1,
    slave_intensity  = 0.70, # alluvial mining was heavily slave-worked
    faction_primary  = "hacendados",
    yield_per_field  = 0.4,  # placer gold is low-yield per worker-day
    price_ceil_mult  = 1.50, # precious metal — tighter ceiling
)

IRON_CHAIN = CommodityChain(
    name             = "iron",
    label            = "Hierro",
    raw              = "iron_ore",
    intermediate     = "iron_ingots",
    finished         = "tools",
    conversion_s2    = 2,    # 2 iron_ore → 1 ingot (smelting loss)
    workers_s2       = 2,
    conversion_s3    = 2,    # 2 iron_ingots + 3 workers → 2 tools (output_qty=2 in RECIPE)
    workers_s3       = 3,
    slave_intensity  = 0.30, # significant mine/smelter labour
    faction_primary  = "hacendados",
    yield_per_field  = 0.5,  # ore mining is labour-intensive; low yield per field
    price_ceil_mult  = 1.80, # tighter ceiling — capital good, not a luxury
)


# ── Construction Material Chains (2-stage: no finisher agent) ─────────────────
# Governor is the terminal consumer of cut_timber, fired_brick, piedra, cal and teja.
# finished = intermediate since there is no Stage-3 transformation;
# this lets the roster system create primary + processor agents without needing
# a finisher.  The Governor's act() function buys these goods from the market.

TIMBER_CHAIN = CommodityChain(
    name             = "timber",
    label            = "Madera",
    raw              = "timber_log",
    intermediate     = "cut_timber",
    finished         = "cut_timber",   # 2-stage: no finisher — Governor consumes
    conversion_s2    = 3,              # 3 logs → 1 cut_timber stack (sawpit waste)
    workers_s2       = 4,              # axe gang + sawpit team (poor stratum)
    conversion_s3    = 1,              # unused (no stage 3)
    workers_s3       = 0,
    slave_intensity  = 0.20,           # axe gangs: mixed free/enslaved labour
    faction_primary  = "hacendados",
    yield_per_field  = 2.0,            # forests produce generously (bulk resource)
    price_ceil_mult  = 2.50,           # construction material, moderate ceiling
)

BRICK_CHAIN = CommodityChain(
    name             = "masonry",
    label            = "Mampostería",
    raw              = "clay",
    intermediate     = "fired_brick",
    finished         = "fired_brick",  # 2-stage: no finisher — Governor consumes
    conversion_s2    = 4,              # 4 clay → 1 fired_brick (kiln losses)
    workers_s2       = 3,              # kiln stokers + brickmakers (poor stratum)
    conversion_s3    = 1,              # unused
    workers_s3       = 0,
    slave_intensity  = 0.25,
    faction_primary  = "hacendados",
    yield_per_field  = 3.0,            # clay very abundant in Magdalena floodplain
    price_ceil_mult  = 2.50,
)

STONE_CHAIN = CommodityChain(
    name             = "stone",
    label            = "Cantería",
    raw              = "piedra",        # coral stone: sold to the calera AND used as stone
    intermediate     = "cal",
    finished         = "cal",           # 2-stage: no finisher — Governor consumes
    conversion_s2    = 2,               # 2 piedra → 1 cal (RECIPES["cal"])
    workers_s2       = 2,               # kiln burners (poor stratum)
    conversion_s3    = 1,               # unused
    workers_s3       = 0,
    slave_intensity  = 0.40,            # quarry gangs on the islands
    faction_primary  = "hacendados",
    yield_per_field  = 1.5,             # heavy cutting: less per field than clay or logs
    price_ceil_mult  = 2.50,
)

# City water (plan step 2, ruling E43): one stage. The aljibe (c1600/buildings/aljibe.py, a farm by stage)
# keeps what the rains put in it (seasons 2-4: ALJIBE_FILL_BY_SEASON) and sells it through the dry season; the town buys it
# directly. No mill or workshop: intermediate and finished name the same good, as the 2-stage chains do.
WATER_CHAIN = CommodityChain(
    name             = "water",
    label            = "Agua",
    raw              = "water",
    intermediate     = "water",
    finished         = "water",            # 1-stage: the town drinks it as it comes
    conversion_s2    = 1,                  # unused
    workers_s2       = 0,
    conversion_s3    = 1,                  # unused
    workers_s3       = 0,
    slave_intensity  = 0.30,               # carrying and drawing water: much of it by enslaved people
    faction_primary  = "hacendados",
    yield_per_field  = 1.0,                # not read: an aljibe fills by ALJIBE_* (config)
    price_ceil_mult  = 3.30,               # = config.PRICE_CEIL_WATER: the dry season; the carriers ask 3.0 then (E76)
)

TILE_CHAIN = CommodityChain(
    name             = "tile",
    label            = "Tejar",
    raw              = "clay",          # same raw as BRICK_CHAIN: tile and brick bid for it
    intermediate     = "teja",
    finished         = "teja",          # 2-stage: no finisher — Governor consumes
    conversion_s2    = 2,               # 2 clay → 1 teja (RECIPES["teja"])
    workers_s2       = 2,
    conversion_s3    = 1,               # unused
    workers_s3       = 0,
    slave_intensity  = 0.25,
    faction_primary  = "hacendados",
    yield_per_field  = 3.0,             # same clay pits as BRICK_CHAIN
    price_ceil_mult  = 2.50,
)

# Ordered list used by engine spawn loop and HTML report iteration
CHAINS: list = [
    TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN,
    GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN,
    INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN,
    IRON_CHAIN,
    TIMBER_CHAIN, BRICK_CHAIN,
    STONE_CHAIN, TILE_CHAIN,
    WATER_CHAIN,
    MAIZE_CHAIN,
    CASSAVA_CHAIN,
]

# Dict lookup by chain.name — used by engine.add_player_building()
COMMODITY_CHAINS: dict = {c.name: c for c in CHAINS}

# What each works is called, by its stage and chain: (name, feminine).  farm / mill / workshop name a stage of a
# chain, not a place: a quarry was "farm" and a lime kiln "mill" to every reader (Daniel, 2026-12-08: option A with
# B of docs/archive/reviews/2026-12/2026-12-08_c16-definitions_building-names.md).  The stage stays the key in code; this is the
# name an agent reads and may write in an order (the player's page and the spectator page are not changed yet).
# (?) marks a name chosen without a source (ruling A23).
PLACE_ES: dict = {
    ("farm", "textiles"): ("algodonal", False),     ("mill", "textiles"): ("telar", False),            ("workshop", "textiles"): ("sastrería", True),
    ("farm", "spirits"):  ("cañaveral", False),     ("mill", "spirits"):  ("trapiche", False),         ("workshop", "spirits"):  ("alambique", False),
    ("farm", "tobacco"):  ("vega", True),           ("mill", "tobacco"):  ("secadero", False),         ("workshop", "tobacco"):  ("tabaquería", True),      # (?)
    ("farm", "cacao"):    ("cacaotal", False),      ("mill", "cacao"):    ("molino de cacao", False),  ("workshop", "cacao"):    ("confitería", True),      # (?)
    ("farm", "grain"):    ("labranza", True),       ("mill", "grain"):    ("molino de harina", False), ("workshop", "grain"):    ("panadería", True),
    ("farm", "meat"):     ("hato", False),          ("mill", "meat"):     ("tasajería", True),         ("workshop", "meat"):     ("chacinería", True),      # (?)
    ("farm", "fish"):     ("pesquería", True),      ("mill", "fish"):     ("saladero", False),         ("workshop", "fish"):     ("ahumadero", False),
    ("farm", "gold"):     ("mina", True),           ("mill", "gold"):     ("fundición", True),         ("workshop", "gold"):     ("ceca", True),            # (?) no mint in Cartagena
    ("farm", "iron"):     ("mina de hierro", True), ("mill", "iron"):     ("ferrería", True),          ("workshop", "iron"):     ("herrería", True),
    ("farm", "indigo"):   ("añilar", False),        ("mill", "indigo"):   ("obraje de añil", False),   ("workshop", "indigo"):   ("tintorería", True),      # (?) era 1780
    ("farm", "quina"):    ("monte de quina", False), ("mill", "quina"):   ("secadero de quina", False), ("workshop", "quina"):   ("botica", True),          # (?) era 1780
    ("farm", "timber"):   ("corte de madera", False), ("mill", "timber"): ("aserradero", False),
    ("farm", "masonry"):  ("barrero", False),       ("mill", "masonry"):  ("ladrillar", False),
    ("farm", "stone"):    ("cantera", True),        ("mill", "stone"):    ("calera", True),
    ("farm", "tile"):     ("barrero", False),       ("mill", "tile"):     ("tejar", False),
    ("farm", "water"):    ("aljibe", False),
    ("farm", "maize"):    ("milpa", False),
    ("farm", "cassava"):  ("yucal", False),        ("mill", "cassava"):  ("casabería", True),         # (?)
}


def place_es(stage, chain):
    """(name, feminine) of the works of this stage in this chain; None where it has no name of its own."""
    return PLACE_ES.get((str(stage), str(getattr(chain, "name", chain))))


# ---------------------------------------------------------------------------
# STORAGE & DECAY
# ---------------------------------------------------------------------------
# Fraction of inventory lost per turn to spoilage, evaporation, or
# deterioration.  Calibrated for a 1-week turn at tropical Caribbean
# conditions.  Goods stored in a Bodega decay at BODEGA_DECAY_DISCOUNT × rate.

RESOURCE_DECAY_RATES: dict = {
    # ── Stage-1 raws (most perishable) ──────────────────────────────────────
    "sugar_cane":    0.025,  # freshly cut cane ferments within days
    "tobacco_leaf":  0.008,  # curing leaf loses moisture; mold risk
    "cacao_beans":   0.005,  # dried pods, relatively stable
    "raw_cotton":    0.003,  # cleaned fibre, durable bale
    "grain":         0.010,  # susceptible to mold and pests
    "maize":         0.010,  # as grain
    "cassava":       0.060,  # yuca rots within days of digging
    "casabe":        0.004,  # dry flatbread: it keeps for months (the ships' provision)
    "livestock":     0.005,  # animals can die from disease/predators
    "fresh_fish":    0.080,  # extremely perishable without preservation
    "water":         0.010,  # a covered cistern loses little (evaporation, seepage)
    # ── Stage-2 intermediates ───────────────────────────────────────────────
    "molasses":      0.004,  # crystallises/ferments in open barrels
    "cured_tobacco": 0.004,  # processed, more stable than leaf
    "cacao_paste":   0.006,  # ground paste oxidises slowly
    "cloth":         0.002,  # woven cloth — durable, low loss
    "flour":         0.015,  # goes stale, absorbs moisture
    "cured_meat":    0.020,  # salted meat is stable but can still spoil
    "salted_fish":   0.010,
    # ── Stage-3 finished goods ──────────────────────────────────────────────
    "rum":           0.002,  # spirits stable; minor barrel evaporation
    "cigars":        0.003,  # rolled cigars dry out; humidity sensitive
    "chocolate":     0.004,  # pressed tablet; heat and humidity risk
    "clothing":      0.001,  # finished garments — very durable
    "bread":         0.050,  # highly perishable
    "sausages":      0.010,  # preserved, but still a food product
    "smoked_fish":   0.008,
    # ── Indigo chain ────────────────────────────────────────────────────────
    "raw_indigo":    0.030,  # fresh plant material, ferments quickly
    "indigo_cake":   0.006,  # pressed dry cake — reasonably stable
    "indigo_dye":    0.003,  # refined powder — durable if kept dry
    # ── Quina chain ─────────────────────────────────────────────────────────
    "quinine_bark":  0.010,  # damp bark can mold; dried is fine
    "dried_quina":   0.004,  # dried and sorted — stable
    "quina_extract": 0.006,  # liquid concentrate — some evaporation
    # ── Gold chain ──────────────────────────────────────────────────────────
    "gold_dust":     0.000,  # physically indestructible
    "gold_bar":      0.000,  # assayed bar — no decay
    "gold_coin":     0.000,  # minted coin — no decay
    # ── Iron & Tools chain ──────────────────────────────────────────────────
    "iron_ore":      0.002,  # raw ore — minimal weathering
    "iron_ingots":   0.003,  # smelted bar — slow surface oxidation
    "tools":         0.005,  # finished tools — rust in tropical humidity
    # ── Imports ────────────────────────────────────────────────────────────
    "fine_linen":    0.001,  # durable luxury textile
    "wine_cask":     0.002,  # sealed cask, very stable
    "paper_bundle":  0.004,  # susceptible to humidity/pests
}

# Warehouse overhead per unit per turn, expressed as a fraction of base price.
# Represents bodega rent, stevedores, guards, barrel maintenance.
# Charged ONLY on inventory held beyond STORAGE_FREE_TIER_TURNS (see config).
RESOURCE_STORAGE_VALUE_RATE: dict = {
    "sugar_cane":    0.010,  # cheap but bulky; high floor-space cost
    "tobacco_leaf":  0.015,  # needs humidity-controlled room
    "cacao_beans":   0.012,
    "raw_cotton":    0.008,  # bulky bales, minimal special care
    "grain":         0.010,
    "maize":         0.010,
    "cassava":       0.010,
    "casabe":        0.010,
    "livestock":     0.020,  # require pens and feed
    "fresh_fish":    0.025,
    "molasses":      0.012,  # requires sealed hardwood barrels
    "cured_tobacco": 0.014,
    "cacao_paste":   0.012,
    "cloth":         0.010,
    "flour":         0.012,
    "cured_meat":    0.015,
    "water":         0.002,  # the cistern is the store: almost nothing to keep it
    "salted_fish":   0.012,
    "rum":           0.010,  # barrels, standard stacking
    "cigars":        0.015,  # humidity-sensitive luxury
    "chocolate":     0.016,  # most delicate; highest care cost
    "clothing":      0.008,  # durable, minimal overhead
    "bread":         0.020,  # needs to be sold fast, but low value
    "sausages":      0.018,
    "smoked_fish":   0.015,
    # ── Indigo chain ────────────────────────────────────────────────────────
    "raw_indigo":    0.020,  # bulky plant material
    "indigo_cake":   0.014,  # compact cake, moderate care
    "indigo_dye":    0.012,  # valuable powder; humidity-sensitive
    # ── Quina chain ─────────────────────────────────────────────────────────
    "quinine_bark":  0.016,  # needs dry storage
    "dried_quina":   0.013,
    "quina_extract": 0.015,  # sealed jars, moderate care
    # ── Gold chain ──────────────────────────────────────────────────────────
    "gold_dust":     0.005,  # high value/volume ratio; minimal floor space
    "gold_bar":      0.004,  # compact, dense — negligible storage cost
    "gold_coin":     0.003,  # locked strongbox; minimal overhead
    # ── Iron & Tools chain ──────────────────────────────────────────────────
    "iron_ore":      0.005,  # bulk ore — requires dry storage to prevent oxidation
    "iron_ingots":   0.006,  # compact bars, oiled; moderate storage cost
    "tools":         0.010,  # greased and racked; moderate care against rust
    # ── Imports ────────────────────────────────────────────────────────────
    "fine_linen":    0.008,
    "wine_cask":     0.010,
    "paper_bundle":  0.012,
}

# ── Interior / Magdalena River goods (Gap 4 stub) ───────────────────────────
# Goods that arrive from the New Granada interior via the Río Magdalena.
# Not yet produced by any agent — they enter Cartagena as Town endowment
# additions each turn.  Prices and decay rates listed here for future use.
MAGDALENA_INFLOW_GOODS: list = [
    "gold_dust",    # alluvial gold from Chocó and Antioquia
    "emeralds",     # Muzo mine output
    "quinine_bark", # Cinchona officinalis — fever medicine, high export value
    "raw_indigo",   # Indigofera tinctoria from Magdalena valley farms
    "iron_ore",     # bog/mountain iron from Andean foothills near Zipaquirá
]


# ---------------------------------------------------------------------------
# ERA TAGS  (decided 2026-12-01: content is tagged, scenarios pick an era)
# ---------------------------------------------------------------------------
# `era_from` = the earliest scenario era in which a thing belongs in Cartagena.
# Nothing is removed by these tags: a scenario with era None is the blended
# game as it has always been. A scenario with an era keeps what is tagged at or
# before it. Dates are working assumptions and need a historical check.
#
#   1600  the fleet-system port: provisions, cloth, cane, cacao, tobacco leaf,
#         gold passing through, European imports (wine, linen, paper, iron)
#   1650  rum, a local mint, local iron working; English Port Royal
#   1780  late-colonial exports: cigars, indigo, quina; free dispatch of ships
ERAS: tuple = (1600, 1650, 1780)

GOOD_ERA_FROM: dict = {
    # provisions
    "grain": 1600, "flour": 1600, "bread": 1600, "maize": 1600, "cassava": 1600, "casabe": 1600,
    "livestock": 1600, "cured_meat": 1600, "sausages": 1600,
    "water": 1600,
    "fresh_fish": 1600, "salted_fish": 1600, "smoked_fish": 1600,
    # textiles, cane, cacao, tobacco leaf
    "raw_cotton": 1600, "cloth": 1600, "clothing": 1600,
    "sugar_cane": 1600, "molasses": 1600,
    "tobacco_leaf": 1600, "cured_tobacco": 1600,
    "cacao_beans": 1600, "cacao_paste": 1600, "chocolate": 1600,
    # gold in transit, building materials
    "gold_dust": 1600, "gold_bar": 1600,
    "timber_log": 1600, "cut_timber": 1600, "clay": 1600, "fired_brick": 1600,
    "piedra": 1600, "cal": 1600, "teja": 1600,
    # European imports (iron and tools arrive from Spain in 1600)
    "fine_linen": 1600, "wine_cask": 1600, "paper_bundle": 1600,
    "iron_ingots": 1600, "tools": 1600,
    # mid-century
    "rum": 1650, "gold_coin": 1650, "iron_ore": 1650,
    # late colonial
    "cigars": 1780,
    "raw_indigo": 1780, "indigo_cake": 1780, "indigo_dye": 1780,
    "quinine_bark": 1780, "dried_quina": 1780, "quina_extract": 1780,
}

# Goods that exist in an era only as imports (no local production yet).
IMPORT_ONLY_BEFORE: dict = {"iron_ingots": 1650, "tools": 1650}

# Goods that never leave the city: no other port quotes them (world.World) and no merchant ships them.
# Water: what a ship takes before sailing (the aguada) is a later step (PLAN_FLEET_WATER_ABASTO_CENSOS.md §3).
# Cassava and casabe (E80, S3): the casabe the ships took as provision is a later step.
LOCAL_ONLY_GOODS: tuple = ("water", "cassava", "casabe")

PORT_ERA_FROM: dict = {
    "portobelo": 1600, "havana": 1600, "maracaibo": 1600,
    "port_royal": 1650,
    # Private dispatch outside the fleet system
    "veracruz": 1780, "sevilla": 1780, "lima": 1780,
}

# Houses whose name places them later than the goods they make.
HOUSE_ERA_OVERRIDES: dict = {
    "Compañía Real": 1780, "Cía. Real del Cacao": 1780,
    "Real Casa de la Moneda": 1650,   # the mint. "Casa de Moneda" smelts bars (a casa de fundición): 1600.
}


def good_era(good: str) -> int:
    return GOOD_ERA_FROM.get(good, ERAS[0])


def in_era(era_from: int, era=None) -> bool:
    """True when something tagged `era_from` belongs in a scenario of `era`.
    era None = blended game: everything belongs."""
    return era is None or era_from <= era


def goods_in_era(era=None) -> list:
    return [g for g in RESOURCES if in_era(good_era(g), era)]


_STAGE_GOOD: dict = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}


def producer_era(good: str) -> int:
    """Earliest era in which the good is MADE locally (imports can come earlier)."""
    return max(good_era(good), IMPORT_ONLY_BEFORE.get(good, ERAS[0]))


def building_good(building):
    """The good a farm, mill or workshop makes (None for other buildings)."""
    chain = getattr(building, "chain", None)
    key   = _STAGE_GOOD.get(getattr(building, "building_type", ""))
    return getattr(chain, key, None) if (chain is not None and key) else None


def building_inputs(building) -> dict:
    """{good: units per batch} the building consumes to make its good."""
    return RECIPES.get(building_good(building), {}).get("inputs", {})


def building_era(building) -> int:
    """Era of a building = era in which its output is first made locally."""
    good = building_good(building)
    return producer_era(good) if good else ERAS[0]


def house_era(name: str, buildings=()) -> int:
    """Era of a house: a name override, else its latest building."""
    if name in HOUSE_ERA_OVERRIDES:
        return HOUSE_ERA_OVERRIDES[name]
    return max([building_era(b) for b in buildings] or [ERAS[0]])


def import_only_goods(era=None) -> list:
    """Goods that exist in `era` but are not yet made locally."""
    if era is None:
        return []
    return [g for g, until in IMPORT_ONLY_BEFORE.items() if good_era(g) <= era < until]


def price_bounds(good: str):
    """(floor, ceiling) of a good's price in the plaza: base x PRICE_FLOOR_MULT, base x its PRICE_CEIL_<GOOD> or the
    default. The gates and a house's memory read it here; the market keeps its own table of the same bounds
    (market.py, _clamp_price); tests/agents/test_agent_behaviour.py holds the two equal."""
    from c1600.sim import config
    base = BASE_PRICES[good]
    return base * config.PRICE_FLOOR_MULT, base * getattr(config, "PRICE_CEIL_" + good.upper(), config.PRICE_CEIL_MULT)
