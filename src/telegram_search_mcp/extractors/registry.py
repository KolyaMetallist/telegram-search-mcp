from __future__ import annotations

from .base import DocumentExtractor
from .pdf import PDFExtractor
from .text import PlainTextExtractor


class ExtractorRegistry:
    """Registry + Factory Method: stores extractors and finds the right one."""

    def __init__(self) -> None:
        self._extractors: list[DocumentExtractor] = []

    def register(self, extractor: DocumentExtractor) -> None:
        self._extractors.append(extractor)

    def find(self, mime_type: str, filename: str) -> DocumentExtractor | None:
        ext = ""
        if "." in filename:
            ext = "." + filename.rsplit(".", 1)[-1].lower()
        for extractor in self._extractors:
            if mime_type in extractor.supported_mimes or ext in extractor.supported_extensions:
                return extractor
        return None

    @classmethod
    def default(cls) -> "ExtractorRegistry":
        registry = cls()
        registry.register(PDFExtractor())
        registry.register(PlainTextExtractor())
        return registry
