"""Custom Rule-Based Inference Engine Interface for AI Pet Care Assistant.

ACADEMIC REQUIREMENT NOTICE
---------------------------
As required by the Phase 2 AI assignment, the three core inference functions:
    1. unify(...)
    2. forward_chain(...)
    3. backward_chain(...)
are intentionally left for the student to implement.

All supporting data models, helper utilities (such as `is_variable`,
`apply_substitution`, and `standardize_apart`), and the `InferenceEngine`
integration class are fully implemented so the rest of the application
integrates seamlessly as soon as those three functions are completed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

from knowledge_base.facts import Predicate, deduplicate_facts, facts_from_pet_profile
from knowledge_base.rules import Rule
from pet_profiles.profile_manager import PetProfile

Term = Union[str, Predicate, Sequence[str]]
Substitution = Dict[str, str]


@dataclass
class ReasoningStep:
    """Represents one traceable step inside forward or backward chaining."""

    step_number: int
    action: str
    rule_id: str = ""
    goal: str = ""
    matched_facts: List[str] = field(default_factory=list)
    substitution: Dict[str, str] = field(default_factory=dict)
    derived_fact: str = ""
    note: str = ""


@dataclass
class ForwardChainResult:
    """Structured output returned by forward_chain()."""

    known_facts: List[Predicate]
    new_facts: List[Predicate]
    activated_rules: List[Rule]
    substitutions_by_rule: Dict[str, List[Dict[str, str]]] = field(default_factory=dict)
    trace: List[ReasoningStep] = field(default_factory=list)
    iterations: int = 0


@dataclass
class BackwardChainResult:
    """Structured output returned by backward_chain()."""

    goal: Predicate
    proved: bool
    substitutions: List[Dict[str, str]] = field(default_factory=list)
    facts_used: List[Predicate] = field(default_factory=list)
    activated_rules: List[Rule] = field(default_factory=list)
    trace: List[ReasoningStep] = field(default_factory=list)


@dataclass
class InferenceResult:
    """Unified inference result consumed by DialogueManager and ExplanationSystem."""

    intent: str
    proved: bool
    matched_rules: List[Rule] = field(default_factory=list)
    facts_used: List[Predicate] = field(default_factory=list)
    derived_facts: List[Predicate] = field(default_factory=list)
    substitutions: Dict[str, str] = field(default_factory=dict)
    reasoning_steps: List[ReasoningStep] = field(default_factory=list)
    engine_mode: str = "custom_inference_engine"


# ---------------------------------------------------------------------------
# Implemented Helper Utilities (ready to use inside your 3 functions)
# ---------------------------------------------------------------------------


def is_variable(term: Any) -> bool:
    """Return True if `term` is a logical variable (starts with '?').

    Example:
        is_variable("?pet") -> True
        is_variable("Bruno") -> False
    """
    return isinstance(term, str) and term.startswith("?") and len(term) > 1


def apply_substitution(term: str, substitution: Optional[Substitution]) -> str:
    """Resolve a single term string recursively through `substitution`.

    Example:
        apply_substitution("?pet", {"?pet": "Bruno"}) -> "Bruno"
    """
    if not substitution:
        return term
    visited: Set[str] = set()
    current = term
    while is_variable(current) and current in substitution and current not in visited:
        visited.add(current)
        current = substitution[current]
    return current


def apply_substitution_to_predicate(
    predicate: Predicate,
    substitution: Optional[Substitution],
) -> Predicate:
    """Return a new Predicate with all variable arguments replaced via `substitution`."""
    resolved_args = tuple(apply_substitution(arg, substitution) for arg in predicate.args)
    return Predicate(name=predicate.name, args=resolved_args)


def standardize_apart(rule: Rule, suffix: int) -> Rule:
    """Rename all variables in a rule with a unique suffix to avoid variable clashes.

    Useful during recursive backward chaining so two rule invocations do not
    collide on variable names like `?pet` or `?species`.
    """
    rename_map: Dict[str, str] = {}

    def _rename_pred(pred: Predicate) -> Predicate:
        new_args: List[str] = []
        for arg in pred.args:
            if is_variable(arg):
                if arg not in rename_map:
                    rename_map[arg] = f"{arg}_{suffix}"
                new_args.append(rename_map[arg])
            else:
                new_args.append(arg)
        return Predicate(name=pred.name, args=tuple(new_args))

    return Rule(
        rule_id=rule.rule_id,
        category=rule.category,
        intents=list(rule.intents),
        conditions=[_rename_pred(c) for c in rule.conditions],
        conclusion=_rename_pred(rule.conclusion),
        explanation=rule.explanation,
        advice_template=rule.advice_template,
        required_profile_fields=list(rule.required_profile_fields),
        safety_level=rule.safety_level,
    )


# ---------------------------------------------------------------------------
# ACADEMIC ASSIGNMENT: CORE FUNCTIONS TO BE IMPLEMENTED BY STUDENT
# ---------------------------------------------------------------------------


def unify(
    term1: Term,
    term2: Term,
    substitution: Optional[Substitution] = None,
) -> Optional[Substitution]:
    """Unify two logical terms or predicates under an optional substitution.

    Requirements:
    1. Support matching `Predicate` objects (same predicate `name` and same
       argument length, then unify each pair of corresponding arguments).
    2. Support matching variables (`is_variable(term) == True`, e.g. `'?pet'`)
       with constants (e.g. `'Bruno'`) or other variables.
    3. Create and return a new substitution dictionary without mutating the
       caller's dictionary.
    4. Handle multiple variables consistently across arguments.
    5. Detect mismatches (different predicate names, different arities, or
       conflicting constant bindings) and return `None`.
    6. Maintain consistent substitutions (check existing bindings using
       `apply_substitution` before binding).

    Args:
        term1: First Predicate, sequence, or string term.
        term2: Second Predicate, sequence, or string term.
        substitution: Existing variable bindings (or None for empty `{}`).

    Returns:
        A merged substitution dictionary if unification succeeds, or `None`
        if the terms cannot be unified.
    """
    raise NotImplementedError(
        "TODO (Student Assignment): Implement unify(term1, term2, substitution=None). "
        "See docstring and docs/implementation_guide.md for step-by-step instructions."
    )


def forward_chain(
    facts: Sequence[Predicate],
    rules: Sequence[Rule],
    max_iterations: int = 100,
) -> ForwardChainResult:
    """Perform data-driven forward chaining from known facts and rules.

    Requirements:
    1. Start from the initial `facts` knowledge base.
    2. In each iteration (up to `max_iterations`), inspect each rule in `rules`.
    3. Match all rule `conditions` against known facts using `unify()` to find
       all consistent variable substitutions satisfying the rule.
    4. Apply each valid substitution to `rule.conclusion` using
       `apply_substitution_to_predicate()`.
    5. Add newly derived facts while avoiding duplicates.
    6. Continue iterating until a full pass derives no new facts (fixpoint).
    7. Record activated rules, substitutions, and reasoning steps in
       `ForwardChainResult`.

    Args:
        facts: Initial list of ground `Predicate` facts.
        rules: Domain `Rule` objects to evaluate.
        max_iterations: Safety cap to prevent non-terminating loops.

    Returns:
        `ForwardChainResult` containing all facts, newly derived facts,
        activated rules, substitutions, and reasoning trace.
    """
    raise NotImplementedError(
        "TODO (Student Assignment): Implement forward_chain(facts, rules, max_iterations=100). "
        "See docstring and docs/implementation_guide.md for step-by-step instructions."
    )


def backward_chain(
    goal: Predicate,
    facts: Sequence[Predicate],
    rules: Sequence[Rule],
    substitution: Optional[Substitution] = None,
    visited: Optional[Set[Predicate]] = None,
    depth: int = 0,
    max_depth: int = 15,
) -> BackwardChainResult:
    """Perform goal-driven backward chaining to prove a query `goal`.

    Requirements:
    1. Start from the target `goal` predicate.
    2. Check if `goal` unifies directly with any known fact in `facts`.
    3. Otherwise, find rules whose `conclusion` unifies with `goal` (consider
       `standardize_apart` to avoid variable collisions).
    4. Convert each matching rule's `conditions` into ordered subgoals and
       recursively prove every subgoal while threading substitutions forward.
    5. Use `visited` set and `depth >= max_depth` checks to prevent infinite
       recursion / cycles.
    6. Return a `BackwardChainResult` indicating `proved` (True/False),
       valid `substitutions`, `facts_used`, `activated_rules`, and a complete
       `trace` of `ReasoningStep` items.

    Args:
        goal: Target `Predicate` to prove (e.g., `Predicate("recommend_diet", ("Bruno", "?diet"))`).
        facts: Known ground `Predicate` facts.
        rules: Domain `Rule` objects.
        substitution: Current variable substitution mapping.
        visited: Set of goals currently on the recursion stack (cycle guard).
        depth: Current recursion depth.
        max_depth: Maximum recursion depth allowed.

    Returns:
        `BackwardChainResult` with proof status, substitutions, and trace.
    """
    raise NotImplementedError(
        "TODO (Student Assignment): Implement backward_chain(goal, facts, rules, ...). "
        "See docstring and docs/implementation_guide.md for step-by-step instructions."
    )


# ---------------------------------------------------------------------------
# Application Integration Layer
# ---------------------------------------------------------------------------


INTENT_TO_GOAL_PREDICATE: Dict[str, str] = {
    "food_nutrition": "recommend_diet",
    "exercise": "recommend_exercise",
    "grooming": "recommend_grooming",
    "vaccination": "recommend_vaccination",
    "hygiene": "recommend_hygiene",
    "behaviour": "recommend_behaviour_care",
    "training": "recommend_training",
    "pet_safety": "recommend_safety",
    "dental_care": "recommend_dental_care",
    "sleep_rest": "recommend_sleep_setup",
    "weight_management": "recommend_weight_plan",
    "common_symptoms": "recommend_symptom_triage",
    "general_health": "recommend_preventive_health",
    "age_related_care": "recommend_preventive_health",
}


class InferenceEngine:
    """High-level wrapper integrating unify, forward_chain, and backward_chain with the chatbot."""

    def unify(
        self,
        term1: Term,
        term2: Term,
        substitution: Optional[Substitution] = None,
    ) -> Optional[Substitution]:
        """Delegate to module-level `unify`."""
        return unify(term1, term2, substitution)

    def forward_chain(
        self,
        facts: Sequence[Predicate],
        rules: Sequence[Rule],
        max_iterations: int = 100,
    ) -> ForwardChainResult:
        """Delegate to module-level `forward_chain`."""
        return forward_chain(facts, rules, max_iterations=max_iterations)

    def backward_chain(
        self,
        goal: Predicate,
        facts: Sequence[Predicate],
        rules: Sequence[Rule],
        substitution: Optional[Substitution] = None,
        visited: Optional[Set[Predicate]] = None,
        depth: int = 0,
        max_depth: int = 15,
    ) -> BackwardChainResult:
        """Delegate to module-level `backward_chain`."""
        return backward_chain(
            goal=goal,
            facts=facts,
            rules=rules,
            substitution=substitution,
            visited=visited,
            depth=depth,
            max_depth=max_depth,
        )

    def build_goal_for_intent(self, intent: str, pet: Optional[PetProfile]) -> Optional[Predicate]:
        """Construct a target goal Predicate for backward chaining from an intent and pet."""
        pred_name = INTENT_TO_GOAL_PREDICATE.get(intent)
        if not pred_name:
            return None
        pet_name = pet.name if pet and pet.name else "CurrentPet"
        return Predicate(name=pred_name, args=(pet_name, "?recommendation"))

    def reason(
        self,
        intent: str,
        pet: Optional[PetProfile],
        base_facts: Sequence[Predicate],
        all_rules: Sequence[Rule],
    ) -> InferenceResult:
        """Run forward and backward chaining for a user intent and active pet profile.

        Raises NotImplementedError if `unify`, `forward_chain`, or `backward_chain`
        has not yet been implemented by the student.
        """
        pet_facts = facts_from_pet_profile(pet)
        combined_facts = deduplicate_facts([*base_facts, *pet_facts])
        intent_rules = [r for r in all_rules if intent in r.intents]

        fc_result = self.forward_chain(combined_facts, all_rules)
        all_derived_facts = deduplicate_facts([*combined_facts, *fc_result.new_facts])

        goal = self.build_goal_for_intent(intent, pet)
        bc_result: Optional[BackwardChainResult] = None
        if goal is not None:
            bc_result = self.backward_chain(goal, all_derived_facts, all_rules)

        matched_rules: List[Rule] = []
        seen_ids: Set[str] = set()
        for rule in [*(bc_result.activated_rules if bc_result else []), *fc_result.activated_rules]:
            if rule.rule_id in seen_ids:
                continue
            if not intent_rules or intent in rule.intents or rule.rule_id == "R5":
                seen_ids.add(rule.rule_id)
                matched_rules.append(rule)

        merged_subs: Dict[str, str] = {}
        if bc_result and bc_result.substitutions:
            merged_subs.update(bc_result.substitutions[0])
        for rule in matched_rules:
            for sub in fc_result.substitutions_by_rule.get(rule.rule_id, []):
                merged_subs.update(sub)

        steps: List[ReasoningStep] = [*fc_result.trace]
        if bc_result:
            steps.extend(bc_result.trace)

        facts_used = deduplicate_facts(
            [*(bc_result.facts_used if bc_result else []), *pet_facts]
        )

        return InferenceResult(
            intent=intent,
            proved=bool(bc_result.proved) if bc_result else bool(matched_rules),
            matched_rules=matched_rules,
            facts_used=facts_used,
            derived_facts=fc_result.new_facts,
            substitutions=merged_subs,
            reasoning_steps=steps,
            engine_mode="custom_inference_engine",
        )
