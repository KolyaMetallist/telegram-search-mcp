from __future__ import annotations

from .base import DocumentExtractor

_ENCODINGS = ("utf-8", "cp1251", "latin-1")


class PlainTextExtractor(DocumentExtractor):
    @property
    def supported_mimes(self) -> tuple[str, ...]:
        return ("text/plain", "text/markdown", "text/csv", "text/x-log")

    @property
    def supported_extensions(self) -> tuple[str, ...]:
        return (".txt", ".md", ".csv", ".log", ".rst")

    async def extract(self, data: bytes, filename: str) -> str:
        for enc in _ENCODINGS:
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="replace")
