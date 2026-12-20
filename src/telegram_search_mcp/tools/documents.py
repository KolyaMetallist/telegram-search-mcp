from __future__ import annotations

from telethon.tl.types import DocumentAttributeFilename
from mcp.server.mcpserver import MCPServer

from ..client import ClientFactory
from ..extractors.registry import ExtractorRegistry
from .base import ToolSet

_MAX_BYTES = 20 * 1024 * 1024  # 20 MB


def _filename_from_doc(doc) -> str:
    for attr in doc.attributes:
        if isinstance(attr, DocumentAttributeFilename):
            return attr.file_name
    return ""


class DocumentTools(ToolSet):
    def __init__(self, factory: ClientFactory, registry: ExtractorRegistry) -> None:
        self._factory = factory
        self._registry = registry

    def register(self, mcp: MCPServer) -> None:
        factory = self._factory
        registry = self._registry

        @mcp.tool()
        async def get_message_document(entity: str, message_id: int) -> dict:
            """
            Download and extract text from a document attached to a specific message.

            Args:
                entity:     Chat username (e.g. @some_channel), chat ID.
                message_id: The ID of the message that contains the document.

            Returns:
                Dict with filename, mime_type, size_bytes, and content (extracted text),
                or an error field if extraction is not possible.
            """
            async with factory.create() as client:
                messages = await client.get_messages(entity, ids=message_id)
                msg = messages if not isinstance(messages, list) else (
                    messages[0] if messages else None
                )

                if msg is None:
                    return {"error": f"Message {message_id} not found in {entity}"}

                if not msg.document:
                    return {
                        "error": (
                            "Message has no document. "
                            "Use get_messages/search_messages to find messages where has_document=true."
                        )
                    }

                doc = msg.document
                filename = _filename_from_doc(doc)
                mime_type = doc.mime_type or ""
                size = doc.size

                if size > _MAX_BYTES:
                    return {
                        "filename":   filename,
                        "mime_type":  mime_type,
                        "size_bytes": size,
                        "error":      f"File too large ({size // 1024 // 1024} MB). Maximum is 20 MB.",
                    }

                extractor = registry.find(mime_type, filename)
                if extractor is None:
                    return {
                        "filename":   filename,
                        "mime_type":  mime_type,
                        "size_bytes": size,
                        "error": (
                            f"No extractor for mime_type={mime_type!r} / filename={filename!r}. "
                            "Supported: PDF, plain text, Markdown, CSV."
                        ),
                    }

                data: bytes = await client.download_media(msg, file=bytes)
                content = await extractor.extract(data, filename)
                return {
                    "filename":   filename,
                    "mime_type":  mime_type,
                    "size_bytes": size,
                    "content":    content,
                }
