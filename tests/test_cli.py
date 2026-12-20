"""Tests for cli.py's transport dispatch: stdio vs SSE, and port handling.

build_server() is mocked here so these tests exercise only main()'s argument
parsing and dispatch logic, not real tool registration (covered by
test_server.py) or a real Telegram connection.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from telegram_search_mcp.cli import main


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("TELEGRAM_API_ID", "1")
    monkeypatch.setenv("TELEGRAM_API_HASH", "dummy")


def _run_main(argv, monkeypatch):
    monkeypatch.setattr("sys.argv", ["telegram-search-mcp", *argv])
    mock_server = MagicMock()
    with patch("telegram_search_mcp.server.build_server", return_value=mock_server) as mock_build:
        main()
    return mock_server, mock_build


class TestTransportDispatch:
    def test_default_is_stdio(self, monkeypatch):
        mock_server, _ = _run_main([], monkeypatch)
        mock_server.run.assert_called_once_with(transport="stdio")

    def test_sse_flag_uses_default_port(self, monkeypatch):
        mock_server, _ = _run_main(["--sse"], monkeypatch)
        mock_server.run.assert_called_once_with(transport="sse", port=8000)

    def test_custom_port_implies_sse_even_without_flag(self, monkeypatch):
        mock_server, _ = _run_main(["--port", "9000"], monkeypatch)
        mock_server.run.assert_called_once_with(transport="sse", port=9000)

    def test_sse_flag_with_custom_port(self, monkeypatch):
        mock_server, _ = _run_main(["--sse", "--port", "9999"], monkeypatch)
        mock_server.run.assert_called_once_with(transport="sse", port=9999)

    def test_build_server_called_exactly_once(self, monkeypatch):
        _, mock_build = _run_main([], monkeypatch)
        mock_build.assert_called_once()


class TestShutdown:
    def test_keyboard_interrupt_from_run_is_caught(self, monkeypatch, capsys):
        monkeypatch.setattr("sys.argv", ["telegram-search-mcp"])
        mock_server = MagicMock()
        mock_server.run.side_effect = KeyboardInterrupt()
        with patch("telegram_search_mcp.server.build_server", return_value=mock_server):
            main()  # must not raise
        assert "Server stopped" in capsys.readouterr().err
