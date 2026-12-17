"""Rule-based Intent Recognition and Entity Extraction using Regex and Keywords."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Pattern, Tuple

from pet_profiles.profile_manager import normalize_activity_level, normalize_animal_type

ALL_INTENTS: Tuple[str, ...] = (
    "greetings",
    "goodbye",
    "pet_profile_creation",
    "pet_profile_update",
    "pet_information",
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
    "why_question",
    "unknown",
)

INTENT_DISPLAY_NAMES: Dict[str, str] = {
    "greetings": "Greetings",
    "goodbye": "Goodbye",
    "pet_profile_creation": "Pet Profile Creation",
    "pet_profile_update": "Pet Profile Update",
    "pet_information": "Pet Information",
    "food_nutrition": "Food and Nutrition",
    "exercise": "Exercise Requirements",
    "grooming": "Grooming",
    "vaccination": "Vaccination",
    "general_health": "General Health",
    "common_symptoms": "Common Symptoms",
    "hygiene": "Hygiene",
    "behaviour": "Behaviour",
    "training": "Training",
    "pet_safety": "Pet Safety",
    "age_related_care": "Age-Related Care",
    "weight_management": "Weight Management",
    "sleep_rest": "Sleep and Rest",
    "dental_care": "Dental Care",
    "why_question": "Why Question (Explanation)",
    "unknown": "Unknown Question",
}


@dataclass
class IntentMatch:
    """Result of intent recognition and entity extraction on a user message."""

    intent: str
    confidence: float
    matched_patterns: List[str] = field(default_factory=list)
    entities: Dict[str, str] = field(default_factory=dict)
    mentioned_pet_name: Optional[str] = None


class IntentRecognizer:
    """Offline regex + keyword intent classifier supporting 21 distinct intents."""

    def __init__(self) -> None:
        self._intent_rules: List[Tuple[str, int, List[Pattern[str]]]] = self._compile_patterns()

    @staticmethod
    def _compile_patterns() -> List[Tuple[str, int, List[Pattern[str]]]]:
        def comp(patterns: List[str]) -> List[Pattern[str]]:
            return [re.compile(p, re.IGNORECASE) for p in patterns]

        return [
            (
                "why_question",
                100,
                comp(
                    [
                        r"^\s*why\b[?!.]*$",
                        r"\bwhy\s+(?:did|do|would|are|is)\s+(?:you|that|this)\b",
                        r"\bwhy\s+(?:recommend|suggest|say|choose|pick)\b",
                        r"\bhow\s+did\s+you\s+(?:reach|get|arrive|deduce|know|decide)\b",
                        r"\bwhich\s+rule(?:s)?\s+(?:did\s+you\s+use|applied|matched|triggered)\b",
                        r"\bexplain\s+(?:your\s+)?(?:reasoning|answer|logic|rules|why)\b",
                        r"\bshow\s+(?:the\s+)?(?:reasoning|explanation|rules|facts)\b",
                    ]
                ),
            ),
            (
                "greetings",
                90,
                comp(
                    [
                        r"^\s*(?:hi|hello|hey|hola|namaste|howdy|greetings|yo)\b[!.,\s]*$",
                        r"\b(?:good\s+(?:morning|afternoon|evening))\b",
                        r"^\s*(?:hi|hello|hey)\s+(?:there|assistant|bot|pet\s*assistant)\b",
                    ]
                ),
            ),
            (
                "goodbye",
                90,
                comp(
                    [
                        r"^\s*(?:bye|goodbye|see\s+you(?:\s+later)?|take\s+care|cya|farewell|exit|quit)\b",
                        r"\b(?:thanks?,?\s*bye|see\s+you\s+later|talk\s+to\s+you\s+later|have\s+a\s+(?:good|nice)\s+(?:day|night)|goodbye)\b",
                    ]
                ),
            ),
            (
                "pet_profile_creation",
                85,
                comp(
                    [
                        r"\bmy\s+(?:dog|puppy|cat|kitten|rabbit|bunny|bird|parrot|pet)(?:'s)?\s+name\s+is\s+[A-Za-z]+\b",
                        r"\bi\s+have\s+a\s+(?:new\s+)?(?:dog|puppy|cat|kitten|rabbit|bunny|bird|parrot|pet)\b",
                        r"\b(?:add|create|register|make|new)\s+(?:a\s+)?(?:pet|profile)\b",
                        r"\bnamed\s+[A-Za-z]+\b",
                        r"\bcall(?:ed)?\s+[A-Za-z]+\b",
                        r"\bmy\s+(?:dog|puppy|cat|kitten|rabbit|bunny|bird|parrot)\s+is\s+\d+\s*(?:years?|yrs?|months?|mos?|weeks?)\s+old\b",
                    ]
                ),
            ),
            (
                "pet_profile_update",
                80,
                comp(
                    [
                        r"\b(?:update|change|edit|set|modify|save|record)\s+(?:my\s+pet(?:'s)?|[A-Za-z]+(?:'s)?|the)?\s*(?:breed|age|weight|gender|activity|allergies?|food|health|vaccin|routine|notes?|name)\b",
                        r"\b(?:his|her|its|my\s+(?:dog|cat|rabbit|bird|pet)'s)\s+(?:breed|age|weight|gender|activity\s+level|allergies?|routine)\s+(?:is|are)\b",
                        r"\b(?:he|she|it)\s+is\s+(?:a\s+|an\s+)?(?:\d+\s*(?:years?|yrs?|months?|mos?|kg|g|lbs?|pounds?)|male|female|very\s+active|active|calm|lazy)\b",
                        r"\b(?:he|she|it|my\s+pet)\s+(?:weighs?|is\s+allergic\s+to|has\s+(?:an?\s+)?allergy\s+to|likes?|prefers?)\b",
                        r"\bswitch\s+(?:to|pet\s+to)\s+[A-Za-z]+\b",
                    ]
                ),
            ),
            (
                "pet_information",
                78,
                comp(
                    [
                        r"\b(?:show|view|tell\s+me|what\s+(?:is|are)|describe|summarize)\s+(?:about\s+)?(?:my\s+pet|[A-Za-z]+(?:'s)?)\s*(?:profile|details|info|information|breed|age|weight|allergies|vaccinations?|routine)\b",
                        r"\btell\s+me\s+about\s+(?:my\s+pet|[A-Z][a-z]+)\b",
                        r"\bwho\s+is\s+(?:my\s+)?(?:active|selected|current)\s+pet\b",
                        r"\bwhat\s+do\s+you\s+know\s+about\s+(?:my\s+pet|[A-Za-z]+)\b",
                    ]
                ),
            ),
            (
                "common_symptoms",
                76,
                comp(
                    [
                        r"\b(?:vomit(?:ing)?|diarrhea|loose\s+stool|letharg(?:ic|y)|limp(?:ing)?|cough(?:ing)?|sneez(?:ing)?|itch(?:ing|y)|scratching|rash|fever|bleeding|seizure|not\s+eating|loss\s+of\s+appetite|breathing\s+(?:hard|fast|trouble|difficulty)|swollen|ear\s+infection|watery\s+eyes|trembling|shaking|poison(?:ed)?|ate\s+chocolate|ate\s+grapes)\b",
                        r"\b(?:symptom|sick|ill|unwell|hurt|injured|pain|whining|crying\s+in\s+pain)\b",
                    ]
                ),
            ),
            (
                "pet_safety",
                75,
                comp(
                    [
                        r"\b(?:safe(?:ty)?|toxic|poison(?:ous)?|dangerous|harmful|emergency|first\s+aid|can\s+(?:dogs?|cats?|rabbits?|birds?|[A-Za-z]+)\s+eat\s+(?:chocolate|grapes|onions|garlic|avocado|xylitol|lilies)|chocolate|grapes|lilies|avocado|xylitol)\b",
                        r"\b(?:hazard|pet[- ]?proof|heatstroke|cold\s+weather|fireworks)\b",
                    ]
                ),
            ),
            (
                "dental_care",
                74,
                comp(
                    [
                        r"\b(?:teeth|tooth|dental|brush(?:ing)?\s+teeth|bad\s+breath|tartar|plaque|gums?|chew\s+sticks?|oral\s+(?:care|hygiene|health))\b",
                    ]
                ),
            ),
            (
                "weight_management",
                73,
                comp(
                    [
                        r"\b(?:overweight|underweight|obese|obesity|weight\s+(?:loss|gain|management|control)|lose\s+weight|gain\s+weight|healthy\s+weight|body\s+condition|calorie(?:s)?|portion\s+control)\b",
                    ]
                ),
            ),
            (
                "sleep_rest",
                72,
                comp(
                    [
                        r"\b(?:sleep(?:ing)?|nap(?:ping)?|bedtime|rest(?:ing)?|bed|crate\s+at\s+night|how\s+much\s+sleep|hours\s+of\s+sleep|insomnia|night\s+waking)\b",
                    ]
                ),
            ),
            (
                "food_nutrition",
                70,
                comp(
                    [
                        r"\b(?:feed|feeding|food|diet|nutrition|meal(?:s)?|kibble|wet\s+food|treats?|eat|eating|hungry|protein|hay|pellets|portion|how\s+much\s+(?:should\s+i\s+)?(?:feed|give))\b",
                        r"\bwhat\s+(?:should|can)\s+(?:i\s+feed|my\s+\w+\s+eat)\b",
                        r"\b(?:which|best|good|suitable|healthy)\s+(?:food|diet|meals?)\b",
                    ]
                ),
            ),
            (
                "exercise",
                70,
                comp(
                    [
                        r"\b(?:exercise|walk(?:ing|s)?|run(?:ning)?|play(?:time|ing)?|activity|physical\s+activity|workout|fetch|enrichment|how\s+much\s+exercise|stay\s+active)\b",
                    ]
                ),
            ),
            (
                "grooming",
                70,
                comp(
                    [
                        r"\b(?:groom(?:ing)?|bath(?:e|ing)?|wash(?:ing)?\s+(?:my\s+)?(?:dog|cat|rabbit|bird|pet)|brush(?:ing)?\s+(?:coat|fur|hair)?|nail(?:s)?\s+(?:trim|clip|cut)|shedding|matting|hairball|ear\s+clean|coat\s+care|feather(?:s)?)\b",
                    ]
                ),
            ),
            (
                "vaccination",
                70,
                comp(
                    [
                        r"\b(?:vaccin(?:e|es|ation|ated|ations)|shot(?:s)?|booster(?:s)?|immunization|rabies|dhpp|fvrcp|parvo|distemper|rhdv)\b",
                    ]
                ),
            ),
            (
                "hygiene",
                68,
                comp(
                    [
                        r"\b(?:hygiene|clean(?:ing|liness)?|sanitiz|litter\s+box|cage\s+clean|bowl(?:s)?\s+wash|bedding\s+wash|odor|smell|disinfect|flea|tick|deworm)\b",
                    ]
                ),
            ),
            (
                "training",
                68,
                comp(
                    [
                        r"\b(?:train(?:ing)?|obedience|sit|stay|recall|potty\s+train|house\s+train|litter\s+train|leash\s+train|clicker|commands?|crate\s+train|teach)\b",
                    ]
                ),
            ),
            (
                "behaviour",
                68,
                comp(
                    [
                        r"\b(?:behavio(?:u)?r|bark(?:ing)?|meow(?:ing)?|bite|biting|nipping|scratch(?:ing)?\s+furniture|chew(?:ing)?\s+(?:shoes|furniture)|anxiety|separation|aggressive|aggression|fearful|scared|hyperactive|bored(?:om)?|hiding)\b",
                    ]
                ),
            ),
            (
                "age_related_care",
                66,
                comp(
                    [
                        r"\b(?:puppy\s+care|kitten\s+care|senior\s+(?:dog|cat|rabbit|bird|pet)|old(?:er)?\s+(?:dog|cat|pet)|aging|life\s+stage|geriatric|joint\s+care\s+for\s+senior)\b",
                    ]
                ),
            ),
            (
                "general_health",
                60,
                comp(
                    [
                        r"\b(?:health|healthy|wellness|checkup|check[- ]?up|vet(?:erinarian)?\s+visit|preventive|care\s+tips|how\s+to\s+take\s+care|daily\s+care|routine\s+care)\b",
                    ]
                ),
            ),
        ]

    def extract_entities(
        self,
        text: str,
        known_pet_names: Optional[Iterable[str]] = None,
    ) -> Tuple[Dict[str, str], Optional[str]]:
        """Extract pet profile attributes and mentioned pet names from text."""
        entities: Dict[str, str] = {}
        mentioned_name: Optional[str] = None
        cleaned = text.strip()

        if known_pet_names:
            for pet_name in known_pet_names:
                if re.search(rf"\b{re.escape(pet_name)}\b", cleaned, re.IGNORECASE):
                    mentioned_name = pet_name
                    break

        # Name extraction
        name_patterns = [
            r"(?:my\s+(?:dog|puppy|cat|kitten|rabbit|bunny|bird|parrot|pet)(?:'s)?\s+name\s+is)\s+([A-Za-z][A-Za-z0-9_-]{1,25})",
            r"(?:named|called)\s+([A-Za-z][A-Za-z0-9_-]{1,25})",
            r"(?:switch\s+(?:to|pet\s+to))\s+([A-Za-z][A-Za-z0-9_-]{1,25})",
        ]
        for pat in name_patterns:
            m = re.search(pat, cleaned, re.IGNORECASE)
            if m:
                candidate = m.group(1).strip().title()
                if candidate.lower() not in {"is", "a", "an", "the", "my"}:
                    entities["name"] = candidate
                    break

        # Animal type extraction
        animal_match = re.search(
            r"\b(dog|puppy|canine|cat|kitten|feline|rabbit|bunny|bird|parrot|budgie|cockatiel|canary|hamster|guinea\s+pig|turtle|fish)\b",
            cleaned,
            re.IGNORECASE,
        )
        if animal_match:
            entities["animal_type"] = normalize_animal_type(animal_match.group(1))

        # Age extraction
        age_match = re.search(
            r"\b(\d+(?:\.\d+)?)\s*(years?|yrs?|months?|mos?|weeks?|wks?)(?:\s+old)?\b",
            cleaned,
            re.IGNORECASE,
        )
        if age_match:
            num = age_match.group(1)
            unit = age_match.group(2).lower()
            if unit.startswith("yr") or unit.startswith("year"):
                norm_unit = "year" if num == "1" else "years"
            elif unit.startswith("mo"):
                norm_unit = "month" if num == "1" else "months"
            else:
                norm_unit = "week" if num == "1" else "weeks"
            entities["age"] = f"{num} {norm_unit}"

        # Weight extraction
        weight_match = re.search(
            r"\b(\d+(?:\.\d+)?)\s*(kg|kgs|kilograms?|g|grams?|lbs?|pounds?)\b",
            cleaned,
            re.IGNORECASE,
        )
        if weight_match:
            entities["weight"] = f"{weight_match.group(1)} {weight_match.group(2).lower()}"

        # Gender extraction
        gender_match = re.search(r"\b(male|female|boy|girl)\b", cleaned, re.IGNORECASE)
        if gender_match:
            g = gender_match.group(1).lower()
            entities["gender"] = "Male" if g in {"male", "boy"} else "Female"

        # Activity level extraction
        act_match = re.search(
            r"\b(very\s+active|high\s+activity|highly\s+active|energetic|hyper|moderate(?:ly)?\s+active|medium\s+activity|low\s+activity|sedentary|calm|lazy)\b",
            cleaned,
            re.IGNORECASE,
        )
        if act_match:
            raw_act = act_match.group(1).lower()
            if any(w in raw_act for w in ("high", "very", "energetic", "hyper")):
                entities["activity_level"] = "High"
            elif any(w in raw_act for w in ("moderate", "medium")):
                entities["activity_level"] = "Moderate"
            else:
                entities["activity_level"] = "Low"
        elif re.search(r"\bactivity\s+level\s+(?:is\s+)?(low|moderate|high)\b", cleaned, re.IGNORECASE):
            m = re.search(r"\bactivity\s+level\s+(?:is\s+)?(low|moderate|high)\b", cleaned, re.IGNORECASE)
            if m:
                entities["activity_level"] = normalize_activity_level(m.group(1))

        # Breed extraction
        breed_match = re.search(
            r"\bbreed\s+(?:is\s+)?([A-Za-z][A-Za-z\s-]{1,35}?)(?:[.,!]|$|\band\b)",
            cleaned,
            re.IGNORECASE,
        )
        if breed_match:
            entities["breed"] = breed_match.group(1).strip().title()

        # Allergy extraction
        allergy_match = re.search(
            r"\b(?:allergic\s+to|allergies?\s*(?:is|are|:)?|allergy\s+to)\s+([A-Za-z][A-Za-z,\s-]{1,40}?)(?:[.!]|$)",
            cleaned,
            re.IGNORECASE,
        )
        if allergy_match:
            entities["allergies"] = allergy_match.group(1).strip().title()

        return entities, mentioned_name

    def recognize(
        self,
        text: str,
        known_pet_names: Optional[Iterable[str]] = None,
    ) -> IntentMatch:
        """Classify user text into one of the 21 supported intents with entities."""
        cleaned = (text or "").strip()
        if not cleaned:
            return IntentMatch(intent="unknown", confidence=0.0)

        entities, mentioned_name = self.extract_entities(cleaned, known_pet_names)

        best_intent = "unknown"
        best_score = 0
        best_patterns: List[str] = []

        for intent, base_priority, compiled_patterns in self._intent_rules:
            hits = [pat.pattern for pat in compiled_patterns if pat.search(cleaned)]
            if not hits:
                continue
            score = base_priority + len(hits) * 5
            # If user explicitly asks a care question (e.g. "What food for Bruno?"),
            # prefer the care intent over pet_profile_creation/update.
            if intent == "pet_profile_creation" and any(
                k in cleaned.lower()
                for k in ("what", "which", "how", "should", "suggest", "recommend", "feed", "diet", "exercise", "groom", "vaccine")
            ):
                score -= 25
            if score > best_score:
                best_score = score
                best_intent = intent
                best_patterns = hits

        if best_intent == "unknown" and entities:
            # Bare entity answers like "Golden Retriever." or "3 years." or "20 kg."
            if "name" in entities and "animal_type" in entities:
                best_intent = "pet_profile_creation"
                best_score = 60
            else:
                best_intent = "pet_profile_update"
                best_score = 55

        confidence = min(0.99, round(best_score / 110.0, 2)) if best_score > 0 else 0.15
        return IntentMatch(
            intent=best_intent,
            confidence=confidence,
            matched_patterns=best_patterns,
            entities=entities,
            mentioned_pet_name=mentioned_name,
        )
