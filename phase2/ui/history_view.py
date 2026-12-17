"""Saved Conversation History viewer."""

from __future__ import annotations

import html
import streamlit as st

from chatbot.session_manager import SessionManager
from ui.components import render_hero_banner


def render_history(session_manager: SessionManager) -> None:
    """Render locally saved conversation sessions."""
    render_hero_banner(
        "Conversation History",
        "Review past conversations saved locally in JSON without any cloud sync or external APIs.",
    )

    sessions = session_manager.list_sessions()
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.subheader(f"Saved Conversations ({len(sessions)})")
    with top_r:
        if sessions and st.button("🗑️ Clear All History", use_container_width=True):
            session_manager.clear_all()
            st.rerun()

    if not sessions:
        st.markdown(
            """
            <div class="soft-card-cream">
                No conversations saved yet. Chat with the assistant and your session will be saved here!
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    for sess in sessions:
        title = sess.get("title", "Conversation")
        pet_name = sess.get("pet_name", "General")
        updated = sess.get("updated_at", "")
        with st.expander(f"💬 {title} — Pet: {pet_name} ({updated})", expanded=False):
            for msg in sess.get("messages", []):
                role = "You" if msg.get("role") == "user" else "Assistant"
                st.markdown(f"**{role}:** {html.escape(msg.get('content', ''))}")
            if st.button("Delete This Session", key=f"del_sess_{sess['id']}"):
                session_manager.delete_session(sess["id"])
                st.rerun()
