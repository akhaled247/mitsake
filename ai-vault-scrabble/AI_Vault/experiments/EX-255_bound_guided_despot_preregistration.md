# EX-255 preregistration — bound-guided anytime policy expansion

**Status:** preregistered after M-270 survey and fresh seed registration, before implementation.  
**Survey:** [M-270](M-270_despot_bound_guidance_survey.md).  
**Policy:** owner-approved post-EX-239 exploration lane; rung promotion remains frozen to EX-182.

## Hypothesis

EX-254's sampled observation policy is usually active, but the one-pass traversal reaches the 6,000 ms cap on 57.6% of treatment decisions. An anytime upper/lower-bound search over the policy frontier will spend the fixed budget on branches with the largest possible improvement, reduce cap-interrupted incomplete work, and improve matched-budget mean spread over ordinary spread-mean selection.

## Primary intervention

Add opt-in `search_depth2_despot_bound_guidance=true` to the Rust DESPOT-lite path. Preserve the EX-254 scenario sampler and its 64 requested scenarios, `equity_score_union` pool, public observation key, 2.0-point continuation-branch penalty, static-equity leaf evaluator, max-score reply, score-sacrifice guard, and all other court values. Treat each root candidate's regularized observation policy as a candidate arm. Use a shared prefix of complete sampled scenarios for all active arms. Maintain Hoeffding lower/upper confidence bounds over a preregistered bounded utility range; schedule the active policy with greatest upper bound, update the feasible incumbent lower bound after each complete policy evaluation, and prune arms whose upper bound cannot beat it. If the cap interrupts a scenario, retain only fully evaluated candidate/scenario pairs and return the best legal incumbent; if no complete policy is available, retain the existing equity-top fallback. Record upper/lower values, gap, expansion count/order, stop reason, cap status, and scenario/candidate coverage.

The control uses the same court and `search_depth2_objective=spread`, with bound guidance off. The treatment uses `search_depth2_objective=despot_bound`. No other optional mechanism is enabled. This tests anytime bound-guided policy expansion, not a retune of the branch penalty or scenario count.

### Return envelope amendment (2026-11-02, before panels)

The initial implementation used an overly loose numerical sentinel (`±1,000,000`) as the Hoeffding payoff range. That would make the confidence intervals operationally uninformative. The frozen bound is now `±100,000` policy-return points. A legal play places at most seven tiles on a 15×15 board; bounding every face value by 10, every new letter multiplier by 3, the main-word word multiplier by 27, at most seven cross words by 510 points each, and the bingo by 50 gives a per-play score below 20,000. The score difference plus one continuation equity is below 50,000 while KLV rack leaves remain within the remaining margin. The runtime rejects any observed policy return outside the registered envelope and uses the equity-top fallback, so such a return cannot drive pruning. The envelope and fallback are fixed before panels; they will not be adjusted from panel outcomes.

## Frozen exploration court

Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms per decision, 12 requested candidates, 64 requested trials/scenarios, `equity_score_union`, uniform opponent racks, max-score replies, legacy transition/utility, exact endgame threshold 6, flat clock and allocator, and score-sacrifice guard enabled. Treatment/control screens and confirms use identical court settings except for the registered treatment mechanism/objective. The hasty guardrail uses the treatment court and is diagnostic only.

## Correctness and fidelity gates

1. Preserve the project quality floor; run the required full pytest before and after strength-affecting implementation. Add tiny exhaustive tests showing the optimistic bound is at least the optimal policy value, lower bound is feasible, and each observation-node incumbent action is legal in all represented scenarios.
2. Test exact scenario/tile accounting and interruption at every expansion boundary. If interrupted, return the best valid incumbent; if no complete policy is found, use the registered equity-top fallback.
3. Telemetry must report upper/lower bound, global gap, expansion count, stop reason, complete scenario values, candidate coverage, and fallback. Confirm promotion within the exploration lane is disallowed if fewer than 90% of treatment decisions produce a valid ordered bound pair and at least two candidates receive 16 complete scenario values.
4. Build Rust release and pass Rust release tests before any panel. Do not run pytest concurrently with a Macondo panel.

## Seeds and continuation gates

Registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation:

- Treatment screen: `20264976–20264980`, 5 games.
- Matched spread-control screen: `20264981–20264985`, 5 games.
- Conditional treatment exploration confirm: `20264986–20264995`, 10 games.
- Conditional control exploration confirm: `20264996–20265005`, 10 games.
- Hasty guardrail: `20265006–20265010`, 5 games, diagnostic only.

Run screens serially, each within two hours. Proceed to the matched confirms only if treatment mean is greater than −40, score rate greater than .15, and the bound-validity/coverage gate passes. The two confirms share a four-hour wall cap. A timeout consumes the launched block. No seed reuse. Exploration panels cannot clear rung 13; formal promotion remains a fresh EX-182-court confirm with mean spread at least +8 and 95% CI lower bound above zero.

## Analysis

Report per-arm mean spread and 95% CI, score rate, cap hits, full/fallback trials, wall time, bound-gap trajectory, expansion/stop diagnostics, candidate/scenario coverage, treatment-minus-control mean and approximate 95% Welch CI, and guardrail. Replay every completed game with mirrored court settings. Include 3–5 loss patterns with explicit live/replay nondeterminism caveats. Record exact CLI, JSON/trace paths, git HEAD/dirty state, build and tests. Keep the EX-182 budget and rung-promotion criterion separate.
