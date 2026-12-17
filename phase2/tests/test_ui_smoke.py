"""Streamlit UI smoke test ensuring all 6 pages render without runtime errors."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_streamlit_app_renders_all_pages():
    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=15)
    at.run()
    assert not at.exception

    pages = [
        "Home Dashboard",
        "Chat with Pet Assistant",
        "My Pets",
        "Pet Care Knowledge Base",
        "Conversation History",
        "About Project",
    ]
    for page_name in pages:
        at.sidebar.radio[0].set_value(page_name).run()
        assert not at.exception, f"Streamlit exception on page: {page_name}"
