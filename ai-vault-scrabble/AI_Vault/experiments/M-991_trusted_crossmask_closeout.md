# M-991 closeout: trusted cross-mask scoring failed timing gate

The diagnostic skipped duplicate main-word and cross-word Trie membership checks only after GADDAG traversal and exact cross masks had established legality. The existing/default scorer remained defensive. Exact result tuples and legal-play counts matched on two focused fixtures and all 16 measured positions. A false-positive-mask test also confirmed that the ordinary generator continues rejecting invalid cross words; the opt-in path requires fresh exact masks.

The registered latency gate failed. Cohort median treatment/control ratios were **0.9812** on development and **0.9116** on held-out positions; both missed the required **<=0.90**. Median paired-position ratios were **0.9487** and **0.9489**. Held-out p90 nearest-rank latency regressed from **9.624 ms** to **10.359 ms**. The development p90 improved, but does not offset the failed median gates. Cohorts contained eight positions each and support no broad strength or game-time inference.

Focused Rust checks passed: `cargo test trusted_cross_mask_scoring_tests -- --nocapture` (**2 passed**). The M-991 scorer path and native API were removed after the registered failure. Full test suite and external matches were not run; neither was required for this diagnostic. No commit.
