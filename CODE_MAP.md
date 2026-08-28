# CODE MAP — Crafted Depths

Quick reference for navigating the codebase. Read this first.

---

## Entry Point

| File | Purpose |
|------|---------|
| `main.py` | Start here. Boots deps → logger → app → GameState → MainWindow |
| `deps.py` | Auto-installs PyQt6 via pip before any imports |
| `logger.py` | Central logging. `get_logger(__name__)` everywhere |
| `theme.py` | Global QSS stylesheet + color constants (`COLORS`, `TIER_COLORS`) |

---

## Game Logic  (`game/`)

| File | Purpose |
|------|---------|
| `game/resources.py` | `ResourceDef` dataclass + all 30 resource definitions. `RESOURCE_BY_ID` dict. |
| `game/recipes.py` | `Recipe` dataclass + all 22 crafting recipes. `RECIPE_BY_ID` dict. Tier 1-3 with unlock chains. |
| `game/inventory.py` | `Inventory` class — single source of truth for resource quantities. `add()`, `remove()`, `can_afford()`, `deduct_all()`. |
| `game/upgrades.py` | `UpgradeDef` dataclass + all 15 upgrades. `UpgradeState` class tracks purchased upgrades and exposes aggregate multipliers. |
| `game/harvesting.py` | `manual_harvest()` and `auto_harvest_tick()`. Applies upgrade multipliers + probability rolls. |
| `game/crafting.py` | `CraftingEngine` — recipe visibility (unlock logic), `can_craft()`, `craft()`, `effective_time()`. |
| `game/progression.py` | `ProgressionTracker` — tracks highest tier reached and tier craft totals. |
| `game/game_state.py` | `GameState` — owns all subsystems. `tick()` drives auto-harvest. `save()`/`load()` JSON. `register_change_callback()` for UI. |

---

## UI  (`ui/`)

| File | Purpose |
|------|---------|
| `ui/widgets.py` | Shared reusable widgets: `ResourceBadge`, `CostRow`, `FlashLabel`, `AmountSelector`, `SectionHeader`, `HLine`, `card_frame()`, `TierBadge` |
| `ui/main_window.py` | `MainWindow` (QMainWindow) — root window, title bar, tab routing, QTimer for tick + autosave |
| `ui/harvest_panel.py` | `HarvestPanel` + `HarvestCard` — clickable resource harvest cards, auto badge |
| `ui/crafting_panel.py` | `CraftingPanel` + `RecipeDetailPane` — tier-tabbed recipe list + right-pane detail with qty selector |
| `ui/inventory_panel.py` | `InventoryPanel` — all resources grouped by tier with relative progress bars |
| `ui/upgrades_panel.py` | `UpgradesPanel` + `UpgradeCard` — purchase upgrades, cost display, prereq gating |
| `ui/codex_panel.py` | `CodexPanel` + `CodexEntry` — reference book, locked recipes shown as ???, discovered marked |

---

## Data Flow

```
QTimer (500ms)
  └── GameState.tick()
        └── auto_harvest_tick() → Inventory.add()
              └── _notify() → all registered UI callbacks

Player click (HarvestCard)
  └── GameState.manual_harvest() → manual_harvest() → Inventory.add()
        └── _notify()

Player craft (RecipeDetailPane)
  └── GameState.craft() → CraftingEngine.craft() → Inventory.deduct_all() + add()
        └── ProgressionTracker.record_craft()
              └── _notify()

Player upgrade (UpgradeCard)
  └── GameState.purchase_upgrade() → Inventory.deduct_all() + UpgradeState.purchase()
        └── _notify()
```

---

## Adding Content

- **New resource:** Add a `ResourceDef` in `game/resources.py`, append to `ALL_RESOURCES`.
- **New recipe:** Add a `Recipe` in `game/recipes.py`, append to `ALL_RECIPES`. Set `unlock_requires` to gate it.
- **New upgrade:** Add an `UpgradeDef` in `game/upgrades.py`, append to `ALL_UPGRADES`. Add effect handling in `UpgradeState` if it's a new effect type.
- **New UI panel:** Create `ui/my_panel.py`, instantiate in `ui/main_window.py`, add a tab.

---

## Debug Tips

- All logs go to `crafted_depths.log` and stdout (if `DEBUG_MODE=True` in `logger.py`).
- Every unexpected value/type is logged with `log.warning(...)` at the point of detection.
- Exceptions in UI callbacks are caught and logged in `GameState._notify()` — they won't crash the app.
- The last logged line before a crash tells you where it broke.
- To reset: delete `crafted_depths_save.json`.
