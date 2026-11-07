# Session 131 — EX-240 disposition and EX-241 routing

## State

- HEAD: `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; worktree remains dirty and uncommitted.
- Formal ladder: rung 13 `macondo-simming` remains **BLOCKED**. EX-240 is an exploration-only comparison and cannot clear a rung.
- The owner-approved [`RESEARCH-EXPLORATION-POLICY.md`](../../../docs/spec/RESEARCH-EXPLORATION-POLICY.md) was used for EX-240: integrated mechanism, 6,000 ms/decision, matched-cap control, bounded panels. Promotion remains frozen at EX-182 / 1,200 ms.

## EX-240 implementation and gates

- Added default-off Rust `search_complete_game_rollouts`: uniform hidden-rack determinizations, residual-bag shuffle, static-equity best-move playouts to terminal spread, round-robin root trials, and all-root coverage/fallback rule.
- Added court validation, Rust/Python diagnostics, panel and timeline CLI passthrough, and focused terminal-score telemetry coverage. Preserved the native bridge's existing 11-item outer return shape for direct callers.
- Fixed terminal rollouts to include the public root score margin. Required exactly the registered 6,000 ms cap in both Rust and Python validation.
- Registered seed ledger had a stale 2,400 ms label on the control-confirm row; corrected it to match the frozen preregistration before running that panel. All five panels ran at the recorded 6,000 ms cap.
- `maturin develop --release`: pass. Rust unit tests: 21/21. Focused rollout + native bridge tests: 45/45. Full pytest: **448 passed, 1 skipped in 388.27s**.

## EX-240 evidence

- Treatment screen: +9.4 (95% CI −74.47..+93.27), score rate .60; 4,549 completed / 21 incomplete rollouts.
- Matched EX-182 control screen: −140.8 (95% CI −279.02..−2.58), score rate .20. The treatment screen was not crushed, so the preregistered confirm continued.
- Treatment confirm: −27.6 (95% CI −67.30..+12.10), score rate .30; 9,157 completed / 56 incomplete rollouts; mean search 4,372.602 ms/decision; cap-hit .4828.
- Control confirm: −13.5 (95% CI −71.27..+44.27), score rate .50; mean search 5,638.488 ms/decision; cap-hit .5378.
- Independent treatment-minus-control estimate: **−14.1**, 95% Welch CI **−89.9..+61.7** (df 15.95): ambiguous/no discovery signal.
- Hasty guardrail: +70.6 (95% CI +15.56..+125.64), score rate .80; non-collapse.
- All 35 games have same-seed timeline JSONL artifacts. Treatment/control confirm replay MAE was 85.0/72.2, signed replay-minus-panel means +26.8/−16.8. Panel JSON remains the strength source.
- Full result memo: [`EX-240_complete_game_rollouts_results.md`](../experiments/EX-240_complete_game_rollouts_results.md).

## Next

- M-252: survey a new mechanism and preregister EX-241 before implementation. Do not retune EX-222 temperature or EX-223 win-probability constants; do not treat EX-240 as promotion evidence.
- Fresh EX-241 blocks were reserved in `docs/plan/benchmark-seeds.md`: treatment screen 20264416–20, control screen 20264421–25, treatment confirm 20264426–35, control confirm 20264436–45, guardrail 20264446–50. Reservation precedes the EX-241 preregistration.
- Continue using up to 6,000 ms/decision and the policy's bounded effort/panel time. Preserve all quality floors; promotion still requires the official EX-182 significant-win confirm.
