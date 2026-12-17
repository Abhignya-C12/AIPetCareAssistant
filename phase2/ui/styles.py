"""Pastel blue, soft lavender, cream, and white custom CSS theme for Streamlit."""

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
    --bg-cream: #FFFDF7;
    --bg-card: #FFFFFF;
    --pastel-blue: #E6F0FA;
    --pastel-blue-strong: #C9DFF6;
    --pastel-lavender: #EFEAF8;
    --pastel-lavender-strong: #DCD2F5;
    --accent-blue: #3B6FA0;
    --accent-lavender: #6B5B95;
    --text-dark: #253042;
    --text-muted: #5A677B;
    --border-soft: #E5E9F2;
    --shadow-soft: 0 8px 24px rgba(59, 111, 160, 0.08);
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Nunito', sans-serif;
    color: var(--text-dark);
}

.stApp {
    background: linear-gradient(145deg, #FFFDF7 0%, #F2F7FD 48%, #F4EFFB 100%);
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EAF2FC 0%, #F0EBF9 60%, #FFFDF7 100%);
    border-right: 1px solid var(--border-soft);
}

/* Hero Banner */
.pet-hero {
    background: linear-gradient(125deg, #E3EFFB 0%, #ECE7FA 55%, #FFFDF7 100%);
    border: 1px solid rgba(107, 91, 149, 0.16);
    border-radius: 22px;
    padding: 1.75rem 2rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
}

.pet-hero h1 {
    font-family: 'Nunito', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    margin: 0 0 0.35rem 0;
    color: #24344D;
}

.pet-hero p {
    margin: 0;
    color: var(--text-muted);
    font-size: 0.98rem;
    line-height: 1.55;
}

/* Generic rounded cards */
.soft-card {
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid var(--border-soft);
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1rem;
}

.soft-card-lavender {
    background: linear-gradient(135deg, #F5F1FC 0%, #FFFFFF 100%);
    border: 1px solid #E1D8F6;
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1rem;
}

.soft-card-blue {
    background: linear-gradient(135deg, #EBF4FD 0%, #FFFFFF 100%);
    border: 1px solid #D3E4F7;
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1rem;
}

.soft-card-cream {
    background: linear-gradient(135deg, #FFFDF5 0%, #FAF5E8 100%);
    border: 1px solid #EFE4CA;
    border-radius: 18px;
    padding: 1.15rem 1.3rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1rem;
}

/* Metric KPI cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid var(--border-soft);
    border-radius: 16px;
    padding: 1rem 1.15rem;
    box-shadow: 0 4px 14px rgba(59, 111, 160, 0.06);
    text-align: left;
}
.kpi-label {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.25rem;
}
.kpi-value {
    font-family: 'Nunito', sans-serif;
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--accent-blue);
}

/* Badges & pills */
.pill {
    display: inline-block;
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-right: 0.35rem;
    margin-bottom: 0.25rem;
}
.pill-blue { background: #E3EFFB; color: #2B5986; }
.pill-lavender { background: #ECE5FA; color: #56428A; }
.pill-cream { background: #FBF3DF; color: #7C5C24; }
.pill-green { background: #E4F6EC; color: #216E45; }
.pill-alert { background: #FDE8E8; color: #9B2C2C; }

/* Chat Bubbles */
.chat-row-user {
    display: flex;
    justify-content: flex-end;
    margin: 0.55rem 0;
}
.chat-bubble-user {
    max-width: 78%;
    background: linear-gradient(135deg, #DDEBFB 0%, #E7DFFB 100%);
    color: #203044;
    border: 1px solid #C9DCF4;
    border-radius: 18px 18px 4px 18px;
    padding: 0.85rem 1.1rem;
    box-shadow: 0 4px 12px rgba(59, 111, 160, 0.08);
    line-height: 1.5;
}

.chat-row-bot {
    display: flex;
    justify-content: flex-start;
    margin: 0.55rem 0;
}
.chat-bubble-bot {
    max-width: 84%;
    background: #FFFFFF;
    color: #253042;
    border: 1px solid #E4E8F2;
    border-left: 4px solid #8E7CC3;
    border-radius: 18px 18px 18px 4px;
    padding: 0.9rem 1.15rem;
    box-shadow: 0 4px 14px rgba(107, 91, 149, 0.07);
    line-height: 1.55;
}

.chat-sender {
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--accent-lavender);
    margin-bottom: 0.3rem;
    letter-spacing: 0.02em;
}

/* Buttons */
.stButton > button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    border: 1px solid #D4DFEF !important;
    transition: all 0.18s ease !important;
}
.stButton > button:hover {
    border-color: #8E7CC3 !important;
    box-shadow: 0 4px 12px rgba(107, 91, 149, 0.14) !important;
}
</style>
"""


def inject_custom_styles() -> None:
    """Inject custom pastel CSS styling into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
