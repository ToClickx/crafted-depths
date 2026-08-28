"""
theme.py - Global PyQt6 stylesheet and palette for Crafted Depths.

Background: #1e1e1e
Surface:    #252525 / #2a2a2a
Accent tiers (used semantically by game tier):
  Tier 1 (Raw):      #5b8dd9  (steel blue)
  Tier 2 (Refined):  #59c985  (forge green)
  Tier 3 (Arcane):   #c97f3a  (amber forge)
  Tier 4 (Void):     #9b59d9  (deep violet)
  Danger/Warn:       #d95b5b  (ember red)
  Muted text:        #888888
Font: 'Outfit' preferred, falls back to Segoe UI / Ubuntu / sans-serif if not installed
"""
from __future__ import annotations

COLORS = {
    "bg":           "#1e1e1e",
    "surface":      "#252525",
    "surface2":     "#2d2d2d",
    "border":       "#333333",
    "text":         "#e8e8e8",
    "text_muted":   "#888888",
    "text_dim":     "#555555",
    # Tier accents
    "t1":           "#5b8dd9",
    "t2":           "#59c985",
    "t3":           "#c97f3a",
    "t4":           "#9b59d9",
    "danger":       "#d95b5b",
    "warn":         "#d9b85b",
}

TIER_COLORS = ["#5b8dd9", "#59c985", "#c97f3a", "#9b59d9"]  # index = tier 0-3


