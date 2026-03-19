"""Paper Collector – fetches and stores paper content from URLs or DOIs."""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.paper_collector")


class PaperCollector(BaseAgent):
    """Collect full-text or metadata for a list of papers."""

    def get_name(self) -> str:
        return "paper_collector"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Collect papers identified in *task*.

        Expected keys:
            * ``"papers"`` – list of dicts with ``"doi"`` or ``"url"`` fields.
            * ``"save_dir"`` – optional directory to save PDFs.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        if not papers:
            # Try to pull from a discovery result
            discovery = task.get("literature_discovery_result", {})
            if isinstance(discovery, dict):
                papers = discovery.get("result", {}).get("papers", [])

        save_dir = Path(task.get("save_dir", "aurora/data/pdfs"))
        save_dir.mkdir(parents=True, exist_ok=True)

        collected: List[Dict[str, Any]] = []
        for paper in papers:
            enriched = self._collect_paper(paper, save_dir)
            collected.append(enriched)

        result = self.format_output(
            content={"collected": collected, "count": len(collected)},
            metadata={"save_dir": str(save_dir)},
        )
        self.log_result(result)
        return result

    def _collect_paper(self, paper: Dict[str, Any], save_dir: Path) -> Dict[str, Any]:
        doi = paper.get("doi")
        url = paper.get("url")
        paper = dict(paper)  # copy

        if doi:
            paper["unpaywall_url"] = self._get_open_access_url(doi)

        if url or paper.get("unpaywall_url"):
            target_url = paper.get("unpaywall_url") or url
            saved_path = self._download_pdf(target_url, save_dir, doi)
            if saved_path:
                paper["local_path"] = str(saved_path)
                paper["collected"] = True
            else:
                paper["collected"] = False
        else:
            paper["collected"] = False

        return paper

    def _get_open_access_url(self, doi: str) -> Optional[str]:
        """Query Unpaywall for an open-access PDF URL."""
        try:
            import requests

            email = os.getenv("CROSSREF_EMAIL", "aurora@example.com")
            url = f"https://api.unpaywall.org/v2/{doi}?email={email}"
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            best = data.get("best_oa_location") or {}
            return best.get("url_for_pdf")
        except Exception as exc:  # noqa: BLE001
            logger.debug("Unpaywall lookup failed for %s: %s", doi, exc)
            return None

    def _download_pdf(
        self, url: str, save_dir: Path, doi: Optional[str]
    ) -> Optional[Path]:
        try:
            import requests

            filename = (doi or "paper").replace("/", "_").replace(":", "_") + ".pdf"
            dest = save_dir / filename
            if dest.exists():
                return dest
            resp = requests.get(url, timeout=30, stream=True)
            resp.raise_for_status()
            with open(dest, "wb") as fh:
                for chunk in resp.iter_content(chunk_size=8192):
                    fh.write(chunk)
            logger.info("Downloaded PDF → %s", dest)
            return dest
        except Exception as exc:  # noqa: BLE001
            logger.warning("PDF download failed (%s): %s", url, exc)
            return None
