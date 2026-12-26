# Preregistration amendment: separate measurement of root mask preparation

Recorded before this follow-up profile. The first registered run, `2026-11-26-rust-depth2-root-mask-incremental-all45-9rep.json`, completed action/work parity but did not separately time the candidate-root mask preparation. The `diagnostic_cross_mask_ms` timer will now include both candidate-root mask preparation and cross-mask updates inside depth-2 trial bodies. No search algorithm or workload changes in this amendment.

Rerun the same fixed 45 public M794 positions with synthetic racks; Rust seed 0, 12 candidates/8 trials, `equity_score_union`, depth 2, `score` inner evaluation, 60,000ms cap, nine paired repetitions. Compare control's independent full mask packing for each candidate against treatment's one parent pack plus exact incremental updates. Require identical actions and candidate/trial/simulation/full-depth/fallback counts; require zero control updates and nonzero treatment updates. Report combined cross-mask-stage medians, total trajectory wall, and root update counts. This is a same-cohort local timing diagnostic; do not claim fresh confirmation, strength, or full-game time. No game seeds, hidden information, M821 outcomes, cloud transfers, or defaults/champion changes.

Artifact: `2026-11-26-rust-depth2-root-mask-stage-timing-all45-9rep.json`
