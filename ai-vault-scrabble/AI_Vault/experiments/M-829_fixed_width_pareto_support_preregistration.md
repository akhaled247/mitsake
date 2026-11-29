# M829 preregistration: fixed-width Pareto move support

**Date:** 2026-11-22. **Family:** Root candidate generation and action support. **Tier:** local held-out decision-value mechanism diagnostic. No Macondo, official seed, match-strength claim, or production promotion.

## Rationale and hypothesis

M819 found two cached Macondo choices outside the existing equity-score top-12 support (ranks 15 and 26). M821's default-off width-24 bagless diagnostic included both and aligned 7/8 choices vs 6/8 at width12, but cost 1.256x geometric CPU. M744's fixed-cardinality nondominated support over score, rack leave, and new triple-word exposure passed component checks but never reached strategic outcomes because its one-shot telemetry harness failed serialization. These are distinct from M828's failed estimator; no M744/M819/M821 positions are reused.

Hypothesis: at the same support cardinality, peeling Pareto fronts over immediate score, rack-leave value, and newly exposed triple-word squares retains moves with better held-out depth-two value than the `equity_score_union` control, because it preserves strategic tradeoffs that scalar equity/score rankings can omit.

Falsifier: treatment-selected action has nonpositive mean held-out value difference, improves fewer than 4/6 roots, or violates equal cardinality, legality, or selection-cost safeguards. A pass is a local diagnostic only; it does not establish competitive strength.

## Frozen cohort and procedure

- Use new local NWL23-vs-Random games, seeds 8290101-8290200 in order. Capture the first decision per game with rack size 7, opponent rack positive, bag 1-20, and legal-play bands 12-99, 100-299, or >=300. Retain two roots per band from distinct games; if any quota is unmet by the frame end, stop as a capture shortfall without partial evaluation.
- Control support is the existing Python `equity_score_union`, parameter 12. Treatment is the current opt-in `pareto_score_leave_exposure`, also parameter 12; its target must equal the control's unique support cardinality. It computes score, rack leave, and exposure on all legal plays, extracts nondominated fronts, and orders within fronts by current equity, score, and stable tie key. No post-result code changes.
- Freeze 256 common opponent-rack worlds per root sampled uniformly without replacement from the public unseen multiset, with deterministic evaluator seeds. Evaluate the unique union of control and treatment supports using `native_diagnostic_depth2_trial_values` with the same 256 worlds. First 64 worlds select the highest-mean action independently within each support; last 192 are held-out validation. The same world/value is used wherever an action appears in both supports.
- Primary metric: per-root held-out depth-two value of the treatment-selected action minus the control-selected action, then the equal-weight mean across six roots. Secondary: treatment wins, support overlap/unique count, candidate preparation latency, and root/stratum outcomes. Report all six roots; the held-out world mean is Monte Carlo, not an exact oracle.
- Directional advancement gate: mean difference >= +1.0 evaluator point/root and treatment wins on >=4/6 roots. Safeguards: exact equal support cardinality, all actions legal/unique, no nonfinite values or public-state mutation, and treatment support-selection time <=1.25x control and <100ms at p95. No inferential strength claim from six roots.

## Integrity, budgets, and stop rules

Before opening rollout outcomes, verify frozen source/runtime hashes, local NWL23 attribution, capture quotas, public tile accounting, Rust/Python control-support parity, support uniqueness/cardinality, exhaustive domination fixtures available in existing focused tests, deterministic world IDs, and complete value-matrix shape. Use no cloud processing. Hard cap: 600 seconds aggregate, 120 seconds/root; on any cap or integrity failure preserve the partial state and classify it as infrastructure/resource stop. Do not add roots, change candidate descriptors, expand the seed frame, or reuse historical cohorts. No SearchAgent default, champion, Macondo rung, or benchmark criterion changes.

## Reproduction

From the repository root run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m829_fixed_width_pareto_support.py`. Frozen inputs, fresh roots, progress, outcomes, and manifest are write-once artifacts beside this registration.
