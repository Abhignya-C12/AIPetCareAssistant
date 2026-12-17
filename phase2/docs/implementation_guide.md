# Implementation Guide: Inference Engine (`unify`, `forward_chain`, `backward_chain`)

This guide helps you implement the three required functions in `chatbot/inference_engine.py` for your Phase 2 AI assignment.

All supporting utilities are already provided:
- `is_variable(term)` — checks whether a term starts with `?`
- `apply_substitution(term, substitution)` — resolves variable chains
- `apply_substitution_to_predicate(predicate, substitution)` — substitutes variables inside a `Predicate`
- `standardize_apart(rule, suffix)` — renames rule variables cleanly for recursion

---

## 1. Implementing `unify(term1, term2, substitution=None)`

**Goal:** Find a substitution dictionary making `term1` and `term2` identical, or return `None` if impossible.

**Suggested Steps:**
1. Initialize `subs = {} if substitution is None else dict(substitution)`.
2. If `term1` and `term2` are `Predicate` objects:
   - Return `None` if `term1.name != term2.name` or `len(term1.args) != len(term2.args)`.
   - Loop through `zip(term1.args, term2.args)`, calling `subs = unify(a1, a2, subs)` at each step; if `subs is None`, return `None`.
   - Return `subs`.
3. If `term1` and `term2` are strings:
   - Resolve both first using `t1 = apply_substitution(term1, subs)` and `t2 = apply_substitution(term2, subs)`.
   - If `t1 == t2`: return `subs`.
   - If `is_variable(t1)`: set `subs[t1] = t2` and return `subs`.
   - If `is_variable(t2)`: set `subs[t2] = t1` and return `subs`.
   - Otherwise (two different constants): return `None`.

---

## 2. Implementing `forward_chain(facts, rules, max_iterations=100)`

**Goal:** Derive all new facts reachable from `facts` and `rules` until fixpoint.

**Suggested Steps:**
1. Create a working list `known = list(facts)` and set `known_set = set(facts)`, plus `new_facts = []`, `activated_rules = []`, `substitutions_by_rule = {}`, `trace = []`.
2. Write a small recursive helper `match_conditions(conditions, idx, current_subs)` that:
   - Yields `current_subs` when `idx == len(conditions)`.
   - Otherwise tries unifying `conditions[idx]` against every fact in `known`; for each non-`None` substitution, recurses on `idx + 1`.
3. Loop `iteration` from `1` to `max_iterations`:
   - Track `added_in_round = False`.
   - For each `rule` in `rules`:
     - For each valid substitution `sub` from `match_conditions(rule.conditions, 0, {})`:
       - Compute `derived = apply_substitution_to_predicate(rule.conclusion, sub)`.
       - If `derived not in known_set`:
         - Add `derived` to `known`, `known_set`, and `new_facts`.
         - Record `rule` in `activated_rules`, `sub` in `substitutions_by_rule[rule.rule_id]`, and append a `ReasoningStep` to `trace`.
         - Set `added_in_round = True`.
   - If `not added_in_round`, break early (fixpoint reached!).
4. Return `ForwardChainResult(...)`.

---

## 3. Implementing `backward_chain(goal, facts, rules, ...)`

**Goal:** Prove whether `goal` follows from `facts` and `rules`.

**Suggested Steps:**
1. Initialize `substitution = dict(substitution or {})` and `visited = set(visited or set())`.
2. Resolve `resolved_goal = apply_substitution_to_predicate(goal, substitution)`.
3. **Cycle/depth guard:** If `depth >= max_depth` or `resolved_goal in visited`, return `BackwardChainResult(goal=resolved_goal, proved=False)`.
4. **Base case (direct fact match):** Check every `fact` in `facts`. If `sub = unify(resolved_goal, fact, substitution)` is not `None`, record a `ReasoningStep` and return `BackwardChainResult(goal=resolved_goal, proved=True, substitutions=[sub], facts_used=[fact], trace=...)`.
5. **Recursive case (rule matching):** Add `resolved_goal` to `new_visited = visited | {resolved_goal}`.
   - For each `rule` in `rules`:
     - Standardize apart: `std_rule = standardize_apart(rule, depth + 1)`.
     - Try unifying `std_rule.conclusion` with `resolved_goal`.
     - If unified (`head_sub`), prove each condition in `std_rule.conditions` sequentially, threading the resulting substitution to the next condition.
     - If all conditions succeed, return `BackwardChainResult(goal=resolved_goal, proved=True, ...)`.
6. If no fact or rule proves the goal, return `BackwardChainResult(goal=resolved_goal, proved=False)`.

---

## Verifying Your Implementation

After writing the three functions, run:
```bash
cd phase2
pytest tests/test_inference.py -v
```
All `XFAIL` markers should turn into `XPASS` (passing)!
