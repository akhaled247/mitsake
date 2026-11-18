# M673 Tier-1 minimax-regret mechanism validation

**Date:** 2026-11-16. M673 preregistration preceded implementation. No Macondo seeds, public positions, racks, or competitive outcomes were accessed.

Implemented a pure minimax-regret selector over per-model action utility matrices in `mitsake/scrabble_engine/robust_reply_policy.py`. The selector computes model-conditional regret against each model's best action, minimizes the maximum across models, and supports a frozen tie order. The reference selector returns the best action under one designated model (`max_score`). It rejects mismatched action support, missing reference models, invalid tie orders, and nonfinite utilities.

Focused exact matrix tests passed: **3 passed** (`cd mitsake; .venv/Scripts/python.exe -m pytest -q -o addopts= tests/test_robust_reply_policy.py`). The compromise fixture selects B under minimax regret while max-score selects A; worst regrets are A=9, B=2, C=9. Stable tie-order and fail-closed validation also passed.

This is Tier-1 rule correctness only. It does not establish that the three reply models represent actual opponents, that the root utility estimator is correct, that the equal-call allocation is useful, or that play strength improves. No production defaults, champion, or EX-182 changes.

Next: audit the existing Rust depth-2 evaluator APIs and legality/rack sampling to build the preregistered common-world payoff matrix without duplicating incompatible search semantics. Establish measured cost before any seed/position reservation; if the 1,152-call arm and 256-world reference cannot meet the registered 3-hour cap, stop as a feasibility failure before opening held-out results.
