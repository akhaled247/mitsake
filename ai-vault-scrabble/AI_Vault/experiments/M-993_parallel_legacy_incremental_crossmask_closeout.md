# M-993 closeout: parallel legacy incremental cross-mask refresh not supported

**Mechanism (reverted).** `parallel_legacy_trial_value` used `update_cross_masks` instead of full `pack_cross_masks` after ply placements when `set_parallel_legacy_incremental_cross_masks(True)`. Default remained full rebuild.

**Correctness.** Rust test `parallel_legacy_trial_value_matches_full_rebuild_masks` passed before measurement (1/1). Local screen: **24/24** paired control/treatment decisions matched notation, `depth2_trials_full`, fallback counts, and cap flags across three fresh greedy midgame positions (seeds 99310007, 99310017, 99310027).

**Latency gate failed.** Per-position median treatment/control wall ratios: **1.0009**, **0.9764**, **1.0456**; pooled median of position medians **1.0009** (required **≤ 0.95**). Control p90 **0.379 s**, treatment p90 **0.385 s** (+1.49% relative; within 5% cap). Alternating pairs on one release build; no Macondo, games, or official seeds.

**Disposition:** **NOT_SUPPORTED / REVERTED** — M-993 hunks removed from `search.rs` and `lib.rs`; extension should be rebuilt from reverted source. No strength or game-total time claim. Artifacts: `M-993_parallel_legacy_incremental_crossmask_preregistration.md`, `M-993_profile.json`, `M-993_run.py`.