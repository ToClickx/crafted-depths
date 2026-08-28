"""
game/upgrades.py - Upgrade definitions and state for Crafted Depths.

Upgrades affect:
  - harvest_amount: multiplier on harvest yield
  - harvest_speed: reduces auto-harvest interval
  - craft_speed: reduces crafting time
  - auto_unlock: unlocks automation for specific resources
  - harvest_chance: increases probability for probabilistic resources

Each upgrade has a cost in resources and a prerequisite upgrade id (optional).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from logger import get_logger

log = get_logger(__name__)


@dataclass(frozen=True)
class UpgradeDef:
    id: str
    name: str
    description: str
    cost: dict          # {resource_id: int}
    tier: int           # visual tier for coloring
    # Effect fields — at most one should be set meaningfully
    harvest_mult: float = 1.0       # multiplier on harvest yield (1.0 = no change)
    harvest_chance_bonus: float = 0.0   # flat bonus to harvest chance (caps at 1.0)
    chance_affected_ids: tuple = field(default_factory=tuple)  # resources the chance bonus applies to
    craft_speed_mult: float = 1.0   # multiplier on craft time (< 1.0 = faster)
    auto_resource_ids: tuple = field(default_factory=tuple)  # resource now auto-harvestable
    auto_interval_mult: float = 1.0  # multiplier on auto-harvest tick (< 1 = faster)
    unlock_requires: tuple = field(default_factory=tuple)  # upgrade ids required first

    def __post_init__(self) -> None:
        object.__setattr__(self, "cost", dict(self.cost))
        object.__setattr__(self, "chance_affected_ids", tuple(self.chance_affected_ids))
        object.__setattr__(self, "auto_resource_ids", tuple(self.auto_resource_ids))
        object.__setattr__(self, "unlock_requires", tuple(self.unlock_requires))


# ============================================================
# TIER 0 — Early harvest improvements
# ============================================================

U_BETTER_HANDS = UpgradeDef(
    id="u_better_hands", name="Stronger Grip",
    description="Harvest +50% more Stone, Wood, Fiber, and Water per click.",
    cost={"stone": 30, "wood": 20},
    tier=0,
    harvest_mult=1.5,
)

U_LUCKY_FINDS = UpgradeDef(
    id="u_lucky_finds", name="Sharp Eye",
    description="Clay and Coal harvest chance +20%.",
    cost={"stone": 40, "fiber": 30},
    tier=0,
    harvest_chance_bonus=0.20,
    chance_affected_ids=("clay", "coal"),
)

U_SAND_SCOOP = UpgradeDef(
    id="u_sand_scoop", name="Sand Scoop",
    description="Harvest +100% Sand per click.",
    cost={"sand": 30, "wood": 20},
    tier=0,
    harvest_mult=2.0,
)

# ============================================================
# TIER 1 — Automation begins
# ============================================================

U_AUTO_STONE = UpgradeDef(
    id="u_auto_stone", name="Stone Golem",
    description="Stone is now harvested automatically every 5 seconds.",
    cost={"plank": 10, "rope": 5, "stone": 50},
    tier=1,
    auto_resource_ids=("stone",),
    unlock_requires=("u_better_hands",),
)

U_AUTO_WOOD = UpgradeDef(
    id="u_auto_wood", name="Lumber Mill",
    description="Wood is now harvested automatically every 5 seconds.",
    cost={"plank": 15, "mortar": 5},
    tier=1,
    auto_resource_ids=("wood",),
    unlock_requires=("u_better_hands",),
)

U_AUTO_FIBER = UpgradeDef(
    id="u_auto_fiber", name="Fiber Loom",
    description="Fiber is now harvested automatically every 5 seconds.",
    cost={"plank": 10, "rope": 8},
    tier=1,
    auto_resource_ids=("fiber",),
)

U_AUTO_WATER = UpgradeDef(
    id="u_auto_water", name="Aqueduct",
    description="Water is now harvested automatically every 5 seconds.",
    cost={"brick": 12, "mortar": 6},
    tier=1,
    auto_resource_ids=("water",),
    unlock_requires=("u_better_hands",),
)

U_FASTER_AUTO = UpgradeDef(
    id="u_faster_auto", name="Quickened Gears",
    description="All automation runs 25% faster.",
    cost={"timber_beam": 5, "glass": 8, "rope": 10},
    tier=1,
    auto_interval_mult=0.75,
    unlock_requires=("u_auto_stone",),
)

# ============================================================
# TIER 2 — Craft speed + extended automation
# ============================================================

U_FORGE_TUNE = UpgradeDef(
    id="u_forge_tune", name="Forge Tuning",
    description="All crafting 20% faster.",
    cost={"iron_ingot": 5, "charcoal": 10, "fired_brick": 4},
    tier=2,
    craft_speed_mult=0.80,
    unlock_requires=("u_auto_stone",),
)

U_AUTO_SAND = UpgradeDef(
    id="u_auto_sand", name="Sand Basin",
    description="Sand is now harvested automatically.",
    cost={"glass": 10, "frame": 3, "mortar": 10},
    tier=2,
    auto_resource_ids=("sand",),
    unlock_requires=("u_faster_auto",),
)

U_SALT_EXTRACTOR = UpgradeDef(
    id="u_salt_extractor", name="Salt Extractor",
    description="Salt harvest chance +30%. Auto-harvested.",
    cost={"concentrate": 3, "cable": 2, "iron_ingot": 4},
    tier=2,
    harvest_chance_bonus=0.30,
    chance_affected_ids=("salt",),
    auto_resource_ids=("salt",),
    unlock_requires=("u_faster_auto",),
)

U_DEEP_VEIN = UpgradeDef(
    id="u_deep_vein", name="Deep Vein Mining",
    description="Coal harvest chance +25%. Auto-harvested.",
    cost={"iron_ingot": 6, "cable": 3, "alloy_dust": 4},
    tier=2,
    harvest_chance_bonus=0.25,
    chance_affected_ids=("coal",),
    auto_resource_ids=("coal",),
    unlock_requires=("u_forge_tune",),
)

U_PRECISION_TOOLS = UpgradeDef(
    id="u_precision_tools", name="Precision Tools",
    description="Harvest yields +75% across all resources.",
    cost={"steel": 2, "lens": 3, "cable": 4},
    tier=3,
    harvest_mult=1.75,
    unlock_requires=("u_forge_tune",),
)

U_MASTER_FORGE = UpgradeDef(
    id="u_master_forge", name="Master Forge",
    description="All crafting 40% faster. The pinnacle of efficiency.",
    cost={"resonator": 1, "steel": 4, "catalyst": 2},
    tier=3,
    craft_speed_mult=0.60,
    unlock_requires=("u_forge_tune", "u_precision_tools"),
)

U_VOID_AUTOMATION = UpgradeDef(
    id="u_void_automation", name="Void Automation",
    description="All automation runs 50% faster. Clay auto-harvested.",
    cost={"resonator": 2, "conduit": 3, "prism": 2},
    tier=3,
    auto_interval_mult=0.50,
    auto_resource_ids=("clay",),
    unlock_requires=("u_faster_auto", "u_deep_vein"),
)

# ============================================================
# Registry
# ============================================================

ALL_UPGRADES: list[UpgradeDef] = [
    U_BETTER_HANDS, U_LUCKY_FINDS, U_SAND_SCOOP,
    U_AUTO_STONE, U_AUTO_WOOD, U_AUTO_FIBER, U_AUTO_WATER, U_FASTER_AUTO,
    U_FORGE_TUNE, U_AUTO_SAND, U_SALT_EXTRACTOR, U_DEEP_VEIN,
    U_PRECISION_TOOLS, U_MASTER_FORGE, U_VOID_AUTOMATION,
]

UPGRADE_BY_ID: dict[str, UpgradeDef] = {u.id: u for u in ALL_UPGRADES}


def get_upgrade(uid: str) -> UpgradeDef:
    if uid not in UPGRADE_BY_ID:
        raise KeyError(f"Unknown upgrade id: {uid!r}")
    return UPGRADE_BY_ID[uid]


# ============================================================
# UpgradeState — tracks what the player has purchased
# ============================================================

class UpgradeState:
    def __init__(self) -> None:
        self.purchased: set[str] = set()
        log.debug("UpgradeState initialised.")

    def is_purchased(self, uid: str) -> bool:
        return uid in self.purchased

    def purchase(self, uid: str) -> None:
        self.purchased.add(uid)
        log.info("Upgrade purchased: %s", uid)

    def is_unlocked(self, upg: UpgradeDef) -> bool:
        """Visible/purchasable when all prereqs are met."""
        return all(self.is_purchased(req) for req in upg.unlock_requires)

    # Aggregated effects
    def harvest_mult(self) -> float:
        mult = 1.0
        for uid in self.purchased:
            mult *= UPGRADE_BY_ID[uid].harvest_mult
        return mult

    def harvest_chance_bonus(self) -> float:
        bonus = 0.0
        for uid in self.purchased:
            bonus += UPGRADE_BY_ID[uid].harvest_chance_bonus
        return bonus

    def harvest_chance_bonus_for(self, resource_id: str) -> float:
        """Chance bonus that applies specifically to the given resource."""
        bonus = 0.0
        for uid in self.purchased:
            upg = UPGRADE_BY_ID[uid]
            if resource_id in upg.chance_affected_ids:
                bonus += upg.harvest_chance_bonus
        return bonus

    def craft_speed_mult(self) -> float:
        mult = 1.0
        for uid in self.purchased:
            mult *= UPGRADE_BY_ID[uid].craft_speed_mult
        return mult

    def auto_interval_mult(self) -> float:
        mult = 1.0
        for uid in self.purchased:
            mult *= UPGRADE_BY_ID[uid].auto_interval_mult
        return mult

    def automated_resources(self) -> set[str]:
        result: set[str] = set()
        for uid in self.purchased:
            for rid in UPGRADE_BY_ID[uid].auto_resource_ids:
                result.add(rid)
        return result

    def to_dict(self) -> dict:
        return {"purchased": list(self.purchased)}

    def from_dict(self, data: dict) -> None:
        self.purchased = set(data.get("purchased", []))
        log.info("UpgradeState loaded: %d purchased.", len(self.purchased))
