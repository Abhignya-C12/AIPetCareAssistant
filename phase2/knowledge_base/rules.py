"""Structured logical rule models and loader for the pet-care knowledge base."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from .facts import DEFAULT_KB_PATH, Predicate


@dataclass
class Rule:
    """Represents a domain rule with logical conditions, conclusion, and explanation."""

    rule_id: str
    category: str
    intents: List[str]
    conditions: List[Predicate]
    conclusion: Predicate
    explanation: str
    advice_template: str
    required_profile_fields: List[str] = field(default_factory=list)
    safety_level: str = "educational"

    def formatted_conditions(self) -> List[str]:
        """Return human-readable predicate strings for conditions."""
        return [str(cond) for cond in self.conditions]

    def formatted_conclusion(self) -> str:
        """Return human-readable predicate string for the conclusion."""
        return str(self.conclusion)


def load_rules(kb_path: Optional[Path] = None) -> List[Rule]:
    """Load all domain rules from knowledge_data.json."""
    path = Path(kb_path) if kb_path else DEFAULT_KB_PATH
    data = json.loads(path.read_text(encoding="utf-8"))
    rules: List[Rule] = []
    for item in data.get("rules", []):
        conditions = [Predicate.from_sequence(c) for c in item["conditions"]]
        conclusion = Predicate.from_sequence(item["conclusion"])
        rules.append(
            Rule(
                rule_id=item["rule_id"],
                category=item["category"],
                intents=list(item.get("intents", [])),
                conditions=conditions,
                conclusion=conclusion,
                explanation=item["explanation"],
                advice_template=item["advice_template"],
                required_profile_fields=list(item.get("required_profile_fields", [])),
                safety_level=item.get("safety_level", "educational"),
            )
        )
    return rules


def get_categories(kb_path: Optional[Path] = None) -> List[str]:
    """Return ordered list of knowledge-base categories."""
    path = Path(kb_path) if kb_path else DEFAULT_KB_PATH
    data = json.loads(path.read_text(encoding="utf-8"))
    return list(data.get("categories", []))


def get_rules_by_category(category: str, kb_path: Optional[Path] = None) -> List[Rule]:
    """Filter rules belonging to a specific knowledge category."""
    return [rule for rule in load_rules(kb_path) if rule.category.lower() == category.strip().lower()]
