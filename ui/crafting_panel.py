"""
ui/crafting_panel.py - Crafting panel.

Layout:
  Left pane:  Recipe list (filtered by tier tab + search)
  Right pane: Selected recipe detail — inputs, outputs, qty selector, craft button

Recipes are grouped into tier sub-tabs.
Locked recipes show as dimmed with a lock icon and hint about what to craft first.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QLabel, QFrame, QPushButton, QScrollArea,
    QListWidget, QListWidgetItem, QTabWidget
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QColor

from theme import COLORS, TIER_COLORS
from game.game_state import GameState
from game.recipes import ALL_RECIPES, RECIPE_BY_ID, Recipe, recipes_by_tier
from game.resources import RESOURCE_BY_ID, TIER_NAMES
from ui.widgets import (
    SectionHeader, SubHeader, FlashLabel, HLine,
    CostRow, AmountSelector, card_frame, TierBadge
)
from logger import get_logger

log = get_logger(__name__)


def _fmt(v: float) -> str:
    if v >= 1_000_000: return f"{v/1_000_000:.2f}M"
    if v >= 1_000: return f"{v/1_000:.1f}k"
    return f"{v:.0f}"


# ---------------------------------------------------------------------------
# RecipeDetailPane — right panel showing selected recipe
# ---------------------------------------------------------------------------

class RecipeDetailPane(QWidget):
    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs
        self._recipe: Recipe | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Placeholder when nothing selected
        self._placeholder = QLabel("← Select a recipe")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 14px;")
        layout.addWidget(self._placeholder)

        # Detail card (hidden until recipe selected)
        self._detail_frame = QFrame()
        self._detail_frame.setObjectName("card")
        self._detail_frame.hide()
        detail_layout = QVBoxLayout(self._detail_frame)
        detail_layout.setContentsMargins(14, 14, 14, 14)
        detail_layout.setSpacing(8)

        # Header row: icon + name + tier
        hdr = QHBoxLayout()
        self._icon_lbl = QLabel()
        self._icon_lbl.setStyleSheet("font-size: 28px; background: transparent;")
        self._name_lbl = QLabel()
        self._name_lbl.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {COLORS['text']}; background: transparent;")
        self._tier_badge = TierBadge(0)
        hdr.addWidget(self._icon_lbl)
        hdr.addWidget(self._name_lbl)
        hdr.addStretch()
        hdr.addWidget(self._tier_badge)
        detail_layout.addLayout(hdr)

        self._desc_lbl = QLabel()
        self._desc_lbl.setWordWrap(True)
        self._desc_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")
        detail_layout.addWidget(self._desc_lbl)

        detail_layout.addWidget(HLine())

        # Inputs
        inp_hdr = QLabel("Requires")
        inp_hdr.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; font-weight: 600; letter-spacing: 1px; background: transparent;")
        detail_layout.addWidget(inp_hdr)

        self._inputs_container = QWidget()
        self._inputs_layout = QVBoxLayout(self._inputs_container)
        self._inputs_layout.setContentsMargins(0, 0, 0, 0)
        self._inputs_layout.setSpacing(3)
        detail_layout.addWidget(self._inputs_container)

        detail_layout.addWidget(HLine())

        # Output
        out_hdr = QLabel("Produces")
        out_hdr.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; font-weight: 600; letter-spacing: 1px; background: transparent;")
        detail_layout.addWidget(out_hdr)

        self._output_row = QHBoxLayout()
        self._out_icon = QLabel()
        self._out_icon.setStyleSheet("font-size: 18px; background: transparent;")
        self._out_name = QLabel()
        self._out_name.setStyleSheet(f"font-size: 13px; font-weight: 600; color: {COLORS['text']}; background: transparent;")
        self._out_qty = QLabel()
        self._out_qty.setStyleSheet(f"font-size: 13px; color: {COLORS['t2']}; font-weight: 700; background: transparent;")
        self._output_row.addWidget(self._out_icon)
        self._output_row.addWidget(self._out_name)
        self._output_row.addStretch()
        self._output_row.addWidget(self._out_qty)
        detail_layout.addLayout(self._output_row)

        detail_layout.addWidget(HLine())

        # Craft time
        self._time_lbl = QLabel()
        self._time_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
        detail_layout.addWidget(self._time_lbl)

        # Amount selector
        qty_row = QHBoxLayout()
        qty_lbl = QLabel("Quantity:")
        qty_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; background: transparent;")
        self._qty_sel = AmountSelector()
        qty_row.addWidget(qty_lbl)
        qty_row.addWidget(self._qty_sel)
        qty_row.addStretch()
        detail_layout.addLayout(qty_row)

        # Craft button
        self._craft_btn = QPushButton("Craft")
        self._craft_btn.setObjectName("t1btn")
        self._craft_btn.setFixedHeight(36)
        self._craft_btn.clicked.connect(self._on_craft)
        detail_layout.addWidget(self._craft_btn)

        # Flash message — larger and longer-lived than default
        self._flash = QLabel("")
        self._flash.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._flash.setStyleSheet(f"color: transparent; background: transparent;")
        self._flash.setWordWrap(True)
        detail_layout.addWidget(self._flash)

        detail_layout.addStretch()
        layout.addWidget(self._detail_frame)
        layout.addStretch()

        gs.register_change_callback(self._refresh_costs)

    # ------------------------------------------------------------------

    def set_recipe(self, recipe: Recipe | None) -> None:
        self._recipe = recipe
        if recipe is None:
            self._placeholder.show()
            self._detail_frame.hide()
            return

        self._placeholder.hide()
        self._detail_frame.show()

        res = RESOURCE_BY_ID.get(recipe.output_id)
        tier = recipe.tier
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]

        self._icon_lbl.setText(res.icon if res else "?")
        self._name_lbl.setText(recipe.name)
        self._tier_badge.setText(TIER_NAMES.get(tier, "?"))
        self._tier_badge.setStyleSheet(
            f"color: {color}; background: transparent; font-size: 11px;"
            f" font-weight: 700; letter-spacing: 1px;"
        )

        self._desc_lbl.setText(recipe.description)
        self._out_icon.setText(res.icon if res else "?")
        self._out_name.setText(res.name if res else recipe.output_id)
        self._craft_btn.setObjectName(f"t{tier}btn")
        self._craft_btn.style().unpolish(self._craft_btn)
        self._craft_btn.style().polish(self._craft_btn)

        # Inputs
        self._rebuild_inputs()
        self._refresh_costs()

    def _rebuild_inputs(self) -> None:
        """Clear and rebuild the inputs widget list."""
        while self._inputs_layout.count():
            item = self._inputs_layout.takeAt(0)
            if item.widget():
                item.widget().setParent(None)  # immediate removal; avoids layout squish from deleteLater delay

        if self._recipe is None:
            return

        for rid, base_amt in self._recipe.inputs.items():
            res = RESOURCE_BY_ID.get(rid)
            if res is None:
                continue
            tier = res.tier
            color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
            row = QHBoxLayout()
            row.setSpacing(6)
            row.setContentsMargins(0, 0, 0, 0)
            icon = QLabel(res.icon)
            icon.setStyleSheet("font-size: 14px; background: transparent;")
            name = QLabel(res.name)
            name.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")
            need_lbl = QLabel(f"×{base_amt}")
            need_lbl.setStyleSheet(f"color: {color}; font-weight: 700; font-size: 12px; background: transparent;")
            have_lbl = QLabel()
            have_lbl.setObjectName(f"have_{rid}")
            have_lbl.setStyleSheet(f"color: {COLORS['text_dim']}; font-size: 11px; background: transparent;")
            row.addWidget(icon)
            row.addWidget(name)
            row.addStretch()
            row.addWidget(need_lbl)
            row.addWidget(have_lbl)
            w = QWidget()
            w.setLayout(row)
            w.setFixedHeight(24)  # prevents the layout from squishing rows to zero
            self._inputs_layout.addWidget(w)

    def _refresh_costs(self) -> None:
        if self._recipe is None:
            return
        qty = self._qty_sel.value()

        # Update have labels and color them red/green
        for rid, base_amt in self._recipe.inputs.items():
            need = base_amt * qty
            have = self._gs.inventory.get(rid)
            # Find have_lbl by searching child widgets
            for w in self._inputs_container.findChildren(QLabel):
                if w.objectName() == f"have_{rid}":
                    w.setText(f"have {_fmt(have)}")
                    color = COLORS["t2"] if have >= need else COLORS["danger"]
                    w.setStyleSheet(f"color: {color}; font-size: 11px; background: transparent;")

        # Output qty
        out_qty = self._recipe.output_qty * qty
        res = RESOURCE_BY_ID.get(self._recipe.output_id)
        tier = self._recipe.tier
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        self._out_qty.setText(f"× {out_qty}")
        self._out_qty.setStyleSheet(f"font-size: 13px; color: {color}; font-weight: 700; background: transparent;")

        # Craft time
        t = self._gs.crafting.effective_time(self._recipe) * qty
        self._time_lbl.setText(f"⏱ ~{t:.1f}s base craft time")

        # Enable/disable craft button
        can = self._gs.crafting.can_craft(self._recipe, qty)
        self._craft_btn.setEnabled(can)

    def _on_craft(self) -> None:
        if self._recipe is None:
            return
        qty = self._qty_sel.value()
        success, msg = self._gs.craft(self._recipe.id, qty)
        if success:
            self._show_flash(msg, success=True)
        else:
            self._show_flash(msg, success=False)
        log.debug("Craft UI result: success=%s msg=%r", success, msg)

    def _show_flash(self, text: str, success: bool) -> None:
        color = COLORS["t2"] if success else COLORS["danger"]
        self._flash.setText(text)
        self._flash.setStyleSheet(
            f"color: {color}; background: transparent;"
            f" font-size: 13px; font-weight: 700;"
        )
        QTimer.singleShot(2500, self._clear_flash)

    def _clear_flash(self) -> None:
        self._flash.setText("")
        self._flash.setStyleSheet("color: transparent; background: transparent;")


# ---------------------------------------------------------------------------
# CraftingPanel — left recipe list + right detail pane
# ---------------------------------------------------------------------------

class CraftingPanel(QWidget):
    def __init__(self, gs: GameState, parent=None):
        super().__init__(parent)
        self._gs = gs

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        root.addWidget(SectionHeader("Crafting"))
        sub = SubHeader("Combine resources into refined materials. Higher-tier crafts unlock new possibilities.")
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addWidget(HLine())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)

        # ---- Left: tier tabs + recipe list ----
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(6)

        self._tier_tabs = QTabWidget()
        self._recipe_lists: dict[int, QListWidget] = {}

        for tier in range(4):
            tier_name = TIER_NAMES[tier]
            lw = QListWidget()
            lw.setAlternatingRowColors(True)
            lw.currentItemChanged.connect(self._on_recipe_selected)
            self._recipe_lists[tier] = lw
            self._tier_tabs.addTab(lw, tier_name)

        # Tier tab colors
        for i, color in enumerate(TIER_COLORS):
            self._tier_tabs.tabBar().setTabTextColor(i, QColor(color))

        left_layout.addWidget(self._tier_tabs)
        left.setMinimumWidth(200)
        left.setMaximumWidth(300)

        # ---- Right: detail pane ----
        self._detail = RecipeDetailPane(gs)

        splitter.addWidget(left)
        splitter.addWidget(self._detail)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)

        root.addWidget(splitter)

        self._populate_lists()
        gs.register_change_callback(self.refresh)

    def _populate_lists(self) -> None:
        for tier, lw in self._recipe_lists.items():
            lw.clear()
            for recipe in [r for r in ALL_RECIPES if r.tier == tier]:
                item = QListWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, recipe.id)
                self._update_item(item, recipe)
                lw.addItem(item)

    def _update_item(self, item: QListWidgetItem, recipe: Recipe) -> None:
        visible = self._gs.crafting.is_visible(recipe)
        can = self._gs.crafting.can_craft(recipe, 1)
        tier = recipe.tier
        color = TIER_COLORS[tier] if tier < len(TIER_COLORS) else COLORS["text"]
        res = RESOURCE_BY_ID.get(recipe.output_id)
        icon = res.icon if res else "?"

        if not visible:
            reqs = [RECIPE_BY_ID.get(r).name if r in RECIPE_BY_ID else r
                    for r in recipe.unlock_requires]
            item.setText(f"  🔒 ???")
            item.setForeground(QColor(COLORS["text_dim"]))
            item.setToolTip("Craft first to unlock: " + ", ".join(reqs) if reqs
                            else "Craft the prerequisites to unlock this recipe.")
        else:
            prefix = "✦" if can else "·"
            item.setText(f"  {prefix} {icon} {recipe.name}")
            if can:
                item.setForeground(QColor(color))
            else:
                item.setForeground(QColor(COLORS["text_muted"]))
            item.setToolTip(recipe.description)

        item.setSizeHint(QSize(180, 30))

    def refresh(self) -> None:
        for tier, lw in self._recipe_lists.items():
            for i in range(lw.count()):
                item = lw.item(i)
                if item is None:
                    continue
                rid = item.data(Qt.ItemDataRole.UserRole)
                recipe = RECIPE_BY_ID.get(rid)
                if recipe:
                    self._update_item(item, recipe)

    def _on_recipe_selected(self, current: QListWidgetItem, previous) -> None:
        if current is None:
            self._detail.set_recipe(None)
            return
        rid = current.data(Qt.ItemDataRole.UserRole)
        recipe = RECIPE_BY_ID.get(rid)
        if recipe and self._gs.crafting.is_visible(recipe):
            self._detail.set_recipe(recipe)
        else:
            self._detail.set_recipe(None)
