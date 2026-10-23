# M-92 — `pair_trial_samples` on rust depth-2

**Session C (2026-10-21)**

## Change

- Rust `search_choose_depth2(..., pair_trial_samples=...)` pre-draws `trials` opponent racks (matches Python), then trial-major evaluation across candidates.
- `_rust_rollout_eligible()` allows `pair_trial_samples=True` when `rollout_depth == 2` only (depth-1 still Python).

## Parity

`tests/test_rust_depth2_parity.py::test_depth2_pair_trial_samples_matches_python` — same placement as Python on toy lexicon fixture.

## Next

Enables **EX-177** / variance-reduction strength probes without disabling rust; no strength panel in this task.
