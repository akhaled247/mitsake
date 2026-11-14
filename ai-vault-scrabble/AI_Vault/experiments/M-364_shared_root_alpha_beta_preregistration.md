# M-364: shared-root alpha-beta endgame search — preregistration

## Question and competing explanations

M-363 found that PEG1 continuation reduced exact regret relative to immediate-score ranking, but last-iteration salvage did not change move quality where depth-3-only PEG1 could already decide. The current diagnostic invokes a separate full-window search for every candidate, resets the transposition table for every action, and grants each action the same 250 ms independently.

Two explanations remain plausible:

1. **Root coupling is useful.** A candidate-limited root alpha-beta search can carry the best-so-far root bound across actions and reuse transpositions under one clock. It may spend less compute proving inferior candidates cannot beat the incumbent.
2. **Independent full-window searches are safer.** Root pruning may not help at these shallow depths, transpositions between candidate continuations may be rare, and one slow action can prevent a complete root iteration. Equal per-action budgets with salvage may then select as well or better.

**H1:** At equal total search time, candidate-limited iterative root alpha-beta with one shared transposition table selects moves with lower exact minimax regret than independent per-action PEG1 with last-completed-iteration salvage.

## Treatment and baseline

- **Control:** existing M-362 diagnostic, top-eight-by-immediate-score legal plays plus the observed play if absent; each candidate receives 250 ms of independent PEG1 search with salvage enabled. No exact-best action is injected.
- **Treatment:** one root search over the same ordered candidate set. Apply each candidate at the root, search its child with the existing PEG1 alpha-beta routine, carry the root alpha bound between candidates, and share one transposition table across candidates and iterative depths. Search progressively to the same three plies after the candidate action (root depth four). Return only the best action from the last fully completed root iteration; if no full iteration completes, use the highest immediate-score candidate.
- **Total compute budget:** candidate count × 250 ms, matching the control's sum of per-action search deadlines. Report actual root-search wall time and node count; do not infer equal compute from configured clocks alone.
- Candidate order and tie-breaking are frozen to the engine's immediate-score order and tie key. Internal root pruning uses ordinary alpha-beta; it must not treat horizon estimates as statistical confidence intervals or exact bounds beyond the alpha-beta semantics of the completed fixed-depth search.

## Development set and primary outcome

Use the 12 pooled empty-bag positions from M-360 as a development-only mechanism set. They are reused development data and cannot independently confirm generalization. Reconstruct candidates from each recorded acting rack; use top eight plus observed move only. Recompute legal identities, exact root values, and forced-action exact values for each selected arm. Exact solving is capped at 60 seconds per state/action; a timeout is marked unevaluable with no substitute. Freeze inputs: M-360 JSON SHA-256 `4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265`; M-352 trace `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f`; M-357 trace `007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a`.

Primary: paired exact regret difference, shared-root treatment minus salvage control. Also report the baseline depth-3-only arm, natural exact-best top-eight coverage, root iteration depth, nodes, wall time, candidate count, and forced-action solver time. Aggregate repeated positions by game for uncertainty; use 10,000 game-cluster bootstrap resamples with seed `3640001`.

**Development mechanism gate:** all root selections must be legal members of the candidate set; every completed iteration must agree with the independent exact oracle's forced-action values within the root candidate set; treatment action availability must be at least 90%; mean paired regret reduction must be at least 2 points and its game-cluster 95% interval upper endpoint below zero; p95 treatment wall time must not exceed the configured total budget by more than 10%. This small reused set can reject or justify a fresh independent mechanism screen, but cannot support a strength claim or production change.

## Correctness and falsification

- Add a tiny deterministic fixture where exhaustive minimax over the restricted root candidate list supplies the exact fixed-depth root choice. Verify candidate legality, root-alpha ordering, shared-TT parity with independent full-window candidate searches at a fully completed depth, and safe fallback when the global deadline interrupts an iteration.
- Recompute exact forced-action values from the opponent-to-move perspective and negate back to the root mover. Require each selected action value not to exceed the exact root optimum.
- Falsify H1 if the treatment fails to beat the salvage control by the frozen gate, has less than 90% completed root availability, exceeds its matched total budget gate, or disagrees with the fixed-depth reference on a completed iteration.
- Do not retune candidate count, total budget, depth, or gate after observing M-364 output. If it fails, archive why: no alpha-pruning benefit, low transposition reuse, incomplete root iterations, or implementation/oracle defect.

## Source-level transfer and provenance

- Korf & Chickering, [“Best-first minimax search”](https://doi.org/10.1016/0004-3702(95)00096-8), *Artificial Intelligence* 84 (1996). Their algorithm expands the expected principal variation and reports same-compute comparisons on generated game trees and Othello. Transfer tested here: search allocation can be organized around root decision relevance; this experiment uses candidate-root alpha-beta and shared bounds, not their best-first node scheduler. The paper reports a space/time tradeoff, so memory and node counts remain metrics.
- Macondo [“How does Macondo work?”](https://domino14.github.io/macondo/howitworks.html) documents iterative-deepening minimax, transposition tables, aspiration windows, and a greedy completion at the ply limit. It supports the fallback and fixed-depth comparison as established Scrabble practice, not a claim that shared-root coupling is novel or stronger. Source inspected at [Macondo v0.13.8 `preendgame/peg_generic.go`](https://github.com/domino14/macondo/blob/v0.13.8/preendgame/peg_generic.go); no code or data will be copied.
- Li & Cheung, [“Best Arm Identification with Resource Constraints”](https://proceedings.mlr.press/v238/li24c.html), PMLR 2024, gives resource-rationed sequential halving for arms with unknown reward distributions and resource costs. Its stochastic-reward guarantees do not transfer to deterministic, depth-correlated PEG estimates; this is a reason not to claim those guarantees here.
- M-266/EX-251 already tested B*-style best-first allocation over sampled hidden-rack worlds, and EX-228/229 tested PUCT root allocation. M-364 is materially different: deterministic empty-bag candidate continuations, ordinary root alpha-beta bounds, one shared TT, and exact minimax regret. It will not reuse B* confidence intervals, hidden-rack sampling, or PUCT.
- Project exploration caps permit up to 6,000 ms per decision, but this mechanism screen freezes the stricter matched budget of 250 ms × candidate count. No new seeds or competitive panels are used.

## Promotion boundary and reproduction

No production routing/default changes, exact-threshold changes, champion changes, or EX-182 claims. A positive development result requires a separately preregistered independent screen before any strength panel. No fresh seeds are reserved by this preregistration.

Reconstruct the 12-state M-360 development cohort from `M-360_pooled_empty_bag_exact_oracle_audit.json`, its M-352/M-357 traces, and the evaluator path recorded in the result memo. Run only after the native implementation and focused correctness fixture pass. Wall cap: 2 hours.
