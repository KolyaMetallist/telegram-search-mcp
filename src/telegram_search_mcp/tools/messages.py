from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from ..client import ClientFactory
from .base import ToolSet


def _sender_name(msg) -> str:
    try:
        if msg.sender:
            return (
                getattr(msg.sender, "first_name", "")
                or getattr(msg.sender, "title", "")
                or getattr(msg.sender, "username", "")
                or ""
            )
    except Exception:
        pass
    return ""


def _msg_dict(msg) -> dict:
    return {
        "id":           msg.id,
        "date":         msg.date.isoformat() if msg.date else "",
        "sender":       _sender_name(msg),
        "text":         msg.text or "",
        "has_document": msg.document is not None,
    }


class MessageTools(ToolSet):
    def __init__(self, factory: ClientFactory) -> None:
        self._factory = factory

    def register(self, mcp: MCPServer) -> None:
        factory = self._factory

        @mcp.tool()
        async def get_messages(entity: str, limit: int = 20) -> list[dict]:
            """
            Get recent messages from a Telegram chat/channel/group.

            Args:
                entity: Chat username (e.g. @some_channel), chat ID, or title.
                limit:  Number of messages to retrieve (default 20, max 100).

            Returns:
                List of recent messages with id, date, sender, text, has_document.
            """
            limit = min(limit, 100)
            async with factory.create() as client:
                return [
                    _msg_dict(msg)
                    async for msg in client.iter_messages(entity, limit=limit)
                ]

        @mcp.tool()
        async def search_messages(entity: str, query: str, limit: int = 30) -> list[dict]:
            """
            Search messages by keyword inside a specific Telegram chat/channel/group.

            Args:
                entity: Chat username (e.g. @some_channel), chat ID, or title fragment.
                query:  Keyword or phrase to search for.
                limit:  Max results to return (default 30, max 100).

            Returns:
                List of matching messages with id, date, sender, text, has_document.
            """
            limit = min(limit, 100)
            async with factory.create() as client:
                return [
                    _msg_dict(msg)
                    async for msg in client.iter_messages(entity, search=query, limit=limit)
                ]
