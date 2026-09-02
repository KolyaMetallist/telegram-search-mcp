"""Tests for MCP tool logic (helpers + async tools via CaptureMCP + MockClient)."""
from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from telegram_search_mcp.extractors.registry import ExtractorRegistry
from telegram_search_mcp.tools.dialogs import DialogTools
from telegram_search_mcp.tools.documents import DocumentTools, _filename_from_doc
from telegram_search_mcp.tools.messages import MessageTools, _msg_dict, _sender_name

from .conftest import (
    CaptureMCP,
    MockClient,
    MockClientFactory,
    make_dialog,
    make_doc,
    make_msg,
)


# ---------------------------------------------------------------------------
# _sender_name
# ---------------------------------------------------------------------------

class TestSenderName:
    def test_first_name(self):
        msg = make_msg(first_name="Alice")
        assert _sender_name(msg) == "Alice"

    def test_title_fallback(self):
        msg = make_msg(first_name="", title="ACME Corp")
        assert _sender_name(msg) == "ACME Corp"

    def test_username_fallback(self):
        msg = make_msg(first_name="", title="", username="john_doe")
        assert _sender_name(msg) == "john_doe"

    def test_no_sender_returns_empty(self):
        msg = make_msg(first_name=None, title=None, username=None)
        assert _sender_name(msg) == ""

    def test_exception_in_sender_returns_empty(self):
        msg = MagicMock()
        msg.sender = MagicMock()
        type(msg.sender).first_name = property(lambda self: (_ for _ in ()).throw(Exception("oops")))
        assert _sender_name(msg) == ""


# ---------------------------------------------------------------------------
# _msg_dict
# ---------------------------------------------------------------------------

class TestMsgDict:
    def test_all_fields_present(self):
        msg = make_msg(id=42, text="hi", first_name="Bob")
        d = _msg_dict(msg)
        assert set(d.keys()) == {"id", "date", "sender", "text", "has_document"}

    def test_has_document_true(self):
        msg = make_msg(has_document=True)
        assert _msg_dict(msg)["has_document"] is True

    def test_has_document_false(self):
        msg = make_msg(has_document=False)
        assert _msg_dict(msg)["has_document"] is False

    def test_date_iso_format(self):
        dt = datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone.utc)
        msg = make_msg(date=dt)
        assert _msg_dict(msg)["date"] == "2024-01-15T10:30:00+00:00"

    def test_none_text_becomes_empty_string(self):
        msg = make_msg(text=None)
        assert _msg_dict(msg)["text"] == ""


# ---------------------------------------------------------------------------
# _filename_from_doc
# ---------------------------------------------------------------------------

class TestFilenameFromDoc:
    def test_extracts_filename(self):
        doc = make_doc("report.pdf")
        assert _filename_from_doc(doc) == "report.pdf"

    def test_returns_empty_when_no_attr(self):
        doc = MagicMock()
        doc.attributes = []
        assert _filename_from_doc(doc) == ""

    def test_returns_empty_when_no_filename_attr(self):
        doc = MagicMock()
        other_attr = MagicMock()  # not a DocumentAttributeFilename
        doc.attributes = [other_attr]
        assert _filename_from_doc(doc) == ""


# ---------------------------------------------------------------------------
# MessageTools (get_messages, search_messages)
# ---------------------------------------------------------------------------

class TestMessageTools:
    def _setup(self, messages):
        client = MockClient(messages=messages)
        factory = MockClientFactory(client)
        mcp = CaptureMCP()
        MessageTools(factory).register(mcp)
        return mcp

    @pytest.mark.asyncio
    async def test_get_messages_returns_all(self):
        msgs = [make_msg(id=i, text=f"msg {i}") for i in range(3)]
        mcp = self._setup(msgs)
        result = await mcp.tools["get_messages"](entity="@test", limit=10)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_get_messages_limit_capped_at_100(self):
        msgs = [make_msg(id=i) for i in range(5)]
        mcp = self._setup(msgs)
        result = await mcp.tools["get_messages"](entity="@test", limit=999)
        assert len(result) == 5  # only 5 available

    @pytest.mark.asyncio
    async def test_get_messages_result_shape(self):
        mcp = self._setup([make_msg(id=7, text="hello", first_name="Alice")])
        result = await mcp.tools["get_messages"](entity="@test", limit=1)
        assert result[0]["id"] == 7
        assert result[0]["text"] == "hello"
        assert result[0]["sender"] == "Alice"
        assert "has_document" in result[0]

    @pytest.mark.asyncio
    async def test_search_messages_filters_by_query(self):
        msgs = [
            make_msg(id=1, text="Python rocks"),
            make_msg(id=2, text="JavaScript too"),
            make_msg(id=3, text="python is great"),
        ]
        mcp = self._setup(msgs)
        result = await mcp.tools["search_messages"](entity="@test", query="python", limit=10)
        assert len(result) == 2
        assert all("python" in r["text"].lower() for r in result)

    @pytest.mark.asyncio
    async def test_search_messages_empty_result(self):
        mcp = self._setup([make_msg(text="nothing relevant")])
        result = await mcp.tools["search_messages"](entity="@test", query="zzznomatch", limit=10)
        assert result == []


