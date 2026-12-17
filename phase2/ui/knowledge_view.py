"""Pet Care Knowledge Base explorer view."""

from __future__ import annotations

import html
import streamlit as st

from knowledge_base.facts import load_base_facts
from knowledge_base.rules import get_categories, load_rules
from ui.components import render_hero_banner


def render_knowledge_base() -> None:
    """Render the Pet Care Knowledge Base inspection page."""
    render_hero_banner(
        "Pet Care Knowledge Base",
        "Browse structured domain categories, logical facts, rule identifiers (R1–R30), conditions, and explanations.",
    )

    categories = get_categories()
    rules = load_rules()
    facts = load_base_facts()

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Categories</div><div class="kpi-value">{len(categories)}</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Logical Rules</div><div class="kpi-value">{len(rules)}</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Base Domain Facts</div><div class="kpi-value">{len(facts)}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    f_col1, f_col2 = st.columns([1.2, 2])
    with f_col1:
        selected_cat = st.selectbox("Filter by Category", ["All Categories", *categories])
    with f_col2:
        search_q = st.text_input("Search rules or facts", placeholder="e.g., puppy, chocolate, R2, vaccine")

    filtered_rules = rules
    if selected_cat != "All Categories":
        filtered_rules = [r for r in filtered_rules if r.category == selected_cat]
    if search_q.strip():
        q = search_q.strip().lower()
        filtered_rules = [
            r
            for r in filtered_rules
            if q in r.rule_id.lower()
            or q in r.category.lower()
            or q in r.explanation.lower()
            or q in str(r.conclusion).lower()
            or any(q in str(c).lower() for c in r.conditions)
        ]

    tab_rules, tab_facts = st.tabs([f"📜 Logical Rules ({len(filtered_rules)})", f"📌 Base Facts ({len(facts)})"])

    with tab_rules:
        for rule in filtered_rules:
            conds = " AND ".join(f"<code>{html.escape(str(c))}</code>" for c in rule.conditions)
            conc = f"<code>{html.escape(str(rule.conclusion))}</code>"
            st.markdown(
                f"""
                <div class="soft-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem;">
                        <span style="font-weight:800;font-size:1.05rem;color:#3B6FA0;">Rule {html.escape(rule.rule_id)}</span>
                        <span class="pill pill-lavender">{html.escape(rule.category)}</span>
                    </div>
                    <div style="font-size:0.9rem;margin-bottom:0.35rem;">
                        <b>IF:</b> {conds}<br/>
                        <b>THEN:</b> {conc}
                    </div>
                    <div style="font-size:0.9rem;color:#475569;">
                        <b>Explanation:</b> {html.escape(rule.explanation)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_facts:
        for fact in facts:
            if search_q.strip() and search_q.strip().lower() not in str(fact).lower():
                continue
            st.markdown(
                f'<div class="soft-card" style="padding:0.75rem 1rem;"><code>{html.escape(str(fact))}</code></div>',
                unsafe_allow_html=True,
            )
