"""
game/progression.py - Progression tier tracking and unlock logic.

Tracks the player's highest achieved tier and unlocks new content
as they first craft higher-tier items. The tier system is purely
informational/UI — actual gating happens in recipes.py (unlock_requires).

Tiers:
  0 = Raw      (starting)
  1 = Refined  (first Tier-1 craft)
  2 = Arcane   (first Tier-2 craft)
  3 = Void     (first Tier-3 craft)
"""
from __future__ import annotations
from logger import get_logger
from game.resources import RESOURCE_BY_ID, TIER_NAMES

log = get_logger(__name__)


class ProgressionTracker:
    def __init__(self) -> None:
        self.highest_tier: int = 0
        # Total of each tier ever crafted (output qty)
        self.tier_totals: dict[int, float] = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0}
        log.debug("ProgressionTracker initialised.")

    def record_craft(self, output_resource_id: str, qty: float) -> bool:
        """
        Call after a successful craft. Returns True if tier advanced.
        """
        res = RESOURCE_BY_ID.get(output_resource_id)
        if res is None:
            log.warning("record_craft: unknown resource_id=%r", output_resource_id)
            return False
        tier = res.tier
        self.tier_totals[tier] = self.tier_totals.get(tier, 0.0) + qty
        if tier > self.highest_tier:
            old = self.highest_tier
            self.highest_tier = tier
            log.info("Tier advanced: %d (%s) → %d (%s)",
                     old, TIER_NAMES[old], tier, TIER_NAMES[tier])
            return True
        return False

    def tier_name(self) -> str:
        return TIER_NAMES.get(self.highest_tier, "Unknown")

    def to_dict(self) -> dict:
        return {
            "highest_tier": self.highest_tier,
            "tier_totals": self.tier_totals,
        }

    def from_dict(self, data: dict) -> None:
        self.highest_tier = int(data.get("highest_tier", 0))
        for k, v in data.get("tier_totals", {}).items():
            self.tier_totals[int(k)] = float(v)
        log.info("ProgressionTracker loaded: highest_tier=%d", self.highest_tier)
