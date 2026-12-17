"""Personalized Pet Profile Management System with local JSON persistence."""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_PETS_PATH = Path(__file__).resolve().parent / "pets.json"

SUPPORTED_ANIMAL_TYPES = ("Dog", "Cat", "Rabbit", "Bird", "Other")
SUPPORTED_ACTIVITY_LEVELS = ("Low", "Moderate", "High")
SUPPORTED_GENDERS = ("Male", "Female", "Unknown")

ANIMAL_TYPE_ALIASES = {
    "dog": "Dog",
    "puppy": "Dog",
    "canine": "Dog",
    "cat": "Cat",
    "kitten": "Cat",
    "feline": "Cat",
    "rabbit": "Rabbit",
    "bunny": "Rabbit",
    "bird": "Bird",
    "parrot": "Bird",
    "budgie": "Bird",
    "cockatiel": "Bird",
    "canary": "Bird",
    "hamster": "Other",
    "guinea pig": "Other",
    "turtle": "Other",
    "fish": "Other",
    "other": "Other",
}


def normalize_animal_type(value: str) -> str:
    """Normalize animal type strings into supported canonical categories."""
    if not value:
        return "Other"
    cleaned = value.strip().lower()
    return ANIMAL_TYPE_ALIASES.get(cleaned, value.strip().title() if value.strip().title() in SUPPORTED_ANIMAL_TYPES else "Other")


