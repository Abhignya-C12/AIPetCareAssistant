"""Unit tests for Knowledge Base, Pet Profile Manager, and Offline Integrity."""

import ast
from pathlib import Path

from knowledge_base.facts import facts_from_pet_profile, load_base_facts
from knowledge_base.rules import get_categories, load_rules
from pet_profiles.profile_manager import PetProfile, ProfileManager


def test_knowledge_base_categories_and_rule_count():
    categories = get_categories()
    rules = load_rules()
    facts = load_base_facts()

    assert len(categories) == 14
    assert len(rules) >= 20
    assert len(facts) >= 10
    assert all(r.rule_id.startswith("R") for r in rules)
    assert all(r.conditions and r.conclusion and r.explanation for r in rules)


def test_profile_manager_crud_and_persistence(tmp_path):
    store = tmp_path / "pets.json"
    pm = ProfileManager(storage_path=store)

    bruno = pm.add_pet(
        name="Bruno",
        animal_type="Dog",
        breed="Golden Retriever",
        age="3 years",
        weight="28 kg",
        gender="Male",
        activity_level="High",
        allergies="Chicken",
    )
    milo = pm.add_pet(
        name="Milo",
        animal_type="Cat",
        breed="Shorthair",
        age="2 years",
        weight="4.5 kg",
    )

    assert pm.count() == 2
    assert pm.get_active_pet().id == milo.id

    pm.set_active_pet(bruno.id)
    assert pm.get_active_pet().name == "Bruno"

    pm.set_active_pet(milo.id)
    assert pm.get_active_pet().name == "Milo"

    pm.update_pet(milo.id, weight="5 kg")
    assert pm.get_pet(milo.id).weight == "5 kg"

    # Reload from JSON
    pm_reloaded = ProfileManager(storage_path=store)
    assert pm_reloaded.count() == 2
    assert pm_reloaded.get_active_pet().name == "Milo"
    assert pm_reloaded.get_pet_by_name("Bruno").allergies == "Chicken"

    assert pm_reloaded.delete_pet(milo.id) is True
    assert pm_reloaded.count() == 1


def test_facts_from_pet_profile():
    pet = PetProfile(
        name="Bruno",
        animal_type="Dog",
        age="3 years",
        activity_level="High",
        allergies="Chicken",
    )
    facts = [str(f) for f in facts_from_pet_profile(pet)]
    assert "pet_type(Bruno, Dog)" in facts
    assert "life_stage(Bruno, Adult)" in facts
    assert "activity_level(Bruno, High)" in facts
    assert "has_allergy_flag(Bruno, Yes)" in facts


def test_offline_no_external_llm_imports():
    phase2_root = Path(__file__).resolve().parent.parent
    forbidden_modules = {
        "openai",
        "google.genai",
        "google.generativeai",
        "anthropic",
        "groq",
        "rasa",
        "dialogflow",
        "chatterbot",
        "transformers",
        "llama_cpp",
        "ollama",
    }
    for py_file in phase2_root.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    for mod in forbidden_modules:
                        assert not alias.name.startswith(mod), f"Forbidden import {alias.name!r} in {py_file}"
            elif isinstance(node, ast.ImportFrom) and node.module:
                for mod in forbidden_modules:
                    assert not node.module.startswith(mod), f"Forbidden import {node.module!r} in {py_file}"

    reqs = (phase2_root / "requirements.txt").read_text(encoding="utf-8").lower()
    for mod in forbidden_modules:
        assert mod.replace(".", "-") not in reqs and mod not in reqs
