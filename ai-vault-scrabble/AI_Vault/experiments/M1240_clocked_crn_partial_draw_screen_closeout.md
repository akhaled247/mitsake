# M1240 closeout — integrity stop, no inference

The runner completed two positions, then the first arm on the next position failed its combined full-work/no-fallback/no-cap check. No quality aggregate or gate evaluation was emitted. Follow-up smoke telemetry found that six requested candidates with `equity_score_union` produced eight actual roots, each visited four times (32 full evaluations), while `simulations` was merely the configured 6 × 4 product (24). M1240's gate incorrectly required `depth2_trials_full == 24`, so the integrity stop may have been caused by a valid 32-evaluation count. The stop artifact lacks individual counter values; therefore cap/fallback status remains unknown and no search failure can be inferred. M1240 is an invalid work-counter stop, not evidence the package failed to meet the clock.

The M1240-only Python and Rust court-enablement changes were scoped-reverted; the existing M-1005 12×64 opt-in gate remains. Rebuilt the native extension and reran M-1005 plus depth-2 targeted tests successfully. No game panel, official seed, default change, or strength claim. M1241 is a new preregistered attempt with durable per-arm progress, actual-root support auditing, and partial-work clock semantics.

Artifacts: M1240 preregistration, runner, and `M1240_clocked_crn_partial_draw_screen_integrity_stop.json`.
