# M1242 completed-trial reporting

Added `SearchStats.completed_trials` and routed CLI `completed_trials` output through it. For native depth-2 it reports `depth2_trials_full + depth2_trials_fallback_depth1`; other depths retain their existing `simulations` count. The legacy `simulations` field remains the configured candidate × trial product for native depth-2 compatibility.

The M1241 smoke case demonstrates the distinction: six requested candidates × four trials reports `simulations=24`, while `equity_score_union` visited eight roots and completed 32 full trials. Focused M1241, Rust depth-2 telemetry, M-1005, depth-2 rollout, and CLI checks passed.

Full suite: 1,978 passed, 22 skipped, 7 failed in 1,619.46 s. Failures were in external Macondo executable availability (two tests), an absent native `last_spread_min_top4_activation_count` export, M1013/M688 historical screen expectations, and two seed-registry text assertions. No failure was in the changed telemetry/CLI tests. The frozen HEAD replay then completed with 1,683 passed, 15 skipped, 8 failed in 1,256.54 s; test inventories and failure sets differed, so the baseline-failure exception is not established. M1242 remains uncommitted. See `M1242_frozen_baseline_replay_20261220.json` for exact baseline nodes and provenance.
