"""
ui/inventory_panel.py - Inventory panel.

Shows all resources in a scrollable list grouped by tier.
Each row shows icon, name, amount, and a subtle tier-colored bar.
Resources with 0 quantity are dimmed but still shown (so the player
knows what exists to work toward).
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QSizePolicy, QProgressBar
)
from PyQt6.QtCore import Qt

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from game.resources import ALL_RESOURCES, ResourceDef, TIER_NAMES, resources_by_tier
from ui.widgets import SectionHeader, SubHeader, HLine, TierBadge
from logger import get_logger

log = get_logger(__name__)

# Display cap for the relative progress bar per resource
_BAR_SOFT_MAX = 500.0


def _fmt(v: float) -> str:
    if v >= 1_000_000: return f"{v/1_000_000:.2f}M"
    if v >= 1_000: return f"{v/1_000:.1f}k"
    return f"{v:.1f}"


class ResourceRow(QWidget):
    """Single resource row in the inventory list."""

    def __init__(self, resource: ResourceDef, parent=None):
        super().__init__(parent)
        self._res = resource
        tier = resource.tier
        self._tier_color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Icon
        icon = QLabel(resource.icon)
        icon.setStyleSheet("font-size: 16px; background: transparent;")
        icon.setFixedWidth(24)
        layout.addWidget(icon)

        # Name
        name = QLabel(resource.name)
        name.setStyleSheet(f"font-size: 12px; color: {COLORS['text']}; background: transparent;")
        name.setFixedWidth(110)
        name.setToolTip(resource.description)
        layout.addWidget(name)

        # Progress bar (relative abundance hint)
        self._bar = QProgressBar()
        self._bar.setRange(0, 1000)
        self._bar.setValue(0)
        self._bar.setFixedHeight(5)
        self._bar.setTextVisible(False)
        self._bar.setStyleSheet(
            f"QProgressBar {{ background: {COLORS['surface2']}; border: none; border-radius: 2px; }}"
            f"QProgressBar::chunk {{ background: {self._tier_color}44; border-radius: 2px; }}"
        )
        self._bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self._bar)

        # Amount
        self._amt_lbl = QLabel("0")
        self._amt_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._amt_lbl.setFixedWidth(70)
        self._amt_lbl.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {self._tier_color}; background: transparent;")
        layout.addWidget(self._amt_lbl)

    def update_amount(self, amount: float) -> None:
        self._amt_lbl.setText(_fmt(amount))
        # dim row if empty
        alpha = "ff" if amount > 0 else "44"
        self._amt_lbl.setStyleSheet(
            f"font-size: 13px; font-weight: 700; color: {self._tier_color}{alpha}; background: transparent;"
        )
        bar_val = int(min(1000, (amount / _BAR_SOFT_MAX) * 1000))
        self._bar.setValue(bar_val)


class InventoryPanel(QWidget):
    """Tab: Inventory — all resource quantities grouped by tier."""

    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._rows: dict[str, ResourceRow] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        root.addWidget(SectionHeader("Inventory"))
        sub = SubHeader("All resources. Craft-only resources only appear when their recipe is unlocked.")
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addWidget(HLine())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(4)

        for tier in range(4):
            color = TIER_COLORS[tier]
            tier_hdr = QLabel(f"  {TIER_NAMES[tier].upper()}")
            tier_hdr.setStyleSheet(
                f"color: {color}; font-size: 11px; font-weight: 700; letter-spacing: 2px;"
                f" background: {color}18; border-radius: 4px; padding: 3px 0;"
            )
            container_layout.addWidget(tier_hdr)

            for res in resources_by_tier(tier):
                row = ResourceRow(res)
                self._rows[res.id] = row
                container_layout.addWidget(row)

            spacer = QLabel()
            spacer.setFixedHeight(6)
            container_layout.addWidget(spacer)

        container_layout.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)

        gs.register_change_callback(self.refresh)

    def refresh(self) -> None:
        inv = self._gs.inventory
        for rid, row in self._rows.items():
            row.update_amount(inv.get(rid))
