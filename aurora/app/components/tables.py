"""Table UI components for the Aurora dashboard."""
from __future__ import annotations

from typing import Any, Dict, List


def render_papers_table(papers: List[Dict[str, Any]]) -> None:
    """Render a sortable table of paper metadata.

    Args:
        papers: List of paper metadata dicts.
    """
    try:
        import streamlit as st
        import pandas as pd

        if not papers:
            st.info("No papers to display.")
            return

        rows = []
        for p in papers:
            authors = p.get("authors", [])
            author_str = ", ".join(str(a) for a in authors[:2])
            if len(authors) > 2:
                author_str += " et al."
            rows.append({
                "Title": p.get("title", "Untitled")[:80],
                "Authors": author_str,
                "Year": p.get("year", ""),
                "Journal": p.get("journal", "")[:40],
                "DOI": p.get("doi", ""),
                "Source": p.get("source", ""),
            })

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"{len(papers)} paper(s) found.")
    except ImportError:
        for p in papers:
            print(p.get("title", "Untitled"))


def render_hypotheses_table(hypotheses: List[Dict[str, Any]]) -> None:
    """Render a table of generated hypotheses.

    Args:
        hypotheses: List of hypothesis dicts.
    """
    try:
        import streamlit as st
        import pandas as pd

        if not hypotheses:
            st.info("No hypotheses generated yet.")
            return

        rows = []
        for h in hypotheses:
            rows.append({
                "#": h.get("id", ""),
                "Hypothesis": h.get("statement", "")[:120],
                "Type": h.get("type", ""),
                "Testability": h.get("testability", ""),
                "Suggested Design": h.get("suggested_design", "")[:60],
            })

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
    except ImportError:
        for h in hypotheses:
            print(h.get("statement", ""))


def render_citations_table(citations: List[str]) -> None:
    """Render a formatted list of citation strings.

    Args:
        citations: List of formatted citation strings.
    """
    try:
        import streamlit as st

        if not citations:
            st.info("No citations generated.")
            return

        st.subheader("References")
        for i, citation in enumerate(citations, 1):
            st.markdown(f"{i}. {citation}")
    except ImportError:
        for c in citations:
            print(c)


def render_gaps_table(gaps: Dict[str, List[str]]) -> None:
    """Render research gaps organised by type.

    Args:
        gaps: Dict mapping gap type to list of gap strings.
    """
    try:
        import streamlit as st
        import pandas as pd

        rows = []
        for gap_type, items in gaps.items():
            for item in items:
                rows.append({"Type": gap_type.replace("_", " ").title(), "Gap": item})

        if not rows:
            st.info("No research gaps identified.")
            return

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
    except ImportError:
        for gap_type, items in gaps.items():
            print(f"{gap_type}: {items}")