def normalize_activity_level(value: str) -> str:
    """Normalize activity level strings into Low, Moderate, High, or empty."""
    if not value:
        return ""
    cleaned = value.strip().lower()
    if cleaned in {"low", "calm", "lazy", "sedentary", "minimal"}:
        return "Low"
    if cleaned in {"moderate", "medium", "normal", "average"}:
        return "Moderate"
    if cleaned in {"high", "active", "energetic", "very active", "hyper"}:
        return "High"
    return value.strip().title()


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class PetProfile:
    """Structured representation of an individual pet profile."""

    name: str
    animal_type: str = "Dog"
    breed: str = ""
    age: str = ""
    date_of_birth: str = ""
    weight: str = ""
    gender: str = ""
    activity_level: str = ""
    food_preferences: str = ""
    allergies: str = ""
    health_conditions: str = ""
    vaccination_info: str = ""
    daily_routine: str = ""
    notes: str = ""
    id: str = field(default_factory=lambda: f"pet_{uuid.uuid4().hex[:8]}")
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.animal_type = normalize_animal_type(self.animal_type)
        if self.activity_level:
            self.activity_level = normalize_activity_level(self.activity_level)

    def age_in_years(self) -> Optional[float]:
        """Parse age text such as '3 years', '8 months', or '1.5 yrs' into years."""
        if not self.age:
            return None
        text = self.age.strip().lower()
        match = re.search(r"(\d+(?:\.\d+)?)\s*(month|months|mo|mos|year|years|yr|yrs|week|weeks|wk|wks)?", text)
        if not match:
            return None
        value = float(match.group(1))
        unit = match.group(2) or "years"
        if unit.startswith("month") or unit.startswith("mo"):
            return round(value / 12.0, 2)
        if unit.startswith("week") or unit.startswith("wk"):
            return round(value / 52.0, 2)
        return value

    def life_stage(self) -> str:
        """Infer pet life stage (Puppy/Kitten/Young, Adult, Senior) from age and species."""
        years = self.age_in_years()
        if years is None:
            return "Unknown"
        species = self.animal_type
        if species == "Dog":
            if years < 1.0:
                return "Puppy"
            if years >= 7.0:
                return "Senior"
            return "Adult"
        if species == "Cat":
            if years < 1.0:
                return "Kitten"
            if years >= 7.0:
                return "Senior"
            return "Adult"
        if species == "Rabbit":
            if years < 0.5:
                return "Young"
            if years >= 5.0:
                return "Senior"
            return "Adult"
        if species == "Bird":
            if years < 1.0:
                return "Young"
            if years >= 8.0:
                return "Senior"
            return "Adult"
        if years < 1.0:
            return "Young"
        if years >= 6.0:
            return "Senior"
        return "Adult"

    def weight_kg(self) -> Optional[float]:
        """Parse weight text such as '20 kg', '4500 g', or '30 lbs' into kilograms."""
        if not self.weight:
            return None
        text = self.weight.strip().lower()
        match = re.search(r"(\d+(?:\.\d+)?)\s*(kg|kgs|kilogram|kilograms|g|grams|gram|lb|lbs|pound|pounds)?", text)
        if not match:
            return None
        value = float(match.group(1))
        unit = match.group(2) or "kg"
        if unit in {"g", "gram", "grams"}:
            return round(value / 1000.0, 3)
        if unit in {"lb", "lbs", "pound", "pounds"}:
            return round(value * 0.453592, 2)
        return value

    def size_category(self) -> str:
        """Categorize size based on weight in kg."""
        kg = self.weight_kg()
        if kg is None:
            return "Unknown"
        if kg < 10.0:
            return "Small"
        if kg < 25.0:
            return "Medium"
        return "Large"

    def has_allergy(self) -> bool:
        """Return True if the pet has any recorded allergies (excluding 'none')."""
        cleaned = self.allergies.strip().lower()
        return bool(cleaned and cleaned not in {"none", "no", "nil", "n/a", "na"})

    def has_health_condition(self) -> bool:
        """Return True if the pet has any recorded health condition."""
        cleaned = self.health_conditions.strip().lower()
        return bool(cleaned and cleaned not in {"none", "no", "healthy", "nil", "n/a", "na"})

    def to_summary_dict(self) -> Dict[str, str]:
        """Return human-readable summary dictionary of stored fields."""
        return {
            "Name": self.name or "Not set",
            "Animal Type": self.animal_type or "Not set",
            "Breed": self.breed or "Not set",
            "Age": self.age or "Not set",
            "Life Stage": self.life_stage(),
            "Date of Birth": self.date_of_birth or "Not set",
            "Weight": self.weight or "Not set",
            "Gender": self.gender or "Not set",
            "Activity Level": self.activity_level or "Not set",
            "Food Preferences": self.food_preferences or "Not set",
            "Allergies": self.allergies or "None recorded",
            "Health Conditions": self.health_conditions or "None recorded",
            "Vaccination Info": self.vaccination_info or "Not set",
            "Daily Routine": self.daily_routine or "Not set",
            "Additional Notes": self.notes or "None",
        }

    def to_dict(self) -> Dict[str, Any]:
        """Serialize profile to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PetProfile":
        """Create a PetProfile instance from a dictionary."""
        valid_fields = {f for f in cls.__dataclass_fields__}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)


class ProfileManager:
    """Manages CRUD operations, switching, and JSON storage for multiple pet profiles."""

    def __init__(self, storage_path: Optional[Path] = None) -> None:
        self.storage_path = Path(storage_path) if storage_path else DEFAULT_PETS_PATH
        self.pets: Dict[str, PetProfile] = {}
        self.active_pet_id: Optional[str] = None
        self.load()

    def load(self) -> None:
        """Load pet profiles from the local JSON file."""
        if not self.storage_path.exists():
            self.pets = {}
            self.active_pet_id = None
            return
        try:
            raw = self.storage_path.read_text(encoding="utf-8").strip()
            if not raw:
                self.pets = {}
                self.active_pet_id = None
                return
            data = json.loads(raw)
        except (OSError, json.JSONDecodeError):
            self.pets = {}
            self.active_pet_id = None
            return

        if isinstance(data, list):
            pet_items = data
            active_id = None
        else:
            pet_items = data.get("pets", [])
            active_id = data.get("active_pet_id")

        self.pets = {}
        for item in pet_items:
            if isinstance(item, dict) and item.get("name"):
                profile = PetProfile.from_dict(item)
                self.pets[profile.id] = profile

        if active_id and active_id in self.pets:
            self.active_pet_id = active_id
        elif self.pets:
            self.active_pet_id = next(iter(self.pets))
        else:
            self.active_pet_id = None

    def save(self) -> None:
        """Persist pet profiles and active pet selection to the local JSON file."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "active_pet_id": self.active_pet_id,
            "pets": [pet.to_dict() for pet in self.pets.values()],
        }
        self.storage_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    def add_pet(
        self,
        name: str,
        animal_type: str = "Dog",
        set_active: bool = True,
        **kwargs: Any,
    ) -> PetProfile:
        """Create and save a new pet profile."""
        if not name or not name.strip():
            raise ValueError("Pet name cannot be empty.")
        profile = PetProfile(name=name.strip(), animal_type=animal_type, **kwargs)
        self.pets[profile.id] = profile
        if set_active or self.active_pet_id is None:
            self.active_pet_id = profile.id
        self.save()
        return profile

    def update_pet(self, pet_id: str, **updates: Any) -> PetProfile:
        """Update fields of an existing pet profile and save."""
        if pet_id not in self.pets:
            raise KeyError(f"Pet profile '{pet_id}' not found.")
        pet = self.pets[pet_id]
        for key, value in updates.items():
            if hasattr(pet, key) and key not in {"id", "created_at"} and value is not None:
                if key == "animal_type":
                    setattr(pet, key, normalize_animal_type(str(value)))
                elif key == "activity_level":
                    setattr(pet, key, normalize_activity_level(str(value)))
                elif isinstance(value, str):
                    setattr(pet, key, value.strip())
                else:
                    setattr(pet, key, value)
        pet.updated_at = _now_iso()
        self.save()
        return pet

    def delete_pet(self, pet_id: str) -> bool:
        """Delete a pet profile by ID and update active selection if needed."""
        if pet_id not in self.pets:
            return False
        del self.pets[pet_id]
        if self.active_pet_id == pet_id:
            self.active_pet_id = next(iter(self.pets), None)
        self.save()
        return True

    def get_pet(self, pet_id: str) -> Optional[PetProfile]:
        """Retrieve a pet profile by its ID."""
        return self.pets.get(pet_id)

    def get_pet_by_name(self, name: str) -> Optional[PetProfile]:
        """Find a pet profile by name (case-insensitive)."""
        target = name.strip().lower()
        for pet in self.pets.values():
            if pet.name.lower() == target:
                return pet
        return None

    def list_pets(self) -> List[PetProfile]:
        """Return all stored pet profiles in insertion order."""
        return list(self.pets.values())

    def count(self) -> int:
        """Return the number of saved pet profiles."""
        return len(self.pets)

    def get_active_pet(self) -> Optional[PetProfile]:
        """Return the currently active pet profile, or None if none exist."""
        if self.active_pet_id and self.active_pet_id in self.pets:
            return self.pets[self.active_pet_id]
        return None

    def set_active_pet(self, pet_id: str) -> Optional[PetProfile]:
        """Switch the active pet profile by ID."""
        if pet_id not in self.pets:
            return None
        self.active_pet_id = pet_id
        self.save()
        return self.pets[pet_id]

    def load_demo_pets(self) -> List[PetProfile]:
        """Add non-sensitive sample demo pets on explicit user request."""
        demos = [
            {
                "name": "Bruno",
                "animal_type": "Dog",
                "breed": "Golden Retriever",
                "age": "3 years",
                "weight": "28 kg",
                "gender": "Male",
                "activity_level": "High",
                "food_preferences": "Chicken-free kibble and steamed vegetables",
                "allergies": "Chicken",
                "health_conditions": "None",
                "vaccination_info": "Rabies and DHPP up to date",
                "daily_routine": "Morning walk 30 min, evening fetch 30 min",
                "notes": "Loves swimming and puzzle toys",
            },
            {
                "name": "Milo",
                "animal_type": "Cat",
                "breed": "Domestic Shorthair",
                "age": "2 years",
                "weight": "4.5 kg",
                "gender": "Male",
                "activity_level": "Moderate",
                "food_preferences": "Wet salmon pate and indoor kibble",
                "allergies": "None",
                "health_conditions": "None",
                "vaccination_info": "FVRCP and Rabies current",
                "daily_routine": "Interactive feather wand play before meals",
                "notes": "Indoor cat",
            },
        ]
        created: List[PetProfile] = []
        for demo in demos:
            existing = self.get_pet_by_name(demo["name"])
            if existing is None:
                created.append(self.add_pet(**demo, set_active=not self.pets))
        return created
