"""Web Scraper – fetches and parses web pages for research content."""
from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse

logger = logging.getLogger("aurora.utils.web_scraper")


class WebScraper:
    """Scrape web pages and extract structured content."""

    def __init__(self, delay_seconds: float = 1.0, timeout: int = 15) -> None:
        self.delay_seconds = delay_seconds
        self.timeout = timeout
        self._session: Optional[Any] = None

    def _get_session(self) -> Any:
        if self._session is None:
            import requests
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry

            session = requests.Session()
            retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
            session.mount("https://", HTTPAdapter(max_retries=retry))
            session.headers.update({
                "User-Agent": "Aurora Research Assistant/0.1 (academic research tool)"
            })
            self._session = session
        return self._session

    def fetch(self, url: str) -> Dict[str, Any]:
        """Fetch a URL and return its parsed content.

        Args:
            url: Target URL.

        Returns:
            Dict with ``"url"``, ``"title"``, ``"text"``, ``"links"``, ``"status_code"``.
        """
        try:
            session = self._get_session()
            resp = session.get(url, timeout=self.timeout)
            resp.raise_for_status()
            time.sleep(self.delay_seconds)
            return self._parse_html(resp.text, url, resp.status_code)
        except Exception as exc:  # noqa: BLE001
            logger.error("Fetch failed for %s: %s", url, exc)
            return {"url": url, "title": "", "text": "", "links": [], "status_code": -1, "error": str(exc)}

    def fetch_many(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Fetch multiple URLs sequentially with polite delays.

        Args:
            urls: List of target URLs.

        Returns:
            List of parsed content dicts.
        """
        return [self.fetch(url) for url in urls]

    def _parse_html(self, html: str, base_url: str, status_code: int) -> Dict[str, Any]:
        try:
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(html, "html.parser")

            # Remove nav, scripts, styles
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()

            title = soup.find("title")
            title_text = title.get_text(strip=True) if title else ""

            # Extract main content
            main = soup.find("main") or soup.find("article") or soup.find("body")
            text = main.get_text(separator="\n", strip=True) if main else soup.get_text(separator="\n", strip=True)

            # Extract links
            links = []
            for a in soup.find_all("a", href=True):
                href = a["href"]
                full = urljoin(base_url, href)
                if full.startswith("http"):
                    links.append({"text": a.get_text(strip=True), "url": full})

            return {
                "url": base_url,
                "title": title_text,
                "text": text,
                "links": links[:50],
                "status_code": status_code,
            }
        except Exception as exc:  # noqa: BLE001
            logger.error("HTML parsing failed: %s", exc)
            return {"url": base_url, "title": "", "text": html[:2000], "links": [], "status_code": status_code}
