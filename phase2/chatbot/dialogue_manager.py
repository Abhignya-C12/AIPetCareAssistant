"""Personalized Dialogue Manager with follow-up slot collection and explainability."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from chatbot.explanation import ExplanationReport, build_explanation, format_why_response
from chatbot.inference_engine import (
    InferenceEngine,
    InferenceResult,
    ReasoningStep,
    is_variable,
)
from chatbot.intent_recognition import IntentMatch, IntentRecognizer
from chatbot.safety import EDUCATIONAL_DISCLAIMER, SafetyGuard
from knowledge_base.facts import Predicate, deduplicate_facts, facts_from_pet_profile, load_base_facts
from knowledge_base.rules import Rule, load_rules
from pet_profiles.profile_manager import PetProfile, ProfileManager, normalize_activity_level, normalize_animal_type

UNSUPPORTED_RESPONSE = (
    "I don't have enough verified information in my knowledge base to answer that question."
)


@dataclass
class BotTurnResponse:
    """Structured response returned by DialogueManager.handle_message()."""

    reply: str
    intent: str
    active_pet: Optional[PetProfile] = None
    explanation: Optional[ExplanationReport] = None
    follow_up_questions: List[str] = field(default_factory=list)
    safety_alert: bool = False


class _SafeTemplateDict(dict):
    """Dictionary returning a sensible placeholder for missing template keys."""

    def __missing__(self, key: str) -> str:
        return "not specified"


class DialogueManager:
    """Coordinates intent recognition, pet profiles, inference, safety, and follow-ups."""

    def __init__(
        self,
        profile_manager: Optional[ProfileManager] = None,
        intent_recognizer: Optional[IntentRecognizer] = None,
        inference_engine: Optional[InferenceEngine] = None,
        safety_guard: Optional[SafetyGuard] = None,
    ) -> None:
        self.profile_manager = profile_manager or ProfileManager()
        self.intent_recognizer = intent_recognizer or IntentRecognizer()
        self.inference_engine = inference_engine or InferenceEngine()
        self.safety_guard = safety_guard or SafetyGuard()
        self.base_facts: List[Predicate] = load_base_facts()
        self.rules: List[Rule] = load_rules()

        self.conversation_history: List[Dict[str, Any]] = []
        self.last_explanation: Optional[ExplanationReport] = None
        self.pending_context: Optional[Dict[str, Any]] = None

    def reset_conversation(self) -> None:
        """Clear in-memory conversation history and pending follow-up state."""
        self.conversation_history = []
        self.last_explanation = None
        self.pending_context = None

    def handle_message(self, user_message: str) -> BotTurnResponse:
        """Process a user turn and return a personalized, explainable response."""
        text = (user_message or "").strip()
        if not text:
            return BotTurnResponse(
                reply="Please type a question or tell me about your pet so I can help.",
                intent="unknown",
                active_pet=self.profile_manager.get_active_pet(),
            )

        self.conversation_history.append({"role": "user", "content": text})

        # 1. Safety guard always takes precedence
        safety = self.safety_guard.assess(text)
        if safety.is_emergency or safety.is_restricted_medical_request:
            active_pet = self.profile_manager.get_active_pet()
            report = ExplanationReport(
                detected_intent="common_symptoms" if safety.is_emergency else "general_health",
                intent_label="Safety & Veterinary Triage",
                pet_info=active_pet.to_summary_dict() if active_pet else {},
                facts_used=[f"safety_trigger({t})" for t in safety.matched_triggers],
                rules_activated=[
                    {
                        "rule_id": "SAFETY_GUARD",
                        "category": "Safety and emergencies",
                        "conclusion": "refer_to_veterinarian",
                        "conditions": ", ".join(safety.matched_triggers),
                        "explanation": "Potentially serious symptoms or medical prescription/diagnosis requests require a licensed veterinarian.",
                    }
                ],
                reasoning_steps=[
                    f"SafetyGuard matched trigger(s): {', '.join(safety.matched_triggers)}",
                    "Blocked unsafe medical diagnosis/dosage guidance and issued veterinary referral.",
                ],
                final_conclusion=safety.warning_message,
                engine_mode="safety_guard",
            )
            self.last_explanation = report
            resp = BotTurnResponse(
                reply=safety.warning_message,
                intent=report.detected_intent,
                active_pet=active_pet,
                explanation=report,
                safety_alert=True,
            )
            self._record_bot_turn(resp)
            return resp

        known_names = [p.name for p in self.profile_manager.list_pets()]
        match = self.intent_recognizer.recognize(text, known_pet_names=known_names)

        # Switch active pet if user explicitly mentioned a stored pet name
        if match.mentioned_pet_name:
            mentioned = self.profile_manager.get_pet_by_name(match.mentioned_pet_name)
            if mentioned:
                self.profile_manager.set_active_pet(mentioned.id)

        # 2. Handle "Why?" explanation requests immediately
        if match.intent == "why_question":
            reply = format_why_response(self.last_explanation)
            resp = BotTurnResponse(
                reply=reply,
                intent="why_question",
                active_pet=self.profile_manager.get_active_pet(),
                explanation=self.last_explanation,
            )
            self._record_bot_turn(resp)
            return resp

        # 3. Handle greetings and goodbyes
        if match.intent == "greetings":
            self.pending_context = None
            active_pet = self.profile_manager.get_active_pet()
            if active_pet:
                reply = (
                    f"Hello! Welcome back. I currently have **{active_pet.name}** "
                    f"({active_pet.animal_type}) selected. How can I help you care for {active_pet.name} today?"
                )
            else:
                reply = (
                    "Hello! I'm your AI Pet Care Assistant (100% offline & rule-based). "
                    "Tell me about your pet—for example, \"My dog's name is Bruno\"—or ask any pet-care question!"
                )
            resp = BotTurnResponse(
                reply=reply,
                intent="greetings",
                active_pet=active_pet,
                follow_up_questions=self._suggested_questions(active_pet),
            )
            self._record_bot_turn(resp)
            return resp

        if match.intent == "goodbye":
            self.pending_context = None
            active_pet = self.profile_manager.get_active_pet()
            if active_pet:
                reply = f"Goodbye! Give {active_pet.name} some extra love today, and come back anytime!"
            else:
                reply = "Goodbye! Take wonderful care of your pets, and feel free to chat again anytime."
            resp = BotTurnResponse(reply=reply, intent="goodbye", active_pet=active_pet)
            self._record_bot_turn(resp)
            return resp

        # 4. Continue active multi-turn follow-up / slot-filling if applicable
        if self.pending_context and not self._should_break_pending(match):
            resp = self._handle_pending_followup(text, match)
            self._record_bot_turn(resp)
            return resp

        # 5. Profile creation, update, or profile inspection
        if match.intent == "pet_profile_creation":
            resp = self._handle_profile_creation(text, match)
            self._record_bot_turn(resp)
            return resp

        if match.intent == "pet_profile_update":
            resp = self._handle_profile_update(text, match)
            self._record_bot_turn(resp)
            return resp

        if match.intent == "pet_information":
            resp = self._handle_pet_information()
            self._record_bot_turn(resp)
            return resp

        # 6. Unknown question handling
        if match.intent == "unknown":
            resp = BotTurnResponse(
                reply=UNSUPPORTED_RESPONSE,
                intent="unknown",
                active_pet=self.profile_manager.get_active_pet(),
            )
            self._record_bot_turn(resp)
            return resp

        # 7. Domain knowledge-base query (food, exercise, grooming, vaccination, etc.)
        resp = self._handle_knowledge_query(text, match)
        self._record_bot_turn(resp)
        return resp

    def _record_bot_turn(self, resp: BotTurnResponse) -> None:
        self.conversation_history.append(
            {
                "role": "assistant",
                "content": resp.reply,
                "intent": resp.intent,
                "explanation": resp.explanation.to_dict() if resp.explanation else None,
            }
        )

    @staticmethod
    def _should_break_pending(match: IntentMatch) -> bool:
        """Break out of pending slot collection if user asks a clear new care question."""
        care_intents = {
            "food_nutrition",
            "exercise",
            "grooming",
            "vaccination",
            "general_health",
            "common_symptoms",
            "hygiene",
            "behaviour",
            "training",
            "pet_safety",
            "age_related_care",
            "weight_management",
            "sleep_rest",
            "dental_care",
            "pet_information",
        }
        return match.intent in care_intents and match.confidence >= 0.6

    # ------------------------------------------------------------------
    # Pet profile conversation handlers
    # ------------------------------------------------------------------

    def _handle_profile_creation(self, text: str, match: IntentMatch) -> BotTurnResponse:
        entities = dict(match.entities)
        name = entities.get("name")
        animal_type = entities.get("animal_type")

        if not name:
            # Example: "My cat is 2 years old."
            self.pending_context = {
                "mode": "onboarding_name",
                "draft": entities,
                "expected_field": "name",
            }
            species_word = animal_type.lower() if animal_type else "pet"
            return BotTurnResponse(
                reply=f"What is your {species_word}'s name?",
                intent="pet_profile_creation",
                active_pet=self.profile_manager.get_active_pet(),
            )

        existing = self.profile_manager.get_pet_by_name(name)
        if existing:
            updates = {k: v for k, v in entities.items() if k != "name" and v}
            pet = self.profile_manager.update_pet(existing.id, **updates) if updates else existing
            self.profile_manager.set_active_pet(pet.id)
        else:
            pet = self.profile_manager.add_pet(
                name=name,
                animal_type=animal_type or "Dog",
                breed=entities.get("breed", ""),
                age=entities.get("age", ""),
                weight=entities.get("weight", ""),
                gender=entities.get("gender", ""),
                activity_level=entities.get("activity_level", ""),
                allergies=entities.get("allergies", ""),
            )

        # Ask only for missing basic info (breed first, then age)
        if not pet.breed:
            self.pending_context = {
                "mode": "onboarding_details",
                "pet_id": pet.id,
                "expected_field": "breed",
            }
            return BotTurnResponse(
                reply=f"That's a lovely name! What breed is {pet.name}?",
                intent="pet_profile_creation",
                active_pet=pet,
            )
        if not pet.age:
            self.pending_context = {
                "mode": "onboarding_details",
                "pet_id": pet.id,
                "expected_field": "age",
            }
            return BotTurnResponse(
                reply=f"Nice to meet {pet.name}! How old is {pet.name}?",
                intent="pet_profile_creation",
                active_pet=pet,
            )

        self.pending_context = None
        return BotTurnResponse(
            reply=f"Nice! I've saved {pet.name}'s profile. What would you like to know about {pet.name}?",
            intent="pet_profile_creation",
            active_pet=pet,
            follow_up_questions=self._suggested_questions(pet),
        )

    def _handle_profile_update(self, text: str, match: IntentMatch) -> BotTurnResponse:
        active_pet = self.profile_manager.get_active_pet()
        entities = dict(match.entities)

        # Check for explicit switch command
        switch_match = re.search(r"\bswitch\s+(?:to|pet\s+to)\s+([A-Za-z][A-Za-z0-9_-]*)", text, re.I)
        if switch_match:
            target_name = switch_match.group(1)
            found = self.profile_manager.get_pet_by_name(target_name)
            if found:
                self.profile_manager.set_active_pet(found.id)
                return BotTurnResponse(
                    reply=f"Switched active pet to **{found.name}** ({found.animal_type}). How can I help {found.name} today?",
                    intent="pet_profile_update",
                    active_pet=found,
                    follow_up_questions=self._suggested_questions(found),
                )
            return BotTurnResponse(
                reply=f"I couldn't find a saved pet named '{target_name}'. Would you like to create a profile for {target_name.title()}?",
                intent="pet_profile_update",
                active_pet=active_pet,
            )

        if active_pet is None:
            if entities.get("name"):
                return self._handle_profile_creation(text, match)
            self.pending_context = {
                "mode": "onboarding_name",
                "draft": entities,
                "expected_field": "name",
            }
            return BotTurnResponse(
                reply="I don't have an active pet profile yet. What is your pet's name?",
                intent="pet_profile_update",
                active_pet=None,
            )

        updates = {k: v for k, v in entities.items() if k != "name" and v}
        if not updates:
            return BotTurnResponse(
                reply=(
                    f"Sure, what detail would you like to update for {active_pet.name}? "
                    "You can say things like 'His weight is 22 kg', 'Breed is Beagle', or 'He is allergic to chicken'."
                ),
                intent="pet_profile_update",
                active_pet=active_pet,
            )

        updated_pet = self.profile_manager.update_pet(active_pet.id, **updates)
        changed = ", ".join(f"{k.replace('_', ' ')}: {v}" for k, v in updates.items())
        return BotTurnResponse(
            reply=f"Great! {updated_pet.name}'s profile has been updated ({changed}).",
            intent="pet_profile_update",
            active_pet=updated_pet,
            follow_up_questions=self._suggested_questions(updated_pet),
        )

    def _handle_pet_information(self) -> BotTurnResponse:
        active_pet = self.profile_manager.get_active_pet()
        if active_pet is None:
            return BotTurnResponse(
                reply="No pet profile is currently selected. Tell me your pet's name and type (e.g., \"My dog's name is Bruno\") or add one in the My Pets tab!",
                intent="pet_information",
                active_pet=None,
            )

        summary = active_pet.to_summary_dict()
        lines = [f"Here is **{active_pet.name}**'s saved profile:"]
        for key, val in summary.items():
            if val not in {"Not set", "None recorded", "None", "Unknown"}:
                lines.append(f"- **{key}:** {val}")
        return BotTurnResponse(
            reply="\n".join(lines),
            intent="pet_information",
            active_pet=active_pet,
            follow_up_questions=self._suggested_questions(active_pet),
        )

    # ------------------------------------------------------------------
    # Multi-turn follow-up handler
    # ------------------------------------------------------------------

    def _handle_pending_followup(self, text: str, match: IntentMatch) -> BotTurnResponse:
        ctx = self.pending_context or {}
        mode = ctx.get("mode")
        expected = ctx.get("expected_field")
        entities = dict(match.entities)

        if mode == "onboarding_name":
            name = entities.get("name") or self._extract_bare_name(text)
            if not name:
                return BotTurnResponse(
                    reply="Could you share your pet's name?",
                    intent="pet_profile_creation",
                    active_pet=self.profile_manager.get_active_pet(),
                )
            draft = dict(ctx.get("draft", {}))
            animal_type = draft.get("animal_type") or entities.get("animal_type") or "Dog"
            existing = self.profile_manager.get_pet_by_name(name)
            if existing:
                pet = self.profile_manager.update_pet(
                    existing.id,
                    **{k: v for k, v in draft.items() if k not in {"name"} and v},
                )
                self.profile_manager.set_active_pet(pet.id)
            else:
                pet = self.profile_manager.add_pet(
                    name=name,
                    animal_type=animal_type,
                    breed=draft.get("breed", ""),
                    age=draft.get("age", ""),
                    weight=draft.get("weight", ""),
                    gender=draft.get("gender", ""),
                    activity_level=draft.get("activity_level", ""),
                    allergies=draft.get("allergies", ""),
                )
            self.pending_context = None
            return BotTurnResponse(
                reply=f"Nice! What would you like to know about {pet.name}?",
                intent="pet_profile_creation",
                active_pet=pet,
                follow_up_questions=self._suggested_questions(pet),
            )

        if mode == "onboarding_details":
            pet_id = ctx.get("pet_id")
            pet = self.profile_manager.get_pet(pet_id) if pet_id else self.profile_manager.get_active_pet()
            if pet is None:
                self.pending_context = None
                return self._handle_profile_creation(text, match)

            if expected == "breed":
                breed = entities.get("breed") or self._clean_bare_text(text)
                pet = self.profile_manager.update_pet(pet.id, breed=breed)
                if not pet.age:
                    self.pending_context = {
                        "mode": "onboarding_details",
                        "pet_id": pet.id,
                        "expected_field": "age",
                    }
                    pronoun = self._pronoun(pet)
                    return BotTurnResponse(
                        reply=f"I've updated {pet.name}'s profile. How old is {pronoun}?",
                        intent="pet_profile_update",
                        active_pet=pet,
                    )
                self.pending_context = None
                return BotTurnResponse(
                    reply=f"Great! {pet.name}'s profile has been updated.",
                    intent="pet_profile_update",
                    active_pet=pet,
                    follow_up_questions=self._suggested_questions(pet),
                )

            if expected == "age":
                age = entities.get("age") or self._clean_bare_text(text)
                pet = self.profile_manager.update_pet(pet.id, age=age)
                self.pending_context = None
                return BotTurnResponse(
                    reply=f"Great! {pet.name}'s profile has been updated.",
                    intent="pet_profile_update",
                    active_pet=pet,
                    follow_up_questions=self._suggested_questions(pet),
                )

        if mode == "collect_missing_for_query":
            pet = self.profile_manager.get_active_pet()
            target_intent = ctx.get("target_intent", "food_nutrition")
            original_text = ctx.get("original_text", "")
            remaining: List[str] = list(ctx.get("remaining_fields", []))

            # Extract value for expected field
            updates: Dict[str, str] = {}
            for k in ("animal_type", "age", "weight", "breed", "activity_level", "gender"):
                if k in entities and entities[k]:
                    updates[k] = entities[k]

            if expected and expected not in updates:
                cleaned_val = self._clean_bare_text(text)
                if expected == "animal_type":
                    updates["animal_type"] = normalize_animal_type(cleaned_val)
                elif expected == "activity_level":
                    updates["activity_level"] = normalize_activity_level(cleaned_val)
                elif cleaned_val:
                    updates[expected] = cleaned_val

            if pet is None:
                # Create an unnamed or named pet profile to store collected details
                pet_name = entities.get("name") or f"My {updates.get('animal_type', ctx.get('animal_type', 'Pet'))}"
                pet = self.profile_manager.add_pet(
                    name=pet_name,
                    animal_type=updates.get("animal_type", ctx.get("animal_type", "Dog")),
                    age=updates.get("age", ""),
                    weight=updates.get("weight", ""),
                    breed=updates.get("breed", ""),
                    activity_level=updates.get("activity_level", ""),
                )
            elif updates:
                pet = self.profile_manager.update_pet(pet.id, **updates)

            # Determine remaining missing fields
            still_missing = [f for f in remaining if not getattr(pet, f, "")]
            if still_missing:
                next_field = still_missing[0]
                self.pending_context = {
                    "mode": "collect_missing_for_query",
                    "target_intent": target_intent,
                    "original_text": original_text,
                    "expected_field": next_field,
                    "remaining_fields": still_missing,
                    "animal_type": pet.animal_type,
                }
                return BotTurnResponse(
                    reply=self._prompt_for_field(next_field, pet),
                    intent=target_intent,
                    active_pet=pet,
                )

            # All needed details collected -> answer original question!
            self.pending_context = None
            synthetic_match = IntentMatch(intent=target_intent, confidence=0.95)
            return self._execute_reasoning_response(original_text, synthetic_match, pet)

        self.pending_context = None
        return self._handle_knowledge_query(text, match)

    # ------------------------------------------------------------------
    # Knowledge query + inference engine execution
    # ------------------------------------------------------------------

    def _handle_knowledge_query(self, text: str, match: IntentMatch) -> BotTurnResponse:
        active_pet = self.profile_manager.get_active_pet()
        query_animal = match.entities.get("animal_type")

        # If user has no active pet and didn't mention species, ask for species first
        if active_pet is None and not query_animal:
            self.pending_context = {
                "mode": "collect_missing_for_query",
                "target_intent": match.intent,
                "original_text": text,
                "expected_field": "animal_type",
                "remaining_fields": ["animal_type"],
            }
            return BotTurnResponse(
                reply=(
                    "To give accurate guidance, what type of pet do you have "
                    "(for example, Dog, Cat, Rabbit, or Bird)?"
                ),
                intent=match.intent,
                active_pet=None,
            )

        # Build effective pet context (active pet, or temporary species profile if user asked about another species)
        effective_pet = active_pet
        if active_pet is None and query_animal:
            effective_pet = PetProfile(
                name=f"Your {query_animal}",
                animal_type=query_animal,
                age=match.entities.get("age", ""),
                weight=match.entities.get("weight", ""),
                activity_level=match.entities.get("activity_level", ""),
            )
        elif active_pet is not None and query_animal and query_animal != active_pet.animal_type:
            effective_pet = PetProfile(
                name=f"Your {query_animal}",
                animal_type=query_animal,
                age=match.entities.get("age", ""),
                weight=match.entities.get("weight", ""),
            )

        # Check if query requires missing fields (e.g. portion / quantity / weight management)
        missing_fields = self._required_missing_fields(text, match.intent, effective_pet)
        if missing_fields:
            first_field = missing_fields[0]
            self.pending_context = {
                "mode": "collect_missing_for_query",
                "target_intent": match.intent,
                "original_text": text,
                "expected_field": first_field,
                "remaining_fields": missing_fields,
                "animal_type": effective_pet.animal_type if effective_pet else "Dog",
            }
            if len(missing_fields) >= 2:
                readable = " and ".join(f.replace("_", " ") for f in missing_fields)
                species_label = (effective_pet.animal_type.lower() if effective_pet else "pet")
                intro = f"To provide relevant guidance, I need to know your {species_label}'s {readable}. "
            else:
                intro = ""
            return BotTurnResponse(
                reply=intro + self._prompt_for_field(first_field, effective_pet),
                intent=match.intent,
                active_pet=active_pet,
            )

        return self._execute_reasoning_response(text, match, effective_pet)

    def _execute_reasoning_response(
        self,
        text: str,
        match: IntentMatch,
        pet: Optional[PetProfile],
    ) -> BotTurnResponse:
        try:
            inf_result = self.inference_engine.reason(
                intent=match.intent,
                pet=pet,
                base_facts=self.base_facts,
                all_rules=self.rules,
            )
        except NotImplementedError:
            inf_result = self._fallback_rule_match(match.intent, pet)

        if not inf_result.matched_rules:
            return BotTurnResponse(
                reply=UNSUPPORTED_RESPONSE,
                intent=match.intent,
                active_pet=self.profile_manager.get_active_pet(),
            )

        advice_parts: List[str] = []
        for rule in inf_result.matched_rules:
            advice_parts.append(self._render_rule_advice(rule, pet, inf_result.substitutions))

        if match.intent in {"common_symptoms", "general_health", "age_related_care", "vaccination", "food_nutrition"}:
            advice_parts.append(f"\n_{EDUCATIONAL_DISCLAIMER}_")

        final_reply = "\n\n".join(advice_parts)
        explanation = build_explanation(
            intent=match.intent,
            pet=pet,
            inference_result=inf_result,
            final_conclusion=advice_parts[0],
        )
        self.last_explanation = explanation

        return BotTurnResponse(
            reply=final_reply,
            intent=match.intent,
            active_pet=self.profile_manager.get_active_pet(),
            explanation=explanation,
            follow_up_questions=self._suggested_questions(pet),
        )

    def _required_missing_fields(
        self,
        text: str,
        intent: str,
        pet: Optional[PetProfile],
    ) -> List[str]:
        """Identify fields needed to answer a specific question without re-asking stored values."""
        if pet is None:
            return ["animal_type"]
        lower = text.lower()
        needed: List[str] = []

        if intent == "food_nutrition" and any(
            kw in lower for kw in ("how much", "portion", "quantity", "amount", "grams", "cups")
        ):
            needed = ["age", "weight"]
        elif intent == "weight_management":
            needed = ["weight", "age"]

        return [f for f in needed if not getattr(pet, f, "")]

    def _fallback_rule_match(
        self,
        intent: str,
        pet: Optional[PetProfile],
    ) -> InferenceResult:
        """Transparent rule-condition matcher used while core inference stubs raise NotImplementedError."""
        pet_facts = facts_from_pet_profile(pet)
        all_facts = deduplicate_facts([*self.base_facts, *pet_facts])

        candidate_rules = [r for r in self.rules if intent in r.intents]
        if intent == "food_nutrition" and pet and pet.has_allergy():
            allergy_rule = next((r for r in self.rules if r.rule_id == "R5"), None)
            if allergy_rule and allergy_rule not in candidate_rules:
                candidate_rules.append(allergy_rule)

        matched_rules: List[Rule] = []
        combined_subs: Dict[str, str] = {}
        facts_used: List[Predicate] = []
        steps: List[ReasoningStep] = []

        for rule in candidate_rules:
            subs, used = self._match_conditions_simple(rule.conditions, all_facts)
            if subs is not None:
                matched_rules.append(rule)
                combined_subs.update(subs)
                facts_used.extend(used)
                steps.append(
                    ReasoningStep(
                        step_number=len(steps) + 1,
                        action="fallback_rule_match",
                        rule_id=rule.rule_id,
                        goal=str(rule.conclusion),
                        matched_facts=[str(f) for f in used],
                        substitution=subs,
                        derived_fact=self._substitute_pred_str(rule.conclusion, subs),
                        note="Matched via DialogueManager fallback (pending student implementation of unify/forward_chain/backward_chain).",
                    )
                )

        # If a specific life-stage rule didn't match because age wasn't provided yet,
        # match adult general rule for that species/intent where appropriate
        if not matched_rules and pet is not None and pet.life_stage() == "Unknown":
            augmented_facts = deduplicate_facts([*all_facts, Predicate("life_stage", (pet.name, "Adult"))])
            for rule in candidate_rules:
                subs, used = self._match_conditions_simple(rule.conditions, augmented_facts)
                if subs is not None:
                    matched_rules.append(rule)
                    combined_subs.update(subs)
                    facts_used.extend(used)
                    steps.append(
                        ReasoningStep(
                            step_number=len(steps) + 1,
                            action="fallback_rule_match",
                            rule_id=rule.rule_id,
                            goal=str(rule.conclusion),
                            matched_facts=[str(f) for f in used],
                            substitution=subs,
                            derived_fact=self._substitute_pred_str(rule.conclusion, subs),
                            note="Assumed Adult life stage because age is not yet recorded.",
                        )
                    )
                    break

        return InferenceResult(
            intent=intent,
            proved=bool(matched_rules),
            matched_rules=matched_rules,
            facts_used=deduplicate_facts(facts_used),
            derived_facts=[],
            substitutions=combined_subs,
            reasoning_steps=steps,
            engine_mode="rule_matcher_fallback_pending_student_inference",
        )

    def _match_conditions_simple(
        self,
        conditions: List[Predicate],
        facts: List[Predicate],
        subs: Optional[Dict[str, str]] = None,
        idx: int = 0,
    ) -> Tuple[Optional[Dict[str, str]], List[Predicate]]:
        """Backtracking condition matcher for the fallback path."""
        current_subs = dict(subs or {})
        if idx >= len(conditions):
            return current_subs, []

        cond = conditions[idx]
        for fact in facts:
            if fact.name != cond.name or len(fact.args) != len(cond.args):
                continue
            trial_subs = dict(current_subs)
            ok = True
            for c_arg, f_arg in zip(cond.args, fact.args):
                if is_variable(c_arg):
                    if c_arg in trial_subs and trial_subs[c_arg] != f_arg:
                        ok = False
                        break
                    trial_subs[c_arg] = f_arg
                elif c_arg != f_arg:
                    ok = False
                    break
            if ok:
                rest_subs, rest_used = self._match_conditions_simple(conditions, facts, trial_subs, idx + 1)
                if rest_subs is not None:
                    return rest_subs, [fact, *rest_used]
        return None, []

    @staticmethod
    def _substitute_pred_str(pred: Predicate, subs: Dict[str, str]) -> str:
        args = ", ".join(subs.get(a, a) for a in pred.args)
        return f"{pred.name}({args})"

    @staticmethod
    def _render_rule_advice(
        rule: Rule,
        pet: Optional[PetProfile],
        subs: Dict[str, str],
    ) -> str:
        ctx = _SafeTemplateDict()
        if pet is not None:
            ctx.update(
                {
                    "pet": pet.name,
                    "animal_type": pet.animal_type,
                    "breed": pet.breed or pet.animal_type,
                    "age": pet.age or "unspecified age",
                    "life_stage": pet.life_stage(),
                    "weight": pet.weight or "current body weight",
                    "activity_level": pet.activity_level or "Moderate",
                    "allergies": pet.allergies or "none recorded",
                    "food_preferences": pet.food_preferences or "none recorded",
                    "vaccination_info": pet.vaccination_info or "Not yet recorded in profile",
                }
            )
        for k, v in subs.items():
            clean_key = k.lstrip("?")
            ctx[clean_key] = v
        return rule.advice_template.format_map(ctx)

    @staticmethod
    def _prompt_for_field(field_name: str, pet: Optional[PetProfile]) -> str:
        pronoun = DialogueManager._pronoun(pet)
        prompts = {
            "animal_type": "What type of pet do you have (Dog, Cat, Rabbit, Bird, or Other)?",
            "age": f"How old is {pronoun}?",
            "weight": f"What is {pronoun} current weight?" if pronoun in {"your pet's"} else f"What is {'his' if pronoun == 'he' else 'her' if pronoun == 'she' else 'their'} current weight?",
            "breed": f"What breed is {pet.name if pet else 'your pet'}?",
            "activity_level": f"What is {pet.name if pet else 'your pet'}'s activity level (Low, Moderate, or High)?",
        }
        return prompts.get(field_name, f"Could you share {field_name.replace('_', ' ')}?")

    @staticmethod
    def _pronoun(pet: Optional[PetProfile]) -> str:
        if pet is None:
            return "your pet"
        g = (pet.gender or "").strip().lower()
        if g == "male":
            return "he"
        if g == "female":
            return "she"
        return pet.name or "your pet"

    @staticmethod
    def _extract_bare_name(text: str) -> str:
        cleaned = re.sub(r"^(?:his|her|its|the)?\s*name\s+is\s+", "", text.strip(), flags=re.I)
        cleaned = cleaned.strip(" .!?\"'")
        if cleaned and len(cleaned.split()) <= 3:
            return cleaned.title()
        return ""

    @staticmethod
    def _clean_bare_text(text: str) -> str:
        cleaned = re.sub(r"^(?:it\s+is|he\s+is|she\s+is|they\s+are|breed\s+is)\s+", "", text.strip(), flags=re.I)
        return cleaned.strip(" .!?")

    @staticmethod
    def _suggested_questions(pet: Optional[PetProfile]) -> List[str]:
        if pet is None:
            return [
                "My dog's name is Bruno",
                "What should I feed a puppy?",
                "What foods are toxic to dogs?",
                "How much exercise does a cat need?",
            ]
        return [
            f"What food is suitable for {pet.name}?",
            f"How much exercise does {pet.name} need?",
            f"What grooming routine fits {pet.name}?",
            f"What vaccinations does {pet.name} need?",
        ]
