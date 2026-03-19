"""Chart / visualisation components for the Aurora dashboard."""
from __future__ import annotations

from typing import Any, Dict, List, Optional


def render_publication_trend_chart(annual_counts: Dict[int, int], title: str = "Publications per Year") -> None:
    """Render a bar chart of annual publication counts.

    Args:
        annual_counts: Dict mapping year → count.
        title:         Chart title.
    """
    try:
        import streamlit as st
        import pandas as pd
        import plotly.express as px

        if not annual_counts:
            st.info("No publication trend data available.")
            return

        df = pd.DataFrame({"Year": list(annual_counts.keys()), "Count": list(annual_counts.values())})
        fig = px.bar(df, x="Year", y="Count", title=title, color="Count", color_continuous_scale="Blues")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        print(f"Chart '{title}': {annual_counts}")


def render_concept_network(
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    title: str = "Concept Map",
) -> None:
    """Render a network graph of concept relationships.

    Args:
        nodes: List of node dicts with ``"id"`` and ``"label"``.
        edges: List of edge dicts with ``"source"`` and ``"target"``.
        title: Section heading.
    """
    try:
        import streamlit as st
        import networkx as nx
        import plotly.graph_objects as go

        if not nodes:
            st.info("No concept data to display.")
            return

        G = nx.DiGraph()
        for node in nodes:
            G.add_node(node["id"], label=node.get("label", node["id"]))
        for edge in edges:
            G.add_edge(edge["source"], edge["target"])

        pos = nx.spring_layout(G, seed=42)

        edge_x, edge_y = [], []
        for u, v in G.edges():
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x += [x0, x1, None]
            edge_y += [y0, y1, None]

        node_x = [pos[n][0] for n in G.nodes()]
        node_y = [pos[n][1] for n in G.nodes()]
        node_labels = [G.nodes[n].get("label", n) for n in G.nodes()]

        edge_trace = go.Scatter(x=edge_x, y=edge_y, mode="lines", line=dict(width=0.5, color="#888"), hoverinfo="none")
        node_trace = go.Scatter(
            x=node_x, y=node_y, mode="markers+text",
            text=node_labels, textposition="top center",
            marker=dict(size=10, color="#4A90D9", line=dict(width=1, color="#fff")),
            hoverinfo="text",
        )

        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title=title,
                showlegend=False,
                hovermode="closest",
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=500,
            ),
        )
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        print(f"Network '{title}': {len(nodes)} nodes, {len(edges)} edges")


def render_theme_wordcloud_placeholder(themes: List[str]) -> None:
    """Display dominant themes as a styled list (word-cloud placeholder).

    Args:
        themes: List of theme strings.
    """
    try:
        import streamlit as st

        if not themes:
            st.info("No themes identified.")
            return
        html_parts = []
        sizes = [max(12, 28 - i * 2) for i in range(len(themes))]
        for theme, size in zip(themes, sizes):
            html_parts.append(f'<span style="font-size:{size}px;margin:4px;color:#4A90D9;">{theme}</span>')
        st.markdown("<div style='text-align:center'>" + " ".join(html_parts) + "</div>", unsafe_allow_html=True)
    except ImportError:
        print("Themes:", themes)
