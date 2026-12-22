# M1330 preregistration — sole-feasible guarded-rollout skip

## Question

On the exact native 6×4 production path, when static equity rank one is the only candidate whose immediate score meets its score, can Mitsake skip all 24 reply maximum-score evaluations while preserving the exact selected root and post-decision Python RNG state under the existing 2,000ms deadline?

## Fresh roots and matched work

Generate 40 fresh local max-score self-play games with seeds 13300001–13300040. Use the first player-0 public state in each with bag count 20–45 and at least 10 board tiles. Do not select by prior guard outcome or root result. On every root, run control and treatment with identical SearchAgent seeds, six equity roots, four independent per-root opponent-rack draws, NWL23, exact-endgame disabled for this open-bag diagnostic, hard 2,000ms decision deadline, 20ms reserve, normal score guard, and all other production-equivalent depth-one settings. Alternate AB/BA order by root seed.

Control has the sole-feasible fast path disabled. Treatment enables one opt-in native optimization. It activates only when the normal ranked roots show static rank one is the only move with immediate score >= rank one's score, the hard score guard is enabled, sampling is independent (not common-rack), and no extra-root trials are requested. It consumes exactly the same number of opponent-rack samples in the same ordered RNG stream as a complete ordinary call, but skips reply move generation/evaluation and returns static rank one. Unsupported conditions fall through to ordinary search. The option defaults off.

## Integrity and measures

For every pair, require identical chosen move identity and exact post-decision `agent.rng` state. Require every control to complete all candidate trials before comparing RNG state; a partial control makes that root ineligible and the overall route fails if any partial eligible control exposes a stream mismatch. On eligible roots, treatment must report zero completed rollout trials, selected index zero and the same root action. On noneligible roots, treatment must complete the same 24 trials and match control. Report sole-feasible prevalence, wall and process CPU per decision, native call latency, paired savings by eligibility, full/incomplete work counts, and source/extension hashes. No hidden rack, future bag, move identity, terminal outcome, or strength result is persisted.

## Decision gate

Exact action and post-decision RNG parity are hard gates on all complete pairs. Require at least 10 sole-feasible roots and at least 10ms mean native-call savings on eligible roots to retain the opt-in optimization for a separately preregistered fair-game-total-time evaluation. If either gate fails, close without enabling the option in production. This diagnostic cannot promote a default or establish playing-strength gain. The planned 40-root seed set and thresholds are fixed before collection.

## Rationale

M1319 found sole-feasible static rank one on 8/16 fresh states. M1329 independently found it on 24/40 (60%), with 24/40 ordinary roots completing all 24 simulations and a mean native search call of 90.44ms. Under a hard score constraint, these rollout values cannot change the selected action when static rank one is the only feasible root. The unresolved engineering question is whether skipping their max-score work preserves the current sequential Python RNG stream and yields enough measured savings under the real clock. No strength inference follows from parity or local latency.
