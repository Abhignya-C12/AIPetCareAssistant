# Viva Preparation Guide — AI Pet Care Assistant (Phase 2)

## 1. What makes Phase 2 an Artificial Intelligence project without using ChatGPT/Gemini APIs?
Phase 2 uses **Symbolic (Good Old-Fashioned) AI**:
- **Knowledge Representation:** First-order-style logical predicates (`pet_type(Bruno, Dog)`) and IF-THEN production rules (`R1`–`R30`).
- **Natural Language Understanding:** Custom regular-expression intent classification (21 intents) and slot/entity extraction.
- **Automated Reasoning:** Unification, Forward Chaining (data-driven), and Backward Chaining (goal-driven).
- **Explainable AI (XAI):** Transparent proof traces, rule IDs, and `"Why?"` explanations—unlike black-box LLMs.

## 2. Explain Unification with an example from this project.
Unification finds variable bindings that make two predicates identical.
- Pattern: `pet_type(?pet, Dog)`
- Fact: `pet_type(Bruno, Dog)`
- Substitution produced: `{ "?pet": "Bruno" }`
If a variable appears twice (e.g. `same(?x, ?x)` vs `same(Dog, Cat)`), unification detects the conflict and returns `None`.

## 3. What is the difference between Forward Chaining and Backward Chaining?
- **Forward Chaining (Data-Driven):** Starts with known facts (e.g., Bruno is a Dog, Adult, High activity) and fires matching rules (`R2`) to derive new conclusions (`recommend_diet(Bruno, active_adult_dog_diet)`) until no new facts can be derived.
- **Backward Chaining (Goal-Driven):** Starts from a user query goal (e.g., `recommend_diet(Bruno, ?diet)`), finds rules whose conclusion matches the goal, turns rule conditions into subgoals, and recursively checks facts until the goal is proved or fails.

## 4. How does the chatbot personalize answers and avoid repetitive questions?
`ProfileManager` stores each pet's details in `pets.json`. When a user asks a question, `facts_from_pet_profile()` turns stored fields into logical facts. `DialogueManager` checks `required_profile_fields` and only asks for fields that are currently empty on the active `PetProfile`.

## 5. How do you ensure pet health safety?
`SafetyGuard` runs before any knowledge-base response. It intercepts life-threatening symptoms (seizures, poisoning, breathing trouble) with an emergency vet warning and blocks requests to diagnose diseases, prescribe medicines, or alter drug dosages.

## 6. Why did you separate `knowledge_data.json` from Python logic?
Separating domain facts and rules from code follows the **Knowledge-Based System** design principle: veterinarians or domain experts can add or update rules (`R31`, `R32`, ...) in JSON without modifying Python inference or UI code.
