"""Centralized application logging."""

import logging
from logging.handlers import RotatingFileHandler

from ghostwire.config import LOG_DIR, initialize_directories


def configure_logging() -> None:
    """Configure console and rotating file logging."""
    initialize_directories()

    logger = logging.getLogger("ghostwire")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        return

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    file_handler = RotatingFileHandler(
        LOG_DIR / "ghostwire.log",
        maxBytes=2_000_000,
        backupCount=3,
        encoding="utf-8",
    )

    console_handler = logging.StreamHandler()

    for handler in (file_handler, console_handler):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
