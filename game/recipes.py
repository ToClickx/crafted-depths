"""
game/recipes.py - All crafting recipes for Crafted Depths.

Each Recipe has:
  - id (str): unique key
  - name (str): display name
  - output_id (str): resource produced
  - output_qty (int): base amount produced
  - inputs (dict[str, int]): {resource_id: amount_required}
  - tier (int): which tier this recipe belongs to (mirrors output tier)
  - unlock_requires (list[str]): recipe ids that must have been crafted at
      least once before this recipe is visible
  - description (str): flavour / hint text shown in codex
  - crafting_time (float): base seconds to craft one batch (used for automation later)
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Recipe:
    id: str
    name: str
    output_id: str
    output_qty: int
    inputs: dict  # {resource_id: int}  — frozen via tuple conversion below
    tier: int
    unlock_requires: tuple = field(default_factory=tuple)
    description: str = ""
    crafting_time: float = 3.0   # seconds

    def __post_init__(self) -> None:
        # Ensure inputs is a regular dict (dataclass stores it as-is)
        object.__setattr__(self, "inputs", dict(self.inputs))
        object.__setattr__(self, "unlock_requires", tuple(self.unlock_requires))


# ============================================================
# TIER 1 — Refined  (from Tier 0 raws)
# ============================================================

R_PLANK = Recipe(
    id="r_plank", name="Plank",
    output_id="plank", output_qty=2,
    inputs={"wood": 3},
    tier=1,
    description="Split and smooth timber into usable planks.",
    crafting_time=2.0,
)

R_ROPE = Recipe(
    id="r_rope", name="Rope",
    output_id="rope", output_qty=1,
    inputs={"fiber": 5},
    tier=1,
    description="Twist fiber into strong binding rope.",
    crafting_time=2.5,
)

R_BRICK = Recipe(
    id="r_brick", name="Brick",
    output_id="brick", output_qty=2,
    inputs={"clay": 4, "water": 1},
    tier=1,
    description="Mix clay with water and dry into sturdy bricks.",
    crafting_time=3.0,
)

R_GLASS = Recipe(
    id="r_glass", name="Glass",
    output_id="glass", output_qty=1,
    inputs={"sand": 6, "coal": 2},
    tier=1,
    description="Fuse sand under intense coal heat to make glass.",
    crafting_time=4.0,
)

R_CHARCOAL = Recipe(
    id="r_charcoal", name="Charcoal",
    output_id="charcoal", output_qty=2,
    inputs={"wood": 4, "coal": 1},
    tier=1,
    description="Process wood and coal into dense charcoal fuel.",
    crafting_time=3.5,
)

R_MORTAR = Recipe(
    id="r_mortar", name="Mortar",
    output_id="mortar", output_qty=2,
    inputs={"stone": 4, "water": 2, "sand": 2},
    tier=1,
    description="Ground stone mixed with sand and water binder.",
    crafting_time=2.0,
)

R_BRINE = Recipe(
    id="r_brine", name="Brine",
    output_id="brine", output_qty=2,
    inputs={"salt": 3, "water": 4},
    tier=1,
    description="Dissolve salt crystals in water.",
    crafting_time=1.5,
)

R_TIMBER_BEAM = Recipe(
    id="r_timber_beam", name="Timber Beam",
    output_id="timber_beam", output_qty=1,
    inputs={"plank": 3, "rope": 2},
    tier=1,
    unlock_requires=("r_plank", "r_rope"),
    description="Lash planks together to form a load-bearing beam.",
    crafting_time=4.0,
)

# ============================================================
# TIER 2 — Arcane  (from Tier 1 + some Tier 0)
# ============================================================

R_IRON_INGOT = Recipe(
    id="r_iron_ingot", name="Iron Ingot",
    output_id="iron_ingot", output_qty=1,
    inputs={"stone": 8, "charcoal": 4, "coal": 2},
    tier=2,
    unlock_requires=("r_charcoal",),
    description="Smelt iron from stone ore using intense charcoal heat.",
    crafting_time=6.0,
)

R_LENS = Recipe(
    id="r_lens", name="Lens",
    output_id="lens", output_qty=1,
    inputs={"glass": 3, "sand": 4, "water": 2},
    tier=2,
    unlock_requires=("r_glass",),
    description="Grind glass with fine sand to a precise optical curve.",
    crafting_time=7.0,
)

R_CABLE = Recipe(
    id="r_cable", name="Cable",
    output_id="cable", output_qty=1,
    inputs={"rope": 4, "iron_ingot": 2},
    tier=2,
    unlock_requires=("r_iron_ingot", "r_rope"),
    description="Braid iron strands through rope for tensile strength.",
    crafting_time=6.0,
)

R_FIRED_BRICK = Recipe(
    id="r_fired_brick", name="Fired Brick",
    output_id="fired_brick", output_qty=2,
    inputs={"brick": 4, "charcoal": 3, "mortar": 2},
    tier=2,
    unlock_requires=("r_brick", "r_charcoal", "r_mortar"),
    description="Kiln-fire bricks with charcoal. Heat transforms structure.",
    crafting_time=8.0,
)

R_CONCENTRATE = Recipe(
    id="r_concentrate", name="Concentrate",
    output_id="concentrate", output_qty=1,
    inputs={"brine": 5, "sand": 3, "coal": 2},
    tier=2,
    unlock_requires=("r_brine",),
    description="Evaporate brine through a sand filter under coal heat.",
    crafting_time=7.5,
)

R_FRAME = Recipe(
    id="r_frame", name="Frame",
    output_id="frame", output_qty=1,
    inputs={"timber_beam": 2, "plank": 4, "mortar": 3},
    tier=2,
    unlock_requires=("r_timber_beam", "r_mortar"),
    description="Assemble beams and planks into a structural frame.",
    crafting_time=8.0,
)

R_ALLOY_DUST = Recipe(
    id="r_alloy_dust", name="Alloy Dust",
    output_id="alloy_dust", output_qty=2,
    inputs={"iron_ingot": 2, "charcoal": 3, "stone": 4},
    tier=2,
    unlock_requires=("r_iron_ingot",),
    description="Grind iron ingots with charcoal and powdered stone.",
    crafting_time=6.5,
)

R_KILN_ASH = Recipe(
    id="r_kiln_ash", name="Kiln Ash",
    output_id="kiln_ash", output_qty=3,
    inputs={"charcoal": 5, "clay": 3, "sand": 4},
    tier=2,
    unlock_requires=("r_charcoal",),
    description="Combust charcoal through a clay-sand matrix.",
    crafting_time=5.0,
)

# ============================================================
# TIER 3 — Void  (deep chains from Tier 2)
# ============================================================

R_STEEL = Recipe(
    id="r_steel", name="Steel",
    output_id="steel", output_qty=1,
    inputs={"alloy_dust": 4, "concentrate": 2, "fired_brick": 3, "charcoal": 4},
    tier=3,
    unlock_requires=("r_alloy_dust", "r_concentrate", "r_fired_brick"),
    description="Fuse alloy dust in a fired-brick crucible with concentrate flux.",
    crafting_time=12.0,
)

R_PRISM = Recipe(
    id="r_prism", name="Prism",
    output_id="prism", output_qty=1,
    inputs={"lens": 3, "glass": 4, "kiln_ash": 2, "mortar": 3},
    tier=3,
    unlock_requires=("r_lens", "r_kiln_ash"),
    description="Stack and fuse lenses with ash-bonded mortar.",
    crafting_time=14.0,
)

R_CONDUIT = Recipe(
    id="r_conduit", name="Conduit",
    output_id="conduit", output_qty=1,
    inputs={"cable": 3, "fired_brick": 4, "iron_ingot": 2, "concentrate": 2},
    tier=3,
    unlock_requires=("r_cable", "r_fired_brick", "r_concentrate"),
    description="Run cables through fired-brick channels sealed with concentrate.",
    crafting_time=13.0,
)

R_CATALYST = Recipe(
    id="r_catalyst", name="Catalyst",
    output_id="catalyst", output_qty=1,
    inputs={"concentrate": 3, "kiln_ash": 4, "brine": 4, "alloy_dust": 2},
    tier=3,
    unlock_requires=("r_concentrate", "r_kiln_ash", "r_alloy_dust"),
    description="React concentrate and ash in a brine-alloy medium.",
    crafting_time=15.0,
)

R_VAULT_STONE = Recipe(
    id="r_vault_stone", name="Vault Stone",
    output_id="vault_stone", output_qty=1,
    inputs={"fired_brick": 6, "steel": 2, "frame": 2, "mortar": 6},
    tier=3,
    unlock_requires=("r_fired_brick", "r_steel", "r_frame"),
    description="Steel-reinforced fired-brick panel bonded with dense mortar.",
    crafting_time=18.0,
)

R_RESONATOR = Recipe(
    id="r_resonator", name="Resonator",
    output_id="resonator", output_qty=1,
    inputs={"prism": 2, "conduit": 2, "catalyst": 2, "steel": 2},
    tier=3,
    unlock_requires=("r_prism", "r_conduit", "r_catalyst", "r_steel"),
    description="The pinnacle. A resonating device of light, power, and void.",
    crafting_time=25.0,
)

# ============================================================
# Registry
# ============================================================

ALL_RECIPES: list[Recipe] = [
    R_PLANK, R_ROPE, R_BRICK, R_GLASS, R_CHARCOAL, R_MORTAR, R_BRINE, R_TIMBER_BEAM,
    R_IRON_INGOT, R_LENS, R_CABLE, R_FIRED_BRICK, R_CONCENTRATE, R_FRAME, R_ALLOY_DUST, R_KILN_ASH,
    R_STEEL, R_PRISM, R_CONDUIT, R_CATALYST, R_VAULT_STONE, R_RESONATOR,
]

RECIPE_BY_ID: dict[str, Recipe] = {r.id: r for r in ALL_RECIPES}


def get_recipe(recipe_id: str) -> Recipe:
    if recipe_id not in RECIPE_BY_ID:
        raise KeyError(f"Unknown recipe id: {recipe_id!r}")
    return RECIPE_BY_ID[recipe_id]


def recipes_by_tier(tier: int) -> list[Recipe]:
    return [r for r in ALL_RECIPES if r.tier == tier]