# ---------------------------------------------------------------------------
# DialogTools (search_dialogs)
# ---------------------------------------------------------------------------

class TestDialogTools:
    def _setup(self, dialogs):
        client = MockClient(dialogs=dialogs)
        factory = MockClientFactory(client)
        mcp = CaptureMCP()
        DialogTools(factory).register(mcp)
        return mcp

    @pytest.mark.asyncio
    async def test_finds_matching_dialog(self):
        dialogs = [
            make_dialog(1, "Python News", "python_news"),
            make_dialog(2, "JavaScript Weekly"),
            make_dialog(3, "Python Tips"),
        ]
        mcp = self._setup(dialogs)
        result = await mcp.tools["search_dialogs"](query="python", limit=10)
        assert len(result) == 2
        assert all("python" in r["name"].lower() for r in result)

    @pytest.mark.asyncio
    async def test_result_shape(self):
        mcp = self._setup([make_dialog(42, "Test Chat", "testchat")])
        result = await mcp.tools["search_dialogs"](query="test", limit=5)
        assert result[0] == {"id": 42, "name": "Test Chat", "username": "testchat", "type": "MagicMock"}

    @pytest.mark.asyncio
    async def test_limit_respected(self):
        dialogs = [make_dialog(i, f"Python {i}") for i in range(10)]
        mcp = self._setup(dialogs)
        result = await mcp.tools["search_dialogs"](query="python", limit=3)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_no_match_returns_empty(self):
        mcp = self._setup([make_dialog(1, "Unrelated Chat")])
        result = await mcp.tools["search_dialogs"](query="zzznomatch")
        assert result == []


# ---------------------------------------------------------------------------
# DocumentTools (get_message_document)
# ---------------------------------------------------------------------------

class TestDocumentTools:
    def _setup(self, messages, document_data=b"hello world"):
        client = MockClient(messages=messages, document_data=document_data)
        factory = MockClientFactory(client)
        registry = ExtractorRegistry.default()
        mcp = CaptureMCP()
        DocumentTools(factory, registry).register(mcp)
        return mcp

    @pytest.mark.asyncio
    async def test_message_not_found(self):
        mcp = self._setup([])
        result = await mcp.tools["get_message_document"](entity="@test", message_id=999)
        assert "error" in result
        assert "not found" in result["error"]

    @pytest.mark.asyncio
    async def test_message_has_no_document(self):
        msg = make_msg(id=1, has_document=False)
        mcp = self._setup([msg])
        result = await mcp.tools["get_message_document"](entity="@test", message_id=1)
        assert "error" in result
        assert "no document" in result["error"]

    @pytest.mark.asyncio
    async def test_extracts_text_document(self):
        msg = make_msg(id=1, has_document=True)
        msg.document = make_doc("notes.txt", mime_type="text/plain", size=11)
        mcp = self._setup([msg], document_data=b"hello world")
        result = await mcp.tools["get_message_document"](entity="@test", message_id=1)
        assert "error" not in result
        assert result["content"] == "hello world"
        assert result["filename"] == "notes.txt"
        assert result["size_bytes"] == 11

    @pytest.mark.asyncio
    async def test_file_too_large_returns_error(self):
        msg = make_msg(id=1, has_document=True)
        msg.document = make_doc("big.txt", mime_type="text/plain", size=25 * 1024 * 1024)
        mcp = self._setup([msg])
        result = await mcp.tools["get_message_document"](entity="@test", message_id=1)
        assert "error" in result
        assert "large" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_unsupported_type_returns_error(self):
        msg = make_msg(id=1, has_document=True)
        msg.document = make_doc("archive.zip", mime_type="application/zip", size=100)
        mcp = self._setup([msg])
        result = await mcp.tools["get_message_document"](entity="@test", message_id=1)
        assert "error" in result
        assert "No extractor" in result["error"]
