# M727 prior-work audit and mechanism boundary

**Date:** 2026-11-17. Completed before M727 implementation or fresh collection.

The initial slate chose belief-state work because it can distinguish rack prediction from strategic utility. Targeted audit found extensive previous work in this family, so M727 is restricted to a different endpoint and a fixed proposal-work protocol. No unchanged inference variant is proposed as a new discovery.

| Prior result | What it established | M727 consequence |
|---|---|---|
| M642 leave-weighted action likelihood | Integrity passed; rack-composition prediction was inconclusive and missed its uniform guard. | Do not use Brier/log-score improvement as M727's primary claim. |
| M676/M677 exact low-bag posterior | Exact inference is valid in a narrow regime; runtime was prohibitive for high-bag use, with streaming parity but no supported speedup. | Include low-bag parity only as correctness; no exact high-bag posterior. |
| M679 shared GADDAG traversal; M697 joint policy/style | Native fusion can reduce repeated work, but joint runtime remained over the per-call cap. | Count actual calls/work and enforce the feasibility gate; do not infer speed from a microbenchmark. |
| M705 profile-conditioned posterior | Fresh rack-composition Brier was overall inconclusive; uniform guard failed and profile effects differed. | Freeze a simple equal HASTY/SIMMING likelihood mixture; do not infer opponent profile or tune profile weights. Test decision impact directly. |
| M708 posterior-TV mixture | Error bound was valid, but high-bag repeated likelihood evaluations were far outside latency. | M727 uses one predeclared finite proposal set and reports support/ESS; no adaptive mixture refinement. |
| M725 public profile inference | Collection integrity passed, but action support was below the preregistered floor and scoring stopped before likelihoods. | Do not use M725 roots or data; profile identification is not part of M727. |

Important distinction: earlier work tests whether a model predicts hidden rack composition or identifies behavior profile. M727 tests whether weighted rack samples change a fixed-support root action and improve its independent value under the realized hidden rack. The true-rack arm is an oracle diagnostic only. This does not establish strength against Macondo; any eventual ladder test must be separately registered.

## Technical feasibility notes

`update_rack_posterior` already supports normalized batched action likelihoods and temperature mixtures. Its current proposal generator and native diagnostic interfaces can be reused only after auditing the precise probability measure and call accounting. `native_diagnostic_depth2_trial_value` accepts a supplied opponent rack and independent RNG seed, allowing matched decision and validation calls without altering production defaults.

Macondo turn telemetry can record an acting rack before choice, but the current match harness only captures one player's rack per turn stream. Root reconstruction therefore needs a research-only collector or a narrow telemetry extension that records public snapshots at each SearchAgent decision and seals the actual Macondo rack captured at its next turn. Do not assume the existing public turn JSONL alone contains sufficient states. Resolve and test this before target seed reservation.

## Unresolved falsification risks

1. The per-proposal action likelihood may be normalized across a different action space than the actual Macondo profile; this may reduce useful posterior information.
2. Weighted self-normalized estimates may have high variance at 64 proposals, especially at high bag counts.
3. Fixed candidate actions may make the diagnostic insensitive to rack information; report oracle headroom.
4. The legal-state diagnostic's value function may not reflect full-game utility. A positive result advances only to a separately preregistered strength study.
5. The 500 ms inference ceiling may be unattainable given prior M708 timing; seed-free feasibility must decide before collection.
