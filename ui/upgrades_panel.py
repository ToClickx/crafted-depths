"""
ui/upgrades_panel.py - Upgrades panel.

Shows all upgrades grouped by tier.
  - Purchased: grayed out with a checkmark
  - Unlocked (prereqs met, can afford): highlighted with tier color
  - Unlocked but can't afford: dimmed
  - Locked (prereqs not met): hidden until prereqs purchased
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame
)
from PyQt6.QtCore import Qt

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from game.upgrades import ALL_UPGRADES, UpgradeDef, UPGRADE_BY_ID
from game.resources import RESOURCE_BY_ID, TIER_NAMES
from ui.widgets import SectionHeader, SubHeader, HLine, FlashLabel, CostRow
from logger import get_logger

log = get_logger(__name__)


def _fmt(v: float) -> str:
    if v >= 1_000: return f"{v/1_000:.1f}k"
    return f"{v:.0f}"


class UpgradeCard(QFrame):
    def __init__(self, upg: UpgradeDef, gs: GameState, parent=None):
        super().__init__(parent)
        self._upg = upg
        self._gs = gs
        self._purchased = False

        tier = upg.tier
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        self.setObjectName("card")
        self.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Title row
        hdr = QHBoxLayout()
        self._name_lbl = QLabel(upg.name)
        self._name_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {color}; background: transparent;"
        )
        self._status_lbl = QLabel()
        self._status_lbl.setStyleSheet(f"font-size: 11px; background: transparent;")
        hdr.addWidget(self._name_lbl)
        hdr.addStretch()
        hdr.addWidget(self._status_lbl)
        layout.addLayout(hdr)

        # Description
        desc = QLabel(upg.description)
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")
        layout.addWidget(desc)

        # Cost row
        self._cost_container = QWidget()
        self._cost_layout = QVBoxLayout(self._cost_container)
        self._cost_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._cost_container)

        # Buy button
        bot = QHBoxLayout()
        self._buy_btn = QPushButton("Purchase")
        self._buy_btn.setObjectName(f"t{tier}btn")
        self._buy_btn.setFixedHeight(28)
        self._buy_btn.clicked.connect(self._on_buy)
        bot.addStretch()
        bot.addWidget(self._buy_btn)
        layout.addLayout(bot)

        self._flash = FlashLabel("")
        self._flash.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._flash)

    def refresh(self) -> None:
        upg = self._upg
        gs = self._gs

        purchased = gs.upgrade_state.is_purchased(upg.id)
        unlocked = gs.upgrade_state.is_unlocked(upg)

        if purchased != self._purchased:
            self._purchased = purchased

        # Hide card if locked
        self.setVisible(unlocked or purchased)

        if purchased:
            self._buy_btn.hide()
            self._status_lbl.setText("✓ Owned")
            self._status_lbl.setStyleSheet(f"color: {COLORS['t2']}; font-size: 11px; background: transparent;")
            self.setObjectName("card")
        else:
            can_afford = gs.inventory.can_afford({rid: float(amt) for rid, amt in upg.cost.items()})
            self._buy_btn.show()
            self._buy_btn.setEnabled(can_afford)
            if can_afford:
                self._status_lbl.setText("Available")
                self._status_lbl.setStyleSheet(f"color: {COLORS['t2']}; font-size: 11px; background: transparent;")
            else:
                self._status_lbl.setText("Insufficient resources")
                self._status_lbl.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 11px; background: transparent;")

        # Rebuild cost row
        while self._cost_layout.count():
            item = self._cost_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not purchased:
            cost_w = CostRow({rid: amt for rid, amt in upg.cost.items()}, gs.inventory)
            self._cost_layout.addWidget(cost_w)

    def _on_buy(self) -> None:
        success, msg = self._gs.purchase_upgrade(self._upg.id)
        if success:
            self._flash.flash_success(msg)
        else:
            self._flash.flash_error(msg)
        log.debug("Upgrade UI: %s → success=%s msg=%r", self._upg.id, success, msg)


class UpgradesPanel(QWidget):
    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._cards: list[UpgradeCard] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        root.addWidget(SectionHeader("Upgrades"))
        sub = SubHeader("Permanent improvements to harvesting, automation, and crafting speed.")
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addWidget(HLine())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(0, 0, 0, 0)
        c_layout.setSpacing(10)

        for tier in range(4):
            color = TIER_COLORS[tier]
            tier_lbl = QLabel(f"  {TIER_NAMES[tier].upper()} UPGRADES")
            tier_lbl.setStyleSheet(
                f"color: {color}; font-size: 11px; font-weight: 700; letter-spacing: 2px;"
                f" background: {color}18; border-radius: 4px; padding: 3px 0;"
            )
            c_layout.addWidget(tier_lbl)

            for upg in [u for u in ALL_UPGRADES if u.tier == tier]:
                card = UpgradeCard(upg, gs)
                self._cards.append(card)
                c_layout.addWidget(card)

            c_layout.addWidget(QLabel())  # spacer

        c_layout.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)

        gs.register_change_callback(self.refresh)

    def refresh(self) -> None:
        for card in self._cards:
            card.refresh()
