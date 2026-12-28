"""Tests for application configuration."""

from ghostwire.config import (
    APP_NAME,
    APP_VERSION,
    DATA_DIR,
    DATABASE_PATH,
    LOG_DIR,
    MAX_VISIBLE_PACKETS,
)


def test_application_name():
    assert APP_NAME == "Ghostwire"


def test_application_version():
    assert APP_VERSION == "0.1.0"


def test_packet_limit():
    assert MAX_VISIBLE_PACKETS > 0


def test_log_directory_location():
    assert LOG_DIR.parent == DATA_DIR


def test_database_location():
    assert DATABASE_PATH.parent == DATA_DIR


def test_storage_path_is_absolute():
    assert DATA_DIR.is_absolute()
