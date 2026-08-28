"""
ui/main_window.py - Root application window for Crafted Depths.

Layout:
  ┌─────────────────────────────────────────────────┐
  │  Title bar + tier badge + play time + save btn   │
  ├─────────────────────────────────────────────────┤
  │  [Harvest] [Crafting] [Inventory] [Upgrades]     │
  │             [Codex]                              │
  │  (main tab widget)                               │
  └─────────────────────────────────────────────────┘

The QTimer drives:
  - game_state.tick() every 500ms  (auto-harvest check)
  - UI autosave every 60s
"""
from __future__ import annotations
import time
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QStatusBar
)
from PyQt6.QtCore import QTimer

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from ui.harvest_panel import HarvestPanel
from ui.crafting_panel import CraftingPanel
from ui.inventory_panel import InventoryPanel
from ui.upgrades_panel import UpgradesPanel
from ui.codex_panel import CodexPanel
from logger import get_logger

log = get_logger(__name__)

TICK_INTERVAL_MS = 500       # game tick rate
AUTOSAVE_INTERVAL_MS = 60_000


class TitleBar(QWidget):
    """Custom top bar: game title, tier, playtime, save button."""

    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._start = time.monotonic()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(14)

        title = QLabel("Crafted Depths")
        title.setStyleSheet(
            f"font-size: 20px; font-weight: 800; color: {COLORS['text']};"
            f" letter-spacing: 1px; background: transparent;"
        )
        layout.addWidget(title)

        self._tier_lbl = QLabel("RAW")
        self._tier_lbl.setStyleSheet(
            f"color: {TIER_COLORS[0]}; background: {TIER_COLORS[0]}22;"
            f" border: 1px solid {TIER_COLORS[0]}55; border-radius: 5px;"
            f" padding: 2px 10px; font-size: 11px; font-weight: 700; letter-spacing: 2px;"
        )
        layout.addWidget(self._tier_lbl)

        layout.addStretch()

        self._crafts_lbl = QLabel("0 crafts")
        self._crafts_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        layout.addWidget(self._crafts_lbl)

        self._time_lbl = QLabel("0:00")
        self._time_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        layout.addWidget(self._time_lbl)

        save_btn = QPushButton("💾 Save")
        save_btn.setObjectName("t1btn")
        save_btn.setFixedHeight(28)
        save_btn.clicked.connect(self._on_save)
        layout.addWidget(save_btn)

        self.setStyleSheet(f"background: {COLORS['surface']}; border-bottom: 1px solid {COLORS['border']};")

        gs.register_change_callback(self.refresh)

    def refresh(self) -> None:
        tier = self._gs.progression.highest_tier
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        tier_name = self._gs.progression.tier_name()
        self._tier_lbl.setText(tier_name.upper())
        self._tier_lbl.setStyleSheet(
            f"color: {color}; background: {color}22;"
            f" border: 1px solid {color}55; border-radius: 5px;"
            f" padding: 2px 10px; font-size: 11px; font-weight: 700; letter-spacing: 2px;"
        )
        self._crafts_lbl.setText(f"{self._gs.total_crafts} crafts")

    def update_time(self) -> None:
        elapsed = int(self._gs.play_time_seconds)
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        if h:
            self._time_lbl.setText(f"{h}:{m:02d}:{s:02d}")
        else:
            self._time_lbl.setText(f"{m}:{s:02d}")

    def _on_save(self) -> None:
        self._gs.save()
        log.info("Manual save triggered from UI.")


class MainWindow(QMainWindow):
    def __init__(self, gs: GameState):
        super().__init__()
        self._gs = gs

        self.setWindowTitle("Crafted Depths")
        self.setMinimumSize(900, 640)
        self.resize(1100, 720)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Title bar
        self._titlebar = TitleBar(gs)
        root.addWidget(self._titlebar)

        # Main tab widget
        tabs = QTabWidget()
        tabs.setDocumentMode(True)

        self._harvest_panel  = HarvestPanel(gs)
        self._crafting_panel = CraftingPanel(gs)
        self._inv_panel      = InventoryPanel(gs)
        self._upg_panel      = UpgradesPanel(gs)
        self._codex_panel    = CodexPanel(gs)

        tabs.addTab(self._harvest_panel,  "⛏  Harvest")
        tabs.addTab(self._crafting_panel, "⚗  Craft")
        tabs.addTab(self._inv_panel,      "📦  Inventory")
        tabs.addTab(self._upg_panel,      "⬆  Upgrades")
        tabs.addTab(self._codex_panel,    "📖  Codex")

        root.addWidget(tabs)

        # Status bar
        self._status = QStatusBar()
        self._status.setStyleSheet(
            f"background: {COLORS['surface']}; color: {COLORS['text_muted']};"
            f" border-top: 1px solid {COLORS['border']}; font-size: 11px;"
        )
        self.setStatusBar(self._status)
        self._status.showMessage("Welcome to Crafted Depths. Start by harvesting raw materials.")

        # Timers
        self._tick_timer = QTimer(self)
        self._tick_timer.timeout.connect(self._on_tick)
        self._tick_timer.start(TICK_INTERVAL_MS)

        self._autosave_timer = QTimer(self)
        self._autosave_timer.timeout.connect(self._autosave)
        self._autosave_timer.start(AUTOSAVE_INTERVAL_MS)

        log.info("MainWindow initialized.")

    def _on_tick(self) -> None:
        try:
            self._gs.tick()
            self._titlebar.update_time()
        except Exception as exc:
            log.error("Exception in game tick: %s", exc, exc_info=True)

    def _autosave(self) -> None:
        self._gs.save()
        self._status.showMessage("Autosaved.", 3000)

    def closeEvent(self, event) -> None:
        log.info("Window closing — saving game.")
        self._gs.save()
        event.accept()
