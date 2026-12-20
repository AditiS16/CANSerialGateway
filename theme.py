"""
theme.py

A clean white-and-blue visual theme for the CANable tool, applied as a Qt
Style Sheet (QSS) on top of the cross-platform 'Fusion' widget style.

Why Fusion: QSS support is more complete and consistent under Fusion than
under each OS's native style, which often only partially respects QSS for
QGroupBox, QHeaderView, and QScrollBar -- exactly the widgets this theme
needs to control. Using Fusion means the app looks the same on Windows,
macOS, and Linux instead of varying by platform theme.

Call apply_theme(app, window) once, right after constructing MainWindow.
"""

from __future__ import annotations

from typing import List

from PySide6.QtGui import QFont, QFontDatabase

# ---------------------------------------------------------------- palette --
# A technical, instrumentation-style white/blue palette (not a generic web
# blue) -- meant to read like diagnostic/bench-equipment software.
NAVY         = "#0B3D78"   # group box titles, table headers, strong text
BLUE         = "#1565C0"   # primary buttons, focus rings, checked state
BLUE_HOVER   = "#1E7FE0"
BLUE_PRESS   = "#0D4E9C"
LIGHT_BLUE   = "#EAF2FC"   # alternating rows / hover backgrounds
PALE_BLUE    = "#F5F9FF"   # window background
BORDER_BLUE  = "#BBD3F0"
WHITE        = "#FFFFFF"
INK          = "#16243B"   # body text
MUTED        = "#8AA0BD"   # disabled text
DISABLED_BG  = "#C7D6EA"

# ------------------------------------------------------------------ fonts --
UI_FONT_CANDIDATES = ["Segoe UI", "Inter", "Helvetica Neue", "Arial", "sans-serif"]
MONO_FONT_CANDIDATES = ["Consolas", "JetBrains Mono", "Cascadia Mono", "Courier New", "monospace"]


def _first_available_family(candidates: List[str]) -> str:
    """Pick the first font family that's actually installed; otherwise fall
    back to the last candidate (a generic family name Qt can substitute)."""
    available = set(QFontDatabase.families())
    for name in candidates:
        if name in available:
            return name
    return candidates[-1]


