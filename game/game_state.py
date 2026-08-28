"""
game/game_state.py - Central game state. Owns all subsystems.

This is the single object passed around the UI. It owns:
  - Inventory
  - UpgradeState
  - CraftingEngine
  - ProgressionTracker
  - Save/load (JSON to crafted_depths_save.json)
  - Signals hook: on_state_changed (callable list, UI registers here)

The game loop (auto-harvest tick) is driven by a QTimer in main_window.py,
which calls game_state.tick() on each interval.
"""
from __future__ import annotations
import json
import time
from pathlib import Path
from logger import get_logger
from game.inventory import Inventory
from game.upgrades import UpgradeState
from game.crafting import CraftingEngine
from game.progression import ProgressionTracker
from game.harvesting import auto_harvest_tick, effective_auto_interval
from game.resources import ResourceDef

log = get_logger(__name__)

SAVE_FILE = Path(__file__).parent.parent / "crafted_depths_save.json"


class GameState:
    def __init__(self) -> None:
        self.inventory = Inventory()
        self.upgrade_state = UpgradeState()
        self.crafting = CraftingEngine(self.inventory, self.upgrade_state)
        self.progression = ProgressionTracker()

        # Time tracking for auto-harvest
        self._last_auto_tick: float = time.monotonic()

        # UI callback hooks — UI registers lambdas here
        self._on_state_changed: list = []

        # Stats
        self.total_crafts: int = 0
        self.play_time_seconds: float = 0.0
        self._loaded_play_time: float = 0.0
        self._session_start: float = time.monotonic()

        log.info("GameState initialised.")

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------

    def register_change_callback(self, cb) -> None:
        """Register a zero-arg callable to be called on any state change."""
        self._on_state_changed.append(cb)

    def _notify(self) -> None:
        for cb in self._on_state_changed:
            try:
                cb()
            except Exception as exc:
                log.error("Exception in state-changed callback: %s", exc, exc_info=True)

    # ------------------------------------------------------------------
    # Tick (called by QTimer)
    # ------------------------------------------------------------------

    def tick(self) -> None:
        """Called frequently. Checks if auto-harvest interval elapsed."""
        now = time.monotonic()
        self.play_time_seconds = self._loaded_play_time + (now - self._session_start)
        interval = effective_auto_interval(self.upgrade_state)
        if now - self._last_auto_tick >= interval:
            self._last_auto_tick = now
            results = auto_harvest_tick(self.inventory, self.upgrade_state)
            if results:
                self._notify()

    # ------------------------------------------------------------------
    # Manual harvest
    # ------------------------------------------------------------------

    def manual_harvest(self, resource: ResourceDef) -> float:
        from game.harvesting import manual_harvest
        amount = manual_harvest(resource, self.inventory, self.upgrade_state)
        if amount > 0:
            self._notify()
        return amount

    # ------------------------------------------------------------------
    # Crafting
    # ------------------------------------------------------------------

    def craft(self, recipe_id: str, qty: int) -> tuple[bool, str]:
        from game.recipes import RECIPE_BY_ID
        recipe = RECIPE_BY_ID.get(recipe_id)
        if recipe is None:
            msg = f"Unknown recipe: {recipe_id}"
            log.error(msg)
            return False, msg
        success, msg = self.crafting.craft(recipe, qty)
        if success:
            self.total_crafts += 1
            self.progression.record_craft(recipe.output_id, recipe.output_qty * qty)
            self._notify()
        return success, msg

    # ------------------------------------------------------------------
    # Upgrades
    # ------------------------------------------------------------------

    def purchase_upgrade(self, upgrade_id: str) -> tuple[bool, str]:
        from game.upgrades import UPGRADE_BY_ID
        upg = UPGRADE_BY_ID.get(upgrade_id)
        if upg is None:
            return False, f"Unknown upgrade: {upgrade_id}"
        if self.upgrade_state.is_purchased(upgrade_id):
            return False, "Already purchased."
        if not self.upgrade_state.is_unlocked(upg):
            return False, "Prerequisites not met."
        costs = {rid: float(amt) for rid, amt in upg.cost.items()}
        if not self.inventory.deduct_all(costs):
            return False, "Not enough resources."
        self.upgrade_state.purchase(upgrade_id)
        self._notify()
        return True, f"Purchased: {upg.name}"

    # ------------------------------------------------------------------
    # Save / Load
    # ------------------------------------------------------------------

    def save(self) -> None:
        data = {
            "inventory": self.inventory.to_dict(),
            "upgrades": self.upgrade_state.to_dict(),
            "crafting": self.crafting.to_dict(),
            "progression": self.progression.to_dict(),
            "total_crafts": self.total_crafts,
            "play_time_seconds": self.play_time_seconds,
        }
        try:
            SAVE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
            log.info("Game saved to %s", SAVE_FILE)
        except OSError as e:
            log.error("Save failed: %s", e)

    def load(self) -> bool:
        if not SAVE_FILE.exists():
            log.info("No save file found, starting fresh.")
            return False
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            self.inventory.from_dict(data.get("inventory", {}))
            self.upgrade_state.from_dict(data.get("upgrades", {}))
            self.crafting.from_dict(data.get("crafting", {}))
            self.progression.from_dict(data.get("progression", {}))
            self.total_crafts = int(data.get("total_crafts", 0))
            self.play_time_seconds = float(data.get("play_time_seconds", 0))
            self._loaded_play_time = self.play_time_seconds
            log.info("Game loaded from %s", SAVE_FILE)
            return True
        except Exception as e:
            log.error("Load failed: %s", e, exc_info=True)
            return False
