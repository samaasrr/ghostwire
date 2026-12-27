"""Native workstation appearance and typography."""

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication


def apply_theme(app: QApplication) -> None:
    """Apply a compact, neutral desktop theme."""

    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))

    palette = QPalette()
    role = QPalette.ColorRole

    colors = {
        role.Window: "#26282b",
        role.WindowText: "#d6d8db",
        role.Base: "#1c1e21",
        role.AlternateBase: "#222427",
        role.Text: "#d6d8db",
        role.Button: "#303236",
        role.ButtonText: "#d6d8db",
        role.Highlight: "#385675",
        role.HighlightedText: "#ffffff",
        role.ToolTipBase: "#303236",
        role.ToolTipText: "#e2e4e7",
        role.Mid: "#404247",
        role.PlaceholderText: "#85898f",
    }

    for color_role, value in colors.items():
        palette.setColor(color_role, QColor(value))

    for color_role in (
        role.Text,
        role.WindowText,
        role.ButtonText,
    ):
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            color_role,
            QColor("#777b80"),
        )

    app.setPalette(palette)

    app.setStyleSheet("""
        QMainWindow {
            background: #26282b;
        }

        QMenuBar {
            background: #26282b;
            border-bottom: 1px solid #3a3c40;
        }

        QToolBar {
            spacing: 5px;
            padding: 4px;
            border-bottom: 1px solid #3a3c40;
        }

        QListWidget {
            background: #232528;
            border: none;
            outline: none;
        }

        QListWidget::item {
            padding: 6px 10px;
            border-bottom: 1px solid #2d2f32;
        }

        QListWidget::item:hover {
            background: #2d3035;
        }

        QListWidget::item:selected {
            background: #36495d;
            color: #ffffff;
        }

        QHeaderView::section {
            background: #303236;
            color: #c7cacf;
            padding: 5px;
            border: none;
            border-right: 1px solid #414348;
            border-bottom: 1px solid #414348;
        }

        QTableWidget, QTreeWidget, QPlainTextEdit {
            border: none;
            gridline-color: #303236;
            selection-background-color: #385675;
        }

        QLineEdit, QComboBox {
            padding: 4px 6px;
            border: 1px solid #45474b;
            background: #1c1e21;
        }

        QSplitter::handle {
            background: #414348;
        }

        QSplitter::handle:horizontal {
            width: 4px;
        }

        QSplitter::handle:vertical {
            height: 4px;
        }

        QLabel#panelHeading {
            background: #303236;
            color: #c7cacf;
            padding: 5px 8px;
            border-bottom: 1px solid #414348;
            font-weight: 600;
        }

        QLabel#workspaceHeading {
            font-size: 18px;
            font-weight: 600;
        }

        QStatusBar {
            background: #26282b;
            border-top: 1px solid #414348;
        }
    """)
