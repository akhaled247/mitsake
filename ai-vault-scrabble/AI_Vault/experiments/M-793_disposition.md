# M793 disposition: parallel late-depth correctness and feasibility

**Status:** registered correctness and seedless feasibility gates passed. No competitive strength result, official evaluation seed, or promotion.

## Identical-world parity and transition correctness

The fixed-world diagnostic compared the serial four-ply Rust evaluator with the pure-Rust parallel worker on six legal NWL23 late-game public states, covering bag counts 2-7. The sample rack and residual draw order were prepared once and supplied identically to both arms. All six values matched exactly, and each input state conserved the public tile count of 100. A separate deterministic late state (generation seed 792011, bag 7) put an unseen blank first in the residual draw order; serial and parallel values matched exactly. See `M-793_fixed_world_parity.json` and `M-793_blank_world_probe.json`.

An intermediate parity attempt returned `None` after the fourth own move. Tile-histogram checks localized the defect: the worker subtracted the played tiles from the rack but did not apply that final simulated play to its private board. The worker now applies it before the conservation check. This did not alter the depth-two worker path. The fixed-world suite passed after the correction.

Forced worker interruption after each of the four simulated plies returned an incomplete result, never a partial value. The serial depth-four test forced interruption before and after the first ply; both returned the same legal fallback and final RNG state, with zero completed trials and fallback accounting present. An actual parallel depth-four call with a zero-millisecond cap also returned a legal move and counted fallbacks. These checks are in `tests/test_depth2_rollout.py`.

## Seedless NWL23 dispatch pilot

The registered pilot compared parallel depth two with adaptive parallel depth on 12 deterministic public states, using identical per-state seeds, 12 root candidates, eight trials, a 6,000 ms cap, and 16 requested workers in both arms. The 6 eligible states spanned every bag count 2-7. Both arms assigned work to all 16 worker slots on every position; the treatment used depth four only in the eligible band and depth two on all controls. All actions were legal, all 6 late treatment calls completed trials, no cap/fallback occurred, and 0/12 states exceeded the 250 ms overrun bound. One of six late selected moves changed. Full per-call wall time and worker-job telemetry are in `M-793_parallel_late_pilot.json`.

This qualifies the worker route and cap behavior only. It does not estimate playing strength, generalization, or performance against Macondo. Serial depth-four calls were substantially slower on some positions; the parallel pilot removes the major worker-count mismatch but does not establish total-game efficiency.

## Verification and artifacts

- `cargo check --lib` passed; release PyO3 extension rebuilt successfully.
- Full `tests/test_depth2_rollout.py` passed after the final worker and routing changes.
- The M793 focused test set passed fixed-world depth-2/depth-4 parity, forced interruption, serial RNG rollback, and parallel cap fallback.
- Reproduction scripts refuse to overwrite their output artifacts:
  - `m793_fixed_world_parity.py`
  - `m793_blank_world_probe.py`
  - `m793_parallel_late_pilot.py`
- The Macondo behavioral reference remains v0.13.9 `ai/bot/elite.go`; no GPL source or data was copied.

## Decision

Keep adaptive parallel depth as an opt-in research configuration. Champion and production defaults remain unchanged. The next experiment is a separately preregistered paired SIMMING screen against the frozen M752 depth-two package, with 16 Mitsake workers and 16 Macondo simulation threads on the same hardware. Freeze source, configs, strength/resource criteria, and analysis before reserving seeds. The current next fresh official seed remains 20297461 and is unreserved.
