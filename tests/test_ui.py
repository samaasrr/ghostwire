"""Automated tests for the desktop workstation."""

from ghostwire.ui.main_window import MainWindow


def test_window_initialization(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert "Ghostwire" in window.windowTitle()


def test_initial_packet_count(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.packet_table.rowCount() == 0
    assert window.packet_counter.text() == "Packets: 0"


def test_packet_table_columns(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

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


def test_navigation_sections(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.navigation.count() == 8
    assert window.pages.count() == 8


def test_navigation_switching(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    for index in range(window.navigation.count()):
        window.navigation.setCurrentRow(index)
        assert window.pages.currentIndex() == index


def test_view_menu_navigation(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    for index, action in enumerate(window.view_menu.actions()):
        action.trigger()
        assert window.pages.currentIndex() == index


def test_capture_controls_disabled(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert not window.start_action.isEnabled()
    assert not window.stop_action.isEnabled()
    assert not window.interface_selector.isEnabled()


def test_file_controls_disabled(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert not window.open_action.isEnabled()
    assert not window.save_action.isEnabled()


def test_packet_bytes_read_only(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.packet_bytes.isReadOnly()


def test_filter_disabled(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert not window.filter_input.isEnabled()


def test_version_display(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.version_label.text() == "v0.1.0"


def test_navigation_row_height(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    for index in range(window.navigation.count()):
        item = window.navigation.item(index)
        assert item.sizeHint().height() == 34


def test_initial_workspace(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.navigation.currentRow() == 0
    assert window.pages.currentIndex() == 0
