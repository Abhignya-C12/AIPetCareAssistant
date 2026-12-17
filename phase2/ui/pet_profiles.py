"""Pet Profile Management UI (CRUD + Switcher) for Phase 2."""

from __future__ import annotations

import html
import streamlit as st

from pet_profiles.profile_manager import (
    SUPPORTED_ACTIVITY_LEVELS,
    SUPPORTED_ANIMAL_TYPES,
    SUPPORTED_GENDERS,
    ProfileManager,
)
from ui.components import render_hero_banner, species_badge_emoji


def render_pet_profiles(profile_manager: ProfileManager) -> None:
    """Render the My Pets profile management page."""
    render_hero_banner(
        "My Pets",
        "Create, edit, switch, and store personalized profiles for all your companions locally in JSON.",
    )

    pets = profile_manager.list_pets()
    active_pet = profile_manager.get_active_pet()

    header_left, header_right = st.columns([3, 1.3])
    with header_left:
        st.subheader(f"Saved Pet Profiles ({len(pets)})")
    with header_right:
        if st.button("✨ Load Demo Pets (Bruno & Milo)", use_container_width=True):
            added = profile_manager.load_demo_pets()
            if added:
                st.success(f"Added {len(added)} sample pet profile(s)!")
            else:
                st.info("Sample demo pets are already loaded.")
            st.rerun()

    if not pets:
        st.markdown(
            """
            <div class="soft-card-cream">
                <b>No pets saved yet.</b> Use the <b>Add New Pet Profile</b> form below,
                click <b>Load Demo Pets</b> to try sample profiles, or introduce your pet in Chat!
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        cols = st.columns(2)
        for idx, pet in enumerate(pets):
            is_active = active_pet is not None and active_pet.id == pet.id
            icon = species_badge_emoji(pet.animal_type)
            with cols[idx % 2]:
                card_cls = "soft-card-blue" if is_active else "soft-card"
                badge = '<span class="pill pill-green">Active Pet</span>' if is_active else ""
                st.markdown(
                    f"""
                    <div class="{card_cls}" style="color:#1E293B;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-size:1.15rem;font-weight:800;color:#1E293B;">{icon} {html.escape(pet.name)}</span>
                            {badge}
                        </div>
                        <div style="margin:0.4rem 0;">
                            <span class="pill pill-blue">{html.escape(pet.animal_type)}</span>
                            <span class="pill pill-lavender">{html.escape(pet.breed or 'Breed not set')}</span>
                            <span class="pill pill-cream">{html.escape(pet.age or 'Age not set')} ({html.escape(pet.life_stage())})</span>
                        </div>
                        <div style="font-size:0.88rem;color:#475569;line-height:1.5;">
                            <b>Weight:</b> {html.escape(pet.weight or 'Not set')} &nbsp;|&nbsp;
                            <b>Gender:</b> {html.escape(pet.gender or 'Not set')} &nbsp;|&nbsp;
                            <b>Activity:</b> {html.escape(pet.activity_level or 'Not set')}<br/>
                            <b>Food Prefs:</b> {html.escape(pet.food_preferences or 'Not set')}<br/>
                            <b>Allergies:</b> {html.escape(pet.allergies or 'None')}<br/>
                            <b>Health:</b> {html.escape(pet.health_conditions or 'None')}<br/>
                            <b>Vaccinations:</b> {html.escape(pet.vaccination_info or 'Not set')}<br/>
                            <b>Routine:</b> {html.escape(pet.daily_routine or 'Not set')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if not is_active:
                        if st.button(f"Switch to {pet.name}", key=f"switch_{pet.id}", use_container_width=True):
                            profile_manager.set_active_pet(pet.id)
                            st.rerun()
                    else:
                        st.button("✅ Currently Active", key=f"active_{pet.id}", disabled=True, use_container_width=True)
                with b2:
                    if st.button(f"🗑️ Delete {pet.name}", key=f"del_{pet.id}", use_container_width=True):
                        profile_manager.delete_pet(pet.id)
                        st.rerun()

                with st.expander(f"✏️ Edit {pet.name}", expanded=False):
                    with st.form(f"edit_form_{pet.id}"):
                        ec1, ec2 = st.columns(2)
                        with ec1:
                            e_name = st.text_input("Pet Name*", value=pet.name)
                            e_type = st.selectbox(
                                "Animal Type",
                                SUPPORTED_ANIMAL_TYPES,
                                index=SUPPORTED_ANIMAL_TYPES.index(pet.animal_type)
                                if pet.animal_type in SUPPORTED_ANIMAL_TYPES
                                else 4,
                            )
                            e_breed = st.text_input("Breed", value=pet.breed)
                            e_age = st.text_input("Age", value=pet.age)
                            e_dob = st.text_input("Date of Birth (Optional)", value=pet.date_of_birth)
                            e_weight = st.text_input("Weight", value=pet.weight)
                            e_gender = st.selectbox(
                                "Gender",
                                ("", *SUPPORTED_GENDERS),
                                index=("", *SUPPORTED_GENDERS).index(pet.gender)
                                if pet.gender in SUPPORTED_GENDERS
                                else 0,
                            )
                        with ec2:
                            e_act = st.selectbox(
                                "Activity Level",
                                ("", *SUPPORTED_ACTIVITY_LEVELS),
                                index=("", *SUPPORTED_ACTIVITY_LEVELS).index(pet.activity_level)
                                if pet.activity_level in SUPPORTED_ACTIVITY_LEVELS
                                else 0,
                            )
                            e_food = st.text_input("Food Preferences", value=pet.food_preferences)
                            e_allergy = st.text_input("Allergies", value=pet.allergies)
                            e_health = st.text_input("Existing Health Conditions", value=pet.health_conditions)
                            e_vax = st.text_input("Vaccination Information", value=pet.vaccination_info)
                            e_routine = st.text_input("Daily Routine", value=pet.daily_routine)
                            e_notes = st.text_area("Additional Notes", value=pet.notes, height=68)

                        if st.form_submit_button("Save Changes", type="primary"):
                            if not e_name.strip():
                                st.error("Pet name cannot be empty.")
                            else:
                                profile_manager.update_pet(
                                    pet.id,
                                    name=e_name,
                                    animal_type=e_type,
                                    breed=e_breed,
                                    age=e_age,
                                    date_of_birth=e_dob,
                                    weight=e_weight,
                                    gender=e_gender,
                                    activity_level=e_act,
                                    food_preferences=e_food,
                                    allergies=e_allergy,
                                    health_conditions=e_health,
                                    vaccination_info=e_vax,
                                    daily_routine=e_routine,
                                    notes=e_notes,
                                )
                                st.success(f"Updated {e_name}'s profile!")
                                st.rerun()

    st.divider()
    st.subheader("➕ Add New Pet Profile")
    with st.form("add_pet_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Pet Name*", placeholder="e.g., Bruno")
            animal_type = st.selectbox("Animal Type*", SUPPORTED_ANIMAL_TYPES)
            breed = st.text_input("Breed", placeholder="e.g., Golden Retriever")
            age = st.text_input("Age", placeholder="e.g., 3 years or 8 months")
            dob = st.text_input("Date of Birth (Optional)", placeholder="e.g., 2023-05-14")
            weight = st.text_input("Weight", placeholder="e.g., 20 kg")
            gender = st.selectbox("Gender", ("", *SUPPORTED_GENDERS))
        with c2:
            activity = st.selectbox("Activity Level", ("", *SUPPORTED_ACTIVITY_LEVELS))
            food_pref = st.text_input("Food Preferences", placeholder="e.g., Salmon kibble, wet food")
            allergies = st.text_input("Allergies", placeholder="e.g., Chicken, grains, or None")
            health = st.text_input("Existing Health Conditions", placeholder="e.g., Mild arthritis or None")
            vax = st.text_input("Vaccination Information", placeholder="e.g., Rabies and DHPP up to date")
            routine = st.text_input("Daily Routine", placeholder="e.g., Morning walk + evening play")
            notes = st.text_area("Additional Notes", placeholder="Any special habits or care instructions", height=68)

        set_active = st.checkbox("Set as active pet immediately", value=True)
        if st.form_submit_button("Create Pet Profile", type="primary"):
            if not name.strip():
                st.error("Please enter a pet name.")
            else:
                created = profile_manager.add_pet(
                    name=name,
                    animal_type=animal_type,
                    breed=breed,
                    age=age,
                    date_of_birth=dob,
                    weight=weight,
                    gender=gender,
                    activity_level=activity,
                    food_preferences=food_pref,
                    allergies=allergies,
                    health_conditions=health,
                    vaccination_info=vax,
                    daily_routine=routine,
                    notes=notes,
                    set_active=set_active,
                )
                st.success(f"Created profile for {created.name}!")
                st.rerun()
