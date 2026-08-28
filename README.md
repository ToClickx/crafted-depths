<img width="1377" height="938" alt="image" src="https://github.com/user-attachments/assets/d5ade146-b689-4e57-a699-fdd50eb9ee7a" />

# Crafted Depths

A dark-mode **incremental crafting game** built with **Python + PyQt6**. Harvest raw materials, refine them through a deep cross-tier recipe tree, automate with upgrades, and push your chain to the endgame **Void** tier. Warming this game is addictive.

![Python](https://img.shields.io/badge/Python-3.8%2B-%233776AB) ![PyQt6](https://img.shields.io/badge/PyQt6-6-green) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Why this project stands out

A clean, working desktop game that demonstrates **testable, layered Python engineering**:

- **Decoupled architecture.** The entire game engine in `game/` is pure Python with zero Qt imports — every subsystem is a plain `dataclass` or small class you can exercise in isolation. All UI lives in `ui/`.
- **Single source of truth.** `GameState` owns one `Inventory`, one `UpgradeState`, one `CraftingEngine`, and one `ProgressionTracker`, and exposes a single notify/callback bus. UI code never mutates state directly — it calls the state and refreshes.
- **Content is data, not code.** Recipes, resources, and upgrades are declared as data structures. Adding a new recipe means appending a datapoint — no UI code changes.
- **Self-bootstrapping.** `main.py` auto-installs its single third-party dependency (PyQt6) before anything else runs. No venv or manual `pip install` ceremony.
- **Resilient runtime.** Auto-save every 60 s and on close, JSON save/load with error isolation, a rotating debug log, clamped probabilities, and never-negative resources.

---

## Running it

Requirements: Python 3.8+ with `pip` on PATH.

```bash
python main.py
```

PyQt6 is detected and, if missing, installed automatically.

## Gameplay loop

1. **Harvest** raw materials (🪨 Stone, 🪵 Wood, 🌿 Fiber, …). Rarer ones have a per-click drop chance that upgrades can improve.
2. **Craft** them into refined goods (🟫 Planks, 🪢 Rope, 🔥 Glass…). Crafting a recipe for the first time unlocks deeper ones.
3. **Upgrade** — spend resources to automate harvesting, boost yields, and speed up the forge.
4. **Reach Void** — the Resonator is the final grand craft.

### Content scale

| Content | Amount |
|---------|--------|
| Resources | 30 across 4 tiers |
| Crafting recipes | 22, unlock-chained |
| Upgrades | 15 (automation · yield · speed) |

**Tiers:** Raw → Refined → Arcane → **Void**

---

## Project structure

```
crafted-depths/
├── main.py               # Entry point: deps → logger → app → state → window
├── deps.py               # Auto-installs PyQt6 before third-party imports
├── logger.py             # Central logging (rotating files + namespaced loggers)
├── theme.py              # Global QSS stylesheet and colour palette
├── game/                 # Pure game logic — no Qt imports
│   ├── resources.py      #   ResourceDef dataclass + 30 resources
│   ├── recipes.py        #   Recipe dataclass + 22 unlock-chained recipes
│   ├── inventory.py      #   Single source of truth for quantities
│   ├── upgrades.py       #   UpgradeDef + aggregate multiplier engine
│   ├── harvesting.py     #   Manual + automated harvest roll logic
│   ├── crafting.py       #   CraftingEngine: visibility, affordability, craft
│   ├── progression.py    #   Tier tracking + stats
│   └── game_state.py     #   Owns subsystems; tick(), save()/load()
└── ui/                   # PyQt6 presentation layer
    ├── widgets.py        # Reusable widgets (badges, cards, flash labels)
    ├── main_window.py    # Root window, tab routing, game timers
    ├── harvest_panel.py  # Manual-harvest cards grid
    ├── crafting_panel.py # Recipe list + detail pane + quantity picker
    ├── inventory_panel.py # All resources grouped by tier
    ├── upgrades_panel.py # Upgrade purchase cards
    └── codex_panel.py    # Full recipe reference book
```

### Data flow

```
QTimer (500 ms) ─► GameState.tick() ─► auto_harvest_tick() ─► Inventory
                                                                 └► _notify() ─► all UI callbacks

Player click     ─► GameState.manual_harvest() ─► Inventory ─► _notify()
Player craft     ─► GameState.craft() ─► CraftingEngine.craft() ─► Inventory ─► _notify()
Player upgrade   ─► GameState.purchase_upgrade() ─► Inventory ─► UpgradeState ─► _notify()
```

---

## Resilience & developer notes

- Auto-saves every 60 s and on window close — no progress lost on quit.
- Save file: `crafted_depths_save.json` (readable JSON). Delete it to reset.
- Corrupt/partial save data is caught and logged; the game starts fresh instead of crashing.
- All events go to `crafted_depths.log` (rotating, 2 MB × 3). Set `DEBUG_MODE = True` in `logger.py` for verbose output.

| Task | Command |
|------|---------|
| Play | `python main.py` |
| Verbose logging | set `DEBUG_MODE = True` in `logger.py`, follow `crafted_depths.log` |
| Reset progress | delete `crafted_depths_save.json` |

## License

MIT — see [LICENSE](LICENSE).