def get_stylesheet() -> str:
    c = COLORS
    return f"""
/* === Global === */
* {{
    font-family: 'Outfit', 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 13px;
    color: {c['text']};
    outline: none;
}}

QMainWindow, QWidget {{
    background-color: {c['bg']};
}}

/* === Scroll Areas === */
QScrollArea {{
    border: none;
    background-color: transparent;
}}
QScrollBar:vertical {{
    background: {c['surface']};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {c['border']};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar:horizontal {{
    background: {c['surface']};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {c['border']};
    border-radius: 4px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* === Tabs === */
QTabWidget::pane {{
    border: 1px solid {c['border']};
    border-radius: 8px;
    background-color: {c['surface']};
    top: -1px;
}}
QTabBar::tab {{
    background: {c['surface2']};
    color: {c['text_muted']};
    border: 1px solid {c['border']};
    border-bottom: none;
    border-top-left-radius: 7px;
    border-top-right-radius: 7px;
    padding: 7px 18px;
    margin-right: 3px;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.5px;
}}
QTabBar::tab:selected {{
    background: {c['surface']};
    color: {c['text']};
    border-bottom: 2px solid {c['t1']};
}}
QTabBar::tab:hover:!selected {{
    background: {c['border']};
    color: {c['text']};
}}

/* === Buttons === */
QPushButton {{
    background-color: {c['surface2']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 7px;
    padding: 6px 16px;
    font-weight: 500;
}}
QPushButton:hover {{
    background-color: {c['border']};
    border-color: {c['t1']};
}}
QPushButton:pressed {{
    background-color: {c['t1']};
    color: {c['bg']};
}}
QPushButton:disabled {{
    background-color: {c['surface']};
    color: {c['text_dim']};
    border-color: {c['surface2']};
}}

/* Tier-colored button variants via object names */
QPushButton#t1btn {{ border-color: {c['t1']}; color: {c['t1']}; }}
QPushButton#t1btn:hover {{ background-color: {c['t1']}; color: {c['bg']}; }}
QPushButton#t2btn {{ border-color: {c['t2']}; color: {c['t2']}; }}
QPushButton#t2btn:hover {{ background-color: {c['t2']}; color: {c['bg']}; }}
QPushButton#t3btn {{ border-color: {c['t3']}; color: {c['t3']}; }}
QPushButton#t3btn:hover {{ background-color: {c['t3']}; color: {c['bg']}; }}
QPushButton#t4btn {{ border-color: {c['t4']}; color: {c['t4']}; }}
QPushButton#t4btn:hover {{ background-color: {c['t4']}; color: {c['bg']}; }}

/* === Inputs === */
QLineEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {c['surface2']};
    border: 1px solid {c['border']};
    border-radius: 6px;
    padding: 5px 10px;
    color: {c['text']};
    selection-background-color: {c['t1']};
}}
QLineEdit:focus, QSpinBox:focus {{
    border-color: {c['t1']};
}}
QSpinBox::up-button, QSpinBox::down-button {{
    background: {c['border']};
    border-radius: 3px;
    width: 16px;
}}

/* === Labels === */
QLabel {{
    background: transparent;
}}
QLabel#heading {{
    font-size: 16px;
    font-weight: 700;
    color: {c['text']};
    letter-spacing: 0.5px;
}}
QLabel#subheading {{
    font-size: 13px;
    font-weight: 600;
    color: {c['text_muted']};
}}
QLabel#muted {{
    color: {c['text_muted']};
    font-size: 12px;
}}
QLabel#t1label {{ color: {c['t1']}; font-weight: 600; }}
QLabel#t2label {{ color: {c['t2']}; font-weight: 600; }}
QLabel#t3label {{ color: {c['t3']}; font-weight: 600; }}
QLabel#t4label {{ color: {c['t4']}; font-weight: 600; }}
QLabel#danger  {{ color: {c['danger']}; font-weight: 600; }}

/* === Frames / Cards === */
QFrame#card {{
    background-color: {c['surface']};
    border: 1px solid {c['border']};
    border-radius: 10px;
}}
QFrame#card_t0 {{
    background-color: {c['surface']};
    border: 1px solid {c['t1']};
    border-radius: 10px;
}}
QFrame#card_t1 {{
    background-color: {c['surface']};
    border: 1px solid {c['t1']};
    border-radius: 10px;
}}
QFrame#card_t2 {{
    background-color: {c['surface']};
    border: 1px solid {c['t2']};
    border-radius: 10px;
}}
QFrame#card_t3 {{
    background-color: {c['surface']};
    border: 1px solid {c['t3']};
    border-radius: 10px;
}}
QFrame#card_t4 {{
    background-color: {c['surface']};
    border: 1px solid {c['t4']};
    border-radius: 10px;
}}

/* === Progress Bars === */
QProgressBar {{
    background-color: {c['surface2']};
    border: 1px solid {c['border']};
    border-radius: 5px;
    text-align: center;
    font-size: 11px;
    color: {c['text_muted']};
    height: 12px;
}}
QProgressBar::chunk {{
    background-color: {c['t1']};
    border-radius: 5px;
}}
QProgressBar#t2bar::chunk {{ background-color: {c['t2']}; }}
QProgressBar#t3bar::chunk {{ background-color: {c['t3']}; }}
QProgressBar#t4bar::chunk {{ background-color: {c['t4']}; }}

/* === List / Table === */
QListWidget, QTableWidget {{
    background-color: {c['surface']};
    border: 1px solid {c['border']};
    border-radius: 8px;
    alternate-background-color: {c['surface2']};
    gridline-color: {c['border']};
}}
QListWidget::item:selected, QTableWidget::item:selected {{
    background-color: {c['t1']};
    color: {c['bg']};
    border-radius: 4px;
}}
QListWidget::item:hover, QTableWidget::item:hover {{
    background-color: {c['surface2']};
}}
QHeaderView::section {{
    background-color: {c['surface2']};
    color: {c['text_muted']};
    border: none;
    border-bottom: 1px solid {c['border']};
    padding: 5px 8px;
    font-weight: 600;
    font-size: 12px;
}}

/* === Tooltips === */
QToolTip {{
    background-color: {c['surface2']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 12px;
}}

/* === Splitter === */
QSplitter::handle {{
    background: {c['border']};
}}

/* === ComboBox === */
QComboBox {{
    background-color: {c['surface2']};
    border: 1px solid {c['border']};
    border-radius: 6px;
    padding: 5px 10px;
    color: {c['text']};
}}
QComboBox:hover {{ border-color: {c['t1']}; }}
QComboBox QAbstractItemView {{
    background-color: {c['surface']};
    border: 1px solid {c['border']};
    selection-background-color: {c['t1']};
}}
"""
