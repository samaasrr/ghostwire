"""Automated tests for the desktop workstation."""

import pytest

from ghostwire.core.interfaces import (
    InterfaceDiscoveryError,
    NetworkInterface,
)
from ghostwire.ui import main_window
from ghostwire.ui.main_window import MainWindow


@pytest.fixture
def adapters():
    """Provide controlled network interface metadata."""

    return [
        NetworkInterface(
            identifier="test-ethernet",
            name="Ethernet",
            description="Test Ethernet Adapter",
            index=13,
            mac_address="02:00:00:00:00:01",
            ipv4_addresses=("192.0.2.10",),
            ipv6_addresses=(),
        ),
        NetworkInterface(
            identifier="test-wifi",
            name="Wi-Fi",
            description="Test Wireless Adapter",
            index=17,
            mac_address="02:00:00:00:00:02",
            ipv4_addresses=("192.0.2.20",),
            ipv6_addresses=(),
        ),
    ]


@pytest.fixture(autouse=True)
def mock_interface_discovery(monkeypatch, adapters):
    """Prevent GUI tests from depending on real network hardware."""

    monkeypatch.setattr(
        main_window,
        "discover_interfaces",
        lambda: list(adapters),
    )

    monkeypatch.setattr(
        main_window,
        "get_default_interface",
        lambda: "test-ethernet",
    )


@pytest.fixture
def window(qtbot):
    """Create and manage a workstation instance."""

    workstation = MainWindow()
    qtbot.addWidget(workstation)

    return workstation


def test_window_initialization(window):
    assert "Ghostwire" in window.windowTitle()


def test_initial_packet_count(window):
    assert window.packet_table.rowCount() == 0
    assert window.packet_counter.text() == "Packets: 0"


def test_packet_table_columns(window):
    expected = [
        "No.",
        "Time",
        "Source",
        "Destination",
        "Protocol",
        "Length",
        "Info",
    ]

    actual = [
        window.packet_table.horizontalHeaderItem(i).text()
        for i in range(window.packet_table.columnCount())
    ]

    assert actual == expected


def test_navigation_sections(window):
    assert window.navigation.count() == 8
    assert window.pages.count() == 8


def test_navigation_switching(window):
    for index in range(window.navigation.count()):
        window.navigation.setCurrentRow(index)
        assert window.pages.currentIndex() == index


def test_view_menu_navigation(window):
    for index, action in enumerate(window.view_menu.actions()):
        action.trigger()
        assert window.pages.currentIndex() == index


def test_capture_controls_disabled(window):
    assert not window.start_action.isEnabled()
    assert not window.stop_action.isEnabled()

    assert window.interface_selector.isEnabled()
    assert window.refresh_action.isEnabled()


def test_file_controls_disabled(window):
    assert not window.open_action.isEnabled()
    assert not window.save_action.isEnabled()


def test_packet_bytes_read_only(window):
    assert window.packet_bytes.isReadOnly()


def test_filter_disabled(window):
    assert not window.filter_input.isEnabled()


def test_version_display(window):
    assert window.version_label.text() == "v0.1.0"


def test_navigation_row_height(window):
    for index in range(window.navigation.count()):
        item = window.navigation.item(index)
        assert item.sizeHint().height() == 34


def test_initial_workspace(window):
    assert window.navigation.currentRow() == 0
    assert window.pages.currentIndex() == 0


def test_interface_population(window):
    """Verify discovered adapters populate the selector."""

    assert window.interface_selector.count() == 3
    assert len(window.interfaces) == 2

    assert window.interface_selector.itemText(0) == "Select an interface..."
    assert window.interface_selector.itemText(1) == "Ethernet (192.0.2.10)"
    assert window.interface_selector.itemText(2) == "Wi-Fi (192.0.2.20)"

    assert window.interface_selector.itemData(1) == "test-ethernet"
    assert window.interface_selector.itemData(2) == "test-wifi"


def test_default_interface_selection(window):
    """Verify the preferred adapter is selected automatically."""

    assert window.selected_interface_identifier() == "test-ethernet"

    interface = window.selected_interface()

    assert interface is not None
    assert interface.name == "Ethernet"


def test_manual_interface_selection(window):
    """Verify manual selection updates metadata and status."""

    index = window.interface_selector.findData("test-wifi")
    window.interface_selector.setCurrentIndex(index)

    assert window.selected_interface_identifier() == "test-wifi"

    interface = window.selected_interface()

    assert interface is not None
    assert interface.name == "Wi-Fi"

    assert "Wi-Fi" in window.statusBar().currentMessage()


def test_refresh_preserves_selection(window):
    """Verify refreshing does not replace a valid selection."""

    index = window.interface_selector.findData("test-wifi")
    window.interface_selector.setCurrentIndex(index)

    window.refresh_action.trigger()

    assert window.selected_interface_identifier() == "test-wifi"
    assert window.interface_selector.count() == 3


def test_removed_interface(window, monkeypatch, adapters):
    """Verify a removed adapter cannot remain selected."""

    index = window.interface_selector.findData("test-wifi")
    window.interface_selector.setCurrentIndex(index)

    monkeypatch.setattr(
        main_window,
        "discover_interfaces",
        lambda: [adapters[0]],
    )

    window.refresh_interfaces()

    assert window.interface_selector.findData("test-wifi") == -1
    assert window.selected_interface_identifier() is None
    assert window.selected_interface() is None

    assert "select a network interface" in (window.statusBar().currentMessage())


def test_empty_interface_discovery(window, monkeypatch):
    """Verify the workstation handles an empty adapter list."""

    monkeypatch.setattr(
        main_window,
        "discover_interfaces",
        lambda: [],
    )

    window.refresh_interfaces()

    assert window.interfaces == []
    assert not window.interface_selector.isEnabled()
    assert window.interface_selector.count() == 1

    assert window.interface_selector.currentText() == "No interfaces available"

    assert window.selected_interface_identifier() is None
    assert not window.start_action.isEnabled()
    assert window.refresh_action.isEnabled()


def test_interface_discovery_failure(window, monkeypatch):
    """Verify discovery errors do not crash the workstation."""

    def failed_discovery():
        raise InterfaceDiscoveryError("Test discovery failure")

    monkeypatch.setattr(
        main_window,
        "discover_interfaces",
        failed_discovery,
    )

    window.refresh_interfaces()

    assert window.interfaces == []
    assert not window.interface_selector.isEnabled()

    assert window.interface_selector.currentText() == "Interface discovery failed"

    assert "Interface discovery failed" in (window.statusBar().currentMessage())

    assert window.selected_interface_identifier() is None
    assert not window.start_action.isEnabled()
    assert window.refresh_action.isEnabled()
