# M726 amendment 01: runtime fixture retry after pre-value support-contract failure

**Recorded:** 2026-11-17, before opening any M726 native depth-2 values.

The first seed-free runtime implementation captured an eligible root from fixture frame 7260001-7260020, then failed at support validation before making any depth-2 evaluator call. The cause was a protocol/implementation mismatch: `equity_score_union` returns the deduplicated union of up to 12 equity-ranked and 12 score-ranked actions, while SearchAgent applies its `candidates=12` width cap to the returned ranked union. The preregistered control is that final 12-action support (or fewer where the legal set is smaller), not the raw union of up to 24.

This is an implementation failure, not evidence about the candidate-generation hypothesis. No numeric values were evaluated or persisted. Retire the entire fixture frame 7260001-7260020. The only change is to explicitly apply the already specified 12-action SearchAgent cap after native ranking. Add a helper test for this contract. Use a fresh, disjoint seed-free fixture frame 7260101-7260120, with the same first-eligible-root rule and original 600-second scan, 180-second root, and 512 MiB RSS caps. This amendment does not change the target frame, treatment, control, call budget, outcome metric, or advancement rule. Stop if the replacement fixture fails; do not extend either fixture or target frame.

The replacement runtime artifact is `M-726_retry1_runtime_probe.json`. It must pass before Tier1, freeze, or target reservation. The failed first attempt remains preserved as `M-726_runtime_probe.json`.
