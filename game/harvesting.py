"""
game/harvesting.py - Manual and automated harvesting logic.

Handles:
  - Manual click harvest (with probability + upgrade multipliers)
  - Auto-harvest tick (called by the game loop)
"""
from __future__ import annotations
import random
from logger import get_logger
from game.resources import ResourceDef, RESOURCE_BY_ID
from game.inventory import Inventory
from game.upgrades import UpgradeState

log = get_logger(__name__)

# Base auto-harvest interval in seconds (before multipliers)
BASE_AUTO_INTERVAL: float = 5.0


def manual_harvest(resource: ResourceDef, inventory: Inventory, upgrade_state: UpgradeState) -> float:
    """
    Attempt a manual harvest of a resource.
    Returns the amount harvested (0 on miss).
    Only call for harvestable resources.
    """
    if not resource.harvestable:
        log.warning("manual_harvest called on non-harvestable resource=%r", resource.id)
        return 0.0

    chance = min(1.0, resource.harvest_chance + upgrade_state.harvest_chance_bonus_for(resource.id))
    if random.random() > chance:
        return 0.0

    amount = resource.base_harvest_amount * upgrade_state.harvest_mult()
    inventory.add(resource.id, amount)
    return amount


def auto_harvest_tick(inventory: Inventory, upgrade_state: UpgradeState) -> dict[str, float]:
    """
    Called on each auto-harvest tick. Harvests all automated resources.
    Returns dict of {resource_id: amount_added}.
    """
    automated = upgrade_state.automated_resources()
    if not automated:
        return {}

    results: dict[str, float] = {}
    mult = upgrade_state.harvest_mult()

    for rid in automated:
        res = RESOURCE_BY_ID.get(rid)
        if res is None:
            log.warning("auto_harvest_tick: unknown resource_id=%r in automated set", rid)
            continue
        chance = min(1.0, res.harvest_chance + upgrade_state.harvest_chance_bonus_for(rid))
        if random.random() <= chance:
            amount = res.base_harvest_amount * mult
            inventory.add(rid, amount)
            results[rid] = amount

    if results:
        log.debug("auto_harvest tick: %s", results)
    return results


def effective_auto_interval(upgrade_state: UpgradeState) -> float:
    """Actual interval in seconds between auto-harvest ticks."""
    return BASE_AUTO_INTERVAL * upgrade_state.auto_interval_mult()
