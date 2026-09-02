from __future__ import annotations

from abc import ABC, abstractmethod


class DocumentExtractor(ABC):
    """Strategy: defines the interface for all document text extractors."""

    @property
    @abstractmethod
    def supported_mimes(self) -> tuple[str, ...]:
        """MIME types this extractor handles."""

    @property
    @abstractmethod
    def supported_extensions(self) -> tuple[str, ...]:
        """File extensions (with dot) this extractor handles."""

    @abstractmethod
    async def extract(self, data: bytes, filename: str) -> str:
        """Extract plain text from raw file bytes."""
