"""Text Cleaner – normalises and cleans raw text from various sources."""
from __future__ import annotations

import re
import unicodedata
from typing import List


class TextCleaner:
    """Clean and normalise research text for downstream NLP processing."""

    # Common LaTeX / HTML artefacts
    _LATEX_PATTERNS = [
        (r"\\[a-zA-Z]+\{([^}]*)\}", r"\1"),  # \cmd{text} → text
        (r"\\[a-zA-Z]+", ""),                # remaining commands
        (r"\$[^$]*\$", "[FORMULA]"),          # inline math
        (r"\$\$[^$]*\$\$", "[FORMULA]"),      # display math
    ]
    _HTML_TAG_RE = re.compile(r"<[^>]+>")
    _MULTI_SPACE_RE = re.compile(r"[ \t]+")
    _MULTI_NEWLINE_RE = re.compile(r"\n{3,}")

    def clean(self, text: str) -> str:
        """Apply the full cleaning pipeline to *text*.

        Steps:
        1. Unicode normalisation.
        2. HTML tag removal.
        3. LaTeX artefact removal.
        4. Special character removal.
        5. Whitespace normalisation.

        Args:
            text: Raw input string.

        Returns:
            Cleaned string.
        """
        text = self._normalise_unicode(text)
        text = self.remove_html_tags(text)
        text = self.remove_latex(text)
        text = self.remove_special_chars(text)
        text = self.normalize_whitespace(text)
        return text.strip()

    def remove_special_chars(self, text: str) -> str:
        """Remove non-printable and non-ASCII control characters.

        Args:
            text: Input string.

        Returns:
            String with control characters removed; keeps punctuation.
        """
        return re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]", "", text)

    def normalize_whitespace(self, text: str) -> str:
        """Collapse multiple spaces/tabs to a single space and reduce blank lines.

        Args:
            text: Input string.

        Returns:
            String with normalised whitespace.
        """
        text = self._MULTI_SPACE_RE.sub(" ", text)
        text = self._MULTI_NEWLINE_RE.sub("\n\n", text)
        return text

    def remove_html_tags(self, text: str) -> str:
        """Strip HTML tags from *text*.

        Args:
            text: Input string.

        Returns:
            Tag-free string.
        """
        return self._HTML_TAG_RE.sub(" ", text)

    def remove_latex(self, text: str) -> str:
        """Remove common LaTeX markup from *text*.

        Args:
            text: Input string.

        Returns:
            String with LaTeX constructs replaced or removed.
        """
        for pattern, replacement in self._LATEX_PATTERNS:
            text = re.sub(pattern, replacement, text)
        return text

    def remove_stopwords(self, text: str, stopwords: List[str]) -> str:
        """Remove *stopwords* from *text* (space-separated tokens).

        Args:
            text:      Input string.
            stopwords: List of lower-case words to remove.

        Returns:
            String with stop words removed.
        """
        stop_set = set(w.lower() for w in stopwords)
        tokens = text.split()
        return " ".join(t for t in tokens if t.lower() not in stop_set)

    def truncate(self, text: str, max_words: int) -> str:
        """Truncate *text* to *max_words* words.

        Args:
            text:      Input string.
            max_words: Maximum number of words.

        Returns:
            Truncated string.
        """
        words = text.split()
        if len(words) <= max_words:
            return text
        return " ".join(words[:max_words]) + " …"

    def _normalise_unicode(self, text: str) -> str:
        return unicodedata.normalize("NFKC", text)
