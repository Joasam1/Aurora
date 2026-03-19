"""Main research dashboard for the Aurora Streamlit application."""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def render_dashboard() -> None:
    """Render the Aurora research dashboard."""
    try:
        import streamlit as st

        from aurora.app.mode_selector import render_mode_selector, get_mode_color, get_mode_icon
        from aurora.app.ui import render_query_form, render_pdf_uploader, render_settings_panel, render_download_button
        from aurora.app.components.cards import render_stat_card, render_result_card
        from aurora.app.components.charts import render_publication_trend_chart, render_concept_network
        from aurora.app.components.tables import render_papers_table, render_hypotheses_table

        # ── Sidebar ────────────────────────────────────────────────────────
        st.sidebar.image("https://via.placeholder.com/200x60?text=Aurora", use_container_width=True)
        mode = render_mode_selector()
        mode_color = get_mode_color(mode)
        mode_icon = get_mode_icon(mode)

        # ── Header ─────────────────────────────────────────────────────────
        st.markdown(
            f"<h1 style='color:{mode_color};'>🔭 Aurora Research Assistant</h1>",
            unsafe_allow_html=True,
        )
        st.caption(f"Mode: {mode_icon} **{mode.capitalize()}** | AI-powered academic research assistant")
        st.divider()

        # ── Input panel ────────────────────────────────────────────────────
        col_input, col_settings = st.columns([3, 1])
        with col_input:
            query = render_query_form()
        with col_settings:
            settings = render_settings_panel()
            uploaded_files = render_pdf_uploader()

        if query:
            _run_research(query, mode, settings, uploaded_files, st)
        else:
            _render_welcome(mode, st)

    except ImportError:
        print("Streamlit not installed. Run: pip install streamlit")


def _run_research(
    query: str,
    mode: str,
    settings: Dict[str, Any],
    uploaded_files: Optional[List[Any]],
    st: Any,
) -> None:
    """Execute the research pipeline and display results."""
    with st.spinner("🔬 Conducting research…"):
        papers = _process_uploads(uploaded_files)
        result = _execute_pipeline(query, mode, settings, papers)

    if not result:
        st.error("Research pipeline returned no results. Check your configuration.")
        return

    _display_results(result, query, mode, settings, st)


def _process_uploads(files: Optional[List[Any]]) -> List[Dict[str, Any]]:
    """Parse uploaded PDF files into paper dicts."""
    if not files:
        return []
    try:
        from aurora.utils.pdf_parser import PDFParser

        parser = PDFParser()
        papers = []
        for f in files:
            import tempfile, os
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(f.read())
                tmp_path = tmp.name
            parsed = parser.parse(tmp_path)
            parsed["title"] = f.name
            papers.append(parsed)
            os.unlink(tmp_path)
        return papers
    except Exception:
        return []


def _execute_pipeline(
    query: str,
    mode: str,
    settings: Dict[str, Any],
    papers: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    """Run the appropriate Aurora pipeline."""
    try:
        from aurora.pipelines.literature_review_pipeline import LiteratureReviewPipeline

        pipeline = LiteratureReviewPipeline(mode=mode)
        return pipeline.run(
            query=query,
            papers=papers,
            style=settings.get("style", "apa"),
            depth=settings.get("depth", "standard"),
        )
    except Exception as exc:
        return {"error": str(exc)}


def _display_results(
    result: Dict[str, Any],
    query: str,
    mode: str,
    settings: Dict[str, Any],
    st: Any,
) -> None:
    """Render the research results in the dashboard."""
    from aurora.app.components.cards import render_result_card
    from aurora.app.components.tables import render_papers_table, render_hypotheses_table

    if "error" in result:
        st.error(f"Pipeline error: {result['error']}")
        return

    tabs = st.tabs(["📄 Literature Review", "🔍 Sources", "💡 Hypotheses", "📊 Analysis", "📋 Logs"])

    with tabs[0]:
        lit_result = result.get("literature_writer_result", {})
        if isinstance(lit_result, dict):
            review = lit_result.get("result", {})
            if isinstance(review, dict):
                st.subheader("Introduction")
                st.write(review.get("introduction", ""))
                st.subheader("Body")
                st.write(review.get("body", ""))
                st.subheader("Conclusion")
                st.write(review.get("conclusion", ""))
                full_text = review.get("full_text", "")
                if full_text:
                    render_download_button(full_text, f"literature_review_{query[:30]}.txt", "Download Review")

    with tabs[1]:
        papers = result.get("papers", [])
        render_papers_table(papers)

    with tabs[2]:
        hyp_result = result.get("hypothesis_generator_result", {})
        hypotheses = []
        if isinstance(hyp_result, dict):
            hypotheses = hyp_result.get("result", {}).get("hypotheses", [])
        render_hypotheses_table(hypotheses)

    with tabs[3]:
        gap_result = result.get("gap_detector_result", {})
        if isinstance(gap_result, dict):
            gaps = gap_result.get("result", {})
            st.subheader("Research Gaps")
            for gap_type in ("conceptual_gaps", "methodological_gaps", "empirical_gaps"):
                items = gaps.get(gap_type, [])
                if items:
                    st.markdown(f"**{gap_type.replace('_', ' ').title()}**")
                    for item in items:
                        st.markdown(f"- {item}")

    with tabs[4]:
        trace = result.get("workflow_trace", [])
        if trace:
            st.json(trace)


def _render_welcome(mode: str, st: Any) -> None:
    """Render the welcome / getting started panel."""
    from aurora.app.components.cards import render_stat_card

    st.subheader("👋 Welcome to Aurora")
    st.write("Enter a research topic above to begin. Aurora will automatically plan, search, analyse, and synthesise the literature for you.")

    col1, col2, col3 = st.columns(3)
    with col1:
        render_stat_card("Mode", mode.capitalize(), icon="🔄")
    with col2:
        render_stat_card("Status", "Ready", icon="✅")
    with col3:
        render_stat_card("Sources", "0 papers loaded", icon="📚")
