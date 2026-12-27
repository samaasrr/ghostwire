"""Primary Ghostwire desktop workstation."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QFont, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QToolBar,
    QTreeWidget,
    QVBoxLayout,
    QWidget,
)

from ghostwire.config import APP_NAME, APP_VERSION


class MainWindow(QMainWindow):
    """Main network analysis and investigation workspace."""

    SECTIONS = (
        "Packet Capture",
        "Network Devices",
        "Network Topology",
        "Traffic Analysis",
        "Security Alerts",
        "DNS Analysis",
        "Detection Rules",
        "Application Logs",
    )

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle(f"{APP_NAME} — Network Analysis Workstation")
        self.resize(1440, 900)
        self.setMinimumSize(960, 640)

        self._create_actions()
        self._create_menus()
        self._create_toolbar()
        self._create_workspace()
        self._create_status_bar()

    def _create_actions(self) -> None:
        """Initialize application commands."""

        self.exit_action = QAction("Exit", self)
        self.exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        self.exit_action.triggered.connect(self.close)

        self.start_action = QAction("Start Capture", self)
        self.start_action.setShortcut(QKeySequence("Ctrl+E"))
        self.start_action.setEnabled(False)

        self.stop_action = QAction("Stop Capture", self)
        self.stop_action.setEnabled(False)

        self.open_action = QAction("Open Capture...", self)
        self.open_action.setShortcut(QKeySequence("Ctrl+O"))
        self.open_action.setEnabled(False)

        self.save_action = QAction("Save Capture...", self)
        self.save_action.setShortcut(QKeySequence("Ctrl+S"))
        self.save_action.setEnabled(False)

        self.about_action = QAction("About Ghostwire", self)
        self.about_action.triggered.connect(self._show_about)

    def _create_menus(self) -> None:
        """Build the native application menu bar."""

        file_menu = self.menuBar().addMenu("&File")
        file_menu.addAction(self.open_action)
        file_menu.addAction(self.save_action)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)

        capture_menu = self.menuBar().addMenu("&Capture")
        capture_menu.addAction(self.start_action)
        capture_menu.addAction(self.stop_action)

        self.view_menu = self.menuBar().addMenu("&View")

        help_menu = self.menuBar().addMenu("&Help")
        help_menu.addAction(self.about_action)

    def _create_toolbar(self) -> None:
        """Create capture and filtering controls."""

        toolbar = QToolBar("Capture Controls", self)
        toolbar.setMovable(False)

        self.addToolBar(toolbar)

        toolbar.addAction(self.open_action)
        toolbar.addAction(self.save_action)
        toolbar.addSeparator()

        toolbar.addWidget(QLabel(" Interface: "))

        self.interface_selector = QComboBox()
        self.interface_selector.addItem("No interface selected")
        self.interface_selector.setMinimumWidth(190)
        self.interface_selector.setEnabled(False)

        toolbar.addWidget(self.interface_selector)
        toolbar.addSeparator()

        toolbar.addAction(self.start_action)
        toolbar.addAction(self.stop_action)
        toolbar.addSeparator()

        self.filter_input = QLineEdit()
        self.filter_input.setPlaceholderText("Apply a display filter...")
        self.filter_input.setEnabled(False)
        self.filter_input.setMinimumWidth(200)

        toolbar.addWidget(self.filter_input)

    def _create_workspace(self) -> None:
        """Create the navigation and analysis workspace."""

        workspace = QSplitter(Qt.Orientation.Horizontal)
        workspace.setChildrenCollapsible(False)

        self.navigation = QListWidget()
        self.navigation.addItems(self.SECTIONS)
        self.navigation.setSpacing(2)
        self.navigation.setMinimumWidth(180)
        self.navigation.setMaximumWidth(280)

        for index in range(self.navigation.count()):
            item = self.navigation.item(index)
            item.setSizeHint(QSize(180, 34))

        self.pages = QStackedWidget()
        self.pages.addWidget(self._create_packet_workspace())

        for section in self.SECTIONS[1:]:
            self.pages.addWidget(self._create_placeholder(section))

        self.navigation.currentRowChanged.connect(self.pages.setCurrentIndex)

        for index, section in enumerate(self.SECTIONS):
            action = QAction(section, self)
            action.triggered.connect(
                lambda checked=False, row=index: self.navigation.setCurrentRow(row)
            )
            self.view_menu.addAction(action)

        workspace.addWidget(self.navigation)
        workspace.addWidget(self.pages)
        workspace.setSizes([210, 1230])
        workspace.setStretchFactor(1, 1)

        self.setCentralWidget(workspace)
        self.navigation.setCurrentRow(0)

    def _create_packet_workspace(self) -> QWidget:
        """Build the three-pane packet inspection interface."""

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)

        self.packet_table = QTableWidget(0, 7)

        self.packet_table.setHorizontalHeaderLabels(
            [
                "No.",
                "Time",
                "Source",
                "Destination",
                "Protocol",
                "Length",
                "Info",
            ]
        )

        self.packet_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.packet_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        self.packet_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self.packet_table.setAlternatingRowColors(True)
        self.packet_table.verticalHeader().setVisible(False)
        self.packet_table.verticalHeader().setDefaultSectionSize(26)

        header = self.packet_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)

        widths = [55, 110, 155, 155, 90, 75]

        for column, width in enumerate(widths):
            self.packet_table.setColumnWidth(column, width)

        self.packet_details = QTreeWidget()
        self.packet_details.setHeaderLabels(
            [
                "Protocol / Field",
                "Value",
            ]
        )

        self.packet_details.setColumnWidth(0, 350)
        self.packet_details.setAlternatingRowColors(True)

        self.packet_bytes = QPlainTextEdit()
        self.packet_bytes.setReadOnly(True)
        self.packet_bytes.setFont(QFont("Consolas", 10))

        self.packet_bytes.setPlaceholderText("Select a captured packet to inspect its raw bytes.")

        splitter.addWidget(self._create_panel("Packet List", self.packet_table))

        splitter.addWidget(self._create_panel("Packet Details", self.packet_details))

        splitter.addWidget(self._create_panel("Packet Bytes", self.packet_bytes))

        splitter.setSizes([450, 220, 180])

        return splitter

    def _create_panel(
        self,
        title: str,
        content: QWidget,
    ) -> QWidget:
        """Wrap an analysis widget in a labelled panel."""

        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")

        layout.addWidget(heading)
        layout.addWidget(content)

        return panel

    def _create_placeholder(self, section: str) -> QWidget:
        """Display an honest status for unfinished modules."""

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel(section)
        heading.setObjectName("workspaceHeading")

        message = QLabel("This module is not implemented in this release.")

        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        layout.addWidget(heading)
        layout.addWidget(message)
        layout.addStretch()

        return page

    def _create_status_bar(self) -> None:
        """Initialize application status indicators."""

        self.statusBar().showMessage("Idle — capture engine unavailable")

        self.packet_counter = QLabel("Packets: 0")
        self.statusBar().addPermanentWidget(self.packet_counter)

        self.version_label = QLabel(f"v{APP_VERSION}")
        self.statusBar().addPermanentWidget(self.version_label)

    def _show_about(self) -> None:
        """Display application information."""

        QMessageBox.about(
            self,
            "About Ghostwire",
            f"{APP_NAME} v{APP_VERSION}\n\n"
            "Desktop network intelligence and analysis workstation.\n\n"
            "For defensive security research and authorized "
            "network monitoring.",
        )
