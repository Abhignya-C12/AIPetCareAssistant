# AI Pet Care Assistant

AI Pet Care Assistant (Phase 2) is an offline, rule-based pet care chatbot built with Python and Streamlit. It stores individual pet profiles locally and uses structured logical facts and rules to answer everyday pet care questions in a clear, explainable way.

---

## About the Project

Most general chatbots give generic pet advice that ignores important details such as a pet's species, age, weight, activity level, or food allergies. For example, a growing puppy and a senior dog do not have the same exercise or diet needs, and foods that are harmless for one species can be dangerous for another.

We built this project to give pet owners a simple assistant that remembers their pet's profile and answers common care questions based on those stored details. Instead of connecting to an external AI or LLM API, the chatbot uses a rule-based approach built with regular expressions, logical predicates, and an editable knowledge base so every answer stays predictable, offline, and easy to verify.

---

## Project Objectives

- **Personalized pet-care assistance:** Tailor food, exercise, grooming, vaccination, and general care guidance to the selected pet profile.
- **Pet profile management:** Allow users to add, edit, delete, and switch between multiple pet profiles saved locally.
- **Offline functionality:** Run completely on the local machine without relying on internet access or external AI APIs.
- **Knowledge-based answers:** Derive responses strictly from verified domain facts and rules rather than guessing.
- **Explainable reasoning:** Show the detected intent, pet facts, activated rules, variable bindings, and reasoning steps behind each answer.

---

## Features

- **Personalized Pet Profiles:** Supports Dogs, Cats, Rabbits, Birds, and other domestic pets, storing fields such as name, species, breed, age, date of birth, weight, gender, activity level, food preferences, allergies, health conditions, vaccination info, daily routine, and notes.
- **Streamlit Web Interface:** Includes six pages—Home Dashboard, Chat with Pet Assistant, My Pets, Pet Care Knowledge Base, Conversation History, and About Project.
- **Intent Recognition:** Classifies user messages across 21 distinct intents using regular expressions and keyword patterns, and extracts profile attributes from natural sentences.
- **Pet-Care Knowledge Base:** Organizes 14 pet-care categories, static domain facts, and 30 logical rules (`R1` to `R30`) in a separate JSON file.
- **Rule-Based Inference:** Provides an inference engine structure supporting unification, forward chaining, and backward chaining, integrated with the dialogue manager.
- **Follow-Up Questions:** Detects when essential information (such as age or weight for feeding portions) is missing and asks for it without repeating questions about already saved fields.
- **Safety Checks:** Screens messages for emergency symptoms (such as seizures, breathing difficulty, or suspected poisoning) and blocks requests to diagnose illnesses or prescribe medications.
- **Conversation History:** Saves and displays previous chat sessions locally in JSON.
- **Explanation of Answers:** Supports `"Why?"` and `"Which rule did you use?"` follow-ups and includes an explanation toggle directly in the chat UI.

---

## Technologies Used

- **Python 3** — Core programming language used across all modules (`dataclasses`, `pathlib`, `uuid`, `datetime`).
- **Streamlit** (`streamlit>=1.35.0`) — Used to build the interactive web interface and multi-page layout.
- **Regular Expressions (`re`)** — Used for intent classification, entity extraction, and safety pattern checks.
- **JSON (`json`)** — Used to store pet profiles, the knowledge base, and saved conversation history locally.
- **Pytest** (`pytest>=8.0.0`) — Used to run unit, integration, offline-check, and UI smoke tests.

---

## How the Chatbot Works

1. **User enters a question:** The user types a message in the Streamlit chat page (or selects a suggested question).
2. **Safety screening:** `SafetyGuard` checks the message first for emergency symptoms or requests for medical diagnosis or medication dosages. If triggered, it returns an immediate veterinary warning.
3. **Intent identification:** `IntentRecognizer` matches the message against patterns for 21 intents (such as `food_nutrition`, `exercise`, `grooming`, `vaccination`, `pet_profile_creation`, or `why_question`) and extracts details like pet name, species, age, breed, or weight.
4. **Pet profile retrieval:** `ProfileManager` loads the currently active pet profile (or creates/updates one during onboarding) and `facts_from_pet_profile()` converts the stored attributes into logical facts such as `pet_type(Bruno, Dog)` and `life_stage(Bruno, Adult)`.
5. **Knowledge base lookup:** Static base facts and rules (`R1`–`R30`) are loaded from `knowledge_base/knowledge_data.json`.
6. **Inference and follow-up handling:** If required profile fields are missing for the question, `DialogueManager` asks a follow-up question first. Otherwise, `InferenceEngine` evaluates facts and rules using `unify()`, `forward_chain()`, and `backward_chain()`. *(Note: As part of our academic assignment, `unify()`, `forward_chain()`, and `backward_chain()` in `chatbot/inference_engine.py` are structured as interfaces to be implemented personally; while they raise `NotImplementedError`, `DialogueManager` uses an internal condition-matching fallback so the chatbot remains functional.)*
7. **Answer generation and explanation:** The matched rule template is filled with the pet's details, and `ExplanationReport` records the intent, facts used, rule IDs activated, variable substitutions, and reasoning steps so the user can inspect them or ask `"Why?"`.

---

## Project Structure

