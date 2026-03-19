"""Card UI components for the Aurora dashboard."""
from __future__ import annotations

from typing import Any, Optional


def render_stat_card(title: str, value: Any, icon: str = "📊", delta: Optional[str] = None) -> None:
    """Render a metric card.

    Args:
        title: Card title / label.
        value: Primary value to display.
        icon:  Emoji icon prefix.
        delta: Optional delta string (shown below value).
    """
    try:
        import streamlit as st

        st.metric(label=f"{icon} {title}", value=str(value), delta=delta)
    except ImportError:
        print(f"{icon} {title}: {value}")


def render_result_card(title: str, content: str, status: str = "success") -> None:
    """Render a bordered result card.

    Args:
        title:   Card heading.
        content: Body text.
        status:  ``"success"`` | ``"warning"`` | ``"error"`` (affects border colour).
    """
    try:
        import streamlit as st

        border_colors = {"success": "#27AE60", "warning": "#F39C12", "error": "#E74C3C"}
        border = border_colors.get(status, "#4A90D9")
        st.markdown(
            f"""
            <div style="border-left: 4px solid {border}; padding: 0.5rem 1rem; margin: 0.5rem 0; background: #f9f9f9; border-radius: 4px;">
                <strong>{title}</strong><br/><small>{content[:300]}{'…' if len(content) > 300 else ''}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
    except ImportError:
        print(f"[{status.upper()}] {title}: {content[:100]}")


def render_agent_card(agent_name: str, description: str, enabled: bool = True) -> None:
    """Render an agent info card.

    Args:
        agent_name:  Display name.
        description: Short description.
        enabled:     Whether the agent is active.
    """
    try:
        import streamlit as st

        status_icon = "🟢" if enabled else "⚫"
        st.markdown(
            f"""
            <div style="border: 1px solid #ddd; padding: 0.5rem 1rem; margin: 0.25rem 0; border-radius: 6px;">
                {status_icon} <strong>{agent_name}</strong><br/>
                <small style="color: #666;">{description}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
    except ImportError:
        print(f"[{'ON' if enabled else 'OFF'}] {agent_name}: {description}")
