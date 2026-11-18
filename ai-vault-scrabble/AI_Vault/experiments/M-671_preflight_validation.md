# M671 source audit and pre-panel validation

**Date:** 2026-11-16. This report is outside the M671 implementation freeze; the frozen code and data inputs were not edited afterward.

## Candidate path audit

The current Python path in `scrabble_engine/agents.py` forms E4+S8 by merging the top four equity actions and top eight score actions, deduplicating stable candidate IDs, then sorting by equity. `equity4_score8_budget96` uses that same pool and computes per-root requested depth-2 trials as `ceil(candidates * base_trials / root_count)`. The Rust path in `scrabble_native/src/search.rs` mirrors the pool selection and uses the same ceil division for the 96 requested-trial target. With the frozen 12 candidates and eight base trials, the target is 96, rounded up only if the unique merged pool is smaller than 12.

The champion control matches the registered values in `CHAMPION_REGISTRY.md`: equity candidate pool, six candidates, four trials, depth 1, legacy utility, max-score reply, exact endgame enabled, and score-sacrifice guard enabled. The M671 runner applies the same 1,200ms maximum rollout cap and fixed Macondo environment to both arms. It does not claim equal realized CPU work; per-game and per-decision actual search usage is retained in the panel and turn outputs.

M595/M596 hashes for `agents.py`, `search.rs`, `native_bridge.py`, and the panel runner do not match current files. The M595/M596 source blobs are not in Git. The tested object is therefore the source-frozen current implementation and the specified parameter package, not a byte-for-byte historical replication.

## Pre-panel checks

All focused checks passed against the release native extension recorded in the M671 freeze:

- `python -m pytest -q -o addopts= tests/test_m671_analyze.py`: **3 passed**.
- `python -m pytest -q -o addopts= tests/test_depth2_rollout.py -k "equity4_score8_candidate_pool_membership_and_engine_paths or equity4_score8_budget96_preserves_pool_and_requested_call_budget"`: **2 passed**.
- `python -m pytest -q -o addopts= tests/test_rust_union_candidate_parity.py`: **20 passed** before the M671 E4+S8 parity case was added.
- `python -m pytest -q -o addopts= tests/test_rust_union_candidate_parity.py -k e4s8_budget96`: **1 passed** for the added current Rust/Python E4+S8 candidate-order parity case.
- `python -m py_compile scripts/m671_run.py scripts/m671_analyze.py scripts/m671_freeze.py`: passed.
- Runner/analyzer CLI help smoke: passed.
- `m671_run.verify_freeze()` and `m671_analyze.verify_sources()`: all 52 frozen file hashes and sizes match.

The initial M671 futility-rule test used an example whose mean was exactly -40; the preregistered comparison is `<= -40`, so the implementation correctly returned stop. The test example was corrected and the final focused suite passed. No experiment outcomes or seeds were involved.

## Freeze metadata correction

The frozen JSON field `test_command` is descriptive shorthand, not a directly executable shell command: it concatenates the three focused invocations. The exact successful commands are recorded above. The M671 freeze JSON is left immutable; this metadata clarification changes no source hash, gate, or result.