```text
phase2/
│
├── app.py
├── pytest.ini
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml
│
├── chatbot/
│   ├── __init__.py
│   ├── dialogue_manager.py
│   ├── explanation.py
│   ├── inference_engine.py
│   ├── intent_recognition.py
│   ├── safety.py
│   └── session_manager.py
│
├── data/
│   └── conversations.json
│
├── docs/
│   ├── architecture.md
│   ├── implementation_guide.md
│   └── viva_preparation.md
│
├── knowledge_base/
│   ├── __init__.py
│   ├── facts.py
│   ├── knowledge_data.json
│   └── rules.py
│
├── pet_profiles/
│   ├── __init__.py
│   ├── pets.json
│   └── profile_manager.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_dialogue.py
│   ├── test_inference.py
│   ├── test_intents.py
│   ├── test_knowledge_base.py
│   └── test_ui_smoke.py
│
└── ui/
    ├── __init__.py
    ├── about_view.py
    ├── chat.py
    ├── components.py
    ├── dashboard.py
    ├── history_view.py
    ├── knowledge_view.py
    ├── pet_profiles.py
    └── styles.py
```

---

## Installation and Setup

1. Make sure **Python 3.10 or higher** is installed on your system.
2. Clone the repository and navigate to the `phase2` directory:

```bash
git clone https://github.com/Abhignya-C12/AIPetCareAssistant.git
cd AIPetCareAssistant/phase2
```

3. (Optional) Create and activate a virtual environment:

```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

4. Install the required packages:

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Streamlit web application from inside the `phase2` folder:

```bash
streamlit run app.py
```

After running this command, Streamlit will start a local server and open the application in your browser at `http://localhost:8501`.

To run the automated test suite from inside `phase2`:

```bash
pytest -v -rsx
```

*(In `tests/test_inference.py`, the three tests directly testing `unify()`, `forward_chain()`, and `backward_chain()` are marked as expected `NotImplementedError` failures until those functions are implemented.)*

---

## Example Interaction

```text
User: My dog's name is Bruno.
Bot:  That's a lovely name! What breed is Bruno?

User: Golden Retriever.
Bot:  I've updated Bruno's profile. How old is Bruno?

User: 3 years.
Bot:  Great! Bruno's profile has been updated.

User: What food is suitable for him?
Bot:  For Bruno (adult dog, 3 years, current body weight), provide a complete adult dog
      diet split into two measured meals per day. Keep treats under 10% of daily calories
      and avoid table scraps.

User: Why?
Bot:  Here is how I reached my previous recommendation:
      - Detected Intent: Food and Nutrition (food_nutrition)
      - Relevant Pet Information: Name: Bruno, Animal Type: Dog, Breed: Golden Retriever,
        Age: 3 years, Life Stage: Adult
      - Facts Used: pet_type(Bruno, Dog), life_stage(Bruno, Adult)
      - Rule IDs Activated: R3 (Nutrition)
        - R3: Adult dogs need balanced adult maintenance nutrition to sustain energy and
          lean muscle without excess weight gain.
      - Variable Substitutions: ?pet = Bruno
```

---

## Offline Functionality

This project runs completely offline once dependencies are installed. It does not call OpenAI, Gemini, Claude, Groq, or any external NLP/chatbot cloud service, and does not use local generative models.

All intent matching runs locally using Python regular expressions, pet profiles and chat logs are saved in local JSON files (`pet_profiles/pets.json` and `data/conversations.json`), and all answers come from the local rules and facts in `knowledge_base/knowledge_data.json`.

---

## Limitations

- **Fixed knowledge base:** The chatbot can only answer questions covered by the 30 rules and base facts in `knowledge_data.json`. For unsupported topics, it states that it does not have enough verified information rather than guessing.
- **Pattern-based intent matching:** Because intent detection relies on regular expressions and keywords, unusual phrasing or typos may be classified as `unknown`.
- **Not veterinary medical advice:** The assistant provides general educational care tips only. It cannot diagnose illnesses, prescribe medication, or replace a licensed veterinarian.
- **Assignment stubs:** The core `unify()`, `forward_chain()`, and `backward_chain()` functions in `chatbot/inference_engine.py` are prepared as documented stubs for academic implementation; until completed, reasoning uses the dialogue manager's fallback matcher.

---

## Future Improvements

- Complete and benchmark custom conflict-resolution strategies inside the inference engine.
- Expand `knowledge_data.json` with breed-specific grooming, seasonal care, and more detailed profiles for rabbits, birds, and small mammals.
- Add spelling tolerance or synonym expansion to improve regex intent matching.
- Add local reminder tracking for vaccination due dates and routine vet checkups.
- Support exporting a pet's profile and care summary as a printable document.

---

## Learning Outcomes

While building Phase 2 of this project, we gained practical experience in:

- Structuring a modular Python application separating UI, dialogue logic, knowledge data, and storage.
- Representing domain knowledge as logical predicates (`facts.py`) and conditional rules (`rules.py`).
- Designing rule-based intent recognition and entity extraction with regular expressions.
- Understanding how unification, forward chaining, and backward chaining connect facts to conclusions.
- Building explainable chatbot responses and safe boundaries for health-related queries.
- Creating a clean, responsive local web interface using Streamlit.

---

## Project Information

This project was developed as part of the **Artificial Intelligence (BCS515B)** Phase 2 academic assignment at **RV Institute of Technology and Management**.
