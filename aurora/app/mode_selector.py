"""Mode selector widget for switching between Core / Local / Nexus."""
from __future__ import annotations

from typing import Optional


def render_mode_selector() -> str:
    """Render a mode-selection widget and return the selected mode string.

    Returns:
        One of ``"core"``, ``"local"``, or ``"nexus"``.
    """
    try:
        import streamlit as st

        MODE_DESCRIPTIONS = {
            "core": "🧠 **Core** — LLM + uploaded PDFs only",
            "local": "🌐 **Local** — Core + real-time web search",
            "nexus": "🚀 **Nexus** — Full integration (all APIs)",
        }

        st.sidebar.markdown("---")
        st.sidebar.subheader("🔄 Aurora Mode")

        mode = st.sidebar.radio(
            "Select mode",
            options=list(MODE_DESCRIPTIONS.keys()),
            format_func=lambda m: MODE_DESCRIPTIONS[m],
            key="aurora_mode",
        )

        with st.sidebar.expander("ℹ️ Mode details"):
            if mode == "core":
                st.info("Core mode uses only your uploaded PDFs and the LLM. No external API calls.")
            elif mode == "local":
                st.info("Local mode adds real-time web search to the Core capabilities.")
            else:
                st.info("Nexus mode enables all agents and connects to Semantic Scholar, Crossref, and World Bank APIs.")

        return mode
    except ImportError:
        return "core"


def get_mode_color(mode: str) -> str:
    """Return a hex color associated with *mode*."""
    return {"core": "#4A90D9", "local": "#27AE60", "nexus": "#8E44AD"}.get(mode, "#555")


def get_mode_icon(mode: str) -> str:
    """Return an emoji icon for *mode*."""
    return {"core": "🧠", "local": "🌐", "nexus": "🚀"}.get(mode, "❓")
