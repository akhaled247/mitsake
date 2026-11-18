# M673 preregistration: ambiguity-aware minimax-regret reply policy

**Amendment status:** The original preregistration is retained. Model-set amendment 01 was superseded before data by amendment 02. Use the latest model set in `M-673_model_set_amendment_02.md`; all other registered counts, roots, metrics, thresholds, splits, and stop rules remain unchanged. Runtime feasibility is still pending per `M-673_native_adapter_tier1_runtime.md`.

**Status:** hypothesis and diagnostic gates preregistered before implementation, source freeze, new positions, or competitive seeds. **Primary family:** Opponent action or reply policy (streak 1 following M672 Root candidate support). **Secondary family:** Compute allocation.

## Hypothesis

Mitsake's current fixed `max_score` reply approximation can systematically select root actions that are fragile to plausible opponent response policies. For a frozen reply-model set M = {`max_score`, `level5_mix`, `equity_softmax_all`}, the root action minimizing maximum model-conditional regret will have lower worst-case decision regret than the current `max_score` root action on fresh legal Scrabble roots, at equal total model-evaluation calls.

This tests a selection rule over a fixed finite policy set. It does not claim that the set contains every real opponent, that minimax regret is optimal in all game contexts, or that local one-reply gains imply match strength. No M672 data/outcomes, prior E4+S8 seeds, or M649/M667/M672 cohorts may be used for tuning.

## Mechanism definition

For each legal root position, freeze the same 12-action support for both selectors: top 12 plays by current equity, stable tie order; no exchanges/passes in this Tier-2 diagnostic. For each action, hidden opponent rack, and reply model m in M = {`max_score`, `level5_mix`, `equity_softmax_all`}, compute the frozen depth-2 spread utility U(a,m,w), where w is a sampled legal hidden rack and all other transition/search settings match current depth-2 legacy-spread semantics. A model/world evaluation is one call of this full utility evaluator.

**Equal selection budget:** baseline receives 96 hidden-rack worlds per action, all evaluated with `max_score` (12 x 96 = 1,152 model-world calls/root). Treatment receives 32 hidden-rack worlds per action under each of the three models, using the same 32 rack worlds across all three models (12 x 32 x 3 = 1,152 calls/root). Thus the candidate selection uses equal total evaluator calls; worlds are sampled without replacement from the root's exact unseen-tile multiset where feasible, otherwise by frozen hypergeometric draws with common seeds. Do not compare wall-time budgets as if they were equal calls; report both.

After each selector chooses its root action, score both selected actions on an independent frozen reference of 256 common hidden-rack worlds under all three models (outside the selection budget, used only as a diagnostic oracle). For action a and model m, let R(a,m) = max over the fixed 12-action support b of E[U(b,m,w)] - E[U(a,m,w)] on that reference. The position loss is max over m of R(a,m). Primary diagnostic is paired treatment-minus-baseline difference in this held-out worst-case regret, averaged equally over independent source games.

Pass only if the treatment-minus-baseline mean is <= -1.0 point and the game-cluster bootstrap 95% CI upper endpoint <0. Evidence against requires the lower endpoint >0. Otherwise inconclusive. Also report each model's regret, disagreement, root actions, exact call counts, elapsed time, deadline behavior, and position coverage.

## Staged process

1. **Tier 1 correctness/feasibility:** use synthetic exact payoff matrices to verify minimax-regret selection and tie behavior; verify all arms use identical legal root action IDs and common worlds; verify exactly equal evaluator calls and hard deadline accounting. Implement new opt-in code only.
2. **Tier 2/3 diagnostic:** collect 30 fresh legal reachable NWL23 root positions from Macondo v0.13.9 public trajectories, 10 each from HASTY, SIMMING, and ELITE profiles where the pinned local binaries support them. Use 256 independent legal hidden-rack worlds/root, fixed PRNG seeds derived from the preregistered position IDs, and complete shared root support. Both arms have 1,152 selection model-world calls/root. At most 45 minutes collection plus 3 hours evaluation. If any profile cannot produce at least 8 eligible positions, stop and classify the cohort infeasible; do not substitute profiles or reuse positions.
3. Freeze development-only analysis and implementation before opening the 15-position held-out half. Do not inspect held-out labels until all hashes, development results, and criteria are frozen. No strength inference from this mechanism diagnostic.
4. If and only if the diagnostic passes, preregister a separate paired competitive panel against at least two pinned Macondo profiles, using equal 1,200ms maximum decision caps and a fresh seed reservation. No strength stage is authorized by this preregistration alone.

## Falsification and interpretation

Reject the mechanism if treatment worsens worst-case regret with a CI excluding zero, if equal call counts or identical root support fail, or if any model's legal reply set is incomplete. Treat low eligible-position count, solver/oracle timeout, or a runtime breach as feasibility failure, not evidence for or against regret reduction. A diagnostic pass is only eligibility for a new strength preregistration.

## External-source assumptions and limits

The adversarial-ensemble transfer is only that evaluating against diverse opponent policies can reveal robustness/complexity tradeoffs; the source's trained policies and custom environment are not reused. Scrabble's hidden rack and nonzero-sum spread utility violate simple one-shot matrix intuitions, hence the common-rack-world diagnostic. Source and transfer note: `M-673_post_M672_three_family_slate.md`. No external code is copied.

No source changes, seeds, position data, or panels may be collected before this preregistration. Freeze the exact profile availability, run commands, legal-action oracle, compute counters, and held-out analyzer before any data collection. No champion/default/EX-182 change.
