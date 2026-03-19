"""Download sample research papers for testing Aurora."""
from __future__ import annotations

import os
from pathlib import Path

# Open-access arXiv papers for testing
SAMPLE_PAPERS = [
    {
        "name": "attention_is_all_you_need.pdf",
        "url": "https://arxiv.org/pdf/1706.03762",
        "description": "Attention Is All You Need (Vaswani et al., 2017)",
    },
    {
        "name": "bert_pretraining.pdf",
        "url": "https://arxiv.org/pdf/1810.04805",
        "description": "BERT: Pre-training of Deep Bidirectional Transformers (Devlin et al., 2018)",
    },
]

DEST_DIR = Path("aurora/data/pdfs")


def download_sample_papers(papers: list = SAMPLE_PAPERS) -> None:
    """Download sample PDFs for testing.

    Args:
        papers: List of paper dicts with ``"name"``, ``"url"``, ``"description"``.
    """
    import requests

    DEST_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(papers)} sample papers to {DEST_DIR}…\n")

    for paper in papers:
        dest = DEST_DIR / paper["name"]
        if dest.exists():
            print(f"⏭  Already exists: {paper['name']}")
            continue
        print(f"⬇  Downloading: {paper['description']}")
        try:
            resp = requests.get(paper["url"], timeout=60, stream=True)
            resp.raise_for_status()
            with open(dest, "wb") as fh:
                for chunk in resp.iter_content(chunk_size=8192):
                    fh.write(chunk)
            size_kb = dest.stat().st_size // 1024
            print(f"   ✓ Saved ({size_kb} KB): {dest}")
        except Exception as exc:  # noqa: BLE001
            print(f"   ✗ Failed: {exc}")

    print("\n✅ Download complete.")


if __name__ == "__main__":
    download_sample_papers()
