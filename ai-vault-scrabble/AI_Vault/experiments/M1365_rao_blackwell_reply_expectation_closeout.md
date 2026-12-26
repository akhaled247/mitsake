# M1365 closeout — exact T=6 reply expectation did not pass action screen

**Disposition: stop before terminal evaluation; no strength inference.** The native estimator integrated the full T=6 softmax reply distribution for each sampled opponent rack. On 20 fresh public roots, the candidate changed 2/20 actions, below the frozen 4/20 advancement gate. No outcomes or fixed-action terminal values were opened.

All 40 arm calls were native, legal, and completed 24/24 rack trials. Maximum wall was 177.54 ms for control and 227.99 ms for exact expectation, both below the 2,050 ms audit cap. Median wall was 75.83 ms control and 94.76 ms candidate; p95 123.12 and 156.13 ms. Thus this estimator cost about 25% more median wall on this small cohort while rarely changing the root choice.

The focused numerical check passed: `cargo test --lib softmax_weighted_score_tests` (1 passed). The prospectively defined action gate failed, so the candidate implementation is removed; no default or strength change follows. The scoped source patch is preserved for reproducibility.

Evidence: `M1365_rao_blackwell_reply_expectation_screen.json`, smoke and remaining-root JSON, preregistration, `M1365_native_candidate.patch`, and the frozen source/native hashes in the summary JSON.
