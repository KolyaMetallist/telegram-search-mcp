from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .client import ClientFactory
from .config import Config
from .extractors.registry import ExtractorRegistry
from .tools.dialogs import DialogTools
from .tools.documents import DocumentTools
from .tools.messages import MessageTools


def build_server(config: Config) -> FastMCP:
    """Facade: wires all components together into a ready-to-run MCP server."""
    mcp = FastMCP("Telegram Search MCP")
    factory = ClientFactory(config)
    registry = ExtractorRegistry.default()

    for tool_set in [
        DialogTools(factory),
        MessageTools(factory),
        DocumentTools(factory, registry),
    ]:
        tool_set.register(mcp)

    return mcp
