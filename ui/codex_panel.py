"""
ui/codex_panel.py - Crafting Codex (Recipe Book).

Shows ALL recipes with full detail — inputs, outputs, unlock chain.
Locked recipes are shown as "???" with the unlock hint.
Discovered recipes are shown in full.
Split into tier tabs. Not interactive — reference only.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QTabWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from game.recipes import ALL_RECIPES, Recipe, RECIPE_BY_ID, recipes_by_tier
from game.resources import RESOURCE_BY_ID, TIER_NAMES
from ui.widgets import SectionHeader, SubHeader, HLine
from logger import get_logger

log = get_logger(__name__)


def _fmt(v) -> str:
    return str(int(v))


def _clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().deleteLater()
        elif item.layout():
            _clear_layout(item.layout())


class CodexEntry(QFrame):
    """One recipe entry in the codex."""

    def __init__(self, recipe: Recipe, gs: GameState, parent=None):
        super().__init__(parent)
        self._recipe = recipe
        self._gs = gs

        tier = recipe.tier
        self._color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        self.setObjectName("card")
        self.setFrameShape(QFrame.Shape.StyledPanel)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(12, 10, 12, 10)
        self._layout.setSpacing(4)

        self._build()

    def _build(self) -> None:
        recipe = self._recipe
        visible = self._gs.crafting.is_visible(recipe)
        res = RESOURCE_BY_ID.get(recipe.output_id)

        # Title
        hdr = QHBoxLayout()
        if visible:
            icon_t = res.icon if res else "?"
            name_lbl = QLabel(f"{icon_t}  {recipe.name}")
            name_lbl.setStyleSheet(
                f"font-size: 13px; font-weight: 700; color: {self._color}; background: transparent;"
            )
        else:
            name_lbl = QLabel("🔒  ???")
            name_lbl.setStyleSheet(
                f"font-size: 13px; font-weight: 700; color: {COLORS['text_dim']}; background: transparent;"
            )
        discovered_lbl = QLabel("✦ Discovered" if recipe.id in self._gs.crafting.crafted_once else "")
        discovered_lbl.setStyleSheet(f"color: {COLORS['t2']}; font-size: 10px; background: transparent;")
        hdr.addWidget(name_lbl)
        hdr.addStretch()
        hdr.addWidget(discovered_lbl)
        self._layout.addLayout(hdr)

        if not visible:
            reqs = []
            for uid in self._recipe.unlock_requires:
                r = RECIPE_BY_ID.get(uid)
                reqs.append(r.name if r else uid)
            hint = QLabel("Unlock by crafting: " + ", ".join(reqs)
                          if reqs else "Available from start")
            hint.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 11px; background: transparent;")
            self._layout.addWidget(hint)
            return

        # Description
        desc = QLabel(recipe.description)
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        self._layout.addWidget(desc)

        # Inputs → outputs
        io = QHBoxLayout()
        io.setSpacing(8)

        # Inputs
        in_parts = []
        for rid, amt in recipe.inputs.items():
            r = RESOURCE_BY_ID.get(rid)
            icon = r.icon if r else "?"
            in_parts.append(f"{icon} {r.name if r else rid} ×{amt}")
        in_lbl = QLabel("  +  ".join(in_parts))
        in_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        in_lbl.setWordWrap(True)
        io.addWidget(in_lbl)

        arrow = QLabel("→")
        arrow.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 13px; background: transparent;")
        io.addWidget(arrow)

        # Output
        out_r = RESOURCE_BY_ID.get(recipe.output_id)
        out_text = f"{out_r.icon if out_r else '?'} {out_r.name if out_r else recipe.output_id} ×{recipe.output_qty}"
        out_lbl = QLabel(out_text)
        out_lbl.setStyleSheet(f"color: {self._color}; font-size: 11px; font-weight: 600; background: transparent;")
        io.addWidget(out_lbl)
        io.addStretch()

        self._layout.addLayout(io)

        # Time
        t_lbl = QLabel(f"⏱ {recipe.crafting_time:.0f}s base")
        t_lbl.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 10px; background: transparent;")
        self._layout.addWidget(t_lbl)

    def refresh(self) -> None:
        _clear_layout(self._layout)
        self._build()


class CodexPanel(QWidget):
    """Tab: Codex — the player's recipe reference book."""

    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._entries: list[CodexEntry] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        root.addWidget(SectionHeader("Codex"))
        sub = SubHeader("All known and unknown recipes. Craft new items to reveal deeper entries.")
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addWidget(HLine())

        tabs = QTabWidget()
        for tier in range(4):
            color = TIER_COLORS[tier]
            tier_recipes = recipes_by_tier(tier)

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)

            container = QWidget()
            c_layout = QVBoxLayout(container)
            c_layout.setContentsMargins(4, 4, 4, 4)
            c_layout.setSpacing(8)

            for recipe in tier_recipes:
                entry = CodexEntry(recipe, gs)
                self._entries.append(entry)
                c_layout.addWidget(entry)

            c_layout.addStretch()
            scroll.setWidget(container)

            tier_name = TIER_NAMES[tier]
            tabs.addTab(scroll, tier_name)
            tabs.tabBar().setTabTextColor(tier, QColor(color))

        root.addWidget(tabs)
        gs.register_change_callback(self.refresh)

    def refresh(self) -> None:
        for entry in self._entries:
            entry.refresh()
