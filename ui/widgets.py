"""
ui/widgets.py - Shared reusable widgets for Crafted Depths UI.

Contains:
  - ResourceBadge: small pill showing icon + amount
  - TierLabel: colored label for tier names
  - SectionHeader: styled heading row
  - HLine: horizontal divider
  - CostRow: displays a list of resource costs
  - FlashLabel: label that briefly flashes a color on update
  - card_frame(): helper that returns a QFrame with the 'card' object name
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QLabel, QFrame, QHBoxLayout, QVBoxLayout, QWidget, QPushButton, QSpinBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from theme import COLORS, TIER_COLORS
from game.resources import ResourceDef, RESOURCE_BY_ID, TIER_NAMES
from logger import get_logger

log = get_logger(__name__)


# ---------------------------------------------------------------------------
# card_frame — returns a styled QFrame card
# ---------------------------------------------------------------------------

def card_frame(tier: int | None = None, parent=None) -> QFrame:
    """Return a QFrame with the appropriate card object name for styling."""
    frame = QFrame(parent)
    if tier is not None and 0 <= tier <= 3:
        frame.setObjectName(f"card_t{tier}")
    else:
        frame.setObjectName("card")
    frame.setFrameShape(QFrame.Shape.StyledPanel)
    return frame


# ---------------------------------------------------------------------------
# HLine — horizontal rule
# ---------------------------------------------------------------------------

class HLine(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setFrameShadow(QFrame.Shadow.Sunken)
        self.setStyleSheet(f"color: {COLORS['border']}; background: {COLORS['border']}; max-height: 1px;")


# ---------------------------------------------------------------------------
# SectionHeader
# ---------------------------------------------------------------------------

class SectionHeader(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("heading")


class SubHeader(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("subheading")


# ---------------------------------------------------------------------------
# TierBadge — small colored pill for tier name
# ---------------------------------------------------------------------------

class TierBadge(QLabel):
    def __init__(self, tier: int, parent=None):
        super().__init__(TIER_NAMES.get(tier, "?"), parent)
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text_muted"]
        self.setStyleSheet(
            f"color: {color}; background: transparent; font-size: 11px; font-weight: 700;"
            f" letter-spacing: 1px; text-transform: uppercase;"
        )
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)


# ---------------------------------------------------------------------------
# ResourceBadge — icon + name + amount in a compact row
# ---------------------------------------------------------------------------

class ResourceBadge(QWidget):
    """Shows:  🪨 Stone  ×  42"""

    def __init__(self, resource_id: str, amount: float = 0, parent=None):
        super().__init__(parent)
        self._res = RESOURCE_BY_ID.get(resource_id)
        if self._res is None:
            log.warning("ResourceBadge: unknown resource_id=%r", resource_id)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(4)

        icon_text = self._res.icon if self._res else "?"
        self._icon_lbl = QLabel(icon_text)
        self._icon_lbl.setStyleSheet("font-size: 14px; background: transparent;")

        self._name_lbl = QLabel(self._res.name if self._res else resource_id)
        self._name_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")

        self._amt_lbl = QLabel(self._fmt(amount))
        tier = self._res.tier if self._res else 0
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        self._amt_lbl.setStyleSheet(f"color: {color}; font-weight: 600; font-size: 12px; background: transparent;")

        layout.addWidget(self._icon_lbl)
        layout.addWidget(self._name_lbl)
        layout.addStretch()
        layout.addWidget(self._amt_lbl)

    def update_amount(self, amount: float) -> None:
        self._amt_lbl.setText(self._fmt(amount))

    @staticmethod
    def _fmt(v: float) -> str:
        if v >= 1_000_000:
            return f"{v/1_000_000:.2f}M"
        if v >= 1_000:
            return f"{v/1_000:.1f}k"
        return f"{v:.0f}"


# ---------------------------------------------------------------------------
# CostRow — displays a recipe/upgrade cost inline
# ---------------------------------------------------------------------------

class CostRow(QWidget):
    """Horizontal row: cost chips like  🪨×3  🪵×2"""

    def __init__(self, costs: dict[str, int | float], inventory=None, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        for rid, amt in costs.items():
            res = RESOURCE_BY_ID.get(rid)
            icon = res.icon if res else "?"
            name = res.name if res else rid
            tier = res.tier if res else 0
            color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]

            # check affordability
            affordable = True
            if inventory is not None:
                affordable = inventory.get(rid) >= amt

            chip_color = color if affordable else COLORS["danger"]
            chip = QLabel(f"{icon} {name} ×{int(amt)}")
            chip.setStyleSheet(
                f"color: {chip_color}; background: {COLORS['surface2']};"
                f" border: 1px solid {chip_color}33; border-radius: 5px;"
                f" padding: 2px 7px; font-size: 11px; font-weight: 500;"
            )
            layout.addWidget(chip)

        layout.addStretch()


# ---------------------------------------------------------------------------
# FlashLabel — text label that flashes green on positive / red on negative
# ---------------------------------------------------------------------------

class FlashLabel(QLabel):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self._base_style = f"color: {COLORS['text']}; background: transparent;"
        self.setStyleSheet(self._base_style)

    def flash_success(self, text: str = "") -> None:
        if text:
            self.setText(text)
        self.setStyleSheet(f"color: {COLORS['t2']}; background: transparent; font-weight: 600;")
        QTimer.singleShot(1200, self._reset)

    def flash_error(self, text: str = "") -> None:
        if text:
            self.setText(text)
        self.setStyleSheet(f"color: {COLORS['danger']}; background: transparent; font-weight: 600;")
        QTimer.singleShot(1200, self._reset)

    def _reset(self) -> None:
        self.setStyleSheet(self._base_style)


# ---------------------------------------------------------------------------
# AmountSelector — SpinBox-style widget with - / + buttons and a text field
# ---------------------------------------------------------------------------

class AmountSelector(QWidget):
    """A compact   [−]  [1]  [+]  selector. valueChanged(int) emitted."""

    valueChanged = pyqtSignal(int)

    def __init__(self, min_val: int = 1, max_val: int = 9999, default: int = 1, parent=None):
        super().__init__(parent)
        self._min = min_val
        self._max = max_val

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self._spin = QSpinBox()
        self._spin.setRange(min_val, max_val)
        self._spin.setValue(default)
        self._spin.setFixedWidth(60)
        self._spin.valueChanged.connect(self.valueChanged.emit)

        btn_minus = QPushButton("−")
        btn_minus.setFixedSize(26, 26)
        btn_minus.clicked.connect(lambda: self._step(-1))

        btn_plus = QPushButton("+")
        btn_plus.setFixedSize(26, 26)
        btn_plus.clicked.connect(lambda: self._step(1))

        btn_x10 = QPushButton("×10")
        btn_x10.setFixedHeight(26)
        btn_x10.clicked.connect(lambda: self._multiply(10))

        layout.addWidget(btn_minus)
        layout.addWidget(self._spin)
        layout.addWidget(btn_plus)
        layout.addWidget(btn_x10)

    def _step(self, delta: int) -> None:
        self._spin.setValue(max(self._min, min(self._max, self._spin.value() + delta)))

    def _multiply(self, factor: int) -> None:
        self._spin.setValue(max(self._min, min(self._max, self._spin.value() * factor)))

    def value(self) -> int:
        return self._spin.value()

    def set_value(self, v: int) -> None:
        self._spin.setValue(max(self._min, min(self._max, v)))
