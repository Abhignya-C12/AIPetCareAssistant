"""Knowledge base package containing structured facts, rules, and editable JSON data."""

from .facts import Predicate, facts_from_pet_profile, load_base_facts, parse_predicate
from .rules import Rule, get_categories, get_rules_by_category, load_rules

__all__ = [
    "Predicate",
    "Rule",
    "facts_from_pet_profile",
    "get_categories",
    "get_rules_by_category",
    "load_base_facts",
    "load_rules",
    "parse_predicate",
]
