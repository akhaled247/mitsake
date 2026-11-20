# M744 preregistration: Pareto support over score, leave, and exposure

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support. **Family streak:** Search M742 -> Evaluation M743 -> Root support M744. **Class:** bounded local decision-value diagnostic; no direct strength/promotion claim.

## Hypothesis and distinction

The current `equity_score_union` candidate pool takes the union of the top `candidates` actions by scalar equity and immediate score. Scalar equity combines move score, leave value, and an exposure term (with the pinned KLV2 path omitting the geometric exposure penalty). This can remove a move that is not best under either scalar ranking but represents a useful non-dominated tradeoff among score, rack leave, and board exposure.

**H-M744:** At the same support cardinality and native depth-2 evaluation-call budget, selecting candidates from nondominated fronts over (1) immediate score, (2) current rack-leave value, and (3) newly exposed triple-word squares yields higher held-out shared-world decision value than `equity_score_union`.

This is distinct from `strategic_action_abstraction`, which applies max-min distance to a 34-dimensional feature vector after equity/score preselection. M744 uses exact Pareto dominance on three explicit components over the complete legal-play list. It is also distinct from M726's top-four/top-eight fill-to-12 treatment; M726's support-width mechanism was inactive on every eligible root.

## Frozen arms and support rule

- **Control:** current native `equity_score_union` at `candidates=12`, preserving production implementation and stable ordering.
- **Treatment:** `pareto_score_leave_exposure`, opt-in only. First compute the control support and set the treatment target to exactly its unique-action count. For every legal play, compute immediate score, `leave_value` using the already loaded current KLV2/leave implementation, and the number of previously empty triple-word squares newly adjacent to its new tiles (same geometry as `exposure_penalty / 3`).
- Dominance: A dominates B iff A has score >= B, leave >= B, exposure count <= B, and is strict on at least one component. Repeatedly extract nondominated fronts. Sort each front by current native equity descending, then score descending, then the existing stable placement/tie order. Concatenate fronts and take exactly the control target count. This guarantees unique legal moves and retains an equity maximum. Do not add a separate top-score guarantee if it conflicts with the frozen front order.
- Baseline and treatment each receive exactly 192 depth-2 discovery calls/root and then 128 fresh validation calls for its selected action. Both arms share legal moves, racks, evaluator, event-keyed world IDs, and validation worlds. Divide each arm's 192 discovery calls as evenly as possible across its support; assign the remainder in frozen support order. Candidate order and world-ID assignment are deterministic. No arm may receive more native evaluator calls.

## Root cohort and resource protocol

Use a fresh local NWL23 cohort from Mitsake-vs-Random source games, retaining public decision state and the search player's own rack only. Eligibility: turns 8-40, bag count 1-80, rack size 7, at least 20 legal plays, and nonempty opponent rack. Capture the first eligible root per game. Target 30 roots, at least 10 in development and at least 20 in held-out; group all roots from a source game into one cluster. Use a one-shot 300-seed local frame **7440201-7440500** and stop collection when 30 roots are reached. Split seed clusters deterministically before any evaluator values are opened. No M743 partial trace, M738/M739 data, M726 roots, prior exact labels, or EX-182 holdouts may be reused.

Before reserving any cohort seeds: Tier 1 exact support-oracle tests, source/native/config freeze, a label-blind seed-free fixture, and Tier 2 resource feasibility must pass. Tier 2 has a 60-second single-root wall cap and 2 GiB RSS cap. After freeze, use a one-shot 60-seed local frame, stop at 20 eligible roots, and retire the entire frame on any integrity or cap failure. No replacement or frame extension. No Macondo seed is needed for this diagnostic. If a later fresh competitive test is warranted, preregister it separately using seeds starting no earlier than Macondo 20297180.

## Outcomes and gates

- **Primary:** held-out root-equal paired difference in selected-action validation value, treatment minus control, using the same 128 held-out event-keyed hidden-rack worlds per root. For each action, validation value is mean root spread utility under the frozen EX-182 depth-2 legal-state evaluator. Bootstrap 10,000 times by source-game cluster with a frozen PCG64 seed recorded before collection.
- **Support improvement:** at least 12 held-out roots, mean difference >= +1.0 spread point/root, and two-sided 95% cluster-bootstrap CI lower endpoint > 0.
- **Evidence against:** at least 12 held-out roots and CI upper endpoint < 0. Otherwise inconclusive. No threshold changes after outcomes.
- **Guardrails:** equal calls exactly; treatment/control support cardinalities equal rootwise; 100% unique legal-action support; no nonfinite component/value; treatment p95 root-selection overhead <= 1.25x control and < 100ms absolute on the frozen fixture; complete source-game cluster coverage. Report support overlap, Pareto-front counts, selected action changes, values by game phase, runtime, and calls descriptively.

## Falsifiers, limitations, and action

The mechanism is falsified for this use if the held-out value interval is wholly nonpositive, the treatment fails its cost/legality contract, or its apparent advantage is driven only by development roots. A positive diagnostic is not evidence of match-strength improvement because its rollout evaluator is approximate and the cohort uses a local Random opponent. A passing diagnostic authorizes only a new compute-matched Macondo competitive preregistration; it does not authorize integration/default/champion changes.

**External transfer:** Deb et al.'s NSGA-II uses nondominated sorting to retain a range of objective tradeoffs, with an O(MN²) sorting procedure ([DOI: 10.1109/4235.996017](https://doi.org/10.1109/4235.996017)). Transfer only the nondominance-layer idea; the paper's evolutionary selection procedure and benchmark findings do not establish Scrabble strength. M744's transfer claim is that bounded search support may benefit from retaining nondominated move tradeoffs. No external code or data is imported. Audit the current native candidate-pool and move-component code before implementation and measure the sorting overhead; legal-move counts can make quadratic ranking material.

**Current state:** preregistered; no implementation changes, source seeds, or Macondo seeds authorized yet. The next fresh Macondo seed remains 20297180.
