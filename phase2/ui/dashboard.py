"""Home Dashboard view for Phase 2 AI Pet Care Assistant."""

from __future__ import annotations

import html
import streamlit as st

from chatbot.session_manager import SessionManager
from knowledge_base.rules import get_categories, load_rules
from pet_profiles.profile_manager import ProfileManager
from ui.components import render_active_pet_card, render_hero_banner


def render_dashboard(
    profile_manager: ProfileManager,
    session_manager: SessionManager,
) -> None:
    """Render the Home Dashboard page."""
    render_hero_banner(
        "AI Pet Care Assistant — Phase 2",
        "Your offline, explainable, rule-based companion for personalized pet nutrition, "
        "exercise, grooming, vaccination, and safety guidance.",
    )

    pets = profile_manager.list_pets()
    active_pet = profile_manager.get_active_pet()
    rules = load_rules()
    categories = get_categories()
    sessions = session_manager.list_sessions()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Saved Pets</div><div class="kpi-value">{len(pets)}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Domain Rules</div><div class="kpi-value">{len(rules)}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Saved Chats</div><div class="kpi-value">{len(sessions)}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Operation Mode</div><div class="kpi-value" style="font-size:1.25rem;color:#216E45;">100% Offline</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("Selected Pet Profile")
        render_active_pet_card(active_pet)

        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("💬 Open Pet Assistant Chat", use_container_width=True, type="primary"):
                st.session_state["nav_page"] = "Chat with Pet Assistant"
                st.rerun()
        with btn_col2:
            if st.button("🐾 Manage My Pets", use_container_width=True):
                st.session_state["nav_page"] = "My Pets"
                st.rerun()

        st.subheader("Quick Pet-Care Categories")
        cat_cols = st.columns(3)
        quick_prompts = {
            "Nutrition": "What food is suitable for my pet?",
            "Exercise": "How much exercise does my pet need?",
            "Grooming": "What grooming routine does my pet need?",
            "Vaccination": "What vaccinations are recommended for my pet?",
            "Hygiene": "What hygiene habits should I follow?",
            "Behaviour": "How can I support healthy behaviour?",
            "Training": "How should I train my pet?",
            "Safety and emergencies": "What household items are toxic to my pet?",
            "Common health concerns": "How often should my pet have a vet checkup?",
        }
        for idx, cat in enumerate(categories[:9]):
            with cat_cols[idx % 3]:
                if st.button(cat, key=f"dash_cat_{idx}", use_container_width=True):
                    prompt = quick_prompts.get(cat, f"Tell me about {cat.lower()} for my pet.")
                    st.session_state["prefill_prompt"] = prompt
                    st.session_state["nav_page"] = "Chat with Pet Assistant"
                    st.rerun()

    with right:
        st.subheader("Pet Safety Reminders")
        st.markdown(
            """
            <div class="soft-card-lavender" style="color:#1E293B;">
                <div style="font-weight:700;margin-bottom:0.45rem;color:#1E293B;">🛡️ Educational & Safety Policy</div>
                <ul style="margin:0;padding-left:1.15rem;font-size:0.9rem;line-height:1.55;color:#334155;">
                    <li><b>No Diagnosis or Prescriptions:</b> This assistant provides general pet-care education and never replaces a licensed veterinarian.</li>
                    <li><b>Toxic Hazards:</b> Keep chocolate, grapes/raisins, xylitol, onions, garlic, lilies (cats), and avocado (birds/rabbits) strictly out of reach.</li>
                    <li><b>Emergency Signs:</b> Difficulty breathing, seizures, collapse, heavy bleeding, or suspected poisoning require immediate emergency vet care.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Recent Conversations")
        if not sessions:
            st.markdown(
                """
                <div class="soft-card">
                    <span style="color:#5A677B;font-size:0.92rem;">
                        No saved conversations yet. Start chatting and click <b>Save Conversation</b> to keep transcripts locally!
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for sess in sessions[:3]:
                st.markdown(
                    f"""
                    <div class="soft-card" style="padding:0.85rem 1.05rem;color:#1E293B;">
                        <div style="font-weight:700;font-size:0.94rem;color:#1E293B;">{html.escape(sess.get('title', 'Chat Session'))}</div>
                        <div style="font-size:0.8rem;color:#475569;">
                            Pet: <b>{html.escape(sess.get('pet_name', 'General'))}</b> • {html.escape(sess.get('updated_at', ''))}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
