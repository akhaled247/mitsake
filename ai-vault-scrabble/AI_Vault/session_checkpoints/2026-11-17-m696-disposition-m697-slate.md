# M696 disposition → M697 continuation checkpoint

**Date:** 2026-11-17. **Current champion:** guarded legacy Rust depth-1 6x4, unchanged. **Next fresh Macondo seed:** 20296458.

## M696 result

- 20 fresh games/profile against NWL23 Macondo v0.13.9 HASTY and SIMMING; collection completed in 970.46s under the 3,600s cap. Seeds 20296418-20296457 are retired.
- Label-blind integrity passed: all 40 terminal; balanced alternating seats; legal action replay/tile conservation passed; zero rack leaks. Eligible coverage: HASTY 232 (177 high bag, 55 low bag); SIMMING 241 (187 high, 54 low), with every phase represented in all 20 games/profile.
- Frozen M632 phase model T6/T4 vs T4: equal-profile gain -0.1168639 nats/play; stratified game-cluster bootstrap 95% CI [-0.1971295,-0.0316562]. HASTY -0.5023476; SIMMING +0.2686198. Registered evidence-against-transfer interval criterion met, with protocol-deviation qualification; no playing-strength inference.
- Two scorer schema mismatches were caught before any M696 likelihood calculation (EX043 merged lexicon field and M632 confirmation temperature field). Both narrow corrections were amended, tested and frozen before the one allowed scoring run. Preserve `M-696_blind_panel_schema_correction_amendment.md`, `M-696_frozen_model_record_schema_correction_amendment.md`, both scoring freezes, and all failed pre-score attempts. The result is predictive but not fully preregistration-confirmatory.
- Main artifacts: `experiments/M-696_cross_profile_analysis.json`, `experiments/M-696_pre_score_integrity_audit.json`, `experiments/M-696_results.md`, `experiments/M-696_disposition.md`, `experiments/M-696_disposition.json`; seed ledger has retired the block.
- No model was refit; no data may be reused for tuning or confirmation. No champion/default/EX-182 change.

## Research routing

M695 primary family was Opponent action/reply policy; M696 was Data/opponent characterization, so each family streak is 1. The required three-family slate is recorded in `experiments/M-696_post_disposition_three_family_slate.md`; it compared Belief, Search, and Compute mechanisms and selected Belief-family profile-conditioned action likelihoods for rack inference. Existing code already supports per-rack posteriors over scalar leave coefficients, so M697 must extend to materially distinct policy likelihood families rather than duplicate the existing path. The SIMMING/HASTY divergence is a hypothesis-generating observation only; do not tune M696 temperatures or reuse its traces.

## Reproduction / continuation

Do not rerun the M696 collector or scorer; its one-shot cohort is retired and the analysis output is write-once. The primary-source audit and slate are complete. Next preregister M697's local controlled-policy calibration, exact enumerable oracle cases, context-confounding counterexamples, and support-stratified latency gates before implementation or local seed reservation. No Macondo seeds are currently reserved. Current task is `PREREGISTER_M697_PROFILE_CONDITIONED_RACK_POSTERIOR`.
