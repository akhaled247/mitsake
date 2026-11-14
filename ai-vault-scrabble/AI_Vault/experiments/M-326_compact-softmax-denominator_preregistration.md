# M-326: Compact high-equity denominator for observed-play likelihood

## Motivation and hypothesis

M325 found a strong relationship between the number of legal plays scored per rack and native likelihood latency (ρ=0.877, bootstrap lower bound 0.612). The current normalized action likelihood enumerates and retains every legal play for each proposed rack. A compact denominator over the highest-equity actions may preserve the probability of the observed move while reducing retained move data and computation.

Hypothesis: summing softmax mass over the top 32, 64, or 128 static-equity legal plays, while evaluating the observed move's numerator exactly and including it once in the denominator, preserves held-out live-reply likelihood relative to the exact all-legal denominator. This is an approximation hypothesis; it receives no correctness or strength presumption.

## Frozen method

- Reuse the immutable 218-reply / 20-game M310 trace and M314 grouped folds. This is discovery data only, not independent confirmation.
- Use exactly the same 64 public-consistent rack worlds per reply, RNG seed prefix, exact hypergeometric conditioning, and τ=3 as the fitted M324/M314 treatment.
- Compare exact all-legal normalization with top-K denominators K=32,64,128. Do not retune temperature, choose K per state, or alter the rack proposal.
- The observed move's numerator must be scored exactly. If it is among the K actions, include it once; otherwise add its exact weight to the truncated denominator. Check returned probability is in [0,1] and all legal/move scores match the existing native evaluator.
- Record per-reply likelihood deltas, grouped leave-one-game-out deltas, legal actions scanned, actions retained, exact and approximate timing, fallback counts, ESS, and root-action agreement on the frozen 20 M315 states.
- Confirm native calculation parity against an independently evaluated small-rack fixture set before the grouped trace run. Keep the exact path available for comparison.

## Gates and falsification

Predictive screen passes only if the game-cluster bootstrap 95% lower bound for held-out log-likelihood delta versus the exact τ=3 model is above -0.02 nats/reply, at least 18/20 folds are no worse than -0.05 nats/reply, and observed-action probabilities remain finite and normalized. Runtime value requires at least 30% lower median native likelihood time and p90 no worse than exact. Decision stability requires at least 18/20 root actions match the exact 64-world posterior under identical search seeds.

Falsify the compact-denominator hypothesis if the predictive gate or decision agreement fails. If fit survives but runtime does not improve, conclude top-K retention is not the bottleneck and investigate move-generation scan cost. This remains a model/runtime feasibility study; no strength panel, seed reservation, production-default change, or promotion is permitted from this result.

## Resource bounds and reproduction

One implementation, correctness fixtures, and one grouped 218-reply audit; 4-hour total cap, sequential evaluation. Preserve all raw outcomes, including failures. Exact command will be recorded with the result artifact after the runner exists. The next fresh strength seed remains `20266249`.
