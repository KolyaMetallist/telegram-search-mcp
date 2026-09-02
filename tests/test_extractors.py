"""Tests for document extractors and ExtractorRegistry."""
from __future__ import annotations

import io
import sys
from unittest.mock import MagicMock, patch

import pytest

from telegram_search_mcp.extractors.pdf import PDFExtractor
from telegram_search_mcp.extractors.registry import ExtractorRegistry
from telegram_search_mcp.extractors.text import PlainTextExtractor


# ---------------------------------------------------------------------------
# PlainTextExtractor
# ---------------------------------------------------------------------------

class TestPlainTextExtractor:
    extractor = PlainTextExtractor()

    @pytest.mark.asyncio
    async def test_utf8_text(self):
        data = "Hello, world!".encode("utf-8")
        result = await self.extractor.extract(data, "note.txt")
        assert result == "Hello, world!"

    @pytest.mark.asyncio
    async def test_cp1251_text(self):
        data = "Привет мир".encode("cp1251")
        result = await self.extractor.extract(data, "note.txt")
        assert "Привет" in result

    @pytest.mark.asyncio
    async def test_invalid_bytes_fallback(self):
        data = bytes([0xFF, 0xFE, 0x61])  # not valid utf-8 or cp1251 as a sequence
        result = await self.extractor.extract(data, "note.txt")
        assert isinstance(result, str)  # should not raise

    def test_supported_mimes(self):
        assert "text/plain" in self.extractor.supported_mimes
        assert "text/markdown" in self.extractor.supported_mimes
        assert "text/csv" in self.extractor.supported_mimes

    def test_supported_extensions(self):
        assert ".txt" in self.extractor.supported_extensions
        assert ".md" in self.extractor.supported_extensions
        assert ".csv" in self.extractor.supported_extensions
        assert ".log" in self.extractor.supported_extensions


# ---------------------------------------------------------------------------
# PDFExtractor
# ---------------------------------------------------------------------------

class TestPDFExtractor:
    extractor = PDFExtractor()

    def test_supported_mimes(self):
        assert "application/pdf" in self.extractor.supported_mimes

    def test_supported_extensions(self):
        assert ".pdf" in self.extractor.supported_extensions

    @pytest.mark.asyncio
    async def test_extracts_via_pdfplumber(self):
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Page one text"
        mock_pdf = MagicMock()
        mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
        mock_pdf.__exit__ = MagicMock(return_value=False)
        mock_pdf.pages = [mock_page]

        with patch("pdfplumber.open", return_value=mock_pdf):
            result = await self.extractor.extract(b"%PDF-fake", "doc.pdf")

        assert result == "Page one text"

    @pytest.mark.asyncio
    async def test_falls_back_to_pypdf(self):
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "pypdf page"
        mock_reader = MagicMock()
        mock_reader.pages = [mock_page]

        mock_pypdf = MagicMock()
        mock_pypdf.PdfReader.return_value = mock_reader

        with patch.dict(sys.modules, {"pdfplumber": None, "pypdf": mock_pypdf}):
            result = await self.extractor.extract(b"%PDF-fake", "doc.pdf")

        assert result == "pypdf page"

    @pytest.mark.asyncio
    async def test_returns_error_when_no_library(self):
        with patch.dict(sys.modules, {"pdfplumber": None, "pypdf": None}):
            result = await self.extractor.extract(b"%PDF-fake", "doc.pdf")

        assert "unavailable" in result.lower()
        assert "pdfplumber" in result


# ---------------------------------------------------------------------------
# ExtractorRegistry
# ---------------------------------------------------------------------------

class TestExtractorRegistry:
    def test_find_by_mime_type(self):
        reg = ExtractorRegistry.default()
        extractor = reg.find("application/pdf", "whatever")
        assert isinstance(extractor, PDFExtractor)

    def test_find_by_extension(self):
        reg = ExtractorRegistry.default()
        extractor = reg.find("application/octet-stream", "readme.txt")
        assert isinstance(extractor, PlainTextExtractor)

    def test_find_pdf_by_extension(self):
        reg = ExtractorRegistry.default()
        extractor = reg.find("", "report.pdf")
        assert isinstance(extractor, PDFExtractor)

    def test_find_returns_none_for_unknown(self):
        reg = ExtractorRegistry.default()
        result = reg.find("application/x-unknown", "archive.zip")
        assert result is None

    def test_mime_takes_priority_over_extension(self):
        reg = ExtractorRegistry.default()
        # PDF mime but .txt extension — mime should win (PDFExtractor registered first)
        extractor = reg.find("application/pdf", "file.txt")
        assert isinstance(extractor, PDFExtractor)

    def test_custom_registration(self):
        reg = ExtractorRegistry()
        reg.register(PlainTextExtractor())
        assert reg.find("text/plain", "x") is not None
        assert reg.find("application/pdf", "x") is None

    def test_default_has_both_extractors(self):
        reg = ExtractorRegistry.default()
        assert reg.find("application/pdf", "") is not None
        assert reg.find("text/plain", "") is not None
