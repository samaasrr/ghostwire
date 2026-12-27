"""Application configuration and storage paths."""

import os
from pathlib import Path

from ghostwire import __app_name__, __version__

APP_NAME = __app_name__
APP_VERSION = __version__

DATA_DIR = (
    Path(
        os.environ.get(
            "LOCALAPPDATA",
            Path.home() / ".local" / "share",
        )
    )
    / "Ghostwire"
)

LOG_DIR = DATA_DIR / "logs"
DATABASE_PATH = DATA_DIR / "ghostwire.db"

MAX_VISIBLE_PACKETS = 10_000


def initialize_directories() -> None:
    """Create required application directories."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
