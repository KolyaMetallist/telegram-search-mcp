from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from ..client import ClientFactory
from .base import ToolSet


class DialogTools(ToolSet):
    def __init__(self, factory: ClientFactory) -> None:
        self._factory = factory

    def register(self, mcp: MCPServer) -> None:
        factory = self._factory

        @mcp.tool()
        async def search_dialogs(query: str, limit: int = 10) -> list[dict]:
            """
            Search for chats, channels, or groups by name.

            Args:
                query: Part of the name to search for.
                limit: Max results (default 10).

            Returns:
                List of matching dialogs with id, name, username, type.
            """
            async with factory.create() as client:
                results = []
                async for dialog in client.iter_dialogs(limit=200):
                    name = dialog.name or ""
                    if query.lower() in name.lower():
                        entity = dialog.entity
                        results.append({
                            "id":       dialog.id,
                            "name":     name,
                            "username": getattr(entity, "username", "") or "",
                            "type":     type(entity).__name__,
                        })
                        if len(results) >= limit:
                            break
                return results
