"""Pet health safety guardrails, emergency triage detection, and veterinary disclaimers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Pattern, Tuple


EDUCATIONAL_DISCLAIMER = (
    "Note: I am an educational pet-care assistant, not a veterinarian. "
    "This guidance is for general pet care and does not replace a professional veterinary exam."
)


@dataclass
class SafetyAssessment:
    """Outcome of screening a user message for medical/emergency risks."""

    is_emergency: bool = False
    is_restricted_medical_request: bool = False
    matched_triggers: List[str] = None
    warning_message: str = ""

    def __post_init__(self) -> None:
        if self.matched_triggers is None:
            self.matched_triggers = []


class SafetyGuard:
    """Detects life-threatening symptoms and prohibited diagnostic/prescription requests."""

    def __init__(self) -> None:
        self._emergency_patterns: List[Tuple[str, Pattern[str]]] = [
            ("breathing difficulty", re.compile(r"\b(?:difficulty\s+breathing|trouble\s+breathing|gasping|choking|not\s+breathing|blue\s+gums)\b", re.I)),
            ("seizure or collapse", re.compile(r"\b(?:seizure|convulsion|collaps(?:ed|ing)|unconscious|unresponsive|fainted)\b", re.I)),
            ("suspected poisoning", re.compile(r"\b(?:poison(?:ed|ing)?|swallowed\s+(?:bleach|antifreeze|rat\s+poison|medication|pills)|ate\s+(?:chocolate|grapes|raisins|xylitol|lilies|onion|garlic|avocado))\b", re.I)),
            ("severe bleeding or trauma", re.compile(r"\b(?:heavy\s+bleeding|bleeding\s+heavily|hit\s+by\s+a?\s*car|broken\s+bone|severe\s+injury)\b", re.I)),
            ("bloat or repeated vomiting", re.compile(r"\b(?:swollen\s+(?:hard\s+)?stomach|distended\s+abdomen|retching|vomiting\s+(?:blood|repeatedly|non[- ]?stop)|bloody\s+(?:stool|diarrhea|vomit))\b", re.I)),
            ("urinary blockage", re.compile(r"\b(?:cannot\s+urinate|straining\s+to\s+pee|blocked\s+bladder)\b", re.I)),
        ]

        self._medical_restriction_patterns: List[Tuple[str, Pattern[str]]] = [
            ("diagnosis request", re.compile(r"\b(?:diagnose|what\s+disease\s+does|tell\s+me\s+if\s+(?:he|she|it|my\s+pet)\s+has\s+[a-z]+|confirm\s+if\s+it\s+is)\b", re.I)),
            ("medication prescription", re.compile(r"\b(?:prescribe|which\s+(?:antibiotic|medicine|medication|painkiller|drug)\s+should\s+i\s+give|give\s+(?:human\s+)?(?:ibuprofen|paracetamol|tylenol|aspirin|amoxicillin))\b", re.I)),
            ("dosage change", re.compile(r"\b(?:change\s+(?:the\s+)?(?:dose|dosage)|increase\s+(?:the\s+)?dose|decrease\s+(?:the\s+)?dose|how\s+many\s+mg\s+of|dosage\s+for)\b", re.I)),
        ]

    def assess(self, text: str) -> SafetyAssessment:
        """Evaluate user text for emergencies or prohibited medical advice requests."""
        cleaned = (text or "").strip()
        if not cleaned:
            return SafetyAssessment()

        emergency_hits = [label for label, pat in self._emergency_patterns if pat.search(cleaned)]
        if emergency_hits:
            return SafetyAssessment(
                is_emergency=True,
                matched_triggers=emergency_hits,
                warning_message=(
                    "EMERGENCY WARNING: The symptoms or exposure you described "
                    f"({', '.join(emergency_hits)}) may be life-threatening. "
                    "Please contact an emergency veterinarian or animal poison control center immediately. "
                    "Do not wait to see if symptoms improve and do not give human medications without veterinary direction."
                ),
            )

        restriction_hits = [label for label, pat in self._medical_restriction_patterns if pat.search(cleaned)]
        if restriction_hits:
            return SafetyAssessment(
                is_restricted_medical_request=True,
                matched_triggers=restriction_hits,
                warning_message=(
                    "Safety Notice: I cannot diagnose medical conditions, prescribe medications, "
                    "or recommend medication dosage changes. Many human medicines (such as ibuprofen, "
                    "acetaminophen/paracetamol, and aspirin) can be toxic to pets. Please consult a "
                    "licensed veterinarian for an accurate diagnosis and safe treatment plan."
                ),
            )

        return SafetyAssessment()
