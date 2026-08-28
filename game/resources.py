"""
game/resources.py - Resource definitions for Crafted Depths.

Each Resource has:
  - id (str): unique key used everywhere
  - name (str): display name
  - tier (int): 0=Raw, 1=Refined, 2=Arcane, 3=Void
  - harvestable (bool): can player manually click to harvest?
  - auto_harvestable (bool): can it be automated (via upgrades)?
  - craft_only (bool): only obtainable via crafting
  - base_harvest_amount (float): base yield per harvest action
  - harvest_chance (float): probability 0.0-1.0 of getting the resource on click
  - description (str)
  - icon (str): single emoji used as icon in UI
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ResourceDef:
    id: str
    name: str
    tier: int               # 0-3
    harvestable: bool       # manual click harvest
    auto_harvestable: bool  # can be automated
    craft_only: bool        # obtained only by crafting
    base_harvest_amount: float = 1.0
    harvest_chance: float   = 1.0   # 1.0 = always, <1 = probabilistic
    description: str        = ""
    icon: str               = "◆"


# ---------------------------------------------------------------------------
# TIER 0 — Raw materials (harvestable by clicking)
# ---------------------------------------------------------------------------
STONE       = ResourceDef("stone",      "Stone",       0, True,  True,  False, 3.0, 1.00, "Rough chunks of rock. Foundation of everything.", "🪨")
WOOD        = ResourceDef("wood",       "Wood",        0, True,  True,  False, 2.0, 1.00, "Freshly cut timber. Common but essential.", "🪵")
FIBER       = ResourceDef("fiber",      "Fiber",       0, True,  True,  False, 4.0, 1.00, "Coarse plant fiber. Useful for binding.", "🌿")
SAND        = ResourceDef("sand",       "Sand",        0, True,  True,  False, 5.0, 1.00, "Fine granules. The quiet ingredient.", "⏳")
CLAY        = ResourceDef("clay",       "Clay",        0, True,  False, False, 2.0, 0.70, "Wet earth. Hard to collect, worth the effort.", "🟤")
COAL        = ResourceDef("coal",       "Coal",        0, True,  False, False, 1.0, 0.50, "Dense black rock. Rare on the surface.", "⚫")
WATER       = ResourceDef("water",      "Water",       0, True,  True,  False, 3.0, 1.00, "Clear and vital. Everything needs it.", "💧")
SALT        = ResourceDef("salt",       "Salt",        0, True,  False, False, 2.0, 0.60, "Crystalline minerals. Found in dry basins.", "🧂")

# ---------------------------------------------------------------------------
# TIER 1 — Refined materials (crafted from Tier 0)
# ---------------------------------------------------------------------------
PLANK       = ResourceDef("plank",      "Plank",       1, False, False, True,  1.0, 1.00, "Smoothed timber. Better than raw wood.", "🟫")
BRICK       = ResourceDef("brick",      "Brick",       1, False, False, True,  1.0, 1.00, "Fired clay blocks. Solid construction.", "🧱")
GLASS       = ResourceDef("glass",      "Glass",       1, False, False, True,  1.0, 1.00, "Fused sand. Fragile but useful.", "🔷")
ROPE        = ResourceDef("rope",       "Rope",        1, False, False, True,  1.0, 1.00, "Twisted fiber. Holds things together.", "🪢")
CHARCOAL    = ResourceDef("charcoal",   "Charcoal",    1, False, False, True,  1.0, 1.00, "Processed coal. Burns hotter, longer.", "🌑")
MORTAR      = ResourceDef("mortar",     "Mortar",      1, False, False, True,  1.0, 1.00, "Stone dust + water binder. Seals gaps.", "🔘")
BRINE       = ResourceDef("brine",      "Brine",       1, False, False, True,  1.0, 1.00, "Salt dissolved in water. Corrosive and useful.", "🧪")
TIMBER_BEAM = ResourceDef("timber_beam","Timber Beam", 1, False, False, True,  1.0, 1.00, "Reinforced wood beams. Load-bearing.", "🟧")

# ---------------------------------------------------------------------------
# TIER 2 — Arcane materials (crafted from Tier 1 + some Tier 0)
# ---------------------------------------------------------------------------
IRON_INGOT  = ResourceDef("iron_ingot", "Iron Ingot",  2, False, False, True,  1.0, 1.00, "Smelted iron. Strong and workable.", "⬜")
LENS        = ResourceDef("lens",       "Lens",        2, False, False, True,  1.0, 1.00, "Polished glass optic. Precision component.", "🔬")
CABLE       = ResourceDef("cable",      "Cable",       2, False, False, True,  1.0, 1.00, "Braided rope and iron. Tensile and conductive.", "🔗")
FIRED_BRICK = ResourceDef("fired_brick","Fired Brick", 2, False, False, True,  1.0, 1.00, "High-temp kiln brick. Fireproof.", "🟥")
CONCENTRATE = ResourceDef("concentrate","Concentrate", 2, False, False, True,  1.0, 1.00, "Distilled brine essence. Reactive.", "⚗️")
FRAME       = ResourceDef("frame",      "Frame",       2, False, False, True,  1.0, 1.00, "Plank + beam structure. Architectural.", "🖼️")
ALLOY_DUST  = ResourceDef("alloy_dust", "Alloy Dust",  2, False, False, True,  1.0, 1.00, "Ground iron and charcoal. Precursor to steel.", "🌫️")
KILN_ASH    = ResourceDef("kiln_ash",   "Kiln Ash",    2, False, False, True,  1.0, 1.00, "Residue from high-heat firing. Chemically active.", "💨")

# ---------------------------------------------------------------------------
# TIER 3 — Void materials (crafted from Tier 2 chains)
# ---------------------------------------------------------------------------
STEEL       = ResourceDef("steel",      "Steel",       3, False, False, True,  1.0, 1.00, "Forged alloy dust into perfection. The highest metal.", "🔩")
PRISM       = ResourceDef("prism",      "Prism",       3, False, False, True,  1.0, 1.00, "Lens array focusing light into energy.", "💠")
CONDUIT     = ResourceDef("conduit",    "Conduit",     3, False, False, True,  1.0, 1.00, "Cable through fired-brick channel. Power carrier.", "⚡")
CATALYST    = ResourceDef("catalyst",   "Catalyst",    3, False, False, True,  1.0, 1.00, "Concentrate + kiln ash reaction. Enables void crafts.", "🌀")
VAULT_STONE = ResourceDef("vault_stone","Vault Stone", 3, False, False, True,  1.0, 1.00, "Fired brick reinforced with steel. Impenetrable.", "🏛️")
RESONATOR   = ResourceDef("resonator",  "Resonator",   3, False, False, True,  1.0, 1.00, "Prism + conduit harmonic device. Amplifies everything.", "🔮")


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
ALL_RESOURCES: list[ResourceDef] = [
    STONE, WOOD, FIBER, SAND, CLAY, COAL, WATER, SALT,
    PLANK, BRICK, GLASS, ROPE, CHARCOAL, MORTAR, BRINE, TIMBER_BEAM,
    IRON_INGOT, LENS, CABLE, FIRED_BRICK, CONCENTRATE, FRAME, ALLOY_DUST, KILN_ASH,
    STEEL, PRISM, CONDUIT, CATALYST, VAULT_STONE, RESONATOR,
]

RESOURCE_BY_ID: dict[str, ResourceDef] = {r.id: r for r in ALL_RESOURCES}


def get_resource(res_id: str) -> ResourceDef:
    """Retrieve a ResourceDef by id. Raises KeyError if not found."""
    if res_id not in RESOURCE_BY_ID:
        raise KeyError(f"Unknown resource id: {res_id!r}")
    return RESOURCE_BY_ID[res_id]


def resources_by_tier(tier: int) -> list[ResourceDef]:
    return [r for r in ALL_RESOURCES if r.tier == tier]


TIER_NAMES = {0: "Raw", 1: "Refined", 2: "Arcane", 3: "Void"}
