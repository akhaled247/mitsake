# Session 123 — EX-233 progressive widening gates pass

Rung 13 remains blocked. Continue the preregistered mission; do not commit.

## Implementation

EX-233 adds `search_depth2_allocator=progressive_widening` for the frozen EX-182 court. It starts with the top four roots, exposes one more at each eight completed root trials, gives each new root one initial visit, and then uses the existing PUCT selector among active roots. Root count is capped at 12 and total visits at 96. The existing PUCT mode and its error message remain unchanged.

Telemetry retains per-root visits and reports maximum active roots and total root visits. Rust schedule test verifies monotone widening and the 4→12 bounds. Python integration test exercises the allocator and checks exposed-root/visit diagnostics.

## Gates

- Baseline full pytest (EX-232 code): 440 passed, 1 skipped in 383.98s.
- Release `maturin develop --release`: passed.
- Rust suite: 14 passed.
- Focused depth-2 tests: passed (after preserving the established EX-228 validation message for `puct_root`).
- Post-change full pytest: 442 passed, 1 existing skip in 390.05s.

## Next

EX-233 seeds are preregistered: screen `20264206`–`20264210`, eligible confirm `20264206`–`20264225`, guardrail `20264226`–`20264230`. Start the five-game screen against `macondo-simming`, then replay all completed panel seeds with the allocator flag mirrored. No EX-233 seed has been used yet.
