from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from .client import ClientFactory
from .config import Config
from .extractors.registry import ExtractorRegistry
from .tools.dialogs import DialogTools
from .tools.documents import DocumentTools
from .tools.messages import MessageTools


def build_server(config: Config) -> MCPServer:
    """Facade: wires all components together into a ready-to-run MCP server."""
    mcp = MCPServer("Telegram Search MCP")
    factory = ClientFactory(config)
    registry = ExtractorRegistry.default()

    for tool_set in [
        DialogTools(factory),
        MessageTools(factory),
        DocumentTools(factory, registry),
    ]:
        tool_set.register(mcp)

    return mcp
