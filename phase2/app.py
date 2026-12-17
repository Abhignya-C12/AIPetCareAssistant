"""Main Streamlit entry point for AI Pet Care Assistant — Phase 2."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure phase2/ is on sys.path regardless of working directory
PHASE2_DIR = Path(__file__).resolve().parent
if str(PHASE2_DIR) not in sys.path:
    sys.path.insert(0, str(PHASE2_DIR))

from chatbot.dialogue_manager import DialogueManager
from chatbot.session_manager import SessionManager
from pet_profiles.profile_manager import ProfileManager
from ui import (
    inject_custom_styles,
    render_about,
    render_chat,
    render_dashboard,
    render_history,
    render_knowledge_base,
    render_pet_profiles,
)
from ui.components import species_badge_emoji

st.set_page_config(
    page_title="AI Pet Care Assistant | Phase 2",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_styles()


def _init_state() -> None:
    if "profile_manager" not in st.session_state:
        st.session_state["profile_manager"] = ProfileManager()
    if "session_manager" not in st.session_state:
        st.session_state["session_manager"] = SessionManager()
    if "dialogue_manager" not in st.session_state:
        st.session_state["dialogue_manager"] = DialogueManager(
            profile_manager=st.session_state["profile_manager"]
        )
    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Home Dashboard"


_init_state()

profile_manager: ProfileManager = st.session_state["profile_manager"]
session_manager: SessionManager = st.session_state["session_manager"]
dialogue_manager: DialogueManager = st.session_state["dialogue_manager"]

PAGES = [
    "Home Dashboard",
    "Chat with Pet Assistant",
    "My Pets",
    "Pet Care Knowledge Base",
    "Conversation History",
    "About Project",
]

with st.sidebar:
    st.markdown("## 🐾 AI Pet Care")
    st.caption("Phase 2 • Personalized Rule-Based Assistant")
    st.markdown(
        '<span class="pill pill-green">🟢 100% Offline Mode</span>'
        '<span class="pill pill-lavender">No External AI APIs</span>',
        unsafe_allow_html=True,
    )
    st.divider()

    selected_page = st.radio(
        "Navigation",
        PAGES,
        index=PAGES.index(st.session_state["nav_page"])
        if st.session_state["nav_page"] in PAGES
        else 0,
    )
    if selected_page != st.session_state["nav_page"]:
        st.session_state["nav_page"] = selected_page

    st.divider()
    st.markdown("### Active Pet Switcher")
    pets = profile_manager.list_pets()
    if pets:
        active_pet = profile_manager.get_active_pet()
        pet_options = {f"{species_badge_emoji(p.animal_type)} {p.name} ({p.animal_type})": p.id for p in pets}
        labels = list(pet_options.keys())
        current_idx = 0
        if active_pet:
            for i, lbl in enumerate(labels):
                if pet_options[lbl] == active_pet.id:
                    current_idx = i
                    break
        chosen_lbl = st.selectbox("Select Pet", labels, index=current_idx, label_visibility="collapsed")
        chosen_id = pet_options[chosen_lbl]
        if active_pet is None or active_pet.id != chosen_id:
            profile_manager.set_active_pet(chosen_id)
            st.rerun()
        cur = profile_manager.get_active_pet()
        if cur:
            st.caption(f"Breed: {cur.breed or 'Not set'} | Age: {cur.age or 'Not set'}")
    else:
        st.info("No pets saved yet. Add one in 'My Pets' or in Chat!")

    st.divider()
    st.caption("Academic Note: Educational assistant only — always consult a licensed vet for medical care.")

page = st.session_state["nav_page"]
if page == "Home Dashboard":
    render_dashboard(profile_manager, session_manager)
elif page == "Chat with Pet Assistant":
    render_chat(dialogue_manager, profile_manager, session_manager)
elif page == "My Pets":
    render_pet_profiles(profile_manager)
elif page == "Pet Care Knowledge Base":
    render_knowledge_base()
elif page == "Conversation History":
    render_history(session_manager)
elif page == "About Project":
    render_about()
