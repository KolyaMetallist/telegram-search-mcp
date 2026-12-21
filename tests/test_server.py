"""Integration tests for build_server() against the real MCPServer (no mocks)."""
from __future__ import annotations

import asyncio
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from telegram_search_mcp.config import Config
from telegram_search_mcp.server import build_server

EXPECTED_TOOL_NAMES = {
    "search_dialogs",
    "get_messages",
    "search_messages",
    "get_message_document",
}


def _dummy_config() -> Config:
    return Config(api_id=1, api_hash="dummy", session_path=Path("/tmp/telegram-search-mcp-test-session"))


def test_build_server_returns_real_mcpserver_instance():
    server = build_server(_dummy_config())
    assert isinstance(server, MCPServer)


def test_build_server_registers_all_expected_tools():
    server = build_server(_dummy_config())
    tools = asyncio.run(server.list_tools())
    names = {tool.name for tool in tools}
    assert names == EXPECTED_TOOL_NAMES


def test_build_server_is_independent_per_call():
    server_a = build_server(_dummy_config())
    server_b = build_server(_dummy_config())
    assert server_a is not server_b
