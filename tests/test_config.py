"""Tests for Config.from_env()."""
import os
from pathlib import Path

import pytest

from telegram_search_mcp.config import Config


def test_valid_env(monkeypatch):
    monkeypatch.setenv("TELEGRAM_API_ID", "12345")
    monkeypatch.setenv("TELEGRAM_API_HASH", "abc123")
    monkeypatch.delenv("API_ID", raising=False)
    monkeypatch.delenv("API_HASH", raising=False)
    monkeypatch.delenv("TELEGRAM_SESSION_PATH", raising=False)

    cfg = Config.from_env()

    assert cfg.api_id == 12345
    assert cfg.api_hash == "abc123"
    assert cfg.session_path == Path.home() / ".local" / "state" / "telegram-search-mcp" / "session"


def test_legacy_api_id_env(monkeypatch):
    monkeypatch.delenv("TELEGRAM_API_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_API_HASH", raising=False)
    monkeypatch.setenv("API_ID", "99")
    monkeypatch.setenv("API_HASH", "xyz")

    cfg = Config.from_env()
    assert cfg.api_id == 99
    assert cfg.api_hash == "xyz"


def test_custom_session_path(monkeypatch, tmp_path):
    custom = str(tmp_path / "my_session")
    monkeypatch.setenv("TELEGRAM_API_ID", "1")
    monkeypatch.setenv("TELEGRAM_API_HASH", "h")
    monkeypatch.setenv("TELEGRAM_SESSION_PATH", custom)

    cfg = Config.from_env()
    assert cfg.session_path == Path(custom)


def test_missing_api_id_raises(monkeypatch):
    monkeypatch.delenv("TELEGRAM_API_ID", raising=False)
    monkeypatch.delenv("API_ID", raising=False)
    monkeypatch.setenv("TELEGRAM_API_HASH", "abc")

    with pytest.raises(ValueError, match="TELEGRAM_API_ID"):
        Config.from_env()


def test_missing_api_hash_raises(monkeypatch):
    monkeypatch.setenv("TELEGRAM_API_ID", "1")
    monkeypatch.delenv("TELEGRAM_API_HASH", raising=False)
    monkeypatch.delenv("API_HASH", raising=False)

    with pytest.raises(ValueError, match="TELEGRAM_API_ID"):
        Config.from_env()


def test_non_numeric_api_id_raises(monkeypatch):
    monkeypatch.setenv("TELEGRAM_API_ID", "not_a_number")
    monkeypatch.setenv("TELEGRAM_API_HASH", "abc")

    with pytest.raises(ValueError, match="must be a number"):
        Config.from_env()


def test_ellipsis_placeholder_raises(monkeypatch):
    """Guard against copy-pasting '...' from docs as a value."""
    monkeypatch.setenv("TELEGRAM_API_ID", "...")
    monkeypatch.setenv("TELEGRAM_API_HASH", "abc")

    with pytest.raises(ValueError, match="must be a number"):
        Config.from_env()


def test_config_is_frozen(monkeypatch):
    monkeypatch.setenv("TELEGRAM_API_ID", "1")
    monkeypatch.setenv("TELEGRAM_API_HASH", "h")

    cfg = Config.from_env()
    with pytest.raises((AttributeError, TypeError)):
        cfg.api_id = 999  # type: ignore[misc]
