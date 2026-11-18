# M729 Tier 1 verification

**Date:** 2026-11-17. **Scope:** collector and supervisor correctness/feasibility only; no Macondo games or target seed collection.

The Windows worker-liveness defect discovered while exercising the collector is recorded in `M-728_failure_repair_freeze_amendment01.json` (amendment SHA-256 `ed1657b512291e1fcfa86b13fcf50f1f8f91b1b509558a1552f09d1f124f1688`). The original M728 freeze remains intact. M729 uses the corrected non-signaling Windows PID check.

Focused command passed with exit 0: `python -m pytest tests/test_m729_collection.py tests/test_research_supervisor.py tests/test_macondo_cgp_bot.py tests/test_m706_profile_reply.py -q` (40 passed). This includes durable success/failure/timeout records, stale worker reconciliation, current-process PID liveness, collector fail-closed behavior, and profile reply tests.

`py_compile` passed for the supervisor, generic panel runner, and all M729 scripts. `ex043_macondo_panel.py --help` and `research_panel_runner.py --help` both returned exit 0. Tests used fake local children and fixtures only; no target games, seed reservations, or benchmark results were produced.

A preflight output-path defect was also corrected so the M729 Tier 2 run writes `M-729_tier2_runtime.json`; seed reservation overlap is computed once per invocation. These are included in the M729 source freeze.
