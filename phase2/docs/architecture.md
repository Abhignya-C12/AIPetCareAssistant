# System Architecture — AI Pet Care Assistant (Phase 2)

## High-Level Module Map

| Layer | File(s) | Responsibility |
| --- | --- | --- |
| Presentation (UI) | `app.py`, `ui/*.py` | Pastel Streamlit interface across 6 pages |
| Dialogue Control | `chatbot/dialogue_manager.py` | Multi-turn flow, profile slot filling, fallback coordination |
| NLP / Intents | `chatbot/intent_recognition.py` | 21-intent regex classifier and entity extractor |
| Reasoning | `chatbot/inference_engine.py` | Predicate unification, forward & backward chaining interfaces |
| Explainability | `chatbot/explanation.py` | Structured reasoning reports and "Why?" answers |
| Safety | `chatbot/safety.py` | Emergency symptom detection & medical disclaimer enforcement |
| Persistence | `pet_profiles/profile_manager.py`, `chatbot/session_manager.py` | JSON storage for pets (`pets.json`) and chats (`conversations.json`) |
| Knowledge Base | `knowledge_base/knowledge_data.json`, `facts.py`, `rules.py` | 14 categories, base facts, and 30 domain rules (`R1`–`R30`) |

## Request Lifecycle

1. User submits a message in `ui/chat.py`.
2. `DialogueManager.handle_message()` records the turn and calls `SafetyGuard.assess()`.
3. If an emergency or prohibited medical request is detected, a veterinary referral warning is returned immediately.
4. Otherwise, `IntentRecognizer.recognize()` classifies the message into one of 21 intents and extracts entities.
5. Profile-related intents update `ProfileManager` (and ask only for missing onboarding attributes).
6. Care intents check `required_profile_fields`; if essential fields (like `age` and `weight` for portion sizing) are missing, `DialogueManager` initiates a targeted follow-up loop and stores answers in the active `PetProfile`.
7. Once ready, `InferenceEngine.reason()` converts the `PetProfile` into ground `Predicate` facts and runs `forward_chain()` + `backward_chain()`.
8. `ExplanationSystem` constructs an `ExplanationReport` attached to the turn and stored as `last_explanation` for subsequent `"Why?"` queries.
