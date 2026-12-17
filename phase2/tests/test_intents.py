"""Unit tests for custom regex/keyword intent recognition and entity extraction."""

from chatbot.intent_recognition import ALL_INTENTS, IntentRecognizer


def test_all_21_intents_defined():
    assert len(ALL_INTENTS) == 21


def test_greeting_and_goodbye_intents():
    rec = IntentRecognizer()
    assert rec.recognize("Hello!").intent == "greetings"
    assert rec.recognize("Good morning").intent == "greetings"
    assert rec.recognize("Goodbye, see you later").intent == "goodbye"


def test_different_wordings_for_food_intent():
    rec = IntentRecognizer()
    phrasings = [
        "What should I feed my dog?",
        "Which food is good for my dog?",
        "What is the best diet for my dog?",
        "Can you suggest food for Bruno?",
    ]
    for text in phrasings:
        match = rec.recognize(text, known_pet_names=["Bruno"])
        assert match.intent == "food_nutrition", f"Failed on: {text}"


def test_other_core_care_intents():
    rec = IntentRecognizer()
    cases = [
        ("How much exercise does my dog need?", "exercise"),
        ("How often should I brush and bathe my cat?", "grooming"),
        ("What vaccinations does a puppy need?", "vaccination"),
        ("How should I clean the litter box and bowls?", "hygiene"),
        ("Why does my cat scratch furniture?", "behaviour"),
        ("How do I potty train a puppy?", "training"),
        ("Is chocolate toxic to dogs?", "pet_safety"),
        ("Care tips for a senior dog", "age_related_care"),
        ("My dog is overweight, how to help?", "weight_management"),
        ("How many hours of sleep do puppies need?", "sleep_rest"),
        ("How do I brush my dog's teeth?", "dental_care"),
        ("My dog is coughing and has diarrhea", "common_symptoms"),
        ("General wellness checkup tips for my rabbit", "general_health"),
        ("Why did you recommend this?", "why_question"),
        ("What is the capital of Mars?", "unknown"),
    ]
    for text, expected in cases:
        assert rec.recognize(text).intent == expected, f"Failed on: {text}"


def test_entity_extraction_for_profiles():
    rec = IntentRecognizer()
    match = rec.recognize("My dog's name is Bruno.")
    assert match.intent == "pet_profile_creation"
    assert match.entities.get("name") == "Bruno"
    assert match.entities.get("animal_type") == "Dog"

    match2 = rec.recognize("My cat is 2 years old.")
    assert match2.intent == "pet_profile_creation"
    assert match2.entities.get("animal_type") == "Cat"
    assert match2.entities.get("age") == "2 years"
