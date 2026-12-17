# AI Pet Care Assistant — Phase 2

An intelligent, **100% offline**, explainable, rule-based **AI Pet Care Assistant** built with Python and Streamlit. It supports **Dogs, Cats, Rabbits, Birds, and other domestic pets**, maintains **personalized pet profiles** in local JSON storage, recognizes **21 user intents**, reasons over **structured logical facts and 30 domain rules**, asks targeted **follow-up questions**, enforces **veterinary safety guardrails**, and explains every recommendation transparently.

> **Strictly Offline & Rule-Based:** Zero external LLM APIs (no OpenAI, Gemini, Claude, Groq), no local generative LLMs, and no external chatbot frameworks (Rasa, Dialogflow, ChatterBot).

---

## Table of Contents

1. [Project Introduction](#1-project-introduction)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Features](#4-features)
5. [Technologies Used](#5-technologies-used)
6. [Architecture](#6-architecture)
7. [Intent Recognition](#7-intent-recognition)
8. [Knowledge Base](#8-knowledge-base)
9. [Logical Facts and Rules](#9-logical-facts-and-rules)
10. [Unification](#10-unification)
11. [Forward Chaining](#11-forward-chaining)
12. [Backward Chaining](#12-backward-chaining)
13. [Dialogue Management](#13-dialogue-management)
14. [Explanation System](#14-explanation-system)
15. [Offline Operation](#15-offline-operation)
16. [Installation](#16-installation)
17. [Execution](#17-execution)
18. [Testing](#18-testing)

---

## 1. Project Introduction

Phase 2 transforms the AI Pet Care Assistant into a personalized, stateful, knowledge-based expert system. Instead of giving generic one-size-fits-all pet tips, the assistant learns each pet's species, breed, age, life stage, weight, activity level, allergies, and medical notes, converts those details into logical predicates, and derives tailored educational care advice using symbolic AI reasoning.

## 2. Problem Statement

General search engines and generic chatbots overlook critical pet-specific details—such as whether a dog is a growing puppy or a senior, whether a pet has a chicken allergy, or whether a species (like a rabbit or bird) has strict safety restrictions. Furthermore, cloud-based LLM chatbots cannot operate offline and often hallucinate unsafe medical claims. This project solves these problems using verifiable, offline rule-based reasoning.

## 3. Objectives

- Build an offline, rule-based personalized pet-care assistant in Python.
- Support multiple persistent pet profiles (`Dog`, `Cat`, `Rabbit`, `Bird`, `Other`) stored in JSON.
- Implement regex-and-keyword intent recognition across 21 distinct intents.
- Organize an editable, category-based knowledge base with structured facts and >=20 domain rules (`R1`–`R30`).
- Provide a clean inference engine interface (`unify()`, `forward_chain()`, `backward_chain()`) designed for academic implementation and seamless integration.
- Deliver conversational dialogue management with follow-up questions and explainable *"Why?"* responses.
- Enforce strict pet health safety rules (no diagnoses, no prescriptions, emergency vet warnings).
- Present a polished, pastel-themed Streamlit web application.

## 4. Features

- **Personalized Multi-Pet Profiles:** Create, edit, delete, and switch between multiple pets; store 14+ profile fields locally in `pet_profiles/pets.json`.
- **21-Intent NLP Classifier:** Understands paraphrases (e.g., *"What should I feed my dog?"*, *"Which food is good for my dog?"*, *"Can you suggest food for Bruno?"*) and extracts entities like name, species, breed, age, weight, gender, activity level, and allergies.
- **Structured Knowledge Base:** 14 pet-care categories, domain base facts, and 30 logical rules (`R1`–`R30`) stored in `knowledge_base/knowledge_data.json`.
- **Explainable Reasoning & "Why?" Support:** Shows detected intent, pet facts used, rule IDs activated, variable substitutions, reasoning trace, and final conclusion.
- **Smart Follow-Up Questions:** Never re-asks information already stored in the active pet profile; prompts only for missing required fields and automatically answers once collected.
- **Veterinary Safety Guardrails:** Detects emergency signs (seizures, poisoning, breathing trouble) and blocks unsafe diagnosis/medication dosage requests.
- **Modern Streamlit UI:** 6 dedicated pages—Home Dashboard, Chat with Pet Assistant, My Pets, Pet Care Knowledge Base, Conversation History, and About Project.

## 5. Technologies Used

- **Python 3.10+** — Core language for logic, NLP, and data persistence
- **Regular Expressions (`re`)** — Pattern-based intent classification and entity extraction
- **JSON (`json`)** — Local storage for pet profiles, knowledge data, and chat logs
- **Streamlit** — Interactive, responsive pastel-themed web interface
- **Pytest** — Automated unit, integration, offline, and UI testing

## 6. Architecture

```text
User Message
     │
     ▼
[1. SafetyGuard] ──(Emergency / Diagnosis / Rx?)──▶ Urgent Vet Referral Warning
     │ Safe
     ▼
[2. IntentRecognizer] ──▶ Intent (21 classes) + Extracted Entities
     │
     ▼
[3. DialogueManager + ProfileManager]
     ├── Profile Creation / Update / Switching / Follow-Up Slot Collection
     └── Converts Active PetProfile ──▶ Ground Logical Facts
                                              │
                                              ▼
[4. InferenceEngine] ◀── Base Facts + Rules (knowledge_data.json)
     ├── unify()
     ├── forward_chain()
     └── backward_chain()
     │
     ▼
[5. ExplanationSystem] ──▶ Structured Trace + "Why?" Answers + Streamlit UI
```

## 7. Intent Recognition

Implemented in `chatbot/intent_recognition.py` (`IntentRecognizer`), supporting 21 intents:
`greetings`, `goodbye`, `pet_profile_creation`, `pet_profile_update`, `pet_information`, `food_nutrition`, `exercise`, `grooming`, `vaccination`, `general_health`, `common_symptoms`, `hygiene`, `behaviour`, `training`, `pet_safety`, `age_related_care`, `weight_management`, `sleep_rest`, `dental_care`, `why_question`, and `unknown`.

Each intent uses weighted compiled regular expressions and keyword patterns, plus entity extraction for pet attributes (`name`, `animal_type`, `breed`, `age`, `weight`, `gender`, `activity_level`, `allergies`).

## 8. Knowledge Base

Located in `knowledge_base/` and separated from chatbot logic:
- `knowledge_data.json`: Editable JSON store with **14 categories**, **base facts**, and **30 rules (`R1`–`R30`)**.
- `facts.py`: Defines immutable `Predicate` objects and `facts_from_pet_profile(pet)`.
- `rules.py`: Defines `Rule` objects and category/rule loaders.

## 9. Logical Facts and Rules

Facts use first-order-like ground predicates:
```text
pet_type(Bruno, Dog)
life_stage(Bruno, Adult)
activity_level(Bruno, High)
has_allergy_flag(Bruno, Yes)
```
Rules use conditions with variables (prefixed with `?`) and conclusions:
```text
Rule R2 [Nutrition]:
  IF   pet_type(?pet, Dog) AND life_stage(?pet, Adult) AND activity_level(?pet, High)
  THEN recommend_diet(?pet, active_adult_dog_diet)
```

## 10. Unification

`unify(term1, term2, substitution=None)` in `chatbot/inference_engine.py` matches two terms or `Predicate` objects, binds variables (like `?pet`) consistently to constants (like `Bruno`), rejects conflicting bindings or predicate mismatches, and returns an updated substitution dictionary (or `None`).

*(Academic Assignment Note: `unify()`, `forward_chain()`, and `backward_chain()` are left as documented stubs with `NotImplementedError` for you to implement personally. See `docs/implementation_guide.md`.)*

## 11. Forward Chaining

`forward_chain(facts, rules, max_iterations=100)` is **data-driven** reasoning: it starts from known facts, repeatedly checks which rules have all conditions satisfied via `unify()`, applies substitutions to generate new conclusion facts without duplicates, records activated rules, and stops when no new facts can be derived.

## 12. Backward Chaining

`backward_chain(goal, facts, rules, ...)` is **goal-driven** reasoning: it starts from a query goal (e.g., `recommend_diet(Bruno, ?diet)`), checks if a known fact unifies with it, or recursively decomposes matching rule conclusions into subgoal conditions while tracking substitutions, preventing cycles via `visited`/`max_depth`, and recording a complete proof trace.

## 13. Dialogue Management

`chatbot/dialogue_manager.py` maintains conversation memory, active pet selection, pending slot-collection state (`pending_context`), and the last `ExplanationReport`. While `unify()`, `forward_chain()`, and `backward_chain()` raise `NotImplementedError`, `DialogueManager` gracefully falls back to an internal condition matcher so the application remains usable, and automatically switches over to your custom inference engine as soon as you complete those three functions.

## 14. Explanation System

`chatbot/explanation.py` packages every rule-based response with:
- Detected intent
- Relevant pet profile fields
- Ground facts used
- Rule IDs activated (`R1`..`R30`)
- Variable substitutions (`?pet = Bruno`)
- Step-by-step reasoning trace
- Final conclusion

If the knowledge base lacks verified rules for a question, the bot responds honestly:
> *"I don't have enough verified information in my knowledge base to answer that question."*

## 15. Offline Operation

All processing runs locally in Python using regex, JSON files, and local Streamlit rendering. No API keys, internet connections, or external AI services are needed at runtime.

## 16. Installation

From the `phase2` directory:

```bash
cd phase2
pip install -r requirements.txt
```

## 17. Execution

Launch the Streamlit application:

```bash
cd phase2
streamlit run app.py
```

## 18. Testing

Run the complete test suite:

```bash
cd phase2
pytest -v -rsx
```

### Tests Depending on Your Inference Engine Implementation
In `tests/test_inference.py`, the following three tests directly exercise `unify()`, `forward_chain()`, and `backward_chain()` and are marked with `@pytest.mark.student_inference` (`xfail(raises=NotImplementedError)` until you implement them):
1. `test_unify_variables_constants_and_mismatches`
2. `test_forward_chain_derives_new_facts_without_duplicates`
3. `test_backward_chain_proves_goal_and_prevents_cycles`

All other 19 tests (intents, knowledge base, profile CRUD, dialogue flows, follow-ups, safety, offline verification, and Streamlit UI smoke tests) pass out of the box.
