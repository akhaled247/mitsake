# M-91 — Rust depth-2 telemetry in `search_diagnostics`

**Session B (2026-10-21)**

## Change

`search_choose_depth2` returns per-decision counters to Python:

- `depth2_cap_hit`
- `depth2_trials_full`
- `depth2_trials_fallback_depth1`

`native_search_choose_depth2` maps these into `SearchStats` so EX-043 / bench JSON `search_diagnostics` and per-game rows match the Python `_evaluate_depth2` path.

## Fixture evidence (`profile_union_court_cap_hits.py`, rust)

| Probe | `depth2_cap_hit_fraction` |
| --- | --- |
| Self-play opening 26 decisions | **0.35** (9/26) |
| One-shot fixtures (3 positions) | mixed; `after_one_greedy_opening` often cap-hit under 1200 ms |

Prior panels (EX-184) showed **0** cap hits because rust did not increment counters — not because ms cap never binds.

## Tests

`tests/test_rust_depth2_telemetry.py` — zero-ms cap forces fallback; high cap records full trials.
