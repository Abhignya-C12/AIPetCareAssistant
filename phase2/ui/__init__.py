"""Streamlit UI package for Phase 2 AI Pet Care Assistant."""

from .about_view import render_about
from .chat import render_chat
from .dashboard import render_dashboard
from .history_view import render_history
from .knowledge_view import render_knowledge_base
from .pet_profiles import render_pet_profiles
from .styles import inject_custom_styles

__all__ = [
    "inject_custom_styles",
    "render_about",
    "render_chat",
    "render_dashboard",
    "render_history",
    "render_knowledge_base",
    "render_pet_profiles",
]
