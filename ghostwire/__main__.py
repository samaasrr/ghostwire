"""Ghostwire application entry point."""

import logging
import sys

from PySide6.QtWidgets import QApplication

from ghostwire.config import APP_NAME, APP_VERSION
from ghostwire.logging_config import configure_logging
from ghostwire.ui.main_window import MainWindow
from ghostwire.ui.theme import apply_theme


def main() -> int:
    """Initialize and launch Ghostwire."""

    configure_logging()
    logger = logging.getLogger("ghostwire")

    logger.info("Starting Ghostwire %s", APP_VERSION)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    apply_theme(app)

    window = MainWindow()
    window.show()

    exit_code = app.exec()

    logger.info("Ghostwire exited with code %s", exit_code)

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
