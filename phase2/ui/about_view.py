"""About Project view explaining architecture, offline AI design, and academic details."""

from __future__ import annotations

import streamlit as st

from ui.components import render_hero_banner


def render_about() -> None:
    """Render the About Project informational page."""
    render_hero_banner(
        "About AI Pet Care Assistant — Phase 2",
        "An offline, explainable, rule-based Artificial Intelligence project built with Python and Streamlit.",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            <div class="soft-card-blue">
                <h3>🎯 Project Objective & Problem Statement</h3>
                <p style="font-size:0.93rem;line-height:1.6;">
                    Pet owners often receive generic advice that ignores their pet's species, age,
                    weight, allergies, and activity level. This project solves that by combining a
                    <b>Personalized Pet Profile System</b> with a <b>Rule-Based Inference Engine</b>
                    that delivers tailored, explainable guidance—completely offline without relying on
                    cloud LLMs or external AI APIs.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="soft-card-lavender">
                <h3>🛠️ Technologies Used</h3>
                <ul style="font-size:0.93rem;line-height:1.6;">
                    <li><b>Python 3:</b> Core logic, data models, regex NLP, and inference architecture.</li>
                    <li><b>Regular Expressions (<code>re</code>):</b> 21-intent classification &amp; entity extraction.</li>
                    <li><b>Symbolic Logic:</b> Structured predicates, Horn-style rules, unification, forward &amp; backward chaining.</li>
                    <li><b>JSON Storage:</b> Local persistence for pet profiles, rules/facts, and chat history.</li>
                    <li><b>Streamlit:</b> Interactive pastel-themed web interface.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="soft-card">
                <h3>🧠 Rule-Based Architecture</h3>
                <ol style="font-size:0.93rem;line-height:1.6;">
                    <li><b>Safety Guard:</b> Screens for life-threatening symptoms or medication/diagnosis requests.</li>
                    <li><b>Intent Recognizer:</b> Classifies input across 21 intents and extracts pet attributes.</li>
                    <li><b>Pet Profile Facts:</b> Converts stored pet traits into ground logical predicates.</li>
                    <li><b>Inference Engine:</b> Runs <code>unify()</code>, <code>forward_chain()</code>, and <code>backward_chain()</code>.</li>
                    <li><b>Dialogue &amp; Follow-Up Manager:</b> Asks only for missing required info and answers <i>"Why?"</i> questions.</li>
                    <li><b>Explanation System:</b> Surfaces facts, rules, substitutions, and reasoning trace.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="soft-card-cream">
                <h3>🔒 100% Offline &amp; Safe</h3>
                <p style="font-size:0.93rem;line-height:1.6;">
                    Zero external LLM APIs (no OpenAI, Gemini, Claude, or Groq) and zero cloud trackers.
                    Every recommendation comes strictly from verified rules in <code>knowledge_data.json</code>
                    with clear educational disclaimers and veterinary emergency referrals.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
