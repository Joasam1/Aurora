"""Aurora Streamlit application entry point."""
from __future__ import annotations

import streamlit as st


def main() -> None:
    """Launch the Aurora Streamlit application."""
    st.set_page_config(
        page_title="Aurora – AI Research Assistant",
        page_icon="🔭",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    from aurora.app.dashboard import render_dashboard

    render_dashboard()


if __name__ == "__main__":
    main()
