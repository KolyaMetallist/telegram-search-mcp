from __future__ import annotations

from abc import ABC, abstractmethod

from mcp.server.mcpserver import MCPServer


class ToolSet(ABC):
    """Template Method: subclasses implement register() to add their MCP tools."""

    @abstractmethod
    def register(self, mcp: MCPServer) -> None:
        """Register all tools of this set onto the given MCP server."""
