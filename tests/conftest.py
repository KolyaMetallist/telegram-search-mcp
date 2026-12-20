"""Shared test helpers and fixtures."""
from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import MagicMock

from telethon.tl.types import DocumentAttributeFilename


# ---------------------------------------------------------------------------
# CaptureMCP — records @mcp.tool() registrations without needing a real server
# ---------------------------------------------------------------------------

class CaptureMCP:
    """Duck-type substitute for MCPServer used in tool registration tests."""

    def __init__(self) -> None:
        self.tools: dict = {}

    def tool(self):
        def decorator(fn):
            self.tools[fn.__name__] = fn
            return fn
        return decorator


# ---------------------------------------------------------------------------
# Async generator helper
# ---------------------------------------------------------------------------

async def async_gen(items):
    for item in items:
        yield item


# ---------------------------------------------------------------------------
# Mock Telethon objects
# ---------------------------------------------------------------------------

def make_msg(
    id: int = 1,
    text: str = "hello",
    first_name: str | None = "Alice",
    title: str | None = None,
    username: str | None = None,
    has_document: bool = False,
    date: datetime | None = None,
) -> MagicMock:
    msg = MagicMock()
    msg.id = id
    msg.text = text
    msg.date = date or datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
    if first_name or title or username:
        msg.sender = MagicMock()
        msg.sender.first_name = first_name or ""
        msg.sender.title = title or ""
        msg.sender.username = username or ""
    else:
        msg.sender = None
    msg.document = MagicMock() if has_document else None
    return msg


def make_doc(filename: str, mime_type: str = "text/plain", size: int = 100) -> MagicMock:
    doc = MagicMock()
    doc.mime_type = mime_type
    doc.size = size
    attr = MagicMock(spec=DocumentAttributeFilename)
    attr.file_name = filename
    doc.attributes = [attr]
    return doc


def make_dialog(id: int, name: str, username: str = "") -> MagicMock:
    dialog = MagicMock()
    dialog.id = id
    dialog.name = name
    entity = MagicMock()
    entity.username = username
    dialog.entity = entity
    return dialog


# ---------------------------------------------------------------------------
# MockClientFactory + MockClient
# ---------------------------------------------------------------------------

class MockClient:
    def __init__(
        self,
        messages: list = None,
        dialogs: list = None,
        document_data: bytes = b"test content",
    ) -> None:
        self._messages = messages or []
        self._dialogs = dialogs or []
        self._document_data = document_data

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    def iter_messages(self, entity, *, search=None, limit=100):
        msgs = self._messages
        if search:
            msgs = [m for m in msgs if search.lower() in (m.text or "").lower()]
        return async_gen(msgs[:limit])

    def iter_dialogs(self, limit=200):
        return async_gen(self._dialogs[:limit])

    async def get_messages(self, entity, ids=None):
        if ids is not None:
            return next((m for m in self._messages if m.id == ids), None)
        return self._messages

    async def download_media(self, msg, file=None):
        return self._document_data


class MockClientFactory:
    def __init__(self, client: MockClient) -> None:
        self._client = client

    def create(self) -> MockClient:
        return self._client
