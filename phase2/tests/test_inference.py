"""Tests for the Custom Inference Engine (unify, forward_chain, backward_chain).

ACADEMIC REQUIREMENT NOTICE
---------------------------
Tests marked with `@pytest.mark.student_inference` directly verify:
  - unify()
  - forward_chain()
  - backward_chain()

Because those three functions are intentionally left as stubs for the student
to implement, those specific tests are marked with `xfail(raises=NotImplementedError)`
until the student completes their implementation. Once implemented, any incorrect
logic will fail those assertions, and a correct implementation will pass them all!
"""

import inspect

import pytest

from chatbot.inference_engine import (
    InferenceEngine,
    apply_substitution,
    apply_substitution_to_predicate,
    backward_chain,
    forward_chain,
    is_variable,
    standardize_apart,
    unify,
)
from knowledge_base.facts import Predicate
from knowledge_base.rules import Rule

STUDENT_INFERENCE_XFAIL = pytest.mark.xfail(
    raises=NotImplementedError,
    strict=False,
    reason="Depends on student implementation of unify(), forward_chain(), and backward_chain().",
)


# ---------------------------------------------------------------------------
# 1. Interface & Helper Utility Tests (Pass immediately)
# ---------------------------------------------------------------------------


def test_core_inference_signatures_exist():
    assert callable(unify)
    assert callable(forward_chain)
    assert callable(backward_chain)

    unify_params = list(inspect.signature(unify).parameters)
    fc_params = list(inspect.signature(forward_chain).parameters)
    bc_params = list(inspect.signature(backward_chain).parameters)

    assert unify_params[:2] == ["term1", "term2"]
    assert fc_params[:2] == ["facts", "rules"]
    assert bc_params[:3] == ["goal", "facts", "rules"]


def test_helper_utilities_work():
    assert is_variable("?pet") is True
    assert is_variable("Bruno") is False
    assert apply_substitution("?pet", {"?pet": "Bruno"}) == "Bruno"

    pred = Predicate("pet_type", ("?pet", "Dog"))
    resolved = apply_substitution_to_predicate(pred, {"?pet": "Bruno"})
    assert str(resolved) == "pet_type(Bruno, Dog)"

    rule = Rule(
        rule_id="R_TEST",
        category="Nutrition",
        intents=["food_nutrition"],
        conditions=[Predicate("pet_type", ("?pet", "Dog"))],
        conclusion=Predicate("recommend_diet", ("?pet", "adult_diet")),
        explanation="Test rule",
        advice_template="Feed {pet}",
    )
    renamed = standardize_apart(rule, 1)
    assert renamed.conditions[0].args[0] == "?pet_1"
    assert renamed.conclusion.args[0] == "?pet_1"


def test_inference_engine_goal_builder():
    engine = InferenceEngine()
    goal = engine.build_goal_for_intent("food_nutrition", None)
    assert goal is not None
    assert goal.name == "recommend_diet"


# ---------------------------------------------------------------------------
# 2. Student-Implementation-Dependent Tests (unify, forward_chain, backward_chain)
# ---------------------------------------------------------------------------


@pytest.mark.student_inference
@STUDENT_INFERENCE_XFAIL
def test_unify_variables_constants_and_mismatches():
    # Variable to constant
    sub1 = unify(Predicate("pet_type", ("?pet", "Dog")), Predicate("pet_type", ("Bruno", "Dog")))
    assert sub1 == {"?pet": "Bruno"}

    # Multiple variables
    sub2 = unify(Predicate("pet_type", ("?pet", "?species")), Predicate("pet_type", ("Milo", "Cat")))
    assert sub2 == {"?pet": "Milo", "?species": "Cat"}

    # Consistent repeated variable
    sub3 = unify(Predicate("same", ("?x", "?x")), Predicate("same", ("Dog", "Dog")))
    assert sub3 == {"?x": "Dog"}

    # Mismatching repeated variable
    assert unify(Predicate("same", ("?x", "?x")), Predicate("same", ("Dog", "Cat"))) is None

    # Predicate name mismatch
    assert unify(Predicate("pet_type", ("?pet", "Dog")), Predicate("breed", ("Bruno", "Dog"))) is None


@pytest.mark.student_inference
@STUDENT_INFERENCE_XFAIL
def test_forward_chain_derives_new_facts_without_duplicates():
    facts = [
        Predicate("pet_type", ("Bruno", "Dog")),
        Predicate("life_stage", ("Bruno", "Adult")),
        Predicate("activity_level", ("Bruno", "High")),
    ]
    rules = [
        Rule(
            rule_id="R2",
            category="Nutrition",
            intents=["food_nutrition"],
            conditions=[
                Predicate("pet_type", ("?pet", "Dog")),
                Predicate("life_stage", ("?pet", "Adult")),
                Predicate("activity_level", ("?pet", "High")),
            ],
            conclusion=Predicate("recommend_diet", ("?pet", "active_adult_dog_diet")),
            explanation="Active adult dog rule",
            advice_template="Feed {pet}",
        )
    ]

    result = forward_chain(facts, rules)
    derived_strs = [str(f) for f in result.new_facts]
    assert "recommend_diet(Bruno, active_adult_dog_diet)" in derived_strs
    assert len(derived_strs) == len(set(derived_strs))
    assert any(r.rule_id == "R2" for r in result.activated_rules)


@pytest.mark.student_inference
@STUDENT_INFERENCE_XFAIL
def test_backward_chain_proves_goal_and_prevents_cycles():
    facts = [
        Predicate("pet_type", ("Milo", "Cat")),
        Predicate("life_stage", ("Milo", "Adult")),
    ]
    rules = [
        Rule(
            rule_id="R7",
            category="Nutrition",
            intents=["food_nutrition"],
            conditions=[
                Predicate("pet_type", ("?pet", "Cat")),
                Predicate("life_stage", ("?pet", "Adult")),
            ],
            conclusion=Predicate("recommend_diet", ("?pet", "adult_cat_hydration_diet")),
            explanation="Adult cat nutrition rule",
            advice_template="Feed {pet}",
        )
    ]
    goal = Predicate("recommend_diet", ("Milo", "?diet"))
    res = backward_chain(goal, facts, rules)
    assert res.proved is True
    assert any(s.get("?diet") == "adult_cat_hydration_diet" for s in res.substitutions)
    assert len(res.trace) >= 1
