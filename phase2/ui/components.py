"""Reusable UI components, SVG pet illustrations, and paw-print accents."""

from __future__ import annotations

import html
from typing import Optional

import streamlit as st

from pet_profiles.profile_manager import PetProfile

PAW_SVG = """
<svg width="22" height="22" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;margin-right:6px;">
  <ellipse cx="32" cy="42" rx="14" ry="12" fill="#7D6BB3"/>
  <circle cx="16" cy="24" r="6" fill="#6395C9"/>
  <circle cx="27" cy="16" r="6" fill="#6395C9"/>
  <circle cx="39" cy="16" r="6" fill="#6395C9"/>
  <circle cx="49" cy="24" r="6" fill="#6395C9"/>
</svg>
"""

HERO_PET_SVG = """
<svg width="118" height="104" viewBox="0 0 140 120" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="70" cy="60" r="52" fill="#FFFFFF" fill-opacity="0.85" stroke="#D3E2F4" stroke-width="2"/>
  <path d="M36 48C30 34 38 22 48 30L56 38C60 36 80 36 84 38L92 30C102 22 110 34 104 48C108 55 108 69 102 78C95 88 84 93 70 93C56 93 45 88 38 78C32 69 32 55 36 48Z" fill="#CFE2F7"/>
  <ellipse cx="70" cy="70" rx="22" ry="16" fill="#FFFDF7"/>
  <circle cx="56" cy="57" r="4.5" fill="#2B3D54"/>
  <circle cx="84" cy="57" r="4.5" fill="#2B3D54"/>
  <ellipse cx="70" cy="67" rx="5.5" ry="4" fill="#6B5B95"/>
  <path d="M64 75C67 79 73 79 76 75" stroke="#6B5B95" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="108" cy="24" r="7" fill="#E6DDF8"/>
  <circle cx="28" cy="90" r="5" fill="#D5E7FA"/>
</svg>
"""


def species_badge_emoji(animal_type: str) -> str:
    """Return a clean visual icon for a pet species."""
    mapping = {
        "Dog": "🐶",
        "Cat": "🐱",
        "Rabbit": "🐰",
        "Bird": "🦜",
        "Other": "🐾",
    }
    return mapping.get(animal_type, "🐾")


def render_hero_banner(title: str, subtitle: str) -> None:
    """Render a pastel rounded hero header with custom SVG pet illustration."""
    st.markdown(
        f"""
        <div class="pet-hero">
            <div>
                <h1>{PAW_SVG}{html.escape(title)}</h1>
                <p>{html.escape(subtitle)}</p>
            </div>
            <div>{HERO_PET_SVG}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_active_pet_card(pet: Optional[PetProfile]) -> None:
    """Render a summary card for the currently selected pet profile."""
    if pet is None:
        st.markdown(
            """
            <div class="soft-card-cream">
                <strong>No Active Pet Selected</strong><br/>
                <span style="color:#5A677B;font-size:0.92rem;">
                    Create a pet profile in <b>My Pets</b> or tell the assistant in Chat
                    (for example: <i>"My dog's name is Bruno"</i>) to personalize recommendations.
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    icon = species_badge_emoji(pet.animal_type)
    pills = [
        f'<span class="pill pill-blue">{html.escape(pet.animal_type)}</span>',
        f'<span class="pill pill-lavender">{html.escape(pet.breed or "Breed not set")}</span>',
    ]
    if pet.age:
        pills.append(f'<span class="pill pill-cream">{html.escape(pet.age)} ({html.escape(pet.life_stage())})</span>')
    if pet.weight:
        pills.append(f'<span class="pill pill-green">{html.escape(pet.weight)}</span>')
    if pet.activity_level:
        pills.append(f'<span class="pill pill-blue">Activity: {html.escape(pet.activity_level)}</span>')

    allergy_html = (
        f'<div style="margin-top:0.45rem;font-size:0.88rem;color:#8E3B46;"><b>Allergies:</b> {html.escape(pet.allergies)}</div>'
        if pet.has_allergy()
        else ""
    )

    st.markdown(
        f"""
        <div class="soft-card-blue" style="color:#1E293B;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45rem;">
                <span style="font-size:1.18rem;font-weight:800;color:#1E293B;">{icon} {html.escape(pet.name)}</span>
                <span class="pill pill-green">Active Profile</span>
            </div>
            <div>{"".join(pills)}</div>
            {allergy_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
