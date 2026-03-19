"""PDF Parser – extracts text and metadata from PDF files."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.utils.pdf_parser")


class PDFParser:
    """Parse PDF files into structured text and metadata."""

    def parse(self, filepath: str) -> Dict[str, Any]:
        """Parse a PDF file and return text plus metadata.

        Args:
            filepath: Absolute or relative path to the PDF.

        Returns:
            Dict with keys ``"text"``, ``"metadata"``, ``"pages"``, ``"word_count"``.
        """
        path = Path(filepath)
        if not path.exists():
            logger.error("PDF not found: %s", filepath)
            return {"text": "", "metadata": {}, "pages": 0, "word_count": 0, "error": "File not found"}

        text = self.extract_text(filepath)
        metadata = self.extract_metadata(filepath)
        pages = metadata.get("page_count", 0)

        return {
            "text": text,
            "metadata": metadata,
            "pages": pages,
            "word_count": len(text.split()),
            "filepath": str(path.resolve()),
        }

    def extract_text(self, filepath: str) -> str:
        """Extract all text from a PDF file.

        Args:
            filepath: Path to the PDF.

        Returns:
            Concatenated text of all pages.
        """
        try:
            import PyPDF2  # type: ignore

            text_parts: List[str] = []
            with open(filepath, "rb") as fh:
                reader = PyPDF2.PdfReader(fh)
                for page in reader.pages:
                    page_text = page.extract_text() or ""
                    text_parts.append(page_text)
            return "\n".join(text_parts)
        except Exception as exc:  # noqa: BLE001
            logger.error("Text extraction failed for %s: %s", filepath, exc)
            return ""

    def extract_metadata(self, filepath: str) -> Dict[str, Any]:
        """Extract document metadata from a PDF.

        Args:
            filepath: Path to the PDF.

        Returns:
            Dict with ``"title"``, ``"authors"``, ``"subject"``, ``"creator"``,
            ``"page_count"``.
        """
        try:
            import PyPDF2

            with open(filepath, "rb") as fh:
                reader = PyPDF2.PdfReader(fh)
                info = reader.metadata or {}
                return {
                    "title": info.get("/Title", ""),
                    "authors": info.get("/Author", ""),
                    "subject": info.get("/Subject", ""),
                    "creator": info.get("/Creator", ""),
                    "producer": info.get("/Producer", ""),
                    "page_count": len(reader.pages),
                    "encrypted": reader.is_encrypted,
                }
        except Exception as exc:  # noqa: BLE001
            logger.error("Metadata extraction failed for %s: %s", filepath, exc)
            return {}

    def extract_sections(self, text: str) -> Dict[str, str]:
        """Attempt to split extracted text into common paper sections.

        Args:
            text: Full document text.

        Returns:
            Dict mapping section names to their text content.
        """
        section_markers = [
            "abstract", "introduction", "literature review", "background",
            "methodology", "methods", "results", "discussion",
            "conclusion", "references",
        ]
        sections: Dict[str, str] = {}
        lower = text.lower()

        for i, marker in enumerate(section_markers):
            start = lower.find(marker)
            if start == -1:
                continue
            next_starts = [
                lower.find(m, start + len(marker))
                for m in section_markers[i + 1:]
                if lower.find(m, start + len(marker)) != -1
            ]
            end = min(next_starts) if next_starts else len(text)
            sections[marker] = text[start: end].strip()

        return sections

    def chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 64) -> List[str]:
        """Split *text* into overlapping chunks of approximately *chunk_size* words.

        Args:
            text:       Input text.
            chunk_size: Target words per chunk.
            overlap:    Number of words to overlap between consecutive chunks.

        Returns:
            List of text chunks.
        """
        words = text.split()
        chunks: List[str] = []
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunks.append(" ".join(words[start:end]))
            start += chunk_size - overlap
        return chunks
