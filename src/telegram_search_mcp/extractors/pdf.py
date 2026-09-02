from __future__ import annotations

import io

from .base import DocumentExtractor


class PDFExtractor(DocumentExtractor):
    @property
    def supported_mimes(self) -> tuple[str, ...]:
        return ("application/pdf",)

    @property
    def supported_extensions(self) -> tuple[str, ...]:
        return (".pdf",)

    async def extract(self, data: bytes, filename: str) -> str:
        # Try pdfplumber first (richer layout support), fall back to pypdf.
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                pages = [page.extract_text() or "" for page in pdf.pages]
                return "\n\n".join(pages).strip()
        except ImportError:
            pass

        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(data))
            return "\n\n".join(
                page.extract_text() or "" for page in reader.pages
            ).strip()
        except ImportError:
            pass

        return (
            "[PDF extraction unavailable. "
            "Install pdfplumber: pip install pdfplumber]"
        )
