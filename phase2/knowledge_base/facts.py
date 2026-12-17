"""Structured logical facts representation and pet-profile fact generator."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

from pet_profiles.profile_manager import PetProfile

DEFAULT_KB_PATH = Path(__file__).resolve().parent / "knowledge_data.json"


@dataclass(frozen=True)
class Predicate:
    """Immutable logical predicate/atom such as pet_type(Bruno, Dog)."""

    name: str
    args: Tuple[str, ...]

    def __str__(self) -> str:
        joined = ", ".join(self.args)
        return f"{self.name}({joined})"

    def to_list(self) -> List[str]:
        """Serialize predicate as [name, arg1, arg2, ...]."""
        return [self.name, *self.args]

    @classmethod
    def from_sequence(cls, seq: Sequence[str]) -> "Predicate":
        """Build Predicate from [name, arg1, ...]."""
        if not seq:
            raise ValueError("Predicate sequence cannot be empty.")
        return cls(name=str(seq[0]), args=tuple(str(a) for a in seq[1:]))


def parse_predicate(text: str) -> Predicate:
    """Parse a string like 'pet_type(Bruno, Dog)' into a Predicate object."""
    match = re.match(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*)\)\s*$", text)
    if not match:
        raise ValueError(f"Invalid predicate syntax: {text!r}")
    name = match.group(1)
    raw_args = match.group(2).strip()
    args = tuple(part.strip() for part in raw_args.split(",")) if raw_args else ()
    return Predicate(name=name, args=args)


def load_base_facts(kb_path: Optional[Path] = None) -> List[Predicate]:
    """Load static domain facts from knowledge_data.json."""
    path = Path(kb_path) if kb_path else DEFAULT_KB_PATH
    data = json.loads(path.read_text(encoding="utf-8"))
    facts: List[Predicate] = []
    for item in data.get("base_facts", []):
        facts.append(Predicate(name=item["predicate"], args=tuple(str(a) for a in item["args"])))
    return facts


def facts_from_pet_profile(pet: Optional[PetProfile]) -> List[Predicate]:
    """Convert a PetProfile instance into ground logical facts for inference."""
    if pet is None:
        return []

    pet_name = pet.name or "CurrentPet"
    facts: List[Predicate] = [
        Predicate("pet_name", (pet_name,)),
        Predicate("pet_type", (pet_name, pet.animal_type or "Other")),
    ]

    if pet.breed:
        facts.append(Predicate("breed", (pet_name, pet.breed)))
    if pet.age:
        facts.append(Predicate("age_recorded", (pet_name, pet.age)))
    stage = pet.life_stage()
    if stage != "Unknown":
        facts.append(Predicate("life_stage", (pet_name, stage)))
    if pet.weight:
        facts.append(Predicate("weight_recorded", (pet_name, "Yes")))
        facts.append(Predicate("weight_value", (pet_name, pet.weight)))
        size_cat = pet.size_category()
        if size_cat != "Unknown":
            facts.append(Predicate("size_category", (pet_name, size_cat)))
    if pet.gender:
        facts.append(Predicate("gender", (pet_name, pet.gender)))
    if pet.activity_level:
        facts.append(Predicate("activity_level", (pet_name, pet.activity_level)))
    if pet.has_allergy():
        facts.append(Predicate("has_allergy_flag", (pet_name, "Yes")))
        facts.append(Predicate("allergy_detail", (pet_name, pet.allergies)))
    if pet.has_health_condition():
        facts.append(Predicate("has_health_condition", (pet_name, pet.health_conditions)))
    if pet.vaccination_info:
        facts.append(Predicate("vaccination_status", (pet_name, pet.vaccination_info)))
    if pet.food_preferences:
        facts.append(Predicate("food_preference", (pet_name, pet.food_preferences)))
    return facts


def deduplicate_facts(facts: Iterable[Predicate]) -> List[Predicate]:
    """Preserve insertion order while removing duplicate Predicate objects."""
    seen = set()
    unique: List[Predicate] = []
    for fact in facts:
        if fact not in seen:
            seen.add(fact)
            unique.append(fact)
    return unique
