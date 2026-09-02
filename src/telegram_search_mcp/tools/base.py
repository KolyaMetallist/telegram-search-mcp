from __future__ import annotations

from abc import ABC, abstractmethod

from mcp.server.fastmcp import FastMCP


class ToolSet(ABC):
    """Template Method: subclasses implement register() to add their MCP tools."""

    @abstractmethod
    def register(self, mcp: FastMCP) -> None:
        """Register all tools of this set onto the given MCP server."""
