# M701 post-disposition slate amendment 01: prior-work audit

**Date:** 2026-11-17. This amendment supersedes the selection paragraph in `M-701_post_disposition_three_family_slate.md`; the original slate is preserved.

The initial selection of an opponent reply-policy experiment was withdrawn after checking the authoritative registry. Recent work already tested Bayesian reply-type prediction (M615; development gate failed), ambiguity-aware minimax regret across Macondo reply models (M673; held-out result inconclusive), phase-conditioned reply policy (M649; inconclusive), and compute-capped minimax regret (M695; local total-time cap failed). A fresh reply-policy proposal would need a materially new mechanism, and the initial slate did not provide one. This is a research-routing correction before any M702 implementation or data use.

M701 itself is formally disposed. Its low cost-rank repeatability plus missing per-root native warm-up makes same-data scheduling unsupported. The next substantive experiment is selected from this corrected slate:

| Primary family | Hypothesis | Evidence and tradeoffs |
|---|---|---|
| **Evaluation, utility, and learned value/policy models** | A state-conditioned ensemble of symbolic rankers, selected by public endgame context, reduces exact root-action regret versus a single global symbolic ranker on fresh NWL23 bag-empty positions with at most six combined rack tiles. | M669 showed that a compact evolved expression reduced held-out regret versus static equity, while single-objective GP slightly beat its QD treatment. M670's timeout fallback transfer was infeasible, but the position-value signal remains. A contextual archive directly tests whether different endgame regimes need different rankers. Moderate implementation cost; high transfer/overfit uncertainty; exact endgame cohort was feasible in M669's scope. |
| **Belief state, rack inference, and hidden-information modeling** | Use opponent-action evidence to maintain a small profile-conditioned rack-particle mixture, with a bounded exact correction only when bag support is small. | M638 showed a positive predictive result for early high-bag rack posterior, while M680/M692/M693/M697 expose severe runtime and label-support constraints for exact or joint models. Potential impact high, but the combined inference path is computationally risky and close to M697's failed architecture unless the representation changes materially. |
| **Search structure and endgame solving** | Replace all-or-nothing exact-endgame expansion with a selective proof-bound continuation that prioritizes unresolved root-action intervals. | M698/M699 exact information-set comparisons and M670/M666 exact endgame follow-ups failed feasibility. A bound-driven partial search could be materially different, but requires a sound bound and a new feasible exact-reference overlap study. Very high upside and high implementation risk. |

## Independent perspectives

**First-principles:** Exact endgames have a finite state space but the action-value function is conditional on public score, board geometry, leave, and residual tile composition. One global symbolic expression assumes these regimes share the same ordering rule; that assumption has not been tested.

**Adversarial critic:** Context specialization can overfit rare board states or silently learn a selector that routes held-out positions into empty niches. Require fixed public descriptors, minimum training support per niche, explicit fallback to the global model, and untouched game-group heldout data.

**Cross-domain transfer:** Faldor et al., “MAP-Elites with Descriptor-Conditioned Gradients and Archive Distillation into a Single Policy” (2023), propose descriptor-conditioned improvement and distillation of diverse archive members; their reported gains are in locomotion, not games. The transferable mechanism is state-conditioned retrieval of a behaviorally diverse archive. Smallest Scrabble test: train context-specific symbolic rankers and a frozen context selector, then compare exact regret to one global ranker on fresh game groups. Source: https://arxiv.org/abs/2303.03832. No code copied.

**Algorithm inventor:** Use a small fixed partition of legal public contexts (bag-empty combined rack size; score-margin sign; board-open count), train one symbolic ranker per sufficiently populated cell, and route via those same visible features. Preserve a global GP fallback. Do not distill or add a neural model in this experiment.

**Experimental scientist:** Compare the contextual package with a single global GP under equal total unique-program evaluations and identical feature grammar. Split by source game before evolution; no action from one game may cross development/heldout. The primary metric is heldout per-game mean exact regret difference. Reject if any protocol or minimum-support gate fails; a contextual win on the training archive is not evidence.

**Performance engineer:** Reuse M669's compact symbolic evaluator and legal exact-value fixtures. The added runtime is one small context lookup plus program evaluation; benchmark selector overhead separately from label/oracle generation. Do not widen the exact-state scope until a fresh feasibility pilot passes.

## Selection

Select the **evaluation-family contextual symbolic-ranker diagnostic**. It uses the strongest relevant positive stepping stone (M669's heldout exact-regret result) while addressing an untested assumption: whether a single program can rank actions well across distinct endgame contexts. The belief-state and proof-bound search candidates remain archived as future directions. M701 timing data and all retired M700/M701 seeds are excluded. M702 must preregister a fresh cohort, public descriptor rules, minimum niche sizes, equal program-evaluation budget, exact-value oracle rules, and game-clustered confirmation before any source seed use. The family streak restarts at 1 for Evaluation after switching from Compute.
