"""Reusable UI components (buttons, forms, upload widgets)."""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional


def render_query_form(key: str = "main_query") -> Optional[str]:
    """Render the main research query input form.

    Args:
        key: Streamlit widget key.

    Returns:
        The submitted query string, or ``None`` if not yet submitted.
    """
    try:
        import streamlit as st

        with st.form(key=f"query_form_{key}"):
            query = st.text_area(
                "Enter your research topic or question:",
                placeholder="e.g. What is the impact of social media on adolescent mental health?",
                height=100,
            )
            col1, col2 = st.columns([3, 1])
            with col2:
                submitted = st.form_submit_button("🔍 Research", use_container_width=True)

        if submitted and query.strip():
            return query.strip()
        return None
    except ImportError:
        return None


def render_pdf_uploader() -> Optional[List[Any]]:
    """Render a PDF file uploader widget.

    Returns:
        List of uploaded file objects, or ``None``.
    """
    try:
        import streamlit as st

        uploaded = st.file_uploader(
            "Upload research papers (PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload one or more PDF papers to include in your literature review.",
        )
        return uploaded or None
    except ImportError:
        return None


def render_settings_panel() -> Dict[str, Any]:
    """Render a collapsible settings panel.

    Returns:
        Dict of user-selected settings.
    """
    settings: Dict[str, Any] = {}
    try:
        import streamlit as st

        with st.expander("⚙️ Advanced Settings"):
            settings["style"] = st.selectbox(
                "Citation style", ["APA", "MLA", "Chicago", "Harvard", "IEEE"], index=0
            ).lower()
            settings["top_k"] = st.slider("Max sources to retrieve", min_value=5, max_value=50, value=15)
            settings["depth"] = st.radio(
                "Research depth", ["brief", "standard", "deep"], index=1, horizontal=True
            )
            settings["include_hypotheses"] = st.checkbox("Generate hypotheses", value=True)
    except ImportError:
        settings = {"style": "apa", "top_k": 15, "depth": "standard", "include_hypotheses": True}
    return settings


def render_status_badge(status: str) -> None:
    """Render a coloured status badge.

    Args:
        status: One of ``"success"``, ``"error"``, ``"running"``, ``"pending"``.
    """
    try:
        import streamlit as st

        colors = {"success": "green", "error": "red", "running": "orange", "pending": "grey"}
        icons = {"success": "✅", "error": "❌", "running": "⏳", "pending": "🕐"}
        color = colors.get(status, "grey")
        icon = icons.get(status, "❓")
        st.markdown(f'<span style="color:{color};font-weight:bold">{icon} {status.upper()}</span>', unsafe_allow_html=True)
    except ImportError:
        print(f"Status: {status}")


def render_download_button(content: str, filename: str, label: str = "Download") -> None:
    """Render a download button for text content.

    Args:
        content:  Text content to download.
        filename: Suggested file name.
        label:    Button label.
    """
    try:
        import streamlit as st

        st.download_button(
            label=f"⬇️ {label}",
            data=content,
            file_name=filename,
            mime="text/plain",
        )
    except ImportError:
        pass
