"""
game/crafting.py - Crafting engine.

Handles:
  - Recipe availability checks (unlocks + inventory)
  - Crafting a batch of N (integer >= 1)
  - Craft speed from upgrades
  - Tracking which recipes have been crafted at least once (for unlocks)
"""
from __future__ import annotations
from logger import get_logger
from game.recipes import Recipe, ALL_RECIPES, RECIPE_BY_ID
from game.inventory import Inventory
from game.upgrades import UpgradeState

log = get_logger(__name__)


class CraftingEngine:
    def __init__(self, inventory: Inventory, upgrade_state: UpgradeState) -> None:
        self._inv = inventory
        self._upg = upgrade_state
        # Set of recipe ids crafted at least once
        self.crafted_once: set[str] = set()
        log.debug("CraftingEngine initialised.")

    # ------------------------------------------------------------------
    # Unlock logic
    # ------------------------------------------------------------------

    def is_visible(self, recipe: Recipe) -> bool:
        """Recipe is visible if all its unlock_requires have been crafted once."""
        return all(rid in self.crafted_once for rid in recipe.unlock_requires)

    def can_craft(self, recipe: Recipe, qty: int = 1) -> bool:
        """True if player has enough resources to craft qty batches."""
        if qty < 1:
            log.warning("can_craft called with qty=%d (< 1)", qty)
            return False
        costs = {rid: amt * qty for rid, amt in recipe.inputs.items()}
        return self._inv.can_afford(costs)

    # ------------------------------------------------------------------
    # Craft
    # ------------------------------------------------------------------

    def craft(self, recipe: Recipe, qty: int = 1) -> tuple[bool, str]:
        """
        Attempt to craft qty batches.
        Returns (success: bool, message: str).
        """
        if qty < 1:
            msg = f"Craft quantity must be >= 1, got {qty}."
            log.warning("craft() %s qty=%d — invalid", recipe.id, qty)
            return False, msg

        if not self.is_visible(recipe):
            msg = f"{recipe.name} is not yet unlocked."
            log.debug("craft() %s not visible", recipe.id)
            return False, msg

        costs = {rid: float(amt * qty) for rid, amt in recipe.inputs.items()}

        if not self._inv.deduct_all(costs):
            missing = {
                rid: costs[rid] - self._inv.get(rid)
                for rid in costs
                if self._inv.get(rid) < costs[rid]
            }
            msg = "Not enough resources: " + ", ".join(
                f"{rid} (need {missing[rid]:.0f} more)" for rid in missing
            )
            log.debug("craft() %s x%d failed — insufficient: %s", recipe.id, qty, missing)
            return False, msg

        output_amt = recipe.output_qty * qty
        self._inv.add(recipe.output_id, float(output_amt))
        self.crafted_once.add(recipe.id)

        log.info("Crafted %s x%d → %s x%d", recipe.id, qty, recipe.output_id, output_amt)
        return True, f"Crafted {output_amt}x {recipe.name}."

    # ------------------------------------------------------------------
    # Effective craft time (for UI feedback)
    # ------------------------------------------------------------------

    def effective_time(self, recipe: Recipe) -> float:
        return recipe.crafting_time * self._upg.craft_speed_mult()

    # ------------------------------------------------------------------
    # Visible recipes list
    # ------------------------------------------------------------------

    def visible_recipes(self) -> list[Recipe]:
        return [r for r in ALL_RECIPES if self.is_visible(r)]

    def all_recipes(self) -> list[Recipe]:
        return ALL_RECIPES

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {"crafted_once": list(self.crafted_once)}

    def from_dict(self, data: dict) -> None:
        self.crafted_once = set(data.get("crafted_once", []))
        log.info("CraftingEngine loaded: %d recipes known.", len(self.crafted_once))