STYLESHEET_TEMPLATE = """
QMainWindow, QDialog {{
    background-color: {PALE_BLUE};
}}

QWidget {{
    color: {INK};
}}

QGroupBox {{
    background-color: {WHITE};
    border: 1px solid {BORDER_BLUE};
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 12px;
    font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    top: -2px;
    padding: 0 6px;
    color: {NAVY};
    font-weight: 700;
}}

QLabel {{
    color: {INK};
    background: transparent;
}}

QLineEdit {{
    background-color: {WHITE};
    border: 1px solid {BORDER_BLUE};
    border-radius: 5px;
    padding: 4px 6px;
    selection-background-color: {BLUE};
    selection-color: {WHITE};
}}
QLineEdit:focus {{
    border: 1.5px solid {BLUE};
}}
QLineEdit:disabled {{
    background-color: {LIGHT_BLUE};
    color: {MUTED};
}}

QComboBox {{
    background-color: {WHITE};
    border: 1px solid {BORDER_BLUE};
    border-radius: 5px;
    padding: 4px 6px;
    selection-background-color: {BLUE};
    selection-color: {WHITE};
}}
QComboBox:focus {{
    border: 1.5px solid {BLUE};
}}
QComboBox:disabled {{
    background-color: {LIGHT_BLUE};
    color: {MUTED};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox QAbstractItemView {{
    background-color: {WHITE};
    border: 1px solid {BORDER_BLUE};
    selection-background-color: {BLUE};
    selection-color: {WHITE};
}}

QCheckBox {{
    spacing: 6px;
    background: transparent;
}}
QCheckBox::indicator {{
    width: 15px;
    height: 15px;
    border: 1.5px solid {BORDER_BLUE};
    border-radius: 3px;
    background: {WHITE};
}}
QCheckBox::indicator:checked {{
    background: {BLUE};
    border: 1.5px solid {BLUE};
}}
QCheckBox::indicator:disabled {{
    background: {LIGHT_BLUE};
    border: 1.5px solid {DISABLED_BG};
}}

QPushButton {{
    background-color: {BLUE};
    color: {WHITE};
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {BLUE_HOVER};
}}
QPushButton:pressed {{
    background-color: {BLUE_PRESS};
}}
QPushButton:disabled {{
    background-color: {DISABLED_BG};
    color: {MUTED};
}}

QTableWidget, QListView, QPlainTextEdit {{
    background-color: {WHITE};
    alternate-background-color: {LIGHT_BLUE};
    border: 1px solid {BORDER_BLUE};
    border-radius: 6px;
    gridline-color: {BORDER_BLUE};
    selection-background-color: {BLUE};
    selection-color: {WHITE};
}}

QHeaderView::section {{
    background-color: {NAVY};
    color: {WHITE};
    padding: 5px;
    border: none;
    font-weight: 600;
}}

QStatusBar {{
    background-color: {WHITE};
    border-top: 1px solid {BORDER_BLUE};
    color: {NAVY};
}}

QTabWidget::pane {{
    border: 1px solid {BORDER_BLUE};
    border-radius: 6px;
    top: -1px;
    background: {PALE_BLUE};
}}
QTabBar::tab {{
    background: {LIGHT_BLUE};
    color: {NAVY};
    border: 1px solid {BORDER_BLUE};
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 7px 18px;
    margin-right: 2px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background: {WHITE};
    color: {BLUE};
}}
QTabBar::tab:hover {{
    background: {WHITE};
}}

QMenuBar {{
    background-color: {WHITE};
    border-bottom: 1px solid {BORDER_BLUE};
    color: {INK};
}}
QMenuBar::item {{
    background: transparent;
    padding: 5px 10px;
}}
QMenuBar::item:selected {{
    background-color: {LIGHT_BLUE};
    border-radius: 4px;
}}
QMenu {{
    background-color: {WHITE};
    border: 1px solid {BORDER_BLUE};
    color: {INK};
}}
QMenu::item {{
    padding: 5px 20px;
}}
QMenu::item:selected {{
    background-color: {BLUE};
    color: {WHITE};
}}

QScrollBar:vertical {{
    background: {PALE_BLUE};
    width: 12px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {BORDER_BLUE};
    border-radius: 5px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: {BLUE};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: {PALE_BLUE};
    height: 12px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background: {BORDER_BLUE};
    border-radius: 5px;
    min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {BLUE};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

QMessageBox, QInputDialog, QFileDialog {{
    background-color: {WHITE};
}}
"""

STYLESHEET = STYLESHEET_TEMPLATE.format(
    NAVY=NAVY, BLUE=BLUE, BLUE_HOVER=BLUE_HOVER, BLUE_PRESS=BLUE_PRESS,
    LIGHT_BLUE=LIGHT_BLUE, PALE_BLUE=PALE_BLUE, BORDER_BLUE=BORDER_BLUE,
    WHITE=WHITE, INK=INK, MUTED=MUTED, DISABLED_BG=DISABLED_BG,
)


def apply_theme(app, window) -> None:
    """Apply the white/blue theme + fonts across the whole app.

    Does NOT show or maximize the window -- call window.showMaximized()
    yourself afterwards (kept separate so theming and window lifecycle
    stay independent concerns).
    """
    app.setStyle("Fusion")

    ui_family = _first_available_family(UI_FONT_CANDIDATES)
    mono_family = _first_available_family(MONO_FONT_CANDIDATES)

    app.setFont(QFont(ui_family, 10))
    app.setStyleSheet(STYLESHEET)

    # Monospace font specifically where hex columns need to line up, plus
    # zebra-striping for readability on long traces / many transmit rows.
    ui = window.ui
    mono_font = QFont(mono_family, 10)

    if hasattr(ui, "listView"):
        ui.listView.setFont(mono_font)
        ui.listView.setAlternatingRowColors(True)

    if hasattr(ui, "tableWidget_transmit"):
        ui.tableWidget_transmit.setFont(mono_font)
        ui.tableWidget_transmit.setAlternatingRowColors(True)
        ui.tableWidget_transmit.horizontalHeader().setFont(QFont(ui_family, 10, QFont.DemiBold))

    # UART tab: same monospace treatment so hex bytes line up in the Read
    # log and the Write tab's ack/log browser, just like the CAN Receive
    # window and Transmit table above.
    if hasattr(ui, "plainTextEdit_uartLog"):
        ui.plainTextEdit_uartLog.setFont(mono_font)

    if hasattr(ui, "textBrowser_uartAck"):
        ui.textBrowser_uartAck.setFont(mono_font)
