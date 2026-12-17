"""End-to-end dialogue, profile onboarding, follow-up, safety, and explanation tests."""

from chatbot.dialogue_manager import UNSUPPORTED_RESPONSE, DialogueManager
from pet_profiles.profile_manager import ProfileManager


def _make_dm(tmp_path) -> DialogueManager:
    pm = ProfileManager(storage_path=tmp_path / "pets.json")
    return DialogueManager(profile_manager=pm)


def test_greeting_and_goodbye(tmp_path):
    dm = _make_dm(tmp_path)
    r1 = dm.handle_message("Hello!")
    assert r1.intent == "greetings"
    assert "offline" in r1.reply.lower()

    r2 = dm.handle_message("Goodbye")
    assert r2.intent == "goodbye"


def test_conversational_profile_creation_and_food_query(tmp_path):
    dm = _make_dm(tmp_path)

    r1 = dm.handle_message("My dog's name is Bruno.")
    assert "breed" in r1.reply.lower()

    r2 = dm.handle_message("Golden Retriever.")
    assert "old" in r2.reply.lower() or "age" in r2.reply.lower()

    r3 = dm.handle_message("3 years.")
    assert "updated" in r3.reply.lower()

    pet = dm.profile_manager.get_pet_by_name("Bruno")
    assert pet is not None
    assert pet.breed == "Golden Retriever"
    assert pet.age == "3 years"

    r4 = dm.handle_message("What food is suitable for him?")
    assert r4.intent == "food_nutrition"
    assert "Bruno" in r4.reply
    assert r4.explanation is not None
    assert len(r4.explanation.rules_activated) >= 1


def test_cat_onboarding_age_first_and_why_question(tmp_path):
    dm = _make_dm(tmp_path)

    r1 = dm.handle_message("My cat is 2 years old.")
    assert "name" in r1.reply.lower()

    r2 = dm.handle_message("Milo.")
    assert "Milo" in r2.reply
    assert dm.profile_manager.get_active_pet().animal_type == "Cat"

    r3 = dm.handle_message("What should I feed him?")
    assert r3.intent == "food_nutrition"
    assert "Milo" in r3.reply

    r4 = dm.handle_message("Why?")
    assert r4.intent == "why_question"
    assert "Rule IDs Activated" in r4.reply
    assert "Facts Used" in r4.reply


def test_multiple_profiles_and_care_intents(tmp_path):
    dm = _make_dm(tmp_path)
    dm.profile_manager.add_pet(name="Bruno", animal_type="Dog", breed="Golden Retriever", age="3 years", weight="28 kg", activity_level="High")
    dm.profile_manager.add_pet(name="Coco", animal_type="Rabbit", age="1 year")

    r_ex = dm.handle_message("How much exercise does Bruno need?")
    assert r_ex.intent == "exercise"
    assert "Bruno" in r_ex.reply

    r_gr = dm.handle_message("How should I groom Coco?")
    assert r_gr.intent == "grooming"
    assert "Coco" in r_gr.reply

    r_vx = dm.handle_message("What vaccinations does Bruno need?")
    assert r_vx.intent == "vaccination"
    assert "Rabies" in r_vx.reply


def test_missing_information_followup_flow(tmp_path):
    dm = _make_dm(tmp_path)
    dm.profile_manager.add_pet(name="Max", animal_type="Dog")

    r1 = dm.handle_message("How much food should I give my dog?")
    assert "age" in r1.reply.lower()

    r2 = dm.handle_message("He is 3 years old.")
    assert "weight" in r2.reply.lower()

    r3 = dm.handle_message("20 kg.")
    assert r3.intent == "food_nutrition"
    assert "Max" in r3.reply
    assert dm.profile_manager.get_active_pet().weight == "20 kg"


def test_unsupported_question_and_safety_guard(tmp_path):
    dm = _make_dm(tmp_path)

    r_unk = dm.handle_message("Explain quantum entanglement in superconductors.")
    assert r_unk.reply == UNSUPPORTED_RESPONSE

    r_emg = dm.handle_message("My dog ate chocolate and is having a seizure!")
    assert r_emg.safety_alert is True
    assert "EMERGENCY WARNING" in r_emg.reply
