# M-327 results: top-K restricted opponent policy

**Disposition: reject the top-K restricted policy as a likelihood model.** All 218 replies across 20 games completed, and native correctness checks passed, but the model assigns zero probability to recorded moves whenever they fall outside the rack's top-K set. Its held-out fit is far below the preregistered floor at every K. No root-action or strength screen is warranted.

| K | Mean log-likelihood delta vs exact τ=3 / reply | Game bootstrap 95% CI | Folds no worse than -0.05 | Observed action in top-K, averaged across rack worlds | Median / p90 call ms |
|---:|---:|---:|---:|---:|---:|
| 32 | -25.44 | [-39.06, -12.42] | 12/20 | 89.1% | 160.4 / 538.3 |
| 64 | -22.35 | [-35.91, -9.59] | 13/20 | 93.3% | 161.0 / 526.5 |
| 128 | -15.85 | [-28.59, -5.70] | 14/20 | 96.0% | 173.4 / 547.8 |

The catastrophic likelihood loss is caused by nonzero probability mass on observed moves being omitted from the policy support. Increasing K helps, but K=128 still omits the observed action on roughly 4% of sampled rack worlds. This is useful evidence that a fixed high-equity shortlist is not a sufficient opponent model for the observed Macondo choices.

Latency also fails to justify the approximation. On the same 20 states shared with M325, exact native likelihood had 220.5 ms median per batch. Paired top-K medians were 236.2 ms (K=32), 213.9 ms (K=64), and 219.0 ms (K=128); paired median changes were +3.5%, +2.9%, and +6.2%, respectively. The generator still scans/evaluates the full legal set, so retaining fewer actions did not yield a material speedup.

## Artifacts

- Preregistration: [`M-327_topk-restricted-opponent-policy_preregistration.md`](M-327_topk-restricted-opponent-policy_preregistration.md)
- Raw artifact: [`M-327_topk_policy.json`](M-327_topk_policy.json)
- Runner: `mitsake/scripts/m326_topk_denominator_audit.py --strict-topk-policy`
- Focused correctness verification: `mitsake/tests/test_ex279_softmax_posterior.py` (6 passed); native release build and `cargo check` passed.

M326's query-conditioned result remains separately classified as invalid. Rung 13 remains blocked on EX-182.
