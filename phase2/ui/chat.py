"""Chat interface view for Phase 2 AI Pet Care Assistant."""

from __future__ import annotations

import html
from typing import Any, Dict, List

import streamlit as st

from chatbot.dialogue_manager import DialogueManager
from chatbot.session_manager import SessionManager
from pet_profiles.profile_manager import ProfileManager
from ui.components import render_active_pet_card, render_hero_banner


def _process_user_input(
    user_text: str,
    dialogue_manager: DialogueManager,
    session_manager: SessionManager,
) -> None:
    """Send user text to DialogueManager and auto-persist session."""
    if not user_text.strip():
        return
    resp = dialogue_manager.handle_message(user_text.strip())
    st.session_state["last_followups"] = resp.follow_up_questions
    active = dialogue_manager.profile_manager.get_active_pet()
    saved = session_manager.save_conversation(
        messages=dialogue_manager.conversation_history,
        pet_name=active.name if active else "General",
        session_id=st.session_state.get("current_session_id"),
    )
    if saved:
        st.session_state["current_session_id"] = saved["id"]


def _render_explanation_box(exp: Dict[str, Any]) -> None:
    """Render structured explainable-AI breakdown inside an expander."""
    with st.expander("🔍 Explanation & Reasoning Trace", expanded=False):
        st.markdown(f"**Detected Intent:** `{exp.get('intent_label', '')}` (`{exp.get('detected_intent', '')}`)")
        st.markdown(f"**Engine Mode:** `{exp.get('engine_mode', '')}`")

        pet_info = exp.get("pet_info") or {}
        if pet_info:
            info_text = " | ".join(f"**{k}:** {v}" for k, v in pet_info.items() if v != "Not specified")
            st.markdown(f"**Relevant Pet Info:** {info_text}")

        facts = exp.get("facts_used") or []
        if facts:
            st.markdown("**Facts Used:** " + ", ".join(f"`{f}`" for f in facts))

        rules = exp.get("rules_activated") or []
        if rules:
            st.markdown("**Rule IDs Activated:**")
            for r in rules:
                st.markdown(
                    f"- **{r['rule_id']}** (*{r['category']}*): `{r['conclusion']}` — {r['explanation']}"
                )

        subs = exp.get("substitutions") or {}
        if subs:
            st.markdown("**Variable Substitutions:** " + ", ".join(f"`{k} = {v}`" for k, v in subs.items()))

        steps = exp.get("reasoning_steps") or []
        if steps:
            st.markdown("**Reasoning Steps:**")
            for s in steps:
                st.markdown(f"- {s}")

        if exp.get("final_conclusion"):
            st.markdown(f"**Final Conclusion:** {exp['final_conclusion']}")


def render_chat(
    dialogue_manager: DialogueManager,
    profile_manager: ProfileManager,
    session_manager: SessionManager,
) -> None:
    """Render the Chat with Pet Assistant page."""
    render_hero_banner(
        "Chat with Pet Assistant",
        "Ask about nutrition, exercise, grooming, vaccinations, hygiene, behaviour, or ask 'Why?' to inspect rule reasoning.",
    )

    # Consume any prefilled prompt from dashboard quick-category buttons
    prefill = st.session_state.pop("prefill_prompt", None)
    if prefill:
        _process_user_input(prefill, dialogue_manager, session_manager)

    top_left, top_right = st.columns([2.2, 1])
    with top_left:
        render_active_pet_card(profile_manager.get_active_pet())
    with top_right:
        show_explanations = st.toggle(
            "Show Rule Explanations",
            value=st.session_state.get("show_explanations", True),
            key="show_explanations",
        )
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🗑️ Clear Chat", use_container_width=True):
                dialogue_manager.reset_conversation()
                st.session_state["current_session_id"] = None
                st.session_state["last_followups"] = []
                st.rerun()
        with col_b:
            if st.button("💾 Save Chat", use_container_width=True):
                active = profile_manager.get_active_pet()
                saved = session_manager.save_conversation(
                    messages=dialogue_manager.conversation_history,
                    pet_name=active.name if active else "General",
                    session_id=st.session_state.get("current_session_id"),
                )
                if saved:
                    st.session_state["current_session_id"] = saved["id"]
                    st.toast("Conversation saved locally!", icon="✅")
                else:
                    st.toast("Start a conversation before saving.", icon="ℹ️")

    # Chat message history
    history: List[Dict[str, Any]] = dialogue_manager.conversation_history
    if not history:
        st.markdown(
            """
            <div class="soft-card-lavender">
                <b>Welcome!</b> Try saying:<br/>
                • <i>"My dog's name is Bruno."</i><br/>
                • <i>"My cat is 2 years old."</i><br/>
                • <i>"What should I feed my dog?"</i><br/>
                • <i>"Why?"</i> (after receiving an answer)
            </div>
            """,
            unsafe_allow_html=True,
        )

    for msg in history:
        role = msg.get("role", "assistant")
        content = msg.get("content", "")
        if role == "user":
            st.markdown(
                f"""
                <div class="chat-row-user">
                    <div class="chat-bubble-user">
                        <div class="chat-sender" style="color:#2B5986;">You</div>
                        {html.escape(content)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            intent_tag = msg.get("intent", "")
            badge_html = (
                f'<span class="pill pill-lavender" style="font-size:0.7rem;">{html.escape(intent_tag)}</span>'
                if intent_tag
                else ""
            )
            formatted_body = html.escape(content).replace("\n", "<br/>")
            st.markdown(
                f"""
                <div class="chat-row-bot">
                    <div class="chat-bubble-bot">
                        <div class="chat-sender">🐾 AI Pet Care Assistant &nbsp; {badge_html}</div>
                        <div>{formatted_body}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if show_explanations and msg.get("explanation"):
                _render_explanation_box(msg["explanation"])

    # Suggested / follow-up questions
    active_pet = profile_manager.get_active_pet()
    suggestions = st.session_state.get("last_followups") or (
        [
            f"What food is suitable for {active_pet.name}?",
            f"How much exercise does {active_pet.name} need?",
            f"What grooming routine fits {active_pet.name}?",
            "Why did you recommend this?",
        ]
        if active_pet
        else [
            "My dog's name is Bruno",
            "My cat is 2 years old",
            "What should I feed my dog?",
            "What foods are toxic to dogs?",
        ]
    )

    st.markdown("**Suggested Questions:**")
    sug_cols = st.columns(len(suggestions))
    for i, suggestion in enumerate(suggestions):
        with sug_cols[i]:
            if st.button(suggestion, key=f"sug_btn_{i}_{len(history)}", use_container_width=True):
                _process_user_input(suggestion, dialogue_manager, session_manager)
                st.rerun()

    # Input bar with explicit Send button
    with st.form("chat_input_form", clear_on_submit=True):
        in_col, btn_col = st.columns([5, 1])
        with in_col:
            user_text = st.text_input(
                "Message",
                placeholder="Ask about food, exercise, grooming, vaccines, or tell me about your pet...",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("Send 🐾", use_container_width=True, type="primary")
        if submitted and user_text.strip():
            _process_user_input(user_text, dialogue_manager, session_manager)
            st.rerun()
