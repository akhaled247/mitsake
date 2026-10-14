# Session checkpoint — 2026-10-13 EX017-revise

## Delta vs session 19 (comms)

- Revised `experiments/EX-017_depth2_bounded_rollout_preregistration.md` (tile multiset stages, no-legal-reply approximations, cap/fallback/order, profile counters, runtime estimate gate, statistical reporting).
- Added `experiments/EX-017_preregistration_consistency_audit.md`.
- Updated `NEXT_ACTIONS.md` (item 8–9), `EXPERIMENT_REGISTRY.md`, `HYPOTHESES.md`.

## Git / source

- Branch `main`. HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`. Dirty tree unchanged (no engine edits this task).
- No pytest, profile, or match. No commits. Production defaults unchanged.

## Decision

- Prereg **review_ready** for implementation authorization pending human skim of audit.
- Match still blocked until implementation + §G profile + §K runtime estimate.

## Next

Implement opt-in depth-2 per revised §N; profile both arms; document runtime estimate before 40-game match.
