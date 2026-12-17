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
    --accent-blue: #2E5F93;
    --accent-lavender: #57458D;
    --text-dark: #1E293B;
    --text-muted: #475569;
    --border-soft: #DCE4F0;
    --shadow-soft: 0 8px 24px rgba(46, 95, 147, 0.08);
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Nunito', sans-serif;
    color: var(--text-dark) !important;
}

.stApp {
    background: linear-gradient(145deg, #FFFDF7 0%, #F2F7FD 48%, #F4EFFB 100%) !important;
    color: var(--text-dark) !important;
}

/* Top Streamlit header bar */
header[data-testid="stHeader"] {
    background: rgba(255, 253, 247, 0.9) !important;
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border-soft);
}
header[data-testid="stHeader"] * {
    color: var(--text-dark) !important;
}

/* Ensure all native markdown headings, paragraphs, labels, and captions stay high-contrast */
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stMarkdown, .stMarkdown p, .stMarkdown li,
[data-testid="stCaptionContainer"], label {
    color: var(--text-dark) !important;
}
[data-testid="stCaptionContainer"] {
    color: var(--text-muted) !important;
}

/* Sidebar styling and text contrast */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EAF2FC 0%, #EFEAF9 60%, #FFFDF7 100%) !important;
    border-right: 1px solid var(--border-soft);
    color: var(--text-dark) !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div[role="radiogroup"] label,
section[data-testid="stSidebar"] div[role="radiogroup"] p {
    color: var(--text-dark) !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: var(--text-muted) !important;
}

/* Selectbox, text inputs, text areas, and expanders */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div {
    background-color: #FFFFFF !important;
    color: var(--text-dark) !important;
    border: 1px solid #CFD9E8 !important;
    border-radius: 12px !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] input,
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea {
    color: var(--text-dark) !important;
    -webkit-text-fill-color: var(--text-dark) !important;
}
ul[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
    color: var(--text-dark) !important;
}
ul[data-baseweb="menu"] li {
    color: var(--text-dark) !important;
}

/* Expanders & Tabs */
details[data-testid="stExpander"] {
    background-color: rgba(255, 255, 255, 0.94) !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 14px !important;
}
details[data-testid="stExpander"] summary,
details[data-testid="stExpander"] summary p {
    color: var(--text-dark) !important;
    font-weight: 600 !important;
}
button[data-baseweb="tab"] {
    color: var(--text-muted) !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent-lavender) !important;
    font-weight: 700 !important;
}

/* Hero Banner */
.pet-hero {
    background: linear-gradient(125deg, #E3EFFB 0%, #ECE7FA 55%, #FFFDF7 100%);
    border: 1px solid rgba(87, 69, 141, 0.18);
    border-radius: 22px;
    padding: 1.75rem 2rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    color: var(--text-dark);
}

.pet-hero h1 {
    font-family: 'Nunito', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    margin: 0 0 0.35rem 0;
    color: #1E2D44 !important;
}

.pet-hero p {
    margin: 0;
    color: #475569 !important;
    font-size: 0.98rem;
    line-height: 1.55;
}

/* Generic rounded cards */
.soft-card, .soft-card-lavender, .soft-card-blue, .soft-card-cream {
    color: var(--text-dark) !important;
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1rem;
}
.soft-card {
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid var(--border-soft);
}
.soft-card-lavender {
    background: linear-gradient(135deg, #F3EEFC 0%, #FFFFFF 100%);
    border: 1px solid #DFD5F5;
}
.soft-card-blue {
    background: linear-gradient(135deg, #E9F3FC 0%, #FFFFFF 100%);
    border: 1px solid #CFE2F7;
}
.soft-card-cream {
    background: linear-gradient(135deg, #FFFDF5 0%, #FAF3E2 100%);
    border: 1px solid #EDE0C2;
}
.soft-card h3, .soft-card-lavender h3, .soft-card-blue h3, .soft-card-cream h3 {
    color: #1E2D44 !important;
    margin-top: 0;
}

/* Metric KPI cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid var(--border-soft);
    border-radius: 16px;
    padding: 1rem 1.15rem;
    box-shadow: 0 4px 14px rgba(46, 95, 147, 0.06);
    text-align: left;
}
.kpi-label {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: #475569;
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
    padding: 0.24rem 0.7rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-right: 0.35rem;
    margin-bottom: 0.25rem;
}
.pill-blue { background: #DCECFB; color: #1E4976 !important; }
.pill-lavender { background: #EAE2FA; color: #4A3780 !important; }
.pill-cream { background: #F9EED6; color: #6E4F1B !important; }
.pill-green { background: #DCF4E7; color: #195E39 !important; }
.pill-alert { background: #FDE8E8; color: #9B2C2C !important; }

/* Chat Bubbles */
.chat-row-user {
    display: flex;
    justify-content: flex-end;
    margin: 0.55rem 0;
}
.chat-bubble-user {
    max-width: 78%;
    background: linear-gradient(135deg, #DCEBFB 0%, #E7DFFB 100%);
    color: #1E293B !important;
    border: 1px solid #C5DAF3;
    border-radius: 18px 18px 4px 18px;
    padding: 0.85rem 1.1rem;
    box-shadow: 0 4px 12px rgba(46, 95, 147, 0.08);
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
    color: #1E293B !important;
    border: 1px solid #DFE6F2;
    border-left: 4px solid #7C68B8;
    border-radius: 18px 18px 18px 4px;
    padding: 0.9rem 1.15rem;
    box-shadow: 0 4px 14px rgba(87, 69, 141, 0.07);
    line-height: 1.55;
}

.chat-sender {
    font-size: 0.76rem;
    font-weight: 700;
    color: var(--accent-lavender);
    margin-bottom: 0.3rem;
    letter-spacing: 0.02em;
}

/* Buttons (Secondary = clean pastel white with dark text; Primary = soothing lavender-blue) */
.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD8EB !important;
    transition: all 0.18s ease !important;
}
.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #F1F6FD !important;
    border-color: #7C68B8 !important;
    color: #1E293B !important;
    box-shadow: 0 4px 12px rgba(87, 69, 141, 0.14) !important;
}
.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
div[data-testid="stFormSubmitButton"] > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #4B74B5 0%, #6A58A5 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
}
.stButton > button[kind="primary"] *,
div[data-testid="stFormSubmitButton"] > button[kind="primary"] *,
.stButton > button[data-testid="stBaseButton-primary"] *,
div[data-testid="stFormSubmitButton"] > button[data-testid="stBaseButton-primary"] * {
    color: #FFFFFF !important;
}
</style>
"""


def inject_custom_styles() -> None:
    """Inject custom pastel CSS styling into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
