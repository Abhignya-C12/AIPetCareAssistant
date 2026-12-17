"""Explainable AI formatting for rule-based reasoning and 'Why?' queries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from chatbot.inference_engine import InferenceResult
from chatbot.intent_recognition import INTENT_DISPLAY_NAMES
from pet_profiles.profile_manager import PetProfile


@dataclass
class ExplanationReport:
    """Complete structured explanation attached to a chatbot answer."""

    detected_intent: str
    intent_label: str
    pet_info: Dict[str, str] = field(default_factory=dict)
    facts_used: List[str] = field(default_factory=list)
    rules_activated: List[Dict[str, str]] = field(default_factory=list)
    substitutions: Dict[str, str] = field(default_factory=dict)
    reasoning_steps: List[str] = field(default_factory=list)
    final_conclusion: str = ""
    engine_mode: str = "custom_inference_engine"

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report into JSON-friendly dictionary."""
        return {
            "detected_intent": self.detected_intent,
            "intent_label": self.intent_label,
            "pet_info": self.pet_info,
            "facts_used": self.facts_used,
            "rules_activated": self.rules_activated,
            "substitutions": self.substitutions,
            "reasoning_steps": self.reasoning_steps,
            "final_conclusion": self.final_conclusion,
            "engine_mode": self.engine_mode,
        }


def build_explanation(
    intent: str,
    pet: Optional[PetProfile],
    inference_result: InferenceResult,
    final_conclusion: str,
) -> ExplanationReport:
    """Build an ExplanationReport from an InferenceResult and active PetProfile."""
    pet_info: Dict[str, str] = {}
    if pet is not None:
        pet_info = {
            "Name": pet.name,
            "Animal Type": pet.animal_type,
            "Breed": pet.breed or "Not specified",
            "Age": pet.age or "Not specified",
            "Life Stage": pet.life_stage(),
            "Weight": pet.weight or "Not specified",
            "Activity Level": pet.activity_level or "Not specified",
            "Allergies": pet.allergies or "None recorded",
        }

    rules_activated = [
        {
            "rule_id": rule.rule_id,
            "category": rule.category,
            "conclusion": rule.formatted_conclusion(),
            "conditions": ", ".join(rule.formatted_conditions()),
            "explanation": rule.explanation,
        }
        for rule in inference_result.matched_rules
    ]

    steps: List[str] = []
    for step in inference_result.reasoning_steps:
        detail = f"Step {step.step_number} [{step.action}]"
        if step.rule_id:
            detail += f" Rule {step.rule_id}"
        if step.goal:
            detail += f" | Goal: {step.goal}"
        if step.matched_facts:
            detail += f" | Matched facts: {', '.join(step.matched_facts)}"
        if step.substitution:
            detail += f" | Bindings: {step.substitution}"
        if step.derived_fact:
            detail += f" | Derived: {step.derived_fact}"
        if step.note:
            detail += f" — {step.note}"
        steps.append(detail)

    return ExplanationReport(
        detected_intent=intent,
        intent_label=INTENT_DISPLAY_NAMES.get(intent, intent),
        pet_info=pet_info,
        facts_used=[str(f) for f in inference_result.facts_used],
        rules_activated=rules_activated,
        substitutions=dict(inference_result.substitutions),
        reasoning_steps=steps,
        final_conclusion=final_conclusion,
        engine_mode=inference_result.engine_mode,
    )


def format_why_response(report: Optional[ExplanationReport]) -> str:
    """Render a clear conversational explanation for 'Why?' or 'Which rule?' questions."""
    if report is None:
        return (
            "Ask me a pet-care question first (for example about food, exercise, grooming, "
            "or vaccinations), and then ask 'Why?' to inspect the exact facts, rules, and "
            "reasoning steps used."
        )

    lines: List[str] = [
        "Here is how I reached my previous recommendation:",
        f"- **Detected Intent:** {report.intent_label} (`{report.detected_intent}`)",
    ]

    if report.pet_info:
        pet_bits = ", ".join(f"{k}: {v}" for k, v in report.pet_info.items() if v != "Not specified")
        lines.append(f"- **Relevant Pet Information:** {pet_bits}")

    if report.facts_used:
        lines.append(f"- **Facts Used:** {', '.join(f'`{f}`' for f in report.facts_used[:10])}")

    if report.rules_activated:
        rule_desc = ", ".join(f"**{r['rule_id']}** ({r['category']})" for r in report.rules_activated)
        lines.append(f"- **Rule IDs Activated:** {rule_desc}")
        for r in report.rules_activated:
            lines.append(f"  - **{r['rule_id']}**: {r['explanation']}")
    else:
        lines.append("- **Rule IDs Activated:** None")

    if report.substitutions:
        subs_text = ", ".join(f"`{k} = {v}`" for k, v in report.substitutions.items())
        lines.append(f"- **Variable Substitutions:** {subs_text}")

    if report.reasoning_steps:
        lines.append("- **Reasoning Steps:**")
        for s in report.reasoning_steps[:8]:
            lines.append(f"  - {s}")

    lines.append(f"- **Final Conclusion:** {report.final_conclusion}")
    return "\n".join(lines)
