"""
ui/harvest_panel.py - Manual harvesting panel.

Shows clickable resource cards for all harvestable resources.
Automated resources show their auto status instead of a click button.
Probabilistic resources show their effective harvest chance.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QPushButton, QLabel, QFrame, QGridLayout, QSizePolicy
)

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from game.resources import ALL_RESOURCES, ResourceDef
from ui.widgets import SectionHeader, SubHeader, FlashLabel, HLine, card_frame
from logger import get_logger

log = get_logger(__name__)

AUTO_ANIM_INTERVAL = 400  # ms between auto-progress bar pulses


class HarvestCard(QFrame):
    """Card for one harvestable resource."""

    def __init__(self, resource: ResourceDef, gs: GameState, parent=None):
        super().__init__(parent)
        self._res = resource
        self._gs = gs
        self._is_automated = False
        self._anim_step = 0

        tier = resource.tier
        self.setObjectName(f"card_t{tier}")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFixedHeight(110)

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(4)

        # Row 1: icon + name + tier badge
        top = QHBoxLayout()
        top.setSpacing(8)
        icon_lbl = QLabel(resource.icon)
        icon_lbl.setStyleSheet("font-size: 22px; background: transparent;")
        name_lbl = QLabel(resource.name)
        tier_color = TIER_COLORS[tier]
        name_lbl.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {COLORS['text']}; background: transparent;")
        top.addWidget(icon_lbl)
        top.addWidget(name_lbl)
        top.addStretch()

        # Amount label
        self._amt_lbl = QLabel("0")
        self._amt_lbl.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {tier_color}; background: transparent;")
        top.addWidget(self._amt_lbl)
        root.addLayout(top)

        # Row 2: description / chance info
        self._info_lbl = QLabel()
        self._info_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        self._update_info_lbl()
        root.addWidget(self._info_lbl)

        root.addStretch()

        # Row 3: harvest button or auto badge
        bot = QHBoxLayout()
        bot.setSpacing(8)

        self._harvest_btn = QPushButton(f"Harvest")
        self._harvest_btn.setObjectName(f"t{tier}btn")
        self._harvest_btn.setFixedHeight(28)
        self._harvest_btn.clicked.connect(self._on_harvest)
        bot.addWidget(self._harvest_btn)

        self._flash = FlashLabel("")
        self._flash.setStyleSheet(f"font-size: 11px; background: transparent; color: {COLORS['t2']};")
        bot.addWidget(self._flash)
        bot.addStretch()

        self._auto_badge = QLabel("⚙ AUTO")
        self._auto_badge.setStyleSheet(
            f"color: {COLORS['t2']}; background: {COLORS['surface2']};"
            f" border: 1px solid {COLORS['t2']}44; border-radius: 5px;"
            f" padding: 2px 8px; font-size: 11px; font-weight: 700; letter-spacing: 1px;"
        )
        self._auto_badge.hide()
        bot.addWidget(self._auto_badge)

        root.addLayout(bot)

    def _update_info_lbl(self) -> None:
        res = self._res
        chance = min(1.0, res.harvest_chance + self._gs.upgrade_state.harvest_chance_bonus_for(res.id))
        if res.harvest_chance < 1.0:
            pct = int(chance * 100)
            self._info_lbl.setText(f"Chance: {pct}%  ·  Yield: ×{self._gs.upgrade_state.harvest_mult():.1f}")
        else:
            self._info_lbl.setText(f"Yield: ×{self._gs.upgrade_state.harvest_mult():.1f}  ·  {res.description[:42]}")

    def refresh(self) -> None:
        amt = self._gs.inventory.get(self._res.id)
        self._amt_lbl.setText(_fmt_num(amt))
        automated = self._res.id in self._gs.upgrade_state.automated_resources()
        if automated != self._is_automated:
            self._is_automated = automated
            self._harvest_btn.setVisible(not automated)
            self._auto_badge.setVisible(automated)
        self._update_info_lbl()

    def _on_harvest(self) -> None:
        amount = self._gs.manual_harvest(self._res)
        if amount > 0:
            self._flash.flash_success(f"+{_fmt_num(amount)}")
            log.debug("UI harvest %s +%.1f", self._res.id, amount)
        else:
            self._flash.flash_error("miss")


class HarvestPanel(QWidget):
    """Tab: Harvest — shows all harvestable resources in a scrollable grid."""

    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._cards: dict[str, HarvestCard] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        root.addWidget(SectionHeader("Harvest"))
        sub = SubHeader("Click resources to gather them. Upgrades improve yield and unlock automation.")
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addWidget(HLine())

        # Scroll area for cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        self._grid = QGridLayout(container)
        self._grid.setSpacing(10)
        self._grid.setContentsMargins(0, 0, 0, 0)

        harvestable = [r for r in ALL_RESOURCES if r.harvestable]
        cols = 2
        for i, res in enumerate(harvestable):
            card = HarvestCard(res, gs)
            self._cards[res.id] = card
            self._grid.addWidget(card, i // cols, i % cols)

        # Fill empty column if odd count
        if len(harvestable) % cols:
            spacer = QWidget()
            spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            self._grid.addWidget(spacer, len(harvestable) // cols, 1)

        scroll.setWidget(container)
        root.addWidget(scroll)

        gs.register_change_callback(self.refresh)

    def refresh(self) -> None:
        for card in self._cards.values():
            card.refresh()


def _fmt_num(v: float) -> str:
    if v >= 1_000_000:
        return f"{v/1_000_000:.2f}M"
    if v >= 1_000:
        return f"{v/1_000:.1f}k"
    return f"{v:.0f}"
