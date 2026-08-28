"""
game/inventory.py - Inventory state. Tracks all resource quantities.

The Inventory is the single source of truth for what the player has.
All modifications go through add() / remove() / can_afford() to ensure
validation and logging happen in one place.
"""
from __future__ import annotations
from logger import get_logger
from game.resources import RESOURCE_BY_ID

log = get_logger(__name__)


class Inventory:
    """Holds float quantities of every resource."""

    def __init__(self) -> None:
        self._amounts: dict[str, float] = {rid: 0.0 for rid in RESOURCE_BY_ID}
        log.debug("Inventory initialised with %d resource slots.", len(self._amounts))

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get(self, resource_id: str) -> float:
        if resource_id not in self._amounts:
            log.warning("get() called with unknown resource_id=%r", resource_id)
            return 0.0
        return self._amounts[resource_id]

    def get_all(self) -> dict[str, float]:
        """Return a shallow copy of all amounts."""
        return dict(self._amounts)

    def has_any(self) -> bool:
        return any(v > 0 for v in self._amounts.values())

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def add(self, resource_id: str, amount: float) -> None:
        if resource_id not in self._amounts:
            log.warning("add() unknown resource_id=%r amount=%s", resource_id, amount)
            return
        if amount < 0:
            log.warning("add() called with negative amount=%s for %r", amount, resource_id)
            return
        self._amounts[resource_id] += amount

    def remove(self, resource_id: str, amount: float) -> bool:
        """Remove amount. Returns True on success, False if insufficient."""
        if resource_id not in self._amounts:
            log.warning("remove() unknown resource_id=%r", resource_id)
            return False
        if self._amounts[resource_id] < amount - 1e-9:
            return False
        self._amounts[resource_id] = max(0.0, self._amounts[resource_id] - amount)
        return True

    # ------------------------------------------------------------------
    # Batch helpers
    # ------------------------------------------------------------------

    def can_afford(self, costs: dict[str, float]) -> bool:
        """True if all costs can be covered."""
        for rid, amt in costs.items():
            if self.get(rid) < amt - 1e-9:
                return False
        return True

    def deduct_all(self, costs: dict[str, float]) -> bool:
        """Atomically deduct all costs. Returns False and rolls back if insufficient."""
        if not self.can_afford(costs):
            return False
        for rid, amt in costs.items():
            self._amounts[rid] = max(0.0, self._amounts[rid] - amt)
        return True

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return dict(self._amounts)

    def from_dict(self, data: dict) -> None:
        for rid, val in data.items():
            if rid in self._amounts:
                self._amounts[rid] = float(val)
            else:
                log.warning("from_dict: unknown resource_id=%r — skipping", rid)
        log.info("Inventory loaded from save data.")
