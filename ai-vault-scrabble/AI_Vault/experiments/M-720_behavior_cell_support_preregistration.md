# M720 preregistration: equity-anchored behavior-cell action support

**Date:** 2026-11-17. **Primary family:** Root candidate generation and action support (streak 1). **Class:** local fixed-support decision-value diagnostic; no strength/promotion claim.

## Hypothesis and transfer

At a fixed width of 12 legal actions, four top-equity anchors plus eight best-equity representatives from distinct behavior cells will have lower fresh-root simple regret than equity-top12. The mechanism is support coverage: strategic alternatives with distinct rack-leave quality and board exposure/connectivity may be systematically omitted by a scalar equity ranking. The treatment has the same 12-action width as control; all values are evaluated on common hidden-rack worlds.

Transfer source: Mouret and Clune, “Illuminating search spaces by mapping elites,” arXiv:1504.04909 (2015), https://arxiv.org/abs/1504.04909. MAP-Elites stores the highest-quality candidate in each discretized behavior-descriptor cell, maintaining a repertoire of diverse high-performing candidates rather than one global scalar winner. Their demonstrations concern evolutionary robotics/optimization, not Scrabble action support. M720 adapts only cellwise elite retention; it does not copy software or claim the source's outcomes transfer. M669's bag-empty symbolic QD result is related diagnostic context, not training or confirmation evidence; its single-objective GP control was slightly better.

## Frozen support mechanism

Generate all legal plays and the frozen `equity_score_union` top-12 order. Compute each play's post-move rack-leave value with the established M714 `action_features` implementation and two board descriptors:

1. **Exposure cell:** number of newly exposed premium squares: bins `0`, `1`, `2+`.
2. **Leave cell:** post-move rack leave value: bins `<0`, `[0,5)`, `>=5`.

The 3x3 pair defines nine behavior cells. Treatment first keeps the top four unique actions in frozen equity-score-union order. It then scans all legal actions in that same order and adds the first not-yet-selected action from each as-yet-unrepresented cell until 12 total actions. If cells run out before 12, fill remaining slots from the same frozen order. Candidate identity is canonical placement identity. No action may appear twice. The control is the top 12 unique `equity_score_union` actions. Ties follow the frozen candidate order. Descriptors, bins, four-anchor count, support width, and fallback are fixed; no tuning on M720 roots.

## Independent reference and primary metric

For each root, form the union of control and treatment supports (12-20 unique actions). Evaluate every unique action on 128 common, physically sampled hidden-opponent-rack worlds using the frozen native `native_diagnostic_depth2_trial_value` with `legal_state` transition and the same evaluator seed for every action within each world. Exactly `128 * union_action_count` calls/root; require exact counts, unique streams, and board/inventory integrity. The independent reference is the best mean value over the union support. For each arm, simple regret is reference mean minus the mean of that arm's best selected action. The primary contrast is treatment regret minus control regret, equal-weighted over roots. This remains conditional on the union support and frozen depth-2 evaluator, not a full-legal-move or terminal-utility oracle.

## Cohorts and feasibility

Before any strength/value collection, build one seed-free fixture from a fixed, predeclared pool of local seeds **7200001-7200100**, taking the first eligible root by public information only. Eligibility: NWL23 Random-vs-Greedy game, turns 8-40, bag 1-80, acting rack 7, opponent rack nonempty, and 12-40 legal plays. No reference values are computed during fixture discovery. The entire fixture scan has a **600-second** hard wall cap and the same 512MiB parent-monitored RSS cap. If all 100 games fail eligibility or the scan exceeds its cap, stop as fixture-infeasible; do not extend the frame.

Run support legality/parity tests and one full union-reference runtime probe on that fixture before source reservation. Hard caps: 180 seconds/root and 512MiB peak RSS. Parent process enforces the caps and terminates the worker. Timeout, incomplete tree, or integrity failure retires the entire seed-free fixture pool; no replacement or cap expansion.

If feasibility passes, freeze implementation, loaded native binary, lexicon, environment, fixture and timing report. Then collect **20** fresh roots from local source frame **7200201-7200500**, at most 300 complete Random-vs-Greedy games, first eligible root/game, alternating seats and generator assignment by seed parity. Do not reserve/use the source frame until all Tier 1, fixture, runtime, and source-freeze gates pass. No source frame replacements/extensions. No M669, M714 heldout, or M716-M719 outcome data enter descriptors, support selection, or tuning.

## Correctness and integrity gates

Tier 1 must cover descriptor boundaries, exposure counting, deterministic cell assignment, top-four anchoring, cell uniqueness, stable fallback when fewer than eight cells are occupied, canonical action uniqueness, legal support membership, and exact support width on synthetic fixtures. On a fresh real legal state, compare the treatment/control support builder's legal move identity against complete Python move generation and native move generation, and assert board/rack/state immutability. The runtime probe must verify the exact union call formula, shared-world pairing, physical tile counts, finite evaluator results, and repeated-call determinism.

For the 20-root cohort, require 20 complete roots, exact call counts per root, disjoint deterministic world/evaluator RNG identifiers, finite values, board immutability, <=180s/root, and <=14,400s total. One-shot heldout scoring only; any hard failure retires the frame. Root-cluster 10,000-replicate percentile bootstrap uses fixed seed 7200901.

## Decision rules

Advance only if integrity passes, the mean treatment-minus-control regret is **<= -1.0 point/root**, and its root-bootstrap 95% CI upper endpoint is **<0**. Evidence against requires the CI lower endpoint **>0**. Otherwise classify as inconclusive. Report support overlap, descriptor-cell occupancy, number of actions contributed by the cell stage, union support size, calls, runtime, and descriptive regret by bag/open-board strata; no stratum changes the primary gate.

No Macondo strength claim, EX-182, production/default/champion change, official ladder change, or evaluation-threshold adjustment is authorized. Any competitive claim requires a new preregistered Macondo ladder comparison under existing promotion gates.
